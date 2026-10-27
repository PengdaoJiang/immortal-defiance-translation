param([ValidateSet('rows','names','carriers','refresh','locks','verify')][string]$Phase='verify',[int]$Start=0,[int]$Count=80,[ValidateSet('rows','names','carriers')][string]$Target='rows')
$ErrorActionPreference='Stop'
$taskId='/root/m3_p_names_titles'
$dir='build/native-construction/m3-p-names-titles-20261013/strategy-supplement-20261013'
$prior='build/native-construction/m3-p-names-titles-20261013/build'
$four='build/native-construction/m3-p-names-titles-20261013/supplement-rendering-fields-20261013'
$base='build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination'
$ledgerPath='build/native-construction/m3-final-single-combination-20261013/strategy-gap-ledger.tsv'
$titlePath='build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination/evidence/streams/EN01/title-inherited-delta-use-after.jsonl'
$ce='build/cli-construction/m3-changzun-cross-package-local-20261007-ce/job-01'
$cg='build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-02'
$changA='data/nomenclature/batches/attempts/M3-changzun-20261007-local-final/adjudication.md'
$hashCache=@{};$lineCache=@{}
function Get-LockedHash([string]$p){if(-not $hashCache.ContainsKey($p)){$hashCache[$p]=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash};return $hashCache[$p]}
function Lines([string]$p){if(-not $lineCache.ContainsKey($p)){$lineCache[$p]=@(Get-Content -LiteralPath $p)};return ,$lineCache[$p]}
function CanonicalValue($value,[int]$depth=0,[string]$trail='root'){
  if($depth -gt 20){throw "Unexpected nested object at $trail type=$($value.GetType().FullName)"}
  if($null -eq $value){return $null}
  if($value -is [string]){return [string]::new($value.ToCharArray())}
  if($value -is [System.Collections.IDictionary]){$out=[ordered]@{};foreach($key in @($value.Keys|Sort-Object)){$out[$key]=CanonicalValue $value[$key] ($depth+1) "$trail.$key"};return $out}
  if($value -is [pscustomobject]){$out=[ordered]@{};foreach($key in @($value.PSObject.Properties.Name|Sort-Object)){$out[$key]=CanonicalValue $value.$key ($depth+1) "$trail.$key"};return $out}
  if($value -is [System.Collections.IEnumerable] -and $value -isnot [string]){$out=@();foreach($part in $value){$out+=,(CanonicalValue $part ($depth+1) "$trail[]")};return ,$out}
  return $value
}
function J($x){ConvertTo-Json -InputObject (CanonicalValue $x) -Depth 30 -Compress}
function JsonLines($a){return (@($a|ForEach-Object {J $_}) -join "`n")+"`n"}
function EmitFile([string]$name,[string]$body,[bool]$append=$false){
  $path="$dir/$name";$body=$body.Replace("`r`n","`n").TrimEnd("`n")
  Write-Output '*** Begin Patch'
  if($append){$old=@(Get-Content -LiteralPath $path);Write-Output "*** Update File: ./$path";Write-Output '@@';Write-Output (' '+$old[-1])}
  else{if(Test-Path -LiteralPath $path){throw "Refusing overwrite $path"};Write-Output "*** Add File: ./$path"}
  foreach($line in $body.Split("`n")){Write-Output ('+'+$line)}
  Write-Output '*** End Patch'
}
if((Get-LockedHash $ledgerPath) -ne 'F8F2DCE5D680020262DBC2F2C8410ED5142D72F49561091CD95B87A40966F323'){throw 'ledger drift'}
if((Get-LockedHash "$prior/output-locks.json") -ne '606AA7A72933B6BC9D79E1945C19815A51D74636868A08B660210CE3118157EC'){throw 'prior lock drift'}
if((Get-LockedHash "$four/output-locks.json") -ne 'DDE7A201BC125C6B48E7C6B4590B98A8F92FF3ABFB394EDB5F5AE2798BE8220E'){throw 'four-head lock drift'}
if((Get-LockedHash "$base/output-locks.json") -ne 'A51D3C849C3670B37E3AB725FCA1532E5BE13B086E76AB5B9D0E74FCB2182911'){throw 'base lock drift'}
if((Get-LockedHash $titlePath) -ne '7860B14B91F75CBC64FC453E56C0285F77D442FACF0120924B8FE37768A11E7C'){throw 'title after drift'}
foreach($lock in @(@("$ce/precise-delta.json",'1F989848F032DB29EC8945D60E1B37FA717F776C37AC96C548C77C43ABF25F28'),@("$ce/use-bindings.json",'722187F9BA98C701859D2E3EDFDE09583AC803DD68C37726C9275865B745D6B0'),@("$cg/delta-review.json",'329E83457788A4564A5BA544F80C9D399949606A43D7829CF22D6D0B63C12D09'),@("$cg/use-review.json",'CAC6FF89B91199360E59246CE29F457458B50CB2AAADE81D6E8F07E1D6B9CED4'),@($changA,'D7F34034AB8CEBEAC653E0BB034F2320BF7BD5981C8700760210F8B923BDE1A5'))){if((Get-LockedHash $lock[0]) -ne $lock[1]){throw "Changzun effective lock drift $($lock[0])"}}
$ceDelta=Get-Content -LiteralPath "$ce/precise-delta.json" -Raw|ConvertFrom-Json
$allLedger=@(Import-Csv -LiteralPath $ledgerPath -Delimiter "`t")
$gap=@($allLedger|Where-Object P_scope -EQ 'names-titles'|Sort-Object item_id)
$choice=@{};$choiceFiles=@(Get-ChildItem -LiteralPath $dir -Filter 'choices-*.json'|Sort-Object Name)
$enums=@('pinyin','established-term','semantic-calque','descriptive-compound','hybrid','literary-neologism')
foreach($file in $choiceFiles){$v=Get-Content -LiteralPath $file.FullName -Raw|ConvertFrom-Json;for($g=0;$g -lt $v.groups.Count;$g++){foreach($short in $v.groups[$g].items){$id="NOM-$short";if($choice.ContainsKey($id)){throw "duplicate choice $id"};if($v.groups[$g].strategy -notin $enums){throw "invalid enum $id"};$choice[$id]=[ordered]@{strategy=$v.groups[$g].strategy;family=$v.groups[$g].family;reason=$v.groups[$g].reason;path="$dir/$($file.Name)";pointer="/groups/$g";package=$v.package}}}}
if($gap.Count -ne 672 -or $choice.Count -ne 672 -or @(Compare-Object @($gap.item_id) @($choice.Keys)).Count){throw 'scope mismatch'}
$own=@{};Get-Content -LiteralPath "$prior/selection-constructions.jsonl"|ForEach-Object {$v=$_|ConvertFrom-Json;$own[$v.item_id]=$v}
$fourRows=@{};Get-Content -LiteralPath "$four/rendering-fields.jsonl"|ForEach-Object {$v=$_|ConvertFrom-Json;$fourRows[$v.item_id]=$v}
$heads=Get-Content -LiteralPath "$dir/head-confirmations.json" -Raw|ConvertFrom-Json
$titleOps=@{};Get-Content -LiteralPath $titlePath|ForEach-Object {$v=$_|ConvertFrom-Json;if($v.category -eq 'operations'){$titleOps[[int]$v.index]=$v}}
$titleFor=@{};foreach($v in $heads.inherited_title_after){$titleFor[$v.item_id]=$v;$op=$titleOps[[int]$v.operation];$opHead=$op.P_record.new.Split('|')[2];if($v.item_id -ne 'NOM-001386' -and $opHead -cne $v.english_form){throw "title head mismatch $($v.item_id)"}}
$local=@{};foreach($v in $heads.local){$local[$v.item_id]=$v}
$selected=@{};Import-Csv -LiteralPath "$base/nomenclature/english-main-selections.tsv" -Delimiter "`t"|ForEach-Object {$selected[$_.item_id]=$_}
$rend=@{};Import-Csv -LiteralPath "$base/nomenclature/rendering-candidates.tsv" -Delimiter "`t"|ForEach-Object {$rend[$_.rendering_id]=$_}
$names=@(Import-Csv -LiteralPath 'data/nomenclature/name-analysis.tsv' -Delimiter "`t")
$overlay=@{};Get-Content -LiteralPath "$base/materialization/m3-name-proposal-overlay.jsonl"|ForEach-Object {$v=$_|ConvertFrom-Json;$overlay[$v.name_analysis_id]=$v}
$rows=@();$nameDeltas=@();$carriers=@()
foreach($r in $gap){
  $id=$r.item_id;$c=$choice[$id];if($c.package -ne $r.package){throw "package mismatch $id"}
  if((Get-LockedHash $r.effective_A_path) -ne $r.effective_A_sha256){throw "A drift $id"}
  if($r.selection_locator -match '^(.*):(\d+)$'){if((Get-LockedHash $Matches[1]) -ne $r.selection_source_sha256){throw "selection source drift $id"}}
  $loc=if($r.locked_P_C_basis_locators -match 'P_locator=([^|]+)'){$Matches[1].Trim()}else{$r.selection_locator}
  if($id -eq 'NOM-002626'){$loc='data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md:249'}
  if($loc -notmatch '^(.*):(\d+)$'){throw "P line absent $id"};$p=$Matches[1];$ln=[int]$Matches[2];$pl=(Lines $p)[$ln-1]
  $english=$r.current_english;$extra=@()
  if($own.ContainsKey($id)){$english=$own[$id].after.english_main;$extra+=@{path="$prior/selection-constructions.jsonl";selector="item_id=$id";sha256=(Get-LockedHash "$prior/selection-constructions.jsonl")}}
  if($titleFor.ContainsKey($id)){$t=$titleFor[$id];$english=$t.english_form;$extra+=@{path=$titlePath;selector="category=operations,index=$($t.operation)";sha256=(Get-LockedHash $titlePath);A_record=$titleOps[[int]$t.operation].A_record}}
  if($local.ContainsKey($id)){$english=$local[$id].english_form;$extra+=@{path="$dir/head-confirmations.json";selector="local/item_id=$id";sha256=(Get-LockedHash "$dir/head-confirmations.json")}}
  if($id -in @('NOM-000831','NOM-003166','NOM-003034')){foreach($pce in @("$ce/producer.md","$ce/precise-delta.json","$ce/use-bindings.json","$cg/counter-review.md","$cg/delta-review.json","$cg/use-review.json",$changA)){$extra+=@{path=$pce;sha256=(Get-LockedHash $pce);scope='exact already-adjudicated Changzun root and dependent uses; not new P naming'}}}
  $rid=$r.selected_REND;if($id -eq 'NOM-002732'){$rid='REND-006384'}
  $beforeRendEnglish=$null;$beforeStrategy=$null
  if($rid){if(-not $rend.ContainsKey($rid) -or $rend[$rid].item_id -ne $id){throw "wrong rendering $id"};$beforeRendEnglish=$rend[$rid].english_form;$beforeStrategy=$rend[$rid].strategy;if($beforeStrategy){throw "unexpected nonblank strategy $id"}}
  if($fourRows.ContainsKey($id)){if($fourRows[$id].english_form -cne $english -or $fourRows[$id].strategy -ne $c.strategy){throw "four-head mismatch $id"};$extra+=@{path="$four/rendering-fields.jsonl";selector="item_id=$id";sha256=(Get-LockedHash "$four/rendering-fields.jsonl")}}
  $typed=$r.exact_strategy_candidate
  $typedDisposition=if(-not $typed){'P adopts route from effective literary reasons; no typed candidate supplied'}elseif($typed -eq $c.strategy){'same value applicable to current adopted head; P confirms with literary reasons'}else{'older typed value not applicable to current adopted head; retain old NAME history unchanged'}
  $nlist=@($names|Where-Object {$_.item_id -eq $id -and $_.status -ne 'superseded'})
  $rows+= [ordered]@{item_id=$id;rendering_id=$rid;producer_task_id=$taskId;package=$r.package;english_form=$english;before=@{english_main=$r.current_english;rendering_english_form=$beforeRendEnglish;strategy=$beforeStrategy};after=@{english_form=$english;strategy=$c.strategy};strategy=$c.strategy;decision_family=$c.family;design_reason=$c.reason;choice_locator="$($c.path)#$($c.pointer)";choice_sha256=(Get-LockedHash $c.path);effective_P_locator=$loc;effective_P_file_sha256=(Get-LockedHash $p);inherited_A=@{path=$r.effective_A_path;sha256=$r.effective_A_sha256};source_selection=@{locator=$r.selection_locator;sha256=$r.selection_source_sha256};effective_successors=$extra;typed_candidate=@{value=$typed;source=$r.candidate_value_source;disposition=$typedDisposition};NAME_requirement=@{recommended_strategy=$c.strategy;existing_current_NAME_ids=@($nlist.name_analysis_id);rule='Apply only English recommended_strategy to corresponding current/proposed NAME for this item; do not rewrite superseded NAME, Chinese structure, notes, pinyin, status or receipt. New IDs left to sole outlet.'};status='P-supplement; not final-package confirmation, C/A, or acceptance'}
  foreach($n in $nlist){$ov=if($overlay.ContainsKey($n.name_analysis_id)){$overlay[$n.name_analysis_id].recommended_strategy}else{$null};if($n.recommended_strategy -ne $c.strategy -or ($null -ne $ov -and $ov -ne $c.strategy)){$nameDeltas += [ordered]@{item_id=$id;name_analysis_id=$n.name_analysis_id;producer_task_id=$taskId;field='recommended_strategy';before=$n.recommended_strategy;overlay_before=$ov;after=$c.strategy;english_form=$english;basis="strategy-confirmations.jsonl#item_id=$id";preserve='All Chinese analysis, pinyin, notes, status and receipt fields unchanged; superseded historical NAME excluded.'}}}
  if($english -cne $r.current_english -or $local.ContainsKey($id) -or $titleFor.ContainsKey($id) -or $fourRows.ContainsKey($id)){
    $selBefore=if($selected.ContainsKey($id)){$selected[$id]}else{$null}
    $condition=if($local.ContainsKey($id)){$local[$id].conditional_forms}elseif($own.ContainsKey($id)){$own[$id].conditional_forms}else{@()}
    $pAfter=if($titleFor.ContainsKey($id)){$titleOps[[int]$titleFor[$id].operation].P_record.new}else{$pl}
    $preserved=$pAfter
    if($own.ContainsKey($id) -and -not $titleFor.ContainsKey($id)){$preserved=J $own[$id]}
    if($id -eq 'NOM-001386'){$preserved=$pAfter.Replace('Dao-Demon Sect','Daomo School')}
    if($id -eq 'NOM-000831'){$preserved=$ceDelta.operations[0].new}
    if($id -eq 'NOM-003166'){$preserved=$pAfter+' CE/CG后继局部A继续保deputy head of the Changzun Council；1536/1537副会另按本地a deputy head、不合人不排继任。'}
    if($id -eq 'NOM-003044'){$preserved=$pAfter.Replace('Ninth Elder of the Luosheng Council','Ninth Elder of the Luosheng Assembly')}
    if($id -eq 'NOM-003034'){$preserved=$pAfter+' CE/CG后继局部A的九个完整机构跨度及1517P20分身定位优先；97其它大司span及19裸云落不添机构。'}
    if($id -eq 'NOM-001897'){$preserved=$pAfter+' 本行Five Phases取舍保旧P/A历史；本次新P现行提案与理由以head-confirmations.json中NOM-001897及five-elements-addendum.md为准。只改具体主选/使用构式，不把备选比较当现行双名。'}
    if($id -eq 'NOM-002765'){$preserved=$pAfter.Replace('chief servant of the Five-Phases Water Sanmo','chief servant of the Five-Element Water Sanmo')+' 此Five-Element构件为本次新P选择，旧Five-Phases有效A保历史；其余AH08角色/披露/命令条件不变。'}
    $kind=if($local.ContainsKey($id)){$local[$id].decision_kind}elseif($fourRows.ContainsKey($id)){'inherit unchanged frozen four-head supplement'}else{'exact inherited D01/BX successor; not a new literary selection'}
    $carriers += [ordered]@{item_id=$id;rendering_id=$rid;owner_id=if($selBefore){$selBefore.standard_owner_id}else{''};producer_task_id=$taskId;decision_kind=$kind;before=@{english_main=$r.current_english;rendering_english_form=$beforeRendEnglish;raw_selected_expression=if($selBefore){$selBefore.raw_selected_expression}else{''};conditional_constructions=if($selBefore){$selBefore.conditional_constructions}else{''};conditional_limit=if($selBefore){$selBefore.conditional_limit}else{''}};after=@{english_main=$english;rendering_english_form=$english;raw_selected_expression=$english;conditional_forms=@($condition);complete_effective_P_line_with_all_limits=$preserved;strategy=$c.strategy};basis=$extra;local_reason=if($local.ContainsKey($id)){$local[$id].reason}else{''};consumer_rule='Change only this item current selection, selected rendering and owning English head/condition consumers. Preserve old locked P/C/A/history. Carry the complete effective P line and all pre-existing conditions; conditional forms are additive explicit routes, not a license to drop other limits. No global string replacement. Blank new rendering ID requires sole-outlet allocation.'}
  }
}
if($Phase -eq 'rows'){EmitFile 'strategy-confirmations.jsonl' (JsonLines @($rows|Select-Object -Skip $Start -First $Count)) ($Start -gt 0);exit}
if($Phase -eq 'names'){EmitFile 'name-strategy-deltas.jsonl' (JsonLines $nameDeltas);exit}
if($Phase -eq 'carriers'){EmitFile 'head-carrier-deltas.jsonl' (JsonLines $carriers);exit}
if($Phase -eq 'refresh'){
  $targetMap=@{rows=@('strategy-confirmations.jsonl',$rows);names=@('name-strategy-deltas.jsonl',$nameDeltas);carriers=@('head-carrier-deltas.jsonl',$carriers)}
  $pair=$targetMap[$Target];$path="$dir/$($pair[0])";$old=@(Get-Content -LiteralPath $path);$new=@((JsonLines $pair[1]).TrimEnd("`n").Split("`n"))
  Write-Output '*** Begin Patch';Write-Output "*** Update File: ./$path"
  $changed=0
  for($i=$Start;$i -lt [Math]::Min($old.Count,$Start+$Count);$i++){if($i -lt $new.Count -and ($old[$i] -cne $new[$i] -or ($i -eq $old.Count-1 -and $new.Count -gt $old.Count))){Write-Output '@@';Write-Output ('-'+$old[$i]);Write-Output ('+'+$new[$i]);if($i -eq $old.Count-1){for($j=$old.Count;$j -lt $new.Count;$j++){Write-Output ('+'+$new[$j])}};$changed++}}
  if($new.Count -lt $old.Count){throw 'refresh requires explicit deletion, not implemented'}
  if(-not $changed){throw 'no changes in requested slice'}
  Write-Output '*** End Patch';exit
}
if($Phase -eq 'locks'){
  $required=@($ledgerPath,'build/native-construction/m3-final-single-combination-20261013/strategy-gap-ledger.freeze.json','build/native-construction/m3-final-single-combination-20261013/current-field-exceptions.tsv',"$prior/output-locks.json","$prior/producer-preparation.md","$prior/selection-constructions.jsonl","$prior/evidence-key-map.json","$prior/scope-inheritance-index.tsv","$four/output-locks.json","$four/rendering-fields.jsonl","$base/output-locks.json","$base/nomenclature/english-main-selections.tsv","$base/nomenclature/rendering-candidates.tsv","$base/materialization/m3-name-proposal-overlay.jsonl",'data/nomenclature/name-analysis.tsv',$titlePath,'data/nomenclature/batches/attempts/M3-organizations-20261007-complete/group-opinions.md','data/nomenclature/batches/attempts/M3-organizations-20261007-complete/use-review-inherited.md')
  foreach($r in $gap){$required+=$r.effective_A_path;if($r.selection_locator -match '^(.*):(\d+)$'){$required+=$Matches[1]}}
  foreach($r in $rows){$required+=$r.effective_P_locator -replace ':\d+$',''}
  $required+=@("$ce/producer.md","$ce/precise-delta.json","$ce/use-bindings.json","$cg/counter-review.md","$cg/delta-review.json","$cg/use-review.json",$changA,'build/manifests/paragraphs.jsonl','data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md','build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/five-elements-proposal-addendum.md','build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02/counter-review.md','build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02/item-review.tsv','data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/interface-dispositions.md')
  $inputs=@($required|Sort-Object -Unique|ForEach-Object {@{path=$_;sha256=(Get-LockedHash $_);bytes=(Get-Item -LiteralPath $_).Length}})
  EmitFile 'input-locks.json' (([ordered]@{producer_task_id=$taskId;read_scope='672 complete relevant P item lines; exact already-read successor chains; scoped organization paragraphs; CE/CG full main dossiers and eight operations, all 212 use meaning/anchor records displayed as 68 exact-equivalence groups; 35 local Chinese paragraphs for two five-elements proposals. Input hashes do not claim whole-file or full-novel rereading.';inputs=$inputs}|ConvertTo-Json -Depth 8)+"`n");exit
}
if($Phase -eq 'verify'){
  $stored=@(Get-Content -LiteralPath "$dir/strategy-confirmations.jsonl"|ForEach-Object {$_|ConvertFrom-Json})
  if($stored.Count -ne 672){throw 'wrong saved row count'}
  if((JsonLines $rows).TrimEnd() -cne ((Get-Content -LiteralPath "$dir/strategy-confirmations.jsonl" -Raw).Replace("`r`n","`n").TrimEnd())){throw 'rows fail reproducibility'}
  foreach($pair in @(@('name-strategy-deltas.jsonl',$nameDeltas),@('head-carrier-deltas.jsonl',$carriers))){if((JsonLines $pair[1]).TrimEnd() -cne ((Get-Content -LiteralPath "$dir/$($pair[0])" -Raw).Replace("`r`n","`n").TrimEnd())){throw "reproducibility $($pair[0])"}}
  foreach($input in (Get-Content -LiteralPath "$dir/input-locks.json" -Raw|ConvertFrom-Json).inputs){if((Get-LockedHash $input.path) -ne $input.sha256){throw "input drift $($input.path)"}}
  $oldChecked=0;foreach($lockPath in @("$prior/output-locks.json","$four/output-locks.json")){foreach($file in (Get-Content -LiteralPath $lockPath -Raw|ConvertFrom-Json).files){if((Get-LockedHash $file.path) -ne $file.sha256){throw "frozen predecessor changed $($file.path)"};$oldChecked++}}
  foreach($r in $stored){if(-not $r.english_form -or $r.english_form -match '[\p{IsCJKUnifiedIdeographs}；/]' -or $r.english_form.Contains(';')){throw "invalid representative head $($r.item_id)"}}
  $ceUses=@(Get-Content -LiteralPath "$ce/use-bindings.json" -Raw|ConvertFrom-Json);$cgUses=(Get-Content -LiteralPath "$cg/use-review.json" -Raw|ConvertFrom-Json).uses
  $cgDelta=(Get-Content -LiteralPath "$cg/delta-review.json" -Raw|ConvertFrom-Json).operations
  if($ceUses.Count -ne 212 -or $cgUses.Count -ne 212 -or $ceDelta.operations.Count -ne 8 -or $cgDelta.Count -ne 8){throw 'CE-CG coverage drift'}
  for($i=0;$i -lt 8;$i++){if($ceDelta.operations[$i].old -cne $cgDelta[$i].old -or $ceDelta.operations[$i].new -cne $cgDelta[$i].new -or (J $ceDelta.operations[$i].change_spans) -cne (J $cgDelta[$i].change_spans)){throw "CE-CG operation mismatch $i"}}
  for($i=0;$i -lt 212;$i++){if($ceUses[$i].old -cne $cgUses[$i].producer_old -or $ceUses[$i].new -cne $cgUses[$i].producer_new -or $ceUses[$i].anchor -ne $cgUses[$i].anchor -or $ceUses[$i].limit -cne $cgUses[$i].inherited_limit_to_retain){throw "CE-CG use mismatch $i"}}
  $localParagraphs=@{};Get-Content -LiteralPath "$dir/local-chinese-reading.jsonl"|ForEach-Object{$v=$_|ConvertFrom-Json;$localParagraphs[$v.paragraph_id]=$v}
  $localUses=@(Get-Content -LiteralPath "$dir/actual-use-deltas.jsonl"|ForEach-Object{$_|ConvertFrom-Json})
  if($localParagraphs.Count -ne 35 -or $localUses.Count -ne 7){throw 'local reading/use count'}
  foreach($u in $localUses){$p=$localParagraphs[$u.anchor];if(-not $u.source_sha256 -or $u.source_sha256 -ne $p.critical_sha256 -or $p.zh_critical.Substring($u.span_0_based[0],$u.span_0_based[1]-$u.span_0_based[0]) -cne $u.surface){throw "local use anchor mismatch $($u.anchor)"}}
  [ordered]@{strategy_rows=$stored.Count;by_package=@($stored|Group-Object package|Select-Object Name,Count);by_strategy=@($stored|Group-Object strategy|Select-Object Name,Count);NAME_deltas=$nameDeltas.Count;carrier_records=$carriers.Count;carrier_heads_changed=@($carriers|Where-Object {$_.before.english_main -cne $_.after.english_main}).Count;four_head_inheritance=4;new_IDs_assigned=0;duplicate_items=0;missing_choices=0;typed_candidates_overridden=@($rows|Where-Object {$_.typed_candidate.value -and $_.typed_candidate.value -ne $_.strategy}).Count;unchanged_predecessor_files=$oldChecked;CE_CG_operations=8;CE_CG_use_meaning_bindings=212;local_Chinese_paragraphs=35;five_elements_use_deltas=7;scope_reproducible=$true;not_literary_acceptance=$true}|ConvertTo-Json -Depth 6
}
