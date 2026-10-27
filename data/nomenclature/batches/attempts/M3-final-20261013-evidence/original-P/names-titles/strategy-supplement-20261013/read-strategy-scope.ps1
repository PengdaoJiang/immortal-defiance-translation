param([string]$Package='persons',[int]$Start=0,[int]$Count=35)
$ErrorActionPreference='Stop'
$ledger=Import-Csv -Delimiter "`t" -LiteralPath 'build/native-construction/m3-final-single-combination-20261013/strategy-gap-ledger.tsv' | Where-Object P_scope -EQ 'names-titles'
$own=@{};Get-Content -LiteralPath 'build/native-construction/m3-p-names-titles-20261013/build/selection-constructions.jsonl' | ForEach-Object { $x=$_|ConvertFrom-Json;$own[$x.item_id]=$x.after.english_main }
$m2=@{};Import-Csv -Delimiter "`t" -LiteralPath 'data/nomenclature/items.tsv' | ForEach-Object {$m2[$_.item_id]=$_}
$cache=@{}
$after=@{};Get-Content -LiteralPath 'build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination/evidence/streams/EN01/title-inherited-delta-use-after.jsonl' | ForEach-Object {$v=$_|ConvertFrom-Json;if($v.category -eq 'operations' -and $v.P_record.new -match '^\|(NOM-\d+) [^|]+\|'){$after[$Matches[1]]=$v}}
$rows=@($ledger | Where-Object package -EQ $Package | Sort-Object item_id | Select-Object -Skip $Start -First $Count)
foreach($r in $rows){
  $en=if($own.ContainsKey($r.item_id)){$own[$r.item_id]}elseif($r.supplement_english_form){$r.supplement_english_form}else{$r.current_english}
  $loc=if($r.locked_P_C_basis_locators -match 'P_locator=([^|]+)'){$Matches[1].Trim()}else{$r.selection_locator}
  if($loc -match '^(.*):(\d+)$'){
    $p=$Matches[1];$n=[int]$Matches[2]
    if(-not $cache.ContainsKey($p)){$cache[$p]=@(Get-Content -LiteralPath $p)}
    $text=$cache[$p][$n-1]
  }else{$text='[No direct line; inspect separately]'}
  Write-Output ("$($r.item_id)|$($m2[$r.item_id].zh_form)|$en|typed=$($r.exact_strategy_candidate)|$($r.candidate_value_source)")
  Write-Output ("P@$loc $text")
  if($after.ContainsKey($r.item_id)){Write-Output ("Effective-title-after operations/$($after[$r.item_id].index): $($after[$r.item_id].P_record.new)")}
}
