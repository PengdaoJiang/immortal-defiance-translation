param([string]$Workspace = '.')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $Workspace
$base = 'build/native-construction/m3-final-combination-astra-20261013/standard-package-abilities-rework-v13/'
$prep = 'build/native-construction/m3-p-species-artifacts-20261013/abilities-adjudication-rework-20261013/'
$attempt = 'data/nomenclature/batches/attempts/'
$newName = 'M3-N2N4-20261011-ABILITIES.rework-01-20261013'
$oldName = 'M3-N2N4-20261011-ABILITIES.final-20261013'
$errors = [Collections.Generic.List[string]]::new()
$checked = [Collections.Generic.List[object]]::new()
$seen = @{}
function ReadJ($path) { Get-Content -LiteralPath $path -Raw | ConvertFrom-Json }
function ReadJL($path) { @(Get-Content -LiteralPath $path | Where-Object { $_.Trim() } | ForEach-Object { $_ | ConvertFrom-Json }) }
function Same($a,$b) { (ConvertTo-Json -InputObject $a -Depth 100 -Compress) -ceq (ConvertTo-Json -InputObject $b -Depth 100 -Compress) }
function Require($value,$label) { if (-not $value) { $errors.Add($label) } }
function HashText([string]$text) {
 $h = [Security.Cryptography.SHA256]::Create()
 try { ([BitConverter]::ToString($h.ComputeHash([Text.Encoding]::UTF8.GetBytes($text)))).Replace('-','') } finally { $h.Dispose() }
}
function CheckFile($path,$sha,$bytes,$role) {
 if ($seen.ContainsKey($path)) { Require ($seen[$path] -eq $sha) "Conflicting expected hash: $path"; return }
 $seen[$path] = $sha
 if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { $errors.Add("Missing: $path"); return }
 $actual = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
 $length = (Get-Item -LiteralPath $path).Length
 Require ($actual -eq $sha) "Hash: $path"
 if ($null -ne $bytes) { Require ($length -eq $bytes) "Bytes: $path" }
 $checked.Add([ordered]@{path=$path;sha256=$actual;bytes=$length;role=$role})
}
function Ptr($object,[string]$pointer) {
 $value=$object
 foreach($part in $pointer.TrimStart('/').Split('/')) {
  if($value -is [Array]) {$value=$value[[int]$part]} else {$value=$value.$part}
 }
 return $value
}
$p=ReadJ ($base+'installation-root/'+$attempt+$newName+'.producer.json')
$old=ReadJ ($attempt+$oldName+'.producer.json')
$qa=ReadJ ($base+'qa.json')
$plock=ReadJ ($base+'M3-N2N4-20261011-ABILITIES.rework-01.output-locks.json')
$lock=ReadJ ($base+'output-locks.json')
CheckFile ($base+'output-locks.json') '808D2A3CA310D1AE6E364D839451B074C2B94E2498E8D4666EFF384F38399A49' $null 'exact supplied standard root lock'
CheckFile ($base+'M3-N2N4-20261011-ABILITIES.rework-01.output-locks.json') 'ADC1A71782527DDFE4038876C5D354FAAD9B0D995DB045110DA74BDA72CC9653' $null 'exact package lock'
CheckFile ($base+'installation-root/'+$attempt+$newName+'.producer.json') 'FE2B0B0FFF6A9705EBCC708B70435BE40F1C5A2CC45B937C6145B4519D84CE64' $null 'unsigned standard P actually confirmed'
foreach($f in @($lock.files)+@($plock.files)) {CheckFile $f.path $f.sha256 $f.bytes 'supplied standard output/attachment'}
foreach($a in $p.attachments) {CheckFile $a.candidate_local_path $a.sha256 $a.bytes 'exact producer attachment'}
foreach($f in (ReadJ ($prep+'output-locks.json')).files) {CheckFile $f.path $f.sha256 $f.bytes 'own frozen literary rework payload'}
CheckFile ($prep+'output-locks.json') 'EE0EE4FBF83D4DDC63C14FF98B334D0B3B4D0FCE4A0F9951A76B48E1713730E5' $null 'own frozen rework lock'
foreach($f in (ReadJ ($prep+'input-locks.json')).files) {CheckFile $f.path $f.sha256 $f.bytes 'previously read effective input; hash continuity only this turn'}
$targets=@('NOM-000036','NOM-000066','NOM-002695')
Require ($p.item_records.Count -eq 171) '171 members'
$oldBy=@{}; foreach($r in $old.item_records) {$oldBy[$r.item_id]=$r}
$unchanged=0; $m2=0
foreach($r in $p.item_records) {
 $o=$oldBy[$r.item_id]
 Require ($null -ne $o) ('Old member '+$r.item_id)
 if($targets -notcontains $r.item_id) {Require (Same $o $r) ('Unchanged record '+$r.item_id);$unchanged++}
 Require (Same $o.exact_current_projection.item $r.exact_current_projection.item) ('M2 item '+$r.item_id)
 Require ($o.m2_item_subject_sha256 -ceq $r.m2_item_subject_sha256) ('M2 subject '+$r.item_id)
 Require ($o.selected_rendering_id -ceq $r.selected_rendering_id) ('Selected REND '+$r.item_id)
 Require (Same $o.exact_current_projection.rendering_candidates $r.exact_current_projection.rendering_candidates) ('All historical rendering rows '+$r.item_id)
 Require (Same $o.n2_correspondence $r.n2_correspondence) ('N2 '+$r.item_id)
 Require (Same $o.n4_system_review $r.n4_system_review) ('N4 '+$r.item_id)
 $m2++
}
Require ($unchanged -eq 168) '168 unchanged records'
$ownerOps=ReadJL ($prep+'owner-field-delta.jsonl')
$bindingOps=ReadJL ($prep+'producer-binding-delta.jsonl')
foreach($op in $ownerOps) {
 Require (Same (Ptr $old $op.producer_json_pointer) $op.before) ('Owner before '+$op.item_id+'/'+$op.field)
 Require (Same (Ptr $p $op.producer_json_pointer) $op.after) ('Owner after '+$op.item_id+'/'+$op.field)
}
foreach($op in $bindingOps) {
 Require (Same (Ptr $old $op.json_pointer) $op.before) ('Binding before '+$op.json_pointer)
 Require (Same (Ptr $p $op.json_pointer) $op.after) ('Binding after '+$op.json_pointer)
}
$oldAsset=$base+'installation-root/'+$attempt+$oldName+'/'
$newAsset=$base+'installation-root/'+$attempt+$newName+'/'
$oldCur=ReadJL ($oldAsset+'actual-use-current.jsonl')
$newCur=ReadJL ($newAsset+'actual-use-current.jsonl')
$oldCon=ReadJL ($oldAsset+'conditional-forms-and-local-limits.jsonl')
$newCon=ReadJL ($newAsset+'conditional-forms-and-local-limits.jsonl')
$oldShared=ReadJL ($oldAsset+'shared-package-bounded-records.jsonl')
$newShared=ReadJL ($newAsset+'shared-package-bounded-records.jsonl')
$ownCur=ReadJL ($prep+'current-use-additions.jsonl')
$ownCon=ReadJL ($prep+'conditional-carrier-additions.jsonl')
$additional=ReadJL ($newAsset+'additional-current-use-projections.jsonl')
Require ($newCur.Count -eq 21 -and $oldCur.Count -eq 18) '21 current = 18 old + 3 new'
Require ($newCon.Count -eq 8 -and $oldCon.Count -eq 5) '8 conditions = 5 old + 3 new'
Require ($newShared.Count -eq 47 -and (Same $oldShared $newShared)) '47 shared unchanged'
Require (Same $oldCur @($newCur | Select-Object -First 18)) 'Old 18 full current records unchanged'
Require (Same $oldCon @($newCon | Select-Object -First 5)) 'Old five complete conditions unchanged'
Require (Same $ownCon @($newCon | Select-Object -Last 3)) 'Three complete conditions equal P source'
$sourceKeys=@()
$sourceLines=[IO.File]::ReadAllLines((Join-Path $Workspace ($prep+'current-use-additions.jsonl')))
for($i=0;$i -lt 3;$i++) {
 $source=$ownCur[$i]
 $r=@($newCur | Where-Object {$_.current_projection.item_id -eq $source.item_id -and $_.current_projection.route -eq $source.route})
 Require ($r.Count -eq 1) ('Single direct source '+$source.item_id)
 $r=$r[0]
 Require (Same $r.current_projection $source) ('Complete current payload '+$source.item_id)
 Require ($r.raw_source.raw_record_sha256 -ceq (HashText $sourceLines[$i])) ('Raw source line hash '+$source.item_id)
 $tuple=@($source.route,($prep+'current-use-additions.jsonl'),'1D0EE7810BA2BDC9D046244F93F864CC4A6394E7B98534B3458900F459A8AC69',($i+1))
 Require (Same $r.association.source_tuple $tuple) ('Exact source tuple '+$source.item_id)
 $key=HashText (ConvertTo-Json -InputObject $tuple -Compress)
 Require ($r.association.source_key_sha256 -ceq $key) ('Source key '+$source.item_id)
 Require (Same $r.association.direct_item_ids @($source.item_id)) ('Direct item association '+$source.item_id)
 $item=@($p.item_records | Where-Object {$_.item_id -eq $source.item_id})[0]
 Require (Same $item.actual_uses.source_key_sha256s @($key)) ('Item source-key binding '+$source.item_id)
 Require (Same $item.actual_uses.additional_source_key_sha256s @($key)) ('Additional source-key binding '+$source.item_id)
 Require ($item.actual_uses.current_use_asset -ceq ($attempt+$newName+'/actual-use-current.jsonl')) ('Current asset '+$source.item_id)
 $a=@($additional | Where-Object {$_.source_key_sha256 -eq $key})
 Require ($a.Count -eq 1) ('Additional current source '+$source.item_id)
 Require (Same $a[0].current_projection $source) ('Additional current payload '+$source.item_id)
 Require (Same $a[0].full_locked_handoff_record $source) ('Complete source provenance '+$source.item_id)
 $sourceKeys+=[ordered]@{item_id=$source.item_id;source_key_sha256=$key}
}
$inherit=ReadJ ($prep+'unchanged-168-inheritance.json')
Require ($inherit.items.Count -eq 168) 'Exact inheritance count'
foreach($r in $inherit.items) {
 $actual=@($p.item_records | Where-Object {$_.item_id -eq $r.item_id})[0]
 Require ($actual.item_subject_sha256 -ceq $r.item_subject_sha256) ('Inherited subject '+$r.item_id)
 Require ($actual.selected_rendering_id -ceq $r.selected_rendering_id) ('Inherited REND '+$r.item_id)
}
$archive=ReadJ $p.complete_literary_evidence_archive.candidate_local_path
CheckFile $p.complete_literary_evidence_archive.candidate_local_path $p.complete_literary_evidence_archive.sha256 $null 'new precise evidence index'
$archiveLock='build/native-construction/m3-final-combination-astra-20261013/evidence-archive-v11/output-locks.json'
CheckFile $archiveLock 'C4C8868BBD7ED8159A605DCCE6CC5801668936F2CFFC2C21C8D8FCC4405679E3' $null 'bounded archive successor lock'
foreach($f in (ReadJ $archiveLock).files) {CheckFile $f.path $f.sha256 $f.bytes 'archive v11 new bounded files/index'}
$indexMap=@{}
foreach($f in $archive.files) {$indexMap[$f.original_path+'|'+$f.sha256]=$f}
$oldIndex=ReadJ $old.complete_literary_evidence_archive.candidate_local_path
$rawPath='build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination/materialization/actual-use-payloads.jsonl'
$raw=$indexMap[$rawPath+'|8983FFBD486381D039395C8778A690D4276BB86494D91D46A7830C0556AB3C27']
Require ($null -ne $raw) 'Exact historical raw aggregate retained'
if($raw) {CheckFile $raw.candidate_local_path $raw.sha256 $raw.bytes 'Historical raw aggregate byte continuity only; not a new full literary reading'}
CheckFile 'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v8/output-locks.json' '66C18B1D3A4735330E10E73438D5AAB6BF753321A7572A60278F891183ADAC74' $null 'Exact candidate combination identity; no other-scope P confirmation'
CheckFile $old.complete_literary_evidence_archive.candidate_local_path $old.complete_literary_evidence_archive.sha256 $null 'old P inherited index; path/hash continuity comparison'
$keptIndex=0
foreach($f in $oldIndex.files) {Require ($indexMap.ContainsKey($f.original_path+'|'+$f.sha256)) ('Historical index entry '+$f.original_path);$keptIndex++}
$reachable=0
foreach($f in @((ReadJ ($prep+'input-locks.json')).files)+@((ReadJ ($prep+'output-locks.json')).files)) {
 if($f.path -eq 'build/manifests/paragraphs.jsonl') {continue}
 $key=$f.path+'|'+$f.sha256
 Require ($indexMap.ContainsKey($key)) ('Exact bounded archive dependency '+$f.path)
 if($indexMap.ContainsKey($key)) {$a=$indexMap[$key];CheckFile $a.candidate_local_path $a.sha256 $a.bytes ('Archived exact original: '+$f.path);$reachable++}
}
$directChains=@{}
foreach($r in $p.item_records) {
 $c=$r.effective_inherited_literary_chain
 if($c.effective_package_A_path) {$directChains[$c.effective_package_A_path+'|'+$c.effective_package_A_sha256]=$true}
 if($c.selection_locator) {$path=$c.selection_locator -replace ':\d+$','';$directChains[$path+'|'+$c.selection_source_sha256]=$true}
}
foreach($key in $directChains.Keys) {
 Require ($indexMap.ContainsKey($key)) ('Direct selected effective chain '+$key)
 if($indexMap.ContainsKey($key)) {$a=$indexMap[$key];CheckFile $a.candidate_local_path $a.sha256 $a.bytes 'Unchanged direct item effective chain'}
}
foreach($suffix in @('-counter','-adjudication')) {
 $d=$attempt+$oldName+$suffix+'/'
 $l=ReadJ ($d+'output-locks.json')
 foreach($f in $l.outputs) {CheckFile ($d+$f.path) $f.sha256 $f.bytes 'Actual closed C/A original output'}
}
$guard=ReadJ ($base+'guard-and-input-binding.json')
Require ($guard.actual_function_return -ceq $p.input_manifest_sha256) 'Real public guard input matches'
Require ($guard.actual_guard_observed_path_count -eq 3749 -and $guard.actual_guard_glob_count -eq 0 -and $guard.observed_dependencies_unchanged) 'Recorded guard facts'
Require ($p.subject_sha256 -ceq '43C923F0B0C70F4AC4ED584ADC46EEE73FFB4B035BA25E1E220AC3C309827977') 'Exact v13 subject'
Require ($p.input_manifest_sha256 -ceq $old.input_manifest_sha256) 'M2 manifest unchanged'
$result=[ordered]@{
 producer_task_id='/root/m3_p_species_artifacts'
 scope='Exact ABILITIES rework-01 v13; byte/structure checks, not literary adjudication or a new public-guard execution'
 errors=@($errors)
 candidate_P_sha256='FE2B0B0FFF6A9705EBCC708B70435BE40F1C5A2CC45B937C6145B4519D84CE64'
 subject_sha256=$p.subject_sha256
 unchanged_item_records=$unchanged
 preserved_M2_item_records=$m2
 owner_deltas=$ownerOps.Count
 binding_deltas=$bindingOps.Count
 new_complete_conditions=$ownCon.Count
 current_records=$newCur.Count
 old_current_records_preserved=$oldCur.Count
 shared_records_preserved=$newShared.Count
 conditions=$newCon.Count
 new_current_source_bindings=$sourceKeys
 old_archive_path_hash_pairs_preserved=$keptIndex
 bounded_exact_dependency_archive_resolutions=$reachable
 item_direct_effective_chain_path_hash_pairs=$directChains.Count
 real_public_guard='Read and verified locked result only; not executed or authored by this P'
 checked_files=@($checked)
}
$result | ConvertTo-Json -Depth 100
if($errors.Count) {exit 1}

