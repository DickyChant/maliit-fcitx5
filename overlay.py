"""Adapt only the keyboard entry points in the installed Maliit 2.3.1 view."""
from pathlib import Path
import sys

source, target = map(Path, sys.argv[1:])
qml = source.read_text()
changes = [
    ('import MaliitKeyboard 2.0', 'import MaliitKeyboard 2.0\nimport TabletFcitx 1.0'),
    ('property variant event_handler: MaliitEventHandler', Path(__file__).with_name('handler.qml').read_text()),
    ('property bool wordribbon_visible: WordEngine.enabled', 'property bool wordribbon_visible: true'),
    ('height: visible ? keypad.keyHeight * 0.5 : 0', 'height: visible ? Math.max(48, keypad.keyHeight * 0.67) : 0'),
    ('function onKeyboardReset() {', 'function onKeyboardReset() {\n                resetComposition()'),
]
for old, new in changes:
    if qml.count(old) != 1:
        raise SystemExit('Unsupported Maliit Keyboard.qml: ' + old)
    qml = qml.replace(old, new)
target.write_text(qml)

space = (source.parent / 'keys/SpaceKey.qml').read_text()
label = 'Languages.languageIdToName(Keyboard.activeLanguage)'
if space.count(label) != 1:
    raise SystemExit('Unsupported Maliit SpaceKey.qml')
space = space.replace(label,
                      'fullScreenItem.method === "mozc" ? "日本語" : fullScreenItem.method === "pinyin" ? "拼音" : "English"')
(target.parent / 'keys/SpaceKey.qml').write_text(space)
