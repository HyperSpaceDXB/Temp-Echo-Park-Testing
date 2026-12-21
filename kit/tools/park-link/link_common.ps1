#requires -Version 5.1
# Shared by the four entry points. All file operations use literal paths.
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'
$Utf8 = New-Object System.Text.UTF8Encoding($false)

function Get-TimeText {
    return [DateTimeOffset]::Now.ToString('o')
}

function Test-PlainName([string]$Name) {
    return ($Name -cmatch '\A[^\\/:*?"<>|\x00-\x1f]+\z' -and $Name -notmatch '[. ]\z' -and
        $Name -notmatch '\A(?:\.git|CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]) *(?:\.|\z)')
}

# Check each component, including junctions and dangling links. Never follow one
# into a queue, a published tree, or a directory about to be pruned.
function Assert-PlainPath([string]$Path) {
    while ($Path) {
        try {
            if ([IO.File]::GetAttributes($Path) -band [IO.FileAttributes]::ReparsePoint) {
                throw "Link or junction refused: $Path"
            }
        } catch [IO.FileNotFoundException], [IO.DirectoryNotFoundException] { }
        $Path = [IO.Path]::GetDirectoryName($Path)
    }
}

function Get-LocalPath([string]$Path) {
    $full = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path).TrimEnd('\')
    if ($full -notmatch '^[A-Za-z]:\\.+') { throw 'Use a local folder below a drive root.' }
    Assert-PlainPath $full
    return $full
}

function Get-LinkRoot([string]$Path) {
    $root = Get-LocalPath $Path
    Assert-PlainPath "$root\.git"
    if (![IO.Directory]::Exists("$root\.git")) { throw 'LinkDir must be the root of a separate Git clone.' }
    return $root
}

function Get-ParkRoot([string]$Path, [string]$Link) {
    $root = Get-LocalPath $Path
    if (("$root\").StartsWith("$Link\", 'OrdinalIgnoreCase') -or
        ("$Link\").StartsWith("$root\", 'OrdinalIgnoreCase')) {
        throw 'The park project and link clone must be separate folders.'
    }
    return $root
}

function New-Folder([string]$Path) {
    Assert-PlainPath $Path
    [void][IO.Directory]::CreateDirectory($Path)
}

function Get-TreeFiles([string]$Root, $Issues = $null) {
    Assert-PlainPath $Root
    if ([IO.File]::Exists($Root)) { throw "Expected a folder: $Root" }
    if (![IO.Directory]::Exists($Root)) { return }
    foreach ($item in ([IO.DirectoryInfo]$Root).GetFileSystemInfos()) {
        try {
            if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or !(Test-PlainName $item.Name)) {
                throw 'Unsafe name or reparse point'
            }
            if ($item -is [IO.DirectoryInfo]) { Get-TreeFiles $item.FullName $Issues } else { $item }
        } catch {
            if ($null -eq $Issues) { throw }
            $Issues.Add("Skipped $($item.FullName): $($_.Exception.Message)")
        }
    }
}

function Write-JsonFile([string]$Path, $Data) {
    New-Folder ([IO.Path]::GetDirectoryName($Path))
    Assert-PlainPath $Path
    if ([IO.Directory]::Exists($Path)) { throw "Expected a file: $Path" }
    $temp = $Path + '.' + [guid]::NewGuid().ToString('N') + '.tmp'
    try {
        [IO.File]::WriteAllText($temp, ((ConvertTo-Json -InputObject $Data -Depth 8) + [Environment]::NewLine), $Utf8)
        Move-Item -LiteralPath $temp -Destination $Path -Force
    } finally {
        [IO.File]::Delete($temp)
    }
}

function Copy-PlainFile([string]$Source, [string]$Target, [long]$MaxBytes = -1,
                        [switch]$KeepNewer, [switch]$ForceCopy) {
    Assert-PlainPath $Source
    Assert-PlainPath $Target
    $src = [IO.FileInfo]$Source
    $dst = [IO.FileInfo]$Target
    if (!$src.Exists) {
        if ($MaxBytes -ge 0 -or [IO.Directory]::Exists($Source)) { throw "Missing file: $Source" }
        return
    }
    if ($MaxBytes -ge 0 -and $src.Length -gt $MaxBytes) { throw "File grew beyond snapshot: $Source" }
    if ($dst.Exists -and !$ForceCopy) {
        if ($KeepNewer -and $dst.LastWriteTimeUtc -gt $src.LastWriteTimeUtc) { return }
        if ($dst.Length -eq $src.Length -and $dst.LastWriteTimeUtc -eq $src.LastWriteTimeUtc) { return }
    }
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($Target))
    # Replace the directory entry instead of writing through an existing hard link.
    if ([IO.Directory]::Exists($Target)) { throw "Expected a file: $Target" }
    $temp = $Target + '.' + [guid]::NewGuid().ToString('N') + '.tmp'
    try {
        $reader = [IO.File]::Open($Source, 'Open', 'Read', 'ReadWrite, Delete')
        try {
            $writer = [IO.File]::Open($temp, 'CreateNew', 'Write', 'None')
            try {
                # Stop at the observed length even if the tracker keeps appending.
                $left = $src.Length
                $buffer = [byte[]]::new(65536)
                while ($left -gt 0) {
                    $n = $reader.Read($buffer, 0, [int][Math]::Min($left, [long]$buffer.Length))
                    if (!$n) { throw "Source truncated: $Source" }
                    $writer.Write($buffer, 0, $n)
                    $left -= $n
                }
            } finally { $writer.Dispose() }
        } finally { $reader.Dispose() }
        [IO.File]::SetLastWriteTimeUtc($temp, $src.LastWriteTimeUtc)
        if ([IO.File]::Exists($Target)) {
            [IO.File]::Replace($temp, $Target, [NullString]::Value)
        } else {
            [IO.File]::Move($temp, $Target)
        }
    } finally { [IO.File]::Delete($temp) }
}

