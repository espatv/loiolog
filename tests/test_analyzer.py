import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src_addon/plugin.program.loiolog/resources/lib'))

from analyzer import analyze_log_stats, compare_errors

class TestAnalyzer(unittest.TestCase):
    def test_analyze_log_stats(self):
        lines = [
            "2023-10-24 10:15:30.123 ERROR: [plugin.video.youtube] Database is locked",
            "2023-10-24 10:15:31.123 WARNING: [plugin.video.youtube] Connection timed out",
            "2023-10-24 10:15:32.123 INFO: [script.module.requests] Loaded",
            "2023-10-24 10:15:33.123 ERROR: Failed to play video"
        ]

        stats = analyze_log_stats(lines)

        self.assertEqual(stats['total'], 4)
        self.assertEqual(stats['severities']['error'], 2)
        self.assertEqual(stats['severities']['warning'], 1)
        self.assertEqual(stats['severities']['info'], 1)

        self.assertEqual(stats['patterns']['database_lock'], 1)
        self.assertEqual(stats['patterns']['timeout'], 1)
        self.assertEqual(stats['patterns']['playback_failed'], 1)
        self.assertEqual(stats['patterns']['missing_dependency'], 0)

        # Check top addons
        addon_dict = dict(stats['top_addons'])
        self.assertEqual(addon_dict['plugin.video.youtube'], 2)
        self.assertEqual(addon_dict['script.module.requests'], 1)

    def test_compare_errors(self):
        old_lines = [
            "2023-10-23 10:15:30.123 ERROR: Old error 1",
            "2023-10-23 10:15:31.123 ERROR: Persistent error",
            "2023-10-23 10:15:32.123 INFO: Some info"
        ]

        current_lines = [
            "2023-10-24 10:15:30.123 ERROR: Persistent error",
            "2023-10-24 10:15:31.123 ERROR: New error 1",
            "2023-10-24 10:15:32.123 ERROR: New error 2"
        ]

        new_errors = compare_errors(current_lines, old_lines)

        self.assertEqual(len(new_errors), 2)
        # Assuming our simple 23-char slice parser logic works:
        self.assertTrue(any("New error 1" in e for e in new_errors))
        self.assertTrue(any("New error 2" in e for e in new_errors))
        self.assertFalse(any("Persistent error" in e for e in new_errors))

if __name__ == '__main__':
    unittest.main()
