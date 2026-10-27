$ErrorActionPreference='Stop'
$dir='build/native-construction/m3-p-species-artifacts-20261013/abilities-adjudication-rework-20261013/'
$pPath='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013.producer.json'
$p=Get-Content -LiteralPath $pPath -Raw|ConvertFrom-Json
$beforeById=@{};foreach($r in $p.item_records){$beforeById[$r.item_id]=($r|ConvertTo-Json -Depth 95 -Compress)}
$ownerOps=@(Get-Content -LiteralPath ($dir+'owner-field-delta.jsonl')|Where-Object{$_}|ForEach-Object{$_|ConvertFrom-Json})
$bindingOps=@(Get-Content -LiteralPath ($dir+'producer-binding-delta.jsonl')|Where-Object{$_}|ForEach-Object{$_|ConvertFrom-Json})
$carriers=@(Get-Content -LiteralPath ($dir+'conditional-carrier-additions.jsonl')|Where-Object{$_}|ForEach-Object{$_|ConvertFrom-Json})
$uses=@(Get-Content -LiteralPath ($dir+'current-use-additions.jsonl')|Where-Object{$_}|ForEach-Object{$_|ConvertFrom-Json})
$inherit=Get-Content -LiteralPath ($dir+'unchanged-168-inheritance.json') -Raw|ConvertFrom-Json
$a=Get-Content -LiteralPath $inherit.effective_A_path -Raw|ConvertFrom-Json
$errors=@();$history=@();$oldUseMatches=@();$refs=@()
foreach($op in $ownerOps){
 $r=@($p.item_records|Where-Object{$_.item_id-eq$op.item_id})[0]
 $owner=@($r.exact_current_projection.promotion.owner_rows|Where-Object{$_.term_id-eq$op.owner_key.term_id})[0]
 if($owner.($op.field)-cne$op.before){$errors+='owner before '+$op.item_id+'/'+$op.field}
 $owner.($op.field)=$op.after
 $refs += $op.evidence_refs
}
foreach($op in $bindingOps){
 $r=@($p.item_records|Where-Object{$_.item_id-eq$op.item_id})[0]
 $old=if($op.json_pointer.EndsWith('/n3_rendering_design')){$r.n3_rendering_design}else{$r.actual_uses.conditional_carrier}
 if(($old|ConvertTo-Json -Depth 90 -Compress)-cne($op.before|ConvertTo-Json -Depth 90 -Compress)){$errors+='binding before '+$op.json_pointer}
 if($op.json_pointer.EndsWith('/n3_rendering_design')){$r.n3_rendering_design=$op.after}else{$r.actual_uses.conditional_carrier=$op.after}
}
foreach($keep in $inherit.items){
 $r=@($p.item_records|Where-Object{$_.item_id-eq$keep.item_id})[0]
 $ar=@($a.item_adjudications|Where-Object{$_.item_id-eq$keep.item_id})[0]
 if($beforeById[$keep.item_id]-cne($r|ConvertTo-Json -Depth 95 -Compress)){$errors+='changed inherited item '+$keep.item_id}
 if($ar.disposition-ne'accepted' -or $ar.item_subject_sha256-ne$keep.item_subject_sha256 -or $ar.selected_rendering_id-ne$keep.selected_rendering_id){$errors+='A inheritance mismatch '+$keep.item_id}
}
foreach($target in $inherit.reworked_items){
 $r=@($p.item_records|Where-Object{$_.item_id-eq$target.item_id})[0]
 if(($target.M2_item_preserve_exactly|ConvertTo-Json -Depth 90 -Compress)-cne($r.exact_current_projection.item|ConvertTo-Json -Depth 90 -Compress)){$errors+='M2 item changed '+$target.item_id}
 if($r.m2_item_subject_sha256-ne$target.m2_item_subject_sha256 -or $r.selected_rendering_id-ne$target.selected_rendering_id -or $r.exact_current_projection.selection.english_main-cne$target.selected_english_main){$errors+='protected binding changed '+$target.item_id}
 $carrier=@($carriers|Where-Object{$_.item_id-eq$target.item_id})[0]
 $use=@($uses|Where-Object{$_.item_id-eq$target.item_id})[0]
 if(($carrier|ConvertTo-Json -Depth 90 -Compress)-cne($r.actual_uses.conditional_carrier|ConvertTo-Json -Depth 90 -Compress)){$errors+='carrier mismatch '+$target.item_id}
 if(($carrier|ConvertTo-Json -Depth 90 -Compress)-cne($use.payload.after.conditional_carrier|ConvertTo-Json -Depth 90 -Compress)){$errors+='current carrier mismatch '+$target.item_id}
 if(($r.n3_rendering_design.current_use_scope|ConvertTo-Json -Depth 90 -Compress)-cne($use.payload.after.current_use_scope|ConvertTo-Json -Depth 90 -Compress)){$errors+='current N3 mismatch '+$target.item_id}
 $original=$beforeById[$target.item_id]|ConvertFrom-Json
 if(($r.exact_current_projection.rendering_candidates|ConvertTo-Json -Depth 90 -Compress)-cne($original.exact_current_projection.rendering_candidates|ConvertTo-Json -Depth 90 -Compress)){$errors+='REND history changed '+$target.item_id}
}
foreach($ref in $refs|Sort-Object path,sha256 -Unique){if((Get-FileHash -LiteralPath $ref.path).Hash-ne$ref.sha256){$errors+='evidence hash '+$ref.path}}
foreach($f in $p.attachments|Where-Object{$_.formal_target_path-match'actual-use-current|shared-package-bounded'}){
 $n=0;foreach($line in [IO.File]::ReadLines($f.candidate_local_path)){$n++;if($line-match'NOM-000036|NOM-000066|NOM-002695|TERM-0034|TERM-0053|TERM-1769|REND-004371|REND-004384|REND-006350|Golden Immortal|金仙|magic arts|Spiritual Power'){$oldUseMatches += [pscustomobject]@{path=$f.candidate_local_path;line=$n}}}
}
$wanted=@{};Get-Content -LiteralPath 'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013-adjudication/source-2695-current.jsonl'|ForEach-Object{$r=$_|ConvertFrom-Json;$wanted[$r.paragraph_id]=$r.zh_critical}
$checked=0
foreach($line in [IO.File]::ReadLines('build/manifests/paragraphs.jsonl')){if($line-match'SU-000478-P|SU-000484-P'){$r=$line|ConvertFrom-Json;if($wanted.ContainsKey($r.paragraph_id)){$checked++;if($wanted[$r.paragraph_id]-cne$r.zh_critical){$errors+='source mismatch '+$r.paragraph_id}}}}
if($checked-ne44){$errors+='44 source windows incomplete'}
if($ownerOps.Count-ne4 -or $bindingOps.Count-ne6 -or $carriers.Count-ne3 -or $uses.Count-ne3 -or $inherit.items.Count-ne168){$errors+='scope count mismatch'}
[pscustomobject]@{producer_task_id='/root/m3_p_species_artifacts';source_P_sha256=(Get-FileHash -LiteralPath $pPath).Hash;source_A_sha256=(Get-FileHash -LiteralPath $inherit.effective_A_path).Hash;owner_field_operations=$ownerOps.Count;producer_binding_operations=$bindingOps.Count;new_current_carriers=$carriers.Count;new_current_use_projections=$uses.Count;unchanged_actual_A_items=$inherit.items.Count;protected_M2_items=$inherit.reworked_items.Count;original_use_payload_target_matches=$oldUseMatches;current_source_windows_equal=$checked;paragraphs_sha256=(Get-FileHash -LiteralPath 'build/manifests/paragraphs.jsonl').Hash;errors=$errors;new_candidate_written=$false;subject_recomputed=$false;acceptance_validator_run=$false;limits='In-memory application checks only; this neither assembles a new candidate nor replaces literary reasoning, independent C/A, or final package QA.'}|ConvertTo-Json -Depth 8

