import unittest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src_addon/plugin.program.loiolog/resources/lib'))

from io_utils import tail_file, get_log_path, read_file_lines

class TestIOUtils(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.test_file = os.path.join(self.test_dir.name, "test.log")

        # Write 5000 lines
        with open(self.test_file, 'w', encoding='utf-8') as f:
            for i in range(5000):
                f.write(f"Line {i}\n")

    def tearDown(self):
        self.test_dir.cleanup()

    def test_tail_file_exact(self):
        lines = tail_file(self.test_file, num_lines=10)
        self.assertEqual(len(lines), 10)
        self.assertEqual(lines[-1].strip(), "Line 4999")
        self.assertEqual(lines[0].strip(), "Line 4990")

    def test_tail_file_large(self):
        lines = tail_file(self.test_file, num_lines=2000)
        self.assertEqual(len(lines), 2000)
        self.assertEqual(lines[0].strip(), "Line 3000")

    def test_tail_file_more_than_exists(self):
        lines = tail_file(self.test_file, num_lines=6000)
        self.assertEqual(len(lines), 5000)
        self.assertEqual(lines[0].strip(), "Line 0")

    def test_read_missing_file(self):
        self.assertEqual(read_file_lines("missing_file.log"), [])
        self.assertEqual(tail_file("missing_file.log"), [])

if __name__ == '__main__':
    unittest.main()
