# Runtime design

One QApplication owns two QQuickViews and a tray menu. The board is a transparent nonactivating tool window. Qt's basic render loop keeps Qt Quick on the GUI thread with Direct3D 11. The initial threaded spike stalled during automated capture. The basic loop rendered reliably. No WorkerW attachment, injection or forced topmost behavior is used. A tray click restores the window after desktop hiding.

The appearance view uses the original cfg aliases. Draft changes go straight to Board while persistence uses committed values. Restore Defaults edits the draft. Apply saves it, OK saves and closes, Cancel and window close revert. Writes use a temporary file in the settings directory, flush and atomic replace. A malformed file is renamed before defaults load. Placement writes are debounced and recovery clamps to available screen rectangles. Windows startup writes the current user's Run value only on explicit toggle.

Wallpaper Accent requests IDesktopWallpaper through comtypes in a Qt worker thread. Monitor origins select the wallpaper. A 48-pixel sample is grouped by hue, saturation and brightness and weighted for chroma and brightness. Path and modification time are cached per origin. The host checks on theme activation, screen changes and every 30 seconds in theme 3. DWM then system palette highlight supply fallbacks. KDE's automatic extraction may differ.

Tests stop the original timer through QObject and write the original now property. The frame harness pauses the real animation and sets fold at points on the two original easing curves. It leaves production code untouched. See docs/pacing.json for an independent live QML fold trace.
