$ErrorActionPreference = 'Stop'
# Read-only audit of the finite retired combination tree; only the new plan is generated.
$projectRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$baseRel = 'build/native-construction/m3-final-combination-astra-20261013'
$basePath = Join-Path $projectRoot $baseRel
$planPath = Join-Path $PSScriptRoot 'round9-frozen-hardlink-plan.json'
if (Test-Path -LiteralPath $planPath) { throw 'Fixed round9 plan already exists; do not overwrite.' }
$frozenBefore = [datetime]'2026-10-19T00:00:00Z'
$allowedNames = @(Get-ChildItem -LiteralPath $basePath -Directory | Where-Object {
    $_.Name -match '^(all-scopes-v(?:[4-9]|1[0-9]|2[0-9])|evidence-archive-v[0-9]+|culture-species-v3|local-materials-hau-v1|use-association-v1|standard-packages?-.+|prepared-.+|canglong-2146-.+)$'
} | Select-Object -ExpandProperty Name)
$excludedPrior = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
foreach ($round in 4..7) {
    $prior = Get-Content -LiteralPath (Join-Path $PSScriptRoot "round$round-frozen-hardlink-plan.json") -Raw | ConvertFrom-Json
    if ($round -eq 4) { $oldRows = @($prior.keeper) + @($prior.files) }
    else { $oldRows = @($prior.groups | ForEach-Object { @($_.keeper) + @($_.files) }) }
    foreach ($row in $oldRows) { if ($row.path) { [void]$excludedPrior.Add([string]$row.path) } }
}
function AccessPath([string]$path) { return '\\?\' + [IO.Path]::GetFullPath($path) }
Add-Type -TypeDefinition @'
using System;
using System.IO;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
public static class FrozenRound9Info {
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
    [DllImport("kernel32.dll", SetLastError=true)] static extern bool GetFileInformationByHandleEx(SafeFileHandle h, int c, out StandardInfo i, uint size);
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode, SetLastError=true)] static extern uint GetCompressedFileSizeW(string path, out uint high);
    public static string[] Identity(string path) {
        using (var f=File.Open(path,FileMode.Open,FileAccess.Read,FileShare.ReadWrite|FileShare.Delete)) {
            Info i; if(!GetFileInformationByHandle(f.SafeFileHandle,out i)) throw new System.ComponentModel.Win32Exception();
            return new string[]{i.Volume.ToString("X8")+":"+i.IndexHigh.ToString("X8")+i.IndexLow.ToString("X8"),i.Links.ToString()};
        }
    }
    public static ulong Allocated(string path) {
        using(var f=File.Open(path,FileMode.Open,FileAccess.Read,FileShare.ReadWrite|FileShare.Delete)) {
            Info i; if(!GetFileInformationByHandle(f.SafeFileHandle,out i)) throw new System.ComponentModel.Win32Exception();
            if((i.Attributes&0x800u)==0) {
                StandardInfo s; if(!GetFileInformationByHandleEx(f.SafeFileHandle,1,out s,(uint)Marshal.SizeOf<StandardInfo>())) throw new System.ComponentModel.Win32Exception();
                return checked((ulong)s.AllocationSize);
            }
        }
        uint hi; uint lo=GetCompressedFileSizeW(path,out hi);
        if(lo==uint.MaxValue && Marshal.GetLastWin32Error()!=0) throw new System.ComponentModel.Win32Exception();
        return ((ulong)hi<<32)|lo;
    }
}
'@
$ancestors = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
function CheckRegular([string]$path) {
    $node = Get-Item -LiteralPath (AccessPath $path) -Force
    if ($node.PSIsContainer -or ($node.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw "Not regular: $path" }
    $p = $node.Directory
    while ($null -ne $p) {
        if ($ancestors.Add($p.FullName) -and ($p.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw "Reparse ancestor: $($p.FullName)" }
        $p = $p.Parent
    }
    return $node
}
if ((Get-Volume -DriveLetter ([IO.Path]::GetPathRoot($projectRoot).Substring(0,1))).FileSystemType -ne 'NTFS') { throw 'NTFS required.' }
$records = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::OrdinalIgnoreCase)
$skipped = [Collections.Generic.List[object]]::new()
$lockRefs = [Collections.Generic.List[object]]::new()
foreach ($name in $allowedNames) {
    $dir = Join-Path $basePath $name
    foreach ($lockItem0 in @(Get-ChildItem -LiteralPath $dir -File -Filter '*output-locks.json')) {
        $lockPath = $lockItem0.FullName
        $lockItem = CheckRegular $lockPath
        if ($lockItem.LastWriteTimeUtc -ge $frozenBefore) { throw "Recent historical lock: $lockPath" }
        $lockHash = (Get-FileHash -LiteralPath (AccessPath $lockPath) -Algorithm SHA256).Hash
        $lock = Get-Content -LiteralPath (AccessPath $lockPath) -Raw | ConvertFrom-Json
        $lockRel = "$baseRel/$name/$($lockItem.Name)"
        $lockRefs.Add([pscustomobject]@{path=$lockRel;sha256=$lockHash})
        foreach ($entry in @($lock.files)+@($lock.components)+@($lock.addendum_sources)) {
            if ($null -eq $entry -or [long]$entry.bytes -lt 1048576) { continue }
            $rel = [string]$entry.path
            if ($rel.Contains('\') -or $rel.Contains(':') -or $rel -match '(^|/)\.\.?(/|$)' -or $rel.Contains('//')) { continue }
            if (-not $rel.StartsWith("$baseRel/$name/",[StringComparison]::OrdinalIgnoreCase)) { continue }
            if ($excludedPrior.Contains($rel)) { continue }
            if ($rel -match '(?i)(^|/)(input|output)-locks\.json$|cultural-transfer-correction|m5-') { continue }
            $full = [IO.Path]::GetFullPath((Join-Path $projectRoot $rel))
            if (-not $full.StartsWith([IO.Path]::GetFullPath($dir)+'\',[StringComparison]::OrdinalIgnoreCase)) { throw "Escaping lock: $rel" }
            if ($records.ContainsKey($rel)) {
                if ($records[$rel].sha256 -ne $entry.sha256 -or $records[$rel].bytes -ne $entry.bytes) { throw "Conflicting old locks: $rel" }
                continue
            }
            $records.Add($rel,[pscustomobject]@{path=$rel;full=$full;sha256=([string]$entry.sha256).ToUpperInvariant();bytes=[long]$entry.bytes;old_lock=[pscustomobject]@{path=$lockRel;sha256=$lockHash;entry_path=$rel;entry_sha256=([string]$entry.sha256).ToUpperInvariant();entry_bytes=[long]$entry.bytes}})
        }
    }
}
$groups = [Collections.Generic.List[object]]::new()
$candidates = @($records.Values | Group-Object sha256,bytes | Where-Object Count -gt 1)
foreach ($candidate in $candidates) {
    $eligible = [Collections.Generic.List[object]]::new()
    foreach ($record in $candidate.Group) {
        $item = CheckRegular $record.full
        if ($item.LastWriteTimeUtc -ge $frozenBefore) { $skipped.Add([pscustomobject]@{path=$record.path;reason='Recent modification'}); continue }
        if ($item.Attributes -band [IO.FileAttributes]::ReadOnly) { $skipped.Add([pscustomobject]@{path=$record.path;reason='Already read-only; no new sharing'}); continue }
        $access = AccessPath $record.full
        $identity = [FrozenRound9Info]::Identity($access)
        if ([int]$identity[1] -ne 1) { $skipped.Add([pscustomobject]@{path=$record.path;reason='Already shared or external alias';link_count=[int]$identity[1]}); continue }
        try { $streams = @(Get-Item -LiteralPath $access -Stream *) }
        catch { $skipped.Add([pscustomobject]@{path=$record.path;reason='ADS inspection unavailable; excluded'}); continue }
        if ($streams.Count -ne 1 -or $streams[0].Stream -ne ':$DATA') { $skipped.Add([pscustomobject]@{path=$record.path;reason='Alternate stream';streams=@($streams.Stream)}); continue }
        if ($item.Length -ne $record.bytes) { throw "Frozen size mismatch: $($record.path)" }
        $hash = (Get-FileHash -LiteralPath $access -Algorithm SHA256).Hash
        if ($hash -ne $record.sha256) { throw "Frozen hash mismatch: $($record.path)" }
        $eligible.Add([pscustomobject]@{path=$record.path;sha256=$hash;bytes=$item.Length;original_file_id=$identity[0];original_volume_id=$identity[0].Split(':')[0];original_link_count=1;original_allocation_bytes=[FrozenRound9Info]::Allocated($access);original_attributes=$item.Attributes.ToString();original_creation_utc=$item.CreationTimeUtc.ToString('o');original_last_write_utc=$item.LastWriteTimeUtc.ToString('o');original_sddl=(Get-Acl -LiteralPath $access).Sddl;old_lock=$record.old_lock})
    }
    foreach ($compatible in @($eligible | Group-Object original_sddl,original_volume_id | Where-Object Count -gt 1)) {
        $members = @($compatible.Group | Sort-Object original_allocation_bytes,@{Expression={$_.path.Length}},path)
        if (@($members.original_file_id|Sort-Object -Unique).Count -ne $members.Count) { throw 'Nonunique single-link IDs.' }
        $keeper = $members[0]
        $targets = @($members|Select-Object -Skip 1)
        $groups.Add([pscustomobject]@{sha256=$keeper.sha256;bytes=$keeper.bytes;keeper=$keeper;files=$targets;file_count=$members.Count;logical_duplicate_bytes=([long]$keeper.bytes*$targets.Count);independent_duplicate_allocation_bytes=([long]($targets|Measure-Object original_allocation_bytes -Sum).Sum)})
    }
}
$ordered = @($groups|Sort-Object independent_duplicate_allocation_bytes -Descending)
$usedLocks = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
foreach ($group in $ordered) { foreach($r in @($group.keeper)+@($group.files)) { [void]$usedLocks.Add($r.old_lock.path) } }
$usedRoots = @($ordered | ForEach-Object { @($_.keeper)+@($_.files) } | ForEach-Object { $baseRel+'/'+$_.path.Substring($baseRel.Length+1).Split('/')[0] } | Sort-Object -Unique)
foreach ($lockRef in $lockRefs) { if ($usedLocks.Contains($lockRef.path) -and (Get-FileHash -LiteralPath (AccessPath (Join-Path $projectRoot $lockRef.path))).Hash -ne $lockRef.sha256) { throw 'Original lock changed during audit.' } }
$plan = [ordered]@{
    date='2026-10-22';batch='round9';status='freshly-verified-awaiting-path-preserving-deduplication';action='Replace exact frozen duplicates by read-only NTFS hardlinks under the one existing executor; every original pathname and locked byte remains. Audit does not mutate evidence.';
    scope_root=$baseRel;allowed_directory_names=$allowedNames;allowed_roots=$usedRoots;exact_lock_paths=@();minimum_bytes=1048576;frozen_before_utc=$frozenBefore.ToUniversalTime().ToString('o');
    group_count=$ordered.Count;audited_files=[long](($ordered|Measure-Object file_count -Sum).Sum);replacement_targets=[long](($ordered|ForEach-Object{$_.files.Count}|Measure-Object -Sum).Sum);logical_duplicate_bytes=[long](($ordered|Measure-Object logical_duplicate_bytes -Sum).Sum);independent_duplicate_allocation_bytes=[long](($ordered|Measure-Object independent_duplicate_allocation_bytes -Sum).Sum);actual_physical_bytes_freed=0;
    allocation_measurement='Compressed files: GetCompressedFileSizeW; uncompressed files: GetFileInformationByHandleEx(FileStandardInfo).AllocationSize.';
    all_files_fresh_sha256_verified=$true;all_original_lock_entries_match=$true;all_group_files_single_link_and_distinct_ids=$true;all_group_files_same_acl_and_ntfs_volume=$true;all_files_and_ancestors_no_reparse=$true;all_files_no_alternate_streams=$true;
    groups=$ordered;audited_original_locks=@($lockRefs|Where-Object{$usedLocks.Contains($_.path)});excluded=@($skipped);
    candidate_summary=[ordered]@{lock_declared_large_files=$records.Count;multi_member_hash_groups=$candidates.Count;single_hash_files=@($records.Values|Group-Object sha256,bytes|Where-Object Count -eq 1).Count;excluded_prior_plan_paths=$excludedPrior.Count};
    protected_scope=@('Every path listed by round4 through round7; no tail chasing','All-scopes-v30, top-level current* and final-installation-candidate','Current cultural-transfer-correction, M5, formal tables and original novel','Original output locks and scripts','Everything outside the exact pinned groups');
    execution_requirements=@('Root alone pins this plan and extends the already-tested executor exact allowed-directory scope; this audit does not change the executor.','Freshly recheck plan and old-lock hashes plus exact member entries, SHA256, length, FileID, ACL, same NTFS volume, no reparse/ADS, and link count before mutation.','Use same-directory temporary hardlink plus atomic replacement and protected immutable keeper; failure retains original path.','Preserve original lock bytes, literary content, responsibility and all original paths; timestamps are recorded here because aliases share keeper metadata.','Recheck every member after replacement; actual allocation difference is the released space, not logical duplicate bytes.','History may be read by current consumers; stable paths and original hashes continue to satisfy those readers. Do not run retired writer main functions.');
    real_readers=@([ordered]@{path="$baseRel/prepare_use_association.py";lines='22-26,39-48';behavior='Actual existing verifier streams old paths and checks exact bytes/hash/length; extraction of its read-only functions only.'},[ordered]@{path="$baseRel/materialize_culture_current_v7.py";lines='11,17,29,31';behavior='Reads frozen lock and historical data through unchanged paths; historical copytree creates a distinct successor, not in-place mutation.'});
    audit_notes=@('Historical filename current is not mistaken for current mutable production; only exact immutable old-directory output-lock members enter.','All prior round4-7 paths are excluded, including incomplete tails.','Different-content stages are not merged just because filenames or structures resemble each other.','Large files are selected from old output-lock identities rather than a whole-project prose or source reread.','No replacement, deletion, hardlink, attribute change, Git operation or construction dispatch was performed by this audit.');
}
[IO.File]::WriteAllText($planPath,($plan|ConvertTo-Json -Depth 12)+[Environment]::NewLine,[Text.UTF8Encoding]::new($false))
[pscustomobject]@{path=$planPath;sha256=(Get-FileHash -LiteralPath $planPath).Hash;groups=$plan.group_count;files=$plan.audited_files;targets=$plan.replacement_targets;logical_duplicate_bytes=$plan.logical_duplicate_bytes;physical_duplicate_allocation_bytes=$plan.independent_duplicate_allocation_bytes;excluded=$skipped.Count;top_groups=@($ordered|Select-Object -First 12 sha256,bytes,file_count,independent_duplicate_allocation_bytes,@{N='keeper';E={$_.keeper.path}})}|ConvertTo-Json -Depth 5
