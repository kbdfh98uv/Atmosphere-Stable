import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from release_guard import load,validate,blockers,selected_copies,selected_notices,select_assets,require_public,LOCAL_ONLY,PROFILES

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
    def test_no_default_local_leak(self):
        manifest,audit=load()
        manifest["tools_assets"].append(manifest["optional_local_assets"][0])
        with self.assertRaises(ValueError):
            select_assets(manifest,"tools")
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
