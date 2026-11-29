"""Check recorded upstream release asset identities against the pinned manifest.

The snapshot was retrieved from GitHub's release API. This offline check is
not a fresh network query, source/build attestation or permission to redistribute.
"""
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
GROUPS=("assets","homebrew_assets","overlay_assets","extra_assets","tools_assets")

def validate_release_asset_evidence(manifest,audit,root=ROOT):
    snapshot=json.loads((root/"stable/source-provenance/release-assets.json").read_text(encoding="utf-8"))
    if snapshot.get("schema")!=1:
        raise ValueError("Invalid upstream release evidence schema")
    rows=snapshot["records"]
    assets={a["id"]:a for group in GROUPS for a in manifest[group]}
    records={r["id"]:r for r in audit["records"]}
    if len(rows)!=len(assets) or {r["id"] for r in rows}!=set(assets):
        raise ValueError("Missing or duplicate release evidence")
    for r in rows:
        a=assets[r["id"]]
        source=records[r["id"]]
        if (r["repository"],r["ref"],r["asset_sha256"],r["download_url"])!=(a["source"],source["ref"],a["sha256"],a["url"]):
            raise ValueError("Stale release asset evidence: "+r["id"])
        if (not re.fullmatch(r"[0-9a-f]{64}",r["asset_sha256"]) or
            not all(type(r[k]) is int and r[k]>0 for k in ("release_id","asset_id","size")) or
            r["api_url"]!=f"https://api.github.com/repos/{r['repository']}/releases/assets/{r['asset_id']}"):
            raise ValueError("Invalid release asset metadata: "+r["id"])
        if type(r["release_immutable"]) is not bool:
            raise ValueError("Missing release mutability status")
    return {"upstream_asset_digest_snapshot_matches":len(rows),
            "upstream_mutable_release_assets":sum(not r["release_immutable"] for r in rows),
            "snapshot_date":snapshot["observed_at"],
            "binary_source_correspondence_verified":False}

if __name__=="__main__":
    manifest=json.loads((ROOT/"stable/components.json").read_text(encoding="utf-8"))
    audit=json.loads((ROOT/"stable/license-audit.json").read_text(encoding="utf-8"))
    print(json.dumps(validate_release_asset_evidence(manifest,audit),indent=2))
