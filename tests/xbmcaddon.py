class Addon:
    def __init__(self, id=None):
        self.id = id or 'plugin.program.loiolog'
        self.settings = {}

    def getAddonInfo(self, info):
        if info == 'name': return 'LoioLog'
        if info == 'version': return '1.0.0'
        if info == 'path': return '.'
        return ''

    def getLocalizedString(self, string_id):
        return f"str_{string_id}"

    def getSetting(self, setting_id):
        return self.settings.get(setting_id, '')

    def setSetting(self, setting_id, value):
        self.settings[setting_id] = str(value)
