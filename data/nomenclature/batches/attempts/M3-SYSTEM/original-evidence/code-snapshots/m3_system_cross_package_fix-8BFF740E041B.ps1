$ErrorActionPreference = 'Stop'

$path = Join-Path $PSScriptRoot '..\data\nomenclature\discovery\m3-system-rendering-production-v1.jsonl'
$rows = [System.Collections.Generic.List[object]]::new()
foreach ($line in [System.IO.File]::ReadAllLines((Resolve-Path -LiteralPath $path))) {
    $rows.Add(($line | ConvertFrom-Json -Depth 100))
}

function Replace-InRecord([object]$record, [string]$old, [string]$new) {
    $json = $record | ConvertTo-Json -Depth 100 -Compress
    return (($json.Replace($old, $new)) | ConvertFrom-Json -Depth 100)
}

$formationRule = 'Formation is the default constructed spatial system; Array is a contrasting technical route, while Domain, Wheel, and Mirror remain only when the source names that morphology.'
$luotianRule = 'Retain 罗天 as the single toponymic root Luotian wherever M2 identifies the star domain, its people, reputation, or a formation laid by its cultivators; do not decompose it as All-Heaven.'
$daoguRule = 'Retain 道古 as the single ethnonym Daogu wherever M2 identifies the lineage, clan, polity, bloodline, body, inherited force, or lineage technique; do not decompose it as Ancient Dao.'
$qiRule = 'Original Spirit, Spiritual Perception, soul, hun/po, numinous ling, and qi remain separate lexical roots and may not be globally interchanged.'
$techniqueRule = 'Use Art for a performed technique, Method for a practice protocol, Formula for a jue root, and a capacity noun for persistent perception or force; preserve named imagery.'
$sevenHuedRule = 'Use Seven-Hued as the controlled 七彩 modifier across titles, realms, techniques, places, artifacts, and named living things; Seven-Colored remains a rejected comparison, not a free variant.'
$tianniuRule = 'Retain 天牛 as the single proper root Tianniu for the celestial being, its soul, derived continent, factional objects, and offices; do not alternate with Heavenly Bull once the owner family is established.'
$ancientGodRule = 'Use the open proper compound Ancient God for the 古神 people and its attributive derivatives; do not hyphenate the controlled ethnonym merely because it modifies another noun.'
$thunderImmortalRule = 'Use the open proper compound Thunder Immortal for the 雷仙 office, order, hall, envoy, title, and formation family; do not alternate with Thunder-Immortal.'

