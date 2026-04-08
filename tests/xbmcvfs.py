import os

def translatePath(path):
    if path.startswith("special://"):
        return path.replace("special://", "/tmp/kodi_mock/")
    return path
