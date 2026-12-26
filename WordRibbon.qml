import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.12
import MaliitKeyboard 2.0

Rectangle {
    id: ribbon
    color: palette.window
    SystemPalette { id: palette }
    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 6
        anchors.rightMargin: 6
        spacing: 4
        Repeater {
            model: ["EN", "拼", "あ"]
            Button {
                property string value: ["keyboard-us", "pinyin", "mozc"][index]
                text: modelData
                font.pixelSize: 19
                highlighted: method === value
                enabled: index === 0 || (backendReady && textLayout)
                Layout.preferredWidth: 54
                Layout.fillHeight: true
                focusPolicy: Qt.NoFocus
                onClicked: selectMethod(value)
            }
        }
        Button {
            text: "‹"
            visible: !!suggestions.prev
            onClicked: bridge.page(-1)
            focusPolicy: Qt.NoFocus
            Layout.preferredWidth: 42
            Layout.fillHeight: true
        }
        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            orientation: ListView.Horizontal
            model: suggestions.candidates || []
            delegate: Button {
                text: modelData
                height: ListView.view.height
                width: Math.max(56, contentItem.implicitWidth + 28)
                font.pixelSize: 20
                font.bold: index === suggestions.selected
                flat: true
                focusPolicy: Qt.NoFocus
                onClicked: bridge.choose(index)
            }
        }
        Button {
            text: "›"
            visible: !!suggestions.next
            onClicked: bridge.page(1)
            focusPolicy: Qt.NoFocus
            Layout.preferredWidth: 42
            Layout.fillHeight: true
        }
        Repeater {
            model: ["Ctrl+C", "Ctrl+B", "Esc", "Tab", "←", "↑", "↓", "→"]
            Button {
                visible: (!suggestions.candidates || !suggestions.candidates.length) && (ribbon.width >= 840 || index >= 2)
                text: modelData
                font.pixelSize: 17
                Layout.preferredWidth: index < 2 ? 78 : 53
                Layout.fillHeight: true
                focusPolicy: Qt.NoFocus
                onClicked: {
                    if (index < 2) bridge.direct(index === 0 ? 99 : 98, true)
                    else bridge.key([0xff1b, 0xff09, 0xff51, 0xff52, 0xff54, 0xff53][index - 2])
                }
            }
        }
        Repeater {
            model: method === "mozc" ? ["かな", "カナ"] : []
            Button {
                text: modelData
                font.pixelSize: 18
                Layout.preferredWidth: 62
                Layout.fillHeight: true
                focusPolicy: Qt.NoFocus
                onClicked: bridge.key(0xffc3 + index)
            }
        }
    }
}
