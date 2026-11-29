"""Consolidate same-run verified inventories, never mark hardware validated."""
import argparse
import hashlib
import json
from pathlib import Path
from release_guard import load,validate,blockers,ROOT

PROFILES=("base","homebrew","overlays","extras","tools","tools-dbi")

def verify_evidence(inventory, verification, expected_profile, localized=False, branded=False):
    raw=inventory.read_bytes()
    record=json.loads(raw)
    check=json.loads(verification.read_text(encoding="utf-8"))
    if (record.get("schema")!=1 or record.get("profile")!=expected_profile
            or bool(record.get("localized_hekate"))!=localized
            or bool(record.get("localized_nyx"))!=localized
            or bool(record.get("branded"))!=branded):
        raise ValueError("Unexpected inventory profile or variant")
    if (check.get("verified") is not True or check.get("missing")!=[]
            or check.get("extra")!=[] or check.get("changed")!=[]
            or check.get("count")!=len(record["files"])):
        raise ValueError("Inventory verification evidence failed")
    if len({f["path"].casefold() for f in record["files"]})!=len(record["files"]):
        raise ValueError("Duplicate file in inventory")
    filemap={f["path"]:f for f in record["files"]}
    if localized and filemap["payload.bin"]["sha256"]!=filemap["bootloader/update.bin"]["sha256"]:
        raise ValueError("Hekate copies differ")
    if expected_profile in ("overlays","extras","tools"):
        for module in ("00FF0000636C6BFF","420000000007E51A"):
            if f"atmosphere/contents/{module}/flags/boot2.flag" in filemap:
                raise ValueError("Unexpected service autostart")
    return {"files_verified":check["count"],"missing":0,"extra":0,"changed":0,
            "inventory_sha256":hashlib.sha256(raw).hexdigest(),"asset_count":len(record["assets"]),
            "dbi_optional":"dbi" in {a["id"] for a in record["assets"]},
            "localized":localized,"branded":branded}

def collect(evidence,commit):
    for part in ("profiles","combined","accented"):
        if (evidence/part/"distribution-commit.txt").read_text().strip()!=commit:
            raise ValueError("Evidence from different commit")
    results={}
    for name in PROFILES:
        result=verify_evidence(evidence/"profiles"/f"{name}-inventory.json",
                               evidence/"profiles"/f"{name}-verification.json",
                               "tools" if name=="tools-dbi" else name)
        if result["dbi_optional"]!=(name=="tools-dbi"):
            raise ValueError("Unexpected optional DBI state")
        results[name]=result
    for name in ("combined","accented"):
        results[name]=verify_evidence(evidence/name/"STABLE-INVENTORY.json",
                                      evidence/name/"verification.json","tools",True,name=="accented")
    m,a=load();validate(m,a)
    state=json.loads((ROOT/"stable/release-readiness.json").read_text())
    # Never infer physical approval or a complete translation from successful CI.
    return {"schema":1,"distribution_commit":commit,"automatic_verification_passed":True,
            "profiles":results,"license_blockers":len(blockers(a)),
            "localization_complete":state["localization_complete"],
            "hardware_validated":state["hardware_validated"],
            "brand_visual_approved":state["brand_visual_approved"],
            "release_ready":not blockers(a) and all(state[k] for k in
                ("localization_complete","hardware_validated","brand_visual_approved","maintainer_release_approval")),
            "note":"Evidence from CI verifies files, not real console behavior."}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("evidence",type=Path)
    p.add_argument("commit")
    p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(collect(a.evidence,a.commit),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
