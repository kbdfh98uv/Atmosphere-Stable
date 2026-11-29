import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from localization_inventory import calls

class LocalizationInventoryTests(unittest.TestCase):
    def test_ignore_comments_and_quoted_calls(self):
        code='/* gfx_printf("failed"); */ const char *x="gfx_puts("; gfx_printf("Texto )", n);'
        rows=list(calls(code))
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["literals"],['"Texto )"'])
    def test_dynamic_and_nested(self):
        rows=list(calls('lv_label_set_text(obj, choose(x)); gfx_printf("Warning %s", choose(y));'))
        self.assertTrue(rows[0]["dynamic_only"])
        self.assertTrue(rows[1]["english_word_hint"])
    def test_wrappers_and_inserted_text(self):
        rows=list(calls('create_mbox_text("Warning", false); lv_label_ins_text(label, pos, text);'))
        self.assertEqual(len(rows),2)
        self.assertTrue(rows[0]["english_word_hint"])
        self.assertTrue(rows[1]["dynamic_only"])
    def test_buffers(self):
        rows=list(calls('s_printf(path,"file"); s_printf(txt_buf + strlen(txt_buf),"Error");'))
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["kind"],"buffer")

if __name__=="__main__":
    unittest.main()
