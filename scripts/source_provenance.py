"""Validate pinned source references and direct dependency license evidence."""
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]

def read(root,name):
    return json.loads((root/"stable/source-provenance"/name).read_text(encoding="utf-8"))

def blob_sha(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def valid_sha(value):
    return isinstance(value,str) and re.fullmatch(r"[0-9a-f]{40}",value) is not None

def safe_repo_file(root,name,prefix):
    if not isinstance(name,str) or not name.startswith(prefix) or ".." in Path(name).parts:
        raise ValueError("Unsafe evidence path")
    return root/name

def load_provenance(root=ROOT):
    records=read(root,"part-1.json")+read(root,"part-2.json")
    replacement=read(root,"jksv-resolved.json")
    rows={}
    for r in records:
        key=(r["repository"],r["ref"])
        if key in rows:
            raise ValueError("Duplicate source record")
        rows[key]=r
    key=(replacement["repository"],replacement["ref"])
    if rows[key]["status"]!="unresolved":
        raise ValueError("Unexpected source resolution")
    rows[key]=replacement
    dependencies={}
    for i in range(1,5):
        for r in read(root,f"dependencies-{i}.json"):
            key=(r["parent"],r["path"])
            if key in dependencies:
                raise ValueError("Duplicate dependency record")
            dependencies[key]=r
    for patch in read(root,"dependency-amendments.json"):
        key=(patch["parent"],patch["path"])
        if key not in dependencies:
            raise ValueError("Unknown dependency amendment")
        dependencies[key]={**dependencies[key],**patch}
    return list(rows.values()),list(dependencies.values())

def validate_provenance(audit,root=ROOT):
    sources,deps=load_provenance(root)
    expected={(r["repository"],r["ref"]) for r in audit["records"]+audit["embedded"]
              if r.get("distribution_scope")!="local-opt-in-only"}
    if {(r["repository"],r["ref"]) for r in sources}!=expected:
        raise ValueError("Missing or stale source provenance")
    links=set()
    for r in sources:
        if r["status"]!="source-tree-identified-not-binary-correspondence" or not valid_sha(r.get("tree_sha")):
            raise ValueError("Unresolved source identity: "+r["repository"])
        for dep in r["gitlinks"]:
            if not valid_sha(dep["commit"]):
                raise ValueError("Invalid dependency commit")
            links.add((r["repository"],dep["path"],dep["commit"]))
    if links!={(r["parent"],r["path"],r["commit"]) for r in deps}:
        raise ValueError("Direct gitlink evidence does not match source trees")
    for r in deps:
        if not valid_sha(r.get("tree_sha")):
            raise ValueError("Missing pinned dependency tree: "+r["repository"])
        if bool(r["evidence"])!=(r["status"] in ("root-license-evidence-found","source-header-license-evidence-found")):
            raise ValueError("Inconsistent dependency license evidence")
        for e in r["evidence"]:
            data=safe_repo_file(root,e["copy"],"stable/licenses/").read_bytes()
            if e.get("kind")=="source-header":
                source=safe_repo_file(root,e["source_copy"],"stable/source-provenance/evidence/").read_bytes()
                if blob_sha(source)!=e["blob_sha1"] or data!=source[:source.index(b"*/")+2]+b"\n":
                    raise ValueError("Embedded license evidence changed")
            elif blob_sha(data)!=e["blob_sha1"]:
                raise ValueError("Dependency license copy changed")
    # Every enumerated top-level source-tree notice must have a matching
    # exact blob in each selected record, including vendored dependencies.
    index={(r["repository"],r["ref"]):r for r in sources}
    for r in audit["records"]+audit["embedded"]:
        if r.get("distribution_scope")=="local-opt-in-only":
            continue
        src=index[(r["repository"],r["ref"])]
        expected={(e["path"],e["blob"]) for e in src["license_paths"]}
        actual={(e["path"],e["blob_sha1"]) for e in r["evidence"]}
        if not expected<=actual:
            raise ValueError("Missing source-tree notices: "+r["id"])
    nested=read(root,"nested-dependencies.json")
    expected={(r["repository"],r["commit"],link["path"],link["commit"])
              for r in deps for link in r.get("gitlinks",[])}
    actual={(r["parent"],r["parent_commit"],r["path"],r["commit"]) for r in nested}
    if actual!=expected or len(nested)!=len(actual):
        raise ValueError("Nested gitlinks do not match evidence")
    for r in nested:
        if r["gitlinks"] or r["status"]!="source-notices-preserved-build-scope-unverified":
            raise ValueError("Further nested source review required")
        if not r["evidence"]:
            raise ValueError("Nested license evidence absent")
        if {(e["path"],e["blob_sha1"]) for e in r["evidence"]}!={tuple(e) for e in r["license_paths"]}:
            raise ValueError("Nested license inventory mismatch")
        for e in r["evidence"]:
            data=safe_repo_file(root,e["copy"],"stable/licenses/").read_bytes()
            if blob_sha(data)!=e["blob_sha1"]:
                raise ValueError("Nested license copy changed")
    return sources,deps

def selected_nested_dependencies(audit,ids,root=ROOT):
    direct={(r["repository"],r["commit"]) for r in selected_dependencies(audit,ids,root)}
    return [r for r in read(root,"nested-dependencies.json")
            if (r["parent"],r["parent_commit"]) in direct]

def selected_dependencies(audit,ids,root=ROOT):
    parents={r["repository"] for r in audit["records"] if r["id"] in ids}
    _,deps=load_provenance(root)
    return [r for r in deps if r["parent"] in parents]

def summarize(audit,root=ROOT):
    sources,deps=validate_provenance(audit,root)
    unresolved=[{"parent":r["parent"],"path":r["path"],"repository":r["repository"],"status":r["status"]} for r in deps if not r["evidence"]]
    return {"source_references_identified":len(sources),"direct_gitlinks":len(deps),
            "direct_license_evidence_found":sum(bool(r["evidence"]) for r in deps),
            "direct_license_unresolved":unresolved,
            "nested_gitlinks_discovered":sum(len(r.get("gitlinks",[])) for r in deps),
            "nested_gitlinks_with_notice_evidence":len(read(root,"nested-dependencies.json")),
            "source_tree_notice_paths_preserved":sum(len(r["license_paths"]) for r in sources),
            "binary_source_correspondence_verified":False,
            "transitive_dependency_review_complete":False}

if __name__=="__main__":
    audit=json.loads((ROOT/"stable/license-audit.json").read_text(encoding="utf-8"))
    print(json.dumps(summarize(audit),indent=2,ensure_ascii=False))
