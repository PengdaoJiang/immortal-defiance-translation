param([switch]$Apply)
$ErrorActionPreference = 'Stop'
$cleanupProject = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$targetRelative = 'build/native-construction/m3-final-single-combination-20261013/candidate-v2-culture-species/composed-output'
$keeperRelative = 'build/native-construction/m3-final-single-combination-20261013/candidate-v2-culture-species/candidate-root'
$targetRoot = [IO.Path]::GetFullPath((Join-Path $cleanupProject $targetRelative))
$keeperRoot = [IO.Path]::GetFullPath((Join-Path $cleanupProject $keeperRelative))
$planPath = Join-Path $PSScriptRoot 'round3-removal-plan.json'
if ((Get-FileHash -LiteralPath $planPath -Algorithm SHA256).Hash -ne 'B4D1D6CC57EE8F461249E6F47AFAEB4074B44FCE6BCF442AD226E7118B3B047E') {
    throw 'Plan changed; stop and recheck.'
}
$plan = Get-Content -LiteralPath $planPath -Raw | ConvertFrom-Json
if ($plan.files.Count -ne 28 -or $plan.logical_bytes -ne 115091080) { throw 'Unexpected scope.' }
function CheckedFile([string]$relative, [string]$allowedRoot) {
    if ([IO.Path]::IsPathRooted($relative)) { throw 'Absolute member path is not allowed.' }
    $path = [IO.Path]::GetFullPath((Join-Path $cleanupProject $relative))
    if (-not $path.StartsWith($allowedRoot + '\', [StringComparison]::OrdinalIgnoreCase)) {
        throw "Path outside exact permitted directory: $path"
    }
    $node = Get-Item -LiteralPath $path -Force
    if ($node.PSIsContainer) { throw "Expected a file: $path" }
    while ($null -ne $node) {
        if ($node.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Link/junction: $($node.FullName)" }
        if ($node.FullName -eq $cleanupProject) { break }
        if ($node.PSIsContainer) { $node = $node.Parent } else { $node = $node.Directory }
    }
    return $path
}
$expected = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
foreach ($file in $plan.files) {
    $target = CheckedFile $file.path $targetRoot
    $keeper = CheckedFile $file.retained_identical_copy $keeperRoot
    if (-not $expected.Add($target)) { throw 'Duplicate target in plan.' }
    foreach ($path in @($target, $keeper)) {
        if ((Get-Item -LiteralPath $path).Length -ne $file.bytes -or
            (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $file.sha256) {
            throw "Content changed: $path"
        }
    }
}
$children = @(Get-ChildItem -LiteralPath $targetRoot -Recurse -Force)
if (@($children | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint }).Count) {
    throw 'Link or junction inside target directory.'
}
$actual = @($children | Where-Object { -not $_.PSIsContainer })
if ($actual.Count -ne 28) { throw 'Target file inventory changed.' }
foreach ($file in $actual) { if (-not $expected.Contains($file.FullName)) { throw 'Unexpected target file.' } }
Write-Output 'Verified 28 exact duplicate files: 109.76 MiB logical bytes. All retained copies match.'
if (-not $Apply) { Write-Output 'Preview only. Add -Apply to delete the verified copies.'; return }
foreach ($file in $plan.files) {
    $target = CheckedFile $file.path $targetRoot
    $keeper = CheckedFile $file.retained_identical_copy $keeperRoot
    if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $file.sha256 -or
        (Get-FileHash -LiteralPath $keeper -Algorithm SHA256).Hash -ne $file.sha256) {
        throw 'File changed immediately before deletion; stop.'
    }
    Remove-Item -LiteralPath $target -ErrorAction Stop
}
foreach ($file in $plan.files) {
    if (Test-Path -LiteralPath (Join-Path $cleanupProject $file.path)) { throw 'Deleted target still exists.' }
    $keeper = CheckedFile $file.retained_identical_copy $keeperRoot
    if ((Get-FileHash -LiteralPath $keeper -Algorithm SHA256).Hash -ne $file.sha256) { throw 'Retained copy changed.' }
}
Write-Output 'Completed: removed 28 duplicate files, 109.76 MiB logical bytes. Retained copies verified; empty directories left in place.'
Write-Output 'Recovery: copy each retained_identical_copy in round3-removal-plan.json back to its recorded path and verify SHA256.'
