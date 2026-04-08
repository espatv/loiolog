# -*- coding: utf-8 -*-
"""
LoioLog — Advanced Kodi log manager.

Author: loioloio
License: GPL-2.0-or-later
"""
import sys
import os
import re
import json
import time
import base64
import urllib.parse

import xbmc
import xbmcgui
import xbmcplugin
import xbmcaddon
import xbmcvfs

# Add lib directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'resources', 'lib'))

from parser import classify_severity, extract_timestamp
from sanitizer import sanitize_log_line
from io_utils import get_log_path, get_old_log_path, read_file_lines, tail_file, read_log_lines
from analyzer import analyze_log_stats, compare_errors
from network import upload_to_paste_service, serve_log_on_network
from ui_utils import show_qr_code

_ADDON = xbmcaddon.Addon()
_ADDON_NAME = _ADDON.getAddonInfo("name")

def _T(string_id):
    """Return the localized string for the given ID."""
    return _ADDON.getLocalizedString(string_id)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _u(**kwargs):
    """Build a plugin URL from keyword arguments."""
    return sys.argv[0] + "?" + urllib.parse.urlencode(kwargs)

def _is_sanitize_enabled():
    return _ADDON.getSetting("sanitize_enabled") == "true"

def _is_reverse_enabled():
    return _ADDON.getSetting("reverse_log") == "true"

def _get_filter_term():
    term = _ADDON.getSetting("filter_term").strip()
    return term.lower() if term else ""

def _copy_to_clipboard(text):
    """Copy text to the system clipboard. Returns True on success."""
    import subprocess
    try:
        if sys.platform == 'win32':
            subprocess.Popen(['clip'], stdin=subprocess.PIPE).communicate(text.encode('utf-8'))
        elif sys.platform == 'darwin':
            subprocess.Popen(['pbcopy'], stdin=subprocess.PIPE).communicate(text.encode('utf-8'))
        else:
            try:
                subprocess.Popen(['xclip', '-selection', 'clipboard'], stdin=subprocess.PIPE).communicate(text.encode('utf-8'))
            except FileNotFoundError:
                subprocess.Popen(['xsel', '--clipboard', '--input'], stdin=subprocess.PIPE).communicate(text.encode('utf-8'))
        return True
    except Exception:
        return False

# ---------------------------------------------------------------------------
# Text views
# ---------------------------------------------------------------------------

def _view_filtered_log():
    lines = tail_file(get_log_path(), 5000) # Only load last 5000 lines for memory efficiency
    if not lines:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32100))
        return
    term = _get_filter_term()
    if term:
        filtered = [sanitize_log_line(l.rstrip(), _is_sanitize_enabled()) for l in lines if term in l.lower()]
        if not filtered:
            xbmcgui.Dialog().ok(_ADDON_NAME, _T(32107).format(term))
            return
        filtered = filtered[-100:]
    else:
        filtered = [sanitize_log_line(l.rstrip(), _is_sanitize_enabled()) for l in lines[-100:]]

    if _is_reverse_enabled():
        filtered.reverse()
    text = "\n".join(filtered)
    title = _T(32010).format(term) if term else _T(32011)
    xbmcgui.Dialog().textviewer(title, text)

def _view_full_log():
    lines = read_log_lines()
    if not lines:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32100))
        return
    text = "".join(sanitize_log_line(l, _is_sanitize_enabled()) for l in (reversed(lines) if _is_reverse_enabled() else lines))
    xbmcgui.Dialog().textviewer(_T(32013), text)

def _view_errors_only():
    lines = tail_file(get_log_path(), 5000)
    if not lines:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32100))
        return
    error_lines = [
        sanitize_log_line(l.rstrip(), _is_sanitize_enabled()) for l in lines
        if classify_severity(l) in ('error', 'warning')
    ]
    if not error_lines:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32101))
        return
    if _is_reverse_enabled():
        error_lines.reverse()
    text = "\n".join(error_lines[-100:])
    xbmcgui.Dialog().textviewer(_T(32014), text)

