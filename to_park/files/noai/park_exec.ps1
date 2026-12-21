#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$ProjectDir,
    [ValidateRange(1, 3600)][int]$PollSeconds = 3,
    [string]$StopAt = '06:45'
)
. (Join-Path $ProjectDir 'tools\park-link\link_common.ps1')
. "$PSScriptRoot\park_process.ps1"
$project = Get-LocalPath $ProjectDir
$deadline = Get-ParkDeadline $StopAt
$cmd = "$project\park_files\cmd"
$logs = "$project\cmd_logs"
$out = "$project\bakeoff\results\cmd_out"
$stopped = "$out\EXECUTOR_STOPPED.txt"

function Publish-Tail([string]$Name) {
    $log = "$logs\$Name.log"
    Assert-PlainPath $log
    if (![IO.File]::Exists($log)) { return }
    $source = [IO.File]::Open($log, 'Open', 'Read', 'ReadWrite, Delete')
    $tmp = "$logs\$([guid]::NewGuid()).tmp"
    try {
        $length = $source.Length
        $count = [int][Math]::Min([long]300KB, $length)
        $source.Position = $length - $count
        $reader = [IO.BinaryReader]::new($source)
        [IO.File]::WriteAllBytes($tmp, $reader.ReadBytes($count))
        Copy-PlainFile $tmp "$out\$Name.log" -ForceCopy
    } finally {
        $source.Dispose()
        [IO.File]::Delete($tmp)
    }
}

function Complete-Script([string]$Name, [datetimeoffset]$Start, [int]$Code, [string]$Reason) {
    $end = [datetimeoffset]::Now
    Publish-Tail $Name
    Write-JsonFile "$out\$Name.exit" ([ordered]@{
        exit_code = $Code; start = $Start.ToString('o'); end = $end.ToString('o')
        seconds = [math]::Round(($end - $Start).TotalSeconds, 3)
        timed_out = $Reason -eq 'timeout'; interrupted = $Reason -eq 'interrupted'; reason = $Reason
    })
    Write-Host "$Name ended ($Reason, code $Code)"
}

function Get-ScriptLimit([string]$Path) {
    $reader = [IO.File]::OpenText($Path)
    try { $first = $reader.ReadLine() } finally { $reader.Dispose() }
    if ($first -match '^#\s*timeout_minutes:\s*(\d+)\s*$') {
        return [math]::Max(1.0, [math]::Min(240.0, [double]$Matches[1]))
    }
    return 60
}

function Get-StopFlag {
    foreach ($flag in 'STOP_NOW','STOP') {
        if ([IO.File]::Exists("$cmd\$flag")) { return $flag }
    }
    return $null
}

$lock = Enter-LinkMutex 'executor'
$tree = $running = $since = $null
try {
    foreach ($dir in $cmd,$logs,$out) { New-Folder $dir }
    Assert-PlainPath $stopped
    [IO.File]::Delete($stopped)
    Initialize-ParkProcess $logs
    Write-Host "Park executor. Watching $cmd until $StopAt local time."
    # Never reattempt a claimed script, even if its source has disappeared.
    foreach ($mark in ([IO.DirectoryInfo]$out).GetFiles('*.started')) {
        if ($mark.Extension -ne '.started' -or [IO.File]::Exists("$out\$($mark.BaseName).exit")) { continue }
        Assert-PlainPath $mark.FullName
        Complete-Script $mark.BaseName $mark.LastWriteTime 125 'interrupted'
    }
    while ($true) {
        $flag = Get-StopFlag
        $cutoff = (Get-Date) -ge $deadline
        if ($tree) {
            $reason = $null
            if ($tree.Root.HasExited) { $reason = 'finished'; $code = $tree.Root.ExitCode }
            elseif ($cutoff) { $reason = 'StopAt'; $code = 130 }
            elseif ($flag -eq 'STOP_NOW') { $reason = 'STOP_NOW'; $code = 130 }
            elseif ([datetimeoffset]::Now -ge $expires) { $reason = 'timeout'; $code = 124 }
            if ($reason) {
                $tree.Dispose()
                $tree = $null
                Complete-Script $running $since $code $reason
                $running = $since = $null
            } else { Publish-Tail $running }
        }
        Assert-PlainPath $cmd
        $queue = @(([IO.DirectoryInfo]$cmd).GetFiles('*.ps1') | Where-Object {
            $_.Extension -eq '.ps1' -and (Test-PlainName $_.BaseName) -and
            ![IO.File]::Exists("$out\$($_.BaseName).exit") -and
            ![IO.File]::Exists("$out\$($_.BaseName).started")
        } | Sort-Object Name)
        if (!$tree -and !$flag -and !$cutoff -and $queue.Count) {
            $file = $queue[0]
            Assert-PlainPath $file.FullName
            $minutes = Get-ScriptLimit $file.FullName
            if ((Get-StopFlag) -or (Get-Date) -ge $deadline) { continue }
            $running = $file.BaseName
            $since = [datetimeoffset]::Now
            $expires = $since.AddMinutes($minutes)
            Write-JsonFile "$out\$running.started" @{ start = $since.ToString('o') }
            $queue = @($queue | Select-Object -Skip 1)
            $arguments = '-NoProfile -ExecutionPolicy Bypass -File "' + $file.FullName + '"'
            Write-Host "Starting $running ($minutes minutes maximum)"
            try {
                Assert-PlainPath "$logs\$running.log"
                $tree = [ParkTree]::new("$PSHOME\powershell.exe", $arguments, $project, "$logs\$running.log")
            } catch {
                Write-Warning $_.Exception.Message
                Complete-Script $running $since 126 'launch_failed'
                $running = $since = $null
            }
        }
        $beat = [ordered]@{
            time = Get-TimeText; computer = [Environment]::MachineName; running = $running
            since = $(if ($since) { $since.ToString('o') } else { $null })
            waiting = $queue.Count; queue = @($queue | ForEach-Object { $_.BaseName })
            done = ([IO.DirectoryInfo]$out).GetFiles('*.exit').Length
            stop = if ($cutoff) { 'StopAt' } else { $flag }; stop_at = $StopAt
        }
        Write-JsonFile "$out\executor.json" $beat
        if ($cutoff) {
            [IO.File]::WriteAllText($stopped, "Stopped at $(Get-TimeText) (StopAt $StopAt)", $Utf8)
            break
        }
        $ms = [math]::Min([double]($PollSeconds * 1000), ($deadline - (Get-Date)).TotalMilliseconds)
        if ($tree) {
            $ms = [math]::Min($ms, ($expires - [datetimeoffset]::Now).TotalMilliseconds)
            if ($ms -gt 0) { [void]$tree.Root.WaitForExit([int]$ms) }
        } elseif ($ms -gt 0) { Start-Sleep -Milliseconds ([int]$ms) }
    }
} finally {
    if ($tree) { $tree.Dispose() }
    $lock.ReleaseMutex()
    $lock.Dispose()
}
