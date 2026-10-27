param([ValidateSet('round5','round6')][string]$Round = 'round5')
$ErrorActionPreference = 'Stop'
# Read-only source audit; the sole generated output is this batch's fixed cleanup plan.
$projectRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$baseRel = 'build/native-construction/m3-final-combination-astra-20261013'
$basePath = Join-Path $projectRoot $baseRel
$planPath = Join-Path $PSScriptRoot "$Round-frozen-hardlink-plan.json"
if (Test-Path -LiteralPath $planPath) { throw 'Plan already exists; do not overwrite a fixed audit.' }
$allowedNames = if ($Round -eq 'round6') { @(1..21 | ForEach-Object { "evidence-archive-v$_" }) } else { @((4..29 | ForEach-Object { "all-scopes-v$_" }) + (1..21 | ForEach-Object { "evidence-archive-v$_" })) }
$frozenBefore = [datetime]'2026-10-16T00:00:00Z'
function AccessPath([string]$path) {
    if ($Round -eq 'round6') { return '\\?\' + [IO.Path]::GetFullPath($path) }
    return $path
}
Add-Type -TypeDefinition @'
using System;
using System.IO;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
public static class FrozenRound5Info {
    [StructLayout(LayoutKind.Sequential, Pack=4)] struct Info {
        public uint Attributes; public long Creation; public long Access; public long Write;
        public uint Volume; public uint SizeHigh; public uint SizeLow; public uint Links;
        public uint IndexHigh; public uint IndexLow;
    }
    [StructLayout(LayoutKind.Sequential)] struct StandardInfo {
        public long AllocationSize; public long EndOfFile; public uint NumberOfLinks;
        [MarshalAs(UnmanagedType.U1)] public bool DeletePending;
        [MarshalAs(UnmanagedType.U1)] public bool Directory;
    }
    [DllImport("kernel32.dll", SetLastError=true)] static extern bool GetFileInformationByHandle(SafeFileHandle h, out Info i);
    [DllImport("kernel32.dll", SetLastError=true)] static extern bool GetFileInformationByHandleEx(SafeFileHandle h, int infoClass, out StandardInfo i, uint size);
    public static string[] Identity(string path) {
        using (var f = File.Open(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete)) {
            Info i; if (!GetFileInformationByHandle(f.SafeFileHandle, out i)) throw new System.ComponentModel.Win32Exception();
            return new string[] { i.Volume.ToString("X8") + ":" + i.IndexHigh.ToString("X8") + i.IndexLow.ToString("X8"), i.Links.ToString() };
        }
    }
    public static ulong Allocated(string path) {
        using (var f = File.Open(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete)) {
            StandardInfo i;
            if (!GetFileInformationByHandleEx(f.SafeFileHandle, 1, out i, (uint)Marshal.SizeOf<StandardInfo>())) throw new System.ComponentModel.Win32Exception();
            return checked((ulong)i.AllocationSize);
        }
    }
}
'@
$checkedAncestors = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
function CheckRegular([string]$path) {
    $node = Get-Item -LiteralPath (AccessPath $path) -Force
    if ($node.PSIsContainer -or ($node.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw "Not a regular file: $path" }
    $ancestor = $node.Directory
    while ($null -ne $ancestor) {
        if ($checkedAncestors.Add($ancestor.FullName)) {
            if ($ancestor.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse ancestor: $($ancestor.FullName)" }
        }
        $ancestor = $ancestor.Parent
    }
    return $node
}
$expectedVolume = (Get-Volume -DriveLetter ([IO.Path]::GetPathRoot($projectRoot).Substring(0,1)))
if ($expectedVolume.FileSystemType -ne 'NTFS') { throw 'NTFS required.' }
$records = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::OrdinalIgnoreCase)
$skipped = [Collections.Generic.List[object]]::new()
$lockRefs = [Collections.Generic.List[object]]::new()
foreach ($name in $allowedNames) {
    $dir = Join-Path $basePath $name
    $lockPath = Join-Path $dir 'output-locks.json'
    if (-not (Test-Path -LiteralPath $lockPath)) { continue }
    $lockItem = CheckRegular $lockPath
    if ($lockItem.LastWriteTimeUtc -ge $frozenBefore) { throw "Recent historical lock: $lockPath" }
    $lockHash = (Get-FileHash -LiteralPath (AccessPath $lockPath) -Algorithm SHA256).Hash
    $lock = Get-Content -LiteralPath (AccessPath $lockPath) -Raw | ConvertFrom-Json
    $lockRel = "$baseRel/$name/output-locks.json"
    $lockRefs.Add([pscustomobject]@{path=$lockRel;sha256=$lockHash})
    foreach ($entry in @($lock.files) + @($lock.components) + @($lock.addendum_sources)) {
        if ($null -eq $entry -or [long]$entry.bytes -lt 1048576) { continue }
        $rel = ([string]$entry.path).Replace('\','/')
        if (-not $rel.StartsWith("$baseRel/$name/",[StringComparison]::OrdinalIgnoreCase)) { continue }
        # Current-bearing projections are conservatively outside this batch even if historical.
        if ($rel -match '(?i)current|cultural|(^|/)(input|output)-locks\.json$') { continue }
        $full = [IO.Path]::GetFullPath((Join-Path $projectRoot $rel))
        if (-not $full.StartsWith([IO.Path]::GetFullPath($dir)+'\',[StringComparison]::OrdinalIgnoreCase)) { throw "Escaping lock entry: $rel" }
        if (-not (Test-Path -LiteralPath $full -PathType Leaf)) { throw "Missing frozen entry: $rel" }
        if ($records.ContainsKey($rel)) { continue }
        $records.Add($rel,[pscustomobject]@{path=$rel;full=$full;sha256=([string]$entry.sha256).ToUpperInvariant();bytes=[long]$entry.bytes;old_lock=[pscustomobject]@{path=$lockRel;sha256=$lockHash;entry_path=[string]$entry.path;entry_sha256=([string]$entry.sha256).ToUpperInvariant();entry_bytes=[long]$entry.bytes}})
    }
}
$groups = [Collections.Generic.List[object]]::new()
$hashCandidates = @($records.Values | Group-Object sha256,bytes | Where-Object Count -gt 1)
foreach ($candidate in $hashCandidates) {
    $eligible = [Collections.Generic.List[object]]::new()
    foreach ($record in $candidate.Group) {
        $item = CheckRegular $record.full
        if ($item.LastWriteTimeUtc -ge $frozenBefore) { $skipped.Add([pscustomobject]@{path=$record.path;reason='Recent modification'}); continue }
        if ($item.Attributes -band [IO.FileAttributes]::ReadOnly) { $skipped.Add([pscustomobject]@{path=$record.path;reason='ReadOnly content excluded conservatively'}); continue }
        $access = AccessPath $record.full
        $identity = [FrozenRound5Info]::Identity($access)
        if ([int]$identity[1] -ne 1) { $skipped.Add([pscustomobject]@{path=$record.path;reason='Already hardlinked or external aliases';link_count=[int]$identity[1]}); continue }
        try { $streams = @(Get-Item -LiteralPath $access -Stream *) }
        catch { $skipped.Add([pscustomobject]@{path=$record.path;reason='Stream inspection unavailable (historical long path); excluded rather than bypassed'}); continue }
        if ($streams.Count -ne 1 -or $streams[0].Stream -ne ':$DATA') { $skipped.Add([pscustomobject]@{path=$record.path;reason='Alternate data stream'}); continue }
        if ($item.Length -ne $record.bytes) { throw "Frozen size mismatch: $($record.path)" }
        $hash = (Get-FileHash -LiteralPath $access -Algorithm SHA256).Hash
        if ($hash -ne $record.sha256) { throw "Frozen hash mismatch: $($record.path)" }
        $acl = (Get-Acl -LiteralPath $access).Sddl
        $eligible.Add([pscustomobject]@{path=$record.path;sha256=$hash;bytes=$item.Length;original_file_id=$identity[0];original_volume_id=$identity[0].Split(':')[0];original_link_count=[int]$identity[1];original_allocation_bytes=[FrozenRound5Info]::Allocated($access);original_attributes=$item.Attributes.ToString();original_creation_utc=$item.CreationTimeUtc.ToString('o');original_last_write_utc=$item.LastWriteTimeUtc.ToString('o');original_sddl=$acl;old_lock=$record.old_lock})
    }
    foreach ($compatible in @($eligible | Group-Object original_sddl,original_volume_id | Where-Object Count -gt 1)) {
        $members = @($compatible.Group | Sort-Object path)
        $ids = @($members.original_file_id | Sort-Object -Unique)
        if ($ids.Count -ne $members.Count) { throw 'Unexpected shared identity in single-link set.' }
        $keeper = $members[0]
        $targets = @($members | Select-Object -Skip 1)
        $groups.Add([pscustomobject]@{sha256=$keeper.sha256;bytes=$keeper.bytes;keeper=$keeper;files=$targets;file_count=$members.Count;logical_duplicate_bytes=([long]$keeper.bytes*$targets.Count);independent_duplicate_allocation_bytes=([long]($targets | Measure-Object original_allocation_bytes -Sum).Sum)})
    }
}
$ordered = @($groups | Sort-Object independent_duplicate_allocation_bytes -Descending)
$plan = [ordered]@{
    date='2026-10-22';batch=$Round;status='freshly-verified-awaiting-path-preserving-deduplication';action='Share exact frozen content by NTFS hardlinks, retaining every original pathname. This plan performs no replacement.';
    scope_root=$baseRel;allowed_directory_names=$allowedNames;minimum_bytes=1048576;frozen_before_utc=$frozenBefore.ToUniversalTime().ToString('o');
    group_count=$ordered.Count;audited_files=[long](($ordered | Measure-Object file_count -Sum).Sum);replacement_targets=[long](($ordered | ForEach-Object {$_.files.Count} | Measure-Object -Sum).Sum);
    logical_duplicate_bytes=[long](($ordered | Measure-Object logical_duplicate_bytes -Sum).Sum);independent_duplicate_allocation_bytes=[long](($ordered | Measure-Object independent_duplicate_allocation_bytes -Sum).Sum);actual_physical_bytes_freed=0;
    allocation_measurement='GetFileInformationByHandleEx(FileStandardInfo).AllocationSize, including uncompressed cluster allocation';all_files_fresh_sha256_verified=$true;all_original_lock_entries_match=$true;all_group_files_single_link_and_distinct_ids=$true;all_group_files_same_acl_and_ntfs_volume=$true;all_files_and_ancestors_no_reparse=$true;all_files_no_alternate_streams=$true;
    groups=$ordered;audited_original_locks=@($lockRefs);excluded=@($skipped);
    protected_scope=@('Everything outside these exact groups','All paths containing current or cultural','all-scopes-v30 and later versions','Current M5 and cultural revision/install-ready trees','Round 4 and every pre-existing multi-hardlink file','Original source and formal data','Original lock files and historical producer scripts');
    execution_requirements=@('Immediately recheck plan hash, exact target membership, original lock hashes/entries, content hashes/lengths, FileIDs, ACL, NTFS volume, no reparse/ADS, and single-link count before mutation.','Use the already tested single executor; no second execution mechanism.','Preserve every original pathname, original lock bytes, and all literary content and responsibility chains.','Make shared historical content immutable against in-place writes; future successors must be distinct physical files. Hardlinks are not copy-on-write.','Original per-path timestamps are preserved in this plan; linked aliases necessarily share keeper metadata.','Recheck actual allocation and validate existing historical consumers after atomic replacement. Logical duplicate bytes are not physical space freed.');
    real_readers=@([ordered]@{path="$baseRel/prepare_use_association.py";lines='22-26,39-48';behavior='Streams actual path bytes and validates locked path/hash/length, unchanged by hardlink aliasing.'},[ordered]@{path="$baseRel/materialize_culture_current_v7.py";lines='11,17,29,31';behavior='Validates old lock, reads raw payload, copies old package to a new version; only the new current projection is written.'},[ordered]@{path="$baseRel/finish_wanglin_alias_handoff_v14.py";lines='13,16,28-31';behavior='Copies old frozen candidate/installation to a new version, writes new version fields and verifies other unchanged content.'});
    audit_notes=@('Inputs enumerated only from original output locks in the named frozen directories; no full-repository hash or source reread.','A hash group with only one independently eligible file is omitted. Same-name different bytes are not merged.','Every included member was read anew and checked against its own original lock; allocation was measured for every individual independent file, not extrapolated.','No deletion, link creation, attributes change, original evidence edit or production dispatch was performed by this audit.')
}
$json = $plan | ConvertTo-Json -Depth 12
[IO.File]::WriteAllText($planPath,$json+[Environment]::NewLine,[Text.UTF8Encoding]::new($false))
[pscustomobject]@{plan=$planPath;sha256=(Get-FileHash -LiteralPath $planPath -Algorithm SHA256).Hash;groups=$plan.group_count;files=$plan.audited_files;targets=$plan.replacement_targets;logical_duplicate_bytes=$plan.logical_duplicate_bytes;physical_duplicate_allocation_bytes=$plan.independent_duplicate_allocation_bytes;excluded_count=$skipped.Count;top_groups=@($ordered | Select-Object -First 10 sha256,bytes,file_count,logical_duplicate_bytes,independent_duplicate_allocation_bytes,@{N='example';E={$_.keeper.path}})} | ConvertTo-Json -Depth 5
