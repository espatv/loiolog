import logging
import json

class Monitor:
    def __init__(self):
        pass

def executeJSONRPC(json_str):
    request = json.loads(json_str)
    if request.get("method") == "Settings.SetSettingValue":
        return json.dumps({"result": True})
    return "{}"

def executebuiltin(command):
    logging.info(f"xbmc.executebuiltin called with: {command}")

def getCondVisibility(condition):
    return False

def getInfoLabel(label):
    return f"mock_{label}"

def sleep(ms):
    pass
