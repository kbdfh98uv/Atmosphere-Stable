import hashlib
import io
from pathlib import Path
import tempfile
import unittest
import zipfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from stable_build import install, safe_path, verify, write_file

class StableBuildTests(unittest.TestCase):
    def test_paths(self):
        for path in ("../bad", "/bad", "C:/bad", "a\\bad"):
            with self.assertRaises(ValueError):
                safe_path(path)
        self.assertEqual(safe_path("bootloader/sys/nyx.bin"), Path("bootloader/sys/nyx.bin"))

    def test_digest(self):
        verify(b"ok", hashlib.sha256(b"ok").hexdigest())
        with self.assertRaises(ValueError):
            verify(b"bad", hashlib.sha256(b"ok").hexdigest())

    def test_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, seen = Path(tmp), {}
            write_file(root, "a.bin", b"a", seen)
            write_file(root, "a.bin", b"a", seen)
            with self.assertRaises(ValueError):
                write_file(root, "a.bin", b"b", seen)
            with self.assertRaises(ValueError):
                write_file(root, "A.bin", b"a", seen)

    def test_zip(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("bootloader/test.bin", b"test")
        data = stream.getvalue()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install(root, {"format":"zip","sha256":hashlib.sha256(data).hexdigest()}, data, {})
            self.assertEqual((root / "bootloader/test.bin").read_bytes(), b"test")

if __name__ == "__main__":
    unittest.main()
