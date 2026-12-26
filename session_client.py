"""Exercise the actual Maliit keyboard in a disposable KWin compositor."""
import os
from pathlib import Path
import subprocess

import dbus
from PyQt6.QtGui import QImage
from PyQt6.QtCore import Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QLineEdit
from Xlib import X, display
from Xlib.ext import xtest

home = Path.home()
if (not str(home).startswith('/tmp/maliit-eval-') or os.environ.get('DISPLAY')
        or str(home) != os.environ['XDG_RUNTIME_DIR']):
    raise SystemExit('Only run through test-session')
screen = os.environ['TEST_DISPLAY']
if not screen.startswith(':') or int(screen[1:]) < 99:
    raise SystemExit('Expected Xvfb')
x = display.Display(screen)
root = x.screen().root
bus = dbus.SessionBus()
app = QApplication([])
wait = QTest.qWait
controls = []


class Edit(QLineEdit):
    def keyPressEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            controls.append(event.key())
        super().keyPressEvent(event)


def snap(name):
    wait(250)
    data = root.get_image(0, 0, 1429, 857, X.ZPixmap, 0xffffffff)
    image = QImage(data.data, 1429, 857, QImage.Format.Format_RGB32)
    image.save(str(home / (name + '.png')))


def click(left, top, delay=300):
    xtest.fake_input(x, X.MotionNotify, x=left, y=top)
    x.sync()
    wait(85)
    for event in (X.ButtonPress, X.ButtonRelease):
        xtest.fake_input(x, event, 1)
        x.sync()
        wait(85)
    wait(delay)


def typeword(word):
    for c in word:
        for row, left, top in [('qwertyuiop', 75, 604), ('asdfghjkl', 145, 674),
                               ('zxcvbnm', 287, 744)]:
            if c in row:
                click(left + 142 * row.index(c), top)
                break
    wait(400)


def switch(desktop, expect_desktop):
    subprocess.run(['kwriteconfig6', '--notify', '--file', 'kwinrc', '--group',
                    'Wayland', '--key', 'InputMethod', str(desktop)], check=True)
    wait(3000)
    assert bus.name_has_owner('org.fcitx.Fcitx5') == expect_desktop


def activate(widget):
    widget.resize(500, 60)
    widget.show()
    widget.setFocus()
    wait(900)
    app.inputMethod().show()
    force()
    wait(1700)
    assert widget.hasFocus()


def force():
    vk = bus.get_object('org.kde.KWin', '/VirtualKeyboard')
    dbus.Interface(vk, 'org.kde.kwin.VirtualKeyboard').forceActivate()


field = Edit()
activate(field)
switch(home / '.local/share/applications/tablet-maliit-fcitx5.desktop', False)
activate(field)
if os.getenv('TEST_APPS'):
    import app_checks
    field.hide()
    app_checks.run(os.environ['TEST_APPS'].split(), x, wait, snap, click, typeword, force)
    print('APP RUN FINISHED')
    raise SystemExit
snap('start')
click(959, 541)
click(1040, 541)
assert controls == [Qt.Key.Key_C, Qt.Key.Key_B], controls
click(90, 540, 1000)
typeword('nihax')
click(1291, 745)
typeword('o')
snap('pinyin')
click(215, 541, 600)
assert field.text() == '你好', field.text()
click(149, 540, 900)
typeword('kana')
click(1383, 541, 500)
snap('katakana')
click(1350, 817, 600)
assert field.text() == '你好カナ', field.text()
typeword('kana')
click(1318, 541, 500)
click(1350, 817, 600)
assert field.text() == '你好カナかな', field.text()
snap('mixed')
print('Committed', field.text())
field.hide()
wait(500)
protected = QLineEdit()
protected.setEchoMode(QLineEdit.EchoMode.Password)
activate(protected)
click(90, 540, 600)
typeword('kana')
assert protected.text() == 'kana'
protected.hide()
wait(500)
activate(field)
click(36, 540)
typeword('test')
assert field.text() == '你好カナかなtest', field.text()
switch('/usr/share/applications/org.fcitx.Fcitx5.desktop', True)
assert not dbus.Interface(bus.get_object('org.kde.KWin', '/VirtualKeyboard'),
                          'org.freedesktop.DBus.Properties').Get('org.kde.kwin.VirtualKeyboard', 'visible')
print('PASS')
