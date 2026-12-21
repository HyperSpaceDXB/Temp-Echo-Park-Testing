#requires -Version 5.1
<#
.SYNOPSIS
  Echo Park agent runner. Runs local Codex agents from job files that the lead (Claude) writes.

.DESCRIPTION
  Watches <project>\agent_jobs\inbox for *.json job files. For each valid job it starts
  "codex exec" with the model and reasoning effort the job asks for, feeds it the job's
  brief on stdin, and stores the event log, the final message and the exit code under
  agent_jobs\done\<job id>.

  It never runs anything except "codex exec", called by its full path. A job that does
  not carry the lead token is refused. While the file agent_jobs\STOP exists, no new job
  is started.

  Start:      powershell -ExecutionPolicy Bypass -File tools\agent-runner\runner.ps1 -TokenHash <hash>
  Self test:  powershell -ExecutionPolicy Bypass -File tools\agent-runner\runner.ps1 -SelfTest
  Pause:      create an empty file agent_jobs\STOP (delete it to resume)
  Stop:       Ctrl+C in this window. Agents that are already running finish on their own.

  This file is plain ASCII on purpose, so Windows PowerShell 5.1 reads it correctly.
#>
[CmdletBinding()]
param(
    # SHA-256 (hex) of the lead token. Jobs must carry the matching token.
    [string]$TokenHash = '',
    # Run without the token check. Anything dropped into the inbox is then executed.
    [switch]$NoToken,
    # Project folder. Default: two levels above this script.
    [string]$ProjectRoot = '',
    # How many agents may run at the same time.
    [ValidateRange(1, 32)]
    [int]$MaxParallel = 3,
    [ValidateRange(1, 60)]
    [int]$PollSeconds = 2,
    # Passed to "codex exec -s". danger-full-access means no sandbox.
    [ValidateSet('danger-full-access', 'workspace-write', 'read-only')]
    [string]$Sandbox = 'danger-full-access',
    [ValidateRange(1, 720)]
    [int]$DefaultTimeoutMinutes = 60,
    # Check the queue mechanics with a stub instead of Codex, then exit.
    [switch]$SelfTest
)

Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'

# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------

$script:Utf8NoBom     = New-Object System.Text.UTF8Encoding($false)
$script:AsciiEncoding = New-Object System.Text.ASCIIEncoding
$script:Invariant     = [System.Globalization.CultureInfo]::InvariantCulture
$script:StartFailures = @{}
$script:MoveWarned    = @{}
$script:WantedHash    = ''
$script:CodexPath     = ''

function Write-TextFile([string]$Path, [string]$Text) {
    [System.IO.File]::WriteAllText($Path, $Text, $script:Utf8NoBom)
}

function Read-TextFile([string]$Path) {
    return [System.IO.File]::ReadAllText($Path, [System.Text.Encoding]::UTF8)
}

function Get-Sha256Hex([string]$Text) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $hashBytes = $sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($Text))
    } finally {
        $sha.Dispose()
    }
    return (($hashBytes | ForEach-Object { $_.ToString('x2') }) -join '')
}

function Say([string]$Message) {
    Write-Host ('[' + (Get-Date).ToString('HH:mm:ss', $script:Invariant) + '] ' + $Message)
}

function Get-NowIso {
    return (Get-Date).ToString('yyyy-MM-ddTHH:mm:ssK', $script:Invariant)
}

function Get-Stamp {
    return (Get-Date).ToString('yyyyMMdd-HHmmss', $script:Invariant)
}

function Get-UnixNow {
    return [int64]([System.DateTimeOffset]::UtcNow.ToUnixTimeSeconds())
}

function Get-Prop($Object, [string]$Name, $Default) {
    if ($null -eq $Object) { return $Default }
    $names = @($Object.PSObject.Properties | ForEach-Object { $_.Name })
    if ($names -contains $Name) {
        $value = $Object.$Name
        if ($null -ne $value) { return $value }
    }
    return $Default
}

function ConvertTo-IsoText($Value) {
    # PowerShell 7 turns ISO date strings in JSON into DateTime objects. Keep them ISO.
    if ($Value -is [datetime]) {
        return $Value.ToString('yyyy-MM-ddTHH:mm:ssK', $script:Invariant)
    }
    return [string]$Value
}

