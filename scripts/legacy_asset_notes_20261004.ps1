param([switch]$Apply)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$reviewPath = Join-Path $projectRoot 'build/cli-construction/legacy-assets-G-counter-20261004-a/job-01/corrected-edits.json'
if ((Get-FileHash -LiteralPath $reviewPath -Algorithm SHA256).Hash -ne 'C95C76B0689B18961F5895F7F95A57F9F24A8767A507F1F99034BC2B3B9CF4B1') { throw 'Reviewed edit lock drifted' }
$review = Get-Content -LiteralPath $reviewPath -Raw | ConvertFrom-Json
$edits = @($review.edits | Where-Object { [int]$_.group_id.Substring(1) -le 18 })
if ($edits.Count -ne 18) { throw 'Expected exactly G01-G18' }
$utf8 = [Text.UTF8Encoding]::new($false, $true)
$payloads = @()
$cellCount = 0
$removedChars = 0
$touched = [Collections.Generic.HashSet[string]]::new()
foreach ($entry in $review.inputs) {
    $target = Join-Path $projectRoot $entry.path
    $oldBytes = [IO.File]::ReadAllBytes($target)
    if (([Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($oldBytes))) -ne $entry.sha256) { throw "Input drifted: $($entry.path)" }
    $selected = @($edits | Where-Object { $_.path -eq $entry.path })
    if ($selected.Count -eq 0) { continue }
    $oldText = $utf8.GetString($oldBytes)
    $lines = $oldText.Split("`n")
    $header = $lines[0].TrimEnd("`r").TrimStart([char]0xFEFF).Split("`t")
    $index = @{}
    for ($i = 1; $i -lt $lines.Length; $i++) {
        if (-not $lines[$i]) { continue }
        $columns = $lines[$i].TrimEnd("`r").Split("`t")
        if ($columns.Length -ne $header.Length) { throw 'TSV shape mismatch' }
        if ($index.ContainsKey($columns[0])) { throw 'Duplicate row ID' }
        $index[$columns[0]] = $i
    }
    if ($index.Count -ne $entry.rows) { throw 'Row count differs' }
    foreach ($edit in $selected) {
        if ($edit.field -notin @('notes', 'description')) { throw 'Unexpected field' }
        $columnIndex = [Array]::IndexOf($header, $edit.field)
        if ($columnIndex -lt 0) { throw 'Missing edited field' }
        foreach ($rowId in $edit.row_ids) {
            if (-not $index.ContainsKey($rowId)) { throw "Missing $rowId" }
            if ($edit.field -eq 'description' -and $rowId -notin @('ENT-0002','ENT-0003')) { throw 'Unexpected description target' }
            $lineIndex = $index[$rowId]
            $ending = if ($lines[$lineIndex].EndsWith("`r")) { "`r" } else { '' }
            $columns = $lines[$lineIndex].TrimEnd("`r").Split("`t")
            if ($columns[$columnIndex] -cne $edit.old) { throw "Old value differs: $rowId" }
            if ($edit.new -match "[`t`r`n]") { throw 'Invalid TSV cell' }
            $columns[$columnIndex] = $edit.new
            $lines[$lineIndex] = ($columns -join "`t") + $ending
            $cellCount++
            $removedChars += $edit.old.Length - $edit.new.Length
            [void]$touched.Add($entry.path + ':' + $rowId)
        }
    }
    $after = $utf8.GetBytes(($lines -join "`n"))
    $payloads += [pscustomobject]@{Path=$entry.path;Target=$target;Before=$oldBytes;After=$after;BeforeSHA=$entry.sha256;AfterSHA=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($after))}
}
if ($cellCount -ne 1494 -or $touched.Count -ne 1493 -or $payloads.Count -ne 4) { throw 'Exact adopted scope mismatch' }
if ($Apply) {
    # A finite exact mechanical rewrite. The immutable scope snapshot retains
    # original bytes; a failed write is rolled back to this checked prestate.
    try {
        foreach ($payload in $payloads) { [IO.File]::WriteAllBytes($payload.Target, $payload.After) }
        foreach ($payload in $payloads) {
            if ((Get-FileHash -LiteralPath $payload.Target -Algorithm SHA256).Hash -ne $payload.AfterSHA) { throw 'Postwrite hash mismatch' }
        }
    } catch {
        foreach ($payload in $payloads) { [IO.File]::WriteAllBytes($payload.Target, $payload.Before) }
        throw
    }
}
[pscustomobject]@{Applied=[bool]$Apply;Groups=18;ChangedCells=$cellCount;ChangedRows=$touched.Count;NetCharactersRemoved=$removedChars;Files=@($payloads | Select-Object Path,BeforeSHA,AfterSHA);HistoryCandidateTables='unchanged';Acceptance='No M2 or M3 acceptance'} | ConvertTo-Json -Depth 5
