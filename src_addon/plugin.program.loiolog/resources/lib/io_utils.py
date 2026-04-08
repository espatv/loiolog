# -*- coding: utf-8 -*-
"""
Efficient I/O utilities for Kodi logs.
Features tailing mechanism for large files to prevent memory bloat.
"""
import os
import xbmcvfs

def get_log_path():
    """Get the active Kodi log path."""
    candidates = [
        xbmcvfs.translatePath("special://logpath/kodi.log"),
        xbmcvfs.translatePath("special://temp/kodi.log"),
        xbmcvfs.translatePath("special://home/kodi.log"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return candidates[0]

def get_old_log_path():
    """Get the old Kodi log path."""
    candidates = [
        xbmcvfs.translatePath("special://logpath/kodi.old.log"),
        xbmcvfs.translatePath("special://temp/kodi.old.log"),
        xbmcvfs.translatePath("special://home/kodi.old.log"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return candidates[0]

def read_file_lines(path):
    """Read all lines from a file. Returns [] if missing or unreadable."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as fh:
            return fh.readlines()
    except OSError:
        return []

def tail_file(path, num_lines=1000):
    """
    Efficiently read the last N lines of a file.
    Does not load the whole file into memory.
    """
    if not os.path.exists(path):
        return []

    try:
        with open(path, 'rb') as f:
            f.seek(0, 2)
            file_size = f.tell()
            if file_size == 0:
                return []

            block_size = 8192
            blocks = []
            lines_found = 0
            position = file_size

            # We need num_lines + 1 newlines to get exactly num_lines
            # if the file ends with a newline
            while position > 0 and lines_found <= num_lines:
                read_size = min(block_size, position)
                position -= read_size
                f.seek(position)
                block = f.read(read_size)
                lines_found += block.count(b'\n')
                blocks.insert(0, block)

            content = b''.join(blocks)
            lines = content.split(b'\n')

            # Remove the last element if it's empty (because of trailing newline)
            if lines and not lines[-1]:
                lines.pop()

            # If we over-read, take the exact tail
            if len(lines) > num_lines:
                lines = lines[-num_lines:]

            # Decode to string and append newline to match standard readlines behavior
            return [line.decode('utf-8', errors='replace') + '\n' for line in lines]
    except OSError:
        return []

def read_log_lines():
    """Read all lines from the active Kodi log."""
    return read_file_lines(get_log_path())