# Only kit and from_park\results use deletion. Never prune a failed kit build.
function Copy-FileList([string]$Target, [hashtable]$Files, [switch]$Mirror,
                       $Issues = $null, [switch]$ForceCopy) {
    New-Folder $Target
    $strict = $null -eq $Issues
    if ($strict) { $Issues = [Collections.Generic.List[string]]::new() }
    foreach ($name in $Files.Keys) {
        try {
            $file = $Files[$name]
            Copy-PlainFile $file.FullName "$Target\$name" -MaxBytes $file.Length -ForceCopy:$ForceCopy
        } catch { $Issues.Add("Copy $name failed: $($_.Exception.Message)") }
    }
    if ($strict -and $Issues.Count) { throw ($Issues -join [Environment]::NewLine) }
    if (!$Mirror) { return }
    foreach ($file in @(Get-TreeFiles $Target $Issues)) {
        try {
            $name = $file.FullName.Substring($Target.Length + 1)
            # A failed snapshot can leave an older, larger copy outside the budget.
            if (!$Files.ContainsKey($name) -or (!$strict -and $file.Length -gt $Files[$name].Length)) {
                [IO.File]::Delete($file.FullName)
                $parent = $file.Directory
                while ($parent.FullName -ne $Target -and !$parent.GetFileSystemInfos().Length) {
                    $parent.Delete()
                    $parent = $parent.Parent
                }
            }
        } catch { $Issues.Add("Prune failed: $($_.Exception.Message)") }
    }
    if ($strict -and $Issues.Count) { throw ($Issues -join [Environment]::NewLine) }
}

