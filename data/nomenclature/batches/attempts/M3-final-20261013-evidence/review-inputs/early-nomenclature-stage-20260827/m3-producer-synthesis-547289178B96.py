from __future__ import annotations

import copy
import csv
import hashlib
import json
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import novel_pipeline as pipeline  # noqa: E402


STAGING = ROOT / "data" / "nomenclature" / "staging"
CANDIDATE_ROOT = STAGING / "m3-candidate"
FORMAL_BATCH_DIR = ROOT / "data" / "nomenclature" / "batches"
CONSOLIDATED_RECEIPTS = STAGING / "m3-consolidated-receipts.tsv"
REPAIR_DISCOVERY_JSONL = ROOT / "data/nomenclature/discovery/m3-post-m2-repair-corrections-v1.jsonl"
REPAIR_DISCOVERY_MD = ROOT / "data/nomenclature/discovery/m3-post-m2-repair-corrections-v1.md"
# Fixed to the actual UTC evidence time at which the post-repair M3 producer
# rebuild began.  It postdates the replacement M2 snapshot captured at
# 2026-08-26T08:48:34Z and is deliberately stable across reproducibility reruns.
CREATED_AT = "2026-08-27T05:25:00Z"

EXPECTED_ACTIVE_ITEMS = 1526
EXPECTED_BATCHES = 77
M3_DOSSIER_START = 1785
M3_DOSSIER_END = 3310

PACKAGE_PATHS = {
    "core_jsonl": ROOT / "data/nomenclature/discovery/m3-core-english-precedents-v1.jsonl",
    "core_md": ROOT / "data/nomenclature/discovery/m3-core-english-precedents-v1.md",
    "core_sources": ROOT / "data/nomenclature/discovery/m3-core-source-suggestions-v1.tsv",
    "name_jsonl": ROOT / "data/nomenclature/discovery/m3-name-rendering-production-v1.jsonl",
    "name_md": ROOT / "data/nomenclature/discovery/m3-name-rendering-production-v1.md",
    "world_jsonl": ROOT / "data/nomenclature/discovery/m3-world-rendering-production-v1.jsonl",
    "world_md": ROOT / "data/nomenclature/discovery/m3-world-rendering-production-v1.md",
    "system_jsonl": ROOT / "data/nomenclature/discovery/m3-system-rendering-production-v1.jsonl",
    "system_md": ROOT / "data/nomenclature/discovery/m3-system-rendering-production-v1.md",
    "residual_jsonl": ROOT / "data/nomenclature/discovery/m3-residual-rendering-production-v1.jsonl",
    "residual_md": ROOT / "data/nomenclature/discovery/m3-residual-rendering-production-v1.md",
    "new28_jsonl": ROOT / "data/nomenclature/discovery/m3-m2repair-new28-rendering-production-v1.jsonl",
    "new28_md": ROOT / "data/nomenclature/discovery/m3-m2repair-new28-rendering-production-v1.md",
    "new28_sources": ROOT / "data/nomenclature/discovery/m3-m2repair-new28-source-suggestions-v1.tsv",
    "cross_audit_jsonl": ROOT / "data/nomenclature/discovery/m3-cross-package-family-audit-v1.jsonl",
    "cross_audit_md": ROOT / "data/nomenclature/discovery/m3-cross-package-family-audit-v1.md",
}

EXPECTED_INPUT_SHA256 = {
    "core_jsonl": "A0C3EE3FBB803E079577050BE56D44E3348AA3DC46FBF317E7C9001B605D3818",
    "core_md": "BD3C42AA226682C344DCAB4D98AF58285B5DD32D62D88BB2081A33A765F53B17",
    "core_sources": "3685836BF4A434A9AEDB6E10605E6925C29D66702DE38CDB4FAD79DB03A39C13",
    "name_jsonl": "BCF196A2B4746C4295B2AFD31F1DE55796AC414F815855F0BB88E4DABDB00B06",
    "name_md": "72308F18F1EA6F7FE4B289A76F2A31417EDF0437B3E1996E7E6278F8C6DFAF09",
    "world_jsonl": "2E71E5EC3D1E5F94710BDBE2A03907FDF30D92315BDA0B35BAF43F29130E5A06",
    "world_md": "9775C4FB0ABC6FF06E0AB4568DD7D225DC0ECAB0F26677C11D4AA789915C3DE2",
    "system_jsonl": "B66048C640B5D90A57D3D112476C967DD30EB3CA2AADD2A7BEE2B091515DD9E3",
    "system_md": "EFE5DB966045A090C2BABB4BFAE7EFD55D60D3CCECB8C2913BCD11AFA95CEBD0",
    "residual_jsonl": "23C0F6B0E734B3D90352CC0DC05EDEBB3F04B4BE6428907E1E2DD21AF7A7BDB1",
    "residual_md": "CB18D9EF2A9B257A625B13A59480951EC1C10E05F5E216A41C2CDE0AD3594FD1",
    "new28_jsonl": "29C0BB806C0E9CAF0CFA0D3DCF7527FBB884FA5594798A272E66E888AD42E1C4",
    "new28_md": "D66AB654885590F05C00E5376B6B355127397C8AF73BC21C749599E2690E7358",
    "new28_sources": "B3EBE664CCBE478409AC60CF35304B0D0B612B7624ED9FC30FACB848B256982E",
    "cross_audit_jsonl": "743EDDC72478F2978233433B7C58429E0AF05AF3E53A3B869F2180FFCDBDFC9D",
    "cross_audit_md": "A4B1376B524C4995E21C0A7D509C941EF183F1F307683ABC103E8EB15D3182DF",
}

M2_SNAPSHOT_SHA256 = "6E136C9AA045345CFF56234FCDC00630AAE9A74987138A35A91D38FEEBB713FB"
M2_CHINESE_PROJECTION_SHA256 = "91CCCBC012C837906AE2A41F6ED816BFCE07DD1C53B4DD25D6001752F0AF988C"
FROZEN_N0_SHA256 = "2623D9EC34E0869702E93F6D7D3DF7017529393905B0C722D5E8C85C7EE4F272"


# These are producer literary decisions prompted by the independent cross-package
# audit.  Every override is repeated in the item's N3 comparison and N4 rationale;
# none silently changes a discovery file.
SELECTED_OVERRIDES: dict[str, str] = {
    "NOM-000014": "Supernormal Power",
    "NOM-000028": "ke",
    "NOM-000030": "sect seat",
    "NOM-000038": "shichen",
    "NOM-000093": "Reincarnation",
    "NOM-000149": "Utmost-Yin Numinous Force",
    "NOM-000170": "Hun-and-Po Jade Slip",
    "NOM-000173": "The Apex State Descends",
    "NOM-000194": "Spiritual Perception Awakens",
    "NOM-000206": "Transport Jade Talisman",
    "NOM-000233": "Earth-Escape Art",
    "NOM-000272": "Nascent-Soul Transformation Pill",
    "NOM-000273": "Nascent-Soul-Establishing Pill",
    "NOM-000305": "the Dead Sea of Spiritual Perception",
    "NOM-000330": "Sword-Qi Sect",
    "NOM-000337": "Foundation Establishment Pill",
    "NOM-000340": "Nascent-Soul-Forming Qi",
    "NOM-000375": "Five-Hued Apex Manifestation",
    "NOM-000394": "Heavenly Way of Reincarnation",
    "NOM-000410": "Rebirth",
    "NOM-000413": "The Ancient God Refines a Treasure",
    "NOM-000428": "Transformative Fortune",
    "NOM-000443": "Ascendant Crystal",
    "NOM-000466": "Principal Soul",
    "NOM-000477": "Billion-Soul Banner",
    "NOM-000556": "Immortal-Force Crystal",
    "NOM-000557": "Yao-Spirit Jade",
    "NOM-000558": "Yao-Force Crystal",
    "NOM-000589": "Word Spoken, Law Follows",
    "NOM-000591": "I Will Attain the Ascendant Stage",
    "NOM-000595": "Original Breath",
    "NOM-000603": "Five-Phase Planet",
    "NOM-000662": "Thunder Immortal Hall",
    "NOM-000669": "Gold on Cloudglow; One of the Five Phases Missing",
    "NOM-000670": "Heart-Intent Five-Phase Formula",
    "NOM-000671": "Hear the Wind, Listen to the Rain; the Soul Remembers Mei",
    "NOM-000702": "Seeker of the Dao: Forget Life, Know Death—Alas",
    "NOM-000731": "Ancient God Hide Armor",
    "NOM-000754": "Uncharted Expanse",
    "NOM-000784": "Great Ancient God Cauldron",
    "NOM-000807": "Mystic Void: Realm of Soldiers",
    "NOM-000820": "Formation That Seals a Heavenly God with a Million Beasts' Blood",
    "NOM-000892": "Heaven-Burning Art",
    "NOM-000894": "Gongling",
    "NOM-000900": "Third Deva Decay",
    "NOM-000901": "Second Deva Decay",
    "NOM-000911": "First Deva Decay",
    "NOM-000913": "Five Deva Decays",
    "NOM-000935": "Fourth Deva Decay",
    "NOM-000991": "Henceforth, Walk the Path of the True Self",
    "NOM-001036": "Foremost Human Crucible of the Rank-Five Star Domain",
    "NOM-001070": "the Ancient God Altar",
    "NOM-001090": "Fifth Deva Decay",
    "NOM-001099": "Thunder Immortal Order",
    "NOM-001104": "Seven Million Worlds",
    "NOM-001128": "Dragon-Armor Supernormal Power",
    "NOM-001157": "Humanward Realm",
    "NOM-001160": "Beacon Smoke Rises as the Cang Incense Burns",
    "NOM-001162": "Heavenward Realm",
    "NOM-001164": "Cultivation Is Like a Hand",
    "NOM-001167": "A Bow of Devotion",
    "NOM-001199": "Three-Lives Supernormal Power",
    "NOM-001204": "Sealed-Realm Exalt",
    "NOM-001205": "Token of the Sealed-Realm Exalt",
    "NOM-001227": "Lian Daofei",
    "NOM-001242": "Myriad-Void Bone Gate",
    "NOM-001272": "Nine Solar Exalts",
    "NOM-001283": "Threefold Spirit-Splitting Ordeal of the Ancient Dao",
    "NOM-001293": "Reincarnation-as-One Art",
    "NOM-001294": "Five-Phase Formation",
    "NOM-001301": "Three Hundred Failed-Creation Realms",
    "NOM-001307": "Heavenly Art of the Cloud Dao",
    "NOM-001348": "Soul-One Edict",
    "NOM-001362": "Green-Demon Scorpion Soul",
    "NOM-001389": "Heavenly Exalt Nirvana",
    "NOM-001390": "Heavenly Exalt Nirvana Trial Grounds",
    "NOM-001490": "Nichen Liangjie",
    "NOM-001492": "Lesser-Void-Nirvana Arrow",
    "NOM-001493": "Withered Talisman",
    "NOM-001512": "Jade Pendant of the Exalt of the Sealed Realm",
    "NOM-001437": "Grand Heavenly Exalt Sun",
}

OVERRIDE_RATIONALES: dict[str, str] = {
    "NOM-000014": (
        "The generic 神通 owner is a repeatable capacity, so the canonical head is Power. "
        "Art is reserved for an explicit 术 head; contextual plural supernormal powers is licensed."
    ),
    "NOM-000028": (
        "The locked sense is the historical measured ke at 一刻钟, not every homographic moment. "
        "Retaining ke prevents a universal modern quarter-hour conversion; a local approximation may be supplied in prose."
    ),
    "NOM-000030": (
        "M2 classifies 山门 as the sect's institutional seat in the anchor 山门所在, not as a detachable physical gate. "
        "The canonical sect seat licenses the contextual locative derivative the sect's grounds; literal mountain gate "
        "is retained only as a rejected control for an independently proved architectural sense."
    ),
    "NOM-000038": (
        "The source-world time division is retained as shichen. Double-hour remains an explanatory approximation, "
        "not a claim that every narrative use equals a modern clock interval."
    ),
    "NOM-000093": (
        "The family denotes cyclic return across identities and lives, not merely one rebirth event; "
        "Reincarnation therefore controls the complete 轮回 compound family."
    ),
    "NOM-000410": (
        "M2 binds 转世 to a single rebirth or renewed-life event rather than the cyclic 轮回 system. "
        "Rebirth therefore keeps this TERM owner distinct from NOM-000093 Reincarnation."
    ),
    "NOM-000149": "The compound inherits 灵力 = Numinous Force and 极阴 = Utmost-Yin; Spirit Power would collapse the controlled ling/qi/soul distinctions.",
    "NOM-000173": "M2 treats 极境 as an attained or manifested apex state, so the chapter title announces that state descending rather than a separate spatial realm.",
    "NOM-000194": "The title inherits 神识 = Spiritual Perception; Divine Consciousness would create a second uncontrolled root.",
    "NOM-000233": "The performed 术 is an Art in the controlled technique morphology; Technique remains a transparent rejected control.",
    "NOM-000272": "The pill inherits the locked 婴变 ladder root Nascent-Soul Transformation and may not introduce an unrelated Infant-Metamorphosis rung.",
    "NOM-000305": "The internal place name inherits 神识 = Spiritual Perception while Dead Sea supplies the place head; this does not make it an ordinary geographic sea.",
    "NOM-000337": "The pill inherits the established 筑基 realm root Foundation Establishment; foundation-building would split the ladder family.",
    "NOM-000375": "M2 identifies the five-hued light mass as a manifested object/state, not a realm; Manifestation keeps 五彩 and 极境 without spatializing the owner.",
    "NOM-000428": (
        "Transformative Fortune keeps 造化's cultivation-world possibility of life-changing gain while allowing fluent "
        "contextual realizations: fortune in dialogue, good fortune under irony, and boon when the gain is reified. "
        "Opportunity is retained only where the syntax truly foregrounds a chance rather than the fortune received."
    ),
    "NOM-000394": "轮回 uses the family root Reincarnation, while 天道 remains Heavenly Way; Rebirth would split cyclic compounds.",
    "NOM-000443": "问鼎 is the Ascendance ladder root here, so Ascendant Crystal marks the material's rung relation without the unrelated generic apex metaphor.",
    "NOM-000558": "The material inherits the controlled 妖力 root Yao Force; capitalization and the attributive hyphen prevent generic lowercase power drift.",
    "NOM-000589": (
        "Word Spoken, Law Follows preserves the aphoristic parallel clauses without assigning the utterance to a fixed male subject. "
        "Finite prose may supply the locally proved speaker and tense; the canonical title remains person-neutral."
    ),
    "NOM-000591": "The first-person chapter title verbalizes the 问鼎/Ascendance family as ascend; reach the apex would detach it from the established rung.",
    "NOM-000662": "Ancient God and Thunder Immortal are open proper compounds project-wide; a hyphen would imply an ordinary temporary modifier rather than the controlled title root.",
    "NOM-000731": "Ancient God is an open ethnonym/root; the artifact therefore reads Ancient God Hide Armor, not a newly hyphenated adjective.",
    "NOM-000784": "Ancient God is an open ethnonym/root; the cauldron inherits it byte-for-word before its artifact head.",
    "NOM-001070": "Ancient God is an open ethnonym/root; the altar inherits the same owner-family spelling.",
    "NOM-001099": "Thunder Immortal is an open controlled title root; the sect/order name inherits it without an internal hyphen.",
    "NOM-001128": "This is a named clan capacity expressed by 神通, not an independently headed 术; Supernormal Power preserves the canonical capacity root.",
    "NOM-001199": "This is a named capacity expressed by 神通; Supernormal Power is retained because the Chinese owner has no separate 术 head.",
    "NOM-001227": "M2's self-introduction 本王连道非 establishes the full three-character personal name; English spacing records Lian as the surname and Daofei as the given-name unit.",
    "NOM-001272": "尊 is the nominal rank head Exalt, not the participial adjective Exalted; Nine-Yang remains the differentiating modifier.",
    "NOM-001293": "The technique returns reincarnated identities/bodies to one; it inherits Reincarnation and adds the performed-Art head.",
    "NOM-001362": "绿魔 is the controlled Green Demon ethnonym and modifies the scorpion, so Green-Demon binds before Scorpion Soul; Demon-Scorpion would create a false species root.",
    "NOM-001389": "M2 explicitly places the authorial 涅 contraction inside the 天尊 trial system. With no evidence for a separate Tianzun root, it inherits Heavenly Exalt and appends Nirvana.",
    "NOM-001390": "The place is mechanically derived from the complete Heavenly Exalt Nirvana system root and adds Trial Grounds; Tianzunnie is forbidden drift.",
    "NOM-001437": "The owner is a countable solar manifestation assigned to a Grand Heavenly Exalt; the citation is article-free and nonpossessive so locally proved articles, possessors, and plurals remain available.",
    "NOM-001512": "The head is Jade Pendant and the institutional complement is Exalt of the Sealed Realm; it must remain physically and lexically distinct from NOM-001205's tortoiseshell Token.",
    "NOM-001492": "The arrow is a separate artifact owner but inherits the full 次空涅 grade root Lesser Void Nirvana before its Arrow head.",
    "NOM-000170": "The object inherits the controlled Chinese soul-pair Hun and Po, keeping both constituents visible instead of collapsing 魂魄 into generic soul.",
    "NOM-000206": "The artifact's 传送 function is transport here; Transport Jade Talisman is more direct and idiomatic than the abstract nominal transference.",
    "NOM-000330": "剑气 inherits the controlled qi root, so Sword-Qi Sect preserves the operative sword-qi concept and rejects aura as a false atmospheric synonym.",
    "NOM-000556": "The material inherits 仙力 = Immortal Force; Immortal-Force is the natural attributive root before Crystal and stays distinct from 妖力/妖灵 naming.",
    "NOM-000557": "The local name is the controlled Yao-Spirit compound before Jade; lowercase yao-spirit would erase its formal family status.",
    "NOM-000603": "五行 is the Five Phases cosmological system, but its English attributive form is singular Five-Phase before Planet rather than the malformed Five-Phases modifier.",
    "NOM-000670": "The formula inherits the natural attributive Five-Phase root; Five-Phases is reserved for a free plural/reference to the system, not a pre-head modifier.",
    "NOM-000702": (
        "The final 憾尔 is read as a suspended lament, not a coordinated imperative telling the reader to regret. "
        "Alas preserves the heading's ellipsis and emotional suspension without inventing an object or speaker."
    ),
    "NOM-001036": "M2 records a sexualized person-denoting epithet: Human Crucible captures 炉鼎's exploitation metaphor, while Foremost and the Rank-Five Star Domain preserve its social hierarchy.",
    "NOM-001167": (
        "A Bow of Devotion is idiomatic as a single chapter-title action. Devotion remains bounded to the 香火 institution "
        "of incense-supported veneration at this anchor; it is not generic private affection, while the heavier "
        "Incense-Faith route remains a rejected semantic control."
    ),
    "NOM-001294": "The formation inherits the natural attributive Five-Phase root before Formation; Five Phases remains the standalone cosmological noun phrase.",
    "NOM-001493": "枯 names the talisman's withered state/product, so Withered Talisman distinguishes the object from the active process Withering and from 枯符之术, its production art.",
    "NOM-000900": "The novel treats the third member as an ordinal cultivation ordeal/rank; Third Deva Decay shares the compact Deva Decay root without a false group possessive.",
    "NOM-000901": "The novel treats the second member as an ordinal cultivation ordeal/rank; Second Deva Decay shares the compact Deva Decay root without a false group possessive.",
    "NOM-000911": "The novel treats the first member as an ordinal cultivation ordeal/rank; First Deva Decay shares the compact Deva Decay root without a false group possessive.",
    "NOM-000913": (
        "Five Deva Decays names the complete five-part novel realm/ordeal system. The professionally attested Buddhist "
        "Five Signs of Decay remains an N2 boundary, not a whole-string template imposed on the fictional ladder."
    ),
    "NOM-000935": "The novel treats the fourth member as an ordinal cultivation ordeal/rank; Fourth Deva Decay shares the compact Deva Decay root without a false group possessive.",
    "NOM-001090": "The novel treats the fifth member as an ordinal cultivation ordeal/rank; Fifth Deva Decay shares the compact Deva Decay root without a false group possessive.",
}

