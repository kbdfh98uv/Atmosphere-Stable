import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from release_guard import load,validate,blockers,selected_copies,selected_notices,select_assets,require_public,LOCAL_ONLY,PROFILES,public_profile_plan

class LicenseAuditTests(unittest.TestCase):
    def test_coverage_and_blockers(self):
        manifest,audit=load()
        validate(manifest,audit)
        self.assertTrue(blockers(audit))
        self.assertIn("dbi",{b["id"] for b in blockers(audit)})
        self.assertTrue(selected_copies(audit,{"atmosphere"}))
    def test_selected_notices_relative_links(self):
        manifest,audit=load()
        ids={"atmosphere"}
        text=selected_notices(audit,ids)
        for copy in selected_copies(audit,ids):
            self.assertIn("](licenses/"+Path(copy).name+")",text)
        self.assertIn("## hbl",text)
        self.assertIn("## hbmenu",text)
        self.assertNotIn("## dbi",text)
    def test_public_candidates_exclude_local_only(self):
        manifest,audit=load()
        for profile in PROFILES:
            ids={a["id"] for a in select_assets(manifest,profile)}
            self.assertFalse(ids&LOCAL_ONLY)
        ids={a["id"] for a in select_assets(manifest,"tools",["edizon-overlay","tinwoo","n-xplorer","tencent-switcher"],True)}
        self.assertEqual(ids&LOCAL_ONLY,LOCAL_ONLY)
        with self.assertRaises(ValueError):
            require_public(audit,ids)
        with self.assertRaises(ValueError):
            require_public(audit,{a["id"] for a in select_assets(manifest,"tools")})
        with self.assertRaises(ValueError):
            select_assets(manifest,"tools",["tinwoo","tinwoo"])
    def test_public_plan_does_not_turn_exclusion_into_approval(self):
        manifest,audit=load()
        for profile in PROFILES:
            plan=public_profile_plan(manifest,audit,profile)
            self.assertFalse(plan["complete_profile_approved"])
            self.assertEqual(set(plan["missing_required_base"]),
                             {a["id"] for a in manifest["assets"]})
            self.assertEqual({r["id"] for r in plan["excluded"]},
                             {a["id"] for a in select_assets(manifest,profile)})
            self.assertEqual(plan["eligible"],[])
        self.assertIn("hbl",next(r["reason"] for r in
            public_profile_plan(manifest,audit,"base")["excluded"]
            if r["id"]=="atmosphere"))
    def test_no_default_local_leak(self):
        manifest,audit=load()
        manifest["tools_assets"].append(manifest["optional_local_assets"][0])
        with self.assertRaises(ValueError):
            select_assets(manifest,"tools")
    def test_dependency_notices(self):
        manifest,audit=load()
        from source_provenance import summarize
        result=summarize(audit)
        self.assertEqual(result["source_references_identified"],20)
        self.assertEqual(result["direct_gitlinks"],29)
        self.assertEqual(result["direct_license_evidence_found"],27)
        self.assertEqual(len(result["direct_license_unresolved"]),2)
        self.assertFalse(result["binary_source_correspondence_verified"])
        ids={"goldleaf"}
        notices=selected_notices(audit,ids)
        self.assertIn("DarkMatterCore/libusbhsfs",notices)
        self.assertIn("licenses/623b6258a134210f0b0ada106fdaab7f0370d9c5.txt",notices)
    def test_source_tree_notices_and_nested(self):
        manifest,audit=load()
        from source_provenance import summarize
        summary=summarize(audit)
        self.assertEqual(summary["nested_gitlinks_with_notice_evidence"],2)
        self.assertGreater(summary["source_tree_notice_paths_preserved"],20)
        ids={"wiliwili"}
        self.assertIn("libsdl-org/SDL",selected_notices(audit,ids))
        self.assertIn("stable/licenses/83d8937efee7647d74bdb98e3f02f7d3902dfb90.txt",selected_copies(audit,ids))
        changed=copy.deepcopy(audit)
        r=next(r for r in changed["records"] if r["id"]=="atmosphere")
        r["evidence"]=[e for e in r["evidence"] if e["path"]!="troposphere/daybreak/nanovg/LICENSE"]
        with self.assertRaises(ValueError): validate(manifest,changed)
    def test_release_asset_snapshot(self):
        from release_asset_evidence import validate_release_asset_evidence
        manifest,audit=load()
        result=validate_release_asset_evidence(manifest,audit)
        self.assertEqual(result["upstream_asset_digest_snapshot_matches"],20)
        self.assertEqual(result["upstream_mutable_release_assets"],20)
        self.assertFalse(result["binary_source_correspondence_verified"])
        changed=copy.deepcopy(manifest)
        changed["assets"][0]["sha256"]="0"*64
        with self.assertRaises(ValueError):
            validate_release_asset_evidence(changed,audit)
    def test_missing_or_stale_record(self):
        manifest,audit=load()
        changed=copy.deepcopy(audit)
        changed["records"].pop()
        with self.assertRaises(ValueError): validate(manifest,changed)
        changed=copy.deepcopy(audit)
        changed["records"][0]["asset_sha256"]="0"*64
        with self.assertRaises(ValueError): validate(manifest,changed)
    def test_unsubstantiated_approval(self):
        manifest,audit=load()
        audit["records"][0]["redistribution"]="approved"
        with self.assertRaises(ValueError): validate(manifest,audit)

if __name__=="__main__":
    unittest.main()
