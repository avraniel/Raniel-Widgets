# Split-Flap Board

A KDE Plasma 6 desktop widget with animated flip tiles for the time, date, and seconds.

## Install

Download `split-flap-board.plasmoid` from this repository. In Plasma, open **Add Widgets → Get New Widgets → Install Widget From Local File**, then select the downloaded package and add **Split-Flap Board**.

To upgrade an existing installation, run this from the directory containing the package:

```bash
kpackagetool6 -t Plasma/Applet -u ./split-flap-board.plasmoid
```

## Update from GitHub

For an existing installation, run this in Konsole on any KDE Plasma 6 computer. It downloads the current package from `main` and upgrades the widget.

```bash
curl -fL 'https://github.com/avraniel/kdewidget/raw/refs/heads/main/split-flap-board.plasmoid' \
  -o ~/Downloads/split-flap-board.plasmoid &&
kpackagetool6 -t Plasma/Applet -u ~/Downloads/split-flap-board.plasmoid
```

If Plasma still shows the previous version, log out and back in to reload the widget.

## Appearance

Right-click the widget and open **Configure Split-Flap Board → Appearance**. You can switch between 12-hour and 24-hour time, hide the weekday, date, or seconds, and disable flip animations. Use **Extra background transparency** to reveal more of your wallpaper **Tile transparency** to adjust the tile faces, and **Line transparency** to fade the borders, divider, and tile seams. **Seconds color** changes the color of the seconds digits.

Choose **Tile font** and **Weekday font** separately. The bundled fonts are Chakra Petch Bold, Orbitron Bold, Barlow Condensed Bold, and Poppins SemiBold. **Theme default** uses Poppins SemiBold for the OnePlus-inspired tiles. Their licenses are included in `split-flap-board/contents/fonts/`.

Themes include Teal, Amber, Midnight, Wallpaper Accent, AMOLED Black, Glass, and OnePlus-inspired. For Wallpaper Accent, select **From current wallpaper** in Plasma's Colors settings. If Modern Clock is installed, Split-Flap Board uses its Anurati font for the weekday heading.

The widget source is in `split-flap-board/`.