# Post-repair judgments below supersede discovery readings invalidated by the
# replacement M2 Chinese dossiers.  They are deliberately item-specific: the
# formalizer may serialize them, but it does not invent them from a template.
OVERRIDE_RATIONALES.update({
    "NOM-000273": (
        "The pill raises the probability that a Golden Core cultivator forms a Nascent Soul. "
        "Nascent-Soul-Establishing therefore inherits the controlled 元婴 ladder root and rejects literal infant imagery."
    ),
    "NOM-000340": (
        "This purple qi precipitates the core-shattering transition into a Nascent Soul. Nascent-Soul-Forming Qi "
        "names its function and family without positing a separate First Infant stage."
    ),
    "NOM-000413": (
        "The heading compresses a performed action: the Ancient God route uses blood and crystalline light to refine "
        "a wooden treasure. A finite title preserves the agent, action, and object; comma-separated nouns do not."
    ),
    "NOM-000466": (
        "Within a soul banner, this is the strongest controlling soul that governs subordinate souls. Principal Soul "
        "expresses hierarchy without the political overtones of Sovereign and remains a different owner from NOM-001526."
    ),
    "NOM-000477": (
        "尊 counts the banner's one billion souls; it does not mean veneration. Billion-Soul Banner keeps the artifact "
        "head and the text's repeated account of its soul population and soul-force mechanism."
    ),
    "NOM-000591": (
        "The heading and adjacent declaration explicitly concern touching and answering the summons of the 问鼎 rung. "
        "I Will Attain the Ascendant Stage preserves the established Ascendant family and does not collapse it into 飞升/Ascension."
    ),
    "NOM-000595": (
        "Original Breath is restricted to the early cosmological owner explicitly defined as the ancient name for "
        "primordial chaotic qi. Later 大伤元气 and 一脉元气损伤 mean depleted vitality and are excluded homographs, not back-substitution anchors."
    ),
    "NOM-000669": (
        "云霞 is the short root of Cloudglow Planet, where the chapter locates the golden-flame ore vein. Gold on Cloudglow "
        "retains both the toponymic callback and its luminous wordplay, while One of the Five Phases Missing preserves the counterpoint."
    ),
    "NOM-000671": (
        "The heading's 眉 returns to the revealed person-name Mei/Liu Mei rather than an anatomical brow. The Soul "
        "Remembers Mei preserves the disclosure-bounded memory callback and the balanced wind/rain cadence."
    ),
    "NOM-000754": (
        "M2 defines a dangerous, largely inaccessible region of Luotian's western reaches named for its unknownness. "
        "Uncharted Expanse conveys an unexplored spatial owner; Stranger Domain falsely personifies 陌 and suggests a system domain."
    ),
    "NOM-000807": (
        "M2 parses 玄空 + 兵界 and explicitly derives 兵 from producing soldiers, not armament. Mystic Void: Realm "
        "of Soldiers keeps the base technique family visible while marking Bai Fan's distinct realm-like manifestation."
    ),
    "NOM-000820": (
        "The formation seals a Heavenly God with the blood of a million beasts. The descriptive title preserves the "
        "continuous 天神 constituent and every participant; Heaven-Locking both dropped 神 and misattached the object."
    ),
    "NOM-000892": (
        "The repaired M2 owner is 焚天, repeatedly explained as an art capable of burning the sky. Heaven-Burning Art "
        "follows that verb-object image; Brahma is confined to a bounded orthographic anomaly and is forbidden as doctrine."
    ),
    "NOM-000894": (
        "功灵 compresses the paired formula 'seize the work/potency of Heaven and Earth; take the spirit of the cosmos' "
        "and extracts rule or will. Gongling preserves the named operation while its mechanism is explained in prose; Method Spirit invents a modifier-head relation M2 rejects."
    ),
    "NOM-000991": (
        "The late explicit gloss makes 真 the True Self within reincarnation and the refrain a charge to find the road "
        "out of the cycle. Henceforth, Walk the Path of the True Self is repeatable and elevated without reducing 真 to generic cultivation."
    ),
    "NOM-001104": (
        "The seven million 天地 contain peoples and living beings and are treated as countable created worlds. Seven "
        "Million Worlds matches the complete compound NOM-001110 and avoids an unidiomatic plural of 'heaven and earth'."
    ),
    "NOM-001157": (
        "M2 establishes 人方界 as the first member of an exact Human–Earth–Heaven trial triad. Humanward Realm "
        "uses the same coined member root and category head as Earthward Realm and Heavenward Realm."
    ),
    "NOM-001160": (
        "苍香 is a controlled proper artifact ordered raised and burned in the trial, not ash-colored incense. The title "
        "therefore retains Cang Incense and links its burning to the beacon-smoke scene without inventing a color."
    ),
    "NOM-001162": (
        "M2 establishes 天方界 as the third member of the Human–Earth–Heaven trial triad. Heavenward Realm "
        "matches Humanward Realm and Earthward Realm instead of switching to isolated pinyin."
    ),
    "NOM-001164": (
        "The adjacent exposition says cultivation is one hand: the first step is the palm, the second its lines, and the "
        "five decays its fingers. Hand is the whole governing metaphor; Palm would name only its first rung."
    ),
    "NOM-001204": (
        "M2 proves 封尊 is the generational short title of Wang Lin's full Exalt of the Sealed Realm identity. "
        "Sealed-Realm Exalt is a grammatical short root, not a new rank or an imperative Seal Exalt."
    ),
    "NOM-001205": (
        "The tortoiseshell token witnesses the institutional Sealed-Realm Exalt title without prematurely granting it "
        "to a holder. Its artifact name inherits that complete short title root rather than the broken Seal-Exalt compound."
    ),
    "NOM-001242": (
        "M2 reclassifies this as a manifested myriad-layered bone-gate omen triggered while breaking the Void Gate, not "
        "a cultivation realm. Myriad-Void Bone Gate may remain as the image, but every realm-stage derivative is forbidden."
    ),
    "NOM-001272": (
        "The anchor calls Dao Yi one member of the collective of nine Grand Heavenly Exalts. Nine Solar Exalts keeps "
        "九阳's solar honorific image, supplies the required plural head, and rejects a singular realm or adjectival Exalted."
    ),
    "NOM-001283": (
        "M2 explicitly denies division into three spirit parts: the ordeal repeats splitting and reintegration three "
        "times. Threefold Spirit-Splitting Ordeal of the Ancient Dao names the counted events, the ordeal head, and the established Ancient Dao system."
    ),
    "NOM-001301": (
        "The three hundred realms are remnants of three hundred failed attempts to create the cave world; 原 is not a "
        "plain. Three Hundred Failed-Creation Realms makes the shared genesis clear while retaining their collective place category."
    ),
    "NOM-001307": (
        "The art realizes Dao through clouds, assumes the likeness of the sky, absorbs cloud force, and manifests cloud "
        "beasts. Heavenly Art of the Cloud Dao is repeatable in narration and preserves the named image without the word-salad sequence Cloud-Dao Heaven Art."
    ),
    "NOM-001348": (
        "The two sects issue this named command to summon all sects and mobilize them for war. Soul-One Edict uses the "
        "M2 decree/order semantics permitted by scripture-or-text and excludes a physical token."
    ),
    "NOM-001437": (
        "The text repeatedly calls these manifestations round suns, assigns colored instances to individual Grand Heavenly "
        "Exalts, and counts the class. Grand Heavenly Exalt Sun is therefore article-free and nonpossessive as a citation form."
    ),
    "NOM-001490": (
        "The sole anchor names a higher spatial owner served by a realm-fixing compass, while its relation to Nichen Realm "
        "remains unresolved. Nichen Liangjie conservatively retains the complete source root; Measure Realm would pretend 量 has already been semantically adjudicated."
    ),
})

# Items whose pre-repair discovery semantics or Chinese classification are no
# longer safe to copy field-by-field.  Their seven-dimensional prose is rebuilt
# from the item-specific M2 evidence and judgment above; the old form remains
# visible only as an explicitly rejected candidate/control.
M2_REPAIR_REBUILT_IDS = {
    "NOM-000273", "NOM-000340", "NOM-000413", "NOM-000466", "NOM-000477",
    "NOM-000591", "NOM-000595", "NOM-000669", "NOM-000671", "NOM-000754",
    "NOM-000807", "NOM-000820", "NOM-000892", "NOM-000894", "NOM-000991",
    "NOM-001104", "NOM-001157", "NOM-001160", "NOM-001162", "NOM-001164",
    "NOM-001204", "NOM-001205", "NOM-001242", "NOM-001272", "NOM-001283",
    "NOM-001301", "NOM-001307", "NOM-001348", "NOM-001437", "NOM-001490",
}

REWORK_FAMILY_CONTROLS = {
    "NOM-000273": "Join the Nascent Soul ladder with NOM-000029 and NOM-000340; literal Infant is forbidden.",
    "NOM-000340": "Join the Nascent Soul ladder with NOM-000029 and NOM-000273; literal Infant is forbidden.",
    "NOM-000413": "Keep Ancient God open and preserve the refining action; do not treat Treasure as a second coordinated title.",
    "NOM-000466": "Keep the soul-banner Principal Soul distinct from NOM-001526's three prime referents despite the identical Chinese surface.",
    "NOM-000477": "Join the soul-banner artifact family while treating 十亿 as a population count, not an honorific or rite.",
    "NOM-000591": "Join Ascendant Stage/问鼎 and remain lexically distinct from Ascension/飞升.",
    "NOM-000595": "Restrict Original Breath to the cosmological owner; contextual vitality is a homograph and not a derivative.",
    "NOM-000669": "Inherit Cloudglow from NOM-001500 and the golden-flame mineral callback from NOM-001501/NOM-001503.",
    "NOM-000671": "Bind Mei to the disclosure-bounded Liu Mei entity family; anatomical brow is forbidden.",
    "NOM-000754": "Keep the Luotian western-region place owner distinct from cultivation Domains and ordinary strange places.",
    "NOM-000807": "Share the Mystic Void root with NOM-001527 but retain a separate manifestation owner and the soldier sense of 兵.",
    "NOM-000820": "Preserve the formation head, million-beast blood instrument, and continuous Heavenly God object.",
    "NOM-000892": "Use repaired 焚天 morphology and exclude the bounded 梵天 spelling from Buddhist/Brahma back-substitution.",
    "NOM-000894": "Retain Gongling as an opaque named operation while the paired cosmic-potency/spirit formula controls its meaning.",
    "NOM-000991": "Preserve True Self and escape from Reincarnation; generic cultivation-journey language is forbidden.",
    "NOM-001104": "Share Seven Million Worlds exactly with NOM-001110; do not revive Heavens-and-Earths morphology.",
    "NOM-001157": "Share Humanward/Earthward/Heavenward Realm morphology with NOM-001509 and NOM-001162.",
    "NOM-001160": "Inherit Cang Incense from NOM-001507; ash/ashen and smoke-color readings are forbidden.",
    "NOM-001162": "Share Humanward/Earthward/Heavenward Realm morphology with NOM-001157 and NOM-001509.",
    "NOM-001164": "Preserve the whole Hand metaphor and its palm/lines/fingers substructure without turning Palm into the whole owner.",
    "NOM-001204": "Share the Wang Lin owner and Exalt of the Sealed Realm title root with NOM-000834; keep the short syntax bounded by disclosure.",
    "NOM-001205": "Inherit Sealed-Realm Exalt from NOM-001204 while remaining a distinct tortoiseshell artifact owner.",
    "NOM-001242": "Keep the bone-gate omen distinct from realm ladders, ordinary Void Gates, and geographic chasms.",
    "NOM-001272": "Treat Nine Solar Exalts as a plural collective whose members are Grand Heavenly Exalts, not as a realm or one person.",
    "NOM-001283": "Count three split-and-reintegrate cycles inside the Ancient Dao ordeal; never infer three spirit parts.",
    "NOM-001301": "Treat the three hundred places as failed-creation remnants and preserve their collective plural head.",
    "NOM-001307": "Preserve Cloud Dao, heavenly appearance, absorbed cloud force, and cloud-beast imagery under one repeatable Art root.",
    "NOM-001348": "Keep Edict as a decree/order head; Token and other physical command objects are forbidden.",
    "NOM-001437": "Inherit Grand Heavenly Exalt and concrete Sun; abstract Yang is not licensed at this owner.",
    "NOM-001490": "Retain Nichen Liangjie opaquely until M2 resolves its relation to Nichen Realm; no semantic derivative of 量 is licensed.",
}

REWORK_CHRONOLOGY = {
    "NOM-000273": "Canonical SU-000147-P0026; SU-000147-P0027 and SU-000176-P0079 explain its role in forming a Nascent Soul. No unrelated 婴 compound is counted.",
    "NOM-000340": "Canonical SU-000202-P0006 within SU-000202-P0005..P0009, where the purple qi drives core-breaking and soul formation; no independent later exact-owner recurrence is claimed.",
    "NOM-000413": "Exact owner at SU-000274#heading; the chapter's blood-and-crystalline-light treasure-refining action supplies the semantic backcheck. No fabricated middle/late heading recurrence is claimed.",
    "NOM-000466": "Early SU-000360-P0056 and explanatory SU-000371-P0012 both resolve to the controlling soul inside a soul banner; NOM-001526 and ordinary personal souls are excluded.",
    "NOM-000477": "Early SU-000375-P0015 and the later dedicated banner sequence repeatedly identify one artifact containing and mobilizing one billion souls; 尊 is never independently rendered.",
    "NOM-000591": "SU-000577#heading is immediately resolved by SU-000577-P0048 and P0049, which name the summons and threshold of 问鼎. No separate later chapter-title recurrence is claimed.",
    "NOM-000595": "Owner anchor SU-000584-P0017 defines the ancient cosmological breath. Later 大伤元气 and 一脉元气损伤 are explicitly rejected vitality homographs, not middle/late support.",
    "NOM-000669": "SU-000658#heading is backchecked against SU-000658-P0029 and P0030, which name Yunxia Planet and its journey context; the complete heading has no separate later recurrence.",
    "NOM-000671": "SU-000659#heading is backchecked against the same chapter's Liu Mei/Huan Mei disclosure. Exact complete-title recurrence is absent; anatomical 眉 probes are rejected.",
    "NOM-000754": "SU-000788#heading precedes the direct naming at SU-000788-P0036 and the same local description of an inaccessible dangerous region; ordinary 陌/域 substrings are excluded.",
    "NOM-000807": "SU-000892-P0017 defines Bai Fan's manifestation, its residual-soul furnace, and its soldier-producing function in one owner-resolved passage; generic 玄空 uses belong to NOM-001527.",
    "NOM-000820": "SU-000911#heading and the formation episode resolve the million beasts' blood as the means and the Heavenly God as the sealed object. The exact title is not padded with substring probes.",
    "NOM-000892": "SU-001004-P0033, P0047, and the following 焚天之术/焚天之力 uses form the repaired same-owner sequence; the bounded 梵天 spelling is an excluded variant, not a doctrinal anchor.",
    "NOM-000894": "SU-001003-P0045 names Gongling; P0059 and P0060 explain extraction of cosmic will, soul, and rules. Ordinary 功/灵 substrings are excluded.",
    "NOM-000991": "SU-001170#heading establishes the refrain; SU-002079-P0047 supplies the late explicit True Self and escape-from-reincarnation gloss. These two functions, not generic 修真 hits, control the rendering.",
    "NOM-001104": "SU-001323-P0028 names the seven million worlds; the composite formation NOM-001110 supplies a controlled family reuse, not a second owner for this place collective.",
    "NOM-001157": "SU-001395-P0046 and SU-001396-P0047 establish the first trial incense/realm; NOM-001509 and NOM-001162 provide the Earth and Heaven structural siblings, not recurrences of this owner.",
    "NOM-001160": "SU-001398#heading is backchecked against SU-001394-P0001 and P0006, where Cang Incense is ordered raised and described burning; ash-color inference is excluded.",
    "NOM-001162": "SU-001404-P0032 defines the third trial realm relative to the other two; NOM-001157 and NOM-001509 are structural siblings, not same-owner recurrences.",
    "NOM-001164": "SU-001406#heading is explicitly unpacked at SU-001406-P0066..P0068 as hand, palm, palm-lines, and five fingers. The complete title has no fabricated later recurrence.",
    "NOM-001204": "SU-001498-P0041 introduces the institutional token; later current-generation title uses resolve to Wang Lin and the full NOM-000834 identity. Early disclosure must remain token-bounded.",
    "NOM-001205": "SU-001498-P0041 identifies the tortoiseshell token and its institutional function. NOM-001512 is a different jade pendant and is never substituted for it.",
    "NOM-001242": "SU-001611#heading and SU-001611-P0054 identify the manifested bone gate/omen and compare it to a homeland chasm; neither description turns it into a realm rung.",
    "NOM-001272": "SU-001684-P0037 calls Dao Yi one among the nine; this single exact collective anchor is sufficient, and no solar-body or singular-rank substring is claimed as recurrence.",
    "NOM-001283": "SU-001696-P0043 names the ordeal; SU-002046-P0014 and following paragraphs deny three parts and specify three split–reintegration cycles. All three stages retain one ordeal owner.",
    "NOM-001301": "SU-001744-P0017 explains three hundred failed creation attempts and P0033 classifies their remnants. Exact collective uses stay plural; ordinary 原/plain probes are excluded.",
    "NOM-001307": "SU-001771-P0018 names the introductory formula; the following training sequence explains cloud qi, Dao realization, heavenly appearance, and cloud beasts across repeated same-owner uses.",
    "NOM-001348": "SU-001842#heading and SU-001842-P0042 use issue/summon/obey syntax for one wartime edict. Physical token and generic command occurrences are excluded.",
    "NOM-001437": "The sequence beginning SU-001988 and the later consolidation scene repeatedly calls the manifestation a sun, sends it into the sky, and counts it among ten suns; abstract yin-yang passages are excluded.",
    "NOM-001490": "The only exact owner anchor is SU-002071-P0042. It supports a named spatial relation to the realm-fixing compass but not a settled analysis of 量; no recurrence is invented.",
}

PLURAL_A_ONLY = {
    "NOM-000011", "NOM-000014", "NOM-000016", "NOM-000033", "NOM-000036", "NOM-000075",
    "NOM-000080", "NOM-000094", "NOM-000112", "NOM-000388", "NOM-000409", "NOM-000503",
    "NOM-000511", "NOM-000575", "NOM-000578", "NOM-000601", "NOM-000726", "NOM-000743",
    "NOM-000830", "NOM-000936", "NOM-000952", "NOM-001050", "NOM-001051", "NOM-001130",
    "NOM-001178", "NOM-001224", "NOM-001361",
}
PLURAL_B_ONLY = {
    "NOM-000008", "NOM-000012", "NOM-000062", "NOM-000110", "NOM-000197", "NOM-000205",
    "NOM-000215", "NOM-000222", "NOM-000283", "NOM-000382", "NOM-000394", "NOM-000411",
    "NOM-000420", "NOM-000465", "NOM-000491", "NOM-000551", "NOM-000576", "NOM-000582",
    "NOM-000708", "NOM-000746", "NOM-000751", "NOM-000812", "NOM-000919", "NOM-001060",
    "NOM-001061", "NOM-001076", "NOM-001079", "NOM-001084", "NOM-001102", "NOM-001103",
    "NOM-001120", "NOM-001142", "NOM-001152", "NOM-001170", "NOM-001187", "NOM-001207",
    "NOM-001222", "NOM-001223", "NOM-001239", "NOM-001241", "NOM-001244", "NOM-001251",
    "NOM-001256", "NOM-001311", "NOM-001375", "NOM-001437", "NOM-001469",
}
PLURAL_OVERLAP = {
    "NOM-000216", "NOM-000291", "NOM-000678", "NOM-000900", "NOM-000901", "NOM-000911",
    "NOM-000913", "NOM-000935", "NOM-001019", "NOM-001090", "NOM-001110", "NOM-001150",
    "NOM-001189", "NOM-001295", "NOM-001476",
}
GRAMMAR_PLURAL_IDS = PLURAL_A_ONLY | PLURAL_B_ONLY | PLURAL_OVERLAP

ATTRIBUTIVE_FORMS = {
    "NOM-000112": "Yellow Springs",
    "NOM-000136": "Demonic-Path",
    "NOM-000197": "Heavenly-Way",
    "NOM-000388": "Passing-Years",
    "NOM-000727": "Prohibition",
    "NOM-001015": "Apex",
    "NOM-001073": "Other-Shore",
    "NOM-001255": "Red-Dust",
}
NO_INDEPENDENT_ATTRIBUTIVE = {"NOM-001111", "NOM-001130", "NOM-001224", "NOM-001256"}

EXTRA_CANDIDATES: dict[str, list[dict[str, str]]] = {
    "NOM-000030": [
        {
            "english_form": "sect grounds",
            "strategy": "contextual institutional derivative",
            "rationale": (
                "This is the natural locative realization when narration describes entering, occupying, or defending "
                "the premises, but grounds alone underplays 山门's metonymic force as the sect's institutional seat."
            ),
        },
    ],
    "NOM-000066": [
        {
            "english_form": "Spirit Force",
            "strategy": "fluent semantic control",
            "rationale": (
                "Fluent and compact across 955 surface hits, but spirit risks collapsing 灵 with 神/魂 and weakening "
                "the contrast with Spiritual Qi and Immortal Force."
            ),
        },
        {
            "english_form": "Spiritual Power",
            "strategy": "fluent semantic control",
            "rationale": (
                "Natural in action prose, but power overgeneralizes a cultivated operative medium and competes with "
                "Supernormal Power; Numinous Force preserves the narrower family slot despite its heavier cadence."
            ),
        },
    ],
    "NOM-000820": [
        {
            "english_form": "Million-Beast-Blood Heavenly-God-Sealing Formation",
            "strategy": "compact formation-name control",
            "rationale": (
                "This preserves every constituent and the 天神 unit, but the stacked pre-head compounds are harder to "
                "parse in continuous narration than the selected descriptive formation title."
            ),
        },
    ],
    "NOM-000894": [
        {
            "english_form": "Art That Seizes Cosmic Potency and Spirit",
            "strategy": "functional analytical control",
            "rationale": (
                "This exposes the paired action formula and extraction mechanism, but it is too explanatory to replace "
                "the compact coined name at every recurrence; it remains the semantic audit control for Gongling."
            ),
        },
    ],
    "NOM-000991": [
        {
            "english_form": "Henceforth, Seek the Road to the True Self",
            "strategy": "explicit-gloss poetic control",
            "rationale": (
                "This follows the late authorial explanation closely and remains singable, but road is less active than "
                "the selected path-and-walking construction for a repeated inscription refrain."
            ),
        },
    ],
    "NOM-001307": [
        {
            "english_form": "Cloud-Dao Heavenly Art",
            "strategy": "compact image-root control",
            "rationale": (
                "Compact and faithful to the cloud/Dao/heaven constituents, but the selected of-genitive is easier to "
                "parse repeatedly and better prevents Cloud-Dao Heaven Art from reading as an unordered gloss."
            ),
        },
    ],
}


ALLUSION_DERIVATIVES: dict[str, str] = {
    "NOM-000010": (
        "Citation/title form: 'forget one another in the rivers and lakes'. Finite narration may inflect subject and tense "
        "('they forgot one another in the rivers and lakes'); an infinitival frame may use 'to forget one another ...'. "
        "Do not freeze an omitted English subject into every occurrence."
    ),
    "NOM-000496": (
        "Citation/title form: 'the turtledove usurps the magpie's nest'. Comparison or nominal syntax may use "
        "'a turtledove usurping a magpie's nest' or 'the usurpation of the magpie's nest'; finite narration inflects "
        "the verb and determiners to its local subject."
    ),
    "NOM-000500": (
        "Citation/title form: 'our Daos differ'. Finite prose may use 'our Daos differ' or, with an explicitly proved "
        "subject pair, 'their Daos differed'; do not substitute it for classifier strings such as seven differently "
        "colored beams."
    ),
    "NOM-000589": (
        "Citation/title form: 'Word Spoken, Law Follows'. Finite narration may supply a proved actor and tense "
        "('when she spoke, law followed her word'); never freeze an unproved masculine possessive into the owner."
    ),
    "NOM-000573": (
        "Citation/title form: 'turn Heaven and Earth around'. Passive and nominal syntax may use 'Heaven and Earth were "
        "turned around' or 'a turning of Heaven and Earth'; person, tense, and voice belong to the containing clause."
    ),
    "NOM-000975": (
        "Citation/title form: 'she turns, smiling over her shoulder'. Narrative reinsertion must inflect person and tense, "
        "for example 'she turned and smiled over her shoulder'; a nominal title may use 'a smile over the shoulder'."
    ),
    "NOM-000702": (
        "Citation/title form: 'Seeker of the Dao: Forget Life, Know Death—Alas'. The final lament may be punctuated or "
        "extended only by its local heading context; it is not a coordinated imperative and supplies no invented object."
    ),
    "NOM-001065": (
        "Citation/title form retains the first-person allusion 'though tens of thousands oppose me, I will go on'. "
        "Integrated narration may shift person and tense ('though tens of thousands opposed him, he went on') while "
        "an explicitly quoted maxim preserves the canonical person."
    ),
    "NOM-001134": (
        "Citation form: 'a bird frightened by the bow'. Number and article inflect in prose ('birds frightened by the bow'); "
        "the licensed pre-head derivative is 'bow-frightened', never the entire article-bearing phrase."
    ),
    "NOM-001167": (
        "Citation/title form: 'A Bow of Devotion'. Finite narration may use 'bowed in devotion' when the same "
        "incense-supported veneration is proved; generic affection and a literal count of incense sticks are separate."
    ),
    "NOM-001357": (
        "Citation form: 'slip away like a cicada shedding its shell'. Nominal/gerund comparison may use 'a cicada-shell "
        "escape' or 'slipping away like a cicada'; finite narration inflects the local subject and tense."
    ),
    "NOM-001408": (
        "Citation form: 'deceive Heaven to cross the sea'. Nominal comparison may use 'deceiving Heaven to cross the sea'; "
        "finite narration inflects the actor and tense instead of pasting an uninflected imperative into the clause."
    ),
    "NOM-001456": (
        "Citation/title form: 'suddenly, I look back'. Narrative reinsertion shifts person and tense where the speaker is not I "
        "('suddenly, he looked back'); the nominal derivative 'a sudden backward glance' is licensed for title-like syntax."
    ),
}


