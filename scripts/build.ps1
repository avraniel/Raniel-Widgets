$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
$python = ".venv/Scripts/python.exe"
& $python -m PyInstaller --noconfirm --onedir --windowed --name RanielWidgets --paths src --add-data "src/raniel_widgets/widgets:raniel_widgets/widgets" --exclude-module numpy --exclude-module scipy --exclude-module PIL src/launch.py
if ($LASTEXITCODE) {throw "PyInstaller failed"}
$bundle = "dist/RanielWidgets"
Copy-Item README.md,THIRD_PARTY_NOTICES.md,RELEASE.md $bundle
$licenses = New-Item -ItemType Directory -Force "$bundle/licenses"
foreach ($package in 'comtypes','pyside6_essentials','shiboken6','pyinstaller') {
    Get-ChildItem ".venv/Lib/site-packages/$package-*.dist-info/licenses" -Directory | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination "$licenses/$package" -Recurse -Force
    }
}
$base = & $python -c "import sys;print(sys.base_prefix)"
Copy-Item "$base/LICENSE.txt" "$licenses/python.txt"
Copy-Item docs/licenses/* $licenses
$proc=Start-Process -FilePath "$bundle/RanielWidgets.exe" -ArgumentList '--smoke' -WindowStyle Hidden -PassThru
if (!$proc.WaitForExit(30000) -or $proc.ExitCode -ne 0) {throw 'Packaged smoke test failed'}
& $python scripts/archive.py
if ($LASTEXITCODE) {throw "Archive failed"}
& $python scripts/verify_bundle.py
if ($LASTEXITCODE) {throw "Extracted app verification failed"}
