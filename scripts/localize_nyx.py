"""Aplica únicamente las sustituciones auditadas de interfaz de Nyx."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def display_signature(text):
    """Non-string syntax and significant display formatting."""
    literal = r'"(?:\\.|[^"\\])*"'
    tokens = r'#[0-9A-Fa-f]{6}|\\[nrt]|%(?:[-+0-9.*lhz]*[A-Za-z%])|SYMBOL_\w+'
    return re.sub(literal, '""', text), re.findall(tokens, text)


def check_buffer_length(old, new):
    """For each C string literal, count escape sequences as one output byte."""
    literal = r'"(?:\\.|[^"\\])*"'
    escape = r'\\(?:[0-7]{1,3}|x[0-9A-Fa-f]+|.)'
    def widths(text):
        return [len(re.sub(escape, 'x', value))-2 for value in re.findall(literal, text)]
    before, after = widths(old), widths(new)
    if len(before)!=len(after) or any(b>a for a,b in zip(before,after)):
        raise ValueError("El literal de un búfer de presentación creció")
    if re.findall(escape, old)!=re.findall(escape, new):
        raise ValueError("Los escapes del búfer cambiaron")

def translate(source):
    manifest = json.loads((ROOT / "translations/nyx/strings.json").read_text(encoding="utf-8"))
    changes = []
    for item in manifest["files"]:
        path = source / item["path"]
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError(f"Fuente distinta de la auditada: {path}")
        original = data.decode("utf-8")
        text = original
        for old, new in item["replacements"]:
            if text.count(old) != 1:
                raise ValueError(f"Cadena ambigua o ausente: {old}")
            if not new.isascii():
                raise ValueError("La fuente actual solo contiene glifos ASCII")
            if re.match(r'^(?:s_printf|snprintf|strcpy|strcat)\(', old):
                check_buffer_length(old, new)
            text = text.replace(old, new, 1)
        for rule in item.get("counted_replacements", []):
            old, new, expected = rule["old"], rule["new"], rule["count"]
            if expected < 1 or text.count(old) != expected or not new.isascii():
                raise ValueError(f"Cadena o cantidad inesperada: {old}")
            if rule.get("kind") in ("display-only", "display-buffer") and display_signature(old) != display_signature(new):
                raise ValueError(f"Regla de interfaz altera la sintaxis o formato: {old}")
            if re.match(r'^(?:s_printf|snprintf|strcpy|strcat)\(', old):
                check_buffer_length(old, new)
            text = text.replace(old, new)
        changes.append((path, text.encode("utf-8")))
    # The backup/restore dispatch depends on the visible label in upstream.
    by_name = {path.name: data for path, data in changes}
    backup = b'SYMBOL_UPLOAD"  Copia eMMC"'
    restore = b'SYMBOL_DOWNLOAD"  Restaurar eMMC"'
    for caption in (backup, restore):
        if caption not in by_name["gui_tools.c"] or b'strcmp(action_label, ' + caption not in by_name["gui_emmc_tools.c"]:
            raise ValueError("La etiqueta eMMC y su comparacion deben coincidir")
    if b'else\n\t\treturn LV_RES_OK;' not in by_name["gui_emmc_tools.c"]:
        raise ValueError("El selector eMMC debe rechazar acciones desconocidas")
    # Launch and More Configs are selected by an upstream text comparison.
    main = by_name["gui.c"]
    if (main.count(b'+ 8,"Iniciar#"') != 1
            or main.count(b'" Iniciar#"') != 1
            or main.count(b'" Otras config.#"') != 1
            or b'+ 8,"Launch#"' in main):
        raise ValueError("Las etiquetas de arranque no coinciden con el selector")
    for path, data in changes:
        path.write_bytes(data)
    print(f"Nyx: {sum(len(i['replacements']) + sum(r['count'] for r in i.get('counted_replacements', [])) for i in manifest['files'])} sustituciones en {len(changes)} archivos")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    translate(parser.parse_args().source)