# Only the launcher, with the runner stopped, may discard queued JSON.
function Reset-ParkInbox([string]$Jobs, [switch]$Restart) {
    $inbox = "$Jobs\inbox"
    $ledger = "$Jobs\park_delivered.txt"
    Assert-PlainPath $inbox
    if (![IO.Directory]::Exists($inbox)) { return }
    $remove = @{}
    $pending = foreach ($file in ([IO.DirectoryInfo]$inbox).GetFiles()) {
        if ($file.Extension -ne '.tmp' -and !($Restart -and $file.Extension -eq '.json')) { continue }
        Assert-PlainPath $file.FullName
        if ($Restart -or ![IO.File]::Exists("$inbox\$($file.BaseName).json")) { $remove[$file.BaseName] = $true }
        $file
    }
    Assert-PlainPath $ledger
    if ($remove.Count -and [IO.File]::Exists($ledger)) {
        # Forget first. If interrupted, the next start still sees the queue files.
        $keep = @([IO.File]::ReadAllLines($ledger) | Where-Object { !$remove.ContainsKey($_) })
        $temp = "$ledger.$([guid]::NewGuid()).tmp"
        try {
            [IO.File]::WriteAllLines($temp, [string[]]$keep, $Utf8)
            [IO.File]::Replace($temp, $ledger, [NullString]::Value)
        } finally { [IO.File]::Delete($temp) }
    }
    foreach ($file in $pending) { [IO.File]::Delete($file.FullName) }
}

function Enter-LinkMutex([string]$Role) {
    $created = $false
    $mutex = New-Object Threading.Mutex($true, "Global\EchoParkLink-$Role", [ref]$created)
    if (!$created) {
        $mutex.Dispose()
        throw "Another $Role instance is running. Stop it first."
    }
    return $mutex
}

function Get-GitFailure([string]$Diagnostic) {
    switch -Regex ($Diagnostic) {
        'GH001|large files detected|exceeds .*(file size|size limit)|file size limit|file too large|pack exceeds|HTTP 413' { return 'size limit refused the push. Remove the oversized commit.' }
        'GH006|GH013|protected branch|branch protection|repository rule|rule violations' { return 'branch rules refused the push. Check repository rules.' }
        'non-fast-forward|fetch first|stale info' { return 'push raced another update, will rebase' }
        'authentication|credentials|terminal prompts' { return 'check GitHub sign-in' }
        'could not read from remote|resolve host|unable to access|does not appear' { return 'remote unavailable' }
        default { return 'check the link clone and remote' }
    }
}

# Keep Git output out of logs and JSON: diagnostics may contain a private URL.
function Invoke-LinkGit([string]$Root, [string]$Arguments, [switch]$AllowOne) {
    $proc = New-Object Diagnostics.Process
    $info = $proc.StartInfo
    $info.FileName = (Get-Command git.exe -CommandType Application).Source
    $info.WorkingDirectory = $Root
    # The project attributes request LFS for MP4s. Store ordinary Git blobs in the link.
    $info.Arguments = '-c core.hooksPath=NUL -c credential.interactive=false -c http.lowSpeedLimit=1 -c http.lowSpeedTime=30 ' +
        '-c filter.lfs.required=false -c filter.lfs.process= -c filter.lfs.clean= -c filter.lfs.smudge= ' +
        '-c user.name=EchoPark -c user.email=park@localhost ' + $Arguments
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $true
    $info.EnvironmentVariables['GIT_TERMINAL_PROMPT'] = '0'
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    $info.StandardOutputEncoding = $Utf8
    try {
        [void]$proc.Start()
        $stdout = $proc.StandardOutput.ReadToEndAsync()
        $stderr = $proc.StandardError.ReadToEndAsync()
        $seconds = if ($Arguments -match '^(pull|push|fetch) ') { 600 } else { 120 }
        if (!$proc.WaitForExit($seconds * 1000)) { $proc.Kill(); throw "Git timed out after $seconds seconds." }
        if ($AllowOne -and $proc.ExitCode -in 0,1) { return $proc.ExitCode }
        if ($proc.ExitCode -ne 0) {
            $reason = Get-GitFailure $stderr.Result
            throw ('git ' + $Arguments.Split(' ')[0] + ' failed (' + $proc.ExitCode + '): ' + $reason)
        }
        return $stdout.Result
    } finally { $proc.Dispose() }
}

