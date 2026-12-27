$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Resolve-Path "$PSScriptRoot/../..")
python tools/gate.py build -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup -Y --python-exit-code 1 -P blender/down/build.py -- @args
exit $LASTEXITCODE
