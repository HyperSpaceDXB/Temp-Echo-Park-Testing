#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$LinkDir,
    [Parameter(Mandatory)][string]$ProjectDir,
    [ValidateRange(1, 32)][int]$MaxParallel = 3,
    [ValidateRange(0, 2147483647)][int]$MinFreeGB = 100,
    [switch]$RefreshKit,
    [Alias('WhatIf')][switch]$DryRun
)
. "$PSScriptRoot\link_common.ps1"

function Install-LocalUv([string]$Bin) {
    $version = '0.13.9'
    $url = "https://github.com/astral-sh/uv/releases/download/$version/uv-x86_64-pc-windows-msvc.zip"
    # Published as the adjacent .zip.sha256 file. Never trust a fresh hash from the download.
    $expected = 'edd61f7f5728a56cc62455386661860bdfc7bab65872f39b0c25bdcc1d8e1beb'
    New-Folder $Bin
    Assert-PlainPath "$Bin\uv.exe"
    if ([IO.File]::Exists("$Bin\uv.exe")) {
        Write-Host 'Keeping existing tools\bin\uv.exe.'
        return
    }
    Write-Host "Pinned uv $version Windows x64. ZIP SHA-256 $expected"
    $zip = "$Bin\$([guid]::NewGuid()).zip"
    $temp = "$zip.tmp"
    $ProgressPreference = 'SilentlyContinue'
    $protocol = [Net.ServicePointManager]::SecurityProtocol
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $zip -TimeoutSec 120
        if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $expected) {
            throw 'uv archive checksum mismatch.'
        }
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $archive = [IO.Compression.ZipFile]::OpenRead($zip)
        try {
            [IO.Compression.ZipFileExtensions]::ExtractToFile($archive.GetEntry('uv.exe'), $temp)
        } finally { $archive.Dispose() }
        [IO.File]::Move($temp, "$Bin\uv.exe")
        Write-Host 'Verified archive and installed tools\bin\uv.exe.'
    } catch {
        Write-Warning 'Could not install verified uv. Continuing without it. Jobs that need uv may fail.'
    } finally {
        [Net.ServicePointManager]::SecurityProtocol = $protocol
        [IO.File]::Delete($temp)
        [IO.File]::Delete($zip)
    }
}

if (!(Get-Command git.exe -CommandType Application -ErrorAction SilentlyContinue)) {
    throw 'Install Git for Windows from git-scm.com and reopen PowerShell.'
}
$codex = Get-Command codex -CommandType Application -All -ErrorAction SilentlyContinue |
    Where-Object { [IO.Path]::GetExtension($_.Path) -in '.exe','.cmd','.bat','.com' } | Select-Object -First 1
