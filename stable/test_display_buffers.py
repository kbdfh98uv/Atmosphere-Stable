import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from localize_nyx import check_buffer_length, display_signature

class DisplayBufferTests(unittest.TestCase):
    def test_shorter_same_format(self):
        check_buffer_length(r's_printf(txt_buf, "File %d\n", n);',r's_printf(txt_buf, "Dato %d\n", n);')
    def test_longer_rejected(self):
        with self.assertRaises(ValueError):
            check_buffer_length(r'strcpy(txt_buf, "A\n");',r'strcpy(txt_buf, "AB\n");')
    def test_escapes_rejected(self):
        with self.assertRaises(ValueError):
            check_buffer_length(r'strcpy(txt_buf, "A\n");',r'strcpy(txt_buf, "A\t");')
    def test_signature_format_order(self):
        self.assertNotEqual(display_signature('s_printf(txt_buf, "%d %s", n, p);'),
                            display_signature('s_printf(txt_buf, "%s %d", n, p);'))

if __name__=="__main__":
    unittest.main()
