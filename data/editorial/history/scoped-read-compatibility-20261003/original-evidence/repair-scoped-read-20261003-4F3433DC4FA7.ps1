$ErrorActionPreference = 'Stop'
$readRepairTargets = @(
 '.\data\nomenclature\batches\M2-N1-0001.m2-repair-20260828.producer.json',
 '.\data\nomenclature\batches\M2-N1-0001.counter-review.json',
 '.\data\nomenclature\batches\M2-N0-V08-11.m2-repair-20260828.producer.json',
 '.\data\nomenclature\batches\M2-N0-PT.counter-review.json',
 '.\data\nomenclature\discovery\m2-recall-mechanical-projection'
)
$readRepairRecords = foreach ($readRepairTarget in $readRepairTargets) {
 $readRepairItem = Get-Item -LiteralPath $readRepairTarget
 if ($readRepairItem.FullName -ne $readRepairTarget -or ($readRepairItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Unexpected target or reparse point' }
 $readRepairAcl = Get-Acl -LiteralPath $readRepairTarget
 $readRepairBefore = if (!$readRepairItem.PSIsContainer) { (Get-FileHash -LiteralPath $readRepairTarget -Algorithm SHA256).Hash } else { $null }
 $readRepairRight = if ($readRepairItem.PSIsContainer) { 'ReadAndExecute' } else { 'Read' }
 $readRepairRule = New-Object System.Security.AccessControl.FileSystemAccessRule((New-Object System.Security.Principal.SecurityIdentifier('S-1-5-21-2086356613-889546559-548080425-1001')), $readRepairRight, 'Allow')
 $readRepairBeforeSddl = $readRepairAcl.Sddl
 $readRepairAcl.AddAccessRule($readRepairRule)
 Set-Acl -LiteralPath $readRepairTarget -AclObject $readRepairAcl
 $readRepairAfter = if (!$readRepairItem.PSIsContainer) { (Get-FileHash -LiteralPath $readRepairTarget -Algorithm SHA256).Hash } else { $null }
 if ($readRepairBefore -ne $readRepairAfter) { throw 'Unexpected content hash change' }
 [PSCustomObject]@{path=$readRepairTarget; before_sha256=$readRepairBefore; after_sha256=$readRepairAfter; old_sddl=$readRepairBeforeSddl; new_sddl=(Get-Acl -LiteralPath $readRepairTarget).Sddl; status='read permission added without recursive inheritance or ownership change'}
}
$readRepairRecords | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath '.\build\cli-construction\repair-scoped-read-20261003.result.json' -Encoding UTF8
