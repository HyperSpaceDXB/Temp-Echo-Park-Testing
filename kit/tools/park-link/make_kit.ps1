#requires -Version 5.1
[CmdletBinding()]
param([Parameter(Mandatory)][string]$LinkDir)
. "$PSScriptRoot\link_common.ps1"

$root = Get-LocalPath "$PSScriptRoot\..\.."
$link = Get-LinkRoot $LinkDir
if ($link -eq $root) { throw 'Use the link clone, not the project.' }
$lock = Enter-LinkMutex 'laptop'
try {
    $files = @{}
    $suspect = @()
    # -z preserves non-ASCII file names without Git's quoting.
    $names = (Invoke-LinkGit $root 'ls-files --cached --others --exclude-standard -z').Split([char]0)
    Assert-PlainPath "$root\bakeoff\clips"
    if ([IO.Directory]::Exists("$root\bakeoff\clips")) {
        $names += ([IO.Directory]::GetFiles("$root\bakeoff\clips", '*.mp4') |
            ForEach-Object { $_.Substring($root.Length + 1) })
    }
    foreach ($name in $names) {
        if (!$name) { continue }
        $rel = $name.Replace('\', '/')
        if ($rel -match '^(Source|Config|Content|\.codex|Saved|agent_jobs/(inbox|running|done|rejected)|park_link|docs/research/2026-12-21/output)/' -or
            $rel -match '(^|/)(out|third_party|models|\.venv|_cache)/|\.uproject$|^bakeoff/dollarsmono/[^/]+\.txt$') { continue }
        $rel = $rel.Replace('/', '\')
        if ($files.ContainsKey($rel)) { continue }
        $path = "$root\$rel"
        if ($path.StartsWith("$link\", 'OrdinalIgnoreCase')) { continue }
        Assert-PlainPath $path
        $file = [IO.FileInfo]$path
        if (!$file.Exists) { continue }
        if ($file.Length -gt 30MB) { Write-Host "Skipped over 30 MB: $rel"; continue }
        if ($rel -match 'token|secret|apikey|\.env|credentials|\.(pem|key|pfx|p12)$|id_rsa|\.netrc|\.npmrc|auth\.json$') {
            $suspect += $rel
        }
        $files[$rel] = $file
    }
    if ($suspect.Count) {
        $suspect | Sort-Object | ForEach-Object { Write-Host "Refused: $_" }
        throw 'Possible secrets. Kit was not changed.'
    }
    if (!$files.Count) { throw 'Empty source list. Kit was not changed.' }
    Copy-FileList "$link\kit" $files -Mirror
    foreach ($dir in 'inbox','briefs','files') { New-Folder "$link\to_park\$dir" }
    $total = Get-TreeFiles "$link\kit" | Measure-Object -Property Length -Sum
    Write-Host ('Kit: {0} files, {1} bytes ({2:N2} MiB)' -f $total.Count, $total.Sum, ($total.Sum / 1MB))
} finally {
    $lock.ReleaseMutex()
    $lock.Dispose()
}