function Test-CmdSafePath([string]$PathText) {
    # run.cmd is written as ASCII, and cmd.exe expands % and ! and doubles ^ under "call".
    if ($PathText -cnotmatch '\A[\x20-\x7E]+\z') { return $false }
    if ($PathText -match '[%!^"]') { return $false }
    return $true
}

function Add-StartFailure([string]$Name) {
    $count = 1
    if ($script:StartFailures.ContainsKey($Name)) { $count = [int]$script:StartFailures[$Name] + 1 }
    $script:StartFailures[$Name] = $count
    return $count
}

function Clear-StartFailure([string]$Name) {
    if ($script:StartFailures.ContainsKey($Name)) { $script:StartFailures.Remove($Name) }
}

# ----------------------------------------------------------------------------
# Folders
# ----------------------------------------------------------------------------

if ([string]::IsNullOrWhiteSpace($ProjectRoot)) {
    $ProjectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
} else {
    $ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
}
$ProjectRoot = $ProjectRoot.TrimEnd('\')

if (-not (Test-CmdSafePath $ProjectRoot)) {
    Write-Host ('The project path contains characters this runner cannot pass to cmd.exe safely: ' + $ProjectRoot)
    Write-Host 'Use a path with plain ASCII characters and none of: % ! ^ "'
    exit 5
}

if ($SelfTest) {
    # The self test works in its own throwaway folder and never touches the real queue.
    $JobsRoot = Join-Path $ProjectRoot ('agent_jobs\_selftest-' + (Get-Stamp))
} else {
    $JobsRoot = Join-Path $ProjectRoot 'agent_jobs'
}
$Inbox    = Join-Path $JobsRoot 'inbox'
$Running  = Join-Path $JobsRoot 'running'
$Done     = Join-Path $JobsRoot 'done'
$Rejected = Join-Path $JobsRoot 'rejected'
$StopFile   = Join-Path $JobsRoot 'STOP'
$StatusFile = Join-Path $JobsRoot 'runner_status.json'

foreach ($folder in @($JobsRoot, $Inbox, $Running, $Done, $Rejected)) {
    if (-not (Test-Path -LiteralPath $folder)) {
        New-Item -ItemType Directory -Path $folder | Out-Null
    }
}

# Find codex once, by full path. cmd.exe would otherwise look in the job's folder first.
foreach ($candidate in @(Get-Command codex -CommandType Application -All -ErrorAction SilentlyContinue)) {
    $extension = [System.IO.Path]::GetExtension($candidate.Path).ToLowerInvariant()
    if (@('.exe', '.cmd', '.bat', '.com') -contains $extension) {
        $script:CodexPath = $candidate.Path
        break
    }
}

function Resolve-InsideProject([string]$PathText, [bool]$AllowRoot) {
    # Returns the full path when it exists and lies inside the project folder, else $null.
    if ([string]::IsNullOrWhiteSpace($PathText)) { return $null }
    $candidatePath = $PathText
    if (-not [System.IO.Path]::IsPathRooted($candidatePath)) {
        $candidatePath = Join-Path $ProjectRoot $candidatePath
    }
    try {
        $full = [System.IO.Path]::GetFullPath($candidatePath).TrimEnd('\')
    } catch {
        return $null
    }
    $isRoot = $full.Equals($ProjectRoot, [System.StringComparison]::OrdinalIgnoreCase)
    $isInside = $full.StartsWith($ProjectRoot + '\', [System.StringComparison]::OrdinalIgnoreCase)
    if (-not ($isInside -or ($AllowRoot -and $isRoot))) { return $null }
    if (-not (Test-Path -LiteralPath $full)) { return $null }
    return $full
}

# ----------------------------------------------------------------------------
# Jobs
# ----------------------------------------------------------------------------

function Deny-Job([System.IO.FileInfo]$File, [string]$Reason) {
    # The inbox copy may hold the lead token, so it is deleted. Only the reason is kept.
    $reasonFile = Join-Path $Rejected ((Get-Stamp) + '-' + $File.Name + '.reason.txt')
    Write-TextFile $reasonFile ($Reason + "`r`n")
    Remove-Item -LiteralPath $File.FullName -Force
    Clear-StartFailure $File.Name
    Say ('REJECTED ' + $File.Name + ': ' + $Reason)
}

function Test-OurProcess([int]$ProcessId, [int64]$StartFileTime) {
    # True only when the process is still running AND is the one we started (guards against PID reuse).
    if ($ProcessId -le 0) { return $false }
    $proc = Get-Process -Id $ProcessId -ErrorAction SilentlyContinue
    if ($null -eq $proc) { return $false }
    try {
        if ($proc.HasExited) { return $false }
        if ($StartFileTime -eq 0) {
            # Start time was not readable when the job began. Fall back to the wrapper's process name.
            return ($proc.ProcessName -eq 'cmd')
        }
        return ($proc.StartTime.ToFileTimeUtc() -eq $StartFileTime)
    } catch {
        return $false
    } finally {
        $proc.Dispose()
    }
}

function Start-AgentJob([System.IO.FileInfo]$File) {
    $raw = $null
    try {
        $raw = Read-TextFile $File.FullName
    } catch {
        # Probably still being written: try again next pass. Give up after 30 tries.
        if ((Add-StartFailure $File.Name) -ge 30) {
            try { Deny-Job $File 'job file could not be read' } catch { }
        }
        return
    }

    $job = $null
    try { $job = $raw | ConvertFrom-Json } catch { $job = $null }
    if ($null -eq $job) {
        # Could be a half-written file. Give it three passes before refusing it.
        if ((Add-StartFailure $File.Name) -ge 3) { Deny-Job $File 'not valid JSON' }
        return
    }

    $id = [string](Get-Prop $job 'id' '')
    if ($id -cnotmatch '\A[A-Za-z0-9](?:[A-Za-z0-9._-]{0,78}[A-Za-z0-9])?\z' -or $id -match '\A(CON|PRN|AUX|NUL|COM\d|LPT\d)(\.|\z)') {
        Deny-Job $File 'bad or missing id'
        return
    }

    if (-not $NoToken) {
        $token = [string](Get-Prop $job 'token' '')
        if ($token.Length -eq 0) { Deny-Job $File 'lead token missing'; return }
        if ((Get-Sha256Hex $token) -ne $script:WantedHash) { Deny-Job $File 'lead token wrong'; return }
    }

    $jobDir = Join-Path $Running $id
    if ((Test-Path -LiteralPath $jobDir) -or (Test-Path -LiteralPath (Join-Path $Done $id))) {
        Deny-Job $File ('job id already used: ' + $id)
        return
    }

    $runner = [string](Get-Prop $job 'runner' 'codex')
    $allowedRunners = @('codex')
    if ($SelfTest) { $allowedRunners = @('selftest') }
    if ($allowedRunners -notcontains $runner) { Deny-Job $File ('runner not allowed: ' + $runner); return }

    $model = [string](Get-Prop $job 'model' '')
    if ($model.Length -gt 0 -and $model -cnotmatch '\A[A-Za-z0-9][A-Za-z0-9._:-]{0,63}\z') { Deny-Job $File 'bad model name'; return }

    $effort = [string](Get-Prop $job 'effort' '')
    if ($effort.Length -gt 0 -and $effort -cnotmatch '\A[a-z]{1,16}\z') { Deny-Job $File 'bad effort value'; return }

    $briefPath = Resolve-InsideProject ([string](Get-Prop $job 'brief' '')) $false
    if ($null -eq $briefPath -or -not (Test-Path -LiteralPath $briefPath -PathType Leaf)) {
        Deny-Job $File 'brief missing or outside the project folder'
        return
    }

    $cwd = $ProjectRoot
    $cwdText = [string](Get-Prop $job 'cwd' '')
    if ($cwdText.Length -gt 0) {
        $cwd = Resolve-InsideProject $cwdText $true
        if ($null -eq $cwd -or -not (Test-Path -LiteralPath $cwd -PathType Container)) {
            Deny-Job $File 'cwd missing or outside the project folder'
            return
        }
        if (-not (Test-CmdSafePath $cwd)) { Deny-Job $File 'cwd contains characters cmd.exe cannot take safely'; return }
    }

    $timeoutMinutes = $DefaultTimeoutMinutes
    try { $timeoutMinutes = [int](Get-Prop $job 'timeout_minutes' $DefaultTimeoutMinutes) } catch { $timeoutMinutes = $DefaultTimeoutMinutes }
    if ($timeoutMinutes -lt 1 -or $timeoutMinutes -gt 720) { $timeoutMinutes = $DefaultTimeoutMinutes }

    # Everything checked. Remove the inbox copy first: it holds the token.
    Remove-Item -LiteralPath $File.FullName -Force
    Clear-StartFailure $File.Name

    New-Item -ItemType Directory -Path $jobDir | Out-Null

    # Write the record before anything else, so a failed start still leaves a job that gets closed out.
    $record = [ordered]@{
        id              = $id
        runner          = $runner
        model           = $model
        effort          = $effort
        sandbox         = $Sandbox
        cwd             = $cwd
        brief           = $briefPath
        timeout_minutes = $timeoutMinutes
        started         = (Get-NowIso)
        started_unix    = (Get-UnixNow)
        process_id      = 0
        process_start   = [int64]0
    }
    $recordFile = Join-Path $jobDir 'job.json'
    Write-TextFile $recordFile (($record | ConvertTo-Json -Depth 4) + "`r`n")

    $briefCopy   = Join-Path $jobDir 'brief.md'
    $lastMessage = Join-Path $jobDir 'last_message.md'
    $eventsFile  = Join-Path $jobDir 'events.jsonl'
    $stderrFile  = Join-Path $jobDir 'stderr.log'
    $exitFile    = Join-Path $jobDir 'exitcode.txt'
    $runCmd      = Join-Path $jobDir 'run.cmd'
    Copy-Item -LiteralPath $briefPath -Destination $briefCopy

    $commandLine = ''
    if ($runner -eq 'selftest') {
        $commandLine = '>"' + $lastMessage + '" type "' + $briefCopy + '"'
    } else {
        $parts = @('call', ('"' + $script:CodexPath + '"'), 'exec')
        if ($model.Length -gt 0)  { $parts += @('-m', $model) }
        if ($effort.Length -gt 0) { $parts += @('-c', ('model_reasoning_effort=' + $effort)) }
        $parts += @('-s', $Sandbox, '-C', ('"' + $cwd + '"'), '--skip-git-repo-check', '--json', '-o', ('"' + $lastMessage + '"'), '-')
        $commandLine = ($parts -join ' ') + ' < "' + $briefCopy + '" > "' + $eventsFile + '" 2> "' + $stderrFile + '"'
    }

    $cmdLines = @(
        '@echo off',
        ('cd /d "' + $cwd + '"'),
        $commandLine,
        ('>"' + $exitFile + '" echo %ERRORLEVEL%')
    )
    [System.IO.File]::WriteAllText($runCmd, (($cmdLines -join "`r`n") + "`r`n"), $script:AsciiEncoding)

    $proc = Start-Process -FilePath $env:ComSpec -ArgumentList ('/d /v:off /s /c ""' + $runCmd + '""') -WindowStyle Hidden -PassThru
    try {
        $record['process_id'] = $proc.Id
        try {
            $record['process_start'] = $proc.StartTime.ToFileTimeUtc()
        } catch {
            $record['process_start'] = [int64]0
        }
    } finally {
        $proc.Dispose()
    }
    Write-TextFile $recordFile (($record | ConvertTo-Json -Depth 4) + "`r`n")

    $shownModel = $model
    if ($shownModel.Length -eq 0) { $shownModel = '(codex default)' }
    $shownEffort = $effort
    if ($shownEffort.Length -eq 0) { $shownEffort = '(default)' }
    Say ('START    ' + $id + '  model=' + $shownModel + '  effort=' + $shownEffort + '  timeout=' + $timeoutMinutes + 'min')
}

function Write-OrphanResult([System.IO.DirectoryInfo]$Dir, [string]$Note) {
    $orphan = [ordered]@{
        id        = $Dir.Name
        status    = 'interrupted'
        exit_code = -1
        finished  = (Get-NowIso)
        note      = $Note
    }
    Write-TextFile (Join-Path $Dir.FullName 'result.json') (($orphan | ConvertTo-Json) + "`r`n")
    Say ('FINISHED ' + $Dir.Name + '  status=interrupted  (' + $Note + ')')
}

function Complete-OneJob([System.IO.DirectoryInfo]$Dir) {
    $jobFile    = Join-Path $Dir.FullName 'job.json'
    $resultFile = Join-Path $Dir.FullName 'result.json'
    $isYoung    = ($Dir.CreationTime -ge (Get-Date).AddMinutes(-2))

    if (-not (Test-Path -LiteralPath $resultFile)) {
        if (-not (Test-Path -LiteralPath $jobFile)) {
            # A folder without a record: a start that died half way. Close it out after two minutes.
            if ($isYoung) { return }
            Write-OrphanResult $Dir 'job.json missing'
        } else {
            $rec = $null
            try { $rec = (Read-TextFile $jobFile) | ConvertFrom-Json } catch { $rec = $null }
            if ($null -eq $rec) {
                if ($isYoung) { return }
                Write-OrphanResult $Dir 'job.json unreadable'
            } else {
                $procId         = [int](Get-Prop $rec 'process_id' 0)
                $procStart      = [int64](Get-Prop $rec 'process_start' 0)
                $startedUnix    = [int64](Get-Prop $rec 'started_unix' (Get-UnixNow))
                $timeoutSeconds = 60 * [int](Get-Prop $rec 'timeout_minutes' $DefaultTimeoutMinutes)
                $elapsed        = (Get-UnixNow) - $startedUnix
                $alive          = Test-OurProcess $procId $procStart
                $exitFile       = Join-Path $Dir.FullName 'exitcode.txt'

                $status = ''
                $exitCode = -1
                if ($alive -and $elapsed -gt $timeoutSeconds) {
                    $taskkill = Join-Path $env:SystemRoot 'System32\taskkill.exe'
                    Start-Process -FilePath $taskkill -ArgumentList ('/PID ' + $procId + ' /T /F') -WindowStyle Hidden -Wait
                    $status = 'timeout'
                } elseif (-not $alive) {
                    if (Test-Path -LiteralPath $exitFile) {
                        $exitText = (Read-TextFile $exitFile).Trim()
                        $parsed = 0
                        if ([int]::TryParse($exitText, [ref]$parsed)) { $exitCode = $parsed }
                        if ($exitCode -eq 0) { $status = 'ok' } else { $status = 'failed' }
                    } else {
                        $status = 'interrupted'
                    }
                }
                if ($status.Length -eq 0) { return }

                $result = [ordered]@{
                    id        = [string](Get-Prop $rec 'id' $Dir.Name)
                    status    = $status
                    exit_code = $exitCode
                    model     = [string](Get-Prop $rec 'model' '')
                    effort    = [string](Get-Prop $rec 'effort' '')
                    started   = (ConvertTo-IsoText (Get-Prop $rec 'started' ''))
                    finished  = (Get-NowIso)
                    seconds   = $elapsed
                }
                Write-TextFile $resultFile (($result | ConvertTo-Json -Depth 4) + "`r`n")
                Say ('FINISHED ' + $Dir.Name + '  status=' + $status + '  exit=' + $exitCode + '  ' + [int]($elapsed / 60) + 'min')
            }
        }
    }

    # result.json exists: move the folder to done. If a file is still locked, try again next pass.
    try {
        Move-Item -LiteralPath $Dir.FullName -Destination (Join-Path $Done $Dir.Name)
        if ($script:MoveWarned.ContainsKey($Dir.Name)) { $script:MoveWarned.Remove($Dir.Name) }
    } catch {
        if (-not $script:MoveWarned.ContainsKey($Dir.Name)) {
            $script:MoveWarned[$Dir.Name] = $true
            Say ('could not move ' + $Dir.Name + ' to done yet, will keep trying')
        }
    }
}

function Complete-Jobs {
    foreach ($dir in @(Get-ChildItem -LiteralPath $Running -Directory -ErrorAction SilentlyContinue)) {
        try {
            Complete-OneJob $dir
        } catch {
            Say ('could not check ' + $dir.Name + ': ' + $_.Exception.Message)
        }
    }
}

function Write-Status {
    $runningList = @()
    foreach ($dir in @(Get-ChildItem -LiteralPath $Running -Directory -ErrorAction SilentlyContinue)) {
        $jobFile = Join-Path $dir.FullName 'job.json'
        if (Test-Path -LiteralPath $jobFile) {
            try {
                $rec = (Read-TextFile $jobFile) | ConvertFrom-Json
                $runningList += [ordered]@{
                    id      = $dir.Name
                    model   = [string](Get-Prop $rec 'model' '')
                    effort  = [string](Get-Prop $rec 'effort' '')
                    started = (ConvertTo-IsoText (Get-Prop $rec 'started' ''))
                }
            } catch {
                $runningList += [ordered]@{ id = $dir.Name; model = ''; effort = ''; started = '' }
            }
        }
    }
    $status = [ordered]@{
        time         = (Get-NowIso)
        time_unix    = (Get-UnixNow)
        runner_pid   = $PID
        codex        = $script:CodexPath
        sandbox      = $Sandbox
        max_parallel = $MaxParallel
        token_check  = (-not $NoToken)
        paused       = (Test-Path -LiteralPath $StopFile)
        running      = @($runningList)
        waiting      = @(Get-ChildItem -LiteralPath $Inbox -File -ErrorAction SilentlyContinue | Where-Object { $_.Extension -eq '.json' }).Count
        done         = @(Get-ChildItem -LiteralPath $Done -Directory -ErrorAction SilentlyContinue).Count
    }
    $text = ($status | ConvertTo-Json -Depth 5) + "`r`n"
    $tempFile = $StatusFile + '.tmp'
    try {
        # Write to a temp file and swap it in, so a reader never sees half a file.
        Write-TextFile $tempFile $text
        Move-Item -LiteralPath $tempFile -Destination $StatusFile -Force
    } catch {
        # The status file is best effort. A reader may hold it open for a moment.
        try { Write-TextFile $StatusFile $text } catch { }
    }
}

function Invoke-RunnerPass {
    Complete-Jobs
    if (-not (Test-Path -LiteralPath $StopFile)) {
        $busy = @(Get-ChildItem -LiteralPath $Running -Directory -ErrorAction SilentlyContinue).Count
        $free = $MaxParallel - $busy
        if ($free -gt 0) {
            $waiting = @(Get-ChildItem -LiteralPath $Inbox -File -ErrorAction SilentlyContinue |
                Where-Object { $_.Extension -eq '.json' } | Sort-Object Name | Select-Object -First $free)
            foreach ($file in $waiting) {
                try {
                    Start-AgentJob $file
                } catch {
                    $message = $_.Exception.Message
                    Say ('error while starting ' + $file.Name + ': ' + $message)
                    if (Test-Path -LiteralPath $file.FullName) {
                        # The job file is still in the inbox. Retry twice, then refuse it.
                        if ((Add-StartFailure $file.Name) -ge 3) {
                            try { Deny-Job $file ('runner error: ' + $message) } catch { }
                        }
                    }
                }
            }
        }
    }
    Write-Status
}

# ----------------------------------------------------------------------------
# Self test: checks the queue mechanics with a stub. Does not call Codex,
# and works in its own folder (agent_jobs\_selftest-<time>), which it removes.
# ----------------------------------------------------------------------------

if ($SelfTest) {
    $pass = $true
    try {
        $NoToken = $false
        $testToken = [System.Guid]::NewGuid().ToString('N')
        $script:WantedHash = Get-Sha256Hex $testToken

        $briefFull = Join-Path $JobsRoot 'selftest-brief.md'
        $briefRel  = $briefFull.Substring($ProjectRoot.Length + 1)
        Write-TextFile $briefFull "runner self test`r`n"

        $goodId = 'selftest-good'
        $badId  = 'selftest-badtoken'
        $good = [ordered]@{ id = $goodId; runner = 'selftest'; brief = $briefRel; token = $testToken }
        $bad  = [ordered]@{ id = $badId;  runner = 'selftest'; brief = $briefRel; token = 'wrong' }
        Write-TextFile (Join-Path $Inbox ($goodId + '.json')) ($good | ConvertTo-Json)
        Write-TextFile (Join-Path $Inbox ($badId + '.json')) ($bad | ConvertTo-Json)

        $doneDir = Join-Path $Done $goodId
        $deadline = (Get-Date).AddSeconds(30)
        while ((Get-Date) -lt $deadline) {
            Invoke-RunnerPass
            $rejectedCount = @(Get-ChildItem -LiteralPath $Rejected -File -ErrorAction SilentlyContinue).Count
            if ((Test-Path -LiteralPath $doneDir) -and $rejectedCount -gt 0) { break }
            Start-Sleep -Milliseconds 500
        }

        if (-not (Test-Path -LiteralPath $doneDir)) {
            Say 'SELF TEST: the good job never reached the done folder'
            $pass = $false
        } else {
            $res = (Read-TextFile (Join-Path $doneDir 'result.json')) | ConvertFrom-Json
            if ([string](Get-Prop $res 'status' '') -ne 'ok') { Say 'SELF TEST: status is not ok'; $pass = $false }
            $echoed = ''
            $echoFile = Join-Path $doneDir 'last_message.md'
            if (Test-Path -LiteralPath $echoFile) { $echoed = Read-TextFile $echoFile }
            if ($echoed.Trim() -ne 'runner self test') { Say 'SELF TEST: the brief did not reach the stub'; $pass = $false }
            if ((Read-TextFile (Join-Path $doneDir 'job.json')).Contains($testToken)) { Say 'SELF TEST: the token leaked into job.json'; $pass = $false }
        }
        if (Test-Path -LiteralPath (Join-Path $Done $badId)) { Say 'SELF TEST: a job with a wrong token was run'; $pass = $false }
        if (Test-Path -LiteralPath (Join-Path $Running $badId)) { Say 'SELF TEST: a job with a wrong token was started'; $pass = $false }
        if (@(Get-ChildItem -LiteralPath $Rejected -File -ErrorAction SilentlyContinue).Count -eq 0) {
            Say 'SELF TEST: the wrong-token job was not rejected'
            $pass = $false
        }
        if (@(Get-ChildItem -LiteralPath $Inbox -File -ErrorAction SilentlyContinue).Count -ne 0) {
            Say 'SELF TEST: a job file was left in the inbox'
            $pass = $false
        }
    } catch {
        Say ('SELF TEST: unexpected error: ' + $_.Exception.Message)
        $pass = $false
    } finally {
        Remove-Item -LiteralPath $JobsRoot -Recurse -Force -ErrorAction SilentlyContinue
    }

    if ($script:CodexPath.Length -eq 0) {
        Say 'codex was NOT found on PATH. Real jobs cannot run until it is.'
    } else {
        Say ('codex found: ' + $script:CodexPath)
    }
    if ($pass) {
        Say 'SELF TEST PASSED'
        exit 0
    }
    Say 'SELF TEST FAILED'
    exit 1
}

# ----------------------------------------------------------------------------
# Normal run
# ----------------------------------------------------------------------------

if (-not $NoToken) {
    if ($TokenHash -notmatch '\A[0-9A-Fa-f]{64}\z') {
        Write-Host 'Give the lead token hash:  -TokenHash <64 hex characters>'
        Write-Host '(or -NoToken to run without the check, which executes anything dropped into the inbox)'
        exit 2
    }
    $script:WantedHash = $TokenHash.ToLowerInvariant()
}

if ($script:CodexPath.Length -eq 0) {
    Write-Host 'codex was not found on PATH. Install or log in to the Codex CLI first, then start the runner again.'
    exit 3
}
if (-not (Test-CmdSafePath $script:CodexPath)) {
    Write-Host ('The path to codex contains characters this runner cannot pass to cmd.exe safely: ' + $script:CodexPath)
    exit 5
}

$mutexCreated = $false
$mutex = New-Object System.Threading.Mutex($true, 'Local\EchoParkAgentRunner', [ref]$mutexCreated)
if (-not $mutexCreated) {
    Write-Host 'Another runner is already running in this Windows session. Stop it first.'
    $mutex.Dispose()
    exit 4
}

Write-Host ''
Write-Host 'Echo Park agent runner'
Write-Host ('  project    : ' + $ProjectRoot)
Write-Host ('  job folder : ' + $JobsRoot)
Write-Host ('  codex      : ' + $script:CodexPath)
Write-Host ('  agents     : codex exec, sandbox mode = ' + $Sandbox)
Write-Host ('  parallel   : ' + $MaxParallel)
if ($NoToken) {
    Write-Host '  lead token : NOT CHECKED (anything dropped into the inbox will be executed)'
} else {
    Write-Host '  lead token : required'
}
Write-Host 'Ctrl+C stops the runner. Create agent_jobs\STOP to pause new jobs.'
Write-Host ''

try {
    while ($true) {
        try {
            Invoke-RunnerPass
        } catch {
            Say ('runner pass failed: ' + $_.Exception.Message)
        }
        Start-Sleep -Seconds $PollSeconds
    }
} finally {
    $mutex.ReleaseMutex()
    $mutex.Dispose()
}
