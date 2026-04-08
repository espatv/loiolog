import unittest
import sys
import os
import urllib.request
import threading
import time

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src_addon/plugin.program.loiolog/resources/lib'))

from network import serve_log_on_network

class TestNetwork(unittest.TestCase):
    def test_serve_log_on_network(self):
        content = "Line 1\nLine 2 ERROR\nLine 3"
        port = 8999 # Use non-standard port for test to avoid conflicts

        try:
            local_ip, thread, server = serve_log_on_network(content, port=port)
        except Exception as e:
            self.fail(f"Failed to start server: {e}")

        # Allow server to start
        time.sleep(0.1)

        try:
            url = f"http://127.0.0.1:{port}"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=2) as response:
                html = response.read().decode('utf-8')
                self.assertIn("Line 2 ERROR", html)
                self.assertIn("LoioLog", html)
        finally:
            if server:
                server.shutdown()
                server.server_close()

if __name__ == '__main__':
    unittest.main()
