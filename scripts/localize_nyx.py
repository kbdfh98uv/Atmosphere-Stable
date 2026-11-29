"""Aplica únicamente las sustituciones auditadas de interfaz de Nyx."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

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
            text = text.replace(old, new, 1)
        for rule in item.get("counted_replacements", []):
            old, new, expected = rule["old"], rule["new"], rule["count"]
            if expected < 1 or text.count(old) != expected or not new.isascii():
                raise ValueError(f"Cadena o cantidad inesperada: {old}")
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
    for path, data in changes:
        path.write_bytes(data)
    print(f"Nyx: {sum(len(i['replacements']) + sum(r['count'] for r in i.get('counted_replacements', [])) for i in manifest['files'])} sustituciones en {len(changes)} archivos")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    translate(parser.parse_args().source)
