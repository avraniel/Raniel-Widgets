"""Reproduce the Windows QML adaptations from the frozen baseline."""
from pathlib import Path
import re, shutil, difflib

source = Path("reference/split-flap-board/contents")
target = Path("src/raniel_widgets/widgets/split_flap_board")
for f in [*(source/"fonts").glob("*"),source/"ui/FlapTile.qml",source/"ui/ShapeBackdrop.qml"]:
    dest=target/f.relative_to(source)
    dest.parent.mkdir(exist_ok=True)
    shutil.copyfile(f,dest)

original=(source/"ui/Board.qml").read_text()
board=re.sub(r"    // Plasma.*?    readonly property color shadedAccent", """    property color wallpaperAccent: "transparent"
    property url anuratiPath
    readonly property bool anuratiReady: weekdayFont.status === FontLoader.Ready
    readonly property color shadedAccent""",original,flags=re.S)
board=re.sub(r"source: StandardPaths.*?otf\"\)", "source: board.anuratiPath",board,flags=re.S)
(target/"ui/Board.qml").write_bytes(board.encode())
Path("docs/Board.diff").write_bytes("".join(difflib.unified_diff(original.splitlines(True),board.splitlines(True),"KDE","Windows")).encode())

config=(source/"ui/ConfigAppearance.qml").read_text(encoding="utf8")
config=re.sub(r"import org.*?id: page","""import QtQuick.Layouts

Item {
    id: page
    implicitWidth: 520
    implicitHeight: 420
    QQC.Pane { anchors.fill: parent }
    signal action(string command)
    function i18n(s, n) { return s.replace("%1", n) }""",config,flags=re.S)
config=config.replace("Kirigami.FormLayout {","""ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        QQC.ScrollView {
            Layout.fillHeight: true
            Layout.fillWidth: true
            contentWidth: availableWidth
            GridLayout {
                width: page.width - 44
                columns: 2
                rowSpacing: 8""")
def row(m):
    control,props,label=m.groups()
    if "Slider" in control:
        label=label.replace(", value",", "+props.split(":")[1].strip()+".value")
    return "QQC.Label { text: "+label+" }\n        "+control+"\n            Layout.fillWidth: true"+props
config=re.sub(r"(QQC\.(?:ComboBox|Slider|Button) \{)(\s*(?:id: \w+\s*)?)Kirigami.FormData.label: (.*)",row,config)
config=config.replace("QQC.CheckBox {","QQC.CheckBox {\n            Layout.columnSpan: 2").replace('icon.name: "color-picker"',"""icon.color: page.cfg_secondsColor
            icon.source: ""
            Rectangle { x: 8; anchors.verticalCenter: parent.verticalCenter; width: 14; height: 14; color: page.cfg_secondsColor; border.color: "gray" }""").replace("id: secondsColorDialog","id: secondsColorDialog\n        options: Dialogs.ColorDialog.ShowAlphaChannel")
config=config.rsplit("    }",1)[0]+"""            }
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
"""
(target/"ui/ConfigAppearance.qml").write_bytes(config.encode())

