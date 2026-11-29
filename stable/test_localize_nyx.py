import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from localize_nyx import display_signature


class DisplaySignatureTests(unittest.TestCase):
    def test_normal_translation(self):
        self.assertEqual(display_signature(r'lv_label_set_text(lbl, "#FFDD00 Warning!#\n%d");'),
                         display_signature(r'lv_label_set_text(lbl, "#FFDD00 Aviso!#\n%d");'))

    def test_modified_format_or_target(self):
        original = r'lv_label_set_text(lbl, "#FFDD00 Warning!#\n%d");'
        for changed in (
            r'lv_label_set_text(other, "#FFDD00 Warning!#\n%d");',
            r'lv_label_set_text(lbl, "#FF0000 Warning!#\n%d");',
            r'lv_label_set_text(lbl, "#FFDD00 Warning!#%d");',
            r'lv_label_set_text(lbl, "#FFDD00 Warning!#\n%s");',
        ):
            self.assertNotEqual(display_signature(original), display_signature(changed))

    def test_icon_preserved(self):
        self.assertNotEqual(display_signature('lv_label_set_text(lbl, SYMBOL_WARNING" Warning");'),
                            display_signature('lv_label_set_text(lbl, SYMBOL_OK" Aviso");'))


if __name__ == "__main__":
    unittest.main()
