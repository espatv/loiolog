import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src_addon/plugin.program.loiolog/resources/lib'))

class TestUIUtils(unittest.TestCase):
    def test_imports(self):
        try:
            from ui_utils import show_qr_code, QRCodeDialog
            self.assertTrue(show_qr_code is not None)
            self.assertTrue(QRCodeDialog is not None)
        except ImportError as e:
            self.fail(f"ui_utils failed to import: {e}")

if __name__ == '__main__':
    unittest.main()
