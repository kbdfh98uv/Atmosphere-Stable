"""Inventory and verify a staged distribution; never change SD contents."""
import argparse
import hashlib
import json
from pathlib import Path

NAME = "STABLE-INVENTORY.json"

def files(root):
    root = Path(root)
    result = []
    seen = set()
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError(f"Symlink not allowed: {p}")
        if not p.is_file():
            continue
        name = p.relative_to(root).as_posix()
        if name == NAME:
            continue
        key = name.casefold()
        if key in seen:
            raise ValueError(f"Case-insensitive collision: {name}")
        seen.add(key)
        digest = hashlib.sha256()
        with p.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024*1024), b""):
                digest.update(chunk)
        result.append({"path":name,"size":p.stat().st_size,"sha256":digest.hexdigest()})
    return result

def write_inventory(root, profile, assets, experimental_boot=False, localized_nyx=False, localized_hekate=False, branded=False, distribution_scope="local"):
    root = Path(root)
    record = {"schema":1,"profile":profile,"distribution_scope":distribution_scope,"experimental_boot":experimental_boot,
              "localized_nyx":localized_nyx,"localized_hekate":localized_hekate,"branded":branded,"assets":[{"id":a["id"],"version":a["version"],"sha256":a["sha256"],"local_only":a.get("distribution_scope")=="local-opt-in-only"} for a in assets],
              "files":files(root)}
    (root / NAME).write_text(json.dumps(record,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

def verify_inventory(root):
    root = Path(root)
    record = json.loads((root / NAME).read_text(encoding="utf-8"))
    if record.get("schema") != 1 or not isinstance(record.get("files"),list):
        raise ValueError("Unsupported inventory")
    expected = {f["path"]:f for f in record["files"]}
    if len(expected) != len(record["files"]):
        raise ValueError("Duplicate expected path")
    actual = {f["path"]:f for f in files(root)}
    missing = sorted(expected.keys()-actual.keys())
    extra = sorted(actual.keys()-expected.keys())
    changed = sorted(k for k in expected.keys() & actual.keys() if expected[k]!=actual[k])
    return {"missing":missing,"extra":extra,"changed":changed,"verified":not(missing or extra or changed),"count":len(actual)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    result = verify_inventory(parser.parse_args().directory)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(0 if result["verified"] else 1)
