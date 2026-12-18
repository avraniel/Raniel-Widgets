import QtQuick
import QtQuick.Dialogs as Dialogs
import QtQuick.Controls as QQC
import QtQuick.Layouts

Item {
    id: page
    implicitWidth: 520
    implicitHeight: 420
    QQC.Pane { anchors.fill: parent }
    signal action(string command)
    function i18n(s, n) { return s.replace("%1", n) }

    property color cfg_secondsColor: "#f4faf8"
    property alias cfg_use24Hour: format.checked
    property alias cfg_showWeekday: weekday.checked
    property alias cfg_showDate: dateTile.checked
    property alias cfg_showSeconds: secondsTile.checked
    property alias cfg_animateTiles: animation.checked
    property alias cfg_backgroundTransparency: transparency.value
    property alias cfg_lineTransparency: lines.value
    property alias cfg_weekdayFont: weekdayFontPicker.currentIndex
    property alias cfg_tileFont: tileFont.currentIndex
    property alias cfg_tileTransparency: tiles.value
    property alias cfg_colorTheme: theme.currentIndex

    Dialogs.ColorDialog {
        id: secondsColorDialog
        options: Dialogs.ColorDialog.ShowAlphaChannel
        title: i18n("Choose seconds color")
        onAccepted: page.cfg_secondsColor = selectedColor
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        QQC.ScrollView {
            Layout.fillHeight: true
            Layout.fillWidth: true
            contentWidth: availableWidth
            GridLayout {
                width: page.width - 44
                columns: 2
                rowSpacing: 8
        QQC.Label { text: i18n("Color theme") }
        QQC.ComboBox {
            Layout.fillWidth: true
            id: theme
            
            model: [
                i18n("Teal"),
                i18n("Amber"),
                i18n("Midnight"),
                i18n("Wallpaper Accent"),
                i18n("AMOLED Black"),
                i18n("Glass"),
                i18n("OnePlus-inspired")
            ]
        }

        QQC.Label { text: i18n("Tile font") }
        QQC.ComboBox {
            Layout.fillWidth: true
            id: tileFont
            
            model: [
                i18n("Theme default"),
                "Chakra Petch Bold",
                "Orbitron Bold",
                "Barlow Condensed Bold",
                "Poppins SemiBold",
                i18n("System default")
            ]
        }

        QQC.Label { text: i18n("Weekday font") }
        QQC.ComboBox {
            Layout.fillWidth: true
            id: weekdayFontPicker
            
            enabled: weekday.checked
            model: [
                "Anurati",
                i18n("System default"),
                "Chakra Petch Bold",
                "Orbitron Bold",
                "Barlow Condensed Bold",
                "Poppins SemiBold"
            ]
        }

        QQC.Label { text: i18n("Extra background transparency (%1%)", transparency.value) }
        QQC.Slider {
            Layout.fillWidth: true
            id: transparency
            
            from: 0
            to: 100
            stepSize: 1
            snapMode: QQC.Slider.SnapAlways
        }

        QQC.Label { text: i18n("Line transparency (%1%)", lines.value) }
        QQC.Slider {
            Layout.fillWidth: true
            id: lines
            
            from: 0
            to: 100
            stepSize: 1
            snapMode: QQC.Slider.SnapAlways
        }

        QQC.Label { text: i18n("Tile transparency (%1%)", tiles.value) }
        QQC.Slider {
            Layout.fillWidth: true
            id: tiles
            
            from: 0
            to: 100
            stepSize: 1
            snapMode: QQC.Slider.SnapAlways
        }

        QQC.CheckBox {
            Layout.columnSpan: 2
            id: format
            text: i18n("Use 24-hour time")
        }

        QQC.CheckBox {
            Layout.columnSpan: 2
            id: weekday
            text: i18n("Show weekday heading")
        }

        QQC.CheckBox {
            Layout.columnSpan: 2
            id: dateTile
            text: i18n("Show date")
        }

        QQC.CheckBox {
            Layout.columnSpan: 2
            id: secondsTile
            text: i18n("Show seconds")
        }

        QQC.Label { text: i18n("Seconds color") }
        QQC.Button {
            Layout.fillWidth: true
            
            enabled: secondsTile.checked
            text: i18n("Choose color…")
            icon.color: page.cfg_secondsColor
            icon.source: ""
            Rectangle { x: 8; anchors.verticalCenter: parent.verticalCenter; width: 14; height: 14; color: page.cfg_secondsColor; border.color: "gray" }
            onClicked: {
                secondsColorDialog.selectedColor = page.cfg_secondsColor;
                secondsColorDialog.open();
            }
        }

        QQC.CheckBox {
            Layout.columnSpan: 2
            id: animation
            text: i18n("Animate tile changes")
        }
            }
        }
        QQC.ToolSeparator { orientation: Qt.Horizontal; Layout.fillWidth: true }
        RowLayout {
            QQC.Button { text: "Restore Defaults"; onClicked: page.action("reset") }
            Item { Layout.fillWidth: true }
            QQC.Button { text: "Apply"; onClicked: page.action("apply") }
            QQC.Button { text: "Cancel"; onClicked: page.action("cancel") }
            QQC.Button { text: "OK"; onClicked: page.action("ok") }
        }
    }
}
