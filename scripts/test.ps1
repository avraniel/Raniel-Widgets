Set-Location "$PSScriptRoot/.."
New-Item -ItemType Directory -Force build | Out-Null
& .venv/Scripts/python.exe -m pytest -q --basetemp="build/test-$([guid]::NewGuid())"
exit $LASTEXITCODE
