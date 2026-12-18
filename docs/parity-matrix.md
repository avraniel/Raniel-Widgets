# Windows evidence and outstanding comparisons

All visual comparisons against KDE remain pending. The source and its supplied audit are the baseline. No KDE reference images were synthesized.

| Area | Windows evidence | Remaining verification |
|---|---|---|
| Source | 18 blobs, ZIP CRC and 16 file matches, hashes for unchanged QML and all font assets | None for pinned bytes |
| Appearance | 12 keys and defaults, live draft, reset, Apply, OK, Cancel, close, alpha picker, independent opacity sweeps at 0/25/50/75/100 | Manual mixed-opacity image review |
| Themes | Seven distinct actual Qt Quick captures, transparent corners, Glass alpha 136, OnePlus Poppins | Compare each against KDE |
| Layout | All eight visibility permutations at the four ideal sizes | Compare text fit, seams and coordinates within one logical pixel |
| Fonts | Six choices per picker. Loader families Chakra Petch, Orbitron, Barlow and Poppins. Segoe UI fallback | Anurati absent. KDE system font and glyph rasterization unknown |
| Clock | Injected EN/FR, AM/PM, noon, midnight, year change, spring/fall clock jumps, actual hide/show resync | Physical sleep/resume and OS timezone changes |
| Flip | Unmodified source, restart, disable, unchanged tiles, five controlled frames in animation/, live property trace in pacing.json | Synchronized KDE video and physical display frame pacing within one 60 Hz frame |
| Wallpaper | Real IDesktopWallpaper calls on two monitors, cache and worker return path. Test RGB #4889c7 for previews | Automatic KDE equivalence, slideshow and solid-color transitions |
| Desktop | Tool, no activate and no topmost Win32 flags. Two real displays at 125% and 300%. Qt scale overrides at 100%, 150%, 200%. QtTest mouse move, resize, lock, restore. Simulated screen loss | Win+D, taskbar and Alt-Tab observation, Explorer restart, physical unplug, native 100/150/200%, startup across login |
| Packaging | Windows native PyInstaller onedir, smoke launch and shutdown log regression test | Clean Windows profile and offline second machine |

## Capture protocol

Use the pinned commit, 300 × 164 logical pixels, 375 × 205 physical pixels, en_US and the local wall clock at 2026-12-18 16:27:38. Keep the default settings except theme index. Use a fixed #4889c7 accent for theme 3. Record default system family, external font availability, Qt version and scale. The phase samples use a seconds change from 38 to 39 at 0, 62, 125, 222 and 320 ms. The harness directly sets the original fold property with its animation paused.

The proposed gate is SSIM ≥ 0.99 with manual diff review, at most one logical pixel of geometry drift and no unexplained visual differences. The comparison script reports per-channel SSIM and maximum absolute error. It cannot certify geometry or stylistic parity by itself. A self-comparison checked the tool only.
