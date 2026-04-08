NOTIFICATION_INFO = 'info'
NOTIFICATION_WARNING = 'warning'
NOTIFICATION_ERROR = 'error'

class Dialog:
    def ok(self, heading, line1, line2='', line3=''):
        print(f"Dialog.ok: {heading} - {line1}")
        return True

    def textviewer(self, heading, text):
        print(f"Dialog.textviewer: {heading}")
        return True

    def select(self, heading, list):
        print(f"Dialog.select: {heading} (returning 0)")
        return 0 if list else -1

    def browse(self, type, heading, shares, mask='', useThumbs=False, defaultt='', defaultt2=''):
        print(f"Dialog.browse: {heading} (returning '/tmp')")
        return "/tmp"

    def notification(self, heading, message, icon=NOTIFICATION_INFO, time=5000, sound=True):
        print(f"Dialog.notification: {heading} - {message}")

    def multiselect(self, heading, list):
        print(f"Dialog.multiselect: {heading} (returning [0])")
        return [0] if list else []

    def yesno(self, heading, line1, line2='', line3='', nolabel='', yeslabel=''):
        print(f"Dialog.yesno: {heading} - {line1}")
        return True # Always simulate yes

class ListItem:
    def __init__(self, label='', label2='', path=''):
        self.label = label
        self.properties = {}
        self.art = {}
        self.info = {}

    def setArt(self, art):
        self.art = art

    def setInfo(self, type, infoLabels):
        self.info = infoLabels

    def setProperty(self, key, value):
        self.properties[key] = value

class WindowDialog:
    def __init__(self):
        self.controls = []

    def addControl(self, control):
        self.controls.append(control)

    def doModal(self):
        print("WindowDialog.doModal called")

    def close(self):
        print("WindowDialog.close called")

class ControlImage:
    def __init__(self, x, y, width, height, filename, colorDiffuse=None):
        self.filename = filename

class ControlLabel:
    def __init__(self, x, y, width, height, label, alignment=0, font='', textColor=''):
        self.label = label
