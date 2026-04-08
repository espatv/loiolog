import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src_addon/plugin.program.loiolog'))

# Basic load test to ensure syntax and imports work
class TestIntegration(unittest.TestCase):
    def test_default_py_imports(self):
        try:
            import default
            self.assertTrue(hasattr(default, '_router'))
        except ImportError as e:
            self.fail(f"default.py failed to import: {e}")

if __name__ == '__main__':
    unittest.main()
