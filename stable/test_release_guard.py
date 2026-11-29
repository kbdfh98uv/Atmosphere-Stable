import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from release_guard import load,validate,blockers,selected_copies,selected_notices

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
