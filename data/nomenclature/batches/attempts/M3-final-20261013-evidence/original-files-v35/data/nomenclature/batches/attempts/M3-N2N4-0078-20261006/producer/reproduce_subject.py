#!/usr/bin/env python3
"""Read-only M3-0078 proposal and hash reproducer.

This script never writes files.  It overlays this producer's proposed rows in
memory, calls the repository's canonical M2/M3 subject-hash functions, and can
emit use mappings or screened exclusions for capture with apply_patch.
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path


JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import novel_pipeline as pipeline  # noqa: E402


BATCH = "M3-N2N4-0078"
N4_DIR = ROOT / "build/cli-construction/m3-first-production-20261006-a/job-04"
N3_DIR = ROOT / "build/cli-construction/m3-first-production-20261006-a/job-03"
ITEM_ORDER = [
    "NOM-002171", "NOM-002307", "NOM-002367", "NOM-002606",
    "NOM-002686", "NOM-002966", "NOM-001646", "NOM-001836",
    "NOM-001840", "NOM-001893", "NOM-000101", "NOM-000356",
    "NOM-000508", "NOM-000561", "NOM-000706", "NOM-000970",
    "NOM-000981", "NOM-001343",
]
NAMES = {
    "NOM-002171": ("欧阳天", "欧阳", "天", "Ouyang Tian", "NAME-000567", "ENT-0748", "REND-003456", None),
    "NOM-002307": ("欧阳群", "欧阳", "群", "Ouyang Qun", "NAME-000599", "ENT-0749", "REND-003457", None),
    "NOM-002367": ("南宫寒", "南宫", "寒", "Nangong Han", "NAME-000617", "ENT-0750", "REND-003458", None),
    "NOM-002606": ("上官云", "上官", "云", "Shangguan Yun", "NAME-000673", "ENT-0751", "REND-003459", None),
    "NOM-002686": ("司马如风", "司马", "如风", "Sima Rufeng", "NAME-000696", "ENT-0752", "REND-003460", None),
    "NOM-002966": ("慕容卓", "慕容", "卓", "Murong Zhuo", "NAME-000778", "ENT-0753", "REND-003461", None),
    "NOM-001646": ("东临泰", "东临", "泰", "Donglin Tai", "NAME-000888", "ENT-0744", "REND-003452", None),
    "NOM-001836": ("上官墨", "上官", "墨", "Shangguan Mo", "NAME-000914", "ENT-0745", "REND-003453", None),
    "NOM-001840": ("端木极", "端木", "极", "Duanmu Ji", "NAME-000917", "ENT-0746", "REND-003454", None),
    "NOM-001893": ("司马云", "司马", "云", "Sima Yun", "NAME-000935", "ENT-0747", "REND-003455", None),
    "NOM-000101": ("司徒南", "司徒", "南", "Situ Nan", "NAME-000987", "ENT-0003", "REND-000259", ["REND-000260"]),
    "NOM-000356": ("司马云南", "司马", "云南", "Sima Yunnan", "NAME-001014", "ENT-0128", "REND-000859", ["REND-000860"]),
    "NOM-000508": ("慕容云", "慕容", "云", "Murong Yun", "NAME-001045", "ENT-0195", "REND-001218", ["REND-001219"]),
    "NOM-000561": ("欧阳华", "欧阳", "华", "Ouyang Hua", "NAME-001059", "ENT-0214", "REND-001335", ["REND-001336"]),
    "NOM-000706": ("申公虎", "申公", "虎", "Shengong Hu", "NAME-001093", "ENT-0284", "REND-001655", ["REND-001656"]),
    "NOM-000970": ("司马墨", "司马", "墨", "Sima Mo", "NAME-001164", "ENT-0443", "REND-002216", ["REND-002217"]),
    "NOM-000981": ("欧阳隆", "欧阳", "隆", "Ouyang Long", "NAME-001167", "ENT-0450", "REND-002239", ["REND-002240"]),
    "NOM-001343": ("欧阳慧", "欧阳", "慧", "Ouyang Hui", "NAME-001239", "ENT-0633", "REND-003019", ["REND-003020"]),
}
NEW_NAME_IDS = [
    "NOM-001646", "NOM-001836", "NOM-001840", "NOM-001893",
    "NOM-002171", "NOM-002307", "NOM-002367", "NOM-002606",
    "NOM-002686", "NOM-002966",
]
DAO_YOU_PRECEDENT_BY_ITEM = {
    item_id: f"ENPR-{1725 + index:06d}"
    for index, item_id in enumerate(
        ["NOM-000356", "NOM-000508", "NOM-000981", "NOM-002171", "NOM-002966"]
    )
}
SPECIAL_RISKS = {
    "NOM-002171": "Keep Ouyang Tian distinct from every other Ouyang owner; 天 stays in the name as sound, not as an English gloss. The local address 欧阳道友 remains an address.",
    "NOM-002307": "群 is the given-name syllable, not a group label; the nearby 我等 refers to companions and does not create an Ouyang collective.",
    "NOM-002367": "The initial 南宫 vocative stays Nangong only. The full name appears later at its own source point; no kinship or other Nangong owner is inferred.",
    "NOM-002606": "Keep Shangguan Yun distinct from Shangguan Mo. The one 上官老弟 token is an address, not an alias or kinship claim.",
    "NOM-002686": "Keep Sima Rufeng distinct from Sima Yun, Sima Yunnan, and Sima Mo. 如风 is not semantically translated as 'like the wind'.",
    "NOM-002966": "Keep Murong Zhuo distinct from Murong Yun. The unidentified white-haired elder addressed as 慕容道友 at SU-001916-P0059 remains unassigned.",
    "NOM-001646": "Donglin Tai is not renamed Xiang because he is disclosed as a branch member only at the accepted local anchor; the title 向家老祖 remains outside the name and later disclosure is not pulled forward.",
    "NOM-001836": "Black-Clad Demon Lord remains a separate title from Shangguan Mo. The title is used before the name at SU-000136-P0032; a local M2 form-registration request remains open.",
    "NOM-001840": "Demon Lord of the Eight Extremes remains separate from Duanmu Ji and asserts no territory or historical source. The recorded FORM-000201 anchor postdates an actual use; local M2 repair is requested.",
    "NOM-001893": "Sima Yun is distinct from Sima Yunnan; the 15 longer-name prefix hits and unnamed 司马 references stay excluded. Do not merge with any other Sima owner.",
    "NOM-000101": "Situ-only references remain Situ; expand to Situ Nan only where the Chinese gives the full form. No identity or biography is added in the early call forms.",
    "NOM-000356": "Sima Yunnan remains distinct from Sima Yun. Sect Master is an external role interface (NOM-002005), not part of the personal name; the derisive 老儿 shading is kept in context.",
    "NOM-000508": "Keep Murong Yun distinct from Murong Zhuo and unidentified Murong-surname speakers. 道友 is translated as a local cultivation-community vocative, not a claim about real-world Daoist affiliation.",
    "NOM-000561": "Ouyang Hua uses unmarked Pinyin only; the specific proper-name tone for 华 is not established. Do not turn 华 into 'splendor' or an identity clue.",
    "NOM-000706": "Shengong is one two-syllable compound surname. Do not split 申公 into unrelated owners or translate 虎 as an English epithet.",
    "NOM-000970": "Sima Mo is not 司墨子, 司马炎, or an unnamed Sima. Preserve the text's explicit contrast/denial and the delayed name-to-jade-slip disclosure.",
    "NOM-000981": "Keep Ouyang Long distinct from other Ouyang characters. The two 欧阳道友 instances are local address forms, not additional names.",
    "NOM-001343": "Hui is a proper-name syllable, not an English character judgment or a gloss meaning 'wise'. Gender, office, and personal history are not supplied by the name.",
}


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def max_id(rows: list[dict[str, str]], field: str) -> int:
    return max(int(row[field].rsplit("-", 1)[1]) for row in rows)


def source_additions() -> list[dict[str, str]]:
    return [
        {
            "source_id": "SRC-M3-MEULENBELD-MOJUN",
            "tier": "peer-reviewed-research",
            "language": "en",
            "source_kind": "journal-article",
            "authority_level": "scholarly",
            "title": "Vernacular ‘Fiction’ and Celestial Script: A Daoist Manual for the Use of Water Margin",
            "publisher_or_owner": "Religions 10(9), 518; MDPI",
            "locator": "https://doi.org/10.3390/rel10090518",
            "accessed_at": "2026-10-06",
            "allowed_use": "Analytical English correspondence only: the article calls Water Margin’s 108 figures ‘Demon Lords (魔君 Mo Jun)’; not an exact attestation of this novel’s title, a claim of borrowing, or a general religious identity.",
            "notes": "Mark Meulenbeld, 2019, article 518, introductory discussion of the 108 figures. Exact novel adaptation and title scope remain local literary judgments.",
        },
        {
            "source_id": "SRC-M3-BENDER-EIGHT-EXTREMES",
            "tier": "peer-reviewed-research",
            "language": "en",
            "source_kind": "journal-article",
            "authority_level": "scholarly",
            "title": "Three Narrative-Poetic Series from Du Fu’s Exile on the Western Frontiers",
            "publisher_or_owner": "Journal of Oriental Studies 51(1), 2021",
            "locator": "https://bpb-us-w2.wpmucdn.com/campuspress.yale.edu/dist/a/3702/files/2021/08/Bender-Three-Narrative-Poetic-Series-from-Du-Fus-Exile-on-the-Western-Frontiers_cropped.pdf",
            "accessed_at": "2026-10-06",
            "allowed_use": "Analytical English lexical correspondence for 八極 as ‘the world’s eight extremes’; not evidence that this novel borrows Du Fu or a cosmological doctrine.",
            "notes": "Lucas Rambo Bender, p. 49, translation/discussion of 舉意八極周. Exact application remains limited to this title’s wording.",
        },
        {
            "source_id": "SRC-M3-CAMBRIDGE-ZHUQUE",
            "tier": "peer-reviewed-research",
            "language": "en",
            "source_kind": "journal-article",
            "authority_level": "scholarly",
            "title": "Stele for Magistrate Jing Yun 景雲: An Eastern Han memorial stele from the south-west with reference to the Chuci 楚辭",
            "publisher_or_owner": "Bulletin of the School of Oriental and African Studies 84(1), 2021; Cambridge University Press",
            "locator": "https://doi.org/10.1017/S0041977X20003079",
            "accessed_at": "2026-10-06",
            "allowed_use": "English lexical correspondence only: the article writes ‘Vermilion Bird (zhuque 朱雀)’; it does not determine which current novel character/title owns the questioned heading surface.",
            "notes": "Hajni Elias, pp. 115–140; paragraph identifying the Vermilion Bird (zhuque 朱雀). This is not evidence that the novel borrows the article’s religious or astronomical context.",
        },
        {
            "source_id": "SRC-M3-LEI-HU-FELLOW-DAOIST",
            "tier": "peer-reviewed-research",
            "language": "en",
            "source_kind": "journal-article",
            "authority_level": "scholarly",
            "title": "Presentation and Analysis of ‘Three Teachings Syncretism’ in Song and Jin Poetry and Its Modern Significance",
            "publisher_or_owner": "Religions 16(1), 39; MDPI",
            "locator": "https://doi.org/10.3390/rel16010039",
            "accessed_at": "2026-10-06",
            "allowed_use": "Lexical attestation only: Table 1 renders 赠众道友二首 as ‘Two Poems for Fellow Daoist Friends’; not evidence of this novel’s source, religious doctrine, or any character’s real-world identity.",
            "notes": "Enhai Lei and Xudong Hu, 2025, p. 8, Table 1; a research article’s English title for a Song/Jin poem. Used only to support the English phrase Fellow Daoist.",
        },
        {
            "source_id": "SRC-M3-WANG-DAOYOU-PEER",
            "tier": "peer-reviewed-research",
            "language": "en",
            "source_kind": "journal-article",
            "authority_level": "scholarly",
            "title": "Cliché-ridden Online Danmei Fiction? A Case Study of Tianguan ci fu",
            "publisher_or_owner": "Acta Asiatica Varsoviensia 35, 281–314",
            "locator": "https://doi.org/10.60018/AcAsVa.iray5065",
            "accessed_at": "2026-10-06",
            "allowed_use": "Analytical address-function correspondence only: the article glosses 道友 as ‘Daoist friend’ and describes it as an address between peer religious practitioners in a different novel. This does not assert a real-world Daoist identity, direct borrowing, or shared doctrine here.",
            "notes": "Aiqing Wang, 2022, p. 296. This study of another novel is cited only as professional English-language lexical analysis; neither that novel nor its English edition supplies source text or naming precedent.",
        },
        {
            "source_id": "SRC-M3-WANG-LI-SENIOR-BROTHER",
            "tier": "peer-reviewed-research",
            "language": "en",
            "source_kind": "journal-article",
            "authority_level": "scholarly",
            "title": "The Nameless Dao in Concealment: Historical Transformations of the Quanzhen Seven Masters’ Image from Antiquity to Modernity",
            "publisher_or_owner": "Religions 16(6), 801; MDPI",
            "locator": "https://doi.org/10.3390/rel16060801",
            "accessed_at": "2026-10-06",
            "allowed_use": "Analytical English correspondence for 师兄 as ‘Senior Brother’ in a separate Quanzhen literary scene; does not prove this novel’s exact relation, source, or identity beyond its own accepted Chinese context.",
            "notes": "Xiaoting Wang and Yixuan Li, 2025, p. 13, §3.2; quotes ‘Senior Brother’ for 师兄 in The Cause-Effect Biographies of the Seven True. Used only for the English address form.",
        },
    ]


def english_precedent_additions() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    n = 1712
    for item_id in NEW_NAME_IDS:
        zh, surname, given, english, *_ = NAMES[item_id]
        rows.append({
            "precedent_id": f"ENPR-{n:06d}",
            "item_id": item_id,
            "domain": "linguistics",
            "english_form": english,
            "sense_scope": f"Standard surname-first, unmarked Hanyu Pinyin route for the accepted M2 name {zh}; no semantic translation, kinship, title, or name-specific tone claim.",
            "source_id": "SRC-M3-LOC-PINYIN",
            "locator": "pp. 1–3: Hanyu Pinyin, names as integral units, no tone marks; applied with the accepted {surname}|{given} structure".format(surname=surname, given=given),
            "evidence_type": "analytical-equivalent",
            "cultural_assumptions": "Romanization is an editorial correspondence, not evidence of genealogy, authorial intent, or disclosure of a hidden identity.",
            "strengths": f"Preserves the M2-confirmed surname/given-name boundary for {zh} while allowing stable reuse in English prose.",
            "risks": "The guide does not prove a fictional character’s individual pronunciation; name order and spacing remain item-specific judgments. For 欧阳华 the tone is explicitly unresolved.",
            "status": "verified",
            "notes": "Library of Congress source metadata reused unchanged (SRC-M3-LOC-PINYIN; registry access date 2026-08-26). This row verifies the romanization route, not acceptance of the rendering.",
        })
        n += 1
    rows.extend([
        {
            "precedent_id": "ENPR-001722", "item_id": "NOM-001836", "domain": "religious-studies",
            "english_form": "Black-Clad Demon Lord", "sense_scope": "Analytical title correspondence for the two local 黑衣魔君 uses of NOM-001836. The source uses 魔君 in a different narrative/religious context; it supports a usable English label only, not an identical rank or provenance.",
            "source_id": "SRC-M3-MEULENBELD-MOJUN", "locator": "Introductory discussion of the 108 figures: ‘Demon Lords (魔君 Mo Jun)’.",
            "evidence_type": "analytical-equivalent", "cultural_assumptions": "The novel’s current M2 note treats 黑衣魔君 as this person’s title; no historical Daoist identity is inferred.",
            "strengths": "Keeps the clothing epithet and title outside the personal name and preserves the source’s order before 上官墨.",
            "risks": "‘Demon Lord’ carries a strong supernatural register; the article’s Water Margin context does not establish a universal one-to-one translation.",
            "status": "verified", "notes": "Accessed 2026-10-06. Pinyin for the name is separately sourced through LOC. English title remains a P proposal and is not in the canonical termbase pending a local M2 forms repair.",
        },
        {
            "precedent_id": "ENPR-001723", "item_id": "NOM-001840", "domain": "religious-studies",
            "english_form": "Demon Lord of the Eight Extremes", "sense_scope": "Analytical combination for the registered title 八极魔君: Meulenbeld supplies 魔君 → ‘Demon Lords’ in another text; the source does not attest this exact combined title.",
            "source_id": "SRC-M3-MEULENBELD-MOJUN", "locator": "Introductory discussion of the 108 figures: ‘Demon Lords (魔君 Mo Jun)’.",
            "evidence_type": "analytical-equivalent", "cultural_assumptions": "No claim of an actual territory, the Eight Trigrams, a historical Daoist office, or borrowing from Water Margin.",
            "strengths": "Preserves the distinction between 八极 and 魔君 and reads as a title before or apart from the personal name.",
            "risks": "The English ‘of’ can suggest jurisdiction; the literary notes therefore constrain it to an epithet and do not infer rulership over a realm.",
            "status": "verified", "notes": "Accessed 2026-10-06. Combined-title rendering remains provisional P judgment; exact source anchor requires the FORM-000201 local repair.",
        },
        {
            "precedent_id": "ENPR-001724", "item_id": "NOM-001840", "domain": "sinology",
            "english_form": "Eight Extremes", "sense_scope": "Analytical English correspondence for 八极 as a spatial-extremity phrase; not evidence for a direct allusion or exact borrowing in the novel.",
            "source_id": "SRC-M3-BENDER-EIGHT-EXTREMES", "locator": "p. 49, discussion/translation of 舉意八極周 (‘the world’s eight extremes’).",
            "evidence_type": "analytical-equivalent", "cultural_assumptions": "A poetic parallel establishes an available English phrase, not a shared source or doctrinal application.",
            "strengths": "Avoids treating 八极 as a person’s name or translating it into an unsupported martial-art label.",
            "risks": "Bender’s source is a Du Fu poetic phrase in a distinct context; local title sense and disclosure remain controlled by this novel’s scene.",
            "status": "verified", "notes": "Accessed 2026-10-06. It contributes only the lexical head ‘Eight Extremes’ to the local title proposal.",
        },
    ])
    dao_you_item_ids = [
        "NOM-000356", "NOM-000508", "NOM-000981", "NOM-002171", "NOM-002966",
    ]
    for offset, item_id in enumerate(dao_you_item_ids):
        surname = NAMES[item_id][1]
        rows.append({
            "precedent_id": f"ENPR-{1725 + offset:06d}",
            "item_id": item_id,
            "domain": "religious-studies",
            "english_form": f"Fellow Daoist {surname}",
            "sense_scope": f"English address correspondence for the local surname + 道友 vocative of {NAMES[item_id][0]}; a scholarly title translates 赠众道友 as ‘Fellow Daoist Friends’, while separate analysis describes 道友 as an address among peer practitioners.",
            "source_id": "SRC-M3-LEI-HU-FELLOW-DAOIST",
            "locator": "p. 8, Table 1, ‘Two Poems for Fellow Daoist Friends’ for 赠众道友二首; peer-address function is separately bounded by SRC-M3-WANG-DAOYOU-PEER, p. 296.",
            "evidence_type": "analytical-equivalent",
            "cultural_assumptions": "The phrase is confined to the novel’s fictional cultivation-community address; it does not claim real-world Daoist affiliation, rank, or doctrinal identity.",
            "strengths": "Preserves direct address and keeps the surname short; the title is not expanded into a full personal name or kinship claim.",
            "risks": "‘Daoist’ may suggest historical religion beyond the scene; its scope is expressly limited to the local fictional address.",
            "status": "verified",
            "notes": "Accessed 2026-10-06. Professional English correspondence only; not a Chinese origin claim, direct-borrowing claim, or source from this novel’s English editions.",
        })
    rows.append({
        "precedent_id": "ENPR-001730",
        "item_id": "NOM-000970",
        "domain": "religious-studies",
        "english_form": "Senior Brother Sima",
        "sense_scope": "English address correspondence for the local 司马师兄 use of NOM-000970; a separate scholarly discussion renders 师兄 as ‘Senior Brother’ in a Quanzhen literary scene.",
        "source_id": "SRC-M3-WANG-LI-SENIOR-BROTHER",
        "locator": "p. 13, §3.2, quotation from The Cause-Effect Biographies of the Seven True: ‘Senior Brother, how can you speak of hardship?’ for 师兄何言辛苦.",
        "evidence_type": "analytical-equivalent",
        "cultural_assumptions": "This English phrase does not create kinship; the item-specific discipleship/seniority reading comes from the accepted local Chinese context.",
        "strengths": "Retains the address before the surname and does not disclose or merge the person beyond the local use.",
        "risks": "The external literary scene is distinct; it supports an available English expression, not shared institutional history or direct borrowing.",
        "status": "verified",
        "notes": "Accessed 2026-10-06. English address correspondence only; the M2 Chinese reading and limits remain the controlling source.",
    })
    return rows


def pinyin_candidate(item_id: str, rendering_id: str) -> dict[str, str]:
    zh, surname, given, english, *_ = NAMES[item_id]
    hua_note = " The unmarked form does not claim a proven proper-name tone for 华." if item_id == "NOM-000561" else " No name-specific tone is asserted."
    return {
        "rendering_id": rendering_id,
        "item_id": item_id,
        "english_form": english,
        "strategy": "pinyin",
        "register": "Unmarked literary personal name; honorifics and titles stay outside the canonical name.",
        "semantic_review": f"Preserves the accepted M2 structure [{surname}] + [{given}] for {zh}; neither character receives an English semantic gloss.",
        "ecological_review": "Keeps this person distinct from other names sharing one or both surname characters; each short address and title is mapped in the full-use attachment and is not silently added as an alias.",
        "phonology_review": f"Uses standard unmarked Hanyu Pinyin and avoids tone-mark clutter.{hua_note}",
        "morphology_review": f"One integral compound-surname token, one space, then the given name; any multisyllabic given name remains joined as {given}.",
        "false_association_review": SPECIAL_RISKS[item_id],
        "derivatives": "Only ordinary English grammar (including a possessive where 的 requires it); no title, kinship, alias, or identity derivative is licensed by the name row.",
        "status": "approved",
        "review_receipt_id": "",
        "notes": "Proposed status for the hypothetical post-adjudication table projection only. Not installed or accepted; independent bilingual C, root A, and M3 QA remain outstanding.",
    }


def render_context(zh: str, pinyin: str, use: dict[str, object]) -> tuple[str, str, str, list[str]]:
    use_type = str(use["use_type"])
    item_id = str(use["item_id"])
    surname = NAMES[item_id][1]
    deps: list[str] = []
    form_id = ""
    if use_type == "canonical-full-name":
        value = pinyin
        grammar = "full-name"
        if zh[int(use["end"]):int(use["end"]) + 1] == "的":
            value += "’s"
            grammar = "possessive-before-的"
        return value, "canonical-name", grammar, deps
    if use_type == "surname-only-reference":
        return surname, "surname-only", "short-form; do not expand", deps
    if use_type == "surname-only-vocative-before-full-name":
        return surname, "pre-full-name-vocative", "preserve later full-name release point", deps
    if use_type == "surname-plus-fellow-daoist-address":
        return f"Fellow Daoist {surname}", "cultivation-community-address", "vocative/address; no real-world Daoist affiliation claim", deps
    if use_type == "surname-plus-younger-brother-address":
        return f"Brother {surname}", "familiar-junior-address", "vocative; preserve senior-to-junior warmth in surrounding dialogue; no blood-kin claim", deps
    if use_type == "surname-plus-elder-brother-address":
        return f"Brother {surname}", "peer-respect-address", "vocative; no blood-kin claim", deps
    if use_type in ("surname-plus-senior-brother-address", "surname-plus-senior-brother-reference"):
        return f"Senior Brother {surname}", "discipleship-address", "preserve the local teacher/disciple seniority; no family claim", deps
    if use_type == "office-plus-surname-address":
        deps.append("NOM-002005")
        return f"Sect Master {surname}", "office-plus-surname", "provisional cross-package title; Sect Master depends on NOM-002005's own M3 proposal/review", deps
    if use_type == "surname-plus-derisive-address":
        return f"old {surname}", "derisive-surname-address", "lower-case old carries the speaker’s dismissive familiarity; not an objective age claim", deps
    if use_type == "registered-title-surface":
        form_id = "FORM-000201"
        return "Demon Lord of the Eight Extremes", "registered-title", "separate title; no territory/rulership or historical-source claim", deps
    if use_type == "item-noted-title-surface":
        return "Black-Clad Demon Lord", "item-noted-unregistered-title", "separate title; requires a local M2 forms row before controlled promotion", deps
    raise ValueError(f"Unhandled use type {use_type}")


def build_usage_rows() -> tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, object]], dict[str, object]]:
    input_path = N4_DIR / "use-mapping.jsonl"
    source_rows = [json.loads(line) for line in input_path.read_text(encoding="utf-8").splitlines()]
    output: list[dict[str, object]] = []
    excluded: list[dict[str, object]] = []
    per_item = Counter()
    per_type = Counter()
    for line_number, row in enumerate(source_rows, 1):
        zh = row["zh_critical"]
        context_sha = hashlib.sha256(zh.encode("utf-8")).hexdigest().upper()
        uses = sorted(row.get("uses", []), key=lambda u: (u["start"], u["end"], u["item_id"]))
        first_output_index = len(output)
        for index, use in enumerate(uses, 1):
            item_id = use["item_id"]
            pinyin = NAMES[item_id][3]
            adaptation, rule, frame, dependencies = render_context(zh, pinyin, use)
            use_id = f"{row['paragraph_id']}#use-{index:02d}"
            record: dict[str, object] = {
                "source_kind": "body-paragraph-use",
                "source_use_id": use_id,
                "source_map_path": "build/cli-construction/m3-first-production-20261006-a/job-04/use-mapping.jsonl",
                "source_map_line": line_number,
                "paragraph_id": row["paragraph_id"],
                "source_unit_id": row["source_unit_id"],
                "source_critical_sha256": context_sha,
                "source_span": {"start": use["start"], "end": use["end"], "surface": use["surface"]},
                "item_id": item_id,
                "use_type": use["use_type"],
                "input_basis": use["basis"],
                "english_surface_proposal": adaptation,
                "mapping_rule": rule,
                "syntactic_or_disclosure_frame": frame,
                "selected_rendering_id": NAMES[item_id][6],
                "english_precedent_ids": (
                    ["ENPR-001722"] if item_id == "NOM-001836" and use["use_type"] == "item-noted-title-surface"
                    else ["ENPR-001723", "ENPR-001724"] if item_id == "NOM-001840" and use["use_type"] == "registered-title-surface"
                    else [DAO_YOU_PRECEDENT_BY_ITEM[item_id]] if use["use_type"] == "surname-plus-fellow-daoist-address"
                    else ["ENPR-001730"] if use["use_type"] == "surname-plus-senior-brother-address"
                    else []
                ),
                "controlled_form_id": "FORM-000201" if use["use_type"] == "registered-title-surface" else None,
                "cross_package_dependencies": dependencies,
                "candidate_status": "producer proposal; not accepted",
            }
            if use["use_type"] == "item-noted-title-surface":
                record["controlled_form_id"] = None
                record["local_m2_repair_request"] = "add a controlled title-surface form only after independent local M2 review"
            output.append(record)
            per_item[item_id] += 1
            per_type[use["use_type"]] += 1
        for index, use in enumerate(uses):
            if use["use_type"] not in ("registered-title-surface", "item-noted-title-surface"):
                continue
            if index + 1 >= len(uses):
                continue
            following = uses[index + 1]
            if following["use_type"] != "canonical-full-name" or use["end"] != following["start"]:
                continue
            title_english = output[first_output_index + index]["english_surface_proposal"]
            name_english = NAMES[following["item_id"]][3]
            output[first_output_index + index]["cooccurring_title_name_sequence"] = {
                "following_source_use_id": f"{row['paragraph_id']}#use-{index + 2:02d}",
                "english_sequence_proposal": f"{title_english}, {name_english}",
                "syntactic_note": "Appositive title then full name; articles and sentence syntax remain governed by the surrounding paragraph.",
            }
            output[first_output_index + index + 1]["cooccurring_title_name_sequence"] = {
                "preceding_source_use_id": f"{row['paragraph_id']}#use-{index + 1:02d}",
                "english_sequence_proposal": f"{title_english}, {name_english}",
                "syntactic_note": "Full name follows a separately mapped title; keep the name later than any earlier title-only disclosure.",
            }
        for candidate in row.get("screened_candidates", []):
            excluded.append({
                "source_kind": "screened-nonuse",
                "source_map_path": "build/cli-construction/m3-first-production-20261006-a/job-04/use-mapping.jsonl",
                "source_map_line": line_number,
                "paragraph_id": row["paragraph_id"],
                "source_unit_id": row["source_unit_id"],
                "source_critical_sha256": context_sha,
                "source_span": {"start": candidate["start"], "end": candidate["end"], "surface": candidate["surface"]},
                "candidate_item_id": candidate.get("candidate_item_id"),
                "disposition": candidate["disposition"],
                "english_mapping": None,
            })
    title_rows = [json.loads(line) for line in (N4_DIR / "title-mapping.jsonl").read_text(encoding="utf-8").splitlines()]
    title_map: dict[str, tuple[str, list[dict[str, object]]]] = {
        "SU-000343": ("Situ Nan", [{"start": 0, "end": 3, "surface": "司徒南", "item_id": "NOM-000101", "english": "Situ Nan"}]),
        "SU-000404": ("Second-Generation Vermilion Bird? Situ Nan?", [
            {"start": 2, "end": 4, "surface": "朱雀", "item_id": None, "english": "Vermilion Bird", "source_id": "SRC-M3-CAMBRIDGE-ZHUQUE", "owner_status": "unassigned here; retain as an unresolved question"},
            {"start": 5, "end": 8, "surface": "司徒南", "item_id": "NOM-000101", "english": "Situ Nan"},
        ]),
        "SU-000409": ("Situ Nan", [{"start": 0, "end": 3, "surface": "司徒南", "item_id": "NOM-000101", "english": "Situ Nan"}]),
        "SU-000430": ("Murong Yun", [{"start": 0, "end": 3, "surface": "慕容云", "item_id": "NOM-000508", "english": "Murong Yun"}]),
        "SU-000660": ("Situ Nan Enters Seclusion Again", [
            {"start": 0, "end": 3, "surface": "司徒南", "item_id": "NOM-000101", "english": "Situ Nan"},
            {"start": 3, "end": 7, "surface": "再次闭关", "item_id": None, "english": "Enters Seclusion Again", "owner_status": "ordinary action wording; no termbase approval asserted"},
        ]),
        "SU-000872": ("Situ Nan Emerges from Seclusion", [
            {"start": 0, "end": 3, "surface": "司徒南", "item_id": "NOM-000101", "english": "Situ Nan"},
            {"start": 3, "end": 5, "surface": "出关", "item_id": None, "english": "Emerges from Seclusion", "owner_status": "ordinary action wording; no termbase approval asserted"},
        ]),
        "SU-001182": ("The Secret of Sima Mo", [
            {"start": 0, "end": 3, "surface": "司马墨", "item_id": "NOM-000970", "english": "Sima Mo"},
            {"start": 3, "end": 6, "surface": "的秘密", "item_id": None, "english": "The Secret of", "owner_status": "English title syntax; possessive relation preserved"},
        ]),
        "SU-002061": ("You Are Situ Nan!", [
            {"start": 0, "end": 2, "surface": "你是", "item_id": None, "english": "You Are", "owner_status": "preserve recognition as a direct question/exclamation in its scene"},
            {"start": 2, "end": 5, "surface": "司徒南", "item_id": "NOM-000101", "english": "Situ Nan"},
        ]),
    }
    headings: list[dict[str, object]] = []
    for row in title_rows:
        unit = row["source_unit_id"]
        english, segments = title_map[unit]
        headings.append({
            "source_kind": "chapter-heading",
            "source_unit_id": unit,
            "declared_chapter": row["declared_chapter"],
            "title_zh": row["title_zh"],
            "source_critical_sha256": row["critical_sha256"],
            "source_anchor_sha256": row["source_anchor_sha256"],
            "item_ids_from_locked_scan": row["item_ids"],
            "english_title_proposal": english,
            "segments": segments,
            "mapping_status": "producer proposal; cross-package components remain provisional",
        })
    summary = {
        "body_paragraphs_in_locked_mapping": len(source_rows),
        "body_positive_uses": len(output),
        "body_use_type_counts": dict(sorted(per_type.items())),
        "body_uses_by_item": dict(sorted(per_item.items())),
        "explicit_screened_nonuses": len(excluded),
        "chapter_headings": len(headings),
        "combined_positive_name_surfaces": len(output) + len(headings),
    }
    if len(source_rows) != 1843 or len(output) != 1990 or len(excluded) != 115 or len(headings) != 8:
        raise ValueError(f"Locked N4 counts drifted: {summary}")
    return output, excluded, headings, summary


def build_proposal() -> tuple[dict[str, object], dict[str, object]]:
    tables_dir = ROOT / "data/nomenclature"
    item_rows = read_tsv(tables_dir / "items.tsv")
    form_rows = read_tsv(tables_dir / "forms.tsv")
    name_rows = read_tsv(tables_dir / "name-analysis.tsv")
    render_rows = read_tsv(tables_dir / "rendering-candidates.tsv")
    precedent_rows = read_tsv(tables_dir / "english-precedents.tsv")
    source_rows = read_tsv(ROOT / "data/research/sources.tsv")
    entity_rows = read_tsv(ROOT / "data/termbase/entities.tsv")
    alias_rows = read_tsv(ROOT / "data/termbase/aliases.tsv")
    term_rows = read_tsv(ROOT / "data/termbase/terms.tsv")
    relation_rows = read_tsv(ROOT / "data/termbase/relations.tsv")
    variant_rows = read_tsv(ROOT / "data/termbase/term-variants.tsv")
    assert len(ITEM_ORDER) == 18 and set(ITEM_ORDER) == set(NAMES)
    assert max_id(render_rows, "rendering_id") == 3451
    assert max_id(precedent_rows, "precedent_id") == 1711
    assert max_id(entity_rows, "entity_id") == 743
    existing_source_ids = {row["source_id"] for row in source_rows}
    new_sources = source_additions()
    assert not (existing_source_ids & {row["source_id"] for row in new_sources})
    assert all(row["source_id"] in existing_source_ids for row in precedent_rows if row["item_id"] in ITEM_ORDER and row.get("source_id"))

    item_by_id = {row["item_id"]: row for row in item_rows}
    name_by_id = {row["name_analysis_id"]: row for row in name_rows}
    render_by_id = {row["rendering_id"]: row for row in render_rows}
    n4_uses, exclusions, headings, n4_summary = build_usage_rows()
    item_counts = Counter(row["item_id"] for row in n4_uses)
    name_updates = []
    item_updates = []
    selected_status_updates = []
    for item_id in ITEM_ORDER:
        zh, surname, given, english, name_id, owner_id, selected_id, alternatives = NAMES[item_id]
        item = item_by_id[item_id]
        assert item["zh_form"] == zh
        name = name_by_id[name_id]
        assert name["item_id"] == item_id and name["status"] != "superseded"
        previous_owner = item["canonical_owner_id"]
        if previous_owner:
            assert previous_owner == owner_id
        item_updates.append({
            "item_id": item_id,
            "before": {"research_status": item["research_status"], "canonical_owner_id": previous_owner},
            "after": {"research_status": "approved", "canonical_owner_id": owner_id},
            "scope_limit": "M3 lifecycle/owner fields only; all Chinese fields and M2 notes unchanged",
        })
        name_updates.append({
            "name_analysis_id": name_id,
            "item_id": item_id,
            "before": {k: name[k] for k in ("pinyin_form", "recommended_strategy", "status")},
            "after": {"pinyin_form": english, "recommended_strategy": "pinyin", "status": "approved"},
            "scope_limit": "English-owned name-analysis fields only; Chinese structure and disclosure fields unchanged",
        })
        if alternatives:
            old = render_by_id[selected_id]
            assert old["item_id"] == item_id and old["english_form"] == english and old["status"] == "shortlisted"
            selected_status_updates.append({
                "rendering_id": selected_id,
                "item_id": item_id,
                "before": {"status": old["status"]},
                "after": {"status": "approved"},
                "scope_limit": "status projection only; preserves the old row text and receipt pointer byte-for-byte",
            })

    new_renderings = [pinyin_candidate(item_id, NAMES[item_id][6]) for item_id in NEW_NAME_IDS]
    new_precedents = english_precedent_additions()
    new_entities = []
    for item_id in NEW_NAME_IDS:
        zh, _, _, english, _, owner_id, _, _ = NAMES[item_id]
        item = item_by_id[item_id]
        assert not item["canonical_owner_id"]
        new_entities.append({
            "entity_id": owner_id,
            "zh_canonical": zh,
            "pinyin": english,
            "category": "person",
            "en_preferred": english,
            "status": "approved",
            "first_source_unit": item["first_source_unit"],
            "description": f"Canonical M3 owner proposed for {item_id}; bounded to the accepted Chinese person-name sense at {item['context_anchor']}. No extra biography or relationship is implied.",
            "notes": "Post-adjudication projection only; not installed or accepted.",
        })

    candidate_ids_by_item: dict[str, list[str]] = {}
    for item_id in ITEM_ORDER:
        ids = sorted(row["rendering_id"] for row in render_rows if row["item_id"] == item_id)
        new_id = NAMES[item_id][6]
        if item_id in NEW_NAME_IDS:
            ids.append(new_id)
        candidate_ids_by_item[item_id] = sorted(ids)
    proposed_renderings = [dict(row) for row in render_rows]
    for row in proposed_renderings:
        if row["rendering_id"] in {entry["rendering_id"] for entry in selected_status_updates}:
            row["status"] = "approved"
    proposed_renderings.extend(new_renderings)
    proposed_names = [dict(row) for row in name_rows]
    for row in proposed_names:
        if row["name_analysis_id"] in {entry["name_analysis_id"] for entry in name_updates}:
            info = next(entry for entry in name_updates if entry["name_analysis_id"] == row["name_analysis_id"])
            row.update(info["after"])
    proposed_items = [dict(row) for row in item_rows]
    for row in proposed_items:
        if row["item_id"] in ITEM_ORDER:
            update = next(entry for entry in item_updates if entry["item_id"] == row["item_id"])
            row.update(update["after"])
    proposed_precedents = precedent_rows + new_precedents
    proposed_source_rows = source_rows + new_sources
    proposed_entities = entity_rows + new_entities
    for row in proposed_renderings:
        if row["item_id"] in ITEM_ORDER and row["status"] == "approved":
            # A confirmed name may have one, and only one, approved rendering.
            pass
    for item_id in ITEM_ORDER:
        approved = [row for row in proposed_renderings if row["item_id"] == item_id and row["status"] == "approved"]
        assert len(approved) == 1, (item_id, [row["rendering_id"] for row in approved])

    owners = {row["item_id"]: row for row in proposed_items}
    pipeline_tables = {
        "items": proposed_items,
        "forms": form_rows,
        "chinese-origins": read_tsv(tables_dir / "chinese-origins.tsv"),
        "name-analysis": proposed_names,
        "english-precedents": proposed_precedents,
        "rendering-candidates": proposed_renderings,
    }
    source_metadata = {row["source_id"]: row for row in proposed_source_rows}
    termbase_tables = {
        "entities": proposed_entities,
        "terms": term_rows,
        "aliases": alias_rows,
        "relations": relation_rows,
        "term-variants": variant_rows,
    }
    m2_snapshot_path = pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH
    input_manifest = pipeline.m3_n2n4_batch_input_manifest_sha256(
        BATCH, ITEM_ORDER, item_owners=owners, tables=pipeline_tables,
        m2_snapshot_path=m2_snapshot_path,
    )
    item_m2_hashes = {
        item_id: pipeline.nomenclature_item_subject_sha256(
            item_id, "M2", item_owners=owners, tables=pipeline_tables
        ) for item_id in ITEM_ORDER
    }
    item_m3_hashes = {
        item_id: pipeline.nomenclature_item_subject_sha256(
            item_id, "M3", item_owners=owners, tables=pipeline_tables,
            research_source_metadata=source_metadata, termbase_tables=termbase_tables,
        ) for item_id in ITEM_ORDER
    }
    batch_subject = pipeline.m3_n2n4_batch_subject_sha256(
        ITEM_ORDER, item_owners=owners, tables=pipeline_tables,
        research_source_metadata=source_metadata, termbase_tables=termbase_tables,
    )
    item_records = []
    for item_id in ITEM_ORDER:
        zh, surname, given, english, name_id, owner_id, selected_id, _ = NAMES[item_id]
        src_ids = ["SRC-M3-LOC-PINYIN"]
        if item_id == "NOM-000101":
            src_ids.append("SRC-M3-CAMBRIDGE-ZHUQUE")
        if item_id == "NOM-001836":
            src_ids.append("SRC-M3-MEULENBELD-MOJUN")
        if item_id == "NOM-001840":
            src_ids.extend(["SRC-M3-MEULENBELD-MOJUN", "SRC-M3-BENDER-EIGHT-EXTREMES"])
        if item_id in {"NOM-000356", "NOM-000508", "NOM-000981", "NOM-002171", "NOM-002966"}:
            src_ids.extend(["SRC-M3-LEI-HU-FELLOW-DAOIST", "SRC-M3-WANG-DAOYOU-PEER"])
        if item_id == "NOM-000970":
            src_ids.append("SRC-M3-WANG-LI-SENIOR-BROTHER")
        item_records.append({
            "item_id": item_id,
            "m2_item_subject_sha256": item_m2_hashes[item_id],
            "item_subject_sha256": item_m3_hashes[item_id],
            "canonical_owner_id": owner_id,
            "n2_correspondence": {
                "disposition": "proper-name-pinyin-route",
                "source_ids": src_ids,
                "rationale": f"M2 confirms [{surname}] + [{given}]. Reuse the unchanged Library of Congress Hanyu Pinyin route; the personal name is not semantically translated.",
                "limits": "No genealogy, real-world office, novel-specific name pronunciation, or historical borrowing follows from the romanization. Independent acceptance remains pending.",
            },
            "n3_rendering_design": {
                "candidate_ids": candidate_ids_by_item[item_id],
                "selected_rendering_id": selected_id,
                "recommended_strategy": "pinyin",
                "literary_tests": {
                    "semantic": f"Keeps the established Chinese name boundary {surname}|{given}; no character gloss is imported.",
                    "ecological": "Keeps this individual distinct in the surname/relationship cluster; all actual full and short uses are mapped in the locked N4 attachment.",
                    "phonological": "Unmarked Hanyu Pinyin; no tone marks. " + ("The proper-name tone of 华 is not established." if item_id == "NOM-000561" else "No individual audio/tone claim is made."),
                    "morphological": f"One compound-surname token, one space, then the given name ({given} stays internally joined). Titles and address words remain outside the canonical name.",
                    "register": "An unmarked personal name in narration and dialogue; honorifics and titles remain separate at the source location.",
                    "false_association": SPECIAL_RISKS[item_id],
                },
            },
            "n4_system_review": {
                "family_item_ids": ITEM_ORDER,
                "canonical_owner_id": owner_id,
                "canonical_rendering": english,
                "body_use_count": item_counts[item_id],
                "use_map_path": "M3-N2N4-0078-usage-adaptation-part-*.jsonl",
                "screening_exclusions_path": "M3-N2N4-0078-screened-exclusions.jsonl",
                "chapter_heading_count": sum(1 for h in headings if item_id in h["item_ids_from_locked_scan"]),
                "scope_note": "Each locked positive use has its own source span and English surface proposal; no unobserved use is represented as read.",
            },
        })

    row_proposal = {
        "schema_version": 1,
        "batch_id": BATCH,
        "producer_task_id": "01a10fdb-c6af-7211-aa73-f048cea65be7",
        "producer_task_id_source": "this job stdout.jsonl first thread.started record",
        "date": "2026-10-06",
        "status": "proposal-only; no row installed, no independent C/A, no formal acceptance",
        "base_table_sha256": {
            "data/nomenclature/items.tsv": sha(tables_dir / "items.tsv"),
            "data/nomenclature/forms.tsv": sha(tables_dir / "forms.tsv"),
            "data/nomenclature/name-analysis.tsv": sha(tables_dir / "name-analysis.tsv"),
            "data/nomenclature/rendering-candidates.tsv": sha(tables_dir / "rendering-candidates.tsv"),
            "data/nomenclature/english-precedents.tsv": sha(tables_dir / "english-precedents.tsv"),
            "data/research/sources.tsv": sha(ROOT / "data/research/sources.tsv"),
            "data/termbase/entities.tsv": sha(ROOT / "data/termbase/entities.tsv"),
            "data/termbase/aliases.tsv": sha(ROOT / "data/termbase/aliases.tsv"),
        },
        "updates": {
            "items.tsv": item_updates,
            "name-analysis.tsv": name_updates,
            "rendering-candidates.tsv": selected_status_updates,
        },
        "appends": {
            "rendering-candidates.tsv": new_renderings,
            "english-precedents.tsv": new_precedents,
            "research/sources.tsv": new_sources,
            "termbase/entities.tsv": new_entities,
        },
        "conditional_rows_excluded_from_current_projection": {
            "reason": "Both requested title aliases require local M2 forms completion first. They do not enter the current source rows or M3 subject; once M2 changes, this batch input manifest and member subjects must be recomputed before acceptance.",
            "forms.tsv": [
                {
                    "action": "repair existing row anchor only",
                    "form_id": "FORM-000201",
                    "before": {"item_id": "NOM-001840", "zh_form": "八极魔君", "relation_type": "title-surface", "first_source_unit": "SU-000151", "context_anchor": "SU-000151-P0006"},
                    "requested_after": {"item_id": "NOM-001840", "zh_form": "八极魔君", "relation_type": "title-surface", "first_source_unit": "SU-000145", "context_anchor": "SU-000145-P0047"},
                    "source_evidence": "SU-000145-P0047 is the earliest among the 29 locked actual title uses; it is earlier than the current FORM anchor.",
                    "not_written": True,
                },
                {
                    "action": "add the missing exact title surface after local M2 review",
                    "suggested_next_id_only_if_still_free": "FORM-000552",
                    "item_id": "NOM-001836",
                    "zh_form": "黑衣魔君",
                    "relation_type": "title-surface",
                    "first_source_unit": "SU-000136",
                    "context_anchor": "SU-000136-P0032",
                    "source_status": "clean",
                    "alignment_issue_ids": "",
                    "reason": "M2 item notes already distinguish the title from 上官墨, and N4 confirms actual title uses at P0032 and P0037; forms.tsv currently has no row.",
                    "not_written_or_reserved": True,
                },
            ],
            "termbase/aliases.tsv": [
                {
                    "suggested_next_id_only_if_still_free": "ALIAS-0023", "entity_id": "ENT-0745", "relation_type": "title",
                    "zh_alias": "黑衣魔君", "en_alias": "Black-Clad Demon Lord", "valid_from_unit": "SU-000136", "valid_to_unit": "",
                    "status": "proposed", "condition": "Only after the requested NOM-001836 form row is independently accepted.",
                },
                {
                    "suggested_next_id_only_if_still_free": "ALIAS-0024", "entity_id": "ENT-0746", "relation_type": "title",
                    "zh_alias": "八极魔君", "en_alias": "Demon Lord of the Eight Extremes", "valid_from_unit": "SU-000145", "valid_to_unit": "",
                    "status": "proposed", "condition": "Only after FORM-000201's earliest anchor is independently repaired and accepted.",
                },
            ],
        },
        "projection_hashes": {
            "m2_snapshot_sha256": sha(m2_snapshot_path),
            "m2_chinese_projection_sha256": pipeline.load_json(m2_snapshot_path).get("chinese_projection_sha256"),
            "input_manifest_sha256": input_manifest,
            "item_m2_subject_sha256": item_m2_hashes,
            "item_subject_sha256": item_m3_hashes,
            "batch_subject_sha256": batch_subject,
            "interpretation": "Hashes bind the hypothetical approved post-adjudication rows shown in appends/updates with current accepted M2. The titles/forms follow-up is not in that candidate projection; its acceptance would stale these M3 input/subject hashes.",
        },
        "n4_scope_counts": n4_summary,
        "n4_heading_map_path": "M3-N2N4-0078-chapter-title-adaptation.jsonl",
    }
    def jsonl_bytes(values: list[dict[str, object]]) -> bytes:
        return ("".join(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n" for value in values)).encode("utf-8")

    attachments = []
    for part in range(4):
        start = part * 500
        chunk = n4_uses[start:start + 500]
        payload = jsonl_bytes(chunk)
        attachments.append({"path": f"M3-N2N4-0078-usage-adaptation-part-{part + 1:02d}.jsonl", "rows": len(chunk), "sha256": hashlib.sha256(payload).hexdigest().upper()})
    for path, values in [
        ("M3-N2N4-0078-screened-exclusions.jsonl", exclusions),
        ("M3-N2N4-0078-chapter-title-adaptation.jsonl", headings),
    ]:
        payload = jsonl_bytes(values)
        attachments.append({"path": path, "rows": len(values), "sha256": hashlib.sha256(payload).hexdigest().upper()})
    row_proposal["n4_attachment_manifest"] = attachments
    row_bytes = (json.dumps(row_proposal, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    producer = {
        "schema_version": 1,
        "dossier_type": "m3-n2-n4-naming-batch",
        "stage": "M3",
        "batch_id": BATCH,
        "input_manifest_sha256": input_manifest,
        "subject_sha256": batch_subject,
        "producer_task_id": "01a10fdb-c6af-7211-aa73-f048cea65be7",
        "producer_task_id_source": "this job stdout.jsonl first thread.started record",
        "status": "locked producer proposal; not installed, not independently reviewed, not accepted",
        "m2_snapshot_sha256": sha(m2_snapshot_path),
        "m2_chinese_projection_sha256": pipeline.load_json(m2_snapshot_path).get("chinese_projection_sha256"),
        "row_proposal_path": "M3-N2N4-0078-row-proposals.json",
        "row_proposal_sha256": hashlib.sha256(row_bytes).hexdigest().upper(),
        "n4_attachments": attachments,
        "item_records": item_records,
    }
    return row_proposal, producer


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("projection", "projection-compressed", "uses", "exclusions", "headings", "summary"), default="projection")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--count", type=int, default=100)
    args = parser.parse_args()
    if args.mode in ("projection", "projection-compressed"):
        rows, producer = build_proposal()
        payload = json.dumps({"row_proposal": rows, "producer": producer}, ensure_ascii=False, indent=2).encode("utf-8")
        if args.mode == "projection-compressed":
            print(base64.b64encode(zlib.compress(payload, 9)).decode("ascii"))
        else:
            print(payload.decode("utf-8"))
        return
    uses, exclusions, headings, summary = build_usage_rows()
    values = {
        "uses": uses,
        "exclusions": exclusions,
        "headings": headings,
    }
    if args.mode == "summary":
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return
    selected = values[args.mode][args.start:args.start + args.count]
    if args.mode in ("uses", "exclusions", "headings"):
        for row in selected:
            print(json.dumps(row, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
