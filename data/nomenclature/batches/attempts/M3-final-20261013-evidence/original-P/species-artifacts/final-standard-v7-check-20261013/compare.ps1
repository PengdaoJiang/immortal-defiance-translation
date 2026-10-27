param([string]$Package='0079')
$ErrorActionPreference='Stop'
$v7='build/native-construction/m3-final-combination-astra-20261013/standard-packages-representations-v7'
$attempt='installation-root/data/nomenclature/batches/attempts'
$oldRoot=if($Package -eq '0079'){'build/native-construction/m3-final-combination-astra-20261013/standard-packages-species-repair-v4'}else{'build/native-construction/m3-final-combination-astra-20261013/standard-packages-culture-species-v2'}
$stem="M3-N2N4-20261011-$Package.final-20261013"
$newP=Get-Content -LiteralPath "$v7/$attempt/$stem.producer.json" -Raw|ConvertFrom-Json
$oldP=Get-Content -LiteralPath "$oldRoot/$attempt/$stem.producer.json" -Raw|ConvertFrom-Json
$oldItems=@{}; foreach($row in $oldP.item_records){$oldItems[$row.item_id]=$row}
$itemDiffs=@()
foreach($row in $newP.item_records){
  $old=$oldItems[$row.item_id]
  $fields=@($row.PSObject.Properties.Name)+@($old.PSObject.Properties.Name)|Select-Object -Unique
  foreach($field in $fields){
    if(($row.$field|ConvertTo-Json -Depth 90 -Compress)-cne($old.$field|ConvertTo-Json -Depth 90 -Compress)){
      $itemDiffs += [pscustomobject]@{item=$row.item_id;field=$field;before=$old.$field;after=$row.$field}
    }
  }
}
$oldLines=[IO.File]::ReadAllLines((Join-Path (Get-Location) "$oldRoot/$attempt/$stem/actual-use-current.jsonl"))
$newLines=[IO.File]::ReadAllLines((Join-Path (Get-Location) "$v7/$attempt/$stem/actual-use-current.jsonl"))
$changes=@();$extra=@();$count=[Math]::Min($oldLines.Length,$newLines.Length)
for($n=0;$n -lt $count;$n++){
  $a=$oldLines[$n]|ConvertFrom-Json;$b=$newLines[$n]|ConvertFrom-Json
  if(($a|ConvertTo-Json -Depth 90 -Compress)-cne($b|ConvertTo-Json -Depth 90 -Compress)){
    foreach($field in (@($a.PSObject.Properties.Name)+@($b.PSObject.Properties.Name)|Select-Object -Unique)){
      if(($a.$field|ConvertTo-Json -Depth 90 -Compress)-cne($b.$field|ConvertTo-Json -Depth 90 -Compress)){
        $changes += [pscustomobject]@{line=$n+1;key=$b.association.source_key_sha256;field=$field;before=$a.$field;after=$b.$field}
      }
    }
  }
}
$compactItems=@()
foreach($d in $itemDiffs){
 if($d.field -eq 'actual_uses'){
  foreach($f in (@($d.before.PSObject.Properties.Name)+@($d.after.PSObject.Properties.Name)|Select-Object -Unique)){
   if(($d.before.$f|ConvertTo-Json -Depth 90 -Compress)-cne($d.after.$f|ConvertTo-Json -Depth 90 -Compress)){
    $compactItems += [pscustomobject]@{item=$d.item;field="actual_uses/$f";before=$d.before.$f;after=$d.after.$f}
   }
  }
 }else{$compactItems+=$d}
}
$compactUses=@()
foreach($d in $changes){
 if($d.field -eq 'association'){
  foreach($f in (@($d.before.PSObject.Properties.Name)+@($d.after.PSObject.Properties.Name)|Select-Object -Unique)){
   if(($d.before.$f|ConvertTo-Json -Depth 90 -Compress)-cne($d.after.$f|ConvertTo-Json -Depth 90 -Compress)){
    $compactUses += [pscustomobject]@{line=$d.line;key=$d.key;field="association/$f";before=$d.before.$f;after=$d.after.$f}
   }
  }
 }else{$compactUses+=$d}
}
$lock=Get-Content -LiteralPath "$v7/M3-N2N4-20261011-$Package.output-locks.json" -Raw|ConvertFrom-Json
$lockErrors=@()
foreach($f in $lock.files){if((Get-FileHash -LiteralPath $f.path).Hash -ne $f.sha256 -or (Get-Item -LiteralPath $f.path).Length -ne $f.bytes){$lockErrors += $f.path}}
[pscustomobject]@{
 package=$Package;item_count=$newP.item_records.Count;subject_unchanged=($newP.subject_sha256-ceq$oldP.subject_sha256);manifest_unchanged=($newP.input_manifest_sha256-ceq$oldP.input_manifest_sha256)
 item_diff_groups=@($compactItems|Group-Object field|Select-Object Count,Name)
 item_diff_samples=@($compactItems|Group-Object field|ForEach-Object {$_.Group[0]})
 old_current_records=$oldLines.Length;new_current_records=$newLines.Length
 use_diff_groups=@($compactUses|Group-Object field|Select-Object Count,Name)
 use_diff_samples=@($compactUses|Group-Object field|ForEach-Object {$_.Group[0]})
 locked_files=$lock.files.Count;lock_errors=$lockErrors
}|ConvertTo-Json -Depth 95
