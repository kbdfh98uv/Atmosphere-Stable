"""List selected release ZIPs after verifying published digests; never extract."""
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import zipfile

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "stable/components.json").read_text(encoding="utf-8"))
for asset in manifest["tools_assets"] + manifest["optional_local_assets"]:
    with urllib.request.urlopen(asset["url"], timeout=90) as response:
        data = response.read(64 * 1024 * 1024 + 1)
    if len(data) > 64 * 1024 * 1024 or hashlib.sha256(data).hexdigest() != asset["sha256"]:
        raise ValueError(f"Invalid digest: {asset['id']}")
    print("ASSET", asset["id"])
    if asset["format"] == "file":
        if Path(asset["destination"]).suffix.casefold() == ".nro" and data[16:20] != b"NRO0":
            raise ValueError("Invalid NRO header")
        print(json.dumps({"path":asset["destination"],"size":len(data),"sha256":asset["sha256"]},ensure_ascii=False))
        continue
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for item in archive.infolist():
            if not item.is_dir():
                print(json.dumps({"path":item.filename,"size":item.file_size,"crc":f"{item.CRC:08x}"}, ensure_ascii=False))
