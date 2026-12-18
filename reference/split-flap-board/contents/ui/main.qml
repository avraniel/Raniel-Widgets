import QtQuick
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    id: widget

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar
        ? fullRepresentation : compactRepresentation

    implicitWidth: Plasmoid.configuration.showDate || Plasmoid.configuration.showSeconds ? 300 : 206
    implicitHeight: Plasmoid.configuration.showWeekday ? 164 : 122

    fullRepresentation: Board {
        use24Hour: widget.Plasmoid.configuration.use24Hour
        showWeekday: widget.Plasmoid.configuration.showWeekday
        showDate: widget.Plasmoid.configuration.showDate
        showSeconds: widget.Plasmoid.configuration.showSeconds
        secondsColor: widget.Plasmoid.configuration.secondsColor
        animateTiles: widget.Plasmoid.configuration.animateTiles
        backgroundTransparency: widget.Plasmoid.configuration.backgroundTransparency
        lineTransparency: widget.Plasmoid.configuration.lineTransparency
        weekdayFontChoice: widget.Plasmoid.configuration.weekdayFont
        tileFont: widget.Plasmoid.configuration.tileFont
        tileTransparency: widget.Plasmoid.configuration.tileTransparency
        colorTheme: widget.Plasmoid.configuration.colorTheme
    }
}
