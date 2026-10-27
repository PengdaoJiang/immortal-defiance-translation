param([ValidateSet('round4','round5','round6','round8','round9b','round10')][string]$Batch = 'round4', [switch]$Apply)
$ErrorActionPreference = 'Stop'
# One bounded historical batch. This is not a production writer or archive service.
$cleanupProject = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$historyRelative = 'build/native-construction/m3-final-combination-astra-20261013'
if ($Batch -eq 'round8') { $historyRelative = 'build/cli-construction/resume-m0-compatibility-20261003-a/job-01' }
if ($Batch -eq 'round10') { $historyRelative = 'build/cli-construction' }
$historyRoot = [IO.Path]::GetFullPath((Join-Path $cleanupProject $historyRelative))
$planHashes = @{
    round4 = 'C979C3510984750869E8CF2917FD13B4776021CD8D73A55854FF5B2ED65D817E'
    round5 = '4F43A7C44E5BC08B16874FFD5A3D6A75147C092333DD10C5CEFC2E9BB45A7A07'
    round6 = '423734D7FB508439FE1293C6E5B752340AC830DEED921B2610E4B082320C4579'
    round8 = 'F504538F3C13270FE5719C788ABCEA1B492D5BBDFB31BF3907B1A90C91B08994'
    round9b = '134E88F2C6C5705D3A391BC0F2A4CFFEE68CCF36E0C17BFBAD1B1E28ABF26367'
    round10 = '01C76B4DCF199573A82D98E9044FCC6609A57A608272EB018F173779D8A92751'
}
if ($planHashes[$Batch] -notmatch '^[A-F0-9]{64}$') { throw 'This batch has no pinned audited plan yet.' }
$planPath = Join-Path $PSScriptRoot "$Batch-frozen-hardlink-plan.json"
if ((Get-FileHash -LiteralPath $planPath -Algorithm SHA256).Hash -ne $planHashes[$Batch]) { throw 'Audited plan changed.' }
$plan = Get-Content -LiteralPath $planPath -Raw | ConvertFrom-Json
$round4Members = @(foreach ($version in 4..29) {
    "$historyRelative/all-scopes-v$version/candidate-root/materialization/actual-use-payloads.jsonl"
    "$historyRelative/all-scopes-v$version/candidate-root/materialization/raw-use/actual-use-payloads.jsonl"
})
$groups = if ($Batch -eq 'round4') {
    @([pscustomobject]@{sha256=$plan.sha256;bytes=$plan.bytes_per_file;keeper=$plan.keeper;files=$plan.files})
} else { @($plan.groups) }
if ($groups.Count -eq 0) { throw 'No audited groups.' }

