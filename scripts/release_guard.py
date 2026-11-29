"""Fail-closed license evidence validation and redistribution gate."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
GROUPS=("assets","homebrew_assets","overlay_assets","extra_assets","tools_assets","optional_dbi_assets")

def load():
    return (json.loads((ROOT/"stable/components.json").read_text(encoding="utf-8")),
            json.loads((ROOT/"stable/license-audit.json").read_text(encoding="utf-8")))

def validate(manifest,audit,root=ROOT):
    if audit.get("schema")!=2:
        raise ValueError("Invalid license audit schema")
    assets=[a for group in GROUPS for a in manifest[group]]
    index={a["id"]:a for a in assets}
    records=audit["records"]
    if len(index)!=len(assets) or len({r["id"] for r in records})!=len(records):
        raise ValueError("Duplicate component")
    if set(index)!={r["id"] for r in records}:
        raise ValueError("License audit does not cover every pinned asset")
    for r in records:
        a=index[r["id"]]
        if (r["version"],r["repository"],r["asset_sha256"])!=(a["version"],a["source"],a["sha256"]):
            raise ValueError("Stale audit: "+r["id"])
    if {r["id"] for r in audit["embedded"]}!={"hbl","hbmenu"}:
        raise ValueError("Embedded licenses missing")
    for r in records+audit["embedded"]:
        if r["redistribution"] not in ("pending-compliance","blocked-rights-unresolved","approved"):
            raise ValueError("Invalid redistribution status")
        if r["redistribution"]=="approved" and (not r["evidence"] or r["source_correspondence"]!="verified" or not r.get("approval")):
            raise ValueError("Unsubstantiated approval: "+r["id"])
        for e in r["evidence"]:
            data=(root/e["copy"]).read_bytes()
            actual=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
            if actual!=e["blob_sha1"]:
                raise ValueError("License copy changed: "+e["copy"])
    return records

def blockers(audit):
    return [{"id":r["id"],"status":r["redistribution"],"notes":r["notes"]}
            for r in audit["records"]+audit["embedded"] if r["redistribution"]!="approved"]

def selected_records(audit,ids):
    records=[r for r in audit["records"] if r["id"] in ids]
    records.extend(r for r in audit["embedded"] if r["parent_id"] in ids)
    return records

def selected_copies(audit,ids):
    return sorted({e["copy"] for r in selected_records(audit,ids) for e in r["evidence"]})

def selected_notices(audit,ids):
    lines=["# Avisos de terceros — perfil local","",
           "No aprobado para redistribución. Este inventario comprende únicamente los componentes seleccionados.",""]
    for r in selected_records(audit,ids):
        lines.extend([f"## {r['id']} — {r['version']}",
                      f"Fuente: https://github.com/{r['repository']}/tree/{r['ref']}",
                      f"Estado: {r['redistribution']}",r["notes"]])
        for e in r["evidence"]:
            lines.append(f"- [{e['license']}](licenses/{Path(e['copy']).name})")
        lines.append("")
    return "\n".join(lines)+"\n"

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--require-ready",action="store_true")
    args=p.parse_args()
    manifest,audit=load()
    validate(manifest,audit)
    pending=blockers(audit)
    print(json.dumps({"evidence_valid":True,"release_ready":not pending,
                      "component_count":len(audit["records"])+len(audit["embedded"]),
                      "blockers":pending},indent=2,ensure_ascii=False))
    raise SystemExit(2 if args.require_ready and pending else 0)
