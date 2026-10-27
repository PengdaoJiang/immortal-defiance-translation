$ErrorActionPreference='Stop'
$base='build/native-construction/m3-final-combination-astra-20261013/standard-package-abilities-rework-v13/'
$root='build/native-construction/m3-p-species-artifacts-20261013/final-standard-abilities-rework-01-20261013/'
$name='M3-N2N4-20261011-ABILITIES.rework-01-20261013.producer.json'
$source=Get-Content -LiteralPath ($base+'installation-root/data/nomenclature/batches/attempts/'+$name) -Raw | ConvertFrom-Json
$final=Get-Content -LiteralPath ($root+$name) -Raw | ConvertFrom-Json
$errors=[Collections.Generic.List[string]]::new()
function Equal($a,$b){(ConvertTo-Json -InputObject $a -Depth 100 -Compress) -ceq (ConvertTo-Json -InputObject $b -Depth 100 -Compress)}
foreach($prop in $source.PSObject.Properties){
 if($prop.Name -in @('candidate_state','mechanical_preparation')){continue}
 if(-not (Equal $prop.Value $final.($prop.Name))){$errors.Add('Changed payload '+$prop.Name)}
}
foreach($prop in $source.mechanical_preparation.PSObject.Properties){
 if($prop.Name -eq 'final_producer_confirmed'){continue}
 if(-not (Equal $prop.Value $final.mechanical_preparation.($prop.Name))){$errors.Add('Changed mechanical provenance '+$prop.Name)}
}
if($final.producer_task_id -cne '/root/m3_p_species_artifacts' -or -not $final.mechanical_preparation.final_producer_confirmed){$errors.Add('Actual P marker')}
if($final.producer_confirmation.formal_acceptance -or $final.producer_confirmation.registry_receipt_written){$errors.Add('Unauthorized acceptance marker')}
if($final.producer_confirmation.confirmed_input_producer_sha256 -cne (Get-FileHash -LiteralPath ($base+'installation-root/data/nomenclature/batches/attempts/'+$name) -Algorithm SHA256).Hash){$errors.Add('Wrong confirmed input bytes')}
if($final.PSObject.Properties.Name.Count -ne ($source.PSObject.Properties.Name.Count+2)){$errors.Add('Unexpected top-level field count')}
[ordered]@{
 errors=@($errors)
 input_producer_sha256=(Get-FileHash -LiteralPath ($base+'installation-root/data/nomenclature/batches/attempts/'+$name) -Algorithm SHA256).Hash
 final_producer_sha256=(Get-FileHash -LiteralPath ($root+$name) -Algorithm SHA256).Hash
 final_producer_bytes=(Get-Item -LiteralPath ($root+$name)).Length
 all171_item_records_unchanged=(Equal $source.item_records $final.item_records)
 all_attachment_references_unchanged=(Equal $source.attachments $final.attachments)
 archive_reference_unchanged=(Equal $source.complete_literary_evidence_archive $final.complete_literary_evidence_archive)
 subject_sha256=$final.subject_sha256
 input_manifest_sha256=$final.input_manifest_sha256
 allowed_confirmation_changes=@('candidate_state','mechanical_preparation.final_producer_confirmed','producer_task_id (added)','producer_confirmation (added)')
 boundary='Metadata-only actual producer confirmation; no naming field, subject, attachment or historical payload changed; independent C/A pending'
} | ConvertTo-Json -Depth 10
if($errors.Count){exit 1}