Add-Type -TypeDefinition @'
using System;
using System.IO;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
public static class FrozenPayloadFileInfo {
    [StructLayout(LayoutKind.Sequential, Pack=4)] struct Info {
        public uint Attributes; public long Creation; public long Access; public long Write;
        public uint Volume; public uint SizeHigh; public uint SizeLow; public uint Links;
        public uint IndexHigh; public uint IndexLow;
    }
    [StructLayout(LayoutKind.Sequential)] struct StandardInfo {
        public long AllocationSize; public long EndOfFile; public uint NumberOfLinks;
        public byte DeletePending; public byte Directory;
    }
    [DllImport("kernel32.dll", SetLastError=true)] static extern bool GetFileInformationByHandle(SafeFileHandle h, out Info i);
    [DllImport("kernel32.dll", SetLastError=true)] static extern bool GetFileInformationByHandleEx(SafeFileHandle h, uint infoClass, out StandardInfo i, uint size);
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode, SetLastError=true)] static extern uint GetCompressedFileSizeW(string path, out uint high);
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode, SetLastError=true)] static extern bool MoveFileExW(string existing, string replacement, uint flags);
    public static string Native(string path) {
        if (path.StartsWith(@"\\?\")) return path;
        if (path.StartsWith(@"\\") || !Path.IsPathRooted(path)) throw new IOException("Only resolved local paths are allowed.");
        return @"\\?\" + Path.GetFullPath(path);
    }
    public static void Replace(string pending, string target) {
        if (!MoveFileExW(Native(pending), Native(target), 1u | 8u)) throw new System.ComponentModel.Win32Exception();
    }
    public static string Identity(string path) {
        using (var f = File.Open(Native(path), FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete)) {
            Info i; if (!GetFileInformationByHandle(f.SafeFileHandle, out i)) throw new System.ComponentModel.Win32Exception();
            return i.Volume.ToString("X8") + ":" + i.IndexHigh.ToString("X8") + i.IndexLow.ToString("X8");
        }
    }
    public static uint Links(string path) {
        using (var f = File.Open(Native(path), FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete)) {
            Info i; if (!GetFileInformationByHandle(f.SafeFileHandle, out i)) throw new System.ComponentModel.Win32Exception(); return i.Links;
        }
    }
    public static ulong Allocated(string path) {
        using (var f = File.Open(Native(path), FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete)) {
            Info info; if (!GetFileInformationByHandle(f.SafeFileHandle, out info)) throw new System.ComponentModel.Win32Exception();
            if ((info.Attributes & 0x800u) == 0) {
                StandardInfo standard;
                if (!GetFileInformationByHandleEx(f.SafeFileHandle, 1u, out standard, (uint)Marshal.SizeOf(typeof(StandardInfo)))) throw new System.ComponentModel.Win32Exception();
                if (standard.AllocationSize < 0 || standard.Directory != 0) throw new IOException("Invalid regular-file allocation.");
                return (ulong)standard.AllocationSize;
            }
        }
        uint high; uint low = GetCompressedFileSizeW(Native(path), out high);
        if (low == uint.MaxValue && Marshal.GetLastWin32Error() != 0) throw new System.ComponentModel.Win32Exception();
        return ((ulong)high << 32) | low;
    }
}
'@

function HistoricalPath([string]$relative) {
    if ($relative.Contains('\') -or $relative.Contains(':') -or $relative -match '(^|/)\.\.?(/|$)' -or $relative.Contains('//')) { throw 'Non-relative or escaping historical path.' }
    if ($Batch -eq 'round6' -and $relative -notmatch ('^' + [regex]::Escape($historyRelative) + '/evidence-archive-v(?:[1-9]|1[0-9]|2[01])/.+')) { throw 'Round6 is limited to the audited frozen evidence archives.' }
    $allowed = if ($Batch -eq 'round8') {
        $relative -ceq "$historyRelative/input-locks.json" -or $relative -match ('^' + [regex]::Escape($historyRelative) + '/(delivery|final|verified|validated|formal-source-control)/data/nomenclature/.+')
    } elseif ($Batch -eq 'round10') {
        $relative -match '^build/cli-construction/(m3-final-candidate-and-independent-channel-20261013-fs/job-01/build|m3-owner-preparation-single-combination-20261011-fb/job-01/build|m3-final-combination-and-en04-verification-20261011-et/job-02/build/candidate-combination)/.+'
    } elseif ($Batch -eq 'round9b') {
        if ($relative -match ('^' + [regex]::Escape($historyRelative) + '/(?:cultural-transfer-correction|all-scopes-v30|current[^/]*|m5[^/]*)/')) { throw 'Current write-bearing scope is excluded.' }
        @($plan.allowed_roots | Where-Object {
            $_.StartsWith($historyRelative + '/', [StringComparison]::Ordinal) -and
            $relative.StartsWith($_ + '/', [StringComparison]::Ordinal)
        }).Count -eq 1
    } else { $relative -match ('^' + [regex]::Escape($historyRelative) + '/(all-scopes-v(?:[4-9]|1[0-9]|2[0-9])|evidence-archive-v(?:[1-9]|1[0-9]|2[01]))/.+') }
    if (-not $allowed) { throw "Outside the finite frozen scope: $relative" }
    $path = [IO.Path]::GetFullPath((Join-Path $cleanupProject $relative))
    if (-not $path.StartsWith($historyRoot + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Path escapes the historical directory.' }
    $node = Get-Item -LiteralPath $path -Force
    if ($node.PSIsContainer) { throw 'Expected a regular file.' }
    while ($null -ne $node) {
        if ($node.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Reparse point is excluded.' }
        if ($node.FullName -eq $cleanupProject) { break }
        if ($node.PSIsContainer) { $node = $node.Parent } else { $node = $node.Directory }
    }
    return $path
}
function CheckedFile($record, $group) {
    $path = HistoricalPath $record.path
    if ((Get-Item -LiteralPath $path).Length -ne $group.bytes -or
        (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $group.sha256) { throw "Historical bytes changed: $($record.path)" }
    return $path
}
function OriginalIndex($record) {
    $value = [string]$record.original_file_id
    if ($value -notmatch '^(0x[0-9A-Fa-f]{32}|[0-9A-Fa-f]{8}:[0-9A-Fa-f]{16})$') { throw 'Invalid audited original file ID.' }
    return $value.Substring($value.Length - 16).ToUpperInvariant()
}
function ExpectedAcl($record) {
    $value = [string]$record.original_sddl
    if (-not $value -and $Batch -eq 'round4') { $value = [string]$plan.common_sddl }
    if (-not $value) { throw 'Missing audited file security.' }
    return $value
}
$lockDocuments = @{}
function CheckOriginalLock($record, $group) {
    $ref = $record.old_lock
    if ($ref.sha256 -notmatch '^[A-Fa-f0-9]{64}$') { throw 'Invalid original lock hash.' }
    if (-not $lockDocuments.ContainsKey($ref.path)) {
        $path = HistoricalPath $ref.path
        $raw = [IO.File]::ReadAllBytes([FrozenPayloadFileInfo]::Native($path))
        $sha = [Security.Cryptography.SHA256]::Create()
        try { $digest = [BitConverter]::ToString($sha.ComputeHash($raw)).Replace('-','') } finally { $sha.Dispose() }
        if ($digest -ne $ref.sha256) { throw 'Original historical lock changed.' }
        $lockDocuments[$ref.path] = @{sha256=$digest;document=([Text.Encoding]::UTF8.GetString($raw) | ConvertFrom-Json)}
    }
    $locked = $lockDocuments[$ref.path]
    if ($locked.sha256 -ne $ref.sha256) { throw 'Conflicting original lock identity.' }
    $entryPath = if ($ref.entry_path) { [string]$ref.entry_path } else { [string]$record.path }
    if ($Batch -in @('round8','round10')) {
        $selector = if ($Batch -eq 'round8') { 'copied_files' } else { 'files' }
        $sizeField = if ($Batch -eq 'round8') { 'length' } else { 'bytes' }
        if ($ref.selector -cne $selector -or $ref.size_field -cne $sizeField -or
            $plan.allowed_materialization_roots -cnotcontains $ref.materialization_root -or
            $record.path -cne ($ref.materialization_root + '/' + $entryPath)) { throw 'Invalid exact legacy copied-input binding.' }
        $entries = @($locked.document.$selector)
    } else {
        if ($entryPath -ne $record.path) { throw 'Historical lock must explicitly name this exact old path.' }
        $entries = @($locked.document.files) + @($locked.document.components) + @($locked.document.addendum_sources)
        $sizeField = 'bytes'
    }
    $match = @($entries | Where-Object { $_ -and $_.path -ceq $entryPath })
    if ($match.Count -ne 1 -or $match[0].sha256 -ne $group.sha256 -or
        $match[0].$sizeField -ne $group.bytes) { throw "Exact member is absent or changed in its original lock: $entryPath" }
}

if ($Batch -in @('round8','round10')) {
    & python (Join-Path $PSScriptRoot 'test_frozen_hardlink_compatibility.py') "--cli-$Batch"
    if ($LASTEXITCODE -ne 0) { throw 'Frozen CLI provenance or original-reader precheck failed.' }
}

# Validate every member before the first mutation. A partial successful run is
# accepted only when its old path already names this group's original keeper.
$prepared = @()
$allPaths = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
$allIds = [Collections.Generic.HashSet[string]]::new()
[uint64]$beforeAllocated = 0
[uint64]$potential = 0
$remainingPaths = 0
$remainingIds = 0
foreach ($group in $groups) {
    if ($group.sha256 -notmatch '^[A-Fa-f0-9]{64}$' -or $group.bytes -lt 1MB) { throw 'Invalid or sub-1-MiB frozen group.' }
    $records = @($group.keeper) + @($group.files)
    if ($records.Count -lt 2) { throw 'Group needs a keeper and duplicate paths.' }
    if ($Batch -eq 'round4' -and (@($records | Where-Object { $round4Members -cnotcontains $_.path }).Count -or $records.Count -ne 52)) { throw 'Round4 membership changed.' }
    $keeper = CheckedFile $group.keeper $group
    $keeperId = [FrozenPayloadFileInfo]::Identity($keeper)
    if ($keeperId.Split(':')[1] -ne (OriginalIndex $group.keeper) -or
        (Get-Item -LiteralPath $keeper).LastWriteTimeUtc -ne ([DateTime]$group.keeper.original_last_write_utc).ToUniversalTime()) { throw 'Original keeper identity or time changed.' }
    $keeperAcl = ExpectedAcl $group.keeper
    $inventory = @()
    $seen = [Collections.Generic.HashSet[string]]::new()
    foreach ($record in $records) {
        if (-not $allPaths.Add($record.path)) { throw 'Duplicate or ambiguous path across audited groups.' }
        $path = CheckedFile $record $group
        CheckOriginalLock $record $group
        $item = Get-Item -LiteralPath $path -Force
        $identity = [FrozenPayloadFileInfo]::Identity($path)
        if ($Batch -eq 'round9b' -and $plan.retained_existing_alias_paths -ccontains $record.path) {
            if ($identity -ne $keeperId -or -not ($item.Attributes -band [IO.FileAttributes]::ReadOnly)) { throw 'An existing shared alias changed identity or protection.' }
        }
        if ($identity -ne $keeperId) {
            if ($item.Attributes -band [IO.FileAttributes]::ReadOnly) { throw 'A replacement target is already read-only; do not weaken its protection.' }
            if ($Batch -eq 'round9b' -and $plan.replacement_target_paths -cnotcontains $record.path) { throw 'Target is outside the exact independent-file replacement list.' }
        }
        if ($identity.Split(':')[0] -ne $keeperId.Split(':')[0]) { throw 'Different filesystem volume.' }
        if ((ExpectedAcl $record) -ne $keeperAcl -or (Get-Acl -LiteralPath ([FrozenPayloadFileInfo]::Native($path))).Sddl -ne $keeperAcl) { throw 'Audited file security differs; do not combine.' }
        if ($identity -ne $keeperId -and ($identity.Split(':')[1] -ne (OriginalIndex $record) -or
            $item.LastWriteTimeUtc -ne ([DateTime]$record.original_last_write_utc).ToUniversalTime())) { throw 'Historical file identity or time changed after audit.' }
        if ($identity -eq $keeperId -and $item.LastWriteTimeUtc -ne ([DateTime]$group.keeper.original_last_write_utc).ToUniversalTime()) { throw 'Shared keeper timestamp changed.' }
        $streams = @(Get-Item -LiteralPath ([FrozenPayloadFileInfo]::Native($path)) -Stream *)
        if ($streams.Count -ne 1 -or $streams[0].Stream -ne ':$DATA') { throw 'Alternate data stream is excluded.' }
        $allocation = [FrozenPayloadFileInfo]::Allocated($path)
        if ($seen.Add($identity)) {
            if (-not $allIds.Add($identity)) { throw 'Physical identity shared across different groups.' }
            $beforeAllocated += $allocation
            if ($identity -ne $keeperId) { $potential += $allocation; $remainingIds++ }
        }
        $inventory += [pscustomobject]@{record=$record;relative=$record.path;path=$path;identity=$identity;allocated=$allocation}
    }
    foreach ($identity in $seen) {
        $aliases = @($inventory | Where-Object { $_.identity -eq $identity })
        if ([FrozenPayloadFileInfo]::Links($aliases[0].path) -ne $aliases.Count) { throw 'Physical file has aliases outside this exact frozen group.' }
    }
    $remaining = @($inventory | Where-Object { $_.identity -ne $keeperId })
    $remainingPaths += $remaining.Count
    $prepared += [pscustomobject]@{group=$group;keeper=$keeper;keeperId=$keeperId;inventory=$inventory;remaining=$remaining}
}
Write-Output ("Verified {0} frozen old paths in {1} groups; {2} duplicate paths / {3} independent allocations remain; physical release {4:N2} MiB." -f $allPaths.Count,$prepared.Count,$remainingPaths,$remainingIds,($potential / 1MB))
if (-not $Apply) { Write-Output 'Preview only. -Apply preserves all exact old paths as read-only hard links; no M5 or current writer is included.'; return }

foreach ($batchGroup in $prepared) {
    $group = $batchGroup.group
    $keeper = $batchGroup.keeper
    $keeperId = $batchGroup.keeperId
    $null = CheckedFile $group.keeper $group
    if ([FrozenPayloadFileInfo]::Identity($keeper) -ne $keeperId) { throw 'Keeper identity changed before protected replacement.' }
    [IO.File]::SetAttributes([FrozenPayloadFileInfo]::Native($keeper), ((Get-Item -LiteralPath $keeper).Attributes -bor [IO.FileAttributes]::ReadOnly))
    $keeperHandle = [IO.File]::Open([FrozenPayloadFileInfo]::Native($keeper), [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
    try {
      foreach ($row in $batchGroup.remaining) {
        $target = CheckedFile $row.record $group
        if ([FrozenPayloadFileInfo]::Identity($target) -ne $row.identity -or
            [FrozenPayloadFileInfo]::Identity($keeper) -ne $keeperId -or
            (Get-Acl -LiteralPath ([FrozenPayloadFileInfo]::Native($target))).Sddl -ne (ExpectedAcl $row.record)) { throw 'File identity or security changed during the batch.' }
        if ((Get-Item -LiteralPath $target -Force).Attributes -band [IO.FileAttributes]::ReadOnly) { throw 'Independent target became read-only; inspect before replacing.' }
        # Replace one directory entry atomically: old readers never see a missing path.
        # This retires the duplicate allocation, not its historical pathname.
        # A short name avoids exceeding legacy provider path limits for long
        # historical filenames; this loop is sequential within each directory.
        $pending = Join-Path ([IO.Path]::GetDirectoryName($target)) '.storage-dedup-pending'
        if (Test-Path -LiteralPath $pending) { throw "Unexpected pending alias; inspect it before continuing: $pending" }
        try {
            $null = New-Item -ItemType HardLink -Path ([FrozenPayloadFileInfo]::Native($pending)) -Target ([FrozenPayloadFileInfo]::Native($keeper)) -ErrorAction Stop
            if ([FrozenPayloadFileInfo]::Identity($pending) -ne $keeperId -or
                [FrozenPayloadFileInfo]::Identity($target) -ne $row.identity) { throw 'Atomic replacement identities changed.' }
            [FrozenPayloadFileInfo]::Replace($pending, $target)
        } finally {
            # Failed atomic replacement leaves the original target untouched.
            if (Test-Path -LiteralPath $pending) {
                if ([FrozenPayloadFileInfo]::Identity($pending) -ne $keeperId) { throw 'Unexpected pending identity; not removing it.' }
                Remove-Item -LiteralPath $pending -Force -ErrorAction Stop
            }
            [IO.File]::SetAttributes([FrozenPayloadFileInfo]::Native($keeper), ((Get-Item -LiteralPath $keeper).Attributes -bor [IO.FileAttributes]::ReadOnly))
        }
        if ([FrozenPayloadFileInfo]::Identity($target) -ne $keeperId -or
            (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $group.sha256) { throw 'Immediate linked-path verification failed.' }
      }
      foreach ($row in $batchGroup.inventory) {
        $path = CheckedFile $row.record $group
        if ([FrozenPayloadFileInfo]::Identity($path) -ne $keeperId -or
            -not ((Get-Item -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReadOnly)) { throw 'Final old-path binding is not the protected keeper.' }
      }
      if ([FrozenPayloadFileInfo]::Links($keeper) -ne $batchGroup.inventory.Count) { throw 'Unexpected final hard-link count.' }
    } finally {
      try {
        # Even a failed temporary-alias cleanup must not leave the shared inode writable.
        [IO.File]::SetAttributes([FrozenPayloadFileInfo]::Native($keeper), ((Get-Item -LiteralPath $keeper).Attributes -bor [IO.FileAttributes]::ReadOnly))
      } finally {
        $keeperHandle.Dispose()
      }
    }
}

# Reuse the actual old verifier; no model adjudication or production mutation.
if ($Batch -in @('round8','round10')) {
    & python (Join-Path $PSScriptRoot 'test_frozen_hardlink_compatibility.py') "--cli-$Batch"
} else {
    & python (Join-Path $PSScriptRoot 'test_frozen_hardlink_compatibility.py') --real-locks
}
if ($LASTEXITCODE -ne 0) { throw 'Old reference readback failed; do not expand this cleanup.' }
[uint64]$afterAllocated = 0
foreach ($batchGroup in $prepared) { $afterAllocated += [FrozenPayloadFileInfo]::Allocated($batchGroup.keeper) }
foreach ($entry in $lockDocuments.GetEnumerator()) {
    if ((Get-FileHash -LiteralPath (HistoricalPath $entry.Key) -Algorithm SHA256).Hash -ne $entry.Value.sha256) { throw 'Historical output lock changed during the batch.' }
}
Write-Output ("Completed: {0} old references, {1} read-only physical payloads; released {2:N2} MiB physical allocation in this run." -f $allPaths.Count,$prepared.Count,(($beforeAllocated - $afterAllocated) / 1MB))
Write-Output 'All original SHA256 identities and old lock files remain unchanged. No M5 or current installation file was included.'
Write-Output 'Recovery if independent historical copies are needed: copy the keeper to a new path, verify SHA256, then replace only the requested alias. Never write into a shared alias.'
