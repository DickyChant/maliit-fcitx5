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
width, height = int(os.environ['VIEW_WIDTH']), int(os.environ['VIEW_HEIGHT'])
assert (width, height) in ((1429, 857), (857, 1429))
# Key centers for the two fixed Xvfb screens, in logical pixels.
large, small = (77, 57) if width > height else (102, 78)
bar = height - large * 4 - 27
compact_bar = height - small * 4 - 24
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
    data = root.get_image(0, 0, width, height, X.ZPixmap, 0xffffffff)
    image = QImage(data.data, width, height, QImage.Format.Format_RGB32)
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


def typeword(word, key_height=large):
    for c in word:
        for row, offset, bottom in [('qwertyuiop', .5, 3.5), ('asdfghjkl', 1, 2.5),
                                    ('zxcvbnm', 2, 1.5)]:
            if c in row:
                click(round(width / 10 * (offset + row.index(c))), round(height - bottom * key_height))
                break
    wait(400)


def switch(desktop, expect_desktop):
    subprocess.run(['kwriteconfig6', '--notify', '--file', 'kwinrc', '--group',
                    'Wayland', '--key', 'InputMethod', str(desktop)], check=True)
    for _ in range(100):
        wait(100)
        if bus.name_has_owner('org.fcitx.Fcitx5') == expect_desktop:
            break
    wait(1800)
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
wait(1500)
switch(home / '.local/share/applications/tablet-maliit-fcitx5.desktop', False)
activate(field)
if os.getenv('TEST_APPS'):
    import app_checks
    field.hide()
    app_checks.run(os.environ['TEST_APPS'].split(), x, wait, snap, click, typeword, force)
    print('APP RUN FINISHED')
    raise SystemExit
snap('start')
click(width - 470, bar)
click(width - 389, bar)
assert controls == [Qt.Key.Key_C, Qt.Key.Key_B], controls
click(90, bar, 1000)
typeword('nihax')
click(round(width * .91), round(height - 1.5 * large))
typeword('o')
snap('pinyin')
click(215, bar, 600)
assert field.text() == '你好', field.text()
click(149, bar, 900)
typeword('kana')
click(width - 46, bar, 500)
snap('katakana')
click(width - 75, height - 40, 600)
assert field.text() == '你好カナ', field.text()
typeword('kana')
click(width - 111, bar, 500)
click(width - 75, height - 40, 600)
assert field.text() == '你好カナかな', field.text()
snap('mixed')
print('Committed', field.text())
field.hide()
wait(500)
protected = QLineEdit()
protected.setEchoMode(QLineEdit.EchoMode.Password)
activate(protected)
click(90, bar, 600)
typeword('kana')
assert protected.text() == 'kana'
protected.hide()
wait(500)
activate(field)
click(36, bar)
typeword('test')
assert field.text() == '你好カナかなtest', field.text()
# Shrink the keyboard, commit a word and restart the launcher to check persistence.
click(width - 565, bar, 900)
click(90, compact_bar, 800)
typeword('nihao', small)
snap('compact')
click(width // 2, height - 30, 600)
assert field.text().endswith('test你好'), field.text()
switch('/usr/share/applications/org.fcitx.Fcitx5.desktop', True)
switch(home / '.local/share/applications/tablet-maliit-fcitx5.desktop', False)
activate(field)
snap('restored')
typeword('a', small)
assert field.text().endswith('test你好a'), field.text()
click(width - 565, compact_bar, 800)
typeword('z')
assert field.text().endswith('test你好az'), field.text()
print('Compact, restart and larger size passed', width, height)
click(201, bar)
snap('methods')
# Select Mozc from the actual picker and confirm that the choice takes effect.
columns = (width - 16) // 242
click(round(width * 1.5 / columns), bar + 100, 800)
typeword('kana')
click(width - 46, bar, 500)
click(width - 75, height - 40, 600)
assert field.text().endswith('azカナ'), field.text()
click(36, bar)
if os.getenv('TEST_TABLE'):
    # Simulate a saved profile change while the keyboard stays open.
    profile = home / '.config/fcitx5/profile'
    profile.write_text(profile.read_text().replace('Name=pinyin', 'Name=wbx'))
    wait(3400)
    click(90, bar, 800)
    typeword('w')
    click(width // 2, height - 30, 600)
    assert field.text().endswith('カナ人'), field.text()
    print('Live profile change and Wubi passed')
switch('/usr/share/applications/org.fcitx.Fcitx5.desktop', True)
assert not dbus.Interface(bus.get_object('org.kde.KWin', '/VirtualKeyboard'),
                          'org.freedesktop.DBus.Properties').Get('org.kde.kwin.VirtualKeyboard', 'visible')
print('PASS')