if (!$codex) { throw 'Install the OpenAI Codex CLI for Windows and reopen PowerShell.' }
if (!(Get-Command nvidia-smi.exe -CommandType Application -ErrorAction SilentlyContinue)) {
    throw 'Install the NVIDIA GeForce driver for the RTX 4090, including nvidia-smi.'
}
$versionText = & $codex.Source --version
if ($LASTEXITCODE -or !$versionText) { throw 'Reinstall the OpenAI Codex CLI. codex --version failed.' }
Write-Host "Found Git, $versionText and nvidia-smi."
$link = Get-LinkRoot $LinkDir
$project = Get-ParkRoot $ProjectDir $link
if ($project -cnotmatch '\A[\x20-\x7E]+\z' -or $project -match '[%!^"]') {
    throw 'Use an ASCII project path without %, !, ^ or quotes, as required by runner.ps1.'
}
$runner = 'tools\agent-runner\runner.ps1'
$sync = 'tools\park-link\park_sync.ps1'
Assert-PlainPath "$project\$sync"
$restart = [IO.File]::Exists("$project\$sync")
if ([IO.File]::Exists($project) -or ([IO.Directory]::Exists($project) -and
    (([IO.Directory]::GetFileSystemEntries($project).Length -and !$restart) -or
     [IO.Directory]::Exists("$project\.git") -or [IO.Directory]::GetFiles($project,'*.uproject').Length))) {
    throw 'Refusing ProjectDir. Use an empty folder or an existing park test project.'
}
$drive = [IO.DriveInfo]::new([IO.Path]::GetPathRoot($project))
if ($drive.AvailableFreeSpace -lt ([long]$MinFreeGB * 1GB)) {
    throw "ProjectDir needs at least $MinFreeGB GB free on $($drive.Name)"
}
if ($DryRun) {
    Write-Host 'Dry run still checks tools and space, copies the kit, tries to install uv and prepares credentials.'
    Write-Host 'It leaves the inbox alone and starts neither runner nor sync.'
}
$files = @{}
foreach ($file in Get-TreeFiles "$link\kit") {
    $relative = $file.FullName.Substring("$link\kit\".Length)
    $files[$relative] = $file
}
if (!$files.ContainsKey($runner) -or !$files.ContainsKey($sync)) {
    throw 'The kit is incomplete. Wait for the laptop push and pull the link clone.'
}

$lock = Enter-LinkMutex 'park'
try {
    if (!$DryRun) {
        $active = $null
        if ([Threading.Mutex]::TryOpenExisting('Local\EchoParkAgentRunner', [ref]$active)) {
            $active.Dispose()
            throw 'Stop the existing runner before starting a new pair.'
        }
    }
    if ($restart) {
        foreach ($name in @($files.Keys)) {
            Assert-PlainPath "$project\$name"
            if ([IO.File]::Exists("$project\$name") -and
                (!$RefreshKit -or $name -match '^(docs\\BUILD_LOG\.md$|bakeoff\\results\\|tools\\bin\\uv\.exe$)')) {
                $files.Remove($name)
            }
        }
    }
    Copy-FileList $project $files -ForceCopy:$RefreshKit
    Write-Host ('Copied {0} kit files. Kept other project files.' -f $files.Count)
    $bin = "$project\tools\bin"
    Install-LocalUv $bin
    $ngc = $null
    if (!$DryRun) {
        $ngc = Read-Host 'NGC key (Enter skips)' -AsSecureString
    }
    $bytes = New-Object byte[] 32
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        $rng.GetBytes($bytes)
        $plain = [Convert]::ToBase64String($bytes)
        $token = ConvertTo-SecureString $plain -AsPlainText -Force
        $hash = [BitConverter]::ToString($sha.ComputeHash($Utf8.GetBytes($plain))).Replace('-', '')
    } finally {
        $plain = $null
        [Array]::Clear($bytes, 0, $bytes.Length)
        $rng.Dispose()
        $sha.Dispose()
    }

    Write-Host 'Wait for jobs to finish, then press Ctrl+C here and in the runner window.'
    Write-Host 'Running park_start again makes a new token for both. Stop both first.'
    if ($DryRun) {
        $token.Dispose()
        Write-Host "Dry run complete. Prepared credentials and MaxParallel=$MaxParallel. No runner or sync started."
        return
    }
    Reset-ParkInbox "$project\agent_jobs" -Restart
    # Only the runner and its children need the NGC key or local uv on PATH.
    $oldKey = $env:NGC_CLI_API_KEY
    $oldPath = $env:PATH
    try {
        if ($ngc -and $ngc.Length) { $env:NGC_CLI_API_KEY = [Net.NetworkCredential]::new('', $ngc).Password }
        $env:PATH = "$bin;$oldPath"
        $arguments = '-NoProfile -ExecutionPolicy Bypass -File "' + "$project\$runner" +
            '" -TokenHash ' + $hash + ' -MaxParallel ' + $MaxParallel
        $child = Start-Process -FilePath "$PSHOME\powershell.exe" -ArgumentList $arguments -WorkingDirectory $project -WindowStyle Normal -PassThru
    } finally {
        $env:NGC_CLI_API_KEY = $oldKey
        $env:PATH = $oldPath
        if ($ngc) { $ngc.Dispose() }
    }
    if ($child.WaitForExit(2000)) { throw 'Runner exited during startup. Check its window.' }
} finally {
    $lock.ReleaseMutex()
    $lock.Dispose()
}

# This PowerShell window owns sync. No token on a command line or in a handoff file.
try { & "$project\$sync" -LinkDir $link -ProjectDir $project -LeadToken $token }
finally { $token.Dispose() }
