Set-Location "$PSScriptRoot/.."
& .venv/Scripts/python.exe src/launch.py
exit $LASTEXITCODE
