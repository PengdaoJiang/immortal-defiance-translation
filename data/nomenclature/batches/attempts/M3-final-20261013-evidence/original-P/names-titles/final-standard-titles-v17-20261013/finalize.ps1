param([string]$Package='TITLES',[int]$Start=0,[int]$Count=8,[ValidateSet('emit','verify','locks')][string]$Phase='emit')
$ErrorActionPreference='Stop'
$root='build/native-construction/m3-p-names-titles-20261013'
$dir="$root/final-standard-$($Package.ToLower())-v17-20261013"
$batch="M3-N2N4-20261011-$Package"
$source="build/native-construction/m3-final-combination-astra-20261013/standard-packages-titles-formations-v17/installation-root/data/nomenclature/batches/attempts/$batch.final-20261013.producer.json"
$p=Get-Content -LiteralPath $source -Raw|ConvertFrom-Json
$out="$dir/$batch.final-20261013.producer.json"
function J($v){ConvertTo-Json -InputObject $v -Depth 70 -Compress}
function Hash($path){(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash}
if((Hash $source) -cne '1BCDFE9E8EFF650CA0F3DED764712AD20A808F378CE83573E8F52B12FCA412DE'){throw 'exact v17 producer drift'}
$p.candidate_state='final exact original-P production completed; awaiting independent C/A; not accepted or installed'
$p.mechanical_preparation.final_producer_confirmed=$true
$p|Add-Member -NotePropertyName producer_task_id -NotePropertyValue '/root/m3_p_names_titles'
$p|Add-Member -NotePropertyName role -NotePropertyValue 'producer'
$p|Add-Member -NotePropertyName status -NotePropertyValue 'completed'
$p|Add-Member -NotePropertyName context_policy -NotePropertyValue 'full-context'
$p|Add-Member -NotePropertyName producer_confirmation -NotePropertyValue ([ordered]@{task_id='/root/m3_p_names_titles';date='2026-10-13';exact_mechanical_input_path=$source;exact_mechanical_input_sha256=(Hash $source);decision='I confirm this exact complete package as its actual literary producer, with the locked reasoning, actual-use conditions and effective inherited P/C/A retained. This does not confer independent review or acceptance.';confirmation_formal_target_path="data/nomenclature/batches/attempts/$batch.final-20261013/P-final-confirmation.md";confirmation_sha256=(Hash "$dir/producer-confirmation.md");no_literary_payload_changed_in_this_signature=$true;historical_authors_remain_distinct=$true})
$p.attachments+= [pscustomobject]@{formal_target_path="data/nomenclature/batches/attempts/$batch.final-20261013/P-final-confirmation.md";candidate_local_path="$dir/producer-confirmation.md";sha256=(Hash "$dir/producer-confirmation.md");bytes=(Get-Item -LiteralPath "$dir/producer-confirmation.md").Length}
if($Phase -eq 'emit'){
 '*** Begin Patch'
 if($Start -eq 0){if(Test-Path -LiteralPath $out){throw 'output exists'};"*** Add File: ./$out";'+'+'{';foreach($prop in $p.PSObject.Properties){if($prop.Name -ne 'item_records'){'+'+(J $prop.Name)+':'+(J $prop.Value)+','}};'+'+'"item_records":['}else{"*** Update File: ./$out";'@@';' '+(Get-Content -LiteralPath $out|Select-Object -Last 1)}
 $end=[Math]::Min($Start+$Count,$p.item_records.Count);for($i=$Start;$i -lt $end;$i++){'+'+(J $p.item_records[$i])+$(if($i -lt $p.item_records.Count-1){','}else{''})};if($end -eq $p.item_records.Count){'+'+']';'+'+'}'};'*** End Patch';exit
}
if($Phase -eq 'verify'){$saved=Get-Content -LiteralPath $out -Raw|ConvertFrom-Json;if((J $saved.item_records) -cne (J $p.item_records)){throw 'literary item mutation'};foreach($prop in $p.PSObject.Properties){if((J $saved.($prop.Name)) -cne (J $prop.Value)){throw "final representation differs $($prop.Name)"}};[ordered]@{producer_task_id='/root/m3_p_names_titles';batch_id=$batch;subject_sha256=$saved.subject_sha256;input_manifest_sha256=$saved.input_manifest_sha256;output_sha256=(Hash $out);item_records_identical=$true;only_confirmation_metadata_changed=$true;source_producer_unmodified=$true;members=$saved.item_records.Count;formal_writes=0;receipts_written=0;status='P completed, awaiting independent C/A'}|ConvertTo-Json -Depth 5;exit}
if($Phase -eq 'locks'){$files=@(Get-ChildItem -LiteralPath $dir -File|Where-Object Name -NE 'output-locks.json'|Sort-Object Name|ForEach-Object{[ordered]@{path="$dir/$($_.Name)";sha256=(Hash $_.FullName);bytes=$_.Length}});[ordered]@{producer_task_id='/root/m3_p_names_titles';status='locked final original P; not accepted';batch_id=$batch;files=$files}|ConvertTo-Json -Depth 7}
