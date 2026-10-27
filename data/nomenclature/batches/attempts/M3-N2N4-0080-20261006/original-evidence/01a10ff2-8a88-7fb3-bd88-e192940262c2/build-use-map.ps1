$ErrorActionPreference = 'Stop'

$job = $PSScriptRoot
$project = '.'
$scopeLockPath = Join-Path $job 'scope-lock.json'
$scopeLock = Get-Content -Raw -Encoding UTF8 $scopeLockPath | ConvertFrom-Json

$relativeInputs = @{
    'item-census.jsonl' = 'm3-han-names-uses-20261006-b/job-01/item-census.jsonl'
    'use-candidates.jsonl' = 'm3-han-names-uses-20261006-b/job-01/use-candidates.jsonl'
    'manual-resolution-rules.json' = 'm3-han-names-uses-20261006-b/job-01/manual-resolution-rules.json'
    'naming.jsonl' = 'm3-han-names-naming-20261006-c/job-01/naming.jsonl'
}

$inputPaths = @{}
foreach ($key in $relativeInputs.Keys) {
    $path = Join-Path $project ('build\cli-construction\' + $relativeInputs[$key].Replace('/', '\'))
    $expectedProperty = $scopeLock.locked_input_sha256.PSObject.Properties[$relativeInputs[$key]]
    $expected = if ($expectedProperty) { $expectedProperty.Value } else { $null }
    if (-not $expected) { throw "No locked input hash for $($relativeInputs[$key])" }
    $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash
    if ($actual -ne $expected) { throw "Input hash mismatch for $($relativeInputs[$key]): $actual" }
    $inputPaths[$key] = $path
}

$targetIds = @($scopeLock.item_ids)
$targetSet = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($id in $targetIds) { [void]$targetSet.Add($id) }

$census = Get-Content -Encoding UTF8 $inputPaths['item-census.jsonl'] | ForEach-Object { $_ | ConvertFrom-Json }
$selectedCensus = @($census | Where-Object { $_.candidate_use_count -gt 100 -and $_.item_id -ne 'NOM-000005' } | Sort-Object item_id)
$computedIds = @($selectedCensus | ForEach-Object { $_.item_id })
if ($computedIds.Count -ne 56 -or (@(Compare-Object $targetIds $computedIds).Count -ne 0)) {
    throw 'The census selection no longer matches the locked 56 item IDs.'
}

$namingRows = Get-Content -Encoding UTF8 $inputPaths['naming.jsonl'] | ForEach-Object { $_ | ConvertFrom-Json }
$namingById = @{}
foreach ($row in $namingRows) {
    if ($targetSet.Contains($row.item_id)) { $namingById[$row.item_id] = $row }
}
if ($namingById.Count -ne 56) { throw "Expected 56 N3 proposal rows, found $($namingById.Count)." }

$candidateRows = @(Get-Content -Encoding UTF8 $inputPaths['use-candidates.jsonl'] | ForEach-Object { $_ | ConvertFrom-Json } | Where-Object { $targetSet.Contains($_.item_id) })
if ($candidateRows.Count -ne $scopeLock.candidate_use_count_sum_index_only_not_read_count) {
    throw "Candidate count mismatch: $($candidateRows.Count)."
}

$manual = Get-Content -Raw -Encoding UTF8 $inputPaths['manual-resolution-rules.json'] | ConvertFrom-Json
$rulesById = @{}
foreach ($rule in $manual.rules) { $rulesById[$rule.rule_id] = $rule }
$yuEarlyUnits = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($unit in $rulesById['HN-USE-YUFEI-KILL-ATTENDANT'].source_unit_ids) { [void]$yuEarlyUnits.Add($unit) }
$yuLaterUnits = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($unit in $rulesById['HN-USE-YUFEI-SHANLEI-BODY'].source_unit_ids) { [void]$yuLaterUnits.Add($unit) }
$yuFalseAnchors = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($ruleId in @('HN-USE-YUFEI-NONNAME-SU25','HN-USE-YUFEI-NONNAME-SU26','HN-USE-YUFEI-NONNAME-SU1015','HN-USE-YUFEI-NONNAME-SU1968')) {
    foreach ($anchor in $rulesById[$ruleId].anchors) { [void]$yuFalseAnchors.Add($anchor) }
}
$zhouEarlyUnits = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($unit in $rulesById['HN-USE-ZHOUJIN-BATTLE-GOD-HALL'].source_unit_ids) { [void]$zhouEarlyUnits.Add($unit) }
$zhouLaterUnits = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($unit in $rulesById['HN-USE-ZHOUJIN-WOLF-CLAN'].source_unit_ids) { [void]$zhouLaterUnits.Add($unit) }

$formPlans = @{
    'NOM-000085|FORM-000293' = @{ decision='registered-name-form'; referent='NOM-000085'; english='Huan Mei'; family='liu-mei-renaming'; note='The teacher gives this name in the local scene; retain 柳眉 and 幻眉 at their respective positions.' }
    'NOM-000142|FORM-000270' = @{ decision='alternate-registered-name-form'; referent='NOM-000142'; english='Teng Xingsen'; family='teng-huayuan-name-forms'; note='Render this registered source form by its own graph; do not silently replace it with Teng Huayuan or alter the Chinese.' }
    'NOM-000280|FORM-000202' = @{ decision='registered-title-form'; referent='NOM-000280'; english='Ancient Emperor'; family='gu-lan-title'; note='古帝 is the local title for Gu Lan, not his personal name.' }
    'NOM-000454|FORM-000459' = @{ decision='registered-intimate-form'; referent='NOM-000454'; english="Ru'er"; family='zhou-ru-family-vocative'; note='Keep the local family diminutive; do not replace 周茹 with it or import Li Muwan.' }
    'NOM-000566|FORM-000289' = @{ decision='registered-title-form'; referent='NOM-000566'; english='Commander Yao'; family='yao-xixue-office-address'; note='姚统领 is a role address in this scene, not part of Yao Xixue.' }
    'NOM-000629|FORM-000292' = @{ decision='registered-intimate-form'; referent='NOM-000629'; english="Juan'er"; family='hu-juan-vocative'; note='Affectionate address to Hu Juan; keep the speaker relationship and do not alter Hu Juan.' }
    'NOM-000772|FORM-000320' = @{ decision='registered-epithet-form'; referent='NOM-000772'; english='Cold Phoenix'; family='yao-bingyun-epithet'; note='The local descriptor points to Yao Bingyun; do not turn it into a species or merge it with the three-phoenix group.' }
    'NOM-000951|FORM-000529' = @{ decision='different-person-form'; referent=$null; english=$null; family='sun-yun-vs-xu-yun'; note='许芸 is a different disciple; the action and location distinguish her from 孙芸.' }
    'NOM-000969|FORM-000423' = @{ decision='registered-intimate-form'; referent='NOM-000969'; english="Yue'er"; family='li-qianmei-father-address'; note='The local intimate address from her father; do not identify her as Li Qianmei before the source does.' }
    'NOM-000969|FORM-000536' = @{ decision='registered-name-form'; referent='NOM-000969'; english='Lan Yue'; family='li-qianmei-amnesiac-name'; note='Use as the locally stated name in the amnesia scene; do not backfill Li Qianmei into earlier speech.' }
    'NOM-001632|FORM-000101' = @{ decision='registered-expanded-name-form'; referent='NOM-001632'; english='Dao Yi Li Guang'; family='li-guang-prefixed-form'; note='Retain the uncertain prefix by its source form; Li Guang remains the personal-name component.' }
    'NOM-001632|FORM-000102' = @{ decision='registered-expanded-name-form'; referent='NOM-001632'; english='Dao Ji Li Guang'; family='li-guang-prefixed-form'; note='Preserve this local graph variant; do not normalize the uncertain prefix.' }
    'NOM-001632|FORM-000103' = @{ decision='registered-expanded-name-form'; referent='NOM-001632'; english='Dao Yi Li Guang'; family='li-guang-prefixed-form'; note='Preserve this local graph variant; do not normalize the uncertain prefix.' }
    'NOM-001847|FORM-000203' = @{ decision='registered-epithet-form'; referent='NOM-001847'; english='Hunchback Meng'; family='meng-qingfan-epithet'; note='Retain the local epithet and speaker stance; do not treat it as the personal given name.' }
    'NOM-001847|FORM-000271' = @{ decision='registered-title-form'; referent='NOM-001847'; english='Lord of the Poison Demon Palace'; family='meng-qingfan-office'; note='Translate the local office title separately from Meng Qingfan.' }
    'NOM-001997|FORM-000254' = @{ decision='registered-title-form'; referent='NOM-001997'; english='Elder Sun'; family='sun-dazhu-title'; note='Use only where the local action chain supports this title link; identical titles elsewhere are not automatically this person.' }
}

function Get-NeighborChar($row, [bool]$before) {
    $text = [string]$row.passage_text_zh_critical
    if ($before) {
        $index = [int]$row.span_0_based[0] - 1
    } else {
        $index = [int]$row.span_0_based[1]
    }
    if ($index -lt 0 -or $index -ge $text.Length) { return '' }
    return $text.Substring($index, 1)
}

function Get-UnitNumber($row) {
    if ($row.source_metadata.source_unit_ordinal) { return [int]$row.source_metadata.source_unit_ordinal }
    if ($row.source_unit_id -match 'SU-(\d+)') { return [int]$Matches[1] }
    return -1
}

$mapRows = [System.Collections.Generic.List[object]]::new()
foreach ($row in $candidateRows) {
    $item = $namingById[$row.item_id]
    $unitNumber = Get-UnitNumber $row
    $decision = 'actual-person-name-use'
    $referent = $row.item_id
    $rendering = $item.candidate
    $family = 'canonical:' + $row.item_id
    $ruleId = 'READ-CURRENT-ALL-LOCAL-CONTEXT'
    $note = 'The exact personal-name surface is mapped to this item after reading its full critical paragraph or title context.'

    $registeredRole = @($row.surface_roles | Where-Object { $_.role -eq 'registered-form' }) | Select-Object -First 1
    if ($registeredRole) {
        $formKey = $row.item_id + '|' + $registeredRole.form_id
        if (-not $formPlans.ContainsKey($formKey)) { throw "No use adaptation for registered form $formKey at $($row.anchor)." }
        $plan = $formPlans[$formKey]
        $decision = $plan.decision
        $referent = $plan.referent
        $rendering = $plan.english
        $family = $plan.family
        $ruleId = $registeredRole.form_id
        $note = $plan.note

        if ($row.item_id -eq 'NOM-000969' -and $registeredRole.form_id -eq 'FORM-000536' -and (Get-NeighborChar $row $false) -eq '木') {
            $decision = 'lexical-substring-not-name-form'
            $referent = $null
            $rendering = $null
            $ruleId = 'BLUE-MOON-WOOD-SUBSTRING'
            $note = '蓝月 is part of the material name 蓝月木 here, not a local name of Li Qianmei.'
        }

        if ($row.item_id -eq 'NOM-001997' -and $registeredRole.form_id -eq 'FORM-000254') {
            if ((Get-NeighborChar $row $true) -eq '公') {
                $decision = 'lexical-substring-not-name'
                $referent = $null
                $rendering = $null
                $ruleId = 'GONGSUN-ELDER-SUBSTRING'
                $note = 'The match is the final two characters of 公孙长老, not 孙长老.'
            } elseif ($unitNumber -eq 204 -or ($unitNumber -ge 479 -and $unitNumber -le 484) -or $unitNumber -eq 981) {
                $decision = 'different-sun-elder-title'
                $referent = $null
                $rendering = 'Elder Sun'
                $ruleId = 'OTHER-SUN-ELDER-LOCAL-CHAIN'
                $note = 'This title belongs to a separate elder in the local scene; do not join him to Sun Dazhu by title alone.'
            } elseif ($unitNumber -ge 12 -and $unitNumber -le 18) {
                $decision = 'registered-title-form'
                $referent = 'NOM-001997'
                $rendering = 'Elder Sun'
                $ruleId = 'SUN-DAZHU-EARLY-TITLE'
                $note = 'The Hengyue garden, discipleship, and action chain identify Sun Dazhu.'
            } elseif ($unitNumber -eq 650) {
                $decision = 'registered-title-form'
                $referent = 'NOM-001997'
                $rendering = 'Elder Sun'
                $ruleId = 'SUN-DAZHU-LATER-TITLE'
                $note = 'The transaction and confrontation sequence is retained as a later local use of this form; 孙某人 remains self-reference, not a new canonical form.'
            } else {
                throw "Unadjudicated 孙长老 location at $($row.anchor)."
            }
        }
    }

    if ($row.item_id -eq 'NOM-000106' -or $row.item_id -eq 'NOM-000266') {
        if ($unitNumber -eq 49 -or $unitNumber -eq 50) {
            $decision = if ($row.item_id -eq 'NOM-000106') { 'actual-person-name-use' } else { 'other-xu-mu-namesake' }
            $referent = if ($row.item_id -eq 'NOM-000106') { 'NOM-000106' } else { 'NOM-000106' }
            $rendering = 'Xu Mu'
            $family = 'xu-mu-xuandao-contestant'
            $ruleId = 'HN-USE-XUMU-EARLY-CONTESTANT'
            $note = 'The Xuan Dao Sect contestant; the matching NOM-000266 row is a different person with the same written name.'
        } elseif ($unitNumber -eq 143) {
            $decision = if ($row.item_id -eq 'NOM-000266') { 'actual-person-name-use' } else { 'other-xu-mu-namesake' }
            $referent = 'NOM-000266'
            $rendering = 'Xu Mu'
            $family = 'xu-mu-inn-cultivator'
            $ruleId = 'HN-USE-XUMU-INN-CULTIVATOR'
            $note = 'The separately introduced inn cultivator; do not merge with the contestant.'
        } elseif ($row.anchor -eq 'SU-001252-P0005') {
            $decision = 'lexical-cross-boundary-not-name'
            $referent = $null
            $rendering = $null
            $family = 'xu-mu-cross-boundary-false-hit'
            $ruleId = 'HN-USE-XUMU-NONNAME-ALLOW-MU'
            $note = 'The match crosses 允许 and 木冰眉; it is not the name 许木.'
        } else {
            $decision = 'wang-lin-alias-route-boundary'
            $referent = 'NOM-000005'
            $rendering = $null
            $family = 'xu-mu-wang-lin-alias-boundary'
            $ruleId = if ($unitNumber -eq 646) { 'HN-USE-XUMU-WANGLIN-INITIAL-ALIAS' } else { 'XUMU-ALIAS-BOUNDARY-READ' }
            $note = 'This is the locally adopted Wang Lin identity 许木. Keep the Xu Mu candidate visible as route evidence; positive adaptation belongs to the Wang Lin use stream.'
        }
    }

    if ($row.item_id -eq 'NOM-001091' -or $row.item_id -eq 'NOM-002415') {
        if ($yuFalseAnchors.Contains($row.anchor)) {
            $decision = 'lexical-substring-not-name'
            $referent = $null
            $rendering = $null
            $family = 'yu-fei-lexical-false-hit'
            $ruleId = 'HN-USE-YUFEI-NONNAME'
            $note = 'This is one of the four inherited ordinary-phrase matches, not either person named Yu Fei.'
        } elseif ($yuEarlyUnits.Contains($row.source_unit_id)) {
            $actualId = 'NOM-002415'
            $decision = if ($row.item_id -eq $actualId) { 'actual-person-name-use' } else { 'other-yu-fei-namesake' }
            $referent = $actualId
            $rendering = 'Yu Fei'
            $family = 'yu-fei-kill-attendant'
            $ruleId = 'HN-USE-YUFEI-KILL-ATTENDANT'
            $note = 'The early Shayu Realm attendant; distinct from the later Shalei Clan person.'
        } elseif ($yuLaterUnits.Contains($row.source_unit_id)) {
            $actualId = 'NOM-001091'
            $decision = if ($row.item_id -eq $actualId) { 'actual-name-use-with-assumed-body-identity' } else { 'other-yu-fei-namesake' }
            $referent = $actualId
            $rendering = 'Yu Fei'
            $family = 'yu-fei-shalei-body'
            $ruleId = 'HN-USE-YUFEI-SHANLEI-BODY'
            $note = 'The later unrelated Shalei Clan person; Wang Lin occupying the body does not merge the two people.'
        } else {
            throw "Unadjudicated 于非 location at $($row.anchor)."
        }
    }

    if ($row.item_id -eq 'NOM-001553' -or $row.item_id -eq 'NOM-001622') {
        if ($zhouEarlyUnits.Contains($row.source_unit_id)) {
            $actualId = 'NOM-001553'
            $decision = if ($row.item_id -eq $actualId) { 'actual-person-name-use' } else { 'other-zhou-jin-namesake' }
            $referent = $actualId
            $rendering = 'Zhou Jin'
            $family = 'zhou-jin-battle-god-hall'
            $ruleId = 'HN-USE-ZHOUJIN-BATTLE-GOD-HALL'
            $note = 'The Battle God Hall cultivator in the Fengluan dispute; distinct from the later Fengtian Wolf Clan elder.'
        } elseif ($zhouLaterUnits.Contains($row.source_unit_id)) {
            $actualId = 'NOM-001622'
            $decision = if ($row.item_id -eq $actualId) { 'actual-person-name-use' } else { 'other-zhou-jin-namesake' }
            $referent = $actualId
            $rendering = 'Zhou Jin'
            $family = 'zhou-jin-wolf-clan'
            $ruleId = 'HN-USE-ZHOUJIN-WOLF-CLAN'
            $note = 'The later Fengtian Wolf Clan elder; at SU-001607-P0005 the local 周瑾/周进 variation is retained without Chinese correction.'
        } else {
            throw "Unadjudicated 周瑾 location at $($row.anchor)."
        }
    }

    if ($row.item_id -eq 'NOM-000085' -and $row.anchor -in @('SU-000125-P0044','SU-001734-P0034')) {
        $decision = 'lexical-description-not-name'
        $referent = $null
        $rendering = $null
        $family = 'liu-mei-eyebrow-description'
        $ruleId = 'LIU-MEI-DESCRIPTIVE-USE'
        $note = '柳眉如烟 describes eyebrows in the local simile; it is not the character Liu Mei.'
    }

    if ($row.item_id -eq 'NOM-000725' -and (Get-NeighborChar $row $false) -eq '封') {
        $decision = 'nested-other-full-name-not-li-yuan'
        $referent = 'NOM-000464'
        $rendering = 'Li Yuanfeng'
        $family = 'li-yuanfeng-nested-substring'
        $ruleId = 'LI-YUAN-NESTED-IN-LI-YUANFENG'
        $note = 'The indexed 李元 is nested inside the complete name 李元封; do not create a short-name use.'
    }

    if ($row.item_id -eq 'NOM-000530' -and (Get-NeighborChar $row $false) -eq '山') {
        $decision = 'nested-other-full-name-not-sun-yun'
        $referent = $null
        $rendering = $null
        $family = 'sun-yunshan-nested-substring'
        $ruleId = 'SUN-YUN-NESTED-IN-SUN-YUNSHAN'
        $note = 'The surface belongs to 孙云山, not the earlier person 孙云.'
    }

    if ($row.item_id -eq 'NOM-000817') {
        if ($row.source_unit_id -in @('SU-000904','SU-000905','SU-000906')) {
            $decision = 'actual-person-name-use'
            $referent = 'NOM-000817'
            $rendering = 'Zhou Tian'
            $family = 'zhou-tian-soul-servant'
            $ruleId = 'ZHOU-TIAN-SOUL-SERVANT-ARC'
            $note = 'The self-identified soul-servant in the attack and defeat sequence; chapter headings in these units identify this person.'
        } elseif ((Get-NeighborChar $row $false) -eq '子') {
            $decision = 'other-person-or-title-not-zhou-tian'
            $referent = $null
            $rendering = $null
            $family = 'zhou-tianzi-other-elder-title'
            $ruleId = 'ZHOU-TIANZI-NOT-SOUL-SERVANT'
            $note = '周天子 is a separate local elder/title chain, not the dead soul-servant 周天.'
        } else {
            $decision = 'lexical-cultivation-or-scene-phrase'
            $referent = $null
            $rendering = $null
            $family = 'zhou-tian-ordinary-cycle-or-surroundings'
            $ruleId = 'ZHOU-TIAN-LEXICAL-EXCLUSION'
            $note = 'The local phrase means a cultivation cycle or the surrounding sky/heavens; it is not a person name.'
        }
    }

    $readingState = 'new-body-paragraph-read'
    if ($row.source_kind -eq 'source-unit-heading') { $readingState = 'new-title-metadata-read' }
    if (($row.item_id -in @('NOM-001091','NOM-002415') -and ($yuFalseAnchors.Contains($row.anchor) -or $yuEarlyUnits.Contains($row.source_unit_id) -or $yuLaterUnits.Contains($row.source_unit_id))) -or
        ($row.item_id -in @('NOM-001553','NOM-001622') -and ($zhouEarlyUnits.Contains($row.source_unit_id) -or $zhouLaterUnits.Contains($row.source_unit_id))) -or
        (($row.item_id -eq 'NOM-000106' -or $row.item_id -eq 'NOM-000266') -and ($unitNumber -in @(49,50,143,646) -or $row.anchor -eq 'SU-001252-P0005'))) {
        $readingState = 'inherited-locked-reading'
    }

    $mapRows.Add([ordered]@{
        schema = 'm3-han-n4-use-map-row-v1'
        candidate_id = $row.candidate_id
        item_id = $row.item_id
        item_surface_zh = $item.item_surface_zh
        n3_candidate = $item.candidate
        n3_proposal_status = $item.n3.proposal_status
        source_kind = $row.source_kind
        source_unit_id = $row.source_unit_id
        anchor = $row.anchor
        span_0_based = @($row.span_0_based)
        surface = $row.surface
        surface_roles = @($row.surface_roles)
        source_unit_ordinal = $unitNumber
        source_unit_title_zh = $row.source_metadata.source_unit_title_zh
        volume_title_zh = $row.source_metadata.volume_title_zh
        reading_state = $readingState
        disposition = $decision
        local_referent_item_id = $referent
        local_english_adaptation = $rendering
        use_family = $family
        decision_rule = $ruleId
        rationale = $note
    })
}

$outPath = Join-Path $job 'use-map.jsonl'
$lines = foreach ($entry in $mapRows) { $entry | ConvertTo-Json -Depth 12 -Compress }
[System.IO.File]::WriteAllLines($outPath, $lines, [System.Text.UTF8Encoding]::new($false))

$actualBodyParagraphs = @($candidateRows | Where-Object { $_.source_kind -eq 'critical-paragraph' } | ForEach-Object { $_.paragraph_id } | Sort-Object -Unique)
$inheritedBodyParagraphs = @($mapRows | Where-Object { $_.reading_state -eq 'inherited-locked-reading' -and $_.source_kind -eq 'critical-paragraph' } | ForEach-Object { $_.anchor } | Sort-Object -Unique)
$decisionCounts = @($mapRows | Group-Object -Property { $_['disposition'] } | Sort-Object Name | ForEach-Object { [pscustomobject]@{ disposition=$_.Name; rows=$_.Count } })
$itemCounts = @($mapRows | Group-Object -Property { $_['item_id'] } | Sort-Object Name | ForEach-Object { [pscustomobject]@{ item_id=$_.Name; rows=$_.Count } })
$summary = [ordered]@{
    schema = 'm3-han-n4-use-map-build-summary-v1'
    scope_count = 56
    exact_candidate_rows = $mapRows.Count
    title_rows = @($candidateRows | Where-Object { $_.source_kind -eq 'source-unit-heading' }).Count
    body_candidate_rows = @($candidateRows | Where-Object { $_.source_kind -eq 'critical-paragraph' }).Count
    unique_candidate_body_paragraphs = $actualBodyParagraphs.Count
    distinct_body_anchors_with_inherited_mappings = $inheritedBodyParagraphs.Count
    inherited_map_rows = @($mapRows | Where-Object { $_.reading_state -eq 'inherited-locked-reading' }).Count
    dispositions = $decisionCounts
    rows_by_item = $itemCounts
    map_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $outPath).Hash
}
$summary | ConvertTo-Json -Depth 10
