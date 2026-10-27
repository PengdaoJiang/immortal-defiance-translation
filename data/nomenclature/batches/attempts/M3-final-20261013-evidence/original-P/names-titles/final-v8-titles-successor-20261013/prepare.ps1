param([ValidateSet('fields','inputs','verify','locks')][string]$Phase='fields')
$ErrorActionPreference='Stop'
$dir='build/native-construction/m3-p-names-titles-20261013/final-v8-titles-successor-20261013'
$own='build/native-construction/m3-p-names-titles-20261013'
$base='build/native-construction/m3-final-combination-astra-20261013/standard-packages-names-places-v8'
$source="$base/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json"
$clarification="$own/carrier-source-confirmation-20261013/exact-scope-clarifications.jsonl"
function Hash($path){(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash}
function J($v){ConvertTo-Json -InputObject $v -Depth 40 -Compress}
function Canonical($v){
 if($null -eq $v){return $null}
 if($v -is [System.Collections.IDictionary]){$o=[ordered]@{};foreach($k in @($v.Keys|Sort-Object)){$o[$k]=Canonical $v[$k]};return $o}
 if($v -is [pscustomobject]){$o=[ordered]@{};foreach($k in @($v.PSObject.Properties.Name|Sort-Object)){$o[$k]=Canonical $v.($k)};return $o}
 if($v -is [array]){return ,@($v|ForEach-Object{Canonical $_})}
 return $v
}
if((Hash $source) -ne '65A46F1E56B2E2EBBD0548C70763D764F23CC561604C9AB6181FC4F503C646DD'){throw 'v8 TITLES source drift'}
if((Hash $clarification) -ne '3077958B677118D78E88B565E404A4A8D3355E159709E9C37E26AAE4A428D4F9'){throw 'locked P clarification drift'}
$p=Get-Content -LiteralPath $source -Raw|ConvertFrom-Json
$x=($p.item_records|Where-Object item_id -EQ 'NOM-002765').exact_current_projection
$c=Get-Content -LiteralPath $clarification|ForEach-Object{$_|ConvertFrom-Json}|Where-Object item_id -EQ 'NOM-002765'
if($x.selection.conditional_limit -cne $c.after){throw 'current selection does not carry locked P clarification'}
$old='主人组件Five-Phases Water Sanmo作为'
$new='主人组件Five-Element Water Sanmo作为'
$records=@()
$targets=@(
 [ordered]@{table='nomenclature/rendering-candidates.tsv';row_key=@{rendering_id='REND-006415'};row=($x.rendering_candidates|Where-Object rendering_id -EQ 'REND-006415');field='derivatives';matches=2},
 [ordered]@{table='termbase/terms.tsv';row_key=@{term_id='TERM-1796'};row=($x.promotion.owner_rows|Where-Object term_id -EQ 'TERM-1796');field='definition_or_scope';matches=1}
)
foreach($t in $targets){
 $before=$t.row.($t.field)
 if(([regex]::Matches($before,[regex]::Escape($old))).Count -ne $t.matches){throw 'exact target phrase count mismatch'}
 $after=$before.Replace($old,$new)
 $records+=[ordered]@{producer_task_id='/root/m3_p_names_titles';item_id='NOM-002765';table=$t.table;row_key=$t.row_key;field=$t.field;before=$before;after=$after;exact_current_phrase_occurrences=$t.matches;decision_kind='propagate this same P already-locked new Five-Element proposal to active nested carriers; not an old-A rename or new independent review';basis=@{path=$clarification;sha256=(Hash $clarification);selector='item_id=NOM-002765';original_literary_rationale_path="$own/strategy-supplement-20261013/five-elements-addendum.md";original_literary_rationale_sha256=(Hash "$own/strategy-supplement-20261013/five-elements-addendum.md")};current_before_source=@{path=$source;sha256=(Hash $source)};preserve='Complete existing conditions, Sanmo limitation, Minghai self-introduction, Lord Devil-Servant and ordinary devil-servant, later bottle-world disclosure, and explicit old Five-Phases A history stay byte-identical outside this exact phrase. All raw historical P/C/A files remain untouched.';status='exact successor for sole combination outlet; not final materialized P, C/A, or acceptance'}
}
if($Phase -eq 'fields'){foreach($r in $records){J $r};exit}
if($Phase -eq 'inputs'){
 $paths=@($source,$clarification,"$base/output-locks.json","$base/M3-N2N4-20261011-TITLES.output-locks.json",'build/native-construction/m3-final-combination-astra-20261013/handoff-names-places-v8-20261013.json',"$own/strategy-supplement-20261013/output-locks.json","$own/strategy-supplement-20261013/five-elements-addendum.md","$own/strategy-supplement-20261013/actual-use-deltas.jsonl","$own/strategy-supplement-20261013/head-carrier-deltas.jsonl","$own/carrier-source-confirmation-20261013/output-locks.json",'data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/adjudication.md','data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/item-adjudication.tsv','build/native-construction/m3-final-combination-astra-20261013/evidence-archive-v7/installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/archive-index-v6.json')
 $attachments="$base/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013"
 $paths+=@(Get-ChildItem -LiteralPath $attachments -File|ForEach-Object{"$attachments/$($_.Name)"})
 [ordered]@{producer_task_id='/root/m3_p_names_titles';scope='Exact v8 TITLES NOM-002765 two-field propagation and bounded prior review; no full-book research';files=@($paths|Select-Object -Unique|ForEach-Object{[ordered]@{path=$_;sha256=(Hash $_);bytes=(Get-Item -LiteralPath $_).Length}})}|ConvertTo-Json -Depth 8;exit
}
if($Phase -eq 'verify'){
 $saved=@(Get-Content -LiteralPath "$dir/exact-field-deltas.jsonl"|ForEach-Object{$_|ConvertFrom-Json})
 if($saved.Count -ne 2){throw 'saved operation count'}
 for($i=0;$i -lt 2;$i++){if((J (Canonical $saved[$i])) -cne (J (Canonical $records[$i]))){throw 'saved operation mismatch'}}
 $d=$saved[0].after|ConvertFrom-Json
 if($d.conditional_limit -cne $c.after -or $d.complete_effective_P_line_with_all_limits -cne $c.after){throw 'nested after is not exact locked current P line'}
 if((J $d.conditional_forms) -cne (J (($saved[0].before|ConvertFrom-Json).conditional_forms))){throw 'conditional forms changed'}
 [ordered]@{producer_task_id='/root/m3_p_names_titles';operations=2;exact_before_matches=2;exact_phrase_substitutions=3;nested_complete_condition_after_matches=2;current_selection_already_matches=$true;conditional_forms_unchanged=$true;old_A_history_unchanged=$true;outside_exact_phrase_unchanged=$true;final_P_signed=$false;scope='Deterministic verification of the exact P decision; not independent literary review'}|ConvertTo-Json -Depth 8;exit
}
if($Phase -eq 'locks'){
 [ordered]@{producer_task_id='/root/m3_p_names_titles';status='locked exact TITLES v8 successor only; await exact materialized version for final P';files=@(Get-ChildItem -LiteralPath $dir -File|Where-Object Name -NE 'output-locks.json'|Sort-Object Name|ForEach-Object{[ordered]@{path="$dir/$($_.Name)";sha256=(Hash $_.FullName);bytes=$_.Length}})}|ConvertTo-Json -Depth 8
}
