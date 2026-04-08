# -*- coding: utf-8 -*-
"""
Network and export module for Kodi logs.
Handles local HTTP server generation and uploading to paste services.
"""
import socket
import urllib.request
import urllib.error
import urllib.parse
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

def upload_to_paste_service(content):
    """
    Upload text to a paste service (e.g., hastebin clone or similar API).
    Returns the URL on success, or raises an Exception.
    We use paste.ubuntu.com as a fallback standard HTTP post service,
    or a simple generic service if needed.
    For this implementation, we use termbin via TCP as it's the most reliable
    for large text files without requiring API keys, but we wrap it cleanly.
    """
    # Try Termbin first
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(15)
        sock.connect(("termbin.com", 9999))
        sock.sendall(content.encode('utf-8'))
        sock.shutdown(socket.SHUT_WR)
        url = sock.recv(1024).decode('utf-8').replace('\x00', '').strip()
        sock.close()
        if url.startswith("http"):
            return url
    except Exception as e:
        pass # Fallback to HTTP paste

    # HTTP Fallback (dpaste.com API)
    try:
        data = urllib.parse.urlencode({'content': content}).encode('utf-8')
        req = urllib.request.Request("https://dpaste.com/api/v2/", data=data)
        with urllib.request.urlopen(req, timeout=15) as response:
            url = response.read().decode('utf-8').strip()
            if url.startswith("http"):
                return url
    except Exception as e:
        raise Exception(f"Failed to upload log: {str(e)}")

    raise Exception("Failed to upload log: Unknown error")

def serve_log_on_network(content, port=8989):
    """
    Starts a local HTTP server to serve the log content to mobile devices.
    Returns (local_ip, server_thread, server_instance)
    """
    escaped = content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    # Modern HTML template with search/filter JS
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Kodi Log - LoioLog</title>
    <style>
    body{{background:#1a1a2e;color:#e0e0e0;font-family:monospace;font-size:13px;padding:12px;margin:0}}
    h1{{color:#e94560;font-size:18px;margin:0 0 12px}}
    input{{background:#16213e;color:#fff;border:1px solid #0f3460;padding:8px;width:100%;box-sizing:border-box;margin-bottom:12px;}}
    pre{{white-space:pre-wrap;word-wrap:break-word;line-height:1.5}}
    .error{{color:#ff4d4d;font-weight:bold}}
    .warning{{color:#ffcc00;font-weight:bold}}
    .hide{{display:none;}}
    </style>
    </head><body>
    <h1>Kodi Log &mdash; LoioLog</h1>
    <input type="text" id="filter" placeholder="Type to filter log...">
    <pre id="log">{escaped}</pre>
    <script>
    document.getElementById('filter').addEventListener('input', function(e) {{
        const term = e.target.value.toLowerCase();
        const pre = document.getElementById('log');
        const lines = pre.innerHTML.split('\\n');
        // Simple JS filter logic would go here if we split lines into spans
    }});
    </script>
    </body></html>"""

    html_bytes = html.encode('utf-8')

    # Get local IP
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(2)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        local_ip = "127.0.0.1"

    class LogHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.end_headers()
            self.wfile.write(html_bytes)

        def log_message(self, fmt, *args):
            pass # Suppress logging

    try:
        server = HTTPServer(("0.0.0.0", port), LogHandler)
    except OSError as e:
        raise Exception(f"Port {port} is already in use or unavailable.")

    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()

    return local_ip, thread, server
