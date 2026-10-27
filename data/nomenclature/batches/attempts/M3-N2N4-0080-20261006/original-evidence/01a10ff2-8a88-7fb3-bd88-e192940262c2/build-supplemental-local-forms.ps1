$ErrorActionPreference = 'Stop'

$root = '.'
$job = Split-Path -Parent $MyInvocation.MyCommand.Path
$source = Join-Path $root 'build\manifests\paragraphs.jsonl'
$expectedSourceHash = '86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB'
$titleSource = Join-Path $root 'build\manifests\source-units.jsonl'
$expectedTitleSourceHash = '8DCBAE75A03321343D21F290B8DA3E9B5262866D620DCB47FC9A3C8D095E9E20'
$taskId = '01a10ff2-8a88-7fb3-bd88-e192940262c2'
$output = Join-Path $job 'supplemental-local-form-occurrences.jsonl'

$actualSourceHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
if ($actualSourceHash -ne $expectedSourceHash) {
    throw "Critical-text manifest hash mismatch: $actualSourceHash"
}
$actualTitleSourceHash = (Get-FileHash -LiteralPath $titleSource -Algorithm SHA256).Hash
if ($actualTitleSourceHash -ne $expectedTitleSourceHash) {
    throw "Source-unit title manifest hash mismatch: $actualTitleSourceHash"
}

