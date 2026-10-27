$ErrorActionPreference = 'Stop'
if ((Get-FileHash -LiteralPath '.\build\cli-construction\repair-scoped-read-20261003-b.targets.json' -Algorithm SHA256).Hash -ne 'C29900DBC563212D42B2CDEDA52F8293B67CDB5F22DA1857B7840E0BFDCBE127') { throw 'Explicit target manifest changed' }
$readRepairManifest = Get-Content -LiteralPath '.\build\cli-construction\repair-scoped-read-20261003-b.targets.json' -Raw | ConvertFrom-Json
if ($readRepairManifest.denied.Count -ne 595) { throw 'Unexpected explicit target count' }
$readRepairRecords = foreach ($readRepairTarget in $readRepairManifest.denied) {
 $readRepairItem = Get-Item -LiteralPath $readRepairTarget
 $readRepairParent = $readRepairItem.DirectoryName
 if ($readRepairItem.FullName -ne $readRepairTarget -or $readRepairItem.PSIsContainer -or ($readRepairItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Unexpected target or reparse point' }
 if ($readRepairParent -notin @('.\data\nomenclature\batches','.\data\nomenclature\discovery\m2-recall-mechanical-projection')) { throw 'Target outside two observed historical directories' }
 $readRepairAcl = Get-Acl -LiteralPath $readRepairTarget
 $readRepairBefore = (Get-FileHash -LiteralPath $readRepairTarget -Algorithm SHA256).Hash
 $readRepairBeforeSddl = $readRepairAcl.Sddl
 $readRepairRule = New-Object System.Security.AccessControl.FileSystemAccessRule((New-Object System.Security.Principal.SecurityIdentifier('S-1-5-21-2086356613-889546559-548080425-1001')), 'Read', 'Allow')
 $readRepairAcl.AddAccessRule($readRepairRule)
 Set-Acl -LiteralPath $readRepairTarget -AclObject $readRepairAcl
 $readRepairAfter = (Get-FileHash -LiteralPath $readRepairTarget -Algorithm SHA256).Hash
 if ($readRepairBefore -ne $readRepairAfter) { throw 'Unexpected content hash change' }
 [PSCustomObject]@{path=$readRepairTarget; before_sha256=$readRepairBefore; after_sha256=$readRepairAfter; old_sddl=$readRepairBeforeSddl; new_sddl=(Get-Acl -LiteralPath $readRepairTarget).Sddl; status='current-user read added; content and ownership unchanged'}
}
$readRepairRecords | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath '.\build\cli-construction\repair-scoped-read-20261003-b.result.json' -Encoding UTF8
