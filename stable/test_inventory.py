import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from stable_inventory import write_inventory,verify_inventory

class InventoryTests(unittest.TestCase):
    def test_changes_and_additions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"a").write_bytes(b"original")
            (root/"b").write_bytes(b"b")
            write_inventory(root,"base",[])
            self.assertTrue(verify_inventory(root)["verified"])
            (root/"a").write_bytes(b"modified")
            (root/"b").unlink()
            (root/"c").write_bytes(b"extra")
            result=verify_inventory(root)
            self.assertEqual(result["changed"],["a"])
            self.assertEqual(result["missing"],["b"])
            self.assertEqual(result["extra"],["c"])
            self.assertFalse(result["verified"])

    def test_case_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"a").write_bytes(b"a")
            (root/"A").write_bytes(b"A")
            with self.assertRaises(ValueError):
                write_inventory(root,"base",[])

if __name__=="__main__":
    unittest.main()
