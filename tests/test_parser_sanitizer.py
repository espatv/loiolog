import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src_addon/plugin.program.loiolog/resources/lib'))

from parser import classify_severity, extract_timestamp, extract_addons
from sanitizer import sanitize_log_line

class TestParser(unittest.TestCase):
    def test_classify_severity(self):
        self.assertEqual(classify_severity("2023-10-24 10:15:30.123 ERROR: Something failed"), "error")
        self.assertEqual(classify_severity("2023-10-24 10:15:30.123 WARNING: Be careful"), "warning")
        self.assertEqual(classify_severity("2023-10-24 10:15:30.123 DEBUG: Variable x=1"), "debug")
        self.assertEqual(classify_severity("2023-10-24 10:15:30.123 INFO: Started correctly"), "info")
        self.assertEqual(classify_severity("Exception in python script"), "error")
        self.assertEqual(classify_severity("Traceback (most recent call last):"), "error")

    def test_extract_timestamp(self):
        line = "2023-10-24 10:15:30.123 T:12345   ERROR <general>: My error message"
        ts, body = extract_timestamp(line)
        self.assertEqual(ts, "10:15:30")
        self.assertEqual(body, "My error message")

        line_no_ts = "Just a random error message without timestamp"
        ts, body = extract_timestamp(line_no_ts)
        self.assertEqual(ts, "")
        self.assertEqual(body, "Just a random error message without timestamp")

    def test_extract_addons(self):
        line = "2023-10-24 10:15:30.123 T:12345 ERROR: [plugin.video.youtube] failed"
        addons = extract_addons(line)
        self.assertEqual(addons, ["plugin.video.youtube"])


class TestSanitizer(unittest.TestCase):
    def test_sanitize_tokens(self):
        self.assertEqual(sanitize_log_line("URL: https://api.com?access_token=secret123&other=1"),
                         "URL: https://api.com?access_token=***&other=1")
        self.assertEqual(sanitize_log_line("Header Authorization: Bearer mysecrettoken123"),
                         "Header Authorization: Bearer ***")

    def test_sanitize_emails(self):
        self.assertEqual(sanitize_log_line("User test@example.com logged in"),
                         "User ***@***.*** logged in")

    def test_sanitize_ips(self):
        self.assertEqual(sanitize_log_line("Connecting to 192.168.1.100 now"),
                         "Connecting to ***.***.***.*** now")
        self.assertEqual(sanitize_log_line("Localhost is 127.0.0.1"),
                         "Localhost is 127.0.0.1") # Exception

    def test_sanitize_macs(self):
        self.assertEqual(sanitize_log_line("Device MAC is 00:1A:2B:3C:4D:5E on network"),
                         "Device MAC is XX:XX:XX:XX:XX:XX on network")

    def test_disabled_sanitization(self):
        self.assertEqual(sanitize_log_line("Token access_token=secret", is_enabled=False),
                         "Token access_token=secret")

if __name__ == '__main__':
    unittest.main()
