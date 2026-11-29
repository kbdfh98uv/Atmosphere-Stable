import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from stable_brand import build_assets,manifest,validate_bmp
from stable_build import install_brand,configure_boot
from stable_inventory import write_inventory,verify_inventory

class BrandTests(unittest.TestCase):
    def test_pinned_assets(self):
        expected=json.loads((ROOT/"stable/brand/manifest.json").read_text())
        self.assertEqual(manifest(build_assets()),expected)

    def test_reject_corrupt_bmp(self):
        data=bytearray(build_assets()["bootloader/res/stable_emu.bmp"])
        data[28]=24
        with self.assertRaises(ValueError):
            validate_bmp(data,192,192)

    def test_brand_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);seen={}
            install_brand(root,seen)
            configure_boot(root,seen,True)
            config=(root/"bootloader/hekate_ipl.ini").read_text()
            self.assertIn("autoboot=0",config)
            for name in ("stable_emu","stable_sys","stable_ofw"):
                self.assertIn(f"icon=bootloader/res/{name}.bmp",config)
            write_inventory(root,"base",[],True,False,False,True)
            self.assertTrue(verify_inventory(root)["verified"])
            (root/"bootloader/res/stable_sys.bmp").write_bytes(b"bad")
            self.assertFalse(verify_inventory(root)["verified"])

if __name__=="__main__":
    unittest.main()
