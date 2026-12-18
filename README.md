# Raniel Widgets · Windows 11

Standalone Split-Flap Board based on avraniel/kdewidget v1.17. This is a local Windows x64 preview. KDE screenshot comparison is pending.

## Run

Extract the entire RanielWidgets.zip. Open RanielWidgets/RanielWidgets.exe with its _internal folder beside it. No Python installation, KDE, network, admin access or additional desktop host is required to run the bundle. Keep the folder in place if you enable startup.

- Right-click the board or tray icon for Configure, Lock position, Restore position and size, font selection, startup or Quit.
- Right-click the board or tray icon and choose Size. Try 150% or 200% for a larger clock. Presets use the current layout and are saved automatically.
- Drag an unlocked board to move it. Drag the bottom-right 18 logical pixels to resize it. The original layout scales uniformly in the available rectangle.
- Configure previews changes live. Apply saves, OK saves and closes, Cancel or closing the window discards the draft. Restore Defaults stages the original appearance.
- A single tray click brings the board back. Double-click opens settings. The normal transparent tool window can be covered or hidden by Show Desktop. It is not attached to Explorer.
- Anurati is external. Select an authorized local OTF or TTF using the menu. Missing Anurati uses the original system fallback, reported in the menu and tray tooltip.
- Start with Windows is off by default. Turn it off before moving or deleting the bundle. No registry entry is created unless enabled.
- Settings and logs live under %LOCALAPPDATA%/RanielWidgets. Invalid JSON is preserved under a timestamped .corrupt name.

## From the source workspace

Use PowerShell at the repository root with Python 3.13.15. Dependency installation needs internet access.

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\scripts\run.ps1
.\scripts\test.ps1
.\scripts\build.ps1
Get-FileHash .\dist\RanielWidgets.zip -Algorithm SHA256
~~~

The build script replaces the generated dist/RanielWidgets directory, runs a temporary packaged smoke check, archives the directory, verifies ZIP CRCs and writes dist/RanielWidgets.zip.sha256. Never put personal files in the build output.

## Verification

Open docs/previews/index.html for all seven Windows theme captures. See docs/STATUS.md, docs/parity-matrix.md, docs/source-audit.md and docs/Board.diff in the source workspace. Tests save additional PNGs under captures. Use the same names, dimensions, time, locale, font state and explicit accent for KDE captures. Compare matching RGBA PNGs with the command below and inspect captures/diffs manually. Desktop screenshots with a composited background require identical backgrounds on both sides.

~~~powershell
.\.venv\Scripts\python.exe scripts/compare.py path\to\kde-captures docs/previews
~~~

See THIRD_PARTY_NOTICES.md. No project license has been assigned and no publication is included.
