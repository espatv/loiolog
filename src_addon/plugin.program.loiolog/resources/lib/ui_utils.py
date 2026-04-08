# -*- coding: utf-8 -*-
"""
UI Utilities for LoioLog.
Provides custom dialogs, such as the QR Code viewer.
"""
import xbmc
import xbmcgui
import xbmcvfs
import urllib.request
import urllib.error
import urllib.parse
import os

class QRCodeDialog(xbmcgui.WindowDialog):
    """
    A full-screen modal dialog that displays a QR Code for a given URL.
    Blocks execution until the user dismisses it.
    """
    def __init__(self, url, message, temp_img_path):
        super(QRCodeDialog, self).__init__()
        self.url = url
        self.message = message
        self.temp_img_path = temp_img_path

        # Dimensions
        self.width = 1280
        self.height = 720
        self.qr_size = 400

        # Calculate center
        center_x = (self.width - self.qr_size) // 2
        center_y = (self.height - self.qr_size) // 2

        # Background
        self.bg = xbmcgui.ControlImage(0, 0, self.width, self.height, 'DefaultPicture.png', colorDiffuse='0xFF1a1a2e')
        self.addControl(self.bg)

        # Message label
        self.label_msg = xbmcgui.ControlLabel(
            0, center_y - 60, self.width, 50,
            self.message,
            alignment=2, # Center horizontally
            font='font14'
        )
        self.addControl(self.label_msg)

        # URL label
        self.label_url = xbmcgui.ControlLabel(
            0, center_y + self.qr_size + 20, self.width, 50,
            self.url,
            alignment=2,
            font='font13',
            textColor='0xFFe0e0e0'
        )
        self.addControl(self.label_url)

        # Action hint label
        self.label_hint = xbmcgui.ControlLabel(
            0, self.height - 80, self.width, 50,
            "Press Back / ESC to close",
            alignment=2,
            font='font12',
            textColor='0xFFaaaaaa'
        )
        self.addControl(self.label_hint)

        # QR Image (will set texture after init)
        self.qr_image = xbmcgui.ControlImage(center_x, center_y, self.qr_size, self.qr_size, self.temp_img_path)
        self.addControl(self.qr_image)

    def onAction(self, action):
        # 10=ESC, 92=Back
        if action.getId() in (10, 92):
            self.close()

def show_qr_code(url, message):
    """
    Fetches a QR code for the given URL and displays it in a blocking dialog.
    """
    # Use api.qrserver.com to generate the QR code
    encoded_url = urllib.parse.quote(url)
    api_url = f"https://api.qrserver.com/v1/create-qr-code/?size=400x400&data={encoded_url}"

    # Save to temp path
    temp_dir = xbmcvfs.translatePath("special://temp/")
    img_path = os.path.join(temp_dir, "loiolog_qr.png")

    try:
        urllib.request.urlretrieve(api_url, img_path)
    except Exception as e:
        xbmcgui.Dialog().ok("Error", f"Failed to generate QR Code:\n{e}")
        return False

    dialog = QRCodeDialog(url, message, img_path)
    dialog.doModal()
    del dialog

    # Cleanup
    if os.path.exists(img_path):
        try:
            os.remove(img_path)
        except Exception:
            pass

    return True