function Get-LinkBranch([string]$Root) {
    $top = (Invoke-LinkGit $Root 'rev-parse --show-toplevel').Trim().Replace('/', '\')
    if ($top -ne $Root) { throw 'Wrong Git working tree.' }
    $branch = (Invoke-LinkGit $Root 'symbolic-ref --short HEAD').Trim()
    if ($branch -cnotmatch '\A[A-Za-z0-9][A-Za-z0-9._/-]*\z') { throw 'Use a simple branch name.' }
    return $branch
}

function Receive-Link([string]$Root, [string]$Role) {
    $branch = Get-LinkBranch $Root
    # Never stash, stage or commit local edits outside this side's folders.
    $exclude = if ($Role -eq 'laptop') { ':(exclude)kit :(exclude)to_park' } else { ':(exclude)from_park' }
    if (Invoke-LinkGit $Root "status --porcelain --untracked-files=no -- . $exclude") {
        throw 'Unexpected edits outside the owned folders. Check git status in the link clone.'
    }
    if (Invoke-LinkGit $Root "rev-parse --verify --quiet refs/remotes/origin/$branch" -AllowOne) {
        $heads = Invoke-LinkGit $Root 'ls-remote --heads origin'
        if (!$heads -and $Role -eq 'laptop') { return } # Empty remote.
        if ($heads -cnotmatch ('(?m)\srefs/heads/' + [regex]::Escape($branch) + '\r?$')) {
            throw 'Clone the populated link before starting.'
        }
        [void](Invoke-LinkGit $Root "fetch origin refs/heads/${branch}:refs/remotes/origin/$branch")
    }
    [void](Invoke-LinkGit $Root "pull --rebase --autostash origin $branch")
}

function Send-Link([string]$Root, [string]$Role) {
    $branch = Get-LinkBranch $Root
    $paths = if ($Role -eq 'laptop') { 'kit to_park' } else { 'from_park' }
    if ($Role -eq 'laptop') {
        foreach ($file in Get-TreeFiles "$Root\to_park") {
            if ($file.Length -gt 45MB) { throw "Over 45 MB in to_park. Move this file out: $($file.FullName)" }
        }
    }
    [void](Invoke-LinkGit $Root "add -A -- $paths")
    # The project's .gitignore travels in the kit. Add the explicitly selected
    # clips and any tracked project files hidden by those rules on the first push.
    if ($Role -eq 'laptop') {
        $ignored = Invoke-LinkGit $Root 'ls-files --others --ignored --exclude-standard -z -- kit'
        foreach ($path in $ignored.Split([char]0)) {
            if (!$path) { continue }
            if ($path -notmatch '\Akit/[^"\r\n\\]+\z') { throw 'Invalid kit path.' }
            [void](Invoke-LinkGit $Root ('update-index --add -- "' + $path + '"'))
        }
    }
    if (Invoke-LinkGit $Root "diff --cached --quiet -- $paths" -AllowOne) {
        $exclude = if ($Role -eq 'laptop') { ':(exclude)kit :(exclude)to_park' } else { ':(exclude)from_park' }
        if (Invoke-LinkGit $Root "diff --cached --quiet -- . $exclude" -AllowOne) {
            throw 'Unexpected staged files outside the owned folders.'
        }
        [void](Invoke-LinkGit $Root "commit -m sync-$Role")
    }
    # A previous push might have failed. Check commits, not just this round's diff.
    if (Invoke-LinkGit $Root 'rev-parse --verify --quiet HEAD' -AllowOne) { return $false }
    $remote = "refs/remotes/origin/$branch"
    if (!(Invoke-LinkGit $Root "rev-parse --verify --quiet $remote" -AllowOne) -and
        !(Invoke-LinkGit $Root "rev-list -1 $remote..HEAD")) { return $false }
    [void](Invoke-LinkGit $Root 'push origin HEAD')
    return $true
}
