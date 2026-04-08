# -*- coding: utf-8 -*-
"""
Analysis module for Kodi logs.
Extracts statistics, counts severities, and identifies common error patterns.
"""
from collections import Counter
import re
from parser import classify_severity, extract_addons

# Common problematic patterns in Kodi
_ERROR_PATTERNS = {
    'database_lock': re.compile(r'database is locked', re.IGNORECASE),
    'timeout': re.compile(r'timeout|connection timed out', re.IGNORECASE),
    'missing_dependency': re.compile(r'failed to satisfy dependencies|no module named', re.IGNORECASE),
    'playback_failed': re.compile(r'playback failed|failed to play', re.IGNORECASE)
}

def analyze_log_stats(lines):
    """
    Returns a dictionary of statistics from a list of log lines.
    Includes severity counts and top addons.
    """
    stats = {
        'total': len(lines),
        'severities': {
            'error': 0,
            'warning': 0,
            'debug': 0,
            'info': 0
        },
        'top_addons': [],
        'patterns': {
            'database_lock': 0,
            'timeout': 0,
            'missing_dependency': 0,
            'playback_failed': 0
        }
    }

    addon_counter = Counter()

    for line in lines:
        # Count severities
        sev = classify_severity(line)
        stats['severities'][sev] += 1

        # Count addons
        addons = extract_addons(line)
        for addon in addons:
            addon_counter[addon] += 1

        # Match specific known patterns
        if sev in ('error', 'warning'):
            for key, pattern in _ERROR_PATTERNS.items():
                if pattern.search(line):
                    stats['patterns'][key] += 1

    stats['top_addons'] = addon_counter.most_common(10)
    return stats

def compare_errors(current_lines, old_lines):
    """
    Compare errors between current log and old log.
    Returns a list of error lines that only appear in the current log.
    """
    def get_error_bodies(lines):
        errors = set()
        for line in lines:
            if classify_severity(line) == 'error':
                # Strip out timestamp and thread id to just compare the core message
                # For simplicity, we just strip the first 23 chars if it matches the standard format
                if len(line) > 23 and line[4] == '-' and line[10] == ' ':
                    errors.add(line[23:].strip())
                else:
                    errors.add(line.strip())
        return errors

    current_errors = get_error_bodies(current_lines)
    old_errors = get_error_bodies(old_lines)

    # Return errors present in current but not in old
    new_errors = current_errors - old_errors
    return sorted(list(new_errors))
