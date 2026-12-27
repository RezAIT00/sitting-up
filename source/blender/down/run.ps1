$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Resolve-Path "$PSScriptRoot/../..")
$exe = $env:SITTING_UP_BLENDER
if (-not $exe) {
    $found = Get-Command blender.exe -ErrorAction SilentlyContinue
    if ($found) { $exe = $found.Source }
}
if (-not $exe) {
    $portable = Join-Path ([IO.Path]::GetPathRoot($PSScriptRoot)) 'Blender'
    $installed = Join-Path $env:ProgramFiles 'Blender Foundation'
    $found = Get-ChildItem -Path "$portable/blender-*/blender.exe","$installed/Blender */blender.exe" -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($found) { $exe = $found.FullName }
}
if (-not $exe) { throw 'Set SITTING_UP_BLENDER to the Blender executable or put blender.exe on PATH.' }
python tools/gate.py build -- $exe -b --factory-startup -Y --python-exit-code 1 -P blender/down/build.py -- @args
exit $LASTEXITCODE