def _search_log():
    kb = xbmc.Keyboard('', _T(32106))
    kb.doModal()
    if not kb.isConfirmed() or not kb.getText().strip():
        return
    raw_term = kb.getText().strip()
    term = raw_term.lower()
    lines = read_log_lines()
    if not lines:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32100))
        return
    matches = [sanitize_log_line(l.rstrip(), _is_sanitize_enabled()) for l in lines if term in l.lower()]
    if not matches:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32107).format(raw_term))
        return
    if _is_reverse_enabled():
        matches.reverse()
    header = _T(32108).format(len(matches), raw_term)
    xbmcgui.Dialog().textviewer(header, "\n".join(matches[-100:]))

# ---------------------------------------------------------------------------
# Visual viewer
# ---------------------------------------------------------------------------

def _format_visual_item(line):
    sanitized = sanitize_log_line(line.rstrip(), _is_sanitize_enabled())
    sev = classify_severity(sanitized)
    ts, body = extract_timestamp(sanitized)
    label_text = (body[:117] + "...") if len(body) > 120 else body

    if sev == 'error':
        label = "[COLOR red][B]X[/B][/COLOR] "
        if ts: label += f"[COLOR grey]{ts}[/COLOR] "
        label += f"[COLOR red]{label_text}[/COLOR]"
        icon = 'DefaultIconError.png'
    elif sev == 'warning':
        label = "[COLOR yellow][B]![/B][/COLOR] "
        if ts: label += f"[COLOR grey]{ts}[/COLOR] "
        label += f"[COLOR yellow]{label_text}[/COLOR]"
        icon = 'DefaultIconWarning.png'
    elif sev == 'debug':
        label = "[COLOR grey]- "
        if ts: label += f"{ts} "
        label += f"{label_text}[/COLOR]"
        icon = 'DefaultIconInfo.png'
    else:
        label = "[COLOR white]-[/COLOR] "
        if ts: label += f"[COLOR grey]{ts}[/COLOR] "
        label += f"{label_text}"
        icon = 'DefaultIconInfo.png'

    li = xbmcgui.ListItem(label=label)
    li.setArt({'icon': icon})
    li.setInfo('video', {'plot': sanitized})
    return li, sanitized

def _view_visual_log():
    log_path = get_log_path()
    if not os.path.exists(log_path):
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32100))
        return

    filter_term = _get_filter_term()
    opts = [_T(32103), _T(32104), _T(32105)]
    if filter_term:
        opts.append(_T(32110).format(filter_term))
    opts.append(_T(32111))
    sel = xbmcgui.Dialog().select(_T(32109), opts)
    if sel < 0:
        return

    # Use tail_file to be efficient
    lines_needed = 200 if sel == 2 else 5000
    all_lines = tail_file(log_path, lines_needed)

    if sel == 0: lines = all_lines[-50:]
    elif sel == 1: lines = all_lines[-100:]
    elif sel == 2: lines = all_lines[-200:]
    elif filter_term and sel == 3: lines = [l for l in all_lines if filter_term in l.lower()][-100:]
    else: lines = [l for l in all_lines if classify_severity(l) == 'error'][-100:]

    if not lines:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32112))
        return

    if _is_reverse_enabled():
        lines.reverse()

    h = int(sys.argv[1])
    for raw in lines:
        li, sanitized = _format_visual_item(raw)
        encoded = base64.b64encode(sanitized.encode('utf-8')).decode('ascii')
        xbmcplugin.addDirectoryItem(handle=h, url=_u(action="show_line_detail", data=encoded), listitem=li, isFolder=False)
    xbmcplugin.endOfDirectory(h)

def _show_line_detail(data):
    try:
        line = base64.b64decode(data).decode('utf-8')
        xbmcgui.Dialog().textviewer(_T(32113), line)
    except Exception:
        xbmcgui.Dialog().ok(_T(32222), _T(32114))

# ---------------------------------------------------------------------------
# Analysis & Export Actions
# ---------------------------------------------------------------------------

