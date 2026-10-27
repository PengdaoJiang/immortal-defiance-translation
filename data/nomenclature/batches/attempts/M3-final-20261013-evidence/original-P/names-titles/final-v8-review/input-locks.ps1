param([string]$Package='0080')
$ErrorActionPreference='Stop'
$base='build/native-construction/m3-final-combination-astra-20261013'
$own='build/native-construction/m3-p-names-titles-20261013'
$handoff=Get-Content -LiteralPath "$base/handoff-names-places-v8-20261013.json" -Raw|ConvertFrom-Json
$m=$handoff.stable_packages|Where-Object batch_id -EQ "M3-N2N4-20261011-$Package"
$p=Get-Content -LiteralPath $m.producer_path -Raw|ConvertFrom-Json
$paths=@("$base/handoff-names-places-v8-20261013.json","$base/standard-packages-names-places-v8/output-locks.json",$m.producer_path,$m.package_lock,$p.complete_literary_evidence_archive.candidate_local_path,"$own/build/output-locks.json","$own/supplement-rendering-fields-20261013/output-locks.json","$own/strategy-supplement-20261013/output-locks.json","$own/carrier-source-confirmation-20261013/output-locks.json","$own/organizations-local-successor-20261013/output-locks.json","$own/final-v8-review/verify.ps1","$own/final-v8-review/finalize.ps1","$own/final-v8-review/input-locks.ps1")
$lock=Get-Content -LiteralPath $m.package_lock -Raw|ConvertFrom-Json
$paths+=@($lock.files.path)
$files=@($paths|Sort-Object -Unique|ForEach-Object{[ordered]@{path=$_;sha256=(Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash;bytes=(Get-Item -LiteralPath $_).Length}})
[ordered]@{task_id='/root/m3_p_names_titles';batch_id=$m.batch_id;subject_sha256=$p.subject_sha256;input_manifest_sha256=$p.input_manifest_sha256;scope='Exact v8 final P input and attached complete effective evidence; unchanged prior full reading inherited, no new acceptance';files=$files}|ConvertTo-Json -Depth 8
