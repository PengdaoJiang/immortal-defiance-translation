param([string]$Package='ARTIFACTS')
$ErrorActionPreference='Stop'
$base='build/native-construction/m3-final-combination-astra-20261013/'
$newRoot=$base+'standard-packages-species-archive-v10/'
$oldRoot=$base+'standard-packages-representations-v7/'
$attempt='installation-root/data/nomenclature/batches/attempts/'
$stem="M3-N2N4-20261011-$Package.final-20261013"
$newP=Get-Content -LiteralPath ($newRoot+$attempt+$stem+'.producer.json') -Raw|ConvertFrom-Json
$oldP=Get-Content -LiteralPath ($oldRoot+$attempt+$stem+'.producer.json') -Raw|ConvertFrom-Json
$diffs=@()
foreach($field in (@($oldP.PSObject.Properties.Name)+@($newP.PSObject.Properties.Name)|Select-Object -Unique)){
 if(($oldP.$field|ConvertTo-Json -Depth 95 -Compress)-cne($newP.$field|ConvertTo-Json -Depth 95 -Compress)){
  $diffs += [pscustomobject]@{field=$field;before=$oldP.$field;after=$newP.$field}
 }
}
$files=@()
foreach($f in $newP.attachments){
 $old=@($oldP.attachments|Where-Object{$_.formal_target_path-eq$f.formal_target_path})[0]
 $files += [pscustomobject]@{path=$f.candidate_local_path;formal_target_path=$f.formal_target_path;expected_sha256=$f.sha256;sha256=(Get-FileHash -LiteralPath $f.candidate_local_path).Hash;bytes=(Get-Item -LiteralPath $f.candidate_local_path).Length;old_expected_sha256=$old.sha256;old_actual_sha256=(Get-FileHash -LiteralPath $old.candidate_local_path).Hash;byte_identical_to_v7=($f.sha256-eq$old.sha256)}
}
$indexPath=$newP.complete_literary_evidence_archive.candidate_local_path
$index=Get-Content -LiteralPath $indexPath -Raw|ConvertFrom-Json
$oldIndex=Get-Content -LiteralPath $oldP.complete_literary_evidence_archive.candidate_local_path -Raw|ConvertFrom-Json
$needed=Get-Content -LiteralPath 'build/native-construction/m3-p-species-artifacts-20261013/final-standard-v7-check-20261013/direct-effective-local-chain-archive-check.json' -Raw|ConvertFrom-Json
$earlier=Get-Content -LiteralPath 'build/native-construction/m3-p-species-artifacts-20261013/final-standard-bounded-followup-20261013/missing-effective-archive-files.json' -Raw|ConvertFrom-Json
$archiveChecks=@()
foreach($r in @($needed.rows)+@($earlier.files)){
 $original=if($r.path){$r.path}else{$r.original_path}
 $hits=@($index.files|Where-Object {$_.original_path-eq$original -and $_.sha256-eq$r.sha256})
 $actual=@($hits|ForEach-Object {[pscustomobject]@{candidate_local_path=$_.candidate_local_path; formal_target_path=$_.formal_target_path; sha256=(Get-FileHash -LiteralPath $_.candidate_local_path).Hash; bytes=(Get-Item -LiteralPath $_.candidate_local_path).Length}})
 $archiveChecks += [pscustomobject]@{original_path=$original;expected_sha256=$r.sha256;expected_bytes=$r.bytes;copies=$actual;ok=($actual.Count-gt 0 -and @($actual|Where-Object {$_.sha256-ne$r.sha256 -or $_.bytes-ne$r.bytes}).Count-eq 0)}
}
$indexMap=@{};foreach($f in $index.files){$indexMap[$f.original_path+'|'+$f.sha256]=$true}
$oldIndexMissing=@($oldIndex.files|Where-Object{!$indexMap.ContainsKey($_.original_path+'|'+$_.sha256)}|Select-Object original_path,sha256)
$lockResults=@()
foreach($path in @(($newRoot+'output-locks.json'),($newRoot+"M3-N2N4-20261011-$Package.output-locks.json"),($base+'evidence-archive-v9/output-locks.json'))){
 $lock=Get-Content -LiteralPath $path -Raw|ConvertFrom-Json
 $errors=@($lock.files|Where-Object {(Get-FileHash -LiteralPath $_.path).Hash-ne$_.sha256 -or (Get-Item -LiteralPath $_.path).Length-ne$_.bytes})
 $lockResults += [pscustomobject]@{path=$path;sha256=(Get-FileHash -LiteralPath $path).Hash;files=$lock.files.Count;errors=$errors}
}
[pscustomobject]@{
 producer_task_id='/root/m3_p_species_artifacts'
 package=$Package
 producer_path=$newRoot+$attempt+$stem+'.producer.json'
 producer_sha256=(Get-FileHash -LiteralPath ($newRoot+$attempt+$stem+'.producer.json')).Hash
 item_count=$newP.item_records.Count
 item_records_identical=(($newP.item_records|ConvertTo-Json -Depth 95 -Compress)-ceq($oldP.item_records|ConvertTo-Json -Depth 95 -Compress))
 subject_sha256=$newP.subject_sha256
 subject_unchanged=($newP.subject_sha256-ceq$oldP.subject_sha256)
 input_manifest_sha256=$newP.input_manifest_sha256
 manifest_unchanged=($newP.input_manifest_sha256-ceq$oldP.input_manifest_sha256)
 top_level_diffs=$diffs
 attachments=$files
 archive_index_path=$indexPath
 archive_index_sha256=(Get-FileHash -LiteralPath $indexPath).Hash
 required_archive_files=$archiveChecks
 old_index_entries_missing=$oldIndexMissing
 lock_checks=$lockResults
}|ConvertTo-Json -Depth 95