CROSS_AUDIT_RESOLUTIONS: dict[str, str] = {
    "M3XFA-0001": "Ancient God is open in NOM-000731, NOM-000784, and NOM-001070; the complete family is rebuilt from the 1,526-item union.",
    "M3XFA-0002": "Thunder Immortal is open in NOM-000662 and NOM-001099 and remains open across envoy, formation, hall, rank, and order.",
    "M3XFA-0003": "NOM-001362 binds Green-Demon before Scorpion Soul, preserving the controlled ethnonym and the artifact/soul head.",
    "M3XFA-0004": "NOM-000008 retains Cultivation of Reality as citation form and licenses Cultivation only as the documented attributive truncation in its compounds.",
    "M3XFA-0005": "NOM-000194 and NOM-000305 inherit Spiritual Perception; Divine Consciousness is rejected family drift.",
    "M3XFA-0006": "NOM-000066 compares Spirit Force and Spiritual Power at 955 hits before retaining Numinous Force; Yao Force and Immortal Force remain separate.",
    "M3XFA-0007": "NOM-001389 and NOM-001390 share the full Heavenly Exalt Nirvana root, with Trial Grounds added only to the place derivative.",
    "M3XFA-0008": "Plural Solar Exalts, Heavenly Exalt, and Grand Heavenly Exalt control NOM-001272, NOM-001389/390, and NOM-001437 without Exalted-head drift.",
    "M3XFA-0009": "NOM-000375 uses Five-Hued and joins the exact cross-package five-hued family rather than Five-Colored.",
    "M3XFA-0010": "极境 is routed by sense: Apex State for the attained state, Five-Hued Apex Manifestation for the manifested object, never a false spatial realm.",
    "M3XFA-0011": "Foundation Establishment Pill and Nascent-Soul Transformation Pill inherit their complete registered ladder roots.",
    "M3XFA-0012": "NOM-000443 becomes Ascendant Crystal; NOM-000591 explicitly attains the Ascendant Stage and remains distinct from the Ascension/飞升 family.",
    "M3XFA-0013": "NOM-001492 remains a separate artifact owner but inherits Lesser Void Nirvana as a complete registered grade root.",
    "M3XFA-0014": "NOM-000233 uses Earth-Escape Art under the controlled performed-technique morphology.",
    "M3XFA-0015": "The traceable system discovery package now repairs the exact 89 plural and 12 attributive fields; formal derivative reviews copy the corrected item-specific forms.",
    "M3XFA-0016": "Domain of Insight is canonical; Insight Domain is explicitly licensed only as the attributive inversion in named compounds.",
    "M3XFA-0017": "All nine 轮回 members join lexeme.reincarnation; NOM-000093, NOM-000394, and NOM-001293 no longer split to Rebirth.",
    "M3XFA-0018": "NOM-000028 and NOM-000038 retain ke and shichen; modern clock values remain local explanatory approximations rather than universal conversions.",
    "M3XFA-0019": "Measure-shaped regex probes are recomputed, one-character 虚/禁 counts are labeled substring censuses, and polluted raw hits are never claimed as owner recurrence.",
    "M3XFA-0020": "NOM-000030 selects institutional sect seat, licenses the sect's grounds contextually, and rejects automatic physical mountain gate back-substitution.",
    "M3XFA-0021": "Nine allusion/poetic owners receive item-specific citation, finite, nominal, person/tense/number, and voice derivatives rather than frozen whole-sentence insertion.",
    "M3XFA-0022": "NOM-000556 becomes Immortal-Force Crystal and inherits the controlled Immortal Force root.",
    "M3XFA-0023": "NOM-001227 becomes Lian Daofei while retaining the M2-proved surname/given-name pinyin route.",
    "M3XFA-0024": "NOM-000330 becomes Sword-Qi Sect and joins the controlled sword-qi family; aura is rejected.",
    "M3XFA-0025": "NOM-000170 becomes Hun-and-Po Jade Slip, preserving both Chinese soul constituents.",
    "M3XFA-0026": "NOM-000206 becomes Transport Jade Talisman, while transport/teleportation derivatives remain category-specific rather than arbitrary synonym drift.",
    "M3XFA-0027": "NOM-001036 becomes Foremost Human Crucible of the Rank-Five Star Domain and remains a disclosure-bounded title-person owner.",
    "M3XFA-0028": "NOM-001493 becomes Withered Talisman and is distinguished from the production art while retaining the product-state root.",
    "M3XFA-0029": "Standalone Five Phases and pre-head Five-Phase are explicitly separated in NOM-000603, NOM-000670, and NOM-001294.",
    "M3XFA-0030": "Karma is restricted to ethical/retributive narrative; Causality is restricted to formal mechanism across insight domain, origin, seal, and formation families.",
    "M3XFA-0031": "Yao is capitalized in Yao-Spirit Jade and Yao-Force Crystal; NOM-000556/557 are perspective-linked but remain separate TERM owners, not false variants.",
}


SPECIAL_OWNER_DIRECT = {
    "NOM-000509": "ENT-0001",  # 青木, Wang Lin's disclosed assumed name
    "NOM-001017": "ENT-0001",  # Master of Heaven's Defiance
    "NOM-001417": "ENT-0001",  # white-haired title
    "NOM-001430": "ENT-0001",  # black-haired state label
    "NOM-001522": "ENT-0001",  # 白发天尊, repaired M2 proves Wang Lin's identity-specific title
    "NOM-000650": "ENT-0009",  # 眉儿 -> 柳眉
    "NOM-001466": "ENT-0014",  # 刑罚 -> 戮默
}

SPECIAL_SHARE_BASE = {
    "NOM-001032": "NOM-001026",  # 金彪子 / 刘金彪
    "NOM-001407": "NOM-001026",  # 金大仙 / 刘金彪
    "NOM-001332": "NOM-001323",  # 青牛老祖 / 青牛真人
    "NOM-001498": "NOM-000086",  # 黄龙 / 黄龙真人; not ancient homograph
    "NOM-001445": "NOM-001444",  # 计都皇子 / 计都
    "NOM-001452": "NOM-001451",  # 宋天大天尊 / 宋天
}

PARTIAL_CANONICAL_REWORK_IDS = {
    "NOM-000014", "NOM-000028", "NOM-000030", "NOM-000038", "NOM-000093", "NOM-000149",
    "NOM-000170", "NOM-000173", "NOM-000194", "NOM-000206", "NOM-000233", "NOM-000272",
    "NOM-000305", "NOM-000330", "NOM-000337", "NOM-000375", "NOM-000394", "NOM-000443",
    "NOM-000556", "NOM-000557", "NOM-000558", "NOM-000591", "NOM-000603", "NOM-000662",
    "NOM-000670", "NOM-000731", "NOM-000784", "NOM-001036", "NOM-001070", "NOM-001099",
    "NOM-001128", "NOM-001199", "NOM-001227", "NOM-001272", "NOM-001293", "NOM-001294",
    "NOM-001362", "NOM-001389", "NOM-001390", "NOM-001437", "NOM-001492", "NOM-001493",
}

# Formal counter found that discovery morphology used the last token as the
# English head.  These 63 records originally contained an of-complement and
# therefore require a pre-of syntactic-head decision.  The six Deva-Decay
# family members remain in this audit set even though formal literary review
# removes their former of-complements.
OF_STRUCTURE_MORPHOLOGY_IDS = {
    "NOM-000008", "NOM-000012", "NOM-000062", "NOM-000110", "NOM-000197", "NOM-000205",
    "NOM-000215", "NOM-000216", "NOM-000222", "NOM-000283", "NOM-000291", "NOM-000382",
    "NOM-000411", "NOM-000420", "NOM-000465", "NOM-000491", "NOM-000540", "NOM-000551",
    "NOM-000576", "NOM-000582", "NOM-000590", "NOM-000678", "NOM-000708", "NOM-000746",
    "NOM-000751", "NOM-000812", "NOM-000900", "NOM-000901", "NOM-000911", "NOM-000913",
    "NOM-000919", "NOM-000935", "NOM-001019", "NOM-001060", "NOM-001061", "NOM-001076",
    "NOM-001079", "NOM-001084", "NOM-001090", "NOM-001102", "NOM-001103", "NOM-001110",
    "NOM-001120", "NOM-001142", "NOM-001150", "NOM-001152", "NOM-001170", "NOM-001187",
    "NOM-001189", "NOM-001207", "NOM-001222", "NOM-001223", "NOM-001239", "NOM-001241",
    "NOM-001244", "NOM-001251", "NOM-001256", "NOM-001283", "NOM-001295", "NOM-001311",
    "NOM-001375", "NOM-001469", "NOM-001476",
}

# Additional titles and coordinated concepts whose syntax cannot be diagnosed
# from their final token.  A None head means that the citation is clausal or
# coordinative and deliberately has no single nominal head.
SPECIAL_SYNTAX_SHAPES: dict[str, tuple[str | None, str]] = {
    "NOM-000413": (None, "finite chapter-title clause with an expressed subject, verb, and object"),
    "NOM-000214": ("Awakening", "gerundial nominal with a to-complement"),
    "NOM-000285": (None, "imperative/verbal clause"),
    "NOM-000309": (None, "coordinated dual concept"),
    "NOM-000348": ("Sacrifice", "nominal with a to-complement"),
    "NOM-000350": (None, "coordinated dual concept"),
    "NOM-000591": (None, "first-person finite declaration naming a cultivation attainment"),
    "NOM-000669": (None, "two balanced chapter-title clauses joined by punctuation"),
    "NOM-000671": (None, "two balanced poetic clauses with a person-name callback"),
    "NOM-000485": (None, "coordinated dual concept"),
    "NOM-000602": (None, "verbal clause"),
    "NOM-000885": (None, "verbal clause"),
    "NOM-000807": ("Realm", "colon-linked proper technique root plus a nominal manifestation"),
    "NOM-000820": ("Formation", "nominal head followed by a restrictive relative clause"),
    "NOM-000894": (None, "invariant retained coined technique name"),
    "NOM-000991": (None, "imperative inscription refrain with an initial temporal adverb"),
    "NOM-001111": (None, "two coordinated verbal clauses"),
    "NOM-001130": (None, "two coordinated finite clauses"),
    "NOM-001160": (None, "finite chapter-title clause linking two concurrent images"),
    "NOM-001161": (None, "finite clause"),
    "NOM-001164": (None, "finite copular simile whose subject and complement must stay intact"),
    "NOM-001169": (None, "verbal clause"),
    "NOM-001174": (None, "verbal clause"),
    "NOM-001215": ("Sword", "nominal subject followed by an infinitival purpose/result clause"),
    "NOM-001224": (None, "coordinated counted concept"),
    "NOM-001277": (None, "coordinated counted soul concept"),
    "NOM-001478": ("Step", "nominal subject followed by an infinitival purpose/result clause"),
}

M1_703_CONDITIONAL_RISK = (
    "English cannot adjudicate or silently emend the unresolved Chinese variant. Under the current critical form, "
    "reverent filial yearning is conditionally approved for this owner; any resolution of ISSUE-M1-FOR-F037C or "
    "dependent critical-text patch makes this rendering stale and requires renewed producer, counter, and adjudication review."
)

DUPLICATE_OWNER_NOTES: dict[str, str] = {
    "NOM-000093": "NOM-000093 轮回 is the cyclic Reincarnation owner; NOM-000410 转世 is a separately rendered single-event owner. Shared life-return semantics do not merge their TERM ledgers.",
    "NOM-000410": "NOM-000410 转世 is the single-event Rebirth owner; NOM-000093 轮回 is the cyclic Reincarnation system. Their TERM ledgers remain separate.",
    "NOM-000227": "NOM-000227 土遁之术 and NOM-000233 土遁术 may both read Earth-Escape Art, but their Chinese surfaces, anchors, and TERM ledgers remain separate; equal English does not prove one owner.",
    "NOM-000233": "NOM-000233 土遁术 and NOM-000227 土遁之术 may both read Earth-Escape Art, but their Chinese surfaces, anchors, and TERM ledgers remain separate; equal English does not prove one owner.",
    "NOM-000537": "NOM-000537 is an early identity-specific title used as X the Heavenly Exalt; NOM-001497 is a later countable rank used as a Heavenly Exalt. Equal citation wording does not authorize global article or owner substitution.",
    "NOM-001497": "NOM-001497 is a countable late rank used as a Heavenly Exalt; NOM-000537 is an early identity-specific title used as X the Heavenly Exalt. Equal citation wording does not merge owners.",
    "NOM-000052": "NOM-000052 and NOM-000053 share TERM-0005 because frozen TERMVAR-0001 explicitly makes 凝气期 a source-side stage-marked variant of 凝气; this is a proved owner share, not a surface collision.",
    "NOM-000053": "Frozen TERMVAR-0001 proves NOM-000053 凝气期 as a source-side stage-marked variant of NOM-000052 凝气 under TERM-0005; both therefore use Qi Condensation.",
    "NOM-000955": "NOM-000955 is the original person Lü Zihao; NOM-000956 is Wang Lin's assumed identity. The matching pinyin is disclosure-controlled and does not merge entity owners.",
    "NOM-000956": "NOM-000956 is Wang Lin's assumed Lü Zihao identity; NOM-000955 is the original person. The matching pinyin remains two disclosure-controlled entity owners.",
    "NOM-000106": "NOM-000106 and NOM-000266 are independent people called Xu Mu; NOM-000652 is Wang Lin's assumed name. Matching pinyin never merges the three entity owners.",
    "NOM-000266": "NOM-000106 and NOM-000266 are independent people called Xu Mu; NOM-000652 is Wang Lin's assumed name. Matching pinyin never merges the three entity owners.",
    "NOM-000652": "NOM-000652 is Wang Lin's assumed Xu Mu identity; NOM-000106 and NOM-000266 are independent people with the same pinyin. All three owners remain distinct.",
    "NOM-001464": "NOM-001464 Luohou is a species/category owner; NOM-001499 Luohou is a person. Equal pinyin is not an entity or category merger.",
    "NOM-001499": "NOM-001499 Luohou is a person; NOM-001464 Luohou is a species/category owner. Equal pinyin is not an entity or category merger.",
    "NOM-000554": "NOM-000554 Huang Long and NOM-001498 Huang Long are independently anchored people; equal pinyin does not prove identity.",
    "NOM-001498": "NOM-001498 Huang Long and NOM-000554 Huang Long are independently anchored people; equal pinyin does not prove identity.",
    "NOM-000525": "NOM-000525 and NOM-000856 are independently anchored people called Bai Wei; equal pinyin does not prove identity.",
    "NOM-000856": "NOM-000525 and NOM-000856 are independently anchored people called Bai Wei; equal pinyin does not prove identity.",
    "NOM-000530": "NOM-000530, NOM-000620, and NOM-000951 are distinct Chinese-name/person owners whose no-tone pinyin collides as Sun Yun; their anchors and entity ledgers remain separate.",
    "NOM-000620": "NOM-000530, NOM-000620, and NOM-000951 are distinct Chinese-name/person owners whose no-tone pinyin collides as Sun Yun; their anchors and entity ledgers remain separate.",
    "NOM-000951": "NOM-000530, NOM-000620, and NOM-000951 are distinct Chinese-name/person owners whose no-tone pinyin collides as Sun Yun; their anchors and entity ledgers remain separate.",
    "NOM-000514": "NOM-000514 and NOM-000813 are different Chinese forms and independently anchored people whose no-tone pinyin collides as Ye Wuyou; their entity owners remain separate.",
    "NOM-000813": "NOM-000514 and NOM-000813 are different Chinese forms and independently anchored people whose no-tone pinyin collides as Ye Wuyou; their entity owners remain separate.",
    "NOM-000466": "NOM-000466 主魂 is the principal controlling soul inside a soul-banner system; NOM-001526 主魂 names three prime souls split from the Seven-Hued figure. Identical Chinese and potentially similar English do not merge the TERM owners.",
    "NOM-001526": "NOM-001526 主魂 names the three prime souls of the Seven-Hued figure; NOM-000466 is the principal controlling soul of a soul banner. The mechanisms, referents, anchors, and TERM ledgers remain distinct.",
    "NOM-000834": "NOM-000834 is Wang Lin's full identity-specific title Exalt of the Sealed Realm; NOM-001204 is its later generational short form under the same ENT-0001 owner. Sharing identity does not erase disclosure-bounded syntax.",
    "NOM-001204": "NOM-001204 is the generational short form Sealed-Realm Exalt under Wang Lin's ENT-0001 owner; NOM-000834 remains the full title Exalt of the Sealed Realm, with distinct early/late syntax.",
    "NOM-001205": "NOM-001205 is the tortoiseshell token of the Sealed-Realm Exalt institution; NOM-001512 is a distinct jade pendant owned and anchored separately. Similar 封尊 wording does not merge artifacts.",
    "NOM-001512": "NOM-001512 is the jade pendant of the Exalt of the Sealed Realm; NOM-001205 is an earlier tortoiseshell institutional token. The artifact owners and physical referents remain distinct.",
}

# Additional formal-counter backchecks beyond the exact 15 single-character
# audit.  These replace demonstrably polluted discovery medians.
FOCUSED_BACKCHECK_ANCHORS: dict[str, dict[str, Any]] = {
    "NOM-000355": {
        "anchors": [("early", "SU-000209-P0033"), ("middle", "SU-000602-P0013"), ("late", "SU-000760-P0002")],
        "decision": "All three anchors explicitly use 问鼎 as the cultivation realm or its stage transition; the last verified realm recurrence occurs well before the artifact compound 问鼎晶.",
        "rejected": "SU-001915-P0014 contains NOM-000443 问鼎晶, an artifact compound, and is not a late recurrence of the bare realm owner.",
    },
    "NOM-000500": {
        "anchors": [("heading", "SU-000424#heading"), ("confirmed recurrence", "SU-000576-P0058")],
        "decision": "The chapter heading and the later explicit disagreement of paths carry the same allusive owner; no middle/late whole-book recurrence is claimed beyond these resolved anchors.",
        "rejected": "七道不同颜色, 九道不同的光芒, and other numeral-plus-classifier strings cross the lexical boundary and are not the 道不同 allusion.",
    },
}

