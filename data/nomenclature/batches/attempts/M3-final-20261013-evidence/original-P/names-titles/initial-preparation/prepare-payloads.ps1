param([ValidateSet('payloads','locks','verify')][string]$Phase='payloads', [string]$OutputName='', [int]$Start=0, [int]$Limit=0)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$repo='.'
$outRel='build/native-construction/m3-p-names-titles-20261013/build'
$out=Join-Path $repo $outRel
$fb='build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build'
$candidate="$fb/candidate-combination"
$ey='build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-01/build'
$fn='build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-02/build'
$fa="$candidate/materialization/owner-preparation-sources"
function Read-J([string]$p){ Get-Content -Raw -LiteralPath (Join-Path $repo $p) | ConvertFrom-Json -AsHashtable }
function Read-L([string]$p){ @(Get-Content -LiteralPath (Join-Path $repo $p) | ForEach-Object { $_ | ConvertFrom-Json -AsHashtable }) }
function Read-T([string]$p){ @(Import-Csv -Delimiter "`t" -LiteralPath (Join-Path $repo $p)) }
function To-J($x){ ConvertTo-Json -InputObject $x -Depth 100 }
function To-L($x){ (@($x) | ForEach-Object { ConvertTo-Json -InputObject $_ -Depth 100 -Compress }) -join "`n" }
function Copy-H($x){ (ConvertTo-Json -InputObject $x -Depth 100 -Compress) | ConvertFrom-Json -AsHashtable }
function Hash-P([string]$p){ (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $repo $p)).Hash }
function Emit-Patch($files){
  $parts=[System.Collections.Generic.List[string]]::new()
  $parts.Add('*** Begin Patch')
  foreach($name in @($files.Keys | Sort-Object)){
    if($OutputName -and $name -ne $OutputName){continue}
    $target=Join-Path $out $name
    $lines=@([string]$files[$name] -split "`r?`n")
    if($Limit -gt 0){$lines=@($lines | Select-Object -Skip $Start -First $Limit)}
    if($Start -eq 0){
      if(Test-Path -LiteralPath $target){ throw "Output already exists: $target; frozen preparation cannot be silently overwritten." }
      $parts.Add("*** Add File: $target")
    }else{
      $oldLines=@(Get-Content -LiteralPath $target)
      if($oldLines.Count -ne $Start){throw "Append start mismatch: $name"}
      $parts.Add("*** Update File: $target")
      $parts.Add('@@')
      $parts.Add(' '+$oldLines[-1])
    }
    foreach($line in $lines){ $parts.Add('+'+$line) }
  }
  $parts.Add('*** End Patch')
  $parts -join "`n"
}
if($Phase -eq 'locks'){
  $entries=@(Get-ChildItem -File -LiteralPath $out | Where-Object Name -NE 'output-locks.json' | Sort-Object Name | ForEach-Object {
    [ordered]@{path="$outRel/$($_.Name)";sha256=(Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash;bytes=$_.Length}
  })
  Emit-Patch @{ 'output-locks.json'=(To-J ([ordered]@{producer_task_id='/root/m3_p_names_titles';status='frozen preparation files only; no final package subject or acceptance';files=$entries})) }
  exit
}
$expected=[ordered]@{
 'data/editorial/m2-chinese-nomenclature-snapshot.json'='423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53'
 "$candidate/output-locks.json"='4AB385BBCB54784765B29C4C00BE39F5D84D14A5943E124630372B3DCA6175CB'
 'build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/independent-verification.md'='C46F3BACA4570845DE66ECC2C6C19CD71F66ED5C6EF793D0B17B8BA4FDBCB747'
 "$fn/correspondence.md"='29B3946FF575F7FC85B493E4540CC48CA172F790D88D2C96EBD99F4FFD040597'
 "$fn/localized-after-delta.jsonl"='80BA2F5B1C0A8DA42EC818F455C7E737412F81360965E8B2563277AF36AB32D5'
 "$fn/input-output-locks.json"='4BC0E0B66657795447E7847DDBA3749ACE6A1EE3EAFD4489E5DE7F728CBB2678'
 'build/cli-construction/m3-faithful-nickname-numeric-representation-preparation-20261011-fr/job-01/build/representation-candidate/handoff.md'='1FFC65B11CAD99C31BBCDD66860F8DF63AEDBBC83E8963B0F8CFD73DCC96BF15'
}
foreach($p in $expected.Keys){ if((Hash-P $p) -cne $expected[$p]){ throw "Locked input changed: $p" } }
$dec=Read-J "$outRel/producer-decisions.json"
$owners=Read-L "$ey/owner-carriers.jsonl"
$m2=@{}; foreach($r in (Read-T 'data/nomenclature/items.tsv')){$m2[$r.item_id]=$r}
$sel=@{}; foreach($r in (Read-T "$candidate/nomenclature/english-main-selections.tsv")){$sel[$r.item_id]=$r}
$tables=@{entities=@{};terms=@{}}
foreach($t in @('entities','terms')){
  foreach($r in (Read-T "$candidate/termbase/$t.tsv")){
    $h=$r | ConvertTo-Json -Depth 20 -Compress | ConvertFrom-Json -AsHashtable
    $key=if($t -eq 'entities'){$h.entity_id}else{$h.term_id}
    $tables[$t][$key]=$h
  }
}
$pinyin=@{};foreach($r in (Read-T "$fa/FA-pinyin-diff.tsv")){if($r.local_owner_key.StartsWith('EY01-')){$pinyin[$r.item_id]=$r.pinyin_after}}
$fnBy=@{};foreach($r in (Read-L "$fn/localized-after-delta.jsonl")){$fnBy[$r.item_id]=$r}
if($owners.Count -ne 426 -or $pinyin.Count -ne 343){throw 'Scope count changed'}
$scope=@($sel.Values | Where-Object package -In @('persons','organizations','titles','0080') | Sort-Object item_id)
if($scope.Count -ne 1070){throw 'Four package membership changed'}
$prepared=[System.Collections.Generic.List[object]]::new()
$deltas=[System.Collections.Generic.List[object]]::new()
$orgRepairs=[System.Collections.Generic.List[object]]::new()
function Add-Fields($item,$local,$table,$before,$after,$reason,$basis,$binding){
  foreach($field in @($after.Keys | Sort-Object)){
    if($field -in @('entity_id','term_id')){continue}
    if([string]$before[$field] -cne [string]$after[$field]){
      $deltas.Add([ordered]@{item_id=$item;local_owner_key=$local;table=$table;candidate_binding_hint=$binding;field=$field;before=$before[$field];after=$after[$field];reason=$reason;basis=$basis;status='P-preparation; independent final C/A required'})
    }
  }
}
foreach($row in $owners){
  $id=$row.item_id;$after=Copy-H $row.termbase_row;$decision=$dec.decisions[$id]
  if($pinyin.ContainsKey($id)){$after.pinyin=$pinyin[$id]}
  if($fnBy.ContainsKey($id) -and $fnBy[$id].after.english_main){$after.en_preferred=$fnBy[$id].after.english_main}
  if($row.table -eq 'entities' -and $after.description -ceq '# 组织211项完整文学稿裁定'){
    if($row.package -ne 'organizations' -or -not $m2.ContainsKey($id)){throw "Unexpected organization description: $id"}
    $orgRepairs.Add([ordered]@{item_id=$id;local_owner_key=$row.local_owner_key;field='description';before=$after.description;after=$m2[$id].notes;source='data/nomenclature/items.tsv';source_selector="item_id=$id; field=notes";reason='Wrong A-document heading was materialized as a definition. Exact current accepted Chinese sense replaces only this description; full English P conditions remain in EY evidence/items.jsonl and the effective A chain.'})
    $after.description=$m2[$id].notes
  }
  if($decision){
    if($decision.Contains('owner_fields')){foreach($field in $decision.owner_fields.Keys){$after[$field]=$decision.owner_fields[$field]}}
    if($decision.Contains('owner_replacements')){foreach($rep in $decision.owner_replacements){
      if(-not $after[$rep.field].Contains($rep.before)){throw "Replacement source missing: $id"}
      $after[$rep.field]=$after[$rep.field].Replace($rep.before,$rep.after)
    }}
  }
  $binding=[string]$sel[$id].standard_owner_id
  if($decision -and $decision.Contains('existing_owner_reuse')){$binding=$decision.existing_owner_reuse}
  $before=if($binding){$tables[$row.table][$binding]}else{$row.termbase_row}
  if(-not $before){throw "No exact candidate before: $id/$binding"}
  if($id -eq 'NOM-000929'){
    # Preserve historical record fields except the exact literary category/head/scope decision.
    $after=Copy-H $before
    foreach($field in $decision.owner_fields.Keys){$after[$field]=$decision.owner_fields[$field]}
  }
  $basis=@("EY01:evidence/items.jsonl record $($row.evidence_record)",'M2:current accepted Chinese projection')
  $reason='Confirm the EY representation and scoped FA transcription; English selection and all inherited P/C/A conditions remain operative.'
  if($decision){$basis+=@($decision.basis);$reason=$decision.reason}
  if(@($orgRepairs | Where-Object {$_.item_id -eq $id}).Count){$reason='Replace the erroneous A heading with exact current M2 notes, preserving the full English chain.';$basis+='ORG-DESCRIPTION-70'}
  Add-Fields $id $row.local_owner_key $row.table $before $after $reason $basis $binding
  $full=Copy-H $after
  if($row.table -eq 'entities'){$full.entity_id=''}else{$full.term_id=''}
  $prepared.Add([ordered]@{item_id=$id;package=$row.package;local_owner_key=$row.local_owner_key;table=$row.table;proposed_fields=$full;existing_owner_reuse=if($id -eq 'NOM-000929'){'TERM-0503'}else{''};candidate_binding_hint=$binding;decision_kind=if($decision){$decision.kind}else{'P-confirmed-representation-inheriting-unchanged-literary-choice'};reason=$reason;basis=$basis;source_provenance=$row.provenance;evidence_record=$row.evidence_record;actual_use_record_numbers=$row.explicit_actual_use_record_numbers;status='P-preparation only; final combination not seen or frozen'})
}
if($orgRepairs.Count -ne 70){throw 'Exact erroneous-heading class is not 70'}
foreach($id in $dec.decisions.Keys){
  if(@($owners | Where-Object {$_.item_id -eq $id}).Count){continue}
  $decision=$dec.decisions[$id];if(-not $decision.Contains('owner_fields')){continue}
  $binding=$sel[$id].standard_owner_id;$table=if($binding.StartsWith('TERM-')){'terms'}else{'entities'}
  $before=$tables[$table][$binding];$after=Copy-H $before
  foreach($field in $decision.owner_fields.Keys){$after[$field]=$decision.owner_fields[$field]}
  Add-Fields $id "P-NAMES-TITLES::$id" $table $before $after $decision.reason $decision.basis $binding
}
$constructions=[System.Collections.Generic.List[object]]::new()
foreach($id in @($dec.decisions.Keys | Sort-Object)){
  $choice=$dec.decisions[$id];if(-not $choice.Contains('english_main')){continue}
  $forms=@();$conditionLimit='';$raw=''
  if($fnBy.ContainsKey($id)){$forms=@($fnBy[$id].after.conditional_forms);$conditionLimit=$fnBy[$id].after.conditional_limit}
  if($choice.Contains('conditional_forms')){$forms=@($choice.conditional_forms)}
  if($choice.Contains('conditional_limit')){$conditionLimit=$choice.conditional_limit}
  $before=$sel[$id]
  $after=[ordered]@{english_main=$choice.english_main;raw_selected_expression=$choice.english_main;conditional_constructions=(ConvertTo-Json -InputObject $forms -Depth 40 -Compress);conditional_limit=$conditionLimit}
  $constructions.Add([ordered]@{item_id=$id;local_key="P-NAMES-TITLES::$id";carrier='nomenclature/english-main-selections.tsv';candidate_rendering_hint=$before.rendering_id;candidate_owner_hint=$before.standard_owner_id;before=[ordered]@{english_main=$before.english_main;raw_selected_expression=$before.raw_selected_expression;conditional_constructions=$before.conditional_constructions;conditional_limit=$before.conditional_limit};after=$after;conditional_forms=$forms;decision_kind=$choice.kind;reason=$choice.reason;basis=$choice.basis;consumer_rule='Use this exact main and these scoped forms in current owner, selected rendering and actual-use consumers. Preserve original P/C/A/history. A representative head is not an unconditional per-occurrence output; do not blanket-replace homographs or original evidence.';status='P-preparation; not final acceptance'})
}
$ret=Read-J "$ey/retired-ENT-0348.proposal.json"
$retAfter=Copy-H $ret.before
$retAfter.first_source_unit=''
$retAfter.notes='Historical first_source_unit was SU-000899, specifically SU-000899-P0039, in the pre-correction 夜无忧 record; it is preserved here as provenance, not a current literal first-attestation claim. The current destination remains NOM-000514 / ENT-0199 at SU-000409-P0044. Blank current first_source_unit does not create an identity, alias, current form, or new English choice; the original deprecated record is retained.'
$retDelta=[ordered]@{local_key='EY01-RETIRED::ENT-0348';producer_task_id='/root/m3_p_names_titles';before=$ret.before;after=$retAfter;changed_fields=@('first_source_unit','notes');destination_unchanged=$ret.destination_unchanged;prior_A=$ret.prior_A;reason='Current critical SU899 has 叶无忧. Preserve the former 夜 record and its English/pinyin as deprecated history, moving only its historical first anchor to notes. This alternative representation is a new P choice, not retroactively accepted by the two old A documents.';status='P-preparation; final independent C/A required'}
$checks=[ordered]@{producer_task_id='/root/m3_p_names_titles';scope_members=$scope.Count;owner_proposals=$prepared.Count;scoped_FA_transcriptions=$pinyin.Count;unchanged_original_nonempty_pinyin=83;FA_value_exception='NOM-000929 uses existing TERM-0503 wenshouwang, not a new spaced replacement';organization_description_repairs=$orgRepairs.Count;field_delta_count=$deltas.Count;selection_construction_records=$constructions.Count;retired_record_changed_fields=@('first_source_unit','notes');new_standard_IDs_allocated=0;formal_tables_written=0;final_package_subject_signed=$false;status='local mechanical assertions only; no literary acceptance or full pipeline QA'}
if(@($prepared | Group-Object {$_.item_id} | Where-Object Count -NE 1).Count){throw 'Duplicate owner proposals'}
if(@($prepared | Where-Object {$_.proposed_fields.category -eq ''}).Count){throw 'Category unresolved'}
if(@($prepared | Where-Object {$_.proposed_fields.pinyin -eq ''}).Count){throw 'Pinyin unresolved'}
foreach($id in @('NOM-000030','NOM-000322','NOM-001996','NOM-002732')){if($dec.decisions[$id].english_main -match '/|;'){throw 'Joined representative head'}}
$scopeLines=[System.Collections.Generic.List[string]]::new()
$scopeLines.Add("item_id`tpackage`tpreparation_disposition`teffective_A_path`teffective_A_sha256")
foreach($r in $scope){
  $disp=if($dec.decisions.Contains($r.item_id)){$dec.decisions[$r.item_id].kind}elseif(@($orgRepairs | Where-Object {$_.item_id -eq $r.item_id}).Count){'exact-description-field-repair; inherited-literary-choice'}elseif(@($owners | Where-Object {$_.item_id -eq $r.item_id}).Count){'representation-confirmation; unchanged-literary-chain'}else{'inherit unchanged valid A; no re-adjudication in this preparation'}
  $scopeLines.Add("$($r.item_id)`t$($r.package)`t$disp`t$($r.effective_A_path)`t$($r.effective_A_sha256)")
}
$inputPaths=@($expected.Keys)+@(
 "$fb/handoff.md","$fb/reconciliation-report.md","$candidate/nomenclature/english-main-selections.tsv","$candidate/termbase/entities.tsv","$candidate/termbase/terms.tsv",
 "$ey/handoff.md","$ey/preparation.md","$ey/owner-carriers.jsonl","$ey/field-conflicts.jsonl","$ey/owner-reuse-suggestions.jsonl","$ey/conditional-constructions.jsonl","$ey/retired-ENT-0348.proposal.json","$ey/input-locks.json","$ey/evidence/items.jsonl",
 "$fa/FA-pinyin-diff.tsv","$fa/FA-reading-limits.md","$fa/FA-preparation-notes.md",
 'data/governance/schema.md','data/nomenclature/items.tsv','build/manifests/paragraphs.jsonl',
 'data/nomenclature/batches/attempts/M3-persons-20261007-complete/adjudication.md',
 'data/nomenclature/batches/attempts/M3-persons-20261007-complete/current-decisions.md',
 'data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/adjudication.md',
 'data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/item-adjudication.tsv',
 'data/nomenclature/batches/attempts/M3-organizations-20261007-complete/adjudication.md',
 'data/nomenclature/batches/attempts/M3-organizations-20261007-local-second/adjudication.md',
 'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/adjudication.md',
 'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/P-choices.tsv',
 'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/C-override-dispositions.tsv',
 'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md',
 'data/nomenclature/discovery/m3-retired-entities-20261007.adjudication.md',
 'data/nomenclature/discovery/m3-retired-entities-consumption-20261007.adjudication.md',
 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01/sources.md',
 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02/producer.md',
 'build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/item-review.md',
 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/decisions.md',
 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/producer.md'
) | Sort-Object -Unique
$inputEntries=@(foreach($p in $inputPaths){$info=Get-Item -LiteralPath (Join-Path $repo $p);[ordered]@{path=$p;sha256=Hash-P $p;bytes=$info.Length;reading_scope='See producer-preparation.md; a full-file hash is not a claim of full-file literary rereading.'}})
$outputs=@{
 'owner-representation-preparation.jsonl'=(To-L $prepared)
 'field-deltas.jsonl'=(To-L $deltas)
 'organization-description-repairs.jsonl'=(To-L $orgRepairs)
 'selection-constructions.jsonl'=(To-L $constructions)
 'retired-owner-delta.json'=(To-J $retDelta)
 'scope-inheritance-index.tsv'=($scopeLines -join "`n")
 'input-locks.json'=(To-J ([ordered]@{producer_task_id='/root/m3_p_names_titles';M2_Chinese_projection='9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC';files=$inputEntries}))
 'verification.json'=(To-J $checks)
}
if($Phase -eq 'verify'){
  foreach($name in $outputs.Keys){
    $actual=Get-Content -Raw -LiteralPath (Join-Path $out $name)
    $wanted=([string]$outputs[$name]).Replace("`r`n","`n").TrimEnd("`n")+"`n"
    if($actual -cne $wanted){throw "Exact generated content differs: $name"}
  }
  ConvertTo-Json -InputObject ([ordered]@{result='pass';generated_files_exactly_reproduced=$outputs.Count;source_files_unchanged=$true;formal_QA_or_acceptance=$false}) -Compress
}else{
  Emit-Patch $outputs
}
