# -*- coding: utf-8 -*-
"""
Robust Kodi log parsing module.
Extracts timestamps, severity, and components from log lines.
"""
import re

# Standard Kodi log formats
# e.g.: "2023-10-24 10:15:30.123 T:12345   ERROR <general>: My error message"
_KODI_LOG_TAGS = (
    'info <general>:',
    'error <general>:',
    'warning <general>:',
    'debug <general>:',
    'notice <general>:',
)

_SEVERITY_ERROR_TERMS = (' error', 'exception', 'traceback')
_SEVERITY_WARNING_TERMS = ('warning',)
_SEVERITY_DEBUG_TERMS = (' debug',)

_ADDON_NAME_RE = re.compile(r'\[([A-Za-z0-9_.\-]+)\]')

def classify_severity(line):
    """Classify a log line as 'error', 'warning', 'debug' or 'info'."""
    ll = ' ' + line.lower()
    for term in _SEVERITY_ERROR_TERMS:
        if term in ll:
            return 'error'
    for term in _SEVERITY_WARNING_TERMS:
        if term in ll:
            return 'warning'
    for term in _SEVERITY_DEBUG_TERMS:
        if term in ll:
            return 'debug'
    return 'info'

def extract_timestamp(line):
    """Extract (HH:MM:SS, body) from a Kodi log line. Returns ('', line) if no timestamp is found."""
    # Fast check for typical format: 2023-10-24 10:15:30.123
    if len(line) > 23 and line[4] == '-' and line[10] == ' ':
        ts = line[11:19]
        body = line[23:].strip()

        # Strip thread id like "T:12345   "
        if body.startswith("T:"):
            space_idx = body.find(' ')
            if space_idx > 0:
                body = body[space_idx:].strip()

        # Strip general tags
        for tag in _KODI_LOG_TAGS:
            if body.lower().startswith(tag):
                body = body[len(tag):].strip()
                break
        return ts, body
    return "", line

def extract_addons(line):
    """Extract addon names from a log line (e.g. [plugin.video.youtube])."""
    matches = _ADDON_NAME_RE.findall(line)
    return [m for m in matches if '.' in m]
