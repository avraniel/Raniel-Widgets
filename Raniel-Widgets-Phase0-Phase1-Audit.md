# Raniel Widgets — Windows 11 port
## Source audit and Phase 0 / Phase 1 implementation plan
Date: 18 December 2026 | Status: static audit complete; runtime port not implemented

### 1. Scope and provenance
Source: https://github.com/avraniel/kdewidget/tree/e7eb473551b7cc01f13bca21f34aaa41fdbef31b
Branch: main; commit: e7eb473551b7cc01f13bca21f34aaa41fdbef31b; package version 1.17; plugin ID io.github.mcgipro.splitflapboard.
All 18 tracked files inspected: README, archive, six QML files, XML schema, metadata, four TTFs and four OFL texts. The ZIP package passed CRC validation and its 16 file entries matched the unpacked source byte-for-byte. Package SHA-256: a20b00cc86abd56864a9a0ea6589816ffdac9436460b61a6f5661c371f8038ba.

Deliver a standalone Windows 11 app called Raniel Widgets in a new local project/repository. The KDE repo is read-only throughout; never push, create a branch, issue, release, or change any file there. Adopt original artwork/code, not a reconstruction; preserve appearance and control behavior. No additional widgets or redesign in these phases. KDE shell integration (panel compact representation, containment, native KDE configuration chrome) is not part of Windows desktop parity; document host differences. No KDE runtime or YASB dependency.