def _log_stats():
    lines = read_log_lines()
    if not lines:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32100))
        return

    stats = analyze_log_stats(lines)

    msg = f"[B]{_T(32160)}[/B]\n\n"
    msg += _T(32161).format(stats['total']) + "\n"
    msg += f"[COLOR red]{_T(32162).format(stats['severities']['error'])}[/COLOR]\n"
    msg += f"[COLOR yellow]{_T(32163).format(stats['severities']['warning'])}[/COLOR]\n"
    msg += f"[COLOR grey]{_T(32164).format(stats['severities']['debug'])}[/COLOR]\n"
    msg += _T(32165).format(stats['severities']['info']) + "\n"

    if stats['top_addons']:
        msg += f"\n[B]{_T(32166)}[/B]\n"
        for name, count in stats['top_addons']:
            msg += f"  {name}: {count:,}\n"

    xbmcgui.Dialog().textviewer(_T(32160), msg)

def _compare_logs():
    log_path = get_log_path()
    old_path = get_old_log_path()
    if not os.path.exists(log_path) or not os.path.exists(old_path):
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32170))
        return

    current_lines = read_file_lines(log_path)
    old_lines = read_file_lines(old_path)

    new_errors = compare_errors(current_lines, old_lines)

    msg = f"[B]{_T(32172)}[/B]\n\n"
    if new_errors:
        for err in new_errors[:50]:
            sanitized = sanitize_log_line(err, _is_sanitize_enabled())
            truncated = (sanitized[:120] + "...") if len(sanitized) > 120 else sanitized
            msg += f"[COLOR red]- {truncated}[/COLOR]\n"
    else:
        msg += _T(32173)

    xbmcgui.Dialog().textviewer(_T(32171), msg)

def _upload_log():
    opts = [_T(32276), _T(32277)]
    sel = xbmcgui.Dialog().select(_T(32275), opts)
    if sel < 0:
        return
    path = get_log_path() if sel == 0 else get_old_log_path()
    lines = tail_file(path, 15000)
    if not lines:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32100))
        return

    content = "".join(sanitize_log_line(l, _is_sanitize_enabled()) for l in lines)
    xbmcgui.Dialog().notification(_ADDON_NAME, _T(32271), xbmcgui.NOTIFICATION_INFO, 2000)

    try:
        url = upload_to_paste_service(content)
        _copy_to_clipboard(url)
        if xbmcgui.Dialog().yesno(_T(32278), _T(32272).format(url) + "\n\nShow QR Code?"):
            show_qr_code(url, "Scan QR Code to open the log")
    except Exception as exc:
        xbmcgui.Dialog().ok(_T(32222), _T(32273).format(exc))

def _serve_network():
    lines = read_log_lines()
    if not lines:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32100))
        return
    content = "".join(sanitize_log_line(l, _is_sanitize_enabled()) for l in lines)

    try:
        local_ip, thread, server = serve_log_on_network(content)
        url = f"http://{local_ip}:8989"
        _copy_to_clipboard(url)
        if xbmcgui.Dialog().yesno(_T(32310), _T(32311).format(url) + "\n\nShow QR Code?"):
            show_qr_code(url, "Scan QR Code to open the log on your network")
        server.shutdown()
    except Exception as e:
        xbmcgui.Dialog().ok(_T(32222), str(e))

def _export_log():
    lines = read_log_lines()
    if not lines:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32100))
        return

    filter_term = _get_filter_term()
    filter_label = filter_term if filter_term else "addon"
    opts = [_T(32130).format(filter_label), _T(32131), _T(32132)]
    sel = xbmcgui.Dialog().select(_T(32133), opts)
    if sel < 0:
        return

    if sel == 0:
        if filter_term: filtered = [sanitize_log_line(l, _is_sanitize_enabled()) for l in lines if filter_term in l.lower()]
        else: filtered = [sanitize_log_line(l, _is_sanitize_enabled()) for l in lines[-200:]]
        suffix = filter_term if filter_term else "filtered"
    elif sel == 1:
        filtered = [sanitize_log_line(l, _is_sanitize_enabled()) for l in lines]
        suffix = "full"
    else:
        filtered = [sanitize_log_line(l, _is_sanitize_enabled()) for l in lines if classify_severity(l) in ('error', 'warning')]
        suffix = "errors"

    if not filtered:
        xbmcgui.Dialog().ok(_ADDON_NAME, _T(32134))
        return

    dest_dir = xbmcgui.Dialog().browse(3, _T(32135), 'files')
    if not dest_dir:
        return

    ts = time.strftime("%Y%m%d_%H%M%S")
    fname = f"kodi_log_{suffix}_{ts}.txt"
    dest = os.path.join(dest_dir, fname) if os.path.isdir(dest_dir) else (dest_dir if dest_dir.lower().endswith('.txt') else dest_dir + '.txt')

    try:
        with open(dest, 'w', encoding='utf-8') as fh:
            fh.write(_T(32136).format(_ADDON_NAME, time.strftime('%d/%m/%Y %H:%M:%S')) + "\n")
            fh.write(_T(32137).format(opts[sel]) + "\n")
            fh.write(_T(32138).format(len(filtered)) + "\n")
            fh.write("=" * 60 + "\n\n")
            fh.writelines(filtered)
        xbmcgui.Dialog().ok(_T(32139), _T(32140).format(dest, len(filtered)))
    except OSError as exc:
        xbmcgui.Dialog().ok(_T(32222), _T(32141).format(exc))