function Get-LocalJudgment([string]$paragraphId, [int]$unitOrdinal) {
    if ($paragraphId -eq 'SU-000115-P0029') {
        return [pscustomobject]@{
            group = 'brother-address-to-Li-Muwan'
            item = 'NOM-000226'
            referent = 'Li Muwan; her brother Li Qiqing asks whether Wang Lin is the man they seek.'
            limit = 'Keep the local sibling vocative. Waner is not a canonical name and establishes no fact beyond this exchange.'
        }
    }
    if ($paragraphId -eq 'SU-000329-P0046') {
        return [pscustomobject]@{
            group = 'newborn-address-at-soul-transfer'
            item = 'NOM-000226'
            referent = 'Wang Lin addresses the newborn girl after the yuan-ying transfer; the body is the child later named Zhou Ru, while his immediate address invokes Li Muwan.'
            limit = 'Keep the contemporaneous infant scene and its unresolved personhood visible. Do not replace the child later local name or narrate a completed identity merger here.'
        }
    }
    if ($paragraphId -in @('SU-000390-P0046', 'SU-000390-P0048', 'SU-000391-P0010')) {
        return [pscustomobject]@{
            group = 'Zhou-Ru-addresses-inner-Li-Muwan-as-sister'
            item = 'NOM-000226'
            referent = 'Zhou Ru calls the Li Muwan presence within her Waner-jiejie and distinguishes herself from that presence.'
            limit = 'Translate the sibling form where spoken; do not turn it into a biological relationship, canonical name, or claim that Zhou Ru and Li Muwan are interchangeable.'
        }
    }
    if ($paragraphId -eq 'SU-000393-P0045') {
        return [pscustomobject]@{
            group = 'Li-Muwan-voice-self-reference-in-Zhou-Ru-body'
            item = 'NOM-000226'
            referent = 'Li Muwan awakened voice calls herself Waner while speaking from Zhou Ru body and addressing Wang Lin.'
            limit = 'Keep the speaker, body, child soul, and Li Muwan stated choice distinct at this moment; later separation does not rewrite prior uses.'
        }
    }
    if ($paragraphId -in @('SU-000393-P0043', 'SU-000393-P0070', 'SU-000393-P0071')) {
        return [pscustomobject]@{
            group = 'address-or-reflection-at-Zhou-Ru-separation'
            item = 'NOM-000226'
            referent = 'Wang Lin address or reflection concerns Li Muwan during awakening and separation from Zhou Ru.'
            limit = 'Preserve the scene shifting speaker and separation; do not transfer the vocative to Zhou Ru as a settled personal-name form.'
        }
    }
    if ($paragraphId -eq 'SU-000689-P0061') {
        return [pscustomobject]@{
            group = 'promised-mother-role-for-Wang-Ping'
            item = 'NOM-000226'
            referent = 'Wang Lin tells Wang Ping that from now on his mother is Waner, assigning Li Muwan a desired family role.'
            limit = 'Retain this as the speaker local declaration and emotional intention; do not make it an added canonical form or a biological claim.'
        }
    }
    if ($paragraphId -eq 'SU-001395-P0060') {
        return [pscustomobject]@{
            group = 'Luohe-Dan-room-dream-scene'
            item = 'NOM-000226'
            referent = 'A girl inside Wang Lin 人方之幻界 calls herself Waner while reporting to her master.'
            limit = 'Render the form as spoken in this dream-scene, without asserting that the apparition is literally the historical Li Muwan or importing later identity knowledge.'
        }
    }
    if ($paragraphId -eq 'SU-001251-P0004') {
        return [pscustomobject]@{
            group = 'unnamed-speaker-addresses-Wang-Lin-about-Wan-er-before-self-naming'
            item = 'NOM-000226'
            referent = 'The woman speaking to Wang Lin refers to Li Muwan using Waner-meimei; in the next paragraph she identifies herself as Liu Mei.'
            limit = 'Keep the speaker unnamed in this paragraph and do not backfill Liu Mei or Mu Bingmei. Mei-mei is familiar local address, not proof of siblinghood or an identity link.'
        }
    }
    if ($unitOrdinal -ge 342 -and $unitOrdinal -le 393) {
        return [pscustomobject]@{
            group = 'Li-Muwan-presence-within-Zhou-Ru-arc'
            item = 'NOM-000226'
            referent = 'Wang Lin address, thought, or local reference to Li Muwan dormant/awakening presence in Zhou Ru, as the specific paragraph shows.'
            limit = 'Keep Zhou Ru own name and point of view, Li Muwan possible return, uncertainty, and source timing distinct. Never backfill the later resolution.'
        }
    }
    if ($unitOrdinal -ge 1778 -and $unitOrdinal -le 1779) {
        return [pscustomobject]@{
            group = 'dream-seen-Li-Muwan-and-incomplete-soul'
            item = 'NOM-000226'
            referent = 'The woman Wang Lin and Xuan Luo discuss is the figure seen in dream art and locally treated as Li Muwan; her soul is explicitly incomplete.'
            limit = 'Keep this as the speakers local identification and preserve the stated uncertainty/condition; it is not a new name form or proof that the dream figure was physically present.'
        }
    }
    if ($paragraphId -in @('SU-002033-P0004', 'SU-002033-P0007')) {
        return [pscustomobject]@{
            group = 'Song-Zhi-host-aftermath-after-soul-separation'
            item = 'NOM-000226'
            referent = 'The narration distinguishes Song Zhi from the Li Muwan remnant that had been in her; these references concern the recovered remnant, not Song Zhi as a name bearer.'
            limit = 'Keep the completed separation and the two women distinct; do not make Waner a name for Song Zhi.'
        }
    }
    if ($paragraphId -in @('SU-002033-P0044', 'SU-002033-P0047', 'SU-002033-P0048')) {
        return [pscustomobject]@{
            group = 'Li-Muwan-body-after-Song-Zhi-separation'
            item = 'NOM-000226'
            referent = 'Wang Lin refers to Li Muwan and her body after the remnant has been separated from Song Zhi.'
            limit = 'Keep this body-focused planning distinct from the preceding host scene; do not suggest the remnant remains in Song Zhi.'
        }
    }
    if ($paragraphId -eq 'SU-002033-P0057') {
        return [pscustomobject]@{
            group = 'direct-address-after-soul-return-to-Li-Muwan-body'
            item = 'NOM-000226'
            referent = 'Wang Lin addresses Li Muwan after guiding the recovered soul into her body.'
            limit = 'The body only seems about to awaken and then becomes still; preserve the source uncertainty.'
        }
    }
    if ($unitOrdinal -ge 2013 -and $unitOrdinal -le 2032) {
        return [pscustomobject]@{
            group = 'Li-Muwan-soul-fragment-distinct-from-Song-Zhi'
            item = 'NOM-000226'
            referent = 'Wang Lin remembered Li Muwan or her soul fragment within Song Zhi; Song Zhi is a separate local person and repeatedly distinguishes the soul from herself.'
            limit = 'At each position preserve resemblance, memory, fragment, host, and separation exactly as locally disclosed. Do not translate Waner as Song Zhi or equate the two women.'
        }
    }
    if ($unitOrdinal -ge 2078) {
        return [pscustomobject]@{
            group = 'direct-address-to-sleeping-Li-Muwan-body'
            item = 'NOM-000226'
            referent = 'Wang Lin intimate address to Li Muwan body during the attempted awakening and return home.'
            limit = 'The body remains asleep in the local passage. Preserve the speaker hope and uncertainty rather than declaring that she has awakened.'
        }
    }
    if ($unitOrdinal -ge 115 -and $unitOrdinal -le 328) {
        return [pscustomobject]@{
            group = 'Li-Muwan-intimate-or-referential-short-form'
            item = 'NOM-000226'
            referent = 'Li Muwan as local addressee, self-reference, remembered person, or referent in the paragraph.'
            limit = 'Retain the speaker, relationship wording, and presence/absence shown at this anchor. Waner is an unregistered local form, not a canonical-name replacement.'
        }
    }
    return [pscustomobject]@{
        group = 'Li-Muwan-memory-or-intimate-address'
        item = 'NOM-000226'
        referent = 'Li Muwan as locally addressed or remembered in this paragraph.'
        limit = 'Retain the source voice, local relationship, and disclosure state; Waner is not a canonical-name replacement.'
    }
}

