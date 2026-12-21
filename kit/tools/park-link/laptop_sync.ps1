#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$LinkDir,
    [ValidateRange(1, 3600)][int]$IntervalSeconds = 20
)
. "$PSScriptRoot\link_common.ps1"
$link = Get-LinkRoot $LinkDir
if ($link -eq (Get-LocalPath "$PSScriptRoot\..\..")) { throw 'Use the link clone, not the project.' }
$status = Join-Path (Split-Path -Parent $link) 'park_link_laptop_status.json'
$state = [ordered]@{ time = ''; last_pull = $null; last_push = $null; last_error = '' }
$lock = Enter-LinkMutex 'laptop'
try {
    Write-Host "Laptop sync. Ctrl+C stops it. Status: $status"
    while ($true) {
        try {
            Receive-Link $link 'laptop'
            $state.last_pull = Get-TimeText
            foreach ($dir in 'kit','to_park') { New-Folder "$link\$dir" }
            if (Send-Link $link 'laptop') { $state.last_push = Get-TimeText }
            $state.last_error = ''
        } catch {
            $state.last_error = $_.Exception.Message
            Write-Warning $state.last_error
        }
        $state.time = Get-TimeText
        try { Write-JsonFile $status $state } catch { Write-Warning 'Cannot save laptop status.' }
        Start-Sleep -Seconds $IntervalSeconds
    }
} finally {
    $lock.ReleaseMutex()
    $lock.Dispose()
}