### 2. File-level audit
All paths relative to split-flap-board/ unless noted.
| File | Observed responsibility | Port action |
|---|---|---|
| contents/ui/FlapTile.qml | Required value/textSize; previous/displayed values; clipped old/new halves, X-axis rotations, sinusoidal shade, gradients, marker, seam and two hinges; plain QtQuick | Copy byte-for-byte initially; preserve animation timings and colors. |
| contents/ui/ShapeBackdrop.qml | Plain QtQuick Canvas, rounded clipping, scaled elliptical layers with Qt.tint; redraw on size/radius/tint changes | Copy byte-for-byte. Test Canvas clipping/alpha with Windows GPU. |
| contents/ui/Board.qml | QtCore, QtQuick, QtQuick.Layouts. Layout scale, local date/time, font selection, all seven themes and three opacities | Copy; minimal dependency substitutions: explicit wallpaper accent, deterministic system palette/font inputs where needed, external Anurati path, injectable clock for tests (live default unchanged). |
| contents/ui/main.qml | PlasmoidItem, PlasmaCore, NoBackground, desktop vs compact representation, config binding | Replace host only; reproduce fullRepresentation bindings to Board. |
| contents/ui/ConfigAppearance.qml | QtQuick Controls & Dialogs, KDE KCM.SimpleKCM, Kirigami.FormLayout and i18n; cfg aliases map all settings | Port to standalone Qt Quick settings dialog, retaining original order, labels, enabled-state rules, input types/indexes, color picker and Apply/Cancel/OK/Reset semantics; do not copy proprietary Windows/KDE shell chrome. |
| contents/config/config.qml | org.kde.plasma.configuration ConfigModel/ConfigCategory Appearance | Replace registration/router with Windows app settings entry. |
| contents/config/main.xml | 12 typed defaults in General | Treat as authoritative schema; port to validated, versioned per-instance JSON, not invent new defaults. |
| metadata.json | Version, plugin identity, Plasma 6 minimum, category Date and Time | Preserve in provenance, introduce independent app/manifest identity. |
| contents/fonts/*.ttf + *-OFL.txt | Four embedded fonts plus corresponding SIL OFL 1.1 texts | Copy original bytes and licenses; resolve relative Qt resource paths; test actual font loading. |
| ../README.md | Install/upgrade, options, upstream description | Record provenance; write independent Windows installation/readme. |
| ../split-flap-board.plasmoid | ZIP package with all 16 source entries | Reference baseline only (do not execute KDE installer on Windows). |

No image, audio, shader or external script assets were found. Board background shapes are generated in Canvas. No root project license file was found (font licenses are present). User owns/authorizes port; preserve attribution and confirm project distribution license and Anurati redistribution rights before publishing. Do not copy external Modern Clock assets or fetch Anurati from unverified sources.

### 3. Exact behavioral baseline
**Seven themes in index order:** 0 Teal, 1 Amber, 2 Midnight, 3 Wallpaper Accent, 4 AMOLED Black, 5 Glass, 6 OnePlus-inspired. Theme 1 tint #90935e26, theme 2 #80323c80 (Qt ARGB notation); theme 3 darkens wallpaper accent or system palette highlight by 1.8 then tint alpha .8. AMOLED and OnePlus use black base; OnePlus adds #ff3b4e hour/marker/hinge accent and Poppins default. Seconds default #f4faf8, independent of theme. Glass is original translucent QML colors, not Windows acrylic or blur.
**Layout:** ideal width 300 if date OR seconds is shown, otherwise 206; ideal height 122 + (weekday ? 42 : 0); minimum hints 70% of ideal; centered uniform scale min(width/idealWidth,height/idealHeight). Weekday and divider layout retain exact original coordinates; time tiles x12 and 106, y18, 88x87; right tiles x203, width85. Date height 43 when seconds shown else 87; seconds y66/height39 with date or y18/height87 alone. All at scale 1. Heading text 28px, time 48px, date/seconds 15px, marker 7px; preserve horizontal fitting, weights, spacing, casing, separator/hinges.
**Time:** 100 ms repeating visible-only QML timer with triggeredOnStart. Use original local wall-clock and locale formatting, leading-zero 12h/24h, AM/PM marker only in 12h, weekday uppercase, date dd MMM uppercase, seconds ss + lowercase s. Preserve current behavior across rollover, timezone changes, midnight, DST/resume. Do not replace with a count-up timer.
**Animation:** two sequential NumberAnimations on fold: 0→0.5 in 125ms Easing.InQuad; 0.5→1 in 195ms Easing.OutCubic. Total 320 ms. Retain old/new label swapping at .5, clipping, rotation pivot/angles, shade 0.32*sin(pi*fold), seam 2*scale and two 4x8 hinges. Only changed tile flips; disabling animation stops active flip; update restarts it as in source. Native rendering may vary; test before modifying.
**Opacity:** independent clamp 0..100 then opacity=1-value/100. Background and backdrop use background opacity; tile faces/shades use tile opacity; divider, edge, seam and hinge use line opacity. Text remains visible; preserve fold blending with line transparency.
**Fonts:** tile choices 0 Theme default, 1 Chakra Petch Bold, 2 Orbitron Bold, 3 Barlow Condensed Bold, 4 Poppins SemiBold, 5 System default. Board indexes 0..4 and intentional undefined fallback at 5. Poppins DemiBold only when selected or theme default OnePlus and loaded, else Bold. Weekday indices 0 Anurati, 1 System default, 2 Chakra Petch, 3 Orbitron, 4 Barlow Condensed, 5 Poppins. Anurati Normal and letter spacing 5*scale; others 3*scale; other weights as source. Anurati is NOT bundled; original searches external Modern Clock Anurati.otf via StandardPaths.GenericDataLocation. Offer authorized local font file selection/discovery with fallback. Same system font/locale/font rendering settings must be used for fair parity comparison; Qt application defaults differ by platform.

Original font SHA-256:
- BarlowCondensed-Bold.ttf (109912 bytes): e476562ec9c1e16cf16475895b511f08c804f438cc9a9f80a44ea50a0eeb5b65
- ChakraPetch-Bold.ttf (78384 bytes): 65fbf76d95651697275e19db4d717c0e95a789ddd3476478b05292104db278a0
- Orbitron.ttf (38576 bytes): f42db2dd16e642258e35782916eceb1dcdbea06fb958d77ad71dc5963587e8fd (variable weight font)
- Poppins-SemiBold.ttf (157312 bytes): d3bf1bdaf0550e83da9ac0b1d1d9fe6db086835a83aa28578e609a394b9a0286

### 4. Configuration contract
Use the original keys exactly; separately store host placement, locked, monitor and startup options.
| Key | Type | Default / range |
|---|---|---|
| use24Hour | bool | false |
| showWeekday | bool | true |
| showDate | bool | true |
| showSeconds | bool | true |
| animateTiles | bool | true |
| colorTheme | int | 0; 0–6 |
| backgroundTransparency | int | 0; 0–100 |
| lineTransparency | int | 0; 0–100 |
| tileTransparency | int | 0; 0–100 |
| tileFont | int | 0; 0–5 |
| weekdayFont | int | 0; 0–5; mapped to Board.weekdayFontChoice |
| secondsColor | color | #f4faf8; preserve Qt color/alpha |
Settings order: theme, tile font, weekday font, background, line, tile transparency, 24-hour, weekday, date, seconds, seconds color, animate. Disable weekday font when weekday unchecked and seconds color when seconds unchecked. Sliders 0–100 snap by 1. Color dialog opens with current color. Keep all settings across restart, reset to original defaults, reject invalid inputs gracefully. Per-user app data (suggest %LOCALAPPDATA%/RanielWidgets); atomic write, backup corrupt JSON, no admin required.

### 5. Phase 0 — read-only baseline and feasibility
0.1 Create independent local C:/Projects/Raniel-Widgets (or user-chosen fresh directory). Verify git status, remote separation and no existing conflicting directory. Pin source commit; keep a read-only reference snapshot separate from production files. Record original file hashes, package match, copyright/attribution. No remote creation or push without instruction.
0.2 Establish Python + PySide6 (pinned compatible Qt 6 version after testing QtCore, Canvas roundedRect, CurveRendering, inline components, ColorDialog and bundled fonts). Use native Qt Quick GPU render path, QQuickView/QQuickWindow with transparent alpha buffer configured before creating native surface. Confirm fully transparent area and black/glass alpha rendering at 100%, 125%, 150% scaling. Log QML load warnings and renderer.
0.3 Desktop host spike. Transparent frameless tool window, non-taskbar, no unwanted task switching or focus grab, no always-on-top by default; determine stable normal/desktop z-order. Validate Win+D and desktop activation, taskbar, Explorer restart, DPI, multiple monitors and monitor removal. Windows has no Plasma containment; any Win32 WorkerW/Explorer embedding is an optional isolated experimental adapter, not a guarantee or dependency. Prefer reliable supported normal transparent fallback; never alter Explorer process or inject code. Document desktop-level limitations and do not claim passed if Win+D fails.
0.4 Wallpaper accelerator spike. Original gets KDE-extracted wallpaper accent via Window.window.accentColor; Windows provider should offer per-monitor wallpaper path via IDesktopWallpaper::GetWallpaper, local extraction (cached, off UI thread, no upload), and a DWM/system-highlight fallback. DWM's colorization accent is not guaranteed equivalent to Plasma's extracted color. Capture reference accent RGB values; add fixed accent override in test harness; validate wallpaper changes, slide shows, solid backgrounds and monitor moves. Preserve Qt.darker/tint formula. Exact automatic cross-OS hue matching is unproven until KDE algorithm is matched or owner approves discrepancy.
0.5 Font spike. Load all four originals; record actual family, weight, availability; no silent substitution in parity runs. Ask for authorized Anurati path or capture fallback state. Compare Qt fonts against original KDE system font.
0.6 Baseline captures on actual KDE (user's Arch Plasma 6) at fixed locale/time, theme/font/scale. Obtain screenshot matrix and slow-motion animation recording, log palette, DPI, Qt versions, text metrics and exact source commit. If absent, label reference capture blocked, not complete. Build deterministic harness with manual timestamp override and fold sampling; avoid production test controls.
0.7 Deliver docs/source-audit.md, parity-matrix.md, architecture.md, risk register, runtime spike logs, status and a Phase 1 checklist. Gate: all audit/schema entries, QML load, font availability, alpha and documented desktop mode tested. Record missing KDE/Windows evidence explicitly.

### 6. Phase 1 — implement first Windows widget
Recommended structure:
```
Raniel-Widgets/
  README.md
  pyproject.toml
  requirements-lock.txt
  src/raniel_widgets/
    app.py
    settings.py
    desktop_host.py
    wallpaper_accent.py
    font_provider.py
    widgets/split_flap_board/
      ui/{Board,FlapTile,ShapeBackdrop,ConfigAppearance,Host}.qml
      fonts/ (four original fonts and licenses)
      manifest.json
  tests/{unit,qml,visual,windows}/
  docs/{source-audit,architecture,parity-matrix,STATUS}.md
  scripts/{run,build,test}.ps1
  THIRD_PARTY_NOTICES.md
```
1. Freeze unmodified FlapTile/ShapeBackdrop checksums. Port Board by explicit adapter properties, not global KDE shims. Use Qt Quick component over same source; keep data injection well-defined. Do not change rendering geometry, easing, color math or original timings. Use a single application event loop.
2. Implement all 12 settings as Qt notify properties or QML model. Bind live preview in draft; Apply/OK commits, Cancel reverts, Restore Defaults; no resetting appearance on restart. Separate placement from appearance. Provide same labels/order, color picker, disable rules.
3. Build Windows host: single initial Split-Flap Board instance, right-click Configure, unlock/lock, drag and resize handles only in edit mode, remove/quit with tray or menu recovery. Preserve uniform scaling and minimum sizes; maintain placement across DPI/monitor changes; constrain off-screen recovery. No visible permanent host borders. Host mode clearly indicated if fallback. Optional user-controlled autostart, disabled by default; safe explicit toggle, no registry changes except intended startup registration. No polling loops for window placement.
4. Implement wallpaper provider and font fallback using spike results; cache color per monitor and react to changes; no expensive wallpaper work per tick. Test exact same color against original reference.
5. Tests: pytest for settings, round trip, validation, time edge cases, persistence and host geometry; QML integration tests for load, bindings, settings toggles, font status and animation behavior; visual tests at fixed timestamp and animation phases; Windows manual smoke test. Keep Qt runtime logs; do not suppress failures.
6. Build portable on Windows using PyInstaller onedir first, pin dependency versions, include QtQuick/QtCore/Layouts/Controls/Dialogs plugins, fonts and licenses. No reliance on globally installed Qt or Python. Smoke-test on clean Windows 11 profile (100/125/150/200% DPI, one/multiple monitors, sleep/resume, Explorer restart). Deliver ZIP + checksum, build instructions and honest test evidence; no release upload unless separately authorized.

### 7. Acceptance matrix
- Seven themes at 300x164 baseline; 206x164 with both right tiles hidden, 300x122 with weekday hidden, 206x122 all optional fields off; date/seconds alone, all combinations.
- Six tile fonts and six weekday choices, including specific system font comparison; matching Anurati only when legitimately supplied. Validate actual fonts (not just family string).
- Three transparency sliders individually 0, 25, 50, 75, 100; mixed cases; seconds color default and non-default including red/alpha. Same wallpaper and fixed accent baseline.
- Time 00:00:00, 11:59:59→12:00:00, 12:59:59→13:00:00, 23:59:59→00:00:00, date month/year change, locale FR/EN, timezone/DST and resumed clock.
- Animations unchanged source hash; sample 0, ~62,125,~222,320ms; compare positions, clips, old/new text, easing, marker, shadow; unchanged tiles don't flip; toggle disabled mid-animation; hidden/show; rapid value change. Real frame capture at 60+ Hz when available; timing tolerance proposed one 60Hz frame, not arbitrary redesign.
- Visual compare equal logical size, DPI, Qt render version, font, palette, time, background/alpha. Require same geometry/strings/colors; use pixel/SSIM diff per mask with proposed thresholds SSIM >= .99 and no geometry drift beyond 1 logical pixel, with manually inspected differences and explicit approval of platform antialias variations. This is a proposed test gate, not achieved evidence. Never claim literal pixel identity based only on approximate screenshot metrics.
- Windows host: taskbar/Alt-Tab policy, focus, editing/lock, resize, saved placement, desktop visibility/Win+D, Explorer restart, display unplug, mixed DPI, shutdown, startup opt-in. Measure idle CPU/RAM/frame pacing on user hardware; no hard performance guarantee. Compare against same conditions and log.
- Reproducible build, no KDE or YASB dependency; original commit and repo unchanged. Record passing, failing, skipped and blocked tests separately. Phase 1 is not complete until Windows runtime and visual parity validated against KDE, or owner explicitly approves limited provisional status.

### 8. Risks and open decisions
High: no reference KDE runtime capture provided; Windows compositor, Qt texture/CurveRendering, screen scale and default system fonts can cause pixel differences. High: native desktop layering and Win+D behavior; never promise unsupported Explorer hacks. High: automatic Wallpaper Accent algorithm equivalence not established. Medium: Anurati unbundled/license; use authorized user-provided path only. Medium: locale/font rendering differences and QML Canvas backend. Medium: source project license unspecified, clarify before distribution. Low: config type mismatch or corruption; test all keys. No implementation, release, git write or Windows/KDE runtime verification was performed in this static audit.

Official API references: https://doc.qt.io/qtforpython-6.11/PySide6/QtQuick/QQuickView.html ; https://learn.microsoft.com/windows/win32/api/shobjidl_core/nf-shobjidl_core-idesktopwallpaper-getwallpaper ; https://learn.microsoft.com/windows/win32/api/dwmapi/nf-dwmapi-dwmgetcolorizationcolor .