for ($index = 0; $index -lt $rows.Count; $index++) {
    $record = $rows[$index]
    if ($record.item_id -eq 'NOM-000053') {
        $record = Replace-InRecord $record 'Qi-Condensation-Stage' 'Qi-Condensation'
        $record = Replace-InRecord $record 'Qi Condensation Stages' 'Qi Condensations'
        $record = Replace-InRecord $record 'Qi Condensation Stage' 'Qi Condensation'
        $record.selected_strategy = 'frozen-owner canonical with source-side stage derivative'
        $record.owner_profile.grammatical_derivatives = [pscustomobject]@{
            canonical_singular = 'Qi Condensation'
            controlled_plural = 'Qi Condensations'
            attributive_form = 'Qi-Condensation'
            verb_frame = 'enter or reach Qi Condensation'
            stage_or_member_frame = 'the Qi Condensation stage; a Qi Condensation cultivator'
            derivation_rule = 'NOM-000053 is the frozen explicit-realm-form variant of NOM-000052/TERM-0005. Its canonical English remains Qi Condensation; source-side 期 may be realized contextually as lowercase stage, but may not create a second owner or preferred form.'
        }
        $record.candidates = @(
            [pscustomobject]@{
                english_form = 'Qi Condensation'
                strategy = 'frozen-owner canonical with source-side stage derivative'
                disposition = 'selected'
                strengths = 'Preserves frozen TERMVAR-0001 and keeps NOM-000052 凝气 and NOM-000053 凝气期 under one canonical realm owner; contextual prose may still say the Qi Condensation stage.'
                risks = 'The source-side 期 is not visible in the standalone canonical label, so the contextual derivative must be applied deliberately when syntax requires it.'
            },
            [pscustomobject]@{
                english_form = 'Qi Condensation Stage'
                strategy = 'explicit-stage contextual derivative'
                disposition = 'rejected-as-separate-canonical'
                strengths = 'Makes 期 explicit and reads naturally when the phrase functions as a common-noun stage expression.'
                risks = 'As a second preferred owner form it violates the frozen term-variant contract; it is licensed only as a contextual derivative, not the canonical rendering.'
            },
            [pscustomobject]@{
                english_form = 'Condensation of Qi'
                strategy = 'analytical inversion control'
                disposition = 'rejected-control'
                strengths = 'Preserves the qi and condensation components in transparent English.'
                risks = 'Breaks the established ladder cadence and the shared canonical owner fixed for 凝气/凝气期.'
            }
        )
        $record.n3_seven_dimensional_judgment.semantic.verdict = 'pass-with-frozen-owner-correction'
        $record.n3_seven_dimensional_judgment.semantic.judgment = 'Qi Condensation is the canonical rendering for NOM-000053 because frozen TERMVAR-0001 makes 凝气期 an explicit-realm-form variant of TERM-0005/NOM-000052. The Chinese suffix 期 remains meaningful but is expressed only by the contextual derivative the Qi Condensation stage.'
        $record.n3_seven_dimensional_judgment.ecological.verdict = 'pass-with-frozen-owner-correction'
        $record.n3_seven_dimensional_judgment.ecological.judgment = 'The item shares the Qi Condensation owner and ladder slot with NOM-000052. It may not create a second Stage owner; early, middle, and late uses must distinguish canonical lookup from contextual English syntax.'
        $record.n3_seven_dimensional_judgment.sound.judgment = 'The canonical Qi Condensation has two lexical beats and approximately five syllables, exactly matching its frozen owner. The optional lowercase stage is outside the preferred label and follows only when the sentence calls for it.'
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.lexical_beats = 2
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.approximate_syllables = 5
        $record.n3_seven_dimensional_judgment.morphology.verdict = 'pass-with-contextual-derivative'
        $record.n3_seven_dimensional_judgment.morphology.judgment = 'Condensation is the canonical head shared with NOM-000052. Source-side 期 licenses lowercase stage as a syntactic gloss or derivative, never as a distinct canonical head.'
        $record.n3_seven_dimensional_judgment.morphology.head = 'Condensation'
        $record.n3_seven_dimensional_judgment.derivation.forms = $record.owner_profile.grammatical_derivatives
        $record.n4_family_and_back_substitution.ladder_profile.parent_selected = 'Qi Condensation'
        foreach ($phase in @('early', 'middle', 'late')) {
            $record.n4_family_and_back_substitution.early_middle_late.$phase.test_rendering = 'Resolve NOM-000053 to canonical Qi Condensation; add lowercase stage only as contextual English syntax for source-side 期, never as a separate owner.'
            $record.n4_family_and_back_substitution.early_middle_late.$phase.producer_result = 'pass-provisional under frozen TERMVAR-0001; canonical owner shared with NOM-000052 and explicit-stage morphology retained contextually'
        }
        $record.n4_family_and_back_substitution.producer_result = 'pass-provisional after frozen-owner correction; NOM-000052 and NOM-000053 share canonical Qi Condensation, with 期 documented as a contextual stage derivative'
        $record.focus_review = $true
        $record.focus_review_reasons = @('Frozen TERMVAR-0001 requires this explicit-realm-form item to share TERM-0005 and canonical Qi Condensation with NOM-000052; the former separate Qi Condensation Stage selection was withdrawn.')
        $record.remaining_risk = 'Counter-review must check every use of 凝气期 for whether English syntax needs lowercase stage while preserving the single canonical owner and lookup form.'
        $rows[$index] = $record
    }
    elseif ($record.item_id -eq 'NOM-000493') {
        $record = Replace-InRecord $record 'Ancient-God' 'Ancient God'
        $record.selected_strategy = 'controlled-ethnonym qi compound'
        $record.owner_profile.secondary_family_ids = @('FAM-M3-07-TECHNIQUES-ABILITIES', 'ethnonym.ancient-god')
        $record.owner_profile.forbidden_near_synonyms += @('Ancient-God as a competing spelling of the controlled ethnonym', 'generic divine energy for Ancient God qi')
        $record.candidates = @(
            [pscustomobject]@{
                english_form = 'Ancient God Qi'
                strategy = 'controlled-ethnonym qi compound'
                disposition = 'selected'
                strengths = 'Preserves the open Ancient God ethnonym used across packages and the distinct qi root fixed by the spirit/soul/qi system.'
                risks = 'Readers must not interpret God as a generic divinity or Qi as undifferentiated magical energy.'
            },
            [pscustomobject]@{
                english_form = 'Qi of an Adult Ancient God'
                strategy = 'anchor-explicit descriptive alternative'
                disposition = 'rejected-control'
                strengths = 'Makes the locked anchor requirement for an adult Ancient God explicit.'
                risks = 'Over-specifies one acquisition context and is too long for the canonical recurring owner.'
            }
        )
        $record.n3_seven_dimensional_judgment.semantic.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.semantic.judgment = 'Ancient God Qi is assigned only to NOM-000493. M2 identifies qi taken from an adult Ancient God, so Ancient God is the controlled ethnonym and Qi remains the distinct system substance.'
        $record.n3_seven_dimensional_judgment.ecological.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.ecological.judgment = 'The form participates in FAM-M3-04-SPIRIT-SOUL-QI, FAM-M3-07-TECHNIQUES-ABILITIES, and ethnonym.ancient-god. The open Ancient God root must match people, inheritance, artifacts, and places across packages.'
        $existingContracts = @($record.n3_seven_dimensional_judgment.ecological.family_contracts)
        $record.n3_seven_dimensional_judgment.ecological.family_contracts = @($existingContracts + [pscustomobject]@{ family_id = 'ethnonym.ancient-god'; label = 'Ancient God people and derivatives'; rule = $ancientGodRule })
        $record.n3_seven_dimensional_judgment.morphology.judgment = 'Qi is the head. Ancient God remains an open, capitalized proper compound before that head; a hyphen would create a competing spelling of the controlled ethnonym.'
        $record.n3_seven_dimensional_judgment.false_association.forbidden_near_synonyms = $record.owner_profile.forbidden_near_synonyms
        $record.n3_seven_dimensional_judgment.derivation.forms = $record.owner_profile.grammatical_derivatives
        $record.n4_family_and_back_substitution.family_ids = @('FAM-M3-04-SPIRIT-SOUL-QI', 'FAM-M3-07-TECHNIQUES-ABILITIES', 'ethnonym.ancient-god')
        $record.n4_family_and_back_substitution.root_lexeme_constraints = @($record.n4_family_and_back_substitution.root_lexeme_constraints + $ancientGodRule)
        foreach ($phase in @('early', 'middle', 'late')) {
            $record.n4_family_and_back_substitution.early_middle_late.$phase.family_assertion += "; $ancientGodRule"
        }
        $record.n4_family_and_back_substitution.producer_result = 'pass-provisional after cross-package correction; Ancient God is an open ethnonym and qi remains the controlled substance root'
        $record.focus_review = $true
        $record.focus_review_reasons = @('Cross-package N4 audit removed the competing Ancient-God hyphen and bound the item to the open Ancient God ethnonym family.')
        $record.remaining_risk = 'Counter-review must preserve the adult-source condition where relevant without turning it into part of every canonical occurrence.'
        $rows[$index] = $record
    }
    elseif ($record.item_id -eq 'NOM-000748') {
        $record = Replace-InRecord $record 'Thunder-Immortal' 'Thunder Immortal'
        $record.selected_strategy = 'controlled-title-root formation compound'
        $record.owner_profile.secondary_family_ids = @('FAM-M3-06-IMMORTAL-DEMON-BUDDHA', 'title.thunder-immortal')
        $record.owner_profile.forbidden_near_synonyms += @('Thunder-Immortal as a competing spelling', 'lightning immortal as an untracked synonym')
        $record.candidates = @(
            [pscustomobject]@{
                english_form = 'Great Thunder Immortal Formation'
                strategy = 'controlled-title-root formation compound'
                disposition = 'selected'
                strengths = 'Keeps the open Thunder Immortal root aligned with the Hall, Order, Envoy, and personal title while retaining Great Formation morphology.'
                risks = 'The open compound requires consistent capitalization so Thunder does not appear to modify the formation independently.'
            },
            [pscustomobject]@{
                english_form = 'Great Formation of the Thunder Immortals'
                strategy = 'explicit-genitive alternative'
                disposition = 'rejected-control'
                strengths = 'Makes institutional affiliation explicit and avoids modifier ambiguity.'
                risks = 'Introduces a plural group not proved by the M2 owner and loses the compact named-formation cadence.'
            }
        )
        $record.n3_seven_dimensional_judgment.semantic.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.semantic.judgment = 'Great Thunder Immortal Formation is assigned only to NOM-000748. M2 establishes a named formation, while the 雷仙 modifier belongs to the same Thunder Immortal title/institution family as the Hall, Order, and Envoy.'
        $record.n3_seven_dimensional_judgment.ecological.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.ecological.judgment = 'The form participates in FAM-M3-09-FORMATION-ARRAYS, FAM-M3-06-IMMORTAL-DEMON-BUDDHA, and title.thunder-immortal. The open title root must remain stable across packages.'
        $existingContracts = @($record.n3_seven_dimensional_judgment.ecological.family_contracts)
        $record.n3_seven_dimensional_judgment.ecological.family_contracts = @($existingContracts + [pscustomobject]@{ family_id = 'title.thunder-immortal'; label = 'Thunder Immortal title and institutional derivatives'; rule = $thunderImmortalRule })
        $record.n3_seven_dimensional_judgment.morphology.judgment = 'Formation is the head; Great scopes over the named formation, and Thunder Immortal remains an open proper compound before the head.'
        $record.n3_seven_dimensional_judgment.false_association.forbidden_near_synonyms = $record.owner_profile.forbidden_near_synonyms
        $record.n3_seven_dimensional_judgment.derivation.forms = $record.owner_profile.grammatical_derivatives
        $record.n4_family_and_back_substitution.family_ids = @('FAM-M3-09-FORMATION-ARRAYS', 'FAM-M3-06-IMMORTAL-DEMON-BUDDHA', 'title.thunder-immortal')
        $record.n4_family_and_back_substitution.root_lexeme_constraints = @($record.n4_family_and_back_substitution.root_lexeme_constraints + $thunderImmortalRule)
        foreach ($phase in @('early', 'middle', 'late')) {
            $record.n4_family_and_back_substitution.early_middle_late.$phase.family_assertion += "; $thunderImmortalRule"
        }
        $record.n4_family_and_back_substitution.producer_result = 'pass-provisional after cross-package correction; Thunder Immortal is the open controlled title root and Formation remains the construction head'
        if ($record.focus_review_reasons -notcontains 'Cross-package N4 audit removed the competing Thunder-Immortal hyphen and bound the formation to the open Thunder Immortal family.') {
            $record.focus_review_reasons += 'Cross-package N4 audit removed the competing Thunder-Immortal hyphen and bound the formation to the open Thunder Immortal family.'
        }
        $record.remaining_risk = 'Only one exact surface occurrence is available; counter-review must confirm institutional affiliation without inferring a plural order from the compound.'
        $rows[$index] = $record
    }
    elseif ($record.item_id -eq 'NOM-001303') {
        $record = Replace-InRecord $record 'Seven-Colored' 'Seven-Hued'
        $record.selected_strategy = 'controlled-seven-hued ordeal label'
        $record.owner_profile.secondary_family_ids = @('lexeme.seven-hued')
        $record.owner_profile.forbidden_near_synonyms += @('Seven-Colored as a competing 七彩 family root', 'rainbow as an automatic replacement')
        $record.candidates = @(
            [pscustomobject]@{
                english_form = 'Seven-Hued Tribulation'
                strategy = 'controlled-seven-hued ordeal label'
                disposition = 'selected'
                strengths = 'Keeps the 七彩 force aligned with its cross-package title, realm, artifact, and technique family while preserving the ordeal head.'
                risks = 'Hued is literary and slightly marked, so it must remain a stable proper-family modifier rather than sporadic ornament.'
            },
            [pscustomobject]@{
                english_form = 'Seven-Colored Tribulation'
                strategy = 'transparent color alternative'
                disposition = 'rejected-control'
                strengths = 'Immediately transparent and semantically close to the color component.'
                risks = 'Breaks the controlled Seven-Hued family now used across the related titles, places, artifacts, and living names.'
            }
        )
        $record.n3_seven_dimensional_judgment.semantic.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.semantic.judgment = 'Seven-Hued Tribulation is assigned only to NOM-001303. M2 identifies a tribulation driven by the 七彩 force, so the modifier follows the same Seven-Hued root as the associated cross-package family.'
        $record.n3_seven_dimensional_judgment.ecological.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.ecological.judgment = 'The form participates in FAM-M3-02-REALM-LADDER and lexeme.seven-hued. Tribulation remains the ordeal head; Seven-Hued is invariant across related owners.'
        $existingContracts = @($record.n3_seven_dimensional_judgment.ecological.family_contracts)
        $record.n3_seven_dimensional_judgment.ecological.family_contracts = @($existingContracts + [pscustomobject]@{ family_id = 'lexeme.seven-hued'; label = 'Seven-Hued 七彩 force and derivatives'; rule = $sevenHuedRule })
        $record.n3_seven_dimensional_judgment.false_association.forbidden_near_synonyms = $record.owner_profile.forbidden_near_synonyms
        $record.n3_seven_dimensional_judgment.derivation.forms = $record.owner_profile.grammatical_derivatives
        $record.n4_family_and_back_substitution.family_ids = @('FAM-M3-02-REALM-LADDER', 'lexeme.seven-hued')
        $record.n4_family_and_back_substitution.root_lexeme_constraints = @($record.n4_family_and_back_substitution.root_lexeme_constraints + $sevenHuedRule)
        foreach ($phase in @('early', 'middle', 'late')) {
            $record.n4_family_and_back_substitution.early_middle_late.$phase.family_assertion += "; $sevenHuedRule"
        }
        $record.n4_family_and_back_substitution.producer_result = 'pass-provisional after cross-package correction; Seven-Hued is the controlled 七彩 modifier and Tribulation is the ordeal head'
        if ($record.focus_review_reasons -notcontains 'Cross-package N4 audit replaced Seven-Colored with the controlled Seven-Hued family root.') {
            $record.focus_review_reasons += 'Cross-package N4 audit replaced Seven-Colored with the controlled Seven-Hued family root.'
        }
        $record.remaining_risk = 'Only one exact occurrence is available; counter-review must confirm that the 七彩 force family, not a generic rainbow image, owns the modifier.'
        $rows[$index] = $record
    }
    elseif ($record.item_id -eq 'NOM-001352') {
        $record = Replace-InRecord $record 'Heavenly-Bull' 'Tianniu'
        $record.selected_strategy = 'proper-root soul compound'
        $record.owner_profile.secondary_family_ids = @('proper.tianniu')
        $record.owner_profile.forbidden_near_synonyms += @('Heavenly Bull as a competing translation of the Tianniu proper root', 'generic beast soul')
        $record.candidates = @(
            [pscustomobject]@{
                english_form = 'Tianniu Soul'
                strategy = 'proper-root soul compound'
                disposition = 'selected'
                strengths = 'Preserves the Tianniu proper root shared by the celestial being, province, bead, and servant title while retaining Soul as the controlled substance/identity head.'
                risks = 'The retained proper root does not transparently explain the celestial-bull etymology; that belongs in contextual exposition, not the canonical name.'
            },
            [pscustomobject]@{
                english_form = 'Soul of the Celestial Bull'
                strategy = 'etymological descriptive alternative'
                disposition = 'rejected-control'
                strengths = 'Makes the M2 origin in the corpse of a bull from beyond the heavens explicit.'
                risks = 'Breaks the Tianniu family shared by the province and its derivatives and can misread a lexicalized proper being as a generic species.'
            }
        )
        $record.n3_seven_dimensional_judgment.semantic.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.semantic.judgment = 'Tianniu Soul is assigned only to NOM-001352. M2 binds the power to the named celestial being whose body becomes Tianniu Province, so 天牛 is a proper root rather than a freshly translated generic bull.'
        $record.n3_seven_dimensional_judgment.ecological.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.ecological.judgment = 'The form participates in FAM-M3-04-SPIRIT-SOUL-QI and proper.tianniu. Soul remains distinct from spirit or qi; Tianniu matches the province, bead, and servant family.'
        $existingContracts = @($record.n3_seven_dimensional_judgment.ecological.family_contracts)
        $record.n3_seven_dimensional_judgment.ecological.family_contracts = @($existingContracts + [pscustomobject]@{ family_id = 'proper.tianniu'; label = 'Tianniu being, soul, province, object, and office'; rule = $tianniuRule })
        $record.n3_seven_dimensional_judgment.sound.judgment = 'Tianniu Soul has two lexical beats and approximately four syllables. The retained proper root is compact enough for repeated battle narration while Soul carries the system distinction.'
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.lexical_beats = 2
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.approximate_syllables = 4
        $record.n3_seven_dimensional_judgment.morphology.judgment = 'Soul is the head and Tianniu is an invariant proper modifier. The etymological phrase celestial bull may explain the name but is not a competing canonical root.'
        $record.n3_seven_dimensional_judgment.false_association.forbidden_near_synonyms = $record.owner_profile.forbidden_near_synonyms
        $record.n3_seven_dimensional_judgment.derivation.forms = $record.owner_profile.grammatical_derivatives
        $record.n4_family_and_back_substitution.family_ids = @('FAM-M3-04-SPIRIT-SOUL-QI', 'proper.tianniu')
        $record.n4_family_and_back_substitution.root_lexeme_constraints = @($record.n4_family_and_back_substitution.root_lexeme_constraints + $tianniuRule)
        foreach ($phase in @('early', 'middle', 'late')) {
            $record.n4_family_and_back_substitution.early_middle_late.$phase.family_assertion += "; $tianniuRule"
        }
        $record.n4_family_and_back_substitution.producer_result = 'pass-provisional after cross-package correction; Tianniu is the proper family root and Soul remains the controlled system head'
        $record.focus_review = $true
        $record.focus_review_reasons = @('Cross-package N4 audit replaced Heavenly-Bull with the controlled Tianniu proper root shared by the being, province, bead, and servant title.')
        $record.remaining_risk = 'Counter-review must keep the celestial-bull etymology available in exposition without replacing the controlled Tianniu owner string.'
        $rows[$index] = $record
    }
    elseif ($record.item_id -eq 'NOM-001361') {
        $record = Replace-InRecord $record 'Seven-Colored' 'Seven-Hued'
        $record.selected_strategy = 'controlled-seven-hued numbered transformation family'
        $record.owner_profile.secondary_family_ids = @('lexeme.seven-hued')
        $record.owner_profile.forbidden_near_synonyms += @('Seven-Colored as a competing 七彩 family root', 'rainbow as an automatic replacement')
        $record.candidates = @(
            [pscustomobject]@{
                english_form = 'Three Seven-Hued Transformations'
                strategy = 'controlled-seven-hued numbered transformation family'
                disposition = 'selected'
                strengths = 'Preserves the threefold transformation mechanic and the Seven-Hued root shared by the related title, force, realm, and artifacts.'
                risks = 'The adjacent numerical ideas can feel dense; sentence rhythm must prevent Three and Seven from being misread as a single count.'
            },
            [pscustomobject]@{
                english_form = 'Three Transformations of the Seven Hues'
                strategy = 'expanded genitive alternative'
                disposition = 'rejected-control'
                strengths = 'Separates the three transformations from the seven hues and makes the number scopes explicit.'
                risks = 'Weakens the controlled Seven-Hued modifier and is too explanatory for a shouted technique name.'
            },
            [pscustomobject]@{
                english_form = 'Three Seven-Colored Transformations'
                strategy = 'transparent color alternative'
                disposition = 'rejected-control'
                strengths = 'Retains the original compact word order with a transparent color adjective.'
                risks = 'Breaks the cross-package Seven-Hued family and creates an uncontrolled synonym.'
            }
        )
        $record.n3_seven_dimensional_judgment.semantic.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.semantic.judgment = 'Three Seven-Hued Transformations is assigned only to NOM-001361. M2 establishes a threefold transformation system of the 七彩 force; Three scopes over transformations and Seven-Hued names the shared force family.'
        $record.n3_seven_dimensional_judgment.ecological.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.ecological.judgment = 'The form participates in FAM-M3-07-TECHNIQUES-ABILITIES and lexeme.seven-hued. Transformations remains the operative head and Seven-Hued is invariant across packages.'
        $existingContracts = @($record.n3_seven_dimensional_judgment.ecological.family_contracts)
        $record.n3_seven_dimensional_judgment.ecological.family_contracts = @($existingContracts + [pscustomobject]@{ family_id = 'lexeme.seven-hued'; label = 'Seven-Hued 七彩 force and derivatives'; rule = $sevenHuedRule })
        $record.n3_seven_dimensional_judgment.sound.judgment = 'Three Seven-Hued Transformations has four lexical beats and approximately nine syllables. Stress Three and Transformations so the two number-bearing modifiers do not collapse into one count.'
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.lexical_beats = 4
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.approximate_syllables = 9
        $record.n3_seven_dimensional_judgment.false_association.forbidden_near_synonyms = $record.owner_profile.forbidden_near_synonyms
        $record.n3_seven_dimensional_judgment.derivation.forms = $record.owner_profile.grammatical_derivatives
        $record.n4_family_and_back_substitution.family_ids = @('FAM-M3-07-TECHNIQUES-ABILITIES', 'lexeme.seven-hued')
        $record.n4_family_and_back_substitution.root_lexeme_constraints = @($record.n4_family_and_back_substitution.root_lexeme_constraints + $sevenHuedRule)
        foreach ($phase in @('early', 'middle', 'late')) {
            $record.n4_family_and_back_substitution.early_middle_late.$phase.family_assertion += "; $sevenHuedRule"
        }
        $record.n4_family_and_back_substitution.producer_result = 'pass-provisional after cross-package correction; Three and Seven-Hued retain separate scopes and Transformations remains the operative head'
        $record.focus_review = $true
        $record.focus_review_reasons = @('Cross-package N4 audit replaced Seven-Colored with the controlled Seven-Hued family root and retained separate scope for Three transformations.')
        $record.remaining_risk = 'Counter-review must test the cadence so Three and Seven are not misparsed while preserving the controlled Seven-Hued family.'
        $rows[$index] = $record
    }
    elseif ($record.item_id -eq 'NOM-001193') {
        $record = Replace-InRecord $record 'All-Heaven Mirror of Illusions' 'Luotian Mirrors of Illusion'
        $record = Replace-InRecord $record 'All-Heaven-Mirror-of-Illusion' 'Luotian-Mirror-of-Illusion'
        $record = Replace-InRecord $record 'All-Heaven Mirror of Illusion' 'Luotian Mirror of Illusion'
        $record.selected_strategy = 'toponym-root formation name'
        $record.owner_profile.owner_category = 'formations and arrays anchored to the Luotian domain'
        $record.owner_profile.secondary_family_ids = @('toponym.luotian')
        $record.owner_profile.forbidden_near_synonyms = @(
            'magic circle',
            'spell circle',
            'array for every zhen root without register review',
            'barrier for every formation',
            'domain for every formation',
            'All-Heaven for Luotian as a lexicalized domain name',
            'Luo Tian as an untracked split spelling'
        )
        $record.candidates = @(
            [pscustomobject]@{
                english_form = 'Luotian Mirror of Illusion'
                strategy = 'toponym-root formation name'
                disposition = 'selected'
                strengths = 'Preserves the Luotian domain root established across the world package while retaining the mirror morphology and illusion function fixed by M2.'
                risks = 'Readers meet Luotian as an in-world toponym, so the surrounding scene must carry the domain connection rather than replacing it with a transparent but false All-Heaven calque.'
            },
            [pscustomobject]@{
                english_form = 'Mirror of Illusion of the Luotian Domain'
                strategy = 'explicit-domain descriptive alternative'
                disposition = 'rejected-control'
                strengths = 'Makes the M2 relation to the Luotian cultivators explicit and preserves the mirror function.'
                risks = 'Too explanatory and rhythmically heavy for a formation name; it weakens the controlled Luotian root.'
            }
        )
        $record.n3_seven_dimensional_judgment.semantic.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.semantic.judgment = 'Luotian Mirror of Illusion is assigned only to NOM-001193. M2 identifies a mirror formation laid by Luotian cultivators, so 罗天 is the established domain root rather than the compositional phrase All-Heaven.'
        $record.n3_seven_dimensional_judgment.ecological.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.ecological.judgment = 'The form participates in FAM-M3-09-FORMATION-ARRAYS and toponym.luotian. Its mirror head remains distinct from generic Formation or Array, while Luotian must match the world-package domain family.'
        $record.n3_seven_dimensional_judgment.ecological.family_contracts = @(
            [pscustomobject]@{ family_id = 'FAM-M3-09-FORMATION-ARRAYS'; label = 'formations and arrays'; rule = $formationRule },
            [pscustomobject]@{ family_id = 'toponym.luotian'; label = 'Luotian domain, people, and derived names'; rule = $luotianRule }
        )
        $record.n3_seven_dimensional_judgment.sound.judgment = 'Luotian Mirror of Illusion has four lexical beats and approximately nine syllables. The recurring Luotian onset supplies a firm family cadence before the lighter mirror image.'
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.lexical_beats = 4
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.approximate_syllables = 9
        $record.n3_seven_dimensional_judgment.morphology.judgment = 'The owner is a mirror-shaped formation: Mirror is the morphological head, Luotian is the controlled toponymic modifier, and of Illusion specifies its operative image without minting a new domain owner.'
        $record.n3_seven_dimensional_judgment.morphology.head = 'Mirror'
        $record.n3_seven_dimensional_judgment.false_association.forbidden_near_synonyms = $record.owner_profile.forbidden_near_synonyms
        $record.n3_seven_dimensional_judgment.derivation.forms = $record.owner_profile.grammatical_derivatives
        $record.n4_family_and_back_substitution.family_ids = @('FAM-M3-09-FORMATION-ARRAYS', 'toponym.luotian')
        $record.n4_family_and_back_substitution.root_lexeme_constraints = @($formationRule, $luotianRule)
        foreach ($phase in @('early', 'middle', 'late')) {
            $record.n4_family_and_back_substitution.early_middle_late.$phase.family_assertion = "$formationRule; $luotianRule"
        }
        $record.n4_family_and_back_substitution.producer_result = 'pass-provisional after cross-package correction; the locked M2 anchor resolves 罗天 to the Luotian domain family, while the single available occurrence still limits chronological stress testing'
        $record.focus_review = $true
        $record.focus_review_reasons = @(
            'Only one surface-form occurrence was available for chronological stress testing.',
            'Cross-package N4 audit corrected the former All-Heaven decomposition to the controlled Luotian toponym.'
        )
        $record.remaining_risk = 'Only one surface-form occurrence was available; counter-review must confirm the Luotian family binding and the cadence of Mirror of Illusion in context.'
        $rows[$index] = $record
    }
    elseif ($record.item_id -eq 'NOM-001195') {
        $record = Replace-InRecord $record 'Ancient-Dao-Qi' 'Daogu-Qi'
        $record = Replace-InRecord $record 'Ancient-Dao Qi' 'Daogu Qi'
        $record.selected_strategy = 'ethnonym-root qi compound'
        $record.owner_profile.owner_category = 'Daogu ethnonym, bloodline, body, and qi manifestation'
        $record.owner_profile.primary_family_id = 'FAM-M3-04-SPIRIT-SOUL-QI'
        $record.owner_profile.secondary_family_ids = @('ethnonym.daogu')
        $record.owner_profile.forbidden_near_synonyms = @(
            'spirit for every shen, hun, po, or ling root',
            'soul for every shen, hun, po, or ling root',
            'energy for every qi',
            'mana',
            'aura for every qi',
            'Ancient Dao or Ancient-Dao for the Daogu ethnonym',
            'Dao Gu as an untracked split spelling',
            'generic ancient-clan force'
        )
        $record.candidates = @(
            [pscustomobject]@{
                english_form = 'Daogu Qi'
                strategy = 'ethnonym-root qi compound'
                disposition = 'selected'
                strengths = 'Keeps the cross-package Daogu ethnonym and the controlled qi root while matching the M2 description of bloodline and body force made perceptible.'
                risks = 'Qi remains culturally marked; the text must preserve its distinction from generic energy and from other Ancient Clan forces.'
            },
            [pscustomobject]@{
                english_form = 'Qi of the Daogu Lineage'
                strategy = 'explicit-lineage descriptive alternative'
                disposition = 'rejected-control'
                strengths = 'Makes the M2 bloodline relation explicit and cannot be mistaken for an abstract Dao category.'
                risks = 'Too explanatory for recurrent narration and obscures the compact Daogu family root used by polity and lineage names.'
            }
        )
        $record.n3_seven_dimensional_judgment.semantic.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.semantic.judgment = 'Daogu Qi is assigned only to NOM-001195. The locked M2 sense identifies the outward force or aura of the Daogu bloodline and body, so 道古 is an ethnonym and not the compositional phrase Ancient Dao.'
        $record.n3_seven_dimensional_judgment.ecological.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.ecological.judgment = 'The form participates in FAM-M3-04-SPIRIT-SOUL-QI and ethnonym.daogu. Qi remains distinct from generic energy, while Daogu must match the lineage, clan, polity, and body family established across packages.'
        $record.n3_seven_dimensional_judgment.ecological.family_contracts = @(
            [pscustomobject]@{ family_id = 'FAM-M3-04-SPIRIT-SOUL-QI'; label = 'spirit, soul, consciousness, numinous force, and qi'; rule = $qiRule },
            [pscustomobject]@{ family_id = 'ethnonym.daogu'; label = 'Daogu ethnonym, lineage, polity, bloodline, and body'; rule = $daoguRule }
        )
        $record.n3_seven_dimensional_judgment.sound.judgment = 'Daogu Qi has two lexical beats and approximately three syllables. The compact ethnonym-plus-qi cadence can recur in action without losing the controlled cultural roots.'
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.lexical_beats = 2
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.approximate_syllables = 3
        $record.n3_seven_dimensional_judgment.false_association.forbidden_near_synonyms = $record.owner_profile.forbidden_near_synonyms
        $record.n3_seven_dimensional_judgment.derivation.forms = $record.owner_profile.grammatical_derivatives
        $record.n4_family_and_back_substitution.family_ids = @('FAM-M3-04-SPIRIT-SOUL-QI', 'ethnonym.daogu')
        $record.n4_family_and_back_substitution.root_lexeme_constraints = @($qiRule, $daoguRule)
        foreach ($phase in @('early', 'middle', 'late')) {
            $record.n4_family_and_back_substitution.early_middle_late.$phase.family_assertion = "$qiRule; $daoguRule"
        }
        $record.n4_family_and_back_substitution.producer_result = 'pass-provisional after cross-package correction; early and late anchors both bind the force to the Daogu body/bloodline, while middle reuses the locked anchor because no distinct probe exists'
        $record.focus_review = $true
        $record.focus_review_reasons = @('Cross-package N4 audit corrected the former Ancient-Dao decomposition to the controlled Daogu ethnonym and retained qi as a separate system root.')
        $record.remaining_risk = 'Counter-review must confirm that every occurrence denotes Daogu bloodline/body qi rather than a broader Ancient Clan force; the retained ethnonym itself is now controlled.'
        $rows[$index] = $record
    }
    elseif ($record.item_id -eq 'NOM-001210') {
        $record = Replace-InRecord $record 'Ancient-Dao-Life-Transforming-Art' 'Daogu-Life-Transforming-Art'
        $record = Replace-InRecord $record 'Ancient-Dao Life-Transforming Art' 'Daogu Life-Transforming Art'
        $record.selected_strategy = 'ethnonym-root technique compound'
        $record.owner_profile.owner_category = 'arts, methods, formulas, and operative abilities of the Daogu lineage'
        $record.owner_profile.secondary_family_ids = @('ethnonym.daogu')
        $record.owner_profile.forbidden_near_synonyms = @(
            'magic for every fa or shu root',
            'power for every ability',
            'spell for every technique',
            'skill',
            'move',
            'Ancient Dao or Ancient-Dao for the Daogu ethnonym',
            'Dao Gu as an untracked split spelling'
        )
        $record.candidates = @(
            [pscustomobject]@{
                english_form = 'Daogu Life-Transforming Art'
                strategy = 'ethnonym-root technique compound'
                disposition = 'selected'
                strengths = 'Preserves the cross-package Daogu lineage root and the M2-defined transfer of life force while keeping Art for an executed technique.'
                risks = 'Life-Transforming can suggest alteration rather than transfer unless the scene mechanics remain explicit.'
            },
            [pscustomobject]@{
                english_form = 'Life-Transforming Art of the Daogu'
                strategy = 'explicit-lineage genitive alternative'
                disposition = 'rejected-control'
                strengths = 'States the lineage ownership unambiguously and preserves the life-transformation mechanic.'
                risks = 'The genitive is slower in shouted technique naming and weakens the reusable Daogu modifier pattern.'
            }
        )
        $record.n3_seven_dimensional_judgment.semantic.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.semantic.judgment = 'Daogu Life-Transforming Art is assigned only to NOM-001210. M2 calls it a bloodline-linked inheritance usable three times by an ancestor, so 道古 is the Daogu ethnonym rather than Ancient Dao.'
        $record.n3_seven_dimensional_judgment.ecological.verdict = 'pass-with-cross-package-correction'
        $record.n3_seven_dimensional_judgment.ecological.judgment = 'The form participates in FAM-M3-07-TECHNIQUES-ABILITIES and ethnonym.daogu. Art marks an executed technique; Daogu must remain identical to the lineage and polity root established across packages.'
        $record.n3_seven_dimensional_judgment.ecological.family_contracts = @(
            [pscustomobject]@{ family_id = 'FAM-M3-07-TECHNIQUES-ABILITIES'; label = 'arts, methods, formulas, and operative abilities'; rule = $techniqueRule },
            [pscustomobject]@{ family_id = 'ethnonym.daogu'; label = 'Daogu ethnonym, lineage, polity, bloodline, and body'; rule = $daoguRule }
        )
        $record.n3_seven_dimensional_judgment.sound.judgment = 'Daogu Life-Transforming Art has four lexical beats and approximately eight syllables. The retained ethnonym anchors the longer operative compound and remains speakable in exclamation.'
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.lexical_beats = 4
        $record.n3_seven_dimensional_judgment.sound.cadence_signature.approximate_syllables = 8
        $record.n3_seven_dimensional_judgment.false_association.forbidden_near_synonyms = $record.owner_profile.forbidden_near_synonyms
        $record.n3_seven_dimensional_judgment.derivation.forms = $record.owner_profile.grammatical_derivatives
        $record.n4_family_and_back_substitution.family_ids = @('FAM-M3-07-TECHNIQUES-ABILITIES', 'ethnonym.daogu')
        $record.n4_family_and_back_substitution.root_lexeme_constraints = @($techniqueRule, $daoguRule)
        foreach ($phase in @('early', 'middle', 'late')) {
            $record.n4_family_and_back_substitution.early_middle_late.$phase.family_assertion = "$techniqueRule; $daoguRule"
        }
        $record.n4_family_and_back_substitution.producer_result = 'pass-provisional after cross-package correction; both available anchors identify the same Daogu lineage art and its life-transfer mechanic'
        $record.focus_review = $true
        $record.focus_review_reasons = @('Cross-package N4 audit corrected the former Ancient-Dao decomposition to the controlled Daogu ethnonym.')
        $record.remaining_risk = 'Counter-review must test whether Life-Transferring would describe the mechanic more exactly than Life-Transforming; the Daogu root is no longer in doubt.'
        $rows[$index] = $record
    }
}

$jsonLines = foreach ($record in $rows) { $record | ConvertTo-Json -Depth 100 -Compress }
$text = [string]::Join("`n", $jsonLines) + "`n"
[System.IO.File]::WriteAllText((Resolve-Path -LiteralPath $path), $text, [System.Text.UTF8Encoding]::new($false))
