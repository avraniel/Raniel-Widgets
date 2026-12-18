param([string]$OutputFolder = "dist")
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
$python = ".venv/Scripts/python.exe"
$assets = "src/raniel_widgets/widgets/split_flap_board"
$dest = "raniel_widgets/widgets/split_flap_board"
& $python -m PyInstaller --distpath $OutputFolder --noconfirm --onedir --windowed --name RanielWidgets --paths src --add-data "$assets/ui/*.qml:$dest/ui" --add-data "$assets/manifest.json:$dest" --add-data "$assets/fonts/*.ttf:$dest/fonts" --add-data "$assets/fonts/*-OFL.txt:$dest/fonts" --exclude-module numpy --exclude-module scipy --exclude-module PIL src/launch.py
if ($LASTEXITCODE) {throw "PyInstaller failed"}
$bundle = "$OutputFolder/RanielWidgets"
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
& $python scripts/archive.py $OutputFolder
if ($LASTEXITCODE) {throw "Archive failed"}
& $python scripts/verify_bundle.py $OutputFolder
if ($LASTEXITCODE) {throw "Extracted app verification failed"}
