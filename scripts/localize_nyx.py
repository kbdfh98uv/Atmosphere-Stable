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
        changes.append((path, text.encode("utf-8")))
    for path, data in changes:
        path.write_bytes(data)
    print(f"Nyx: {sum(len(i['replacements']) for i in manifest['files'])} sustituciones en {len(changes)} archivos")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    translate(parser.parse_args().source)
