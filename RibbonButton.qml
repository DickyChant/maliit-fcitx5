import QtQuick 2.12
import QtQuick.Controls 2.12

Button {
    id: control
    property bool active: false
    property bool subtle: false
    property bool tinted: false
    property int pointPixels: 17
    // Qt 5 on Debian can miss the emoji fallback in the candidate list.
    readonly property bool emoji: /[\ud83c-\ud83e][\udc00-\udfff]/.test(text)
    focusPolicy: Qt.NoFocus
    hoverEnabled: false
    padding: 0
    opacity: enabled ? 1 : 0.42
    contentItem: Text {
        text: control.text
        textFormat: Text.PlainText
        elide: Text.ElideRight
        font.family: control.emoji ? "Noto Color Emoji" : "Noto Sans"
        renderType: control.emoji ? Text.NativeRendering : Text.QtRendering
        font.pixelSize: control.pointPixels
        font.weight: control.active || control.tinted ? Font.DemiBold : Font.Medium
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        color: control.down || control.active ? "#ffffff" :
               control.tinted ? surface.blueText : surface.ink
    }
    background: Rectangle {
        anchors.fill: parent
        anchors.topMargin: 5
        anchors.bottomMargin: 5
        radius: 10
        color: control.down ? surface.pressed : control.active ? surface.accent :
               control.tinted ? surface.tint : control.subtle ? "transparent" : surface.keycap
    }
}
