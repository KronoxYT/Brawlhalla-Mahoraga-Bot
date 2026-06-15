#!/usr/bin/env python3
"""Helper script for Wayland screen capture via xdg-desktop-portal.
Called by screen_capture.py as a subprocess.
"""
import gi
gi.require_version('Gio', '2.0')
gi.require_version('GLib', '2.0')
from gi.repository import Gio, GLib
import os
import sys
import urllib.parse

SAVE_PATH = '/tmp/bot_screen.png'
screenshot_path = None
loop = GLib.MainLoop()

def on_response(conn, sender, path, interface, signal, params, user_data):
    global screenshot_path
    response, results = params
    if response == 0 and 'uri' in results:
        uri = results['uri']
        screenshot_path = urllib.parse.unquote(uri.replace('file://', ''))
    loop.quit()

bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)

result = bus.call_sync(
    'org.freedesktop.portal.Desktop',
    '/org/freedesktop/portal/desktop',
    'org.freedesktop.portal.Screenshot',
    'Screenshot',
    GLib.Variant('(sa{sv})', ('', {'interactive': GLib.Variant('b', False)})),
    GLib.VariantType('(o)'),
    Gio.DBusCallFlags.NONE,
    -1,
    None
)
request_path = result.get_child_value(0).get_string()

bus.signal_subscribe(
    'org.freedesktop.portal.Desktop',
    'org.freedesktop.portal.Request',
    'Response',
    request_path,
    None, 0,
    on_response, None
)

GLib.timeout_add(5000, lambda: (loop.quit(), False)[1])
loop.run()

if screenshot_path and os.path.exists(screenshot_path):
    import shutil
    shutil.copy2(screenshot_path, SAVE_PATH)
    print(SAVE_PATH)
    sys.exit(0)
else:
    print('ERROR', file=sys.stderr)
    sys.exit(1)