# ---------------------------------------------------------------------------
# Menu and Router
# ---------------------------------------------------------------------------

def _add_menu_item(h, label, action, icon='DefaultIconInfo.png', plot="", is_folder=False, color=None):
    display = f"[COLOR {color}]{label}[/COLOR]" if color else label
    li = xbmcgui.ListItem(label=display)
    li.setArt({'icon': icon})
    if plot: li.setInfo('video', {'plot': plot})
    xbmcplugin.addDirectoryItem(handle=h, url=_u(action=action), listitem=li, isFolder=is_folder)

def _add_separator(h, label):
    li = xbmcgui.ListItem(label=f"[COLOR gold][B]── {label} ──[/B][/COLOR]")
    li.setProperty("IsPlayable", "false")
    xbmcplugin.addDirectoryItem(handle=h, url="", listitem=li, isFolder=False)

def _main_menu():
    try:
        h = int(sys.argv[1])
    except IndexError:
        h = 0

    filter_term = _get_filter_term()

    _add_separator(h, _T(32300))
    _add_menu_item(h, _T(32010).format(filter_term) if filter_term else _T(32011), "view_filtered_log", plot=_T(32200))
    _add_menu_item(h, _T(32013), "view_full_log", plot=_T(32204))
    _add_menu_item(h, _T(32014), "view_errors_only", icon='DefaultIconError.png', plot=_T(32205))
    _add_menu_item(h, _T(32012), "view_visual_log", icon='DefaultPicture.png', plot=_T(32203), is_folder=True)

    _add_separator(h, _T(32301))
    _add_menu_item(h, _T(32016), "search_log", plot=_T(32207))

    _add_separator(h, _T(32302))
    _add_menu_item(h, _T(32022), "log_stats", plot=_T(32213))
    _add_menu_item(h, _T(32023), "compare_logs", plot=_T(32214))

    _add_separator(h, _T(32303))
    _add_menu_item(h, _T(32017), "export_log", icon='DefaultAddonService.png', plot=_T(32208))
    _add_menu_item(h, _T(32270), "upload_log", icon='DefaultAddonService.png', plot=_T(32274))
    _add_menu_item(h, _T(32310), "serve_log_network", icon='DefaultAddonService.png', plot=_T(32312))

    xbmcplugin.endOfDirectory(h)

def _router():
    try:
        param_string = sys.argv[2].lstrip('?')
    except IndexError:
        param_string = ""

    params = dict(urllib.parse.parse_qsl(param_string))
    action = params.get("action", "")

    if not action: _main_menu()
    elif action == "view_filtered_log": _view_filtered_log()
    elif action == "view_full_log": _view_full_log()
    elif action == "view_errors_only": _view_errors_only()
    elif action == "view_visual_log": _view_visual_log()
    elif action == "show_line_detail": _show_line_detail(params.get("data", ""))
    elif action == "search_log": _search_log()
    elif action == "log_stats": _log_stats()
    elif action == "compare_logs": _compare_logs()
    elif action == "export_log": _export_log()
    elif action == "upload_log": _upload_log()
    elif action == "serve_log_network": _serve_network()

if __name__ == "__main__":
    _router()
