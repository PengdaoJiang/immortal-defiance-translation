param([switch]$Apply)
$ErrorActionPreference = 'Stop'
$cleanupProject = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$buildPrefix = (Join-Path $cleanupProject 'build') + '\'
function CheckedPath([string]$relativePath) {
    $path = [IO.Path]::GetFullPath((Join-Path $cleanupProject $relativePath))
    if (-not $path.StartsWith($buildPrefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Outside permitted build directory: $path"
    }
    $node = Get-Item -LiteralPath $path -Force
    while ($null -ne $node) {
        if ($node.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Link or junction encountered: $($node.FullName)"
        }
        if ($node.FullName -eq $cleanupProject) { break }
        if ($node.PSIsContainer) { $node = $node.Parent } else { $node = $node.Directory }
    }
    return $path
}
$planPath = CheckedPath 'build/storage-cleanup-20261022/round2-removal-plan.json'
$planHash = 'DC64DD8853113B10F5E40BD7E903D9CF8106DDBE3AA2C278A4FF9BC75C113BA8'
if ((Get-FileHash -LiteralPath $planPath).Hash -ne $planHash) { throw 'Plan changed; stop and recheck.' }
$plan = Get-Content -LiteralPath $planPath -Raw | ConvertFrom-Json
$allowedDirectories = @(
    'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v16-incomplete-first-prepare',
    'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v17-incomplete-locator-hint',
    'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v18-incomplete-prose-parser'
)
if ($plan.file_count -ne 351 -or $plan.logical_bytes -ne 1179468304) { throw 'Unexpected scope.' }
$hashCache = @{}
function VerifiedHash([string]$path) {
    if (-not $hashCache.ContainsKey($path)) { $hashCache[$path] = (Get-FileHash -LiteralPath $path).Hash }
    return $hashCache[$path]
}
foreach ($file in $plan.files) {
    $target = CheckedPath $file.path
    $keeper = CheckedPath $file.retained_identical_copy
    if ($target -eq $keeper) { throw 'Target equals keeper.' }
    foreach ($directory in $allowedDirectories) {
        if ($file.retained_identical_copy.StartsWith($directory + '/')) { throw 'Keeper is inside deletion scope.' }
    }
    if ((Get-Item -LiteralPath $target).Length -ne $file.bytes -or
        (VerifiedHash $target) -ne $file.sha256 -or (VerifiedHash $keeper) -ne $file.sha256) {
        throw "Changed target or retained copy: $($file.path)"
    }
}
$resolvedDirectories = @()
foreach ($directory in $allowedDirectories) {
    $path = CheckedPath $directory
    $children = @(Get-ChildItem -LiteralPath $path -Recurse -Force)
    if (@($children | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint }).Count) {
        throw "Link inside target directory: $path"
    }
    $actual = @($children | Where-Object { -not $_.PSIsContainer } |
        ForEach-Object { $_.FullName.Substring($cleanupProject.Length + 1).Replace('\','/') })
    $expected = @($plan.files | Where-Object { $_.path.StartsWith($directory + '/') } | ForEach-Object { $_.path })
    if (@(Compare-Object $expected $actual).Count) { throw "Directory contents changed: $directory" }
    $resolvedDirectories += $path
}
$standalone = @($plan.files | Where-Object {
    $_.path.StartsWith('build/cli-construction/root-m0-m1-integration-20261003-a/isolated/build/')
})
if ($standalone.Count -ne 2) { throw 'Unexpected standalone file count.' }
Write-Output ('Verified {0} duplicate files: {1:N3} GiB. Retained copies match.' -f $plan.file_count, ($plan.logical_bytes / 1GB))
if (-not $Apply) { Write-Output 'Preview only. Add -Apply to remove these verified copies.'; return }
foreach ($directory in $resolvedDirectories) { Remove-Item -LiteralPath $directory -Recurse -Force }
foreach ($file in $standalone) { Remove-Item -LiteralPath (CheckedPath $file.path) -Force }
foreach ($file in $plan.files) {
    if (Test-Path -LiteralPath (Join-Path $cleanupProject $file.path)) { throw "Target remains: $($file.path)" }
}
Write-Output ('Completed: removed {0:N3} GiB of duplicate files; all retained copies and original logs remain.' -f ($plan.logical_bytes / 1GB))