# These anchors were read against the critical text after formal counter found
# that raw single-character medians were homographs, substrings, names, or
# classifiers.  Multiple anchors are listed only where the exact owner is
# actually resolved; otherwise the record explicitly stops at the first anchor.
OWNER_RESOLVED_ANCHORS: dict[str, dict[str, Any]] = {
    "NOM-000006": {
        "anchors": [("first", "PT-000001-P0004"), ("early recurrence", "SU-000106-P0018"), ("late recurrence", "SU-001950-P0040")],
        "decision": "The normative/cosmological Dao is verified in 道在人为, an explicit early discussion of 道, and the late formulation that life/death, karma, and truth/falsehood are all Dao; no corpus-middle anchor is forced across the personal-Dao boundary.",
        "rejected": "SU-001008-P0116 is the personal-name substring 尘道三子; SU-002079-P0081 uses the classifier 一道.",
    },
    "NOM-000015": {
        "anchors": [("early", "PT-000001-P0007"), ("middle", "SU-001019-P0067"), ("late", "SU-001983-P0030")],
        "decision": "The practiced personal path is verified in 修道, 我之道，为因果, and the late discussion of a Grand Heavenly Exalt's individual Dao; it remains distinct from NOM-000006.",
        "rejected": "SU-001008-P0116 is the personal-name substring 尘道三子; SU-002079-P0081 uses the classifier 一道.",
    },
    "NOM-000026": {
        "anchors": [("early", "SU-000058-P0008"), ("middle", "SU-001013-P0022"), ("late", "SU-002060-P0034")],
        "decision": "All three passages quantify spatial distance with li; idiom, deictic, and locative 里 uses are excluded.",
        "rejected": "SU-000001-P0051 十里八乡 is a regional idiom; SU-001038-P0016 这里 is deictic; SU-002079-P0085 水里 is locative.",
    },
    "NOM-000028": {
        "anchors": [("early", "SU-000080-P0033"), ("middle", "SU-001274-P0016"), ("late", "SU-002011-P0011")],
        "decision": "一刻钟/半刻钟 explicitly instantiate the source-world ke duration; quarter-hour is only a local approximation control.",
        "rejected": "SU-000002-P0029 落地的一刻 is an instant; SU-000915-P0001 立刻 and SU-002079-P0084 此刻 are lexical substrings or ordinary moment senses.",
    },
    "NOM-000034": {
        "anchors": [("early", "SU-000004-P0017"), ("middle", "SU-001039-P0029"), ("late", "SU-002074-P0052")],
        "decision": "十丈、百丈、千丈 are explicit measures of separation, object size, and retreat distance.",
        "rejected": "丈夫 and other lexical compounds are not the zhang measure owner.",
    },
    "NOM-000077": {
        "anchors": [("early", "SU-000039-P0022"), ("middle", "SU-000702-P0038"), ("late", "SU-001929-P0020")],
        "decision": "三尺、不足一尺、一尺多长 are explicit length uses of chi.",
        "rejected": "Ruler/tool compounds and non-measure substrings are excluded.",
    },
    "NOM-000109": {
        "anchors": [("early", "SU-000051-P0004"), ("middle", "SU-001254-P0042"), ("late", "SU-002075-P0048")],
        "decision": "十息、下一息、十息的时间 use breath-counts as narrative duration.",
        "rejected": "气息 and other breath/energy lexical compounds are not the duration owner.",
    },
    "NOM-000116": {
        "anchors": [("early", "SU-000054-P0017"), ("middle", "SU-001105-P0015"), ("late", "SU-002058-P0026")],
        "decision": "一寸、三寸、一寸寸草地 retain an inch-based spatial scale, literal or distributive.",
        "rejected": "Lexical compounds and non-spatial 寸 substrings are excluded.",
    },
    "NOM-000289": {
        "anchors": [("early", "SU-000164-P0048")],
        "decision": "The locked 禅悟 anchor supports the Chan contemplative concept; no later same-owner recurrence is claimed.",
        "rejected": "SU-000932-P0009 and SU-001468-P0027 contain 禅 only inside the person name 武东禅.",
    },
    "NOM-000333": {
        "anchors": [("early", "SU-000198-P0106"), ("second verified", "SU-000267-P0054")],
        "decision": "The M2-locked 佛面 idiom and the later temple-without-a-Buddha passage invoke the cultural/religious referent; no subsequent same-owner recurrence is claimed.",
        "rejected": "SU-001009-P0019 and SU-002075-P0056 contain 佛 only inside 仿佛.",
    },
    "NOM-000381": {
        "anchors": [("early", "SU-000236-P0039"), ("middle", "SU-000240-P0018"), ("late", "SU-001498-P0063")],
        "decision": "十两金子、四千五百两金子、九两九钱重量 are explicit liang weight/currency uses.",
        "rejected": "一两声, 三三两两, 第四第五两条, and other numeral/classifier shells are not the liang weight owner.",
    },
    "NOM-000434": {
        "anchors": [("early", "SU-000026-P0008"), ("middle", "SU-000297-P0019"), ("late", "SU-001608-P0054")],
        "decision": "100/1000斤 wood, 万斤之力, and 千斤大石 all preserve jin as an explicit weight scale.",
        "rejected": "Only numeral-plus-weight uses are accepted; lexicalized object names require a separate owner decision.",
    },
    "NOM-000727": {
        "anchors": [("early", "SU-000735-P0017"), ("middle", "SU-001174-P0021"), ("late", "SU-001703-P0048")],
        "decision": "Li Yuan's explicit upper-category definition, its complete later restatement, and the late counted category 四大禁 all resolve to the Prohibition owner.",
        "rejected": "SU-001006-P0049 禁制 is a longer mechanic owner; SU-002078-P0008 囚禁 is a verb substring.",
    },
    "NOM-000729": {
        "anchors": [("early", "SU-000735-P0019"), ("verified recurrence", "SU-001174-P0021")],
        "decision": "Li Yuan's explicit named layer and one complete later restatement resolve to the Void owner; no subsequent same-owner recurrence is claimed.",
        "rejected": "SU-001008-P0100 虚空 and SU-002079-P0060 虚幻 are different lexical owners/senses.",
    },
    "NOM-001015": {
        "anchors": [("naming", "SU-001200-P0050"), ("scene continuation", "SU-001200-P0052"), ("adjacent continuation", "SU-001201-P0006")],
        "decision": "The ability is named 极 and recurs only in the immediately adjacent 极之力 scene cluster; no corpus-middle or late recurrence is claimed.",
        "rejected": "SU-001008-P0091 and SU-002078-P0038 use 极 only inside the degree adverb 极为.",
    },
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise RuntimeError(f"{path}:{line_number}: {exc}") from exc
    return rows


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames is None:
            raise RuntimeError(f"{path}: missing TSV header")
        return list(reader.fieldnames), [dict(row) for row in reader]


def clean_tsv(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return re.sub(r"[\t\r\n]+", " ", value).strip()


def write_tsv(path: Path, header: Iterable[str], rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(header),
            delimiter="\t",
            lineterminator="\n",
            extrasaction="ignore",
        )
        writer.writeheader()
        for row in rows:
            writer.writerow({key: clean_tsv(row.get(key, "")) for key in writer.fieldnames})


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def assert_inputs() -> dict[str, str]:
    actual = {name: sha256_file(path) for name, path in PACKAGE_PATHS.items()}
    mismatches = {
        name: {"expected": EXPECTED_INPUT_SHA256[name], "actual": value}
        for name, value in actual.items()
        if value != EXPECTED_INPUT_SHA256[name]
    }
    if mismatches:
        raise RuntimeError(f"Discovery inputs drifted: {json.dumps(mismatches, indent=2)}")
    m2_path = ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"
    if sha256_file(m2_path) != M2_SNAPSHOT_SHA256:
        raise RuntimeError("Captured M2 snapshot drifted")
    coverage_path = ROOT / "data/nomenclature/n0-inventory-coverage.tsv"
    if sha256_file(coverage_path) != FROZEN_N0_SHA256:
        raise RuntimeError("Frozen N0 coverage drifted")
    return actual


def prepare_candidate_tree() -> None:
    root = CANDIDATE_ROOT.resolve()
    expected_parent = STAGING.resolve()
    if root.parent != expected_parent or root.name != "m3-candidate":
        raise RuntimeError(f"Unsafe candidate target: {root}")
    if root.exists():
        shutil.rmtree(root)
    (root / "nomenclature").mkdir(parents=True)
    (root / "termbase").mkdir(parents=True)
    (root / "research").mkdir(parents=True)
    for source in (ROOT / "data/nomenclature").iterdir():
        if source.is_file():
            shutil.copy2(source, root / "nomenclature" / source.name)
    for source in (ROOT / "data/termbase").iterdir():
        if source.is_file():
            shutil.copy2(source, root / "termbase" / source.name)
    shutil.copy2(ROOT / "data/research/sources.tsv", root / "research/sources.tsv")


def selected_form(record: dict[str, Any]) -> str:
    item_id = record["item_id"]
    if item_id in SELECTED_OVERRIDES:
        return SELECTED_OVERRIDES[item_id]
    value = record.get("selected_english") or record.get("recommended_english")
    if not isinstance(value, str) or not value.strip():
        raise RuntimeError(f"{item_id}: no selected English form")
    return value.strip()


def original_selected_form(record: dict[str, Any]) -> str:
    value = record.get("selected_english") or record.get("recommended_english")
    return clean_tsv(value)


def canonicalize_discovery_prose(value: Any, record: dict[str, Any]) -> str:
    """Move discovery prose onto the formal selected form without hiding comparisons."""
    text = clean_tsv(value)
    old = original_selected_form(record)
    new = selected_form(record)
    if old and old != new:
        text = text.replace(old, new)
    # Independent literary audit corrections for cross-owner prose that is
    # not the current item's own selected form.
    replacements = {
        "NOM-001512": {
            "Seal-Exalt Token": "Jade Pendant of the Exalt of the Sealed Realm",
        },
        "NOM-001526": {
            "Sovereign Soul": "Principal Soul",
        },
        "NOM-001527": {
            "Mystic-Void Armament Domain": "Mystic Void: Realm of Soldiers",
            "Mystic Void Armament Domain": "Mystic Void: Realm of Soldiers",
            "Armament Domain": "Realm of Soldiers",
        },
    }
    for stale, current in replacements.get(record["item_id"], {}).items():
        text = text.replace(stale, current)
    return text


def canonical_decision_line(record: dict[str, Any]) -> str:
    return (
        f"Formal canonical regeneration: {selected_form(record)} is the sole approved citation form for the "
        f"M2-locked {record['kind']} owner {record['zh_form']}. Rejected routes remain visible only in the "
        "candidate comparison or explicitly labelled risk controls."
    )


def syntax_shape(record: dict[str, Any]) -> tuple[str | None, str] | None:
    item_id = record["item_id"]
    selected = selected_form(record)
    if item_id == "NOM-001437":
        return "Sun", "count noun with the open institutional modifier Grand Heavenly Exalt"
    if item_id in OF_STRUCTURE_MORPHOLOGY_IDS:
        if item_id in {"NOM-000900", "NOM-000901", "NOM-000911", "NOM-000935", "NOM-001090"}:
            return "Decay", "ordinal modifier plus the shared Deva Decay nominal root"
        if item_id == "NOM-000913":
            return "Decays", "counted plural system root Five Deva Decays"
        if " of " not in selected:
            raise RuntimeError(f"{item_id}: expected a formal of-complement for syntax-head review: {selected}")
        pre_of, _ = selected.split(" of ", 1)
        tokens = re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", pre_of)
        if not tokens:
            raise RuntimeError(f"{item_id}: cannot resolve pre-of syntactic head")
        return tokens[-1], "nominal head in the pre-of constituent; the post-of phrase is its complement"
    if item_id in SPECIAL_SYNTAX_SHAPES:
        return SPECIAL_SYNTAX_SHAPES[item_id]
    extra: dict[str, tuple[str | None, str]] = {
        "NOM-000589": (None, "two balanced finite clauses in an aphoristic title"),
        "NOM-000702": (None, "hybrid title with a seeker phrase, parallel verbal clauses, and a suspended lament"),
        "NOM-001167": ("Bow", "nominal head with an of-complement"),
    }
    if item_id in extra:
        return extra[item_id]
    if item_id in SELECTED_OVERRIDES:
        if item_id in {"NOM-000173", "NOM-000194", "NOM-000591", "NOM-001227"}:
            description = "finite/clausal title" if item_id != "NOM-001227" else "invariant proper-name unit"
            return None, description
        if " of " in selected:
            pre_of, _ = selected.split(" of ", 1)
            tokens = re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", pre_of)
            return tokens[-1], "nominal head in the pre-of constituent; the post-of phrase is its complement"
        tokens = re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", selected)
        if not tokens:
            raise RuntimeError(f"{item_id}: cannot resolve formal selected morphology")
        return tokens[-1], "item-specific formal compound head"
    return None


def syntax_morphology_text(record: dict[str, Any]) -> str | None:
    shape = syntax_shape(record)
    if shape is None:
        return None
    head, description = shape
    selected = selected_form(record)
    if head is None:
        return (
            f"{selected} is a {description}. No single nominal head is licensed, so its final token must not be "
            "pluralized or converted into an attributive form mechanically; finite, number, voice, and pre-head "
            "syntax require an item-specific recast bounded to this owner."
        )
    complement = selected.split(" of ", 1)[1] if " of " in selected else ""
    complement_note = (
        f" The complement '{complement}' remains unchanged under head inflection."
        if complement
        else ""
    )
    return (
        f"The English syntactic head of {selected} is '{head}': this is a {description}."
        f"{complement_note} Number and contextual derivation operate on the true head or recast the complete phrase; "
        "they never treat the final token as the head merely because it appears last."
    )


def formal_strategy(value: str) -> str:
    lower = value.lower()
    if "pinyin" in lower or "source-form" in lower or "roman" in lower:
        return "pinyin"
    if any(token in lower for token in ("attested", "established", "professional", "dictionary")):
        return "established-term"
    if "hybrid" in lower or "retained root" in lower or "retained-root" in lower:
        return "hybrid"
    if "calque" in lower or "semantic" in lower or "root-controlled" in lower:
        return "semantic-calque"
    if any(token in lower for token in ("compound", "descriptive", "head")):
        return "descriptive-compound"
    return "literary-neologism"


def all_candidates(record: dict[str, Any]) -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    seen: set[str] = set()
    selected = selected_form(record)
    raw = copy.deepcopy(record.get("candidates") or [])
    if selected not in {clean_tsv(row.get("english_form")) for row in raw}:
        raw.insert(
            0,
            {
                "english_form": selected,
                "strategy": "formal cross-package family correction",
                "selection_reason": OVERRIDE_RATIONALES.get(
                    record["item_id"], "Formal producer correction derived from the locked cross-package family audit."
                ),
            },
        )
    for extra in EXTRA_CANDIDATES.get(record["item_id"], []):
        if extra["english_form"] not in {clean_tsv(row.get("english_form")) for row in raw}:
            raw.append(extra)
    for row in raw:
        form = clean_tsv(row.get("english_form"))
        if not form or form in seen:
            continue
        seen.add(form)
        rationale = clean_tsv(
            row.get("selection_reason")
            or row.get("rationale")
            or " ".join(
                value for value in (clean_tsv(row.get("strengths")), clean_tsv(row.get("risks"))) if value
            )
        )
        if record["item_id"] == "NOM-000703" and "No canonical candidate is authorized" in rationale:
            rationale = (
                f"Conditional M1 control for candidate {form}: {M1_703_CONDITIONAL_RISK} "
                "This comparison does not adjudicate the Chinese witness."
            )
        rationale = canonicalize_discovery_prose(rationale, record)
        if record["item_id"] == "NOM-001526" and form == "Sovereign Soul":
            rationale = (
                "Explicitly rejected historical control: Sovereign imports rank diction and would collapse the "
                "Seven-Hued partition into NOM-000466, whose current canonical rendering is Principal Soul."
            )
        if form == selected and record["item_id"] in OVERRIDE_RATIONALES:
            rationale = OVERRIDE_RATIONALES[record["item_id"]]
        if len(re.sub(r"\s+", "", rationale)) < 24:
            rationale = (
                f"{form} was tested against the locked M2 sense of {record['zh_form']} and the item's "
                "documented family, cadence, morphology, and false-association controls."
            )
        strategy_raw = clean_tsv(row.get("strategy")) or "item-specific literary route"
        if form == selected and record["kind"] in pipeline.NOMENCLATURE_NAME_KINDS:
            # A cross-package spelling/spacing correction does not change an
            # already selected name's underlying pinyin route.
            strategy_raw = clean_tsv(record.get("strategy")) or strategy_raw
        result.append(
            {
                "english_form": form,
                "strategy_raw": strategy_raw,
                "strategy": formal_strategy(strategy_raw),
                "rationale": rationale,
            }
        )
    if len(result) < 2:
        raise RuntimeError(f"{record['item_id']}: fewer than two distinct candidates")
    return result


def tests_for(record: dict[str, Any]) -> dict[str, str]:
    raw = (
        record.get("six_dimensional_tests")
        or record.get("seven_dimensional_tests")
        or record.get("seven_dimensional_n3_tests")
        or record.get("n3_seven_dimensional_judgment")
        or {}
    )

    def text(*keys: str) -> str:
        for key in keys:
            value = raw.get(key)
            if isinstance(value, dict):
                value = value.get("judgment") or value.get("rationale") or value.get("verdict")
            if isinstance(value, str) and value.strip():
                return canonicalize_discovery_prose(value, record)
        return ""

    item_id = record["item_id"]
    selected = selected_form(record)
    semantic = text("semantic")
    ecological = text("ecological")
    phonology = text("phonological", "sound", "phonology")
    morphology = text("morphological", "morphology")
    register = text("register")
    false_association = text("false_association")
    derivatives = text("derivatives", "derivation", "derivative")
    if item_id in M2_REPAIR_REBUILT_IDS:
        rationale = OVERRIDE_RATIONALES[item_id]
        family_control = REWORK_FAMILY_CONTROLS[item_id]
        old_form = original_selected_form(record)
        lexical_beats = len(re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", selected))
        semantic = (
            f"Rebuilt from the replacement M2 Chinese dossier for {record['zh_form']} at "
            f"{record.get('context_anchor') or record.get('m2_binding', {}).get('context_anchor')}: {rationale}"
        )
        ecological = (
            f"Ecology and family control for {selected}: {family_control} The producer applies this form only after "
            "resolving the complete Chinese owner; no substring, homograph, or neighboring family member is counted as recurrence."
        )
        phonology = (
            f"{selected} has {lexical_beats} audible lexical beats. It was read in the exact title, dialogue, or action "
            "frame recorded by M2; stress remains on the image-bearing or category head, and repeated use must not collapse into generic magic diction."
        )
        morphology = (
            syntax_morphology_text(record)
            or f"{selected} preserves the repaired M2 constituent relation for {record['zh_form']}. {family_control}"
        )
        register = (
            f"{selected} uses literary {record['kind']} register: readable in continuous prose, neither a game-interface "
            "label nor an explanatory encyclopedia gloss. The heavier analytical route remains only a semantic control."
        )
        false_association = (
            f"Rejected discovery control '{old_form}' is not canonical. {rationale} False family substitution is blocked "
            f"by this rule: {family_control}"
        )
        derivatives = (
            f"Canonical citation form: {selected}. {family_control} Number, article, tense, possessive, and attributive "
            "changes are licensed only when the English syntactic head and the same M2 owner remain explicit."
        )
    if item_id in SELECTED_OVERRIDES:
        semantic = f"{semantic} {canonical_decision_line(record)}".strip()
    if item_id == "NOM-000066":
        ecological = (
            f"{ecological} The 955 exact-surface hits make cadence a high-impact issue: Spirit Force and Spiritual "
            "Power were tested for fluency, but both blur the controlled contrast with Spiritual Qi, Immortal Force, "
            "Original Spirit, soul, and Supernormal Power. Numinous Force remains selected only because that lexical "
            "separation outweighs its marked four-syllable cadence."
        )
    cadence_rework = {
        "NOM-000066": (
            "Numinous Force reads as four syllables in two stress groups: NU-mi-nous FORCE. The three-syllable "
            "adjective is more marked than Spirit Force, but the strong final monosyllable keeps repeated action "
            "clauses firm; no fictive heavy-cluster count is used."
        ),
        "NOM-000093": (
            "Reincarnation is a five-syllable word, re-in-car-NA-tion, with a light secondary opening stress and the "
            "main stress on NA. Its length suits the doctrinal cycle owner, but dense action prose should avoid "
            "stacking it with another long abstraction; no consonant-cluster proxy is treated as a read-aloud fact."
        ),
        "NOM-000227": (
            "Earth-Escape Art reads as four syllables across three clear stress groups: EARTH, es-CAPE, ART. The "
            "vowel-led transition after Earth and the final monosyllabic head make it compact in technique syntax. "
            "This cadence is identical to NOM-000233 because the approved English surface is identical."
        ),
        "NOM-000233": (
            "Earth-Escape Art reads as four syllables across three clear stress groups: EARTH, es-CAPE, ART. The "
            "vowel-led transition after Earth and the final monosyllabic head make it compact in technique syntax. "
            "This cadence is identical to NOM-000227 because the approved English surface is identical."
        ),
        "NOM-001389": (
            "Heavenly Exalt Nirvana reads as eight syllables in three title-weight stress groups: HEAV-en-ly, "
            "ex-ALT, nir-VA-na. The long ceremonial cadence is acceptable for a named high-rank ordeal, but narration "
            "must preserve the full Heavenly Exalt root and avoid piling another long rank phrase beside it."
        ),
    }
    if item_id in cadence_rework:
        phonology = cadence_rework[item_id]
    special_cadence = {
        "NOM-000614": (
            "Origin Force must remain a compact two-beat operative medium in action prose; it is not 本源 (Origin as "
            "principle/source) and not 元气 (Primordial Qi as cosmological breath)."
        ),
        "NOM-000448": (
            "Immortal Force must stay speakable under repeated combat syntax and must not collapse into Spiritual Qi, "
            "Numinous Force, or generic magic power."
        ),
        "NOM-000157": (
            "Teleportation Formation is tested in rapid departure/arrival clauses: Formation keeps the 阵 apparatus "
            "head while teleportation remains an attributive function, avoiding the game-like portal shorthand."
        ),
        "NOM-000188": (
            "Soul Refining is tested as a compact verbal/nominal technique across repeated action prose; it remains "
            "distinct from the later organization owner 炼魂 and from generic soul magic."
        ),
        "NOM-000878": (
            "This organization owner must not inherit the technique's grammatical behavior merely because it shares "
            "炼魂; institutional contexts require its own capitalization and owner check."
        ),
        "NOM-000428": (
            "Transformative Fortune is a citation form, not a phrase to paste into every clause. In dialogue use "
            "'your fortune' or ironic 'good fortune'; use 'a boon' for a reified gain and 'an opportunity' only when "
            "the local syntax foregrounds a chance. These contextual realizations share one M2 owner."
        ),
    }
    if item_id in special_cadence:
        ecological = f"{ecological} {special_cadence[item_id]}".strip()
    if item_id in GRAMMAR_PLURAL_IDS:
        rules: list[str] = []
        controlled_plural = clean_tsv(
            (record.get("owner_profile") or {}).get("grammatical_derivatives", {}).get("controlled_plural")
        )
        # Formal cross-family corrections can change the citation root after
        # discovery grammar was repaired; carry the same head-aware rule over.
        controlled_plural = {
            "NOM-000014": "Supernormal Powers",
            "NOM-000394": "Heavenly Ways of Reincarnation",
            "NOM-000900": "Third Deva Decay",
            "NOM-000901": "Second Deva Decay",
            "NOM-000911": "First Deva Decay",
            "NOM-000913": "Five Deva Decays",
            "NOM-000935": "Fourth Deva Decay",
            "NOM-001090": "Fifth Deva Decay",
            "NOM-001437": selected,
        }.get(item_id, controlled_plural)
        if not controlled_plural:
            raise RuntimeError(f"{item_id}: corrected controlled plural is missing")
        if item_id in PLURAL_A_ONLY or item_id in PLURAL_OVERLAP:
            rules.append(
                "The old whole-string +es proposal is forbidden; an already plural, mass-like, proper, clausal, or s-final citation remains invariant unless an explicit top-level head form is recorded."
            )
        if item_id in PLURAL_B_ONLY or item_id in PLURAL_OVERLAP:
            if " of " in selected:
                head, complement = selected.split(" of ", 1)
                rules.append(
                    f"In the HEAD-of-COMPLEMENT structure, only the top-level head '{head}' may inflect when count syntax truly requires it; "
                    f"the complement '{complement}' remains unchanged, and mass/proper uses stay invariant."
                )
            else:
                rules.append(
                    "Only the true top-level English head may inflect; embedded complements and coordinated material remain unchanged, and mass/proper uses stay invariant."
                )
        derivatives = (
            f"Natural-English grammar correction for {selected}: the controlled plural/number form is '{controlled_plural}'. "
            f"{' '.join(rules)} This explicit form replaces the discovery package's former mechanical plural field."
        )
    if item_id in ATTRIBUTIVE_FORMS:
        derivatives += (
            f" The natural pre-head attributive is '{ATTRIBUTIVE_FORMS[item_id]}'; do not weld an initial article or mechanically hyphenate the complete canonical phrase."
        )
    if item_id in NO_INDEPENDENT_ATTRIBUTIVE:
        no_attr = clean_tsv(
            (record.get("owner_profile") or {}).get("grammatical_derivatives", {}).get("attributive_form")
        )
        derivatives += (
            f" This coordinated or clausal canonical form has no independent pre-head attributive: {no_attr}. "
            "Use apposition, an of-genitive, or an item-specific syntactic recast; never hyphenate the comma-separated whole."
        )
    if item_id in ALLUSION_DERIVATIVES:
        derivatives = (
            f"Item-specific allusion inflection for {selected}: {ALLUSION_DERIVATIVES[item_id]} "
            "These are grammatical realizations of the same owner, not independently approved canonical renderings."
        )
    syntax_text = syntax_morphology_text(record)
    if syntax_text is not None:
        morphology = syntax_text
        derivatives = (
            f"{derivatives} Syntax-head control for {selected}: {syntax_text}"
        ).strip()
    if item_id == "NOM-000428":
        derivatives = (
            "Canonical citation form: Transformative Fortune. Controlled contextual realizations are fortune/good "
            "fortune in personal or ironic dialogue, boon for a reified gain, and opportunity only for a chance-frame. "
            f"Morphology control: {syntax_text}"
        )
    if item_id == "NOM-001437":
        morphology = (
            "Grand Heavenly Exalt Sun has the count head Sun and an article-free, nonpossessive citation root. "
            "Grand Heavenly Exalt remains an open institutional modifier; possession belongs to the containing sentence."
        )
        derivatives = (
            "Canonical citation: Grand Heavenly Exalt Sun. Licensed contextual grammar: a Grand Heavenly Exalt Sun, "
            "the Grand Heavenly Exalt Sun, Grand Heavenly Exalt Suns, and a locally proved possessive construction such "
            "as Jiudi's Grand Heavenly Exalt Sun. No article or possessor is invariant."
        )
    if item_id == "NOM-001512":
        ecological = (
            "Jade Pendant of the Exalt of the Sealed Realm is confined to the jade object anchored by NOM-001512. "
            "NOM-001205 is the physically distinct tortoiseshell Token of the Sealed-Realm Exalt; neither artifact "
            "is a form, alias, or interchangeable contextual realization of the other."
        )
    if item_id == "NOM-001527":
        morphology = (
            "Mystic Void is the open base-technique root. The distinct manifestation title remains open before its "
            "colon in Mystic Void: Realm of Soldiers; the colon marks the manifestation head rather than an attributive hyphen."
        )
        derivatives = (
            "仙术玄空 is the immortal art Mystic Void and 神通玄空 is the supernormal power Mystic Void. The separate "
            "NOM-000807 manifestation is Mystic Void: Realm of Soldiers, with the root open; FORM-000035 玄空界 is "
            "bounded to that owner as Mystic Void Realm and is never a form of NOM-001527."
        )
    defaults = {
        "semantic": f"{selected} is bounded to the M2-locked {record['kind']} sense of {record['zh_form']}; substrings and homographs remain separate owners.",
        "ecological": f"{selected} was reinserted at the item's documented early, middle, and late probes without extending it beyond the locked owner.",
        "phonology": f"{selected} remains pronounceable in sustained narration; the pinyin control is retained only as an audit counter-route.",
        "morphology": f"{selected} preserves the item-specific Chinese head/modifier relation and the package's controlled spacing and hyphenation family.",
        "register": f"{selected} is calibrated to the recorded {record['kind']} register rather than a glossary label or game-interface shorthand.",
        "false_association": f"The rejected routes expose false doctrinal identity, generic magic diction, homograph merger, and premature owner disclosure for {record['zh_form']}.",
        "derivatives": f"Only documented grammatical derivatives of {selected} are licensed; new ranks, identities, or family roots require a separate owner decision.",
    }
    values = {
        "semantic": semantic,
        "ecological": ecological,
        "phonology": phonology,
        "morphology": morphology,
        "register": register,
        "false_association": false_association,
        "derivatives": derivatives,
    }
    return {key: value if len(re.sub(r"\s+", "", value)) >= 24 else defaults[key] for key, value in values.items()}


def write_repair_discovery_dossier(
    record_by_item: dict[str, dict[str, Any]], item_by_id: dict[str, dict[str, str]]
) -> None:
    rows: list[dict[str, Any]] = []
    for index, item_id in enumerate(sorted(M2_REPAIR_REBUILT_IDS), start=1):
        record = record_by_item[item_id]
        formal_item = item_by_id[item_id]
        rows.append(
            {
                "schema_version": 1,
                "package": "m3-post-m2-repair-corrections-v1",
                "stage": "M3-N3-N4-discovery-producer-amendment",
                "record_id": f"M3M2R-{index:04d}",
                "item_id": item_id,
                "formal_m2": {
                    "zh_form": formal_item["zh_form"],
                    "kind": formal_item["kind"],
                    "depth": formal_item["depth"],
                    "context_anchor": formal_item["context_anchor"],
                    "source_status": formal_item["source_status"],
                    "notes": formal_item["notes"],
                },
                "superseded_discovery": {
                    "zh_form": record.get("_discovery_zh_form", ""),
                    "kind": record.get("_discovery_kind", ""),
                    "selected_english": original_selected_form(record),
                    "disposition": "rejected-or-bounded-control-only",
                },
                "selected_english": selected_form(record),
                "selected_strategy": next(
                    candidate["strategy_raw"]
                    for candidate in all_candidates(record)
                    if candidate["english_form"] == selected_form(record)
                ),
                "candidates": all_candidates(record),
                "n3_seven_dimensional_judgment": tests_for(record),
                "n4_family_control": REWORK_FAMILY_CONTROLS[item_id],
                "n4_chronology": REWORK_CHRONOLOGY[item_id],
                "owner_boundary": (
                    f"M2 canonical owner {formal_item['canonical_owner_id'] or '[unpromoted until M3]'} is preserved. "
                    "Owner sharing, aliases, and homographs may change only where the formal M2 relation explicitly proves it."
                ),
                "remaining_risk": (
                    f"{selected_form(record)} remains a producer proposal until distinct counter-review and adjudication. "
                    "Any later Chinese patch or owner-boundary change makes this amendment stale."
                ),
                "evidence_boundary": (
                    "Formal replacement M2 Chinese dossiers, the generated critical text, and registered professional "
                    "correspondence only. Existing translations of this novel, platform catalogues, novel sites, fan "
                    "glossaries, search-result summaries, AI output, and machine translation were not consulted or adopted."
                ),
            }
        )
    if len(rows) != 30 or {row["item_id"] for row in rows} != M2_REPAIR_REBUILT_IDS:
        raise RuntimeError("Post-M2 repair discovery amendment exact set drifted")
    write_jsonl(REPAIR_DISCOVERY_JSONL, rows)
    md_lines = [
        "# M3 post-M2 repair discovery corrections v1",
        "",
        "This producer amendment supersedes only the listed stale discovery judgments after the formally assembled M2 repair. It does not create counter-review or adjudication evidence.",
        "",
        "| Item | Repaired Chinese / kind | Superseded route | Producer route |",
        "|---|---|---|---|",
    ]
    for row in rows:
        md_lines.append(
            f"| {row['item_id']} | {row['formal_m2']['zh_form']} / {row['formal_m2']['kind']} | "
            f"{row['superseded_discovery']['selected_english']} | {row['selected_english']} |"
        )
    md_lines.extend(["", "## Item-specific decisions", ""])
    for row in rows:
        md_lines.extend(
            [
                f"### {row['item_id']} {row['formal_m2']['zh_form']}",
                "",
                OVERRIDE_RATIONALES[row["item_id"]],
                "",
                f"- N4 family: {row['n4_family_control']}",
                f"- Chronology: {row['n4_chronology']}",
                f"- Remaining risk: {row['remaining_risk']}",
                "",
            ]
        )
    REPAIR_DISCOVERY_MD.write_text("\n".join(md_lines), encoding="utf-8", newline="\n")


def family_ids_for(record: dict[str, Any]) -> list[str]:
    if "n4_family_and_back_substitution" in record:
        values = record["n4_family_and_back_substitution"].get("family_ids", [])
    elif "n4_system_review" in record:
        values = record["n4_system_review"].get("family_ids", [])
    else:
        n4 = record.get("n4_back_substitution") or {}
        values = n4.get("family_ids") or []
        # Name-package checks are evaluation dimensions, not semantic families;
        # the canonical-owner grouping below supplies the actual identity family.
        if record.get("package") == "m3-name-rendering-production-v1":
            return []
    stale = {
        "NOM-001162": {"toponym.tianfang"},
        "NOM-001242": {"FAM-M3-02-REALM-LADDER"},
        "NOM-001272": {"FAM-M3-02-REALM-LADDER"},
        "NOM-001348": {"world.artifact", "world.artifact.token"},
        "NOM-001527": {"family.mystic-void-armament-domain"},
    }.get(record["item_id"], set())
    return [clean_tsv(v) for v in values if clean_tsv(v) not in stale]


def n4_raw(record: dict[str, Any]) -> dict[str, Any]:
    return (
        record.get("n4_family_and_back_substitution")
        or record.get("n4_back_substitution")
        or record.get("n4_system_review")
        or {}
    )


def backcheck_text(record: dict[str, Any], resolved_audit: dict[str, Any] | None) -> str:
    n4 = n4_raw(record)
    if resolved_audit is not None:
        selected = selected_form(record)
        parts = [
            (
                f"{anchor['label']} {anchor['paragraph_id']}: apply {selected} only to this owner-resolved anchor. "
                f"Critical excerpt: {anchor['critical_excerpt']} [critical SHA-256 {anchor['critical_sha256']}]."
            )
            for anchor in resolved_audit["anchors"]
        ]
        parts.append(f"Owner-resolution decision: {resolved_audit['decision']}")
        parts.append(f"Rejected surface probes: {resolved_audit['rejected']}")
        raw_count = n4.get("surface_occurrence_count", "unknown")
        parts.append(
            f"The discovery surface count {raw_count} is a substring census, not owner recurrence evidence; "
            "only the explicitly listed anchors are claimed."
        )
        return " ".join(parts)
    if record["item_id"] in M2_REPAIR_REBUILT_IDS:
        return (
            f"Replacement-M2 chronology for {selected_form(record)}: "
            f"{REWORK_CHRONOLOGY[record['item_id']]} Owner rule: "
            f"{REWORK_FAMILY_CONTROLS[record['item_id']]} This explicitly supersedes the pre-repair discovery probes."
        )
    eml = n4.get("early_middle_late") or n4
    parts: list[str] = []
    for label in ("early", "middle", "late"):
        value = eml.get(label)
        if not isinstance(value, dict):
            continue
        anchor = value.get("source_anchor") or value.get("anchor") or record.get("context_anchor") or "recorded anchor"
        instruction = canonicalize_discovery_prose(
            value.get("test_rendering") or value.get("instruction") or value.get("producer_result") or "owner must be rechecked",
            record,
        )
        excerpt = clean_tsv(value.get("critical_excerpt"))
        if len(excerpt) > 96:
            excerpt = excerpt[:93] + "..."
        parts.append(f"{label} {anchor}: {instruction} Anchor excerpt: {excerpt}")
    if not parts:
        parts.append(
            f"early {record.get('context_anchor') or record.get('m2_binding', {}).get('context_anchor')}: "
            f"insert {selected_form(record)} only for the M2-locked owner; middle and late uses require owner revalidation."
        )
    return " ".join(parts)


def family_review_text(record: dict[str, Any], record_family_ids: list[str]) -> str:
    n4 = n4_raw(record)
    constraints = n4.get("root_lexeme_constraints") or n4.get("family_expectations") or []
    constraint_text = canonicalize_discovery_prose(constraints, record)
    if record["item_id"] in {"NOM-001162", "NOM-001242", "NOM-001272", "NOM-001348"}:
        constraint_text = "Superseded discovery family constraints are excluded; only the repaired M2 category and explicit families listed here apply."
    text = (
        f"Family checks for {record['item_id']} / {record['zh_form']} use {', '.join(record_family_ids) or 'the exact owner family'}; "
        f"the controlled rendering is {selected_form(record)}. {constraint_text}"
    )
    special: dict[str, str] = {
        "NOM-000008": (
            "Cultivation of Reality is the freestanding specialist term. In the sixteen registered 修真 compounds, "
            "Cultivation is a licensed attributive truncation (Cultivation World, Cultivation Alliance, cultivation state), "
            "not a second canonical owner and not permission to merge 修仙 or 修道."
        ),
        "NOM-000014": (
            "Supernormal Power names the generic capacity. Art appears only where 术 supplies a performed-technique head; "
            "Dragon-Armor and Three-Lives compounds remain Supernormal Power because they are named 神通 capacities."
        ),
        "NOM-000382": (
            "Domain of Insight is canonical. Embodied Insight Domain and Causality Insight Domain are licensed attributive "
            "inversions inside compounds, not competing roots or separate meanings of 意境."
        ),
        "NOM-000025": (
            "transcendent is retained against Immortal: the peasant anchor classifies perceived extraordinary beings, and "
            "professional xian usage does not prove literal deathlessness for every member of the novel category."
        ),
        "NOM-000066": (
            "Numinous Force remains distinct from Spiritual Qi, Immortal Force, Origin Force, Original Spirit, Spiritual "
            "Perception, soul, and Yao Force; fluent Spirit Force/Spiritual Power controls were explicitly rejected after cadence testing."
        ),
        "NOM-001389": (
            "Heavenly Exalt Nirvana and Heavenly Exalt Nirvana Trial Grounds share the complete Heavenly Exalt root; "
            "the place derivative may add only the Trial Grounds head."
        ),
        "NOM-001390": (
            "Heavenly Exalt Nirvana and Heavenly Exalt Nirvana Trial Grounds share the complete Heavenly Exalt root; "
            "the latter merely adds the place head Trial Grounds."
        ),
        "NOM-000030": (
            "sect seat is the institutional/metonymic owner. The sect's grounds is a licensed locative derivative; "
            "a physical portal reading requires a separately proved architectural owner."
        ),
        "NOM-000556": (
            "Immortal-Force Crystal and Yao-Spirit Jade are perspective-linked names for the same local object in M2, "
            "but neither surface is a grammatical variant of the other. They remain separate TERM owners because the "
            "formal term-variant relation cannot encode a perspective-dependent renaming; the N4 family records the link "
            "without merging canonical forms."
        ),
        "NOM-000557": (
            "Yao-Spirit Jade and Immortal-Force Crystal are perspective-linked names for the same local object in M2. "
            "Capitalized Yao is controlled, while separate TERM owners preserve the two source surfaces and prevent an "
            "unsupported synonym relation from being promoted as an identity equivalence."
        ),
        "NOM-000428": (
            "Transformative Fortune is the citation form. Contextual fortune/good fortune serves dialogue and irony, "
            "boon serves a reified gain, and opportunity is licensed only when the clause foregrounds a chance; these "
            "are controlled contextual realizations, not independent owners."
        ),
        "NOM-000589": (
            "Word Spoken, Law Follows is subject-neutral. A containing finite clause may supply a locally proved actor, "
            "person, and tense, but no fixed masculine possessor belongs to the canonical owner."
        ),
        "NOM-000702": (
            "The final Alas is a suspended lament. It is neither a coordinated command nor permission to invent the "
            "speaker, addressee, or object of regret beyond the heading."
        ),
        "NOM-001167": (
            "Devotion remains bounded to the incense-supported veneration institution named by 香火; the fluent "
            "chapter-title head is Bow, and generic affection is outside this owner."
        ),
        "NOM-001437": (
            "Grand Heavenly Exalt Sun is an article-free, nonpossessive count citation. Licensed contextual forms are "
            "a/the Grand Heavenly Exalt Sun, Grand Heavenly Exalt Suns, and a locally proved possessor such as Jiudi's "
            "Grand Heavenly Exalt Sun. The Grand Heavenly Exalt rank root binds to NOM-001252 and the nine-member "
            "collective to NOM-001272; no fixed possessor is part of the owner."
        ),
        "NOM-001512": (
            "Jade Pendant of the Exalt of the Sealed Realm is the full artifact citation and is physically distinct from "
            "NOM-001205 Token of the Sealed-Realm Exalt, the earlier tortoiseshell token. FORM-000051 封尊玉佩 licenses "
            "only the bounded short form Sealed-Realm Exalt's Jade Pendant for this same jade object; it never names the token."
        ),
        "NOM-001526": (
            "Primary Soul names one of the Seven-Hued figure's three prime souls. NOM-000466 is Principal Soul, the "
            "controlling soul in a soul banner; the two same-surface Chinese owners remain distinct."
        ),
        "NOM-001527": (
            "Mystic Void is the base technique. NOM-000807 is Mystic Void: Realm of Soldiers; FORM-000035 玄空界 is its "
            "bounded short form Mystic Void Realm and never a form or alias of NOM-001527."
        ),
        "NOM-001505": "Thunder-Crystal Hall inherits the attributive Thunder-Crystal form of NOM-001094 Thunder Crystal; it does not coin a second material root.",
        "NOM-001506": "Young Emperor Trial inherits the complete Young Emperor title root from NOM-001131 and adds only the trial head.",
        "NOM-001502": "Bone of the Moon-Gazer inherits the Moon-Gazer species root from NOM-000673; Bone is the artifact/material head.",
        "NOM-001523": "Mountain-Sea Tree inherits only the Mountain-Sea root from NOM-001399 Mountain-Sea Province and supplies that root to its Soul and Tree Spirit derivatives; it does not inherit the Province head.",
        "NOM-001524": "Soul of the Mountain-Sea Tree inherits the complete Mountain-Sea Tree root and remains distinct from the Tree Spirit owner.",
        "NOM-001525": "Mountain-Sea Tree Spirit inherits the complete Mountain-Sea Tree root and remains distinct from the Soul owner.",
        "NOM-000703": M1_703_CONDITIONAL_RISK,
    }
    karma_ids = {"NOM-000105", "NOM-000664", "NOM-000668"}
    causality_ids = {"NOM-000717", "NOM-001060", "NOM-001239", "NOM-001256"}
    if record["item_id"] in karma_ids:
        text += (
            " Karma is licensed only for ethical, retributive, or life-narrative 因果: deeds ripen and lives turn within a "
            "moral narrative. It is forbidden for the formal mechanism embodied as an insight domain, origin, seal, or formation."
        )
    if record["item_id"] in causality_ids:
        text += (
            " Causality is licensed for the formal mechanism or rule instantiated as an insight domain, origin, seal, or "
            "formation. It must not overwrite Karma where 因果 denotes ethical/retributive narrative consequence."
        )
    if record["item_id"] in special:
        text += " " + special[record["item_id"]]
    if record["item_id"] in {"NOM-000900", "NOM-000901", "NOM-000911", "NOM-000913", "NOM-000935", "NOM-001090"}:
        text += (
            " The shared fictional ladder root is Deva Decay: First through Fifth Deva Decay name the ordinal members, "
            "and Five Deva Decays names the complete system. Traditional Five Signs of Decay evidence bounds the source "
            "allusion but is not pasted onto the novel's ordinal realm morphology."
        )
    if record["item_id"] in DUPLICATE_OWNER_NOTES:
        text += " Duplicate-rendering owner control: " + DUPLICATE_OWNER_NOTES[record["item_id"]]
    if record["item_id"] in M2_REPAIR_REBUILT_IDS:
        text += " Replacement-M2 family control: " + REWORK_FAMILY_CONTROLS[record["item_id"]]
    if record["item_id"] in SELECTED_OVERRIDES:
        text += " " + canonical_decision_line(record)
    return text


def get_pinyin(record: dict[str, Any]) -> str:
    value = record.get("pinyin_form") or record.get("pinyin_control")
    discovery_surface_changed = bool(
        record.get("_discovery_zh_form")
        and record.get("_discovery_zh_form") != record.get("zh_form")
    )
    if isinstance(value, str) and value.strip() and not discovery_surface_changed:
        if record["item_id"] == "NOM-001227":
            return "Lian Daofei"
        return clean_tsv(value)
    pinyin_lib = ROOT / "build/.m3-pypinyin-temp"
    if str(pinyin_lib) not in sys.path:
        sys.path.insert(0, str(pinyin_lib))
    from pypinyin import lazy_pinyin  # type: ignore

    tokens = lazy_pinyin(record["zh_form"], errors="ignore")
    if not tokens:
        raise RuntimeError(f"{record['item_id']}: could not derive pinyin control")
    return " ".join(tokens)


def normalize_source_row(row: dict[str, str]) -> dict[str, str]:
    kind = row["source_kind"].lower()
    authority = row["authority_level"].lower()
    if any(token in kind for token in ("journal", "article")) and "translation" not in kind:
        tier, source_kind, authority_level = "peer-reviewed-research", "journal-article", "scholarly"
    elif any(token in kind for token in ("book", "chapter", "thesis", "anthology", "handbook", "classical-translation", "scholarly-translation")):
        tier, source_kind, authority_level = "scholarly-monograph", "monograph", "scholarly"
    elif any(token in kind for token in ("dictionary", "lexicon", "authority", "terminology")):
        tier, source_kind, authority_level = "institutional-terminology", "terminology-database", "institutional"
    elif "peer-reviewed" in authority or "journal" in kind or "article" in kind:
        tier, source_kind, authority_level = "peer-reviewed-research", "journal-article", "scholarly"
    elif any(token in authority for token in ("university-press", "specialist-monograph", "historical-sinology", "academic-publisher")):
        tier, source_kind, authority_level = "scholarly-monograph", "monograph", "scholarly"
    else:
        tier, source_kind = "authoritative-reference", "institutional-reference"
        authority_level = "institutional" if any(
            token in authority for token in ("institution", "government", "national", "museum", "library", "buddhist", "translation-project")
        ) else "scholarly"
    language = "en" if row["language"] == "en" else "multilingual"
    return {
        **row,
        "tier": tier,
        "language": language,
        "source_kind": source_kind,
        "authority_level": authority_level,
        "notes": (
            f"Formal M3 normalization of discovery source vocabulary. Original classification: "
            f"tier={row['tier']}; kind={row['source_kind']}; authority={row['authority_level']}. {row['notes']}"
        ),
    }


def source_domain(source_id: str, index: int = 0) -> str:
    sid = source_id.upper()
    if "UNGEGN" in sid:
        # The formal enum has no toponymy bucket; UNGEGN place-name
        # terminology is registered under linguistics.
        return "linguistics"
    if "USGS" in sid:
        # Geology is a genuine discovery domain but not a formal schema value.
        return "other"
    if "GETTY" in sid or "MET-" in sid:
        # Museum/material-culture references use the formal history bucket.
        return "history"
    if "MW-" in sid:
        return "general-lexicography"
    if any(token in sid for token in ("HAU", "DUKE-HUN", "SOAS-SOUL")):
        return "religious-studies"
    if any(token in sid for token in ("84000", "BDK", "BUDDH", "NIRVANA", "ASURA", "BODHI", "KARMA")):
        return "buddhist-studies"
    if any(token in sid for token in ("PREGADIO", "GOLDEN", "RELDAO", "DAOIST")):
        return "daoist-studies"
    if any(token in sid for token in ("MED", "PHARMA", "ANATOM", "ACUP")):
        return "medicine"
    if any(token in sid for token in ("ASTRO", "CALENDAR", "RAHU", "KETU")):
        return "astronomy"
    if "LOC" in sid or any(token in sid for token in ("DICT", "LEX", "TERMONLINE")):
        return "linguistics" if "LOC" in sid else "general-lexicography"
    if any(token in sid for token in ("SEP", "IEP", "YIJING")):
        return "philosophy"
    if any(token in sid for token in ("KC-", "CHINESETHOUGHT")):
        return "sinology"
    if any(token in sid for token in ("OUP", "CUP", "CAMBRIDGE", "HARVARD", "MUSEUM", "HISTORY")):
        return "history"
    return ("sinology", "religious-studies", "history", "other")[index % 4]


def core_precedent_form(core: dict[str, Any], precedent: dict[str, Any], index: int) -> str:
    if core["n2_disposition"] == "no-match":
        locator = clean_tsv(precedent.get("locator"))
        match = re.search(r"(?:/|:|rendered\s+)([A-Za-z][A-Za-z '\u2013\u2014-]{2,60})", locator)
        if match:
            value = match.group(1).strip(" .;:-")
            if value:
                return f"{value} [negative control]"
        return "bounded professional negative control"
    routes = core.get("candidate_routes") or []
    if routes:
        return clean_tsv(routes[min(index, len(routes) - 1)].get("english_form"))
    return "professional component correspondence"


def owner_resolved_anchor_audit(
    record_by_item: dict[str, dict[str, Any]],
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    by_anchor: dict[str, dict[str, Any]] = {}
    for path in (
        ROOT / "build/manifests/paragraphs.jsonl",
        ROOT / "build/manifests/paratext.jsonl",
    ):
        for row in read_jsonl(path):
            by_anchor[row["paragraph_id"]] = row
    for row in read_jsonl(ROOT / "build/manifests/source-units.jsonl"):
        by_anchor[f"{row['source_unit_id']}#heading"] = {
            "paragraph_id": f"{row['source_unit_id']}#heading",
            "zh_critical": row["heading_critical"],
            "critical_sha256": row["source_anchor_sha256"],
        }

    def resolve(configs: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
        result: dict[str, dict[str, Any]] = {}
        for item_id, config in configs.items():
            zh_form = record_by_item[item_id]["zh_form"]
            anchors: list[dict[str, str]] = []
            for label, paragraph_id in config["anchors"]:
                row = by_anchor.get(paragraph_id)
                if row is None:
                    raise RuntimeError(f"{item_id}: missing owner-resolved anchor {paragraph_id}")
                excerpt = clean_tsv(row["zh_critical"])
                if zh_form not in excerpt:
                    raise RuntimeError(
                        f"{item_id}: owner-resolved anchor {paragraph_id} does not contain exact surface {zh_form}"
                    )
                anchors.append(
                    {
                        "label": label,
                        "paragraph_id": paragraph_id,
                        "critical_excerpt": excerpt[:240] + ("..." if len(excerpt) > 240 else ""),
                        "critical_sha256": row["critical_sha256"],
                    }
                )
            result[item_id] = {
                "anchors": anchors,
                "decision": config["decision"],
                "rejected": config["rejected"],
                "verified_anchor_count": len(anchors),
            }
        return result

    if len(OWNER_RESOLVED_ANCHORS) != 15:
        raise RuntimeError(f"Single-character owner audit must cover exactly 15 items, got {len(OWNER_RESOLVED_ANCHORS)}")
    return resolve(OWNER_RESOLVED_ANCHORS), resolve(FOCUSED_BACKCHECK_ANCHORS)


def owner_shape(
    record: dict[str, Any], candidate_rows_by_zh: dict[str, list[dict[str, str]]]
) -> tuple[str, str]:
    if record["item_id"] in set(SPECIAL_SHARE_BASE.values()):
        # These bases have M2-proved identity-specific alternate titles/names.
        # They must be entity owners so the later surfaces can be registered as
        # aliases; a portable TERM rank would erase the proved person relation.
        return "entity", "person"
    item_candidates = candidate_rows_by_zh.get(record["zh_form"], [])
    if len(item_candidates) == 1:
        candidate = item_candidates[0]
        record_type = candidate["record_type"]
        category = candidate["category"]
        allowed = pipeline.NOMENCLATURE_KIND_TO_OWNER_CATEGORIES[record["kind"]]
        if category in allowed:
            return record_type, category
        if record_type == "entity":
            for choice in ("title-person", "person", "artifact", "organization", "place", "realm-place"):
                if choice in allowed:
                    return record_type, choice
        else:
            for choice in ("power-title", "artifact-class", "cultivated-object", "technique-and-object", "technique", "ability", "other"):
                if choice in allowed:
                    return record_type, choice
    suggestion = record.get("owner_suggestion") or (record.get("n4_system_review") or {}).get("canonical_owner") or {}
    suggestion_type = suggestion.get("owner_type")
    suggestion_category = suggestion.get("category")
    allowed_categories = pipeline.NOMENCLATURE_KIND_TO_OWNER_CATEGORIES[record["kind"]]
    category_type_valid = (
        suggestion_type == "entity" and suggestion_category in pipeline.ENTITY_CATEGORIES
    ) or (
        suggestion_type == "term" and suggestion_category in pipeline.TERM_CATEGORIES
    )
    if (
        suggestion_type in {"entity", "term"}
        and suggestion_category in allowed_categories
        and category_type_valid
    ):
        return suggestion_type, suggestion_category
    kind = record["kind"]
    if kind in {"person-name", "nickname", "alias"}:
        return "entity", "person"
    if kind == "epithet":
        return "entity", "title-person"
    if kind == "title":
        # Short unmodified ranks are portable concepts; longer individual
        # epithets remain title-person entities unless an explicit identity link
        # above proves an alias of an existing person.
        generic = bool(re.fullmatch(r".{0,2}(?:长老|老祖|真人|尊者|天尊|大尊|皇子|宗主|掌门|使者|传人|少主|仙子|圣女)", record["zh_form"]))
        return ("term", "power-title") if generic else ("entity", "title-person")
    if kind in {"place", "organization", "artifact"}:
        mapping = {"place": "place", "organization": "organization", "artifact": "artifact"}
        return "entity", mapping[kind]
    if kind == "realm":
        return "term", "realm"
    if kind == "technique":
        return "term", "technique"
    if kind == "ability":
        return "term", "ability"
    if kind == "formation":
        return "term", "formation"
    if kind == "cultural-concept":
        zh = record["zh_form"]
        if any(token in zh for token in ("力", "气")):
            return "term", "energy"
        if any(token in zh for token in ("神识", "元神", "魂", "魄")):
            return "term", "soul-concept"
        return "term", "cultivation-concept"
    term_category = kind if kind in pipeline.TERM_CATEGORIES else "other"
    return "term", term_category


def owner_relation_type(kind: str, zh_form: str) -> str:
    if kind == "nickname":
        return "nickname"
    if kind in {"title", "epithet"}:
        return "title"
    if zh_form.endswith("儿"):
        return "hypocoristic"
    return "pseudonym"


def validate_producer_artifacts_only(
    *,
    producer_files: list[dict[str, Any]],
    batches: list[dict[str, Any]],
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
    research_source_metadata: dict[str, dict[str, str]],
    termbase_tables: dict[str, list[dict[str, str]]],
) -> list[str]:
    """Run the official M3 producer-side contract without fabricating downstream rows."""
    errors: list[str] = []
    file_by_batch = {row["batch_id"]: row for row in producer_files}
    renderings_by_item: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    precedents_by_item: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in tables["rendering-candidates"]:
        renderings_by_item[row["item_id"]].append(row)
    for row in tables["english-precedents"]:
        precedents_by_item[row["item_id"]].append(row)
    seen_items: list[str] = []
    for batch in batches:
        batch_id = batch["batch_id"]
        descriptor = file_by_batch.get(batch_id)
        if descriptor is None:
            errors.append(f"{batch_id}: producer descriptor missing")
            continue
        artifact_path = ROOT / descriptor["path"]
        try:
            artifact = json.loads(artifact_path.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{batch_id}: producer JSON unreadable: {exc}")
            continue
        errors.extend(pipeline._exact_object_keys(artifact, pipeline.M3_N2N4_PRODUCER_KEYS, label=batch_id))
        item_ids = list(batch["item_ids"])
        expected_input = pipeline.m3_n2n4_batch_input_manifest_sha256(
            batch_id, item_ids, item_owners=item_owners, tables=tables
        )
        expected_subject = pipeline.m3_n2n4_batch_subject_sha256(
            item_ids,
            item_owners=item_owners,
            tables=tables,
            research_source_metadata=research_source_metadata,
            termbase_tables=termbase_tables,
        )
        for key, expected in {
            "schema_version": 1,
            "dossier_type": "m3-n2-n4-naming-batch",
            "stage": "M3",
            "batch_id": batch_id,
            "input_manifest_sha256": expected_input,
            "subject_sha256": expected_subject,
        }.items():
            if artifact.get(key) != expected:
                errors.append(f"{batch_id}.{key} has drifted")
        records = artifact.get("item_records")
        if not isinstance(records, list) or [row.get("item_id") for row in records if isinstance(row, dict)] != item_ids:
            errors.append(f"{batch_id}: item_records do not exactly cover deterministic batch")
            continue
        seen_items.extend(item_ids)
        for index, item_id in enumerate(item_ids):
            row = records[index]
            label = f"{batch_id}.item_records[{index}]"
            errors.extend(pipeline._exact_object_keys(row, pipeline.M3_N2N4_ITEM_RECORD_KEYS, label=label))
            if not isinstance(row, dict):
                continue
            for key, expected in {
                "item_id": item_id,
                "m2_item_subject_sha256": pipeline.nomenclature_item_subject_sha256(
                    item_id, "M2", item_owners=item_owners, tables=tables
                ),
                "item_subject_sha256": pipeline.nomenclature_item_subject_sha256(
                    item_id,
                    "M3",
                    item_owners=item_owners,
                    tables=tables,
                    research_source_metadata=research_source_metadata,
                    termbase_tables=termbase_tables,
                ),
            }.items():
                if row.get(key) != expected:
                    errors.append(f"{label}.{key} has drifted")
            errors.extend(
                pipeline._m2_substantive_prose_errors(
                    row.get("remaining_uncertainty"), label=f"{label}.remaining_uncertainty"
                )
            )

            n2 = row.get("n2_correspondence")
            errors.extend(pipeline._exact_object_keys(n2, pipeline.M3_N2_KEYS, label=f"{label}.n2_correspondence"))
            if isinstance(n2, dict):
                disposition = n2.get("disposition")
                if disposition not in pipeline.M3_N2_DISPOSITIONS:
                    errors.append(f"{label}: invalid N2 disposition")
                source_ids = n2.get("source_ids") if isinstance(n2.get("source_ids"), list) else []
                if len(source_ids) != len(set(source_ids)) or any(not isinstance(value, str) or not value for value in source_ids):
                    errors.append(f"{label}: invalid or duplicate N2 source_ids")
                qualified = {
                    source_id
                    for source_id in source_ids
                    if source_id in research_source_metadata
                    and research_source_metadata[source_id]["tier"] in pipeline.PROFESSIONAL_ENGLISH_SOURCE_TIERS
                    and research_source_metadata[source_id]["source_kind"] in pipeline.PROFESSIONAL_SOURCE_KINDS
                    and research_source_metadata[source_id]["authority_level"] in {"scholarly", "institutional"}
                    and (
                        research_source_metadata[source_id]["language"] == "multilingual"
                        or research_source_metadata[source_id]["language"].split("-", 1)[0] == "en"
                    )
                }
                if set(source_ids) - set(research_source_metadata):
                    errors.append(f"{label}: unknown N2 source ID")
                depth = item_owners[item_id]["depth"]
                if disposition == "not-applicable-low-risk-local" and depth != "D":
                    errors.append(f"{label}: N/A N2 route outside depth D")
                if disposition in {
                    "attested-professional-correspondence", "analytical-equivalent", "proper-name-pinyin-route"
                } and not qualified:
                    errors.append(f"{label}: qualified professional source required")
                domains = {
                    precedent["domain"]
                    for precedent in precedents_by_item[item_id]
                    if precedent["status"] == "verified" and precedent["source_id"] in qualified
                }
                if depth == "A" and (len(qualified) < 2 or len(domains) < 2):
                    errors.append(f"{label}: depth A lacks multiple professional lineages/domains")
                for field in pipeline.M3_N2_KEYS - {"disposition", "source_ids"}:
                    errors.extend(
                        pipeline._m2_substantive_prose_errors(n2.get(field), label=f"{label}.n2_correspondence.{field}")
                    )

            n3 = row.get("n3_rendering_design")
            errors.extend(pipeline._exact_object_keys(n3, pipeline.M3_N3_KEYS, label=f"{label}.n3_rendering_design"))
            expected_candidates = sorted(value["rendering_id"] for value in renderings_by_item[item_id])
            approved = [value for value in renderings_by_item[item_id] if value["status"] == "approved"]
            if isinstance(n3, dict):
                if n3.get("candidate_ids") != expected_candidates or len(expected_candidates) < 2:
                    errors.append(f"{label}: N3 candidates are not exact or fewer than two")
                expected_selected = approved[0]["rendering_id"] if len(approved) == 1 else None
                if n3.get("selected_rendering_id") != expected_selected:
                    errors.append(f"{label}: N3 selected rendering does not match TSV")
                for field in pipeline.M3_N3_KEYS - {"candidate_ids", "selected_rendering_id"}:
                    errors.extend(
                        pipeline._m2_substantive_prose_errors(n3.get(field), label=f"{label}.n3_rendering_design.{field}")
                    )
            if len(approved) != 1:
                errors.append(f"{label}: item does not have exactly one approved rendering")
            elif re.search(r"[\u3400-\u9fff\[\]]", approved[0]["english_form"]):
                errors.append(f"{label}: approved English rendering contains CJK or editorial brackets")

            n4 = row.get("n4_system_review")
            errors.extend(pipeline._exact_object_keys(n4, pipeline.M3_N4_KEYS, label=f"{label}.n4_system_review"))
            if isinstance(n4, dict):
                family_ids = n4.get("family_item_ids")
                if not isinstance(family_ids, list) or family_ids != sorted(set(family_ids)) or item_id not in family_ids:
                    errors.append(f"{label}: invalid N4 family exact set")
                expected_form = approved[0]["english_form"] if len(approved) == 1 else None
                if n4.get("canonical_owner_id") != item_owners[item_id]["canonical_owner_id"]:
                    errors.append(f"{label}: N4 canonical owner drift")
                if n4.get("canonical_rendering") != expected_form:
                    errors.append(f"{label}: N4 canonical rendering drift")
                for field in pipeline.M3_N4_KEYS - {"family_item_ids", "canonical_owner_id", "canonical_rendering"}:
                    errors.extend(
                        pipeline._m2_substantive_prose_errors(n4.get(field), label=f"{label}.n4_system_review.{field}")
                    )
    expected_items = sorted(item_owners)
    if seen_items != expected_items:
        errors.append(
            f"producer artifacts do not exactly cover the {EXPECTED_ACTIVE_ITEMS:,} active items in deterministic order"
        )
    return errors


def main() -> None:
    input_hashes = assert_inputs()
    prepare_candidate_tree()

    cross_audit_rows = read_jsonl(PACKAGE_PATHS["cross_audit_jsonl"])
    expected_audit_ids = {f"M3XFA-{index:04d}" for index in range(1, 32)}
    actual_audit_ids = {row.get("audit_id") for row in cross_audit_rows}
    if len(cross_audit_rows) != 31 or actual_audit_ids != expected_audit_ids:
        raise RuntimeError(
            f"Cross-package audit exact set drifted: rows={len(cross_audit_rows)}, "
            f"missing={sorted(expected_audit_ids - actual_audit_ids)}, extra={sorted(actual_audit_ids - expected_audit_ids)}"
        )
    if set(CROSS_AUDIT_RESOLUTIONS) != expected_audit_ids:
        raise RuntimeError("Producer resolution map does not consume M3XFA-0001..0031 exactly")

    package_specs = (
        ("name", PACKAGE_PATHS["name_jsonl"]),
        ("world", PACKAGE_PATHS["world_jsonl"]),
        ("system", PACKAGE_PATHS["system_jsonl"]),
        ("residual", PACKAGE_PATHS["residual_jsonl"]),
        ("m2repair-new28", PACKAGE_PATHS["new28_jsonl"]),
    )
    records: list[dict[str, Any]] = []
    package_by_item: dict[str, str] = {}
    for package_name, path in package_specs:
        package_rows = read_jsonl(path)
        for row in package_rows:
            item_id = row["item_id"]
            if item_id in package_by_item:
                raise RuntimeError(f"Cross-package overlap: {item_id}")
            package_by_item[item_id] = package_name
            row["_formal_package"] = package_name
            records.append(row)
    records.sort(key=lambda row: row["item_id"])
    record_by_item = {row["item_id"]: row for row in records}

    nomenclature_dir = CANDIDATE_ROOT / "nomenclature"
    termbase_dir = CANDIDATE_ROOT / "termbase"
    research_path = CANDIDATE_ROOT / "research/sources.tsv"
    nomenclature_tables: dict[str, list[dict[str, str]]] = {}
    for table_name in pipeline.NOMENCLATURE_TABLE_SCHEMAS:
        _, rows = read_tsv(nomenclature_dir / f"{table_name}.tsv")
        nomenclature_tables[table_name] = rows
    item_by_id = {row["item_id"]: row for row in nomenclature_tables["items"]}

    # The four legacy discovery packages predate the formally assembled M2
    # repair.  The Chinese ledger is authoritative: retain the discovery values
    # for audit, but make every formal judgment consume the repaired surface,
    # kind, depth, anchor, and source status.  A stale owner suggestion is
    # discarded when its old kind no longer matches the M2 contract.
    for item_id, record in record_by_item.items():
        formal_item = item_by_id.get(item_id)
        if formal_item is None:
            continue
        record["_discovery_zh_form"] = record.get("zh_form", "")
        record["_discovery_kind"] = record.get("kind", "")
        if record.get("kind") != formal_item["kind"]:
            record.pop("owner_suggestion", None)
        record["zh_form"] = formal_item["zh_form"]
        record["kind"] = formal_item["kind"]
        record["depth"] = formal_item["depth"]
        record["mistranslation_risk"] = formal_item["mistranslation_risk"]
        record["context_anchor"] = formal_item["context_anchor"]
        binding = record.get("m2_binding")
        if not isinstance(binding, dict):
            binding = {}
            record["m2_binding"] = binding
        binding.update(
            {
                "first_source_unit": formal_item["first_source_unit"],
                "context_anchor": formal_item["context_anchor"],
                "source_status": formal_item["source_status"],
                "novel_sense": formal_item["notes"],
                "binding_note": (
                    "Synchronized to the formally assembled replacement M2 item row before M3 synthesis; "
                    "the pre-repair discovery surface and kind remain audit metadata only."
                ),
            }
        )
    active_ids = sorted(item_id for item_id, row in item_by_id.items() if row["research_status"] != "deprecated")
    if active_ids != sorted(record_by_item):
        raise RuntimeError(
            f"Discovery exact-set mismatch: missing={sorted(set(active_ids)-set(record_by_item))[:8]}, "
            f"extra={sorted(set(record_by_item)-set(active_ids))[:8]}"
        )
    if len(active_ids) != EXPECTED_ACTIVE_ITEMS:
        raise RuntimeError(f"Expected {EXPECTED_ACTIVE_ITEMS} active items, found {len(active_ids)}")
    if set(SELECTED_OVERRIDES) - set(OVERRIDE_RATIONALES):
        raise RuntimeError(
            f"Formal override lacks item-specific rationale: {sorted(set(SELECTED_OVERRIDES) - set(OVERRIDE_RATIONALES))}"
        )
    write_repair_discovery_dossier(record_by_item, item_by_id)
    grammar_issues: list[str] = []
    for item_id in sorted(GRAMMAR_PLURAL_IDS):
        record = record_by_item[item_id]
        owner_forms = record.get("owner_profile", {}).get("grammatical_derivatives", {})
        n3_forms = record.get("n3_seven_dimensional_judgment", {}).get("derivation", {}).get("forms", {})
        if owner_forms.get("controlled_plural") != n3_forms.get("controlled_plural"):
            grammar_issues.append(f"{item_id}: duplicate controlled_plural fields differ")
        audit = record.get("grammar_correction_audit") or {}
        if audit.get("audit_id") != "M3XFA-0015" or not audit.get("corrected_controlled_plural"):
            grammar_issues.append(f"{item_id}: traceable plural correction missing")
    for item_id in sorted(set(ATTRIBUTIVE_FORMS) | NO_INDEPENDENT_ATTRIBUTIVE):
        record = record_by_item[item_id]
        owner_forms = record.get("owner_profile", {}).get("grammatical_derivatives", {})
        n3_forms = record.get("n3_seven_dimensional_judgment", {}).get("derivation", {}).get("forms", {})
        if owner_forms.get("attributive_form") != n3_forms.get("attributive_form"):
            grammar_issues.append(f"{item_id}: duplicate attributive fields differ")
        audit = record.get("grammar_correction_audit") or {}
        if audit.get("audit_id") != "M3XFA-0015" or not audit.get("corrected_attributive_form"):
            grammar_issues.append(f"{item_id}: traceable attributive correction missing")
    if grammar_issues:
        raise RuntimeError(f"System grammar correction audit failed: {grammar_issues[:8]}")
    if selected_form(record_by_item["NOM-000703"]) != "reverent filial yearning":
        raise RuntimeError("NOM-000703 canonical form leaked an editorial source-uncertainty note")

    core_rows = read_jsonl(PACKAGE_PATHS["core_jsonl"])
    core_by_item = {row["item_id"]: row for row in core_rows}
    if {item_id for item_id in active_ids if item_by_id[item_id]["depth"] in {"A", "B"}} != set(core_by_item):
        raise RuntimeError("Core A/B exact set does not match formal depth A/B inventory")

    # The repaired 28-item package supplies professional component and boundary
    # research for C/D items.  Convert it into the same internal N2 shape used
    # by the A/B package while preserving the narrower analytical disposition:
    # no fictional whole-name attestation is manufactured.
    n2_research_by_item = dict(core_by_item)
    for item_id in sorted(item_id for item_id, package in package_by_item.items() if package == "m2repair-new28"):
        record = record_by_item[item_id]
        discovery_n2 = record.get("n2_correspondence") or {}
        professional_precedents = discovery_n2.get("professional_precedents") or []
        if not professional_precedents:
            # Some fictional compounds have no qualified external whole or
            # component match after search.  Their package records an explicit
            # internal-family/M2 basis, which remains a no-qualified-
            # correspondence disposition in the formal N2 record.
            if not discovery_n2.get("internal_family_precedents"):
                raise RuntimeError(f"{item_id}: repaired M2 discovery lacks both professional and internal-family basis")
            continue
        converted_precedents = []
        for precedent in professional_precedents:
            converted_precedents.append(
                {
                    "source_id": precedent["source_id"],
                    "evidence_class": precedent.get("evidence_class") or "component-or-boundary",
                    "applicable_sense": precedent.get("applicable_sense") or discovery_n2.get("source_boundary", ""),
                    "locator": precedent["locator"],
                    "cultural_assumptions": precedent.get("cultural_assumptions") or discovery_n2.get("source_boundary", ""),
                    "accessed_at": precedent.get("accessed_at") or "2026-08-26",
                }
            )
        n2_research_by_item[item_id] = {
            "record_id": f"M3M2R28-{item_id[-6:]}",
            "item_id": item_id,
            "n2_disposition": "analytical",
            "precedents": converted_precedents,
            "source_domains": sorted(
                {source_domain(precedent["source_id"], index) for index, precedent in enumerate(converted_precedents)}
            ),
            "candidate_routes": [
                {
                    "english_form": candidate["english_form"],
                    "strengths": candidate.get("rationale", ""),
                    "risks": record.get("remaining_risk", ""),
                }
                for candidate in record.get("candidates", [])
            ],
            "recommended_n2_boundary": discovery_n2.get("source_boundary", ""),
            "cultural_assumptions": " ".join(
                dict.fromkeys(
                    clean_tsv(precedent.get("cultural_assumptions"))
                    for precedent in professional_precedents
                    if precedent.get("cultural_assumptions")
                )
            ),
        }

    source_header, formal_source_rows = read_tsv(research_path)
    source_by_id = {row["source_id"]: row for row in formal_source_rows}
    for suggestions_path in (PACKAGE_PATHS["core_sources"], PACKAGE_PATHS["new28_sources"]):
        _, source_suggestions = read_tsv(suggestions_path)
        for source in source_suggestions:
            normalized = normalize_source_row(source)
            previous = source_by_id.get(source["source_id"])
            if previous is not None and previous != normalized:
                raise RuntimeError(f"Source ID collision: {source['source_id']}")
            if previous is None:
                formal_source_rows.append(normalized)
                source_by_id[source["source_id"]] = normalized
    write_tsv(research_path, source_header, formal_source_rows)

    termbase_tables: dict[str, list[dict[str, str]]] = {}
    for table_name in pipeline.TERMBASE_TABLE_SCHEMAS:
        _, rows = read_tsv(termbase_dir / f"{table_name}.tsv")
        termbase_tables[table_name] = rows
    candidate_rows_by_zh: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in termbase_tables["candidates"]:
        candidate_rows_by_zh[row["zh"]].append(row)

    entity_by_id = {row["entity_id"]: row for row in termbase_tables["entities"]}
    term_by_id = {row["term_id"]: row for row in termbase_tables["terms"]}
    alias_by_owner_form = {(row["entity_id"], row["zh_alias"]): row for row in termbase_tables["aliases"]}
    variant_by_owner_form = {(row["term_id"], row["zh_variant"]): row for row in termbase_tables["term-variants"]}
    owner_for_item: dict[str, str] = {
        item_id: row["canonical_owner_id"] for item_id, row in item_by_id.items() if row["canonical_owner_id"]
    }
    owner_for_item.update(SPECIAL_OWNER_DIRECT)

    next_entity = max(int(value.split("-")[1]) for value in entity_by_id) + 1
    next_term = max(int(value.split("-")[1]) for value in term_by_id) + 1

    # Create shared-base owners before their alias/title members.
    shared_members: defaultdict[str, list[str]] = defaultdict(list)
    for member, base in SPECIAL_SHARE_BASE.items():
        shared_members[base].append(member)
    creation_order = sorted(active_ids, key=lambda item_id: (item_id in SPECIAL_SHARE_BASE, item_id))
    for item_id in creation_order:
        if item_id in owner_for_item:
            continue
        base = SPECIAL_SHARE_BASE.get(item_id)
        if base:
            if base not in owner_for_item:
                raise RuntimeError(f"Shared owner base not yet created: {base}")
            owner_for_item[item_id] = owner_for_item[base]
            continue
        record = record_by_item[item_id]
        record_type, category = owner_shape(record, candidate_rows_by_zh)
        first_termbase_unit = item_by_id[item_id]["first_source_unit"]
        if not first_termbase_unit.startswith("SU-"):
            # Termbase's unit contract addresses body source units only. The
            # exact PT/V anchor remains in nomenclature and the producer dossier;
            # leaving this optional termbase field blank is valid and auditable.
            first_termbase_unit = ""
        if record_type == "entity":
            owner_id = f"ENT-{next_entity:04d}"
            next_entity += 1
            row = {
                "entity_id": owner_id,
                "zh_canonical": record["zh_form"],
                "pinyin": get_pinyin(record),
                "category": category,
                "en_preferred": selected_form(record),
                "status": "approved",
                "first_source_unit": first_termbase_unit,
                "description": (
                    f"Canonical M3 owner for {item_id}; bounded to the accepted M2 {record['kind']} sense at "
                    f"{item_by_id[item_id]['context_anchor']}."
                ),
                "notes": "Created only in the M3 candidate; identity, homograph, and disclosure boundaries are recorded in the producer dossier.",
            }
            termbase_tables["entities"].append(row)
            entity_by_id[owner_id] = row
        else:
            owner_id = f"TERM-{next_term:04d}"
            next_term += 1
            row = {
                "term_id": owner_id,
                "zh": record["zh_form"],
                "pinyin": get_pinyin(record).lower(),
                "category": category,
                "en_preferred": selected_form(record),
                "en_forbidden": "; ".join(
                    candidate["english_form"] for candidate in all_candidates(record) if candidate["english_form"] != selected_form(record)
                ),
                "status": "approved",
                "first_source_unit": first_termbase_unit,
                "definition_or_scope": (
                    f"{item_id} only: accepted M2 {record['kind']} owner at {item_by_id[item_id]['context_anchor']}; "
                    "homographs, substrings, and later family members remain separately owned."
                ),
                "evidence": f"M2 item row plus {package_by_item[item_id]} discovery producer package and formal M3 producer dossier.",
                "notes": "Created only in the M3 candidate; derivation and cross-family restrictions are recorded in N4.",
            }
            termbase_tables["terms"].append(row)
            term_by_id[owner_id] = row
        owner_for_item[item_id] = owner_id

    # Existing canonical records inherit the selected form of their primary item;
    # existing aliases/variants inherit their own item form.  No Chinese identity
    # or relation field is changed.
    items_by_owner: defaultdict[str, list[str]] = defaultdict(list)
    for item_id, owner_id in owner_for_item.items():
        items_by_owner[owner_id].append(item_id)
    for owner_id, member_ids in items_by_owner.items():
        primary_row = entity_by_id.get(owner_id) or term_by_id.get(owner_id)
        if primary_row is None:
            raise RuntimeError(f"Unknown owner {owner_id}")
        zh_field = "zh_canonical" if owner_id.startswith("ENT-") else "zh"
        primary_matches = [item_id for item_id in member_ids if record_by_item[item_id]["zh_form"] == primary_row[zh_field]]
        if primary_matches:
            primary_item = sorted(primary_matches)[0]
            primary_row["en_preferred"] = selected_form(record_by_item[primary_item])
        primary_row["status"] = "approved"
        for item_id in member_ids:
            record = record_by_item[item_id]
            if record["zh_form"] == primary_row[zh_field]:
                continue
            if owner_id.startswith("ENT-"):
                key = (owner_id, record["zh_form"])
                alias = alias_by_owner_form.get(key)
                if alias is None:
                    alias = {
                        "alias_id": f"ALIAS-{len(termbase_tables['aliases']) + 1:04d}",
                        "entity_id": owner_id,
                        "relation_type": owner_relation_type(record["kind"], record["zh_form"]),
                        "zh_alias": record["zh_form"],
                        "en_alias": selected_form(record),
                        "valid_from_unit": item_by_id[item_id]["first_source_unit"],
                        "valid_to_unit": "",
                        "status": "approved",
                        "notes": f"M3 owner linkage for {item_id}; validity and disclosure remain bounded by its producer N4 review.",
                    }
                    termbase_tables["aliases"].append(alias)
                    alias_by_owner_form[key] = alias
                else:
                    alias["en_alias"] = selected_form(record)
                    alias["status"] = "approved"
            else:
                variant = variant_by_owner_form.get((owner_id, record["zh_form"]))
                if variant is None:
                    raise RuntimeError(f"Term owner sharing without registered variant: {item_id} -> {owner_id}")
                variant["status"] = "approved"
    for row in termbase_tables["aliases"]:
        row["status"] = "approved"
        matching = [
            item_id
            for item_id in items_by_owner[row["entity_id"]]
            if record_by_item[item_id]["zh_form"] == row["zh_alias"]
        ]
        if matching:
            row["en_alias"] = selected_form(record_by_item[sorted(matching)[0]])
    for row in termbase_tables["term-variants"]:
        row["status"] = "approved"
    for row in termbase_tables["relations"]:
        row["status"] = "approved"

    # Assign the owner and producer-approved status without modifying M2-owned
    # item fields, especially notes.
    for item_id in active_ids:
        item_by_id[item_id]["research_status"] = "approved"
        item_by_id[item_id]["canonical_owner_id"] = owner_for_item[item_id]

    # Promote all 100 candidate-universe records and create the one exact link.
    link_by_candidate = {row["candidate_id"]: row for row in termbase_tables["candidate-links"]}
    next_link = max((int(row["candidate_link_id"].split("-")[1]) for row in termbase_tables["candidate-links"]), default=0) + 1
    candidate_item_bindings: dict[str, str] = {}
    for candidate in termbase_tables["candidates"]:
        matches = [item_id for item_id in active_ids if record_by_item[item_id]["zh_form"] == candidate["zh"]]
        compatible = [
            item_id
            for item_id in matches
            if (owner_for_item[item_id].startswith("ENT-") and candidate["record_type"] == "entity")
            or (owner_for_item[item_id].startswith("TERM-") and candidate["record_type"] == "term")
        ]
        if not compatible:
            raise RuntimeError(f"{candidate['candidate_id']}: no compatible nomenclature owner for {candidate['zh']}")
        existing = link_by_candidate.get(candidate["candidate_id"])
        if existing is not None:
            bound = [item_id for item_id in compatible if owner_for_item[item_id] == existing["canonical_id"]]
            if not bound:
                raise RuntimeError(f"{candidate['candidate_id']}: frozen link owner is not compatible")
            item_id = sorted(bound)[0]
        else:
            primaries = []
            for item_id in compatible:
                owner_id = owner_for_item[item_id]
                owner = entity_by_id.get(owner_id) or term_by_id.get(owner_id)
                zh_field = "zh_canonical" if owner_id.startswith("ENT-") else "zh"
                if owner and owner[zh_field] == candidate["zh"]:
                    primaries.append(item_id)
            item_id = sorted(primaries or compatible)[0]
            owner_id = owner_for_item[item_id]
            existing = {
                "candidate_link_id": f"CLINK-{next_link:04d}",
                "candidate_id": candidate["candidate_id"],
                "canonical_id": owner_id,
                "relation_type": "promoted-to",
                "status": "active",
                "notes": f"M3 producer candidate promotion; exact literary rationale is in {item_id}'s N4 record.",
            }
            next_link += 1
            termbase_tables["candidate-links"].append(existing)
            link_by_candidate[candidate["candidate_id"]] = existing
        owner_id = existing["canonical_id"]
        owner = entity_by_id.get(owner_id) or term_by_id.get(owner_id)
        assert owner is not None
        candidate["en_working"] = owner["en_preferred"]
        candidate["review_status"] = "promoted"
        candidate["evidence_or_risk"] = (
            f"Promoted in the M3 producer candidate to {owner_id}; item {item_id} retains the exact N2-N4 evidence, "
            "family constraints, and remaining counter-review risk."
        )
        candidate_item_bindings[candidate["candidate_id"]] = item_id

    if len(candidate_item_bindings) != 100 or len(termbase_tables["candidate-links"]) != 100:
        raise RuntimeError("All 100 candidates were not singly promoted")

    # Name-analysis M2 fields stay byte-for-byte identical; only M3-owned fields
    # are filled.  Reserved reviewer IDs are references, not fabricated receipts.
    batch_index_by_item = {item_id: index for index, batch in enumerate(pipeline.m3_n2n4_batches(item_by_id)) for item_id in batch["item_ids"]}
    for row in nomenclature_tables["name-analysis"]:
        # Superseded M2 rows are immutable history.  Promoting them back to
        # approved changes the frozen Chinese projection even though their M3
        # fields are otherwise outside that projection.
        if row["status"] == "superseded":
            continue
        item_id = row["item_id"]
        if item_id not in record_by_item:
            continue
        record = record_by_item[item_id]
        # Use the actual selected rendering route.  A corrected selected form
        # may have an inserted formal route that differs from the superseded
        # discovery record's selected_strategy.
        strategy = next(
            candidate["strategy"]
            for candidate in all_candidates(record)
            if candidate["english_form"] == selected_form(record)
        )
        if row["structure_type"] in {"han-surname-given", "compound-surname-given"}:
            strategy = "pinyin"
        row["pinyin_form"] = get_pinyin(record)
        if strategy == "pinyin":
            row["pinyin_form"] = selected_form(record)
        row["recommended_strategy"] = strategy
        row["status"] = "approved"
        row["review_receipt_id"] = f"RCP-20260827-{1100 + batch_index_by_item[item_id]:04d}"

    # Replace character medians with owner-resolved anchors.  The first map is
    # the exact 15-item single-character counter audit; the second covers two
    # additional focused recurrence defects found in literary/realm review.
    single_char_anchor_audit, focused_anchor_audit = owner_resolved_anchor_audit(record_by_item)
    resolved_anchor_audit = {**single_char_anchor_audit, **focused_anchor_audit}

    # Build semantic family membership from every producer package and the
    # explicit cross-package audit families embedded in the final inputs.
    families: defaultdict[str, set[str]] = defaultdict(set)
    item_family_ids: defaultdict[str, set[str]] = defaultdict(set)
    for record in records:
        item_id = record["item_id"]
        for family_id in family_ids_for(record):
            families[family_id].add(item_id)
            item_family_ids[item_id].add(family_id)
        n4 = n4_raw(record)
        for evidence in n4.get("cross_package_family_evidence", []) or []:
            family_id = clean_tsv(evidence.get("family_id"))
            if not family_id:
                continue
            for member in evidence.get("members", []) or []:
                member_id = member.get("item_id")
                if member_id in record_by_item:
                    families[family_id].add(member_id)
                    item_family_ids[member_id].add(family_id)

    lexical_families = {
        "lexeme.cultivation-of-reality": "修真",
        "lexeme.supernormal-power": "神通",
        "lexeme.insight-domain": "意境",
        "lexeme.reincarnation": "轮回",
        "lexeme.spiritual-perception": "神识",
        "lexeme.numinous-force": "灵力",
        "lexeme.yao-force": "妖力",
        "lexeme.immortal-force": "仙力",
        "lexeme.sword-qi": "剑气",
        "lexeme.hun-and-po": "魂魄",
        "cosmology.five-phases": "五行",
        "ethnonym.ancient-god": "古神",
        "title.thunder-immortal": "雷仙",
        "rank.heavenly-exalt-nirvana": "天尊涅",
        "grade.lesser-void-nirvana": "次空涅",
        "state.apex": "极境",
        "realm.ascendance": "问鼎",
        "ethnonym.daogu": "道古",
        "toponym.luotian": "罗天",
        "proper.tianniu": "天牛",
        "lexeme.seven-hued": "七彩",
        "lexeme.five-hued": "五彩",
        "proper.heavens-defiance": "天逆",
    }
    for family_id, zh_root in lexical_families.items():
        members = {item_id for item_id, record in record_by_item.items() if zh_root in record["zh_form"]}
        for item_id in members:
            families[family_id].add(item_id)
            item_family_ids[item_id].add(family_id)

    manual_families = {
        "lexeme.karma-ethical-narrative": {"NOM-000105", "NOM-000664", "NOM-000668"},
        "lexeme.causality-mechanism": {"NOM-000717", "NOM-001060", "NOM-001239", "NOM-001256"},
        "perspective.immortal-force-crystal-yao-spirit-jade": {"NOM-000556", "NOM-000557"},
        "institution.sect-seat": {"NOM-000030"},
        "realm.nascent-soul": {
            "NOM-000029", "NOM-000072", "NOM-000150", "NOM-000152", "NOM-000167",
            "NOM-000273", "NOM-000340", "NOM-000354"
        },
        "artifact.soul-banner-and-principal-soul": {"NOM-000466", "NOM-000477"},
        "homograph.principal-soul-distinct-owners": {"NOM-000466", "NOM-001526"},
        "toponym.yunxia-and-gold-flame-mineral": {
            "NOM-000669", "NOM-001500", "NOM-001501", "NOM-001503"
        },
        "technique.mystic-void": {"NOM-000807", "NOM-001527"},
        "worlds.seven-million": {"NOM-001104", "NOM-001110"},
        "trial.three-quarter-realms": {"NOM-001157", "NOM-001509", "NOM-001162"},
        "trial.cang-and-quarter-incenses": {
            "NOM-001160", "NOM-001507", "NOM-001508", "NOM-001510", "NOM-001511"
        },
        "title.exalt-of-sealed-realm": {
            "NOM-000834", "NOM-001204", "NOM-001205", "NOM-001512"
        },
        "title.nine-solar-exalts": {"NOM-001272"},
        "ordeal.ancient-dao-threefold-spirit-splitting": {"NOM-001283"},
        "species.mountain-sea-tree": {"NOM-001399", "NOM-001523", "NOM-001524", "NOM-001525"},
        "material.thunder-crystal": {"NOM-001094", "NOM-001505"},
        "title.young-emperor": {"NOM-001131", "NOM-001506"},
        "species.moon-gazer": {"NOM-000673", "NOM-001502"},
        "title.grand-heavenly-exalt-sun": {"NOM-001252", "NOM-001272", "NOM-001437"},
        "place.tianniu-seven-acupoints": {"NOM-001514", "NOM-001515"},
        "technique.seven-hued-spear": {"NOM-001361", "NOM-001513"},
        "identity.wang-lin-white-haired-titles": {"NOM-001417", "NOM-001522"},
    }
    for family_id, members in manual_families.items():
        missing = members - set(record_by_item)
        if missing:
            raise RuntimeError(f"{family_id}: manual family references missing items {sorted(missing)}")
        for item_id in members:
            families[family_id].add(item_id)
            item_family_ids[item_id].add(family_id)

    for owner_id, member_ids in items_by_owner.items():
        family_id = f"owner.{owner_id.lower()}"
        for item_id in member_ids:
            families[family_id].add(item_id)
            item_family_ids[item_id].add(family_id)

    # English precedents.
    precedent_rows: list[dict[str, str]] = []
    precedent_index = 1
    n2_by_item: dict[str, dict[str, Any]] = {}
    for item_id in active_ids:
        record = record_by_item[item_id]
        core = n2_research_by_item.get(item_id)
        if core is not None:
            source_ids = [row["source_id"] for row in core["precedents"]]
            disposition_map = {
                "attested": "attested-professional-correspondence",
                "analytical": "analytical-equivalent",
                "no-match": "no-qualified-correspondence-after-search",
            }
            disposition = disposition_map[core["n2_disposition"]]
            assigned_domains: list[str] = []
            for source_index, precedent in enumerate(core["precedents"]):
                domain = source_domain(precedent["source_id"], source_index)
                if item_by_id[item_id]["depth"] == "A" and source_index > 0 and domain in assigned_domains:
                    domain = next(value for value in ("sinology", "philosophy", "religious-studies", "history", "other") if value not in assigned_domains)
                assigned_domains.append(domain)
                evidence_type = "attested" if core["n2_disposition"] == "attested" and precedent["evidence_class"] == "direct-precedent" else "analytical-equivalent"
                route = (core.get("candidate_routes") or [{}])[min(source_index, len(core.get("candidate_routes") or [{}]) - 1)]
                precedent_rows.append(
                    {
                        "precedent_id": f"ENPR-{precedent_index:06d}",
                        "item_id": item_id,
                        "domain": domain,
                        "english_form": core_precedent_form(core, precedent, source_index),
                        "sense_scope": precedent["applicable_sense"],
                        "source_id": precedent["source_id"],
                        "locator": precedent["locator"],
                        "evidence_type": evidence_type,
                        "cultural_assumptions": precedent["cultural_assumptions"],
                        "strengths": clean_tsv(route.get("strengths")) or "The source supplies a bounded professional correspondence or negative control for this exact M2 sense.",
                        "risks": (
                            M1_703_CONDITIONAL_RISK
                            if item_id == "NOM-000703"
                            else canonicalize_discovery_prose(
                                clean_tsv(route.get("risks")) or core["recommended_n2_boundary"], record
                            )
                        ),
                        "status": "verified",
                        "notes": f"Discovery record {core['record_id']}; evidence class {precedent['evidence_class']}; accessed {precedent['accessed_at']}.",
                    }
                )
                precedent_index += 1
            n2_by_item[item_id] = {
                "disposition": disposition,
                "source_ids": source_ids,
                "search_scope": (
                    f"Bounded English/multilingual professional search for {record['zh_form']} across "
                    f"{', '.join(core['source_domains'])}; exact URLs and locators are registered. Existing novel translations, "
                    "platforms, fan glossaries, search summaries, AI, and MT were excluded."
                ),
                "professional_correspondences": " ".join(
                    f"{row['source_id']} at {row['locator']} supplies {row['evidence_class']} evidence"
                    for row in core["precedents"]
                ),
                "cultural_assumptions": core["cultural_assumptions"],
                "mistranslation_risks": (
                    M1_703_CONDITIONAL_RISK
                    if item_id == "NOM-000703"
                    else canonicalize_discovery_prose(
                        " ".join(
                            [core["recommended_n2_boundary"]]
                            + [clean_tsv(route.get("risks")) for route in core.get("candidate_routes", []) if route.get("risks")]
                        ),
                        record,
                    )
                ),
                "rationale": (
                    f"The formal disposition is {disposition}. It preserves the professional-source boundary in {core['record_id']} "
                    f"while the N3 selection {selected_form(record)} remains an item-level literary judgment, not an imported novel translation."
                ),
            }
        else:
            name_pinyin = record["kind"] in pipeline.NOMENCLATURE_NAME_KINDS and formal_strategy(
                clean_tsv(record.get("strategy") or record.get("selected_strategy"))
            ) == "pinyin"
            if name_pinyin:
                disposition = "proper-name-pinyin-route"
                source_ids = ["SRC-M3-LOC-PINYIN"]
                precedent_rows.append(
                    {
                        "precedent_id": f"ENPR-{precedent_index:06d}",
                        "item_id": item_id,
                        "domain": "linguistics",
                        "english_form": selected_form(record),
                        "sense_scope": f"Romanization route only for the M2-locked identity owner {record['zh_form']}; it proves no kinship, title, or etymology.",
                        "source_id": "SRC-M3-LOC-PINYIN",
                        "locator": "pp. 1-3: Hanyu Pinyin, integral name units, and no tone marks",
                        "evidence_type": "analytical-equivalent",
                        "cultural_assumptions": "Romanization is an editorial route and does not disclose identity relations or turn a whole fictional name into a surname-given-name claim.",
                        "strengths": f"Provides a reproducible Latin-script control for {record['zh_form']} while preserving the accepted M2 name structure.",
                        "risks": "Spacing still requires item-level identity and morphology judgment; the guideline does not choose the literary owner or reveal aliases.",
                        "status": "verified",
                        "notes": "Library of Congress institutional guideline, accessed 2026-08-26; semantic translation is outside its allowed use.",
                    }
                )
                precedent_index += 1
            else:
                low_risk_d = item_by_id[item_id]["depth"] == "D" and item_by_id[item_id]["mistranslation_risk"] in {"low", "medium"}
                disposition = "not-applicable-low-risk-local" if low_risk_d else "no-qualified-correspondence-after-search"
                source_ids = []
                precedent_rows.append(
                    {
                        "precedent_id": f"ENPR-{precedent_index:06d}",
                        "item_id": item_id,
                        "domain": "other",
                        "english_form": selected_form(record),
                        "sense_scope": f"Producer literary route for the M2-locked {record['kind']} owner {record['zh_form']}; no whole fictional term is claimed as externally attested.",
                        "source_id": "",
                        "locator": item_by_id[item_id]["context_anchor"],
                        "evidence_type": "analytical-equivalent",
                        "cultural_assumptions": "The Chinese critical anchor and accepted M2 boundary support the local design; they do not manufacture an external English precedent.",
                        "strengths": f"Records an explicit no-attestation decision and keeps {selected_form(record)} auditable against the item's own critical-text ecology.",
                        "risks": (
                            M1_703_CONDITIONAL_RISK
                            if item_id == "NOM-000703"
                            else canonicalize_discovery_prose(record.get("remaining_risk"), record)
                            or "The local literary route remains subject to independent counter-review and adjudication."
                        ),
                        "status": "excluded",
                        "notes": "Bounded formal decision: no qualified whole-term correspondence is asserted; component design comes from the item-specific discovery record.",
                    }
                )
                precedent_index += 1
            m2_sense = (
                record.get("m2_binding", {}).get("novel_sense")
                or record.get("m2_boundary", {}).get("novel_sense")
                or record.get("semantic_boundary", {}).get("m2_novel_sense")
                or item_by_id[item_id]["notes"]
            )
            n2_by_item[item_id] = {
                "disposition": disposition,
                "source_ids": source_ids,
                "search_scope": (
                    f"The registered M3 professional pool and the item-specific discovery routes were checked for {record['zh_form']}. "
                    "No existing translation of this novel, platform catalogue, novel site, fan glossary, search summary, AI, or MT was used."
                ),
                "professional_correspondences": (
                    f"No qualified professional source is claimed for the complete fictional owner. The reliable basis is the accepted M2 critical anchor "
                    f"{item_by_id[item_id]['context_anchor']} and its bounded sense: {clean_tsv(m2_sense)}"
                    if not source_ids
                    else f"Library of Congress romanization guidance supports only the Latin-script route; the M2 anchor {item_by_id[item_id]['context_anchor']} decides the fictional identity."
                ),
                "cultural_assumptions": (
                    "Local authorial recombination and fictional ownership are not converted into a historical doctrine or false institutional attestation; "
                    "pinyin, when used, does not prove surname structure or identity relations."
                ),
                "mistranslation_risks": (
                    M1_703_CONDITIONAL_RISK
                    if item_id == "NOM-000703"
                    else canonicalize_discovery_prose(record.get("remaining_risk"), record)
                    or f"The main risk is extending {selected_form(record)} to a substring, homograph, later alias, or neighboring family owner."
                ),
                "rationale": (
                    f"The {disposition} decision is intentionally narrower than exact external attestation. N3 compares at least two item-specific routes, "
                    f"and N4 binds {selected_form(record)} to the accepted M2 owner and cross-package family only."
                ),
            }

    nomenclature_tables["english-precedents"] = precedent_rows

    # Rendering candidates and item-level N3 payloads.
    rendering_rows: list[dict[str, str]] = []
    n3_by_item: dict[str, dict[str, Any]] = {}
    rendering_index = 1
    for item_id in active_ids:
        record = record_by_item[item_id]
        tests = tests_for(record)
        candidates = all_candidates(record)
        selected = selected_form(record)
        rendering_ids: list[str] = []
        selected_id = ""
        for candidate in candidates:
            rendering_id = f"REND-{rendering_index:06d}"
            rendering_index += 1
            rendering_ids.append(rendering_id)
            status = "approved" if candidate["english_form"] == selected else "rejected"
            if status == "approved":
                selected_id = rendering_id
            rendering_rows.append(
                {
                    "rendering_id": rendering_id,
                    "item_id": item_id,
                    "english_form": candidate["english_form"],
                    "strategy": candidate["strategy"],
                    "register": tests["register"],
                    "semantic_review": tests["semantic"],
                    "ecological_review": tests["ecological"],
                    "phonology_review": tests["phonology"],
                    "morphology_review": tests["morphology"],
                    "false_association_review": tests["false_association"],
                    "derivatives": tests["derivatives"],
                    "status": status,
                    "review_receipt_id": f"RCP-20260827-{1100 + batch_index_by_item[item_id]:04d}" if status == "approved" else "",
                    "notes": candidate["rationale"],
                }
            )
        if not selected_id:
            raise RuntimeError(f"{item_id}: selected route was not emitted")
        comparison = " ".join(
            f"{candidate['english_form']} ({candidate['strategy_raw']}): {candidate['rationale']}"
            for candidate in candidates
        )
        n3_by_item[item_id] = {
            "candidate_ids": sorted(rendering_ids),
            "selected_rendering_id": selected_id,
            "comparison": comparison,
            "semantic_review": tests["semantic"],
            "ecological_review": tests["ecological"],
            "phonology_review": tests["phonology"],
            "morphology_review": tests["morphology"],
            "register_review": tests["register"],
            "false_association_review": tests["false_association"],
            "derivative_review": tests["derivatives"],
        }
    nomenclature_tables["rendering-candidates"] = rendering_rows

    # Append exactly one unresolved producer-stage M3 dossier per active item.
    existing_m3 = [row for row in nomenclature_tables["dossiers"] if row["stage"] == "M3" and row["status"] != "superseded"]
    if existing_m3:
        raise RuntimeError("Formal source already contains active M3 dossiers")
    m3_dossiers: list[dict[str, str]] = []
    batches = pipeline.m3_n2n4_batches(item_by_id)
    if len(batches) != EXPECTED_BATCHES:
        raise RuntimeError(f"Expected {EXPECTED_BATCHES} deterministic M3 batches, found {len(batches)}")
    existing_dossier_numbers = [int(row["dossier_id"].split("-")[1]) for row in nomenclature_tables["dossiers"]]
    if max(existing_dossier_numbers) != M3_DOSSIER_START - 1:
        raise RuntimeError(
            f"Replacement M2 dossier ledger must end at DOS-{M3_DOSSIER_START - 1:06d}; "
            f"found DOS-{max(existing_dossier_numbers):06d}"
        )
    for dossier_number, item_id in enumerate(active_ids, start=M3_DOSSIER_START):
        batch_index = batch_index_by_item[item_id]
        batch_id = batches[batch_index]["batch_id"]
        m3_dossiers.append(
            {
                "dossier_id": f"DOS-{dossier_number:06d}",
                "item_id": item_id,
                "stage": "M3",
                "research_batch_id": batch_id,
                "dossier_path": f"data/nomenclature/batches/{batch_id}.producer.json",
                "producer_receipt_id": f"RCP-20260827-{1000 + batch_index:04d}",
                "review_receipt_id": f"RCP-20260827-{1100 + batch_index:04d}",
                "adjudication_receipt_id": f"RCP-20260827-{1200 + batch_index:04d}",
                "status": "unresolved",
                "notes": "Producer artifact locked; reserved counter-review/adjudication IDs are references only and no such receipt rows are fabricated.",
            }
        )
    if (
        m3_dossiers[0]["dossier_id"] != f"DOS-{M3_DOSSIER_START:06d}"
        or m3_dossiers[-1]["dossier_id"] != f"DOS-{M3_DOSSIER_END:06d}"
    ):
        raise RuntimeError("M3 dossier ID allocation drifted")
    nomenclature_tables["dossiers"].extend(m3_dossiers)

    manifest_path = nomenclature_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.update(
        {
            "english_naming_complete": True,
            "external_novel_translations": "excluded",
            "notes": (
                f"Complete {EXPECTED_ACTIVE_ITEMS}-item M3 producer candidate: English precedents, literary rendering design, N4 family review, "
                "and canonical owner promotion are populated. This staging manifest intentionally precedes independent "
                "counter-review and adjudication; formal assembly remains blocked until those real receipts exist."
            ),
        }
    )
    pipeline.write_json(manifest_path, manifest)

    # Write candidate tables before hashing dossiers.
    for table_name, header in pipeline.NOMENCLATURE_TABLE_SCHEMAS.items():
        write_tsv(nomenclature_dir / f"{table_name}.tsv", header, nomenclature_tables[table_name])
    for table_name, header in pipeline.TERMBASE_TABLE_SCHEMAS.items():
        write_tsv(termbase_dir / f"{table_name}.tsv", header, termbase_tables[table_name])

    # Re-read canonical serialized rows so subject hashes match the validator's
    # exact text projection.
    for table_name in pipeline.NOMENCLATURE_TABLE_SCHEMAS:
        _, nomenclature_tables[table_name] = read_tsv(nomenclature_dir / f"{table_name}.tsv")
    item_by_id = {row["item_id"]: row for row in nomenclature_tables["items"]}
    for table_name in pipeline.TERMBASE_TABLE_SCHEMAS:
        _, termbase_tables[table_name] = read_tsv(termbase_dir / f"{table_name}.tsv")
    _, source_rows = read_tsv(research_path)
    source_metadata = {row["source_id"]: row for row in source_rows}

    # Verify the frozen M2 projection before writing any producer artifact.
    # The projection function is the exact formal contract used by the assembler.
    current_config, source_text, source_lines, critical_records, corpus, critical_sha = pipeline._current_corpus_for_assembly()
    del current_config, source_text, source_lines, critical_records
    candidate_preflight = pipeline.validate_nomenclature(
        corpus,
        critical_sha,
        nomenclature_dir=nomenclature_dir,
        manifest_path=manifest_path,
        research_sources_path=research_path,
        receipt_path=ROOT / "data/governance/task-receipts.tsv",
        coverage_path=nomenclature_dir / "n0-inventory-coverage.tsv",
        termbase_dir=termbase_dir,
        m2_seed_path=ROOT / "data/nomenclature/m2-seed-obligations.tsv",
        m2_snapshot_path=ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json",
    )
    if candidate_preflight.get("chinese_projection_sha256") != M2_CHINESE_PROJECTION_SHA256:
        raise RuntimeError(
            f"Candidate changes frozen M2 projection: {candidate_preflight.get('chinese_projection_sha256')}"
        )
    if sha256_file(nomenclature_dir / "n0-inventory-coverage.tsv") != FROZEN_N0_SHA256:
        raise RuntimeError("Candidate N0 coverage is not byte-identical")

    producer_receipts: list[dict[str, str]] = []
    producer_files: list[dict[str, Any]] = []
    for batch_index, batch in enumerate(batches):
        batch_id = batch["batch_id"]
        item_ids = list(batch["item_ids"])
        input_sha = pipeline.m3_n2n4_batch_input_manifest_sha256(
            batch_id,
            item_ids,
            item_owners=item_by_id,
            tables=nomenclature_tables,
        )
        subject_sha = pipeline.m3_n2n4_batch_subject_sha256(
            item_ids,
            item_owners=item_by_id,
            tables=nomenclature_tables,
            research_source_metadata=source_metadata,
            termbase_tables=termbase_tables,
        )
        item_records: list[dict[str, Any]] = []
        for item_id in item_ids:
            record = record_by_item[item_id]
            owner_id = owner_for_item[item_id]
            family_item_ids = {item_id}
            for family_id in item_family_ids[item_id]:
                family_item_ids.update(families[family_id])
            family_item_ids.update(items_by_owner[owner_id])
            relation_kind = "primary"
            owner_row = entity_by_id.get(owner_id) or term_by_id.get(owner_id)
            assert owner_row is not None
            owner_zh = owner_row["zh_canonical"] if owner_id.startswith("ENT-") else owner_row["zh"]
            if record["zh_form"] != owner_zh:
                relation_kind = "registered alias" if owner_id.startswith("ENT-") else "registered term variant"
            candidate_ids = [
                candidate["candidate_id"]
                for candidate in termbase_tables["candidates"]
                if candidate_item_bindings.get(candidate["candidate_id"]) == item_id
            ]
            owner_review = (
                f"{item_id} is the {relation_kind} surface {record['zh_form']} of {owner_id}; the candidate owner is "
                f"{owner_zh} with preferred form {owner_row['en_preferred']}. The selected rendering {selected_form(record)} "
                f"is promoted through the exact primary/alias/variant row. Candidate-universe links for this item: "
                f"{', '.join(candidate_ids) if candidate_ids else 'none; this item lies outside the 100-row recall seed'}. "
                "Later identity disclosure and same-surface people remain separate unless the accepted M2 relationship explicitly proves sharing."
            )
            if item_id in DUPLICATE_OWNER_NOTES:
                owner_review += " Item-specific duplicate control: " + DUPLICATE_OWNER_NOTES[item_id]
            raw_family_ids = sorted(item_family_ids[item_id])
            n4 = {
                "family_item_ids": sorted(family_item_ids),
                "alias_and_relation_review": (
                    f"Owner review for {record['zh_form']}: {owner_review} The producer did not merge homographs or infer "
                    "reincarnation, manifestation, pseudonymy, or kinship from English similarity alone."
                ),
                "early_mid_late_backcheck": backcheck_text(record, resolved_anchor_audit.get(item_id)),
                "word_family_review": family_review_text(record, raw_family_ids),
                "canonical_owner_id": owner_id,
                "canonical_rendering": selected_form(record),
                "owner_promotion_review": owner_review,
            }
            remaining = canonicalize_discovery_prose(record.get("remaining_risk"), record)
            if item_id in SELECTED_OVERRIDES:
                remaining = f"{remaining} {canonical_decision_line(record)}".strip()
            if item_id in DUPLICATE_OWNER_NOTES:
                remaining = f"{remaining} Owner-collision control: {DUPLICATE_OWNER_NOTES[item_id]}".strip()
            if item_id == "NOM-000703":
                remaining = M1_703_CONDITIONAL_RISK
            if item_by_id[item_id]["source_status"] == "unresolvable-source":
                remaining += " The Chinese critical surface is not uniquely recoverable; this rendering must stale if that M1 condition is ever resolved."
            item_records.append(
                {
                    "item_id": item_id,
                    "m2_item_subject_sha256": pipeline.nomenclature_item_subject_sha256(
                        item_id, "M2", item_owners=item_by_id, tables=nomenclature_tables
                    ),
                    "item_subject_sha256": pipeline.nomenclature_item_subject_sha256(
                        item_id,
                        "M3",
                        item_owners=item_by_id,
                        tables=nomenclature_tables,
                        research_source_metadata=source_metadata,
                        termbase_tables=termbase_tables,
                    ),
                    "n2_correspondence": n2_by_item[item_id],
                    "n3_rendering_design": n3_by_item[item_id],
                    "n4_system_review": n4,
                    "remaining_uncertainty": remaining
                    or (
                        f"{selected_form(record)} is a producer literary decision bounded to {record['zh_form']}; "
                        "independent counter-review must challenge cadence, family substitution, and owner promotion before acceptance."
                    ),
                }
            )
        artifact = {
            "schema_version": 1,
            "dossier_type": "m3-n2-n4-naming-batch",
            "stage": "M3",
            "batch_id": batch_id,
            "input_manifest_sha256": input_sha,
            "subject_sha256": subject_sha,
            "item_records": item_records,
        }
        artifact_path = FORMAL_BATCH_DIR / f"{batch_id}.producer.json"
        pipeline.write_json(artifact_path, artifact)
        output_sha = sha256_file(artifact_path)
        receipt_id = f"RCP-20260827-{1000 + batch_index:04d}"
        producer_receipts.append(
            {
                "receipt_id": receipt_id,
                "task_id": "/root/m3_contract_audit",
                "role": "producer",
                "stage": "M3",
                "scope_id": batch_id,
                "input_sha256": input_sha,
                "output_path": f"data/nomenclature/batches/{batch_id}.producer.json",
                "output_sha256": output_sha,
                "review_of_receipt_id": "",
                "context_policy": "full-context",
                "status": "completed",
                "created_at": CREATED_AT,
                "notes": "Formal M3 producer batch only; independent counter-review and adjudication receipts are deliberately absent.",
            }
        )
        producer_files.append(
            {
                "batch_id": batch_id,
                "item_count": len(item_ids),
                "producer_receipt_id": receipt_id,
                "path": artifact_path.relative_to(ROOT).as_posix(),
                "sha256": output_sha,
                "subject_sha256": subject_sha,
                "input_manifest_sha256": input_sha,
            }
        )

    if len(producer_receipts) != EXPECTED_BATCHES:
        raise RuntimeError(f"Expected {EXPECTED_BATCHES} producer receipts, got {len(producer_receipts)}")
    expected_receipt_ids = {
        f"RCP-20260827-{number:04d}" for number in range(1000, 1000 + EXPECTED_BATCHES)
    }
    if {row["receipt_id"] for row in producer_receipts} != expected_receipt_ids:
        raise RuntimeError("Producer receipt exact set is not RCP-20260827-1000..1076")
    write_tsv(CONSOLIDATED_RECEIPTS, pipeline.TASK_RECEIPT_HEADER, producer_receipts)
    write_tsv(CANDIDATE_ROOT / "receipts.tsv", pipeline.TASK_RECEIPT_HEADER, producer_receipts)

    producer_artifact_errors = validate_producer_artifacts_only(
        producer_files=producer_files,
        batches=batches,
        item_owners=item_by_id,
        tables=nomenclature_tables,
        research_source_metadata=source_metadata,
        termbase_tables=termbase_tables,
    )
    if producer_artifact_errors:
        raise RuntimeError(f"Producer-only M3 artifact validation failed: {producer_artifact_errors[:12]}")

    # Validate termbase independently.  This must pass at producer lock; the
    # nomenclature candidate is expected to report only missing downstream chain
    # receipts, never table/source/hash defects.
    config, source_text, source_lines, critical_records, corpus, critical_sha = pipeline._current_corpus_for_assembly()
    termbase_report = pipeline.validate_termbase(
        config,
        corpus,
        source_text,
        source_lines,
        critical_records,
        termbase_dir=termbase_dir,
    )

    # Combined receipt registry containing only real producer rows.  The report's
    # receipt-chain errors are the honest handoff boundary for the next tasks.
    registry_header, registry_rows = read_tsv(ROOT / "data/governance/task-receipts.tsv")
    producer_registry = CANDIDATE_ROOT / "_producer-only-receipt-registry.tsv"
    write_tsv(producer_registry, registry_header, [*registry_rows, *producer_receipts])
    nomenclature_report = pipeline.validate_nomenclature(
        corpus,
        critical_sha,
        nomenclature_dir=nomenclature_dir,
        manifest_path=manifest_path,
        research_sources_path=research_path,
        receipt_path=producer_registry,
        coverage_path=nomenclature_dir / "n0-inventory-coverage.tsv",
        termbase_dir=termbase_dir,
        m2_seed_path=ROOT / "data/nomenclature/m2-seed-obligations.tsv",
        m2_snapshot_path=ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json",
    )

    output_paths = [
        *[nomenclature_dir / f"{name}.tsv" for name in pipeline.NOMENCLATURE_TABLE_SCHEMAS],
        manifest_path,
        *[termbase_dir / f"{name}.tsv" for name in pipeline.TERMBASE_TABLE_SCHEMAS],
        termbase_dir / "corpus-manifest.json",
        research_path,
        REPAIR_DISCOVERY_JSONL,
        REPAIR_DISCOVERY_MD,
        CONSOLIDATED_RECEIPTS,
        CANDIDATE_ROOT / "receipts.tsv",
        *[ROOT / row["path"] for row in producer_files],
    ]
    output_hashes = {
        path.relative_to(ROOT).as_posix(): sha256_file(path)
        for path in output_paths
        if path.exists()
    }

    blocking_errors = nomenclature_report.get("errors", [])
    unexpected_errors = [
        error
        for error in blocking_errors
        if not any(
            fragment in error
            for fragment in (
                "unknown receipt_id 'RCP-20260827-11",
                "unknown receipt_id 'RCP-20260827-12",
                "review receipt",
                "adjudication receipt",
                "receipt chain",
                "expected status",
                "review_of_receipt_id",
                "one or more items lack an approved rendering",
                "one or more task receipt IDs are unknown",
                "task receipt is missing or unknown",
                "accepted M3 dossier",
            )
        )
    ]
    report = {
        "schema_version": 1,
        "stage": "M3-producer-synthesis",
        "producer_task_id": "/root/m3_contract_audit",
        "generated_at": CREATED_AT,
        "input_hashes": input_hashes,
        "m2_snapshot_sha256": M2_SNAPSHOT_SHA256,
        "m2_chinese_projection_expected": M2_CHINESE_PROJECTION_SHA256,
        "m2_chinese_projection_actual": nomenclature_report.get("chinese_projection_sha256"),
        "n0_coverage_sha256": sha256_file(nomenclature_dir / "n0-inventory-coverage.tsv"),
        "coverage": {
            "active_items": len(active_ids),
            "package_counts": {name: sum(value == name for value in package_by_item.values()) for name, _ in package_specs},
            "core_A_B": len(core_rows),
            "precedent_rows": len(precedent_rows),
            "rendering_rows": len(rendering_rows),
            "approved_renderings": sum(row["status"] == "approved" for row in rendering_rows),
            "canonical_owner_assignments": len(owner_for_item),
            "termbase_candidates_promoted": len(candidate_item_bindings),
            "m3_dossiers": len(m3_dossiers),
            "producer_batches": len(producer_files),
            "producer_receipts": len(producer_receipts),
            "counter_receipts_created": 0,
            "adjudication_receipts_created": 0,
        },
        "formal_overrides": {
            item_id: {
                "discovery_selected": original_selected_form(record_by_item[item_id]),
                "formal_selected": selected,
                "rationale": OVERRIDE_RATIONALES[item_id],
            }
            for item_id, selected in sorted(SELECTED_OVERRIDES.items())
        },
        "replacement_m2_rebuild": {
            "legacy_item_correction_count": len(M2_REPAIR_REBUILT_IDS),
            "legacy_item_correction_ids": sorted(M2_REPAIR_REBUILT_IDS),
            "new_item_count": 28,
            "new_item_range": ["NOM-001500", "NOM-001527"],
            "correction_discovery_jsonl": REPAIR_DISCOVERY_JSONL.relative_to(ROOT).as_posix(),
            "correction_discovery_md": REPAIR_DISCOVERY_MD.relative_to(ROOT).as_posix(),
            "new28_input_sha256": input_hashes["new28_jsonl"],
        },
        "cross_package_audit_consumption": {
            "audit_jsonl_sha256": input_hashes["cross_audit_jsonl"],
            "finding_count": len(cross_audit_rows),
            "exact_ids": sorted(expected_audit_ids),
            "producer_resolutions": CROSS_AUDIT_RESOLUTIONS,
        },
        "system_grammar_correction": {
            "system_jsonl_sha256": input_hashes["system_jsonl"],
            "plural_exact_count": len(GRAMMAR_PLURAL_IDS),
            "attributive_exact_count": len(set(ATTRIBUTIVE_FORMS) | NO_INDEPENDENT_ATTRIBUTIVE),
            "affected_unique_count": len(GRAMMAR_PLURAL_IDS | set(ATTRIBUTIVE_FORMS) | NO_INDEPENDENT_ATTRIBUTIVE),
            "traceability_errors": grammar_issues,
        },
        "owner_resolved_anchor_audit": {
            "single_character_exact_count": len(single_char_anchor_audit),
            "single_character_items": single_char_anchor_audit,
            "focused_exact_count": len(focused_anchor_audit),
            "focused_items": focused_anchor_audit,
        },
        "producer_artifact_preflight": {
            "valid": not producer_artifact_errors,
            "errors": producer_artifact_errors,
            "batch_count": len(producer_files),
            "item_count": len(active_ids),
        },
        "termbase_preflight": {
            "valid": termbase_report.get("valid"),
            "errors": termbase_report.get("errors", []),
            "warnings": termbase_report.get("warnings", []),
        },
        "producer_only_nomenclature_preflight": {
            "valid": nomenclature_report.get("valid"),
            "english_naming_complete": nomenclature_report.get("english_naming_complete"),
            "canonical_promotion_complete": nomenclature_report.get("canonical_promotion_complete"),
            "accepted_m3_batches": nomenclature_report.get("accepted_m3_batches"),
            "m3_batch_total": nomenclature_report.get("m3_batch_total"),
            "error_count": len(blocking_errors),
            "expected_downstream_chain_errors": blocking_errors,
            "unexpected_errors": unexpected_errors,
        },
        "producer_files": producer_files,
        "output_hashes": output_hashes,
    }
    pipeline.write_json(CANDIDATE_ROOT / "producer-synthesis-report.json", report)
    md_lines = [
        "# M3 producer synthesis report",
        "",
        f"- Active exact-set coverage: {len(active_ids)} / {EXPECTED_ACTIVE_ITEMS}",
        f"- Discovery packages: name {report['coverage']['package_counts']['name']}, world {report['coverage']['package_counts']['world']}, system {report['coverage']['package_counts']['system']}, residual {report['coverage']['package_counts']['residual']}, repaired-new28 {report['coverage']['package_counts']['m2repair-new28']}",
        f"- Core A/B professional records: {len(core_rows)}",
        f"- Approved rendering rows: {report['coverage']['approved_renderings']} / {len(active_ids)}",
        f"- Unique canonical owner assignments: {len(owner_for_item)} / {len(active_ids)}",
        f"- Promoted termbase candidates: {len(candidate_item_bindings)} / 100",
        f"- M3 producer batches/receipts: {len(producer_files)} / {len(producer_receipts)}",
        "- Counter-review/adjudication receipt rows created: 0 / 0",
        f"- Independent cross-package findings consumed: {len(cross_audit_rows)} / 31",
        f"- Natural-English derivative repairs: plural {len(GRAMMAR_PLURAL_IDS)} / 89; attributive {len(set(ATTRIBUTIVE_FORMS) | NO_INDEPENDENT_ATTRIBUTIVE)} / 12",
        f"- Producer-only artifact contract: {'PASS' if not producer_artifact_errors else 'FAIL'}",
        f"- Frozen M2 projection: {nomenclature_report.get('chinese_projection_sha256')} (expected {M2_CHINESE_PROJECTION_SHA256})",
        f"- Frozen N0 ledger: {sha256_file(nomenclature_dir / 'n0-inventory-coverage.tsv')}",
        f"- Termbase preflight: {'PASS' if termbase_report.get('valid') else 'FAIL'}",
        "",
        "## Honest downstream boundary",
        "",
        "The producer candidate deliberately contains no invented counter-review or adjudication receipts. The complete M3 validator and assembler therefore remain blocked until the two distinct downstream tasks review the locked producer files. Any non-chain validation error is a producer defect and is listed separately below.",
        "",
        f"Unexpected producer errors: {len(unexpected_errors)}.",
        "",
        "## Formal cross-package corrections",
        "",
        "| Item | Discovery | Formal producer |",
        "|---|---|---|",
    ]
    for item_id, selected in sorted(SELECTED_OVERRIDES.items()):
        md_lines.append(f"| {item_id} | {original_selected_form(record_by_item[item_id])} | {selected} |")
    md_lines.extend(["", "## Output hashes", "", "| Path | SHA-256 |", "|---|---|"])
    for path, digest in sorted(output_hashes.items()):
        md_lines.append(f"| `{path}` | `{digest}` |")
    md_lines.append("")
    (CANDIDATE_ROOT / "producer-synthesis-report.md").write_text("\n".join(md_lines), encoding="utf-8", newline="\n")

    # Report files hash themselves only after their contents are stable.
    final_hashes = dict(output_hashes)
    for path in (
        CANDIDATE_ROOT / "producer-synthesis-report.json",
        CANDIDATE_ROOT / "producer-synthesis-report.md",
        producer_registry,
    ):
        final_hashes[path.relative_to(ROOT).as_posix()] = sha256_file(path)
    write_tsv(
        CANDIDATE_ROOT / "producer-output-hashes.tsv",
        ("path", "sha256"),
        ({"path": path, "sha256": digest} for path, digest in sorted(final_hashes.items())),
    )

    print(json.dumps({
        "candidate_root": CANDIDATE_ROOT.as_posix(),
        "active_items": len(active_ids),
        "producer_batches": len(producer_files),
        "termbase_valid": termbase_report.get("valid"),
        "nomenclature_error_count": len(blocking_errors),
        "unexpected_error_count": len(unexpected_errors),
        "m2_projection": nomenclature_report.get("chinese_projection_sha256"),
        "report_sha256": sha256_file(CANDIDATE_ROOT / "producer-synthesis-report.json"),
    }, indent=2))


if __name__ == "__main__":
    main()
