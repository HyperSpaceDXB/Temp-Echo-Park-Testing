# timeout_minutes: 1
$ErrorActionPreference = 'Stop'
$sleeper = Start-Process "$PSHOME\powershell.exe" -ArgumentList '-NoProfile -Command Start-Sleep 180' -WindowStyle Hidden -PassThru
Set-Content .\cmd_logs\sleep.pid $sleeper.Id
Write-Output 'Sleeping for 180 seconds with a child'
Start-Sleep 180
Write-Output 'Unexpected end'
