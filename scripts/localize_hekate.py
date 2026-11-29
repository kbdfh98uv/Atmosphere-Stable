"""Apply audited display-only Hekate text-mode translations."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def translate(source):
    manifest = json.loads((ROOT / "translations/hekate/strings.json").read_text(encoding="utf-8"))
    changes = []
    count = 0
    for item in manifest["files"]:
        path = source / item["path"]
        original = path.read_bytes()
        if hashlib.sha256(original).hexdigest() != item["sha256"]:
            raise ValueError(f"Fuente no auditada: {path}")
        text = original.decode("utf-8")
        for rule in item["rules"]:
            old, new, expected = rule["old"], rule["new"], rule["count"]
            if expected < 1 or text.count(old) != expected or not new.isascii():
                raise ValueError(f"Regla no aplicable: {old}")
            if rule.get("kind") == "display-only":
                literal = r'"(?:\\.|[^"\\])*"'
                tokens = r'\\(?:[0-7]{3}|x[0-9A-Fa-f]+|.)|%(?:[-+ 0-9.*lhz]*[A-Za-z%])'
                if (re.sub(literal, '""', old) != re.sub(literal, '""', new)
                        or re.findall(tokens, old) != re.findall(tokens, new)):
                    raise ValueError("Display rule changes format or syntax")
            text = text.replace(old, new)
            count += expected
        changes.append((path, text.encode("utf-8")))
    for path, data in changes:
        path.write_bytes(data)
    print(f"Hekate: {count} sustituciones en {len(changes)} archivos")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    translate(parser.parse_args().source)
