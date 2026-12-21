#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$LinkDir,
    [Parameter(Mandatory)][string]$ProjectDir,
    [ValidateRange(0, 2147483647)][int]$MinFreeGB = 100,
    [ValidateRange(1, 3600)][int]$IntervalSeconds = 5,
    [string]$StopAt = '06:45',
    [switch]$SkipNgcPrompt
)
. (Join-Path $LinkDir 'kit\tools\park-link\link_common.ps1')
. "$PSScriptRoot\park_process.ps1"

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

$deadline = Get-ParkDeadline $StopAt
if ((Get-Date) -ge $deadline) { throw "Today's cutoff $StopAt has passed." }
foreach ($tool in 'git.exe', 'nvidia-smi.exe') {
    if (!(Get-Command $tool -CommandType Application -ErrorAction SilentlyContinue)) {
        throw "Missing $tool. Check Git for Windows and the NVIDIA driver, then reopen PowerShell."
    }
}
Write-Host 'Found Git and nvidia-smi.'
$link = Get-LinkRoot $LinkDir
$project = Get-ParkRoot $ProjectDir $link
if ($project -cnotmatch '\A[\x20-\x7E]+\z' -or $project -match '[%!^"]') {
    throw 'Use an ASCII project path without %, !, ^ or quotes.'
}
$sync = 'tools\park-link\park_sync.ps1'
Assert-PlainPath "$project\$sync"
$restart = [IO.File]::Exists("$project\$sync")
if ([IO.File]::Exists($project) -or ([IO.Directory]::Exists($project) -and
    (([IO.Directory]::GetFileSystemEntries($project).Length -and !$restart) -or
     [IO.Directory]::Exists("$project\.git") -or [IO.Directory]::GetFiles($project,'*.uproject').Length))) {
    throw 'Refusing ProjectDir. Use an empty folder or an existing park test project.'
}
$drive = [IO.DriveInfo]::new([IO.Path]::GetPathRoot($project))
if (!$restart -and $drive.AvailableFreeSpace -lt ([long]$MinFreeGB * 1GB)) {
    throw "ProjectDir needs at least $MinFreeGB GB free on $($drive.Name)"
}
$files = @{}
foreach ($file in Get-TreeFiles "$link\kit") {
    $files[$file.FullName.Substring("$link\kit\".Length)] = $file
}
if (!$files.ContainsKey($sync) -or !$files.ContainsKey('tools\park-link\link_common.ps1')) {
    throw 'The kit is incomplete. Wait for the laptop push and pull the link clone.'
}

$lock = Enter-LinkMutex 'park'
try {
    $probe = Enter-LinkMutex 'executor'
    $probe.ReleaseMutex()
    $probe.Dispose()
    if ($restart) {
        foreach ($name in @($files.Keys)) {
            Assert-PlainPath "$project\$name"
            if ([IO.File]::Exists("$project\$name")) { $files.Remove($name) }
        }
    }
    Copy-FileList $project $files
    Write-Host ('Copied {0} kit files. Kept other project files.' -f $files.Count)
    $bin = "$project\tools\bin"
    Install-LocalUv $bin
    Initialize-ParkProcess "$project\cmd_logs"
    $ngc = $null
    if (!$SkipNgcPrompt) { $ngc = Read-Host 'NGC key (Enter skips)' -AsSecureString }
    $oldPath = $env:PATH
    try {
        $env:NGC_CLI_API_KEY = $null
        if ($ngc -and $ngc.Length) { $env:NGC_CLI_API_KEY = [Net.NetworkCredential]::new('', $ngc).Password }
        $env:PATH = "$bin;$oldPath"
        if ((Get-Date) -ge $deadline) { throw 'Cutoff reached during setup.' }
        $arguments = '-NoProfile -ExecutionPolicy Bypass -File "' + "$PSScriptRoot\park_exec.ps1" +
            '" -ProjectDir "' + $project + '" -StopAt ' + $StopAt
        $child = Start-Process -FilePath "$PSHOME\powershell.exe" -ArgumentList $arguments -WorkingDirectory $project -WindowStyle Normal -PassThru
    } finally {
        $env:NGC_CLI_API_KEY = $null
        $env:PATH = $oldPath
        if ($ngc) { $ngc.Dispose() }
    }
    Write-Host "Executor PID $($child.Id). Both windows stop at $StopAt local time."
    if ($child.WaitForExit(2000)) { throw 'Executor exited during startup. Check its window.' }
} finally {
    $lock.ReleaseMutex()
    $lock.Dispose()
}

# Run the unchanged sync in this console. Bound even an offline Git call.
$quotedLink = $link.Replace("'", "''")
$arguments = '-NoProfile -ExecutionPolicy Bypass -Command "& .\' + $sync +
    " -LinkDir '$quotedLink' -ProjectDir . -IntervalSeconds $IntervalSeconds" +
    ' -LeadToken (ConvertTo-SecureString dummy -AsPlainText -Force)"'
$tree = [ParkTree]::new("$PSHOME\powershell.exe", $arguments, $project, '')
try {
    while ((Get-Date) -lt $deadline) {
        if ($tree.Root.WaitForExit(250)) { throw 'Sync exited. Check both windows before restarting.' }
    }
} finally { $tree.Dispose() }
