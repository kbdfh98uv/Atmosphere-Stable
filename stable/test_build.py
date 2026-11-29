import hashlib
import io
from pathlib import Path
import tempfile
import unittest
import zipfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from stable_build import install, safe_path, verify, write_file, configure_boot, install_localized_nyx, install_localized_hekate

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

    def test_direct_nro_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            asset = {"format":"file","destination":"switch/test.nro"}
            invalid = b"not nro"
            asset["sha256"] = hashlib.sha256(invalid).hexdigest()
            with self.assertRaises(ValueError):
                install(root,asset,invalid,{})
            self.assertFalse((root/"switch/test.nro").exists())
            valid = b"\x00"*16+b"NRO0"+b"sample"
            asset["sha256"] = hashlib.sha256(valid).hexdigest()
            install(root,asset,valid,{})
            self.assertEqual((root/"switch/test.nro").read_bytes(),valid)

    def test_zip(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("bootloader/test.bin", b"test")
        data = stream.getvalue()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install(root, {"format":"zip","sha256":hashlib.sha256(data).hexdigest()}, data, {})
            self.assertEqual((root / "bootloader/test.bin").read_bytes(), b"test")

    def test_localized_nyx(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "bootloader/sys/nyx.bin"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"official")
            binary = root / "candidate.bin"
            binary.write_bytes(b"localized")
            with self.assertRaises(ValueError):
                install_localized_nyx(root, binary, "0" * 64)
            self.assertEqual(target.read_bytes(), b"official")
            install_localized_nyx(root, binary, hashlib.sha256(b"localized").hexdigest())
            self.assertEqual(target.read_bytes(), b"localized")

    def test_localized_hekate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "bootloader").mkdir()
            primary = root / "payload.bin"
            update = root / "bootloader/update.bin"
            primary.write_bytes(b"official")
            binary = root / "candidate.bin"
            binary.write_bytes(b"localized")
            digest = hashlib.sha256(b"localized").hexdigest()
            with self.assertRaises(ValueError):
                install_localized_hekate(root, binary, digest)
            self.assertEqual(primary.read_bytes(), b"official")
            update.write_bytes(b"official-update")
            with self.assertRaises(ValueError):
                install_localized_hekate(root, binary, "0" * 64)
            self.assertEqual(primary.read_bytes(), b"official")
            self.assertEqual(update.read_bytes(), b"official-update")
            binary.write_bytes(b"x" * 126297)
            with self.assertRaises(ValueError):
                install_localized_hekate(root, binary, hashlib.sha256(binary.read_bytes()).hexdigest())
            binary.write_bytes(b"localized")
            install_localized_hekate(root, binary, digest)
            self.assertEqual(primary.read_bytes(), b"localized")
            self.assertEqual(update.read_bytes(), b"localized")

    def test_boot_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            configure_boot(root, {})
            text = (root / "bootloader/hekate_ipl.ini").read_text()
            self.assertIn("autoboot=0", text)
            self.assertIn("emummcforce=1", text)
            self.assertIn("stock=1", text)
            self.assertEqual(text.count("emummc_force_disable=1"), 2)


    def test_zip_member(self):
        payload = b"\x00" * 16 + b"NRO0" + b"sample"
        asset = {"format": "zip-member", "id": "example", "member": "app.nro",
                 "destination": "switch/app.nro"}
        for names, valid in [(["root/app.nro", "flags/boot2.flag"], True),
                             (["a/app.nro", "b/app.nro"], False),
                             (["root/unrelated.nro"], False),
                             (["../bad", "root/app.nro"], False)]:
            stream = io.BytesIO()
            with zipfile.ZipFile(stream, "w") as archive:
                for name in names:
                    archive.writestr(name, payload)
            data = stream.getvalue()
            asset["sha256"] = hashlib.sha256(data).hexdigest()
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                if valid:
                    install(root, asset, data, {})
                    self.assertEqual((root / "switch/app.nro").read_bytes(), payload)
                    self.assertFalse((root / "flags").exists())
                else:
                    with self.assertRaises(ValueError):
                        install(root, asset, data, {})

    def test_zip_selected(self):
        payload = b"\x00" * 16 + b"NRO0" + b"sample"
        for names, valid in [
            (["root/switch/app.nro", "root/flags/boot2.flag"], True),
            (["a/switch/app.nro", "b/switch/app.nro"], False),
            (["other/app.nro"], False),
            (["../bad", "switch/app.nro"], False),
        ]:
            stream = io.BytesIO()
            with zipfile.ZipFile(stream, "w") as archive:
                for name in names:
                    archive.writestr(name, payload)
            data = stream.getvalue()
            asset = {"id": "example", "format": "zip-selected",
                     "sha256": hashlib.sha256(data).hexdigest(),
                     "members": [{"path":"switch/app.nro","destination":"switch/app.nro","nro":True}]}
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                if valid:
                    install(root, asset, data, {})
                    self.assertEqual((root / "switch/app.nro").read_bytes(), payload)
                    self.assertFalse((root / "flags").exists())
                else:
                    with self.assertRaises(ValueError):
                        install(root, asset, data, {})

    def test_zip_selected_exact_switch_variant(self):
        stream = io.BytesIO()
        switch = b"\x00" * 16 + b"NRO0" + b"switch"
        switch2 = b"\x00" * 16 + b"NRO0" + b"switch2"
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("switch/sphaira/sphaira.nro", switch)
            archive.writestr("nx2/switch/sphaira/sphaira.nro", switch2)
        data = stream.getvalue()
        asset = {"id":"sphaira","format":"zip-selected","sha256":hashlib.sha256(data).hexdigest(),
                 "members":[{"path":"switch/sphaira/sphaira.nro",
                             "destination":"switch/sphaira/sphaira.nro","nro":True,"exact":True}]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            install(root, asset, data, {})
            self.assertEqual((root / "switch/sphaira/sphaira.nro").read_bytes(), switch)
            self.assertFalse((root / "nx2").exists())
        asset["members"][0]["exact"] = False
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                install(Path(tmp), asset, data, {})

if __name__ == "__main__":
    unittest.main()
