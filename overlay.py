"""Generate the user overlay. Reject mismatched templates before writing."""
from pathlib import Path
import sys

source, target = map(Path, sys.argv[1:])


def adapt(name, changes):
    qml = (source.parent / name).read_text()
    for old, new in changes:
        if qml.count(old) != 1:
            raise SystemExit(f'Unsupported Maliit {name}: {old}')
        qml = qml.replace(old, new)
    path = target.parent / name
    if path.is_symlink():  # Older local builds linked CharKey to the system.
        path.unlink()
    path.write_text(qml)


adapt('Keyboard.qml', [
    ('import MaliitKeyboard 2.0', 'import MaliitKeyboard 2.0\nimport TabletFcitx 1.0'),
    ('property variant event_handler: MaliitEventHandler', Path(__file__).with_name('handler.qml').read_text()),
    ('property bool wordribbon_visible: WordEngine.enabled', 'property bool wordribbon_visible: true'),
    ('height: visible ? keypad.keyHeight * 0.5 : 0', 'height: visible ? (compact ? 48 : 54) : 0'),
    ('function onKeyboardReset() {', 'function onKeyboardReset() {\n                resetComposition()'),
    ('} // keyboardComp', 'MethodPicker { anchors.fill: parent; z: 10; visible: choosing }\n                } // keyboardComp'),
    ('id: keyboardSurface', 'id: keyboardSurface\n                background: Rectangle { color: surface.deck }'),
    ('height: fullScreenItem.height * (fullScreenItem.landscape ? Device.keyboardHeightLandscape\n'
     '                                                                  : Device.keyboardHeightPortrait)',
     '''readonly property real fraction: fullScreenItem.landscape
                                        ? (compact ? 0.265 : 0.36) : (compact ? 0.23 : 0.29)
        height: Math.round(Math.max(46, Math.min(compact ? 78 : 102, fullScreenItem.height * fraction / 4))) * 4'''),
])

adapt('keys/SpaceKey.qml', [
    ('Languages.languageIdToName(Keyboard.activeLanguage)',
     'fullScreenItem.method === "mozc" ? "日本語" : fullScreenItem.currentMethod.space'),
    ('opacity: spaceKey.currentlyPressed ? 0.0 : 0.25', 'visible: false'),
    ('font.weight: Font.Light', 'font.weight: Font.Medium'),
    ('opacity: 0.6', 'color: spaceKey.currentlyPressed ? "white" : surface.hint'),
    ('parent.fontSize * 0.6', 'compact ? 16 : 18'),
])

adapt('keys/CharKey.qml', [
    ('anchors.bottomMargin: key.rowMargin', '''anchors.bottomMargin: compact ? 4 : 6
            readonly property bool primary: key.action === "return" ||
                                            (key.action === "shift" && key.oskState !== "NORMAL")
            readonly property bool special: !!key.action && key.action !== "space"
            icon.color: down || primary ? "#ffffff" : surface.ink
            background: Rectangle {
                radius: compact ? 8 : 11
                color: surface.edge
                Rectangle {
                    anchors.fill: parent
                    anchors.bottomMargin: keyButton.down ? 0 : 2
                    radius: parent.radius
                    color: keyButton.down ? surface.pressed : keyButton.primary ? surface.accent :
                           keyButton.special ? surface.functionKey : surface.keycap
                }
            }'''),
    ('anchors.rightMargin: Device.annotationRightMargin', 'anchors.rightMargin: compact ? 7 : 10'),
    ('property double keyMargin: Device.keyMargins', 'property double keyMargin: compact ? 2 : 3'),
    ('font.pixelSize: key.fontSize\n                font.weight: Font.Light',
     '''font.pixelSize: Math.min(key.fontSize, compact ? 26 : 32)
                font.weight: Font.Normal
                color: keyButton.down || keyButton.primary ? "#ffffff" : surface.ink'''),
    ('font.pixelSize: key.fontSize / 2\n                font.weight: Font.Light',
     '''font.pixelSize: compact ? 12 : 14
                font.weight: Font.Medium
                color: keyButton.down ? "#ffffff" : surface.hint'''),
])
