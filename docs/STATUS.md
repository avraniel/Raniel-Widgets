# Local preview status · 18 December 2026

Phase 0 source audit and Windows feasibility checks ran. The full gate is open pending KDE captures and desktop behavior checks. Phase 1 has a working provisional Windows implementation. Final acceptance is pending. See parity-matrix.md for individual results.

- 17 pytest tests passed with no failures or skips. See tests.txt. Direct3D 11 and Qt 6.12.1 were used. The basic render loop avoids the automated capture stall seen with the initial threaded spike.
- The recorded live property trace took 325.26 ms for the 320 ms flip. The continuous property trace is separate from the five deterministic screenshots.
- Source host profiling over 9.997 seconds used 0.219 CPU seconds and reported 110.2 MiB working set. This short sample is not a performance guarantee.
- The system was connected to two screens. The transparent host is a regular nonactivating tool window. Show Desktop may hide it. Use the tray icon for recovery.
- Known visual variables are the system font, Anurati availability, rasterization, wallpaper accent extraction and Windows shell integration. No change was made to compensate for an assumed KDE appearance.
- PyInstaller reported a missing optional Qt Labs asset downloader plugin. The application does not import it. Runtime uses local assets.
- No upstream write, remote creation, publication, license change, Explorer restart, login change or system display setting change was performed.
