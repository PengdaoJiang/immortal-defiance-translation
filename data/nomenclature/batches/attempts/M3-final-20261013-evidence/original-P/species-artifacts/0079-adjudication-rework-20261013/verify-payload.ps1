param([string]$Repo = '.')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $Repo
$TaskDir = 'build/native-construction/m3-p-species-artifacts-20261013/0079-adjudication-rework-20261013'
function ReadJson([string]$Path) { Get-Content -Raw -LiteralPath $Path | ConvertFrom-Json -Depth 100 }
function J($Value) { ConvertTo-Json -InputObject $Value -Depth 100 -Compress }
function Need([bool]$Condition,[string]$Message) { if(-not $Condition) { throw $Message } }
function Pointer($Object,[string]$Path) { $Value=$Object; foreach($Part in $Path.TrimStart('/').Split('/')) { $Value=$Value.$Part }; return $Value }
$Inputs=ReadJson "$TaskDir/input-locks.json"
$Observed=@(foreach($F in $Inputs.files) {
 $Actual=(Get-FileHash -LiteralPath $F.path -Algorithm SHA256).Hash
 $Size=(Get-Item -LiteralPath $F.path).Length
 Need ($Actual -ceq $F.sha256) "Input hash: $($F.path)"
 if($null -ne $F.bytes) { Need ($Size -eq $F.bytes) "Input size: $($F.path)" }
 [ordered]@{path=$F.path;sha256=$Actual;bytes=$Size}
})
$P=ReadJson 'data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013.producer.json'
$Records=@(Get-Content -LiteralPath "$TaskDir/current-record-successors.jsonl" | ForEach-Object { $_ | ConvertFrom-Json -Depth 100 })
$N2=@(Get-Content -LiteralPath "$TaskDir/n2-correspondence-delta.jsonl" | ForEach-Object { $_ | ConvertFrom-Json -Depth 100 })
$Owner=@(Get-Content -LiteralPath "$TaskDir/owner-field-delta.jsonl" | ForEach-Object { $_ | ConvertFrom-Json -Depth 100 })
$Reading=ReadJson "$TaskDir/source-reading.json"
$Bindings=ReadJson "$TaskDir/current-source-bindings.json"
$BA=ReadJson 'data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/P-BA-literary-delta.json'
$Mapping=ReadJson 'data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/P-BA-source-mapping.json'
$BJ=ReadJson 'build/cli-construction/m3-owner-and-0079-closeout-20261007-bj/job-02/precise-delta.json'
Need ($Records.Count -eq 14 -and $N2.Count -eq 16 -and $Owner.Count -eq 1) 'Payload counts'
$Lines=[IO.File]::ReadAllLines((Join-Path $Repo $Records[0].asset.candidate_local_path))
Need ($Lines.Count -eq 12122) 'Current aggregate count'
$Ids=@{}; foreach($Para in $Reading.paragraphs) {$Ids[$Para.paragraph_id]=$true}
$CurrentParas=@{}
foreach($Line in [IO.File]::ReadLines((Join-Path $Repo 'build/manifests/paragraphs.jsonl'))) {
 if($Line -match '"paragraph_id"\s*:\s*"([^"]+)"' -and $Ids.ContainsKey($Matches[1])) {
  $Para=$Line|ConvertFrom-Json -Depth 100; $CurrentParas[$Para.paragraph_id]=$Para
 }
}
Need ($CurrentParas.Count -eq 17) '17 source paragraphs'
foreach($Para in $Reading.paragraphs) {Need ((J $Para) -ceq (J $CurrentParas[$Para.paragraph_id])) "Source paragraph $($Para.paragraph_id)"}
$Seen=@{}
foreach($R in $Records) {
 Need (-not $Seen.ContainsKey($R.source_key_sha256)) 'Duplicate successor key'
 $Seen[$R.source_key_sha256]=$true
 $Actual=$Lines[$R.attachment_line_1_based-1]|ConvertFrom-Json -Depth 100
 Need ((J $R.before) -ceq (J $Actual)) "Current before $($R.source_key_sha256)"
 Need ($R.after.association.source_key_sha256 -ceq $R.source_key_sha256) 'Source key preserved'
 foreach($Field in @('source_tuple','raw_record_sha256','original_routing')) {Need ((J $R.before.association.$Field) -ceq (J $R.after.association.$Field)) "History $Field"}
 Need ((J $R.before.raw_source) -ceq (J $R.after.raw_source)) 'Raw source preserved'
 if($R.finding_id -eq 'F01') {
  $Ops=@($N2 | Where-Object source_key_sha256 -EQ $R.source_key_sha256)
  Need ($Ops.Count -eq 2) 'Two correspondence mirrors'
  $Expected=$R.before|ConvertTo-Json -Depth 100|ConvertFrom-Json -Depth 100
  foreach($Op in $Ops) {
   Need ((Pointer $R.before $Op.json_pointer) -ceq $Op.before) 'N2 before'
   Need ($Op.after -ceq $Mapping.correspondence_overrides.($Op.item_id)) 'BA exact correspondence'
   Need ((Pointer $R.after $Op.json_pointer) -ceq $Op.after) 'N2 after'
  }
  $Expected.current_projection.payload.current_literary_record.n2.correspondence=$Ops[0].after
  $Expected.current_projection.payload.n2_source_projection_after_A_mapping.correspondence=$Ops[0].after
  Need ((J $Expected) -ceq (J $R.after)) 'F01 no extra edits'
 } else {
  $After=$R.after.current_projection.payload
  $IsM1=$R.overlay_id -like 'M1-*'
  if($IsM1) {$LockedWhole=@($BA.current_route_replacements | Where-Object {$_.selector.overlay_id -eq $R.overlay_id})[0]; $Locked=$LockedWhole.replacement}
  else {$BJRoute=@($BJ.route_overrides | Where-Object {$_.selector.overlay_id -eq $R.overlay_id})[0]; $LockedWhole=$BJRoute; $Locked=$BJRoute.new}
  Need ((J $LockedWhole) -ceq (J $R.locked_literary_successor)) 'Original exact successor'
  foreach($Prop in $Locked.PSObject.Properties) {
   if($Prop.Name -ne 'source_critical_sha256') {Need ((J $After.($Prop.Name)) -ceq (J $Prop.Value)) "Whole successor $($R.overlay_id) $($Prop.Name)"}
  }
  $Para=$CurrentParas[$After.source_anchor]
  Need ($After.source_critical_sha256 -ceq $Reading.current_critical_sha256) 'Current D9A4'
  Need ($After.source_paragraph_manifest_sha256 -ceq $Reading.paragraph_manifest_sha256) 'Current EBE'
  Need ($After.source_paragraph_sha256 -ceq $Para.critical_sha256) 'Paragraph digest'
  Need ((J $After.patch_ids) -ceq (J $Para.patch_ids)) 'Patch binding'
  Need ($After.historical_binding_witness.source_critical_sha256 -ceq $Locked.source_critical_sha256) 'Original B571 witness'
  # All these exact Chinese windows are BMP code points, so .NET indices equal the stated code-point indices.
  Need (-not [regex]::IsMatch($Para.zh_critical,'[\uD800-\uDFFF]')) 'Span BMP precondition'
  $Span=$After.source_span
  Need ($Para.zh_critical.Substring($Span[0],$Span[1]-$Span[0]) -ceq $After.source_surface) 'Exact lexical span'
  $Consume=$After.consumption
  Need ($Para.zh_critical.Substring($Consume.source_span[0],$Consume.source_span[1]-$Consume.source_span[0]) -ceq $Consume.source_unit) 'Exact consumption span'
  Need ($Consume.english_emissions -eq 1) 'One unit emission'
  if(-not $IsM1) {
   Need ((J $Consume) -ceq (J $BJRoute.consumption)) 'Complete BJ consumption'
   Need ((J $After.precedence) -ceq (J $BJ.precedence)) 'Complete BJ precedence'
   Need ((J $After.explanation_overrides) -ceq (J $BJ.explanation_overrides)) 'Complete BJ explanation'
  }
  Need ((J $After.target_item_ids) -ceq (J $R.after.current_projection.associated_item_ids)) 'Current exact targets'
  Need ((J $After.target_item_ids) -ceq (J $R.after.association.linked_item_ids)) 'Current linked targets'
  Need ((J $After.target_item_ids) -ceq (J $R.after.association.routing_item_ids)) 'Current routing targets'
  if($R.overlay_id -eq 'R06-ORD-001') {
   Need ($After.target_item_ids.Count -eq 5 -and 'NOM-001981' -notin $After.target_item_ids) 'Enumeration five targets excludes 1981'
   Need ($After.consumption.outside_source_span[0] -eq 69 -and $After.consumption.outside_source_span[1] -eq 71) 'Separate earlier occurrence'
  }
 }
}
foreach($B in $Bindings.bindings) {
 $Item=@($P.item_records | Where-Object item_id -EQ $B.item_id)[0]
 Need ($B.selected_rendering_id -ceq $Item.selected_rendering_id) 'Binding REND'
 Need ($B.english_main -ceq $Item.exact_current_projection.selection.english_main) 'Binding main'
 Need (($B.source_key_sha256 -in $Item.actual_uses.source_key_sha256s) -eq $B.source_key_already_present) 'Binding before'
}
Need ($Bindings.bindings.Count -eq 10) 'Ten target bindings'
Need (@($Bindings.bindings | Where-Object {-not $_.source_key_already_present}).Count -eq 5) 'Five explicit key-index additions'
Need ($P.item_records[0].exact_current_projection.promotion.owner_rows[0].definition_or_scope -ceq $Owner[0].before) 'Owner before'
$DefHits=@(Select-String -LiteralPath 'data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013.producer.json' -SimpleMatch $Owner[0].before)
Need ($DefHits.Count -eq 1) 'One old definition in P'
$AssetHits=@()
foreach($F in $Observed | Where-Object {$_.path -match 'standard-packages-representations-v7/.*/0079' -or $_.path -match 'standard-packages-representations-v7/.*/M3-N2N4-20261011-0079.final-20261013/'}) {
 $AssetHits+=@(Select-String -LiteralPath $F.path -SimpleMatch $Owner[0].before)
}
Need ($AssetHits.Count -eq 0) 'No stale owner-definition mirrors in seven attachments'
$Inherit=ReadJson "$TaskDir/inheritance.json"
Need (@($Inherit.item_dispositions|Where-Object disposition -EQ 'accepted').Count -eq 79) '79 actual-A inheritances'
Need (@($Inherit.item_dispositions|Where-Object disposition -EQ 'rework-required').Count -eq 15) '15 actual-A repairs'
foreach($I in $Inherit.item_dispositions) {
 $Item=@($P.item_records|Where-Object item_id -EQ $I.item_id)[0]
 Need ($Item.selected_rendering_id -ceq $I.selected_rendering_id) 'Unchanged selected ID'
 Need ($Item.m2_item_subject_sha256 -ceq $I.m2_item_subject_sha256) 'Unchanged M2 identity'
 Need ($Item.exact_current_projection.selection.english_main -ceq $I.english_main) 'Unchanged main'
 $Rend=@($Item.exact_current_projection.rendering_candidates|Where-Object rendering_id -EQ $I.selected_rendering_id)[0]
 Need ($Rend.strategy -ceq $I.selected_strategy) 'Unchanged strategy'
}
[ordered]@{
 result='pass';producer_task_id='/root/m3_p_species_artifacts';input_files=$Observed;
 current_aggregate_records=12122;exact_current_replacements=14;unaffected_current_records=12108;
 n2_items=8;n2_correspondence_operations=16;complete_route_successors=6;target_bindings=10;
 added_existing_route_key_indexes=5;new_standard_ids=0;new_objects=0;new_map_hits=0;owner_field_operations=1;
 current_paragraphs_verified=17;source_span_and_consumption_verified=6;
 inherited_actual_A_accepted_items=79;actual_A_rework_items=15;retained_main_rend_strategy=94;M2_changed=0;
 stale_owner_definition_occurrences_in_P=1;stale_owner_definition_attachment_occurrences=0;
 boundary='Narrow payload checked only. No candidate table or future standard subject constructed; same-P final confirmation and independent C/A remain required.'
}|ConvertTo-Json -Depth 100

