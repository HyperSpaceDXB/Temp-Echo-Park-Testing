$argsTest=$args[1]; $ErrorActionPreference='Stop'
$target=(Get-Process Dollars_MONO).Id
$dest=Join-Path $args[0] 'memory.csv'
$stop=Join-Path $args[0] 'stop'
'utc,pid,bytes' | Set-Content $dest -Encoding ascii
Get-Counter "\GPU Process Memory(pid_$($target)_*)\Dedicated Usage" -SampleInterval 1 -MaxSamples 100 | ForEach-Object {
    if(Test-Path $stop){exit 0}
    $sum=($_.CounterSamples | Measure-Object CookedValue -Sum).Sum
    "$($_.Timestamp.ToUniversalTime().ToString('o')),$target,$sum" | Add-Content $dest -Encoding ascii
    if($argsTest){exit 0}
}
