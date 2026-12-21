#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$LinkDir,
    [Parameter(Mandatory)][string]$ProjectDir,
    [Parameter(Mandatory)][Security.SecureString]$LeadToken,
    [ValidateRange(1, 3600)][int]$IntervalSeconds = 20
)
. "$PSScriptRoot\link_common.ps1"
if (!$LeadToken.Length) { throw 'Missing lead token.' }
$link = Get-LinkRoot $LinkDir
$project = Get-ParkRoot $ProjectDir $link
$jobs = "$project\agent_jobs"
$ledger = "$jobs\park_delivered.txt"
$incoming = "$link\to_park"
$outgoing = "$link\from_park"
$smi = Get-Command nvidia-smi.exe -CommandType Application -ErrorAction SilentlyContinue

function Test-JobId([string]$Id) {
    return ($Id -cmatch '\A[A-Za-z0-9](?:[A-Za-z0-9._-]{0,78}[A-Za-z0-9])?\z' -and
        $Id -notmatch '\A(CON|PRN|AUX|NUL|COM\d|LPT\d)(\.|\z)')
}

function Send-InboxJob([IO.FileInfo]$File, [hashtable]$Seen) {
    Assert-PlainPath $File.FullName
    $raw = [IO.File]::ReadAllText($File.FullName)
    if ($raw -notmatch '^\s*\{') { return 'expected a JSON object' }
    try { $job = $raw | ConvertFrom-Json } catch { return 'invalid JSON' }
    if (!$job -or !$job.PSObject.Properties['id'] -or $job.id -isnot [string] -or
        !(Test-JobId $job.id)) { return 'bad or missing id' }
    $id = $job.id
    $tmp = "$jobs\inbox\$id.tmp"
    $target = "$jobs\inbox\$id.json"
    # The ledger is durable before publication. A leftover tmp means publication
    # was interrupted. The rename consumes it, even if the runner reads instantly.
    if ($Seen.ContainsKey($id) -and ![IO.File]::Exists($tmp)) { return }
    if ($job.PSObject.Properties['token']) { return 'send a job without a token' }
    if (!$job.PSObject.Properties['brief'] -or $job.brief -isnot [string] -or
        !(Test-PlainName $job.brief)) { return 'brief must be a plain file name' }
    $name = $job.brief
    $source = "$incoming\briefs\$name"
    Assert-PlainPath $source
    if (![IO.File]::Exists($source)) { return 'brief missing' }
    Assert-PlainPath $tmp
    Assert-PlainPath $target
    if ([IO.File]::Exists($target) -or [IO.Directory]::Exists("$jobs\running\$id") -or
        [IO.Directory]::Exists("$jobs\done\$id")) { return 'job id already in use' }
    $brief = "$jobs\briefs\$name"
    Assert-PlainPath $brief
    if ([IO.File]::Exists($brief)) {
        if ((Get-FileHash -LiteralPath $source).Hash -ne (Get-FileHash -LiteralPath $brief).Hash) {
            return 'brief name already has different content'
        }
    } else { Copy-PlainFile $source $brief }
    $job.brief = "agent_jobs\briefs\$name"
    $job | Add-Member -NotePropertyName token -NotePropertyValue ([Net.NetworkCredential]::new('', $LeadToken).Password)
    [IO.File]::WriteAllText($tmp, ($job | ConvertTo-Json -Depth 32), $Utf8)
    if (!$Seen.ContainsKey($id)) {
        [IO.File]::AppendAllText($ledger, ($id + [Environment]::NewLine), $Utf8)
        $Seen[$id] = $true
    }
    [IO.File]::Move($tmp, $target)
    Write-Host "Delivered $id"
}

function Receive-Jobs {
    Assert-PlainPath "$incoming\inbox"
    Assert-PlainPath $ledger
    $seen = @{}
    if ([IO.File]::Exists($ledger)) {
        foreach ($id in [IO.File]::ReadAllLines($ledger)) { $seen[$id] = $true }
    }
    $refused = @()
    if ([IO.Directory]::Exists("$incoming\inbox")) {
        foreach ($file in ([IO.DirectoryInfo]"$incoming\inbox").GetFiles('*.json')) {
            if ($file.Extension -ne '.json') { continue }
            # Never forward raw exception text, parsed JSON or the decorated job.
            try { $reason = Send-InboxJob $file $seen } catch { $reason = 'unsafe path or delivery failed' }
            if ($reason) { $refused += @{ file = $file.Name; reason = $reason } }
        }
    }
    Write-JsonFile "$outgoing\refusals.json" @{ refused = $refused }
}

function Invoke-ParkStep([string]$Label, [scriptblock]$Action) {
    try { & $Action } catch { $issues.Add("$Label failed: $($_.Exception.Message)") }
}

function Get-GpuStatus {
    if (!$smi) { throw 'nvidia-smi is missing' }
    $proc = [Diagnostics.Process]::new()
    $proc.StartInfo.FileName = $smi.Source
    $proc.StartInfo.Arguments = '--query-gpu=name,memory.used,utilization.gpu --format=csv,noheader'
    $proc.StartInfo.UseShellExecute = $false
    $proc.StartInfo.CreateNoWindow = $true
    $proc.StartInfo.RedirectStandardOutput = $true
    try {
        [void]$proc.Start()
        $output = $proc.StandardOutput.ReadToEndAsync()
        if (!$proc.WaitForExit(5000)) { $proc.Kill(); throw 'nvidia-smi timed out' }
        if ($proc.ExitCode) { throw 'nvidia-smi failed' }
        $output.Result.Trim() -split '\r?\n'
    } finally { $proc.Dispose() }
}