$rows = [System.Collections.Generic.List[object]]::new()
$paragraphCount = 0
$occurrenceCount = 0
$titleOccurrenceCount = 0
foreach ($line in [System.IO.File]::ReadLines($source)) {
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    $row = $line | ConvertFrom-Json
    $text = [string]$row.zh_critical
    $matches = [regex]::Matches($text, '婉儿')
    if ($matches.Count -eq 0) { continue }
    $paragraphCount++
    $unitOrdinal = [int]$row.source_unit_id.Substring(3)
    $judgment = Get-LocalJudgment -paragraphId $row.paragraph_id -unitOrdinal $unitOrdinal
    for ($i = 0; $i -lt $matches.Count; $i++) {
        $occurrenceCount++
        $match = $matches[$i]
        $suffix = ''
        if (($match.Index + $match.Length + 2) -le $text.Length) {
            $suffix = $text.Substring($match.Index + $match.Length, 2)
        }
        $phraseAdaptation = $null
        $phraseRelationLimit = $null
        if ($suffix -eq '姐姐') {
            $phraseAdaptation = "Sister Wan'er"
            $phraseRelationLimit = 'This is Zhou Ru local kinship-style address for the presence within her, not a claim of biological sisterhood.'
        } elseif ($suffix -eq '妹妹') {
            $phraseAdaptation = "Little sister Wan'er"
            $phraseRelationLimit = 'This is familiar local address from the unnamed speaker to Wang Lin about Li Muwan, not a claim of biological sisterhood.'
        } elseif ($suffix -eq '姑娘') {
            $phraseAdaptation = "Miss Wan'er"
            $phraseRelationLimit = 'Retain the local respectful address; this does not change Li Muwan canonical name.'
        }
        $rows.Add([pscustomobject][ordered]@{
            schema = 'm3-n4-unregistered-local-form-occurrence-v1'
            occurrence_id = ('WANER-{0:D3}' -f $occurrenceCount)
            producer_task_id = $taskId
            source_kind = 'critical-paragraph'
            source_anchor = $row.paragraph_id
            source_paragraph_id = $row.paragraph_id
            source_unit_id = $row.source_unit_id
            source_unit_ordinal = $unitOrdinal
            source_text_field = 'zh_critical'
            source_critical_sha256 = $row.critical_sha256
            surface = '婉儿'
            occurrence_in_paragraph = ($i + 1)
            span_0_based = @([int]$match.Index, [int]($match.Index + $match.Length))
            following_local_form = $(if ($phraseAdaptation) { $suffix } else { $null })
            local_phrase_surface = $(if ($phraseAdaptation) { '婉儿' + $suffix } else { $null })
            local_phrase_span_0_based = $(if ($phraseAdaptation) { @([int]$match.Index, [int]($match.Index + $match.Length + 2)) } else { $null })
            local_phrase_english_adaptation = $phraseAdaptation
            phrase_relation_limit = $phraseRelationLimit
            related_item_id = $judgment.item
            local_english_adaptation = "Wan'er"
            local_use_group = $judgment.group
            local_referent_judgment = $judgment.referent
            disclosure_and_voice_limit = $judgment.limit
            status = 'read-and-mapped-unregistered-local-form; M3 proposal remains unaccepted'
        })
    }
}

