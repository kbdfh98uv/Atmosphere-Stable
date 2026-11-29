"""Inventario de referencia: no ejecuta ni extrae los binarios del paquete."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
reference = json.loads((root / "stable/components.json").read_text(encoding="utf-8"))["reference_archive"]
archive = Path(sys.argv[1])
data = archive.read_bytes()
if len(data) != reference["size"] or hashlib.sha256(data).hexdigest() != reference["sha256"]:
    raise SystemExit("El paquete de referencia no coincide con el digest publicado.")
del data
result = subprocess.run(["7z", "l", "-slt", str(archive)], check=True, capture_output=True, text=True)
entries = result.stdout.split("----------", 1)[1].strip().split("\n\n")
files = []
for entry in entries:
    fields = dict(line.split(" = ", 1) for line in entry.splitlines() if " = " in line)
    if "Path" not in fields or fields.get("Folder") == "+" or fields.get("Attributes", "").startswith("D"):
        continue
    files.append({"path": fields["Path"], "size": int(fields.get("Size", "0")), "crc": fields.get("CRC")})
files.sort(key=lambda item: item["path"])
print(f"Archivos encontrados: {len(files)}")
for item in files:
    print(json.dumps(item, ensure_ascii=False))
Path(sys.argv[2]).write_text(json.dumps(files, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
