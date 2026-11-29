"""Fail-closed license evidence validation and redistribution gate."""
import argparse
import hashlib
import json
from pathlib import Path
from release_asset_evidence import validate_release_asset_evidence
from source_provenance import validate_provenance, selected_dependencies, selected_nested_dependencies

ROOT=Path(__file__).resolve().parents[1]
GROUPS=("assets","homebrew_assets","overlay_assets","extra_assets","tools_assets","optional_local_assets","optional_dbi_assets")
LOCAL_ONLY=frozenset(("edizon-overlay","tinwoo","n-xplorer","tencent-switcher","dbi","dbi-es419"))
PROFILES=("base","homebrew","overlays","extras","tools")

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
    optional = {a["id"] for group in ("optional_local_assets","optional_dbi_assets") for a in manifest[group]}
    if optional != LOCAL_ONLY:
        raise ValueError("Local-only exclusion policy changed")
    for r in records:
        scope = "local-opt-in-only" if r["id"] in LOCAL_ONLY else "public-candidate-pending-compliance"
        if r.get("distribution_scope") != scope:
            raise ValueError("Unexpected distribution scope: "+r["id"])
        if r["id"] in LOCAL_ONLY and r["redistribution"] == "approved":
            raise ValueError("Local-only component must not be approved for public distribution")
    if {r["id"] for r in audit["embedded"]}!={"hbl","hbmenu"}:
        raise ValueError("Embedded licenses missing")
    for r in records+audit["embedded"]:
        if r["redistribution"] not in ("pending-compliance","blocked-rights-unresolved","approved"):
            raise ValueError("Invalid redistribution status")
        if r["redistribution"]=="approved" and (not r["evidence"] or r["source_correspondence"]!="verified" or r.get("dependency_review")!="verified" or not r.get("approval")):
            raise ValueError("Unsubstantiated approval: "+r["id"])
        for e in r["evidence"]:
            data=(root/e["copy"]).read_bytes()
            actual=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
            if actual!=e["blob_sha1"]:
                raise ValueError("License copy changed: "+e["copy"])
    validate_provenance(audit,root)
    validate_release_asset_evidence(manifest,audit,root)
    return records

def select_assets(manifest,profile,local_modules=(),local_dbi=False):
    if profile not in PROFILES:
        raise ValueError("Unknown profile")
    idx=PROFILES.index(profile)
    assets=list(manifest["assets"])
    for level,group in enumerate(("homebrew_assets","overlay_assets","extra_assets","tools_assets"),1):
        if idx>=level:
            assets.extend(manifest[group])
    if {a["id"] for a in assets} & LOCAL_ONLY:
        raise ValueError("Local-only asset leaked into default profile")
    modules=list(local_modules)
    optional={a["id"]:a for a in manifest["optional_local_assets"]}
    if len(modules)!=len(set(modules)) or not set(modules)<=set(optional):
        raise ValueError("Invalid optional modules")
    assets.extend(optional[k] for k in modules)
    if local_dbi:
        assets.extend(manifest["optional_dbi_assets"])
    return assets

def blockers(audit,ids=None):
    records=audit["records"]+audit["embedded"] if ids is None else selected_records(audit,ids)
    return [{"id":r["id"],"status":r["redistribution"],"notes":r["notes"]}
            for r in records if r["redistribution"]!="approved"]

def require_public(audit,ids):
    if set(ids)&LOCAL_ONLY:
        raise ValueError("Local-only modules cannot enter a public binary package")
    pending=blockers(audit,ids)
    unresolved=[r for r in selected_dependencies(audit,ids) if not r["evidence"]]
    if unresolved:
        raise ValueError("Dependency rights unresolved: "+", ".join(r["repository"] for r in unresolved))
    if pending:
        raise ValueError("Public redistribution not approved: "+", ".join(r["id"] for r in pending))


def public_profile_plan(manifest,audit,profile):
    """An explicit allowlist, not evidence of redistribution or a usable build."""
    assets=select_assets(manifest,profile)
    base_ids={a["id"] for a in manifest["assets"]}
    eligible=[]
    excluded=[]
    for asset in assets:
        asset_id=asset["id"]
        try:
            require_public(audit,{asset_id})
        except ValueError as exc:
            excluded.append({"id":asset_id,"required_base":asset_id in base_ids,
                             "reason":str(exc)})
        else:
            eligible.append(asset_id)
    missing_base=sorted(base_ids-set(eligible))
    return {"profile":profile,"eligible":eligible,"excluded":excluded,
            "missing_required_base":missing_base,
            "complete_profile_approved":bool(eligible) and not excluded and not missing_base}


def selected_records(audit,ids):
    records=[r for r in audit["records"] if r["id"] in ids]
    records.extend(r for r in audit["embedded"] if r["parent_id"] in ids)
    return records

def selected_copies(audit,ids):
    return sorted({e["copy"] for r in selected_records(audit,ids)+selected_dependencies(audit,ids)+selected_nested_dependencies(audit,ids) for e in r["evidence"]})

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
    lines.extend(["## Dependencias directas identificadas","La evidencia no implica aprobación de redistribución ni correspondencia con el binario.",""])
    for r in selected_dependencies(audit,ids):
        lines.append(f"- {r['repository']} — {r['commit']} ({r['status']})")
        for e in r["evidence"]:
            lines.append(f"  - [Aviso de licencia](licenses/{Path(e['copy']).name})")
    lines.extend(["## Dependencias de segundo nivel identificadas", "Se preservan los avisos de los árboles consultados; el alcance del binario sigue pendiente.", ""])
    for r in selected_nested_dependencies(audit,ids):
        lines.append(f"- {r['repository']} — {r['commit']} ({r['status']})")
        for e in r["evidence"]:
            lines.append(f"  - [Aviso de licencia](licenses/{Path(e['copy']).name})")
    return "\n".join(lines)+"\n"

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--require-ready",action="store_true")
    p.add_argument("--profile",choices=PROFILES)
    args=p.parse_args()
    manifest,audit=load()
    validate(manifest,audit)
    ids={a["id"] for a in select_assets(manifest,args.profile)} if args.profile else None
    pending=blockers(audit,ids)
    print(json.dumps({"evidence_valid":True,"release_ready":not pending,
                      "component_count":len(audit["records"])+len(audit["embedded"]) if ids is None else len(selected_records(audit,ids)),
                      "profile":args.profile,"local_only_exclusion_verified":True,
                      "blockers":pending,
                      "public_profile_plan":public_profile_plan(manifest,audit,args.profile) if args.profile else None},indent=2,ensure_ascii=False))
    raise SystemExit(2 if args.require_ready and pending else 0)