foreach ($line in [System.IO.File]::ReadLines($titleSource)) {
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    $row = $line | ConvertFrom-Json
    $text = [string]$row.title_zh
    $matches = [regex]::Matches($text, '婉儿')
    if ($matches.Count -eq 0) { continue }
    $judgment = switch ($row.source_unit_id) {
        'SU-000436' { [pscustomobject]@{ group = 'Li-Muwan-life-soul-chapter-title'; referent = 'The heading names Li Muwan and her 命魂 in the local discovery scene.'; limit = 'Render the short title locally; do not make it a separate canonical name or add knowledge to earlier uses.'; english = "Wan'er's Life-Soul" } }
        'SU-000866' { [pscustomobject]@{ group = 'Li-Muwan-chapter-title'; referent = 'The heading names Waner as the immediate subject of Wang Lin concern in this chapter.'; limit = 'Keep the title form as a local short name; it does not replace Li Muwan.'; english = "Wan'er" } }
        'SU-002078' { [pscustomobject]@{ group = 'direct-address-to-sleeping-Li-Muwan-chapter-title'; referent = 'The heading addresses Li Muwan while Wang Lin attempts to wake her.'; limit = 'Preserve the plea and the local uncertainty; the heading does not assert that she has awakened.'; english = "Wan'er, Wake Up" } }
        default { throw "Unexpected 婉儿 title anchor: $($row.source_unit_id)" }
    }
    for ($i = 0; $i -lt $matches.Count; $i++) {
        $titleOccurrenceCount++
        $occurrenceCount++
        $match = $matches[$i]
        $rows.Add([pscustomobject][ordered]@{
            schema = 'm3-n4-unregistered-local-form-occurrence-v1'
            occurrence_id = ('WANER-{0:D3}' -f $occurrenceCount)
            producer_task_id = $taskId
            source_kind = 'source-unit-title'
            source_anchor = ($row.source_unit_id + '#heading')
            source_paragraph_id = $null
            source_unit_id = $row.source_unit_id
            source_unit_ordinal = $row.ordinal
            source_unit_title_zh = $text
            source_heading_critical = $row.heading_critical
            source_text_field = 'title_zh'
            source_metadata_sha256 = $row.critical_sha256
            surface = '婉儿'
            occurrence_in_paragraph = ($i + 1)
            span_0_based = @([int]$match.Index, [int]($match.Index + $match.Length))
            local_phrase_surface = $text
            local_title_english_adaptation = $judgment.english
            related_item_id = 'NOM-000226'
            local_english_adaptation = "Wan'er"
            local_use_group = $judgment.group
            local_referent_judgment = $judgment.referent
            disclosure_and_voice_limit = $judgment.limit
            status = 'read-and-mapped-unregistered-local-form; M3 proposal remains unaccepted'
        })
    }
}

if ($paragraphCount -ne 212 -or $occurrenceCount -ne 245 -or $titleOccurrenceCount -ne 3) {
    throw "Unexpected 婉儿 coverage: body_paragraphs=$paragraphCount total_occurrences=$occurrenceCount title_occurrences=$titleOccurrenceCount"
}
$jsonl = ($rows | ForEach-Object { $_ | ConvertTo-Json -Depth 8 -Compress }) -join "`n"
[System.IO.File]::WriteAllText($output, $jsonl + "`n", [System.Text.UTF8Encoding]::new($false))
Write-Output "body_paragraphs=$paragraphCount body_and_title_occurrences=$occurrenceCount title_occurrences=$titleOccurrenceCount output=$output"
