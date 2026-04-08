# -*- coding: utf-8 -*-
"""
Sanitizer module for Kodi logs.
Strips out sensitive data like tokens, passwords, IPs, MACs, and emails.
"""
import re

_SENSITIVE_PATTERNS = [
    # Auth and tokens
    (re.compile(r'(access_token=)[^&\s]+', re.IGNORECASE), 'token'),
    (re.compile(r'(bearer=)[^&\s]+', re.IGNORECASE), 'token'),
    (re.compile(r'(hdnts=)[^&\s]+', re.IGNORECASE), 'token'),
    (re.compile(r'(token=)[^&\s]+', re.IGNORECASE), 'token'),
    (re.compile(r'(api_key=)[^&\s]+', re.IGNORECASE), 'token'),
    (re.compile(r'(password=)[^&\s]+', re.IGNORECASE), 'token'),
    (re.compile(r'(Authorization:\s*Bearer\s+)\S+', re.IGNORECASE), 'token'),
    (re.compile(r'(client_secret=)[^&\s]+', re.IGNORECASE), 'token'),

    # Emails
    (re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b'), 'email'),

    # MAC addresses (00:1A:2B:3C:4D:5E or 00-1A-2B-3C-4D-5E)
    (re.compile(r'\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b'), 'mac'),

    # IPv4 addresses
    (re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b'), 'ip'),
]

# Exceptions for IPv4 addresses (like localhost or generic kodi versions)
_IP_EXCEPTIONS = {'127.0.0.1', '0.0.0.0', '8.8.8.8'}

def sanitize_log_line(line, is_enabled=True):
    """Mask sensitive tokens in a log line if sanitization is enabled."""
    if not is_enabled:
        return line

    for pattern, ptype in _SENSITIVE_PATTERNS:
        if ptype == 'ip':
            def repl_ip(m):
                val = m.group(0)
                if val in _IP_EXCEPTIONS:
                    return val
                return '***.***.***.***'
            line = pattern.sub(repl_ip, line)
        elif ptype == 'email':
            line = pattern.sub('***@***.***', line)
        elif ptype == 'mac':
            line = pattern.sub('XX:XX:XX:XX:XX:XX', line)
        else:
            line = pattern.sub(lambda m: m.group(1) + '***', line)

    return line
