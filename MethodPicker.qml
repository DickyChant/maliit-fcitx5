import QtQuick 2.12
import QtQuick.Controls 2.12

Rectangle {
    color: surface.deck
    MouseArea { anchors.fill: parent }
    Text {
        id: heading
        anchors { top: parent.top; left: parent.left; margins: 12 }
        text: "Fcitx5 input methods"
        font.pixelSize: 17
        font.weight: Font.DemiBold
        color: surface.ink
    }
    GridView {
        id: grid
        anchors { top: heading.bottom; left: parent.left; right: parent.right; bottom: parent.bottom; margins: 8 }
        clip: true
        cellWidth: width / Math.max(1, Math.floor(width / 242))
        cellHeight: compact ? 60 : 72
        model: engines
        ScrollBar.vertical: ScrollBar {}
        delegate: Button {
            id: choice
            width: grid.cellWidth - 8
            height: grid.cellHeight - 8
            focusPolicy: Qt.NoFocus
            Accessible.name: modelData.name
            background: Rectangle {
                radius: 10
                color: choice.down ? surface.pressed : method === modelData.id ? surface.tint : surface.keycap
            }
            contentItem: Item {
                Text {
                    id: badge
                    width: 46
                    anchors.verticalCenter: parent.verticalCenter
                    horizontalAlignment: Text.AlignHCenter
                    color: choice.down ? "white" : surface.blueText
                    font.pixelSize: 21
                    text: modelData.label
                    textFormat: Text.PlainText
                    elide: Text.ElideRight
                }
                Column {
                    anchors { left: badge.right; right: parent.right; verticalCenter: parent.verticalCenter }
                    Text {
                        width: parent.width
                        text: modelData.name
                        textFormat: Text.PlainText
                        color: choice.down ? "white" : surface.ink
                        font.pixelSize: 16
                        elide: Text.ElideRight
                    }
                    Text {
                        text: modelData.enabled ? "Enabled" : "Installed"
                        color: choice.down ? "white" : surface.hint
                        font.pixelSize: 13
                    }
                }
            }
            onClicked: selectMethod(modelData.id)
        }
    }
}
