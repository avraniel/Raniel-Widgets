# Source audit

The authoritative source is [Split-Flap Board v1.17](https://github.com/avraniel/kdewidget/tree/e7eb473551b7cc01f13bca21f34aaa41fdbef31b). The supplied Raniel-Widgets-Phase0-Phase1-Audit.md gives the per-file mapping, geometry, settings, font hashes and known risks. This audit confirms those mappings for the local port.

scripts/audit.py compared the 18 files in reference against Git blobs and checked CRC and byte equality of the 16 files in the plasmoid. hashes.json records SHA-256 for each file. The package digest is a20b00cc86abd56864a9a0ea6589816ffdac9436460b61a6f5661c371f8038ba. The ignored .source repository has no remote after acquisition. Reference files are read-only and excluded from Git text conversion.

| KDE component | Windows implementation |
|---|---|
| FlapTile, ShapeBackdrop, fonts and four OFL texts | Direct byte copies validated by pytest |
| Board | Board.diff records the only changes. Windows supplies the accent and local font URL and reads font readiness. Original time source, locale, font logic, canvas, layout and color math remain intact. |
| main.qml, config.qml | BoardWindow and tray replace Plasma containment and category routing. No panel or compact representation. |
| ConfigAppearance | scripts/port.py converts KCM and Kirigami to Qt Quick Controls, retaining original aliases, labels, models, enable rules and sliders. Adds alpha picker, swatch, draft actions and scrolling. |
| main.xml | settings.DEFAULT verified against XML. Host keys are separate. weekdayFont maps to weekdayFontChoice. |
| metadata | Windows manifest retains source name, version and SHA. |
| README and archive | Reference only. No KDE install action. |

Python 3.13.15 and PySide6 Essentials 6.12.1 were tested. See requirements-lock.txt for all dependencies and THIRD_PARTY_NOTICES.md for project and font terms. Project distribution rights remain unresolved.
