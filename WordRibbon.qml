import QtQuick 2.12
import QtQuick.Layouts 1.12
import MaliitKeyboard 2.0

Rectangle {
    id: ribbon
    color: surface.deck
    readonly property bool composing: !!(suggestions.candidates && suggestions.candidates.length)
    readonly property bool japanese: method === "mozc"
    readonly property bool narrow: width < 650
    readonly property int room: width - (japanese ? 132 : 0)
    readonly property int tabWidth: width < 490 ? 40 : 54

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 6
        anchors.rightMargin: 6
        spacing: 4
        Item {
            Layout.preferredWidth: tabs.length * (ribbon.tabWidth + 2) + 2
            Layout.fillHeight: true
            Rectangle {
                anchors.fill: parent
                anchors.topMargin: 3
                anchors.bottomMargin: 3
                radius: 13
                color: surface.functionKey
            }
            Row {
                anchors.centerIn: parent
                height: parent.height
                spacing: 2
                Repeater {
                    model: tabs
                    RibbonButton {
                        property string value: modelData.id
                        width: ribbon.tabWidth
                        height: parent.height
                        text: modelData.label
                        pointPixels: text.length > 2 ? 14 : 19
                        Accessible.name: modelData.name
                        active: method === value
                        subtle: true
                        enabled: index === 0 || (backendReady && textLayout)
                        onClicked: if (!active || choosing) selectMethod(value)
                    }
                }
            }
        }
        RibbonButton {
            visible: !ribbon.composing && engines.length > 0
            enabled: backendReady && textLayout
            text: choosing ? "×" : "…"
            Accessible.name: choosing ? "Close input methods" : "All input methods"
            Layout.preferredWidth: 44
            Layout.fillHeight: true
            pointPixels: 24
            active: choosing
            onClicked: choosing = !choosing
        }
        RibbonButton {
            text: "‹"
            Accessible.name: "Previous candidates"
            pointPixels: 28
            visible: !!suggestions.prev
            onClicked: bridge.page(-1)
            Layout.preferredWidth: 44
            Layout.fillHeight: true
        }
        ListView {
            id: choices
            Layout.fillWidth: true
            Layout.minimumWidth: 0
            Layout.fillHeight: true
            clip: true
            orientation: ListView.Horizontal
            boundsBehavior: Flickable.StopAtBounds
            spacing: 4
            model: suggestions.candidates || []
            currentIndex: suggestions.selected === undefined ? -1 : suggestions.selected
            highlightMoveDuration: 0
            onModelChanged: positionViewAtBeginning()
            delegate: RibbonButton {
                text: modelData
                height: choices.height
                width: Math.max(60, contentItem.implicitWidth + 32)
                pointPixels: 21
                tinted: index === (suggestions.selected >= 0 ? suggestions.selected : 0)
                subtle: true
                onClicked: bridge.choose(index)
            }
        }
        RibbonButton {
            text: "›"
            Accessible.name: "Next candidates"
            pointPixels: 28
            visible: !!suggestions.next
            onClicked: bridge.page(1)
            Layout.preferredWidth: 44
            Layout.fillHeight: true
        }
        RibbonButton {
            text: compact ? "Larger" : "Compact"
            pointPixels: 16
            visible: !ribbon.composing
            Layout.preferredWidth: 96
            Layout.fillHeight: true
            subtle: true
            onClicked: {
                compact = !compact
                bridge.saveSize(compact)
            }
        }
        Rectangle {
            Layout.preferredWidth: 1
            Layout.preferredHeight: 24
            color: surface.edge
            visible: !ribbon.composing && ribbon.room >= 540
        }
        Repeater {
            model: ["Ctrl+C", "Ctrl+B", "Esc", "Tab", "←", "↑", "↓", "→"]
            RibbonButton {
                visible: !ribbon.composing && ribbon.room >= (index < 2 ? 810 : index < 4 ? 650 : 540)
                text: modelData
                pointPixels: index >= 4 ? 23 : 16
                Layout.preferredWidth: index < 2 ? 78 : 53
                Layout.fillHeight: true
                onClicked: {
                    if (index < 2) bridge.direct(index === 0 ? 99 : 98, true)
                    else bridge.key([0xff1b, 0xff09, 0xff51, 0xff52, 0xff54, 0xff53][index - 2])
                }
            }
        }
        Repeater {
            model: ribbon.japanese ? ["かな", "カナ"] : []
            RibbonButton {
                text: modelData
                pointPixels: 18
                tinted: true
                Layout.preferredWidth: ribbon.narrow ? 49 : 62
                Layout.fillHeight: true
                onClicked: bridge.key(0xffc3 + index)
            }
        }
    }
}
