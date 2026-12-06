# Prunes cargo's incremental-compilation cache, which cargo never clears by itself. The fork's app
# crate writes 0.7-2.7 GB of cache per build variant, and a few dozen variants pile up within days.
# Only session folders are dropped: cargo rebuilds what it misses, and nothing else is touched.
#   powershell -File tools\dev\clean-target.ps1 -DryRun    # what would go
#   powershell -File tools\dev\clean-target.ps1            # enforce the limits
#   powershell -File tools\dev\clean-target.ps1 -MaxGb 40  # a larger cache
#   powershell -File tools\dev\clean-target.ps1 -Target target-agents\me -Quiet
param(
    [string]$Target = "target",
    [int]$MaxGb = 25,
    [int]$KeepDays = 7,
    [int]$EveryHours = 6,
    [switch]$DryRun,
    [switch]$Quiet
)
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$inc = Join-Path (Join-Path $root $Target) 'debug\incremental'
if (-not (Test-Path -LiteralPath $inc)) {
    if (-not $Quiet) { Write-Output "no incremental cache at $inc" }
    exit 0
}
$marker = Join-Path (Join-Path $root $Target) '.cache-pruned'
if (-not $DryRun -and $EveryHours -gt 0 -and (Test-Path -LiteralPath $marker)) {
    # The cargo wrapper calls this before every build: one scan per EveryHours is plenty.
    if (((Get-Date) - (Get-Item -LiteralPath $marker).LastWriteTime).TotalHours -lt $EveryHours) {
        if (-not $Quiet) { Write-Output "cache was pruned recently: nothing to do" }
        exit 0
    }
}

# One pass over the files gives every session's size and the cache total.
$sizes = @{}
$total = [long]0
Get-ChildItem -LiteralPath $inc -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object {
    $parts = $_.FullName.Substring($inc.Length + 1).Split([char[]]@('\', '/'), 3)
    if ($parts.Length -ge 3 -and $parts[1].StartsWith('s-')) {
        $key = $parts[0] + '\' + $parts[1]
        if (-not $sizes.ContainsKey($key)) { $sizes[$key] = [long]0 }
        $sizes[$key] += $_.Length
        $total += $_.Length
    }
}

$now = Get-Date
$sessions = New-Object System.Collections.Generic.List[object]
foreach ($crate in Get-ChildItem -LiteralPath $inc -Directory -ErrorAction SilentlyContinue) {
    foreach ($s in Get-ChildItem -LiteralPath $crate.FullName -Directory -ErrorAction SilentlyContinue) {
        if (-not $s.Name.StartsWith('s-')) { continue }
        $key = $crate.Name + '\' + $s.Name
        $mb = if ($sizes.ContainsKey($key)) { $sizes[$key] / 1MB } else { 0 }
        $sessions.Add([pscustomobject]@{ Crate = $crate.Name; Path = $s.FullName; Mb = $mb; LastWrite = $s.LastWriteTime })
    }
}

$drop = New-Object System.Collections.Generic.List[object]
$seen = @{}
foreach ($s in $sessions) {
    if (($now - $s.LastWrite).TotalDays -gt $KeepDays) {
        $drop.Add($s); $seen[$s.Path] = $true
    }
}
$budget = [long]$MaxGb * 1GB
if ($MaxGb -le 0) { $budget = [long]::MaxValue }
$projected = $total - (($drop | ForEach-Object { $_.Mb } | Measure-Object -Sum).Sum * 1MB)
if ($projected -gt $budget) {
    # Oldest first, whatever crate or build variant it belongs to: reuse of a week-old session
    # is worth little, and the freshest ones keep the next build incremental.
    foreach ($s in ($sessions | Sort-Object LastWrite)) {
        if ($projected -le $budget) { break }
        if ($seen.ContainsKey($s.Path)) { continue }
        $drop.Add($s); $seen[$s.Path] = $true
        $projected -= [long]($s.Mb * 1MB)
    }
}

if ($drop.Count -eq 0) {
    if (-not $DryRun) { Set-Content -LiteralPath $marker -Value (Get-Date -Format s) -Encoding ascii }
    if (-not $Quiet) { Write-Output ("cache is within its limits: {0:N1} GB" -f ($total / 1GB)) }
    exit 0
}

if ($DryRun) {
    foreach ($s in ($drop | Sort-Object LastWrite)) {
        Write-Output ("  {0,-40} {1,7:N0} MB  {2}" -f $s.Crate, $s.Mb, (Split-Path -Leaf $s.Path))
    }
    Write-Output ("would drop {0} of {1} session(s), freeing {2:N1} of {3:N1} GB" -f $drop.Count, $sessions.Count, (($drop | ForEach-Object { $_.Mb } | Measure-Object -Sum).Sum / 1024), ($total / 1GB))
    exit 0
}

$freed = [long]0
foreach ($s in $drop) {
    $freed += [long]($s.Mb * 1MB)
    Remove-Item -LiteralPath $s.Path -Recurse -Force -ErrorAction SilentlyContinue
}
# A crate left with no session is an empty folder cargo would not miss.
foreach ($crate in Get-ChildItem -LiteralPath $inc -Directory -ErrorAction SilentlyContinue) {
    if (-not (Get-ChildItem -LiteralPath $crate.FullName -Force -ErrorAction SilentlyContinue)) {
        Remove-Item -LiteralPath $crate.FullName -Force -Recurse -ErrorAction SilentlyContinue
    }
}
Set-Content -LiteralPath $marker -Value (Get-Date -Format s) -Encoding ascii
if (-not $Quiet) {
    Write-Output ("dropped {0} of {1} session(s), freed {2:N1} GB of {3:N1} GB" -f $drop.Count, $sessions.Count, ($freed / 1GB), ($total / 1GB))
}
exit 0