function Publish-Rejections {
    $root = "$jobs\rejected"
    Assert-PlainPath $root
    if (![IO.Directory]::Exists($root)) { return }
    foreach ($file in ([IO.DirectoryInfo]$root).GetFiles('*.reason.txt')) {
        if ((Test-PlainName $file.Name) -and $file.Name.EndsWith('.reason.txt')) {
            Invoke-ParkStep $file.Name { Copy-PlainFile $file.FullName "$outgoing\rejected\$($file.Name)" }
        }
    }
}

function Publish-Done {
    Assert-PlainPath "$jobs\done"
    if (![IO.Directory]::Exists("$jobs\done")) { return }
    foreach ($dir in ([IO.DirectoryInfo]"$jobs\done").GetDirectories()) {
        if (!(Test-JobId $dir.Name)) { continue }
        $dest = "$outgoing\done\$($dir.Name)"
        foreach ($name in 'result.json','last_message.md') {
            Invoke-ParkStep $name { Copy-PlainFile "$($dir.FullName)\$name" "$dest\$name" }
        }
        Invoke-ParkStep 'stderr.log' {
            $log = "$($dir.FullName)\stderr.log"
            Assert-PlainPath $log
            if (![IO.File]::Exists($log)) { return }
            New-Folder $dest
            Assert-PlainPath "$dest\stderr.log"
            $stream = [IO.File]::Open($log, 'Open', 'Read', 'ReadWrite, Delete')
            try {
                $stream.Position = [Math]::Max([long]0, $stream.Length - 16000)
                $tail = [IO.StreamReader]::new($stream, $Utf8).ReadToEnd()
            } finally { $stream.Dispose() }
            $tail = $tail.Substring([Math]::Max(0, $tail.Length - 4000))
            [IO.File]::WriteAllText("$dest\stderr.log", $tail, $Utf8)
        }
    }
}

function Publish-Results {
    $results = "$project\bakeoff\results"
    $files = @{}
    $bytes = 0L
    foreach ($file in (Get-TreeFiles $results $issues | Sort-Object FullName)) {
        if ($file.Length -gt 2MB -or $file.Extension -match '^\.(mp4|m4v|mov|avi|webm|mkv|wmv|flv|mp[e]?g|m2ts|mts|ts|3gp|ogv|vob|mxf|h264|h265|hevc|yuv)$') { continue }
        if ($files.Count -ge 3000 -or ($bytes + $file.Length) -gt 300MB) {
            $beat.results_skipped++
            continue
        }
        $bytes += $file.Length
        $files[$file.FullName.Substring($results.Length + 1)] = $file
    }
    Copy-FileList "$outgoing\results" $files -Mirror -Issues $issues
}

$lock = Enter-LinkMutex 'park'
try {
    New-Folder "$jobs\inbox"
    New-Folder "$jobs\briefs"
    Reset-ParkInbox $jobs
    $round = 0
    $prior = @()
    Write-Host 'Park sync. Ctrl+C stops this loop.'
    while ($true) {
        $round++
        $issues = [Collections.Generic.List[string]]::new()
        $beat = [ordered]@{
            time = ''; computer = [Environment]::MachineName; loop_count = $round
            free_bytes = $null; gpu = @(); results_skipped = 0; errors = @()
        }
        Invoke-ParkStep 'pull' { Receive-Link $link 'park' }
        Invoke-ParkStep 'park_files' {
            foreach ($file in Get-TreeFiles "$incoming\files" $issues) {
                $relative = $file.FullName.Substring("$incoming\files\".Length)
                Invoke-ParkStep $relative { Copy-PlainFile $file.FullName "$project\park_files\$relative" -KeepNewer }
            }
        }
        Invoke-ParkStep 'jobs' { Receive-Jobs }
        Invoke-ParkStep 'ledger' {
            Assert-PlainPath $ledger
            $ids = @()
            if ([IO.File]::Exists($ledger)) { $ids = [IO.File]::ReadAllLines($ledger) }
            Write-JsonFile "$outgoing\delivered.json" $ids
        }
        Invoke-ParkStep 'runner status' { Copy-PlainFile "$jobs\runner_status.json" "$outgoing\status\runner_status.json" }
        Invoke-ParkStep 'build log' { Copy-PlainFile "$project\docs\BUILD_LOG.md" "$outgoing\docs\BUILD_LOG.md" }
        Invoke-ParkStep 'rejected' { Publish-Rejections }
        Invoke-ParkStep 'done' { Publish-Done }
        Invoke-ParkStep 'results' { Publish-Results }
        Invoke-ParkStep 'disk' { $beat.free_bytes = [IO.DriveInfo]::new([IO.Path]::GetPathRoot($project)).AvailableFreeSpace }
        Invoke-ParkStep 'GPU' { $beat.gpu = @(Get-GpuStatus) }
        # Push and heartbeat failures can only travel in a later heartbeat.
        $beat.time = Get-TimeText
        $beat.errors = @($prior) + $issues.ToArray()
        $prior = @()
        foreach ($message in $issues) { Write-Warning $message }
        try { Write-JsonFile "$outgoing\heartbeat.json" $beat }
        catch { $prior += "heartbeat failed: $($_.Exception.Message)" }
        try { [void](Send-Link $link 'park') }
        catch { $prior += "push failed: $($_.Exception.Message)" }
        foreach ($message in $prior) { Write-Warning $message }
        Start-Sleep -Seconds $IntervalSeconds
    }
} finally {
    $lock.ReleaseMutex()
    $lock.Dispose()
}
