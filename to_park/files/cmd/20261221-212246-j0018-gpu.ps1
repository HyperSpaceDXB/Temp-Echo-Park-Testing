# timeout_minutes: 3
$ErrorActionPreference = 'Stop'
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
if ($LASTEXITCODE) { exit $LASTEXITCODE }
Get-ChildItem -LiteralPath .\bakeoff\clips -File | Select-Object Name,Length
& .\tools\bin\uv.exe --version
