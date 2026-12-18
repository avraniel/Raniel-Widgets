import QtQuick

Item {
    id: tile

    required property string value
    required property int textSize
    property color accentColor: "transparent"
    property color textColor: "#f4faf8"
    property int fontWeight: Font.Bold
    property string fontFamily: Qt.application.font.family
    property real faceOpacity: 1
    property real lineOpacity: 1
    property real uiScale: 1
    property color tint: "transparent"
    property bool amoled: false
    property bool glass: false
    property bool animated: true
    property string marker: ""
    property string previousValue
    property string displayedValue
    property real fold: 1
    readonly property real foldRadius: (height > 50 * uiScale ? 12 : 8) * uiScale

    Component.onCompleted: displayedValue = value
    onAnimatedChanged: if (!animated) flip.stop()
    onValueChanged: {
        if (displayedValue === "" || displayedValue === value)
            return;
        flip.stop();
        previousValue = displayedValue;
        displayedValue = value;
        if (animated && visible)
            flip.start();
    }

    SequentialAnimation {
        id: flip

        NumberAnimation {
            target: tile
            property: "fold"
            from: 0
            to: 0.5
            duration: 125
            easing.type: Easing.InQuad
        }

        NumberAnimation {
            target: tile
            property: "fold"
            from: 0.5
            to: 1
            duration: 195
            easing.type: Easing.OutCubic
        }
    }

    component Face: Item {
        required property string label
        width: tile.width
        height: tile.height
        property bool showMarker: true
        property real shade: 0
        readonly property color upperFold: tile.amoled ? "#0c0c0c"
            : tile.glass ? "#343f50" : Qt.tint("#2c5b51", tile.tint)
        readonly property color lowerFold: tile.amoled ? "#000000"
            : tile.glass ? "#232c3a" : Qt.tint("#204d44", tile.tint)
        readonly property real foldBlend: (1 - tile.lineOpacity) / 2

        function softenFold(base, opposite) {
            return Qt.tint(base, Qt.rgba(opposite.r, opposite.g, opposite.b, foldBlend));
        }

        Rectangle {
            anchors.fill: parent
            radius: tile.foldRadius
            opacity: tile.faceOpacity
            gradient: Gradient {
                GradientStop { position: 0.0; color: tile.amoled ? "#151515"
                    : tile.glass ? "#455164" : Qt.tint("#305c53", tile.tint) }
                GradientStop { position: 0.49; color: softenFold(upperFold, lowerFold) }
                GradientStop { position: 0.51; color: softenFold(lowerFold, upperFold) }
                GradientStop { position: 1.0; color: tile.amoled ? "#080808"
                    : tile.glass ? "#303b4b" : Qt.tint("#28594e", tile.tint) }
            }
        }

        Rectangle {
            anchors.fill: parent
            radius: tile.foldRadius
            color: "transparent"
            readonly property color edgeColor: tile.amoled ? "#303030"
                : tile.glass ? "#778698" : Qt.tint("#487068", tile.tint)
            border.color: Qt.rgba(edgeColor.r, edgeColor.g, edgeColor.b, tile.lineOpacity)
        }

        Rectangle {
            anchors.fill: parent
            radius: tile.foldRadius
            color: "black"
            opacity: parent.shade * tile.faceOpacity
        }

        Text {
            anchors.centerIn: parent
            width: parent.width - 12 * tile.uiScale
            horizontalAlignment: Text.AlignHCenter
            text: parent.label
            font.pixelSize: Math.max(1, Math.round(tile.textSize * tile.uiScale))
            font.family: tile.fontFamily
            font.weight: tile.fontWeight
            fontSizeMode: Text.HorizontalFit
            minimumPixelSize: Math.max(1, Math.round(8 * tile.uiScale))
            color: tile.textColor
            renderType: Text.CurveRendering ?? Text.QtRendering
        }

        Text {
            x: 9 * tile.uiScale
            y: 6 * tile.uiScale
            visible: parent.showMarker
            text: tile.marker
            font.pixelSize: Math.max(1, Math.round(7 * tile.uiScale))
            renderType: Text.CurveRendering ?? Text.QtRendering
            font.family: tile.fontFamily
            font.weight: tile.fontWeight
            color: tile.accentColor.a > 0 ? tile.accentColor
                : tile.amoled ? "#c1c1c1"
                : tile.glass ? "#c5e0ff" : Qt.tint("#73edbb", tile.tint)
        }
    }

    Face {
        label: tile.displayedValue
        visible: !flip.running
    }

    Item {
        width: tile.width
        height: tile.height / 2
        clip: true
        visible: flip.running

        Face {
            label: tile.fold < 0.5 ? "" : tile.displayedValue
            showMarker: tile.fold >= 0.5
        }
    }

    Item {
        y: height
        width: tile.width
        height: tile.height / 2
        clip: true
        visible: flip.running

        Face {
            y: -parent.height
            label: tile.fold < 0.5 ? tile.previousValue : ""
        }
    }

    Item {
        y: tile.fold < 0.5 ? 0 : height
        width: tile.width
        height: tile.height / 2
        clip: true
        visible: flip.running
        transform: Rotation {
            origin.x: tile.width / 2
            origin.y: tile.fold < 0.5 ? tile.height / 2 : 0
            axis.x: 1
            axis.y: 0
            axis.z: 0
            angle: tile.fold < 0.5 ? -180 * tile.fold : 180 * (1 - tile.fold)
        }

        Face {
            y: tile.fold < 0.5 ? 0 : -parent.height
            label: tile.fold < 0.5 ? tile.previousValue : tile.displayedValue
            shade: 0.32 * Math.sin(Math.PI * tile.fold)
        }
    }

    Rectangle {
        anchors.verticalCenter: parent.verticalCenter
        width: parent.width
        height: 2 * tile.uiScale
        opacity: tile.lineOpacity
        color: tile.amoled ? "#2b2b2b"
                : tile.glass ? "#141a24" : Qt.tint("#142f2b", tile.tint)
    }

    Repeater {
        model: 2

        Rectangle {
            required property int index
            x: index === 0 ? 0 : tile.width - width
            anchors.verticalCenter: parent.verticalCenter
            width: 4 * tile.uiScale
            height: 8 * tile.uiScale
            opacity: tile.lineOpacity
            radius: 1 * tile.uiScale
            color: tile.accentColor.a > 0 ? tile.accentColor
                : tile.amoled ? "#686868"
                : tile.glass ? "#a9c5e3" : Qt.tint("#51b797", tile.tint)
        }
    }
}
