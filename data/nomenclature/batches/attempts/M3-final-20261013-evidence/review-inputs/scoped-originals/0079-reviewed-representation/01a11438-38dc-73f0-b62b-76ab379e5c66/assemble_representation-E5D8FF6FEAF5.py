from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path


ROOT = Path(r".")
JOB = Path.cwd().resolve()
EXPECTED_JOB = ROOT / "build/cli-construction/m3-reviewed-representation-20261007-n/job-02"
if JOB != EXPECTED_JOB.resolve():
    raise RuntimeError(f"Refusing to write outside this job: {JOB}")

W = ROOT / "build/cli-construction/m3-0079-bounded-rework-producer-20261006-w/job-01"
D = ROOT / "build/cli-construction/m3-0079-literary-resume-20261007-d/job-01"
J = ROOT / "build/cli-construction/m3-0079-probability-followup-producer-20261007-j/job-01"
OLD_P = ROOT / "build/cli-construction/m3-0079-literary-producer-20261006-m/job-01"
OLD_C = ROOT / "build/cli-construction/m3-0079-literary-counter-20261006-r/job-01"
D_C = ROOT / "build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01"
J_C = ROOT / "build/cli-construction/m3-0079-probability-followup-counter-20261007-l/job-01"
ROOT_READ = ROOT / "build/cli-construction/root-m3-read-source-20261007-a/build"

W_CHOICES = W / "item-choices.jsonl"
W_ROUTING = W / "derived-use-routing.jsonl"
PARAGRAPHS = ROOT_READ / "manifests/paragraphs.jsonl"
SOURCE_UNITS = ROOT_READ / "manifests/source-units.jsonl"
HEADING_TEXTS: dict[str, str] = {}

TASK_D = "01a113fc-91f1-79c1-8d46-cfd0b047fc48"
TASK_D_C = "01a11415-75be-7e03-99d4-52612ffa3241"
TASK_J = "01a11424-66f0-7c53-b07b-a3719d9720e4"
TASK_J_C = "01a1142d-0457-70e0-92de-e27f99461500"
TASK_ROOT = "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"
TASK_OLD_P = "01a1102f-3c20-77b2-8ef1-d626a81d3e48"
TASK_OLD_C = "01a11058-3e2f-78f0-9133-bb4b26b7880e"
TASK_W = "01a1107c-e2f1-7893-a3c4-f743a1d71429"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


EXPECTED_INPUTS = {
    "AGENTS.md": "6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F",
    "data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-bounded/adjudication.md": "9F6BAC19EBFD6EE8AFEC5364F0E21EF884CBA907844566A5FF17EFF06EC3FAEF",
    "data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-probability-final/adjudication.md": "7D98EE0400042FDBB4774E8DB972F39D679A56C1C5EA4260225F7986B194CF28",
    "data/nomenclature/batches/attempts/M3-N2N4-0079-20261006/adjudication.md": "5C27E552531DDA8797A605160365F250E365824C07BC2BA44ACB7EC0306E57A6",
    "build/cli-construction/m3-0079-literary-producer-20261006-m/job-01/producer.md": "F9AEEA8A0F5902C26BC19C0131BED33A221106356AB5C8563FABECFC9B6B8955",
    "build/cli-construction/m3-0079-literary-counter-20261006-r/job-01/handoff-locks.json": "36CB632207B11136883AB75DA004FC46103F12867F04AA9BD9866481E6102B0D",
    "build/cli-construction/m3-0079-literary-counter-20261006-r/job-01/counter-review.md": "136B866AB41E0E28B6ABA42A7AC72E5C42F38FB49A93DD6C166414E99EEE0C11",
    "build/cli-construction/m3-0079-literary-counter-20261006-r/job-01/counter-review.json": "AF10A243D52F1579D8007D250CE38DCE3E8D79886E70DCC713D26EF9F9B19954",
    "build/cli-construction/m3-0079-bounded-rework-producer-20261006-w/job-01/producer.md": "1AEF13DE5B50364A826CBD0920B658AABD5676EC6282375B5EBC1A8E34370321",
    "build/cli-construction/m3-0079-bounded-rework-producer-20261006-w/job-01/handoff-locks.json": "7CBD03C42F6839CCFA69686990B14C0C95859AFBEA385C80008838AE9C930953",
    "build/cli-construction/m3-0079-bounded-rework-producer-20261006-w/job-01/item-choices.jsonl": "34C0109BE9938DA041B6011489E6B04EFEA4946BB6C6E2C3A00CFA1C27C393D0",
    "build/cli-construction/m3-0079-bounded-rework-producer-20261006-w/job-01/derived-use-routing.jsonl": "6A83CF975AFD14F0C88A23C701E876761299B3C01395BAEC641983D2CA27146E",
    "build/cli-construction/m3-0079-literary-resume-20261007-d/job-01/producer.md": "0C90591E46BB686781517766CB3E2CB3F902251181983F4D7D65263F6AA5071C",
    "build/cli-construction/m3-0079-literary-resume-20261007-d/job-01/decisions.md": "15D61306BF09097F251CD88FA02313848E001927480727BF1EB36B437553E816",
    "build/cli-construction/m3-0079-literary-resume-20261007-d/job-01/handoff-locks.json": "61A0A367AD7BDB3C99BF7649AC9591AD00C4B64A0C9A7404510AEEF7F9345051",
    "build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01/counter-review.md": "B7609E6566ED90966CAFE5D5E3FD36C57BED1574460EEF8A1D851CD600C4ACEB",
    "build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01/case-review.md": "28A73E42648439959E922D1495D984F380505918C5EDE16B3B94605EC96B6EDA",
    "build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01/source-limits.md": "0A20153478B51A39A386C4C2D7F8AF7883D202FDD33672CD0B7249071911EB2E",
    "build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01/handoff-locks.json": "CA21C571B1EB779A0130ADF1D14F35D9F5C26F17CC42A692C4DC1A881F887C0F",
    "build/cli-construction/m3-0079-probability-followup-producer-20261007-j/job-01/producer.md": "5D2537364C9CB527AC29A2EFAB21BDFE1853006DE63822A7783196A57B3312D9",
    "build/cli-construction/m3-0079-probability-followup-producer-20261007-j/job-01/handoff-locks.json": "AD059AABA61525EC3F7E8EFF563EE291C314284CD47E7413E5097BB3782C6BA5",
    "build/cli-construction/m3-0079-probability-followup-counter-20261007-l/job-01/counter-review.md": "0CCB036BE43F50EE5378BF9A9856316BF10ECB429415D4307E4193306F5F3F1A",
    "build/cli-construction/m3-0079-probability-followup-counter-20261007-l/job-01/handoff-locks.json": "54FD9014EA1EF452A400E46E6B59896812303AD362D8942CECEB67C07EE3AB86",
    "data/cli-construction/m3-reviewed-representation-common-20261007.txt": None,
    "build/cli-construction/m3-mechanical-handoff-20261006-j/job-01/m3-0079-mechanical-preparation.md": "E29E6C944801799BD754D5C01612698F0B600EEE3C4D3BAAED4E766AD91B9896",
    "build/cli-construction/root-m3-read-source-20261007-a/build/zh-critical.txt": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
    "build/cli-construction/root-m3-read-source-20261007-a/build/manifests/paragraphs.jsonl": "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB",
    "build/cli-construction/root-m3-read-source-20261007-a/build/manifests/source-units.jsonl": "8DCBAE75A03321343D21F290B8DA3E9B5262866D620DCB47FC9A3C8D095E9E20",
}


def verify_input_hashes() -> list[dict]:
    records = []
    for relative, expected in EXPECTED_INPUTS.items():
        path = ROOT / relative
        actual = sha256(path)
        if expected is not None and actual != expected:
            raise RuntimeError(f"Input hash changed: {relative}: {actual} != {expected}")
        records.append({
            "path": relative.replace("\\", "/"),
            "sha256": actual,
            "read_scope": READ_SCOPES.get(relative, "文件级版本锁；未作新文学研究。"),
        })
    return records


READ_SCOPES = {
    "AGENTS.md": "完整阅读并遵守。",
    "data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-bounded/adjudication.md": "完整阅读；当前有界 A 及责任链。",
    "data/nomenclature/batches/attempts/M3-N2N4-0079-probability-final/adjudication.md": "完整阅读；仅覆盖 U04-GRADE-40 的概率差分。",
    "data/nomenclature/batches/attempts/M3-N2N4-0079-20261006/adjudication.md": "仅读取本次继承所需的旧 P/C/A 责任与分流段。",
    "build/cli-construction/m3-0079-literary-counter-20261006-r/job-01/counter-review.md": "定向阅读六项测试结论，用于保留既有 C 范围；无新研究。",
    "build/cli-construction/root-m3-read-source-20261007-a/build/zh-critical.txt": "仅文件哈希锁定；锚点文本由固定段落清单核验。",
    "build/cli-construction/root-m3-read-source-20261007-a/build/manifests/paragraphs.jsonl": "机械读取相关稳定锚、跨度与段落哈希，不作新文学判断。",
    "build/cli-construction/root-m3-read-source-20261007-a/build/manifests/source-units.jsonl": "仅机械核验 U05 标题锚及标题跨度。",
    "data/cli-construction/m3-reviewed-representation-common-20261007.txt": "完整阅读并执行。",
    "build/cli-construction/m3-mechanical-handoff-20261006-j/job-01/m3-0079-mechanical-preparation.md": "完整阅读现有投影接口、范围及预留编号说明。",
}


def read_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows),
        encoding="utf-8",
        newline="\n",
    )


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def load_paragraphs(rows: list[dict], extra_anchors=()) -> dict[str, dict]:
    needed = set()
    for row in rows:
        anchor = row.get("source_anchor") or row.get("a")
        if anchor and "#heading" not in anchor:
            needed.add(anchor)
    needed.update(extra_anchors)
    result = {}
    with PARAGRAPHS.open("r", encoding="utf-8-sig") as stream:
        for line in stream:
            obj = json.loads(line)
            if obj.get("paragraph_id") in needed:
                result[obj["paragraph_id"]] = obj
                if len(result) == len(needed):
                    break
    missing = needed - result.keys()
    if missing:
        raise RuntimeError(f"Missing D758 paragraph anchors: {sorted(missing)[:12]}")
    return result


def exact_span(paragraphs: dict[str, dict], anchor: str, surface: str) -> list[int]:
    text = paragraphs[anchor]["zh_critical"]
    first = text.find(surface)
    if first < 0:
        raise RuntimeError(f"Cannot find exact source unit {surface!r} at {anchor}")
    if text.find(surface, first + 1) >= 0:
        raise RuntimeError(f"Source unit is not unique at {anchor}: {surface!r}")
    return [first, first + len(surface)]


def update_overlay(overlays: dict[str, dict], overlay_id: str, **updates) -> None:
    if overlay_id not in overlays:
        raise RuntimeError(f"Missing declared overlay selector: {overlay_id}")
    overlays[overlay_id].update(updates)


def set_overlay_unit(overlays: dict[str, dict], paragraphs: dict[str, dict], overlay_id: str,
                     source_unit: str, english_unit: str) -> None:
    row = overlays[overlay_id]
    # Exact phrase check uses the locked D758 paragraph; source_span stays the original registered-hit selector
    # except where a separate adjudication explicitly supplies a full consuming span.
    anchor = row["source_anchor"]
    if "#heading" in anchor:
        text = HEADING_TEXTS[anchor.split("#", 1)[0]]
    else:
        text = paragraphs[anchor]["zh_critical"]
    if source_unit not in text:
        raise RuntimeError(f"D decision phrase does not match D758 at {overlay_id}: {source_unit!r}")
    row["expanded_source_unit"] = source_unit
    row["english_unit"] = english_unit


def new_overlay(paragraphs: dict[str, dict], overlay_id: str, anchor: str, source_unit: str,
                english_unit: str | None, targets: list[str], decision: str, preserve,
                subscope: str = "bounded_unprefixed_third_step") -> dict:
    paragraph = paragraphs[anchor]
    span = exact_span(paragraphs, anchor, source_unit)
    return {
        "record": "literary_use_overlay",
        "overlay_id": overlay_id,
        "subscope": subscope,
        "source_anchor": anchor,
        "source_span": span,
        "source_surface": source_unit,
        "source_paragraph_sha256": paragraph["critical_sha256"],
        "expanded_source_unit": source_unit,
        "english_unit": english_unit,
        "target_item_ids": targets,
        "p_decision": decision,
        "preserve": preserve,
        "reader_task_id": TASK_D,
        "reader_note": "Supplemental bounded decision in D's locked decisions.md; assembly-local selector, not a new formal item or ID.",
    }


def apply_item_decisions(choices: list[dict]) -> tuple[list[str], list[str], list[str], list[str]]:
    by_id = {row["item_id"]: row for row in choices}
    if len(by_id) != len(choices):
        raise RuntimeError("Duplicate item_id in W choices")

    inherited = [row["item_id"] for row in choices if row["p_rework_disposition"].startswith("inherit the exact")]
    reworked = [row["item_id"] for row in choices if row["p_rework_disposition"].startswith("P reworked")]
    historical_conditional = [row["item_id"] for row in choices if row["p_rework_disposition"].startswith("conditional")]
    conditional = [row["item_id"] for row in choices if row.get("conditional_source_binding") is not None]
    if (len(inherited), len(reworked), len(historical_conditional), len(conditional)) != (59, 32, 3, 3):
        raise RuntimeError(
            "Unexpected source disposition census: "
            f"inherited={len(inherited)}, reworked={len(reworked)}, "
            f"historical_conditional={len(historical_conditional)}, current_M1_bindings={len(conditional)}"
        )

    final_status = (
        "Merged representation candidate; not formal M3 acceptance. Exact producer/reviewer/adjudicator lineage "
        "and any still-local condition are recorded in handoff-locks.json."
    )
    for row in choices:
        row["status"] = final_status

    by_id["NOM-000095"]["use_policy"] = (
        "Current applicability is local: at SU-000098-P0001, Situ Nan says the Primordial Infant grows while the body "
        "does not change; at SU-000406-P0011—P0016, the body first sheds mortal roots and the primordial spirit then "
        "consolidates. Preserve each speaker and sequence; neither passage defines a universal mechanism. The locked "
        "adopted_m2_scope remains historical evidence and must not be projected as an unrestricted current definition."
    )
    by_id["NOM-000096"]["conditional_source_binding"] = {
        "anchor": "SU-000298-P0025",
        "current_source_form": "婴便期",
        "request": "The exact 便→变 M1 patch is already installed in B571; this literary choice was read against D758. Rebind only after current M2 passes and a new paragraph/span lock is captured.",
        "if_controlled_M1_patch_lands": "Primordial-Infant Transformation Stage",
        "until_then": "Keep this decision limited to the exact D758 span and the same-paragraph 婴变 reference. Do not claim that the old D758 hash is the current B571 paragraph lock or normalize other forms.",
    }
    by_id["NOM-000177"]["conditional_source_binding"] = {
        "anchor": "SU-000169-P0097",
        "current_source_form": "化身后期",
        "request": "The exact 身→神 M1 patch is already installed in B571; this literary choice was read against D758. Rebind only after current M2 passes and a new paragraph/span lock is captured.",
        "if_controlled_M1_patch_lands": "Late Spirit Transformation Stage",
        "until_then": "Keep the Six Desires Demon Lord as the observer and preserve the not-yet-Primordial-Infant-Transformation limit. Do not claim that the old D758 hash is the current B571 paragraph lock.",
    }
    by_id["NOM-000193"]["conditional_source_binding"] = {
        "anchor": "SU-000289-P0026",
        "current_source_form": "化身中期",
        "request": "The exact 身→神 M1 patch is already installed in B571; this literary choice was read against D758. Rebind only after current M2 passes and a new paragraph/span lock is captured.",
        "if_controlled_M1_patch_lands": "Middle Spirit Transformation Stage",
        "until_then": "Keep the stated drop to the Primordial Infant Stage conditional on losing the black pearl. Do not claim that the old D758 hash is the current B571 paragraph lock.",
    }
    by_id["NOM-000355"]["witnessed_unregistered_variants"] = [
        "鼎期老怪 — SU-000277-P0041: short reference to the same realm; use old monsters at the Tripod-Questioning stage. No new form row."
    ]
    by_id["NOM-001009"]["use_policy"] = (
        "Void Spirit Realm remains the selected item for its established realm uses. At SU-002007-P0026, use only "
        "an aura of utter extinction as one integrated local image and leave target_item_ids empty; do not treat it as "
        "a referent of this realm. Preserve the original trigger/cross-reference for audit only."
    )
    by_id["NOM-001009"]["p_rework_disposition"] = (
        "D's bounded P/C/A chain adopts the integrated local phrase with no realm target; this does not change the item name."
    )
    by_id["NOM-001684"]["n3_local_function"] = (
        "九转总名；SU-001399-P0034中王林当下说一出三劫；未叙各转机制，不推广为每转三劫。"
    )
    by_id["NOM-001684"]["use_policy"] = (
        "Keep Nine-Turn Karmic-Fire Ordeal and the three registered forms. The three ordeals are local to "
        "SU-001399-P0034; do not infer three ordeals per turn or fill in the undescribed nine-turn mechanism."
    )
    by_id["NOM-001962"]["producer_choice"] = "The Two Insights: Yin and Yang"
    by_id["NOM-001962"]["meaningful_alternative"] = {
        "english": "Two Yin-and-Yang Insights",
        "disposition": "not selected in D's bounded decision",
        "n3_comparison": "Can read as two insights each combining Yin and Yang; The Two Insights: Yin and Yang states one distinct insight for each side.",
    }
    by_id["NOM-001962"]["producer_reason"] = (
        "The Two Insights: Yin and Yang makes the one-per-side set explicit and avoids merging or duplicating the two local experiences."
    )
    by_id["NOM-001962"]["use_policy"] = (
        "The item is The Two Insights: Yin and Yang. In prose use the two insights, Yin and Yang; name each separately "
        "as Yin Insight and Yang Insight. Do not imply that each insight is itself a Yin/Yang mixture."
    )
    by_id["NOM-001981"]["use_policy"] = (
        "Singular base: Profound Ordeal. Use one Profound Ordeal; has survived three Profound Ordeals; the fourth "
        "Profound Ordeal; the nine Profound Ordeals only for an explicitly complete set; and an unknown number of "
        "Profound Ordeals when the count is unknown. Status constructions include the Profound-Ordeal level and "
        "Profound-Ordeal cultivation/power/pressure/cultivator. These are local cultivation-scale or head-noun "
        "constructions, not a parallel realm or proof that the person has undergone the named number. Preserve each "
        "source's estimate, uncertainty, report, condition, and actual event."
    )
    by_id["NOM-002110"]["producer_choice"] = "Half-Spirit-Transformation Realm"
    by_id["NOM-002110"]["meaningful_alternative"] = {
        "english": "Demigod",
        "disposition": "not selected in D's bounded decision",
        "n3_comparison": "May imply a species or divine status. Half-Spirit-Transformation Realm retains the full Spirit-Transformation root and the local Half restriction without asserting either.",
    }
    by_id["NOM-002110"]["n3_local_function"] = (
        "本地半神限制名；与化神词根的英语关系不证明已真正入化神、完成精确一半工序、是半神种族，或与假神同一。"
    )
    by_id["NOM-002110"]["producer_reason"] = (
        "Half-Spirit-Transformation Realm preserves the complete Spirit Transformation root; Demigod could suggest a species or unsupported divinity."
    )
    by_id["NOM-002110"]["use_policy"] = (
        "Use Half-Spirit-Transformation Realm. Half is the local restriction; do not claim actual Spirit Transformation, "
        "an exact half-completed process, or a demigod species. Keep distinct from False-Spirit-Transformation Realm."
    )
    by_id["NOM-002699"]["use_policy"] = (
        "Use Second Step of Cultivation for the macro step. At SU-000663-P0018, it is the step the elder wants to "
        "know about for the technique; it is a future/conditional goal, not an attained state of the elder or Liu Mei."
    )
    by_id["NOM-002865"]["producer_choice"] = "False-Spirit-Transformation Realm"
    by_id["NOM-002865"]["meaningful_alternative"] = {
        "english": "False Spirit",
        "disposition": "not selected in D's bounded decision",
        "n3_comparison": "Can denote a counterfeit spirit or entity. False-Spirit-Transformation Realm retains the complete Spirit Transformation root while keeping 假 local; it does not identify the object with NOM-002110.",
    }
    by_id["NOM-002865"]["n3_local_function"] = (
        "本地假神限制名；与化神词根的英语关系不证明假灵实体，也不与半神境界合并。"
    )
    by_id["NOM-002865"]["producer_reason"] = (
        "False-Spirit-Transformation Realm retains the complete Spirit Transformation root; False Spirit could be read as a counterfeit entity."
    )
    by_id["NOM-002865"]["use_policy"] = (
        "Use False-Spirit-Transformation Realm. Preserve 假 as the local restriction; do not infer a false spirit/entity "
        "or merge it with Half-Spirit-Transformation Realm."
    )
    by_id["NOM-002930"]["meaningful_alternative"] = {
        "english": "Yin Intention",
        "disposition": "not selected in D's bounded decision",
        "n3_comparison": "Intention shifts the local experience and understanding toward an intended action; use Yin Insight for the described 体会/感悟.",
    }
    by_id["NOM-002931"]["meaningful_alternative"] = {
        "english": "Yang Intention",
        "disposition": "not selected in D's bounded decision",
        "n3_comparison": "Intention shifts the local experience and understanding toward an intended action; use Yang Insight for the paired 体会/感悟.",
    }
    by_id["NOM-002974"]["use_policy"] = (
        "Use Third Step of Cultivation for the macro attainment. Person/status constructions may use a Third-Step "
        "powerhouse/cultivator with source-number and local predicate intact. The three supplemental short-name uses "
        "and the 42 inherited cases are listed in derived-use-routing.jsonl; do not make those 42 an exhaustive class. "
        "Collection phrases for all three steps route to their distinct existing items, not to NOM-002974 alone."
    )
    by_id["NOM-003275"]["use_policy"] = (
        "Use Divine Beginning Realm, retaining 始 with NOM-001977 while keeping this Realm a distinct object. "
        "In the animal-bone-seller account preserve the seller's stated 80% confidence; it is not a guarantee or an identity claim."
    )

    # The original P/C/A labels and W's producer task fields are retained as historical provenance.
    # The latest D/J scope and its locked decision chain are materialized in handoff-locks.json.
    return inherited, reworked, historical_conditional, conditional


def apply_route_decisions(rows: list[dict], paragraphs: dict[str, dict]) -> tuple[list[dict], dict]:
    manifest = rows[0]
    if manifest.get("record") != "routing_manifest":
        raise RuntimeError("W routing manifest not first")
    route_rows = [row for row in rows if row.get("src")]
    overlays = {row["overlay_id"]: row for row in rows if row.get("record") == "literary_use_overlay"}
    if len(overlays) != sum(row.get("record") == "literary_use_overlay" for row in rows):
        raise RuntimeError("Duplicate overlay selector in W input")

    # d1/CL 109 layer table: restore the two approximate 'around' rows to the parent template.
    d1_specs = {
        73: ("凝气期十五层左右", "around the fifteenth layer of the Qi Condensation Stage", "NOM-000053"),
        76: ("凝气期十三层左右", "around the thirteenth layer of the Qi Condensation Stage", "NOM-000053"),
        104: ("凝气三层左右", "around the third layer of the Qi Condensation Stage", "NOM-000053"),
        105: ("凝气二层左右", "around the second layer of the Qi Condensation Stage", "NOM-000053"),
    }
    found_d1 = set()
    for row in route_rows:
        if row.get("src") == "d1" and row.get("r") == "CL" and row.get("n") in d1_specs:
            n = row["n"]
            source_unit, english, target = d1_specs[n]
            row["x"] = exact_span(paragraphs, row["a"], source_unit)
            row["s"] = source_unit
            row["to"] = [target]
            row["layer_target"] = target
            row["lexical_parent_id"] = None
            row["english_unit"] = english
            row["precision_rule"] = "左右 makes this an approximate layer position; keep the parent template and do not route to an exact child layer."
            found_d1.add(n)
    if found_d1 != set(d1_specs):
        raise RuntimeError(f"Missing U01 d1/CL correction selectors: {sorted(set(d1_specs)-found_d1)}")

    found_d2 = 0
    for row in route_rows:
        if row.get("src") == "d2" and row.get("n") == 58:
            row["english_unit"] = "Second Step of Cultivation"
            row["to"] = "NOM-002699"
            row["local_reading"] = (
                "The elder wanted to know what power the technique would possess once it reached the macro Second Step of Cultivation."
            )
            row["preserve"] = "Keep it as it (the technique), wanted-to-know as purpose, and the future/conditional after-reaching clause; do not say the elder attained the Step."
            found_d2 += 1
    if found_d2 != 1:
        raise RuntimeError(f"Expected one d2 n58 route, found {found_d2}")

    r06_levels = [5, 7, 12, 30, 35, 37, 57, 58, 61, 71, 83, 91]
    for n in r06_levels:
        oid = f"R06-ORD-{n:03d}"
        unit = "玄劫之境" if n == 71 else "玄劫"
        set_overlay_unit(overlays, paragraphs, oid, unit, "the Profound-Ordeal level")

    r06_updates = {
        14: ("玄劫的实力", "the power of a Profound-Ordeal cultivator"),
        22: ("即便没有玄劫", "even without having faced a Profound Ordeal"),
        23: ("但却可与玄劫一战", "yet he could still fight a Profound-Ordeal cultivator"),
        25: ("怕是相当于几次玄劫的修为", "perhaps only cultivation equivalent to several Profound Ordeals"),
        40: ("还处于七次玄劫之中", "still at the level of seven Profound Ordeals"),
        44: ("与杜青一样都是玄劫七次", "at the level of seven Profound Ordeals, just like Du Qing"),
        46: ("玄劫第七次", "the level of the seventh Profound Ordeal"),
        47: ("处于玄劫七八次之中的修士", "cultivators around the seventh or eighth Profound-Ordeal level"),
        48: ("隐隐是玄劫六七次的程度", "seemingly around the sixth or seventh Profound-Ordeal level"),
        50: ("玄劫第九次", "the level of the ninth Profound Ordeal"),
        51: ("处于玄劫七八次的样子", "apparently around the seventh or eighth Profound-Ordeal level"),
        59: ("玄劫一次，两次、三次、四次……八次、九次", "One Profound Ordeal, two, three, four ... eight, nine!"),
        60: ("根本就没有玄劫到来", "No Profound Ordeal descended at all"),
        62: ("王林身上的气息，急速跌落，成为了玄劫三四次的样子", "Wang Lin’s aura plunged to roughly the third or fourth Profound-Ordeal level"),
        63: ("玄劫第八次", "the level of the eighth Profound Ordeal"),
        66: ("玄劫散修之头", "leader of the unaffiliated Profound-Ordeal cultivators"),
        68: ("一旦玄劫度过", "once he had survived the nine Profound Ordeals"),
        97: ("一切玄劫", "every Profound Ordeal"),
        104: ("玄劫九次", "the nine Profound Ordeals"),
        107: ("玄劫三次，次次崩溃", "Three Profound Ordeals, each one shattered!"),
        109: ("头三次玄劫", "the first three Profound Ordeals"),
        112: ("玄劫之地", "the site of the Profound Ordeal"),
        113: ("之前的三次玄劫", "the previous three Profound Ordeals"),
        115: ("第四次的玄劫", "the fourth Profound Ordeal"),
        118: ("第四次，会是什么样的玄劫呢", "What kind of Profound Ordeal would the fourth be?"),
        123: ("最后的三次玄劫", "the final three Profound Ordeals"),
        131: ("他认为在玄劫八九次中的修士", "cultivators he had thought to be around the eighth or ninth Profound-Ordeal level"),
        140: ("玄劫五次以下的元神", "primordial spirits at or below the level of five Profound Ordeals"),
        141: ("玄劫五次以下的元神", "primordial spirits at or below the level of five Profound Ordeals"),
        142: ("玄劫五次以上的修士元神", "primordial spirits of cultivators at or above the level of five Profound Ordeals"),
        143: ("玄劫修士元神不够", "there were not enough primordial spirits of Profound-Ordeal cultivators"),
    }
    for n, (source_unit, english) in r06_updates.items():
        set_overlay_unit(overlays, paragraphs, f"R06-ORD-{n:03d}", source_unit, english)
    # D corrects the shared ordinal governed by both eighth and ninth in one source phrase.
    eighth_ninth = "第八次，第九次玄劫"
    row041 = overlays["R06-ORD-041"]
    row041["source_span"] = exact_span(paragraphs, row041["source_anchor"], eighth_ninth)
    row041["source_surface"] = eighth_ninth
    row041["expanded_source_unit"] = eighth_ninth
    row041["english_unit"] = "the eighth and ninth Profound Ordeals"

    # U04 uses: exact local selections and exclusions replace the W wording at these selectors.
    u04_units = {
        5: ("空涅箭", "the secondary Void-Nie-grade arrow"),
        6: ("次空涅箭", "secondary Void-Nie-grade arrow"),
        7: ("次空涅极之宝", "an ultimate treasure of secondary Void-Nie grade"),
        8: ("次八品空涅法宝", "an eighth-rank magic treasure of secondary Void-Nie grade"),
        23: ("次空涅", "Secondary Void-Nie"),
        27: ("次空涅箭", "secondary Void-Nie-grade arrow"),
        37: ("这次空涅", "these secondary Void-Nie-grade treasures"),
        41: ("与那次空涅法宝极为相似的气息", "an aura very similar to that of that secondary Void-Nie-grade magic treasure"),
        42: ("次空涅法宝的气息", "an aura characteristic of a secondary Void-Nie-grade magic treasure"),
        43: ("比不过次空涅", "cannot match treasures of secondary Void-Nie grade"),
        49: ("次空涅十九剑", "the nineteen sword strikes of secondary Void-Nie grade"),
        52: ("两样次空涅法宝", "two secondary Void-Nie-grade magic treasures"),
        53: ("同样散出了次空涅法宝的气息", "also gave off an aura characteristic of a secondary Void-Nie-grade magic treasure"),
        54: ("之前那两样法宝并非是次空涅，而是略具备了一些气息", "the two earlier treasures were not of secondary Void-Nie grade; they bore only a trace of its aura"),
        55: ("一件真真正正的次空涅法宝", "a genuine magic treasure of secondary Void-Nie grade"),
        56: ("多少次空涅法宝", "how many secondary Void-Nie-grade magic treasures"),
        58: ("次空涅之宝晶剑", "secondary Void-Nie-grade crystal sword"),
        63: ("次空涅的气息", "an aura characteristic of secondary Void-Nie grade"),
        66: ("次空涅法宝", "magic treasures of secondary Void-Nie grade"),
        67: ("次空涅气息", "an aura characteristic of secondary Void-Nie grade"),
        69: ("两样次空涅法宝", "two secondary Void-Nie-grade magic treasures"),
        70: ("次空涅法宝铁剑", "the secondary Void-Nie-grade iron sword"),
        74: ("次空涅法宝的气息", "an aura characteristic of a secondary Void-Nie-grade magic treasure"),
    }
    for n, (source_unit, english) in u04_units.items():
        set_overlay_unit(overlays, paragraphs, f"U04-GRADE-{n:02d}", source_unit, english)
    # These are the complete, disjoint clauses; root-only selectors must not emit a competing duplicate.
    for n, source_unit, english in (
        (39, "最少也是上品次空涅", "is at least in the upper tier of secondary Void-Nie grade"),
        (40, "甚至很有可能是圆满次空涅", "may very well even be at the peak of secondary Void-Nie grade"),
    ):
        row = overlays[f"U04-GRADE-{n:02d}"]
        row["source_span"] = exact_span(paragraphs, row["source_anchor"], source_unit)
        row["source_surface"] = source_unit
        row["expanded_source_unit"] = source_unit
        row["english_unit"] = english
    # J is the latest producer for the one exact probability selector.
    overlays["U04-GRADE-40"]["reader_task_id"] = TASK_J
    overlays["U04-GRADE-40"]["preserve"] = [
        "speaker's stronger likelihood judgment",
        "even as escalation from the adjacent upper-tier estimate",
        "peak remains uncertain, not an objective confirmation",
        "object grade only; keep the artifact head and source voice",
    ]

    # U05: root, construction, action, named step, bridge, eye, realm and fourth-step apposition stay distinct.
    u05_units = {
        1: ("低头踏天", "bow the head and tread Heaven"),
        4: ("第四步踏天", "the Fourth Step, Heaven-Treading"),
        5: ("第四步踏天", "the Fourth Step, Heaven-Treading"),
        6: ("为了踏天", "to tread Heaven"),
        15: ("是否就是在踏天", "Am I now treading Heaven?"),
        20: ("从那如踏天之上", "from on high, as though treading Heaven"),
        30: ("踏天九桥", "the nine Heaven-Treading Bridges"),
        33: ("三座踏天之桥", "three Heaven-Treading Bridges"),
        35: ("一步踏天而去", "trod Heaven in a single step and departed"),
        38: ("踏天的过程", "the process of Heaven-Treading"),
        39: ("踏天之地", "the place of Heaven-Treading"),
        40: ("几座踏天之桥", "how many Heaven-Treading Bridges"),
        43: ("半只脚迈入踏天之境", "half a step into the Heaven-Treading Realm"),
        47: ("踏天一步", "One Heaven-Treading Step"),
        48: ("踏天一步", "One Heaven-Treading Step"),
        49: ("那一步，踏天而去", "with that step, he trod Heaven"),
        50: ("踏天之念", "the resolve to tread Heaven"),
        51: ("以道踏天", "use the Dao to tread Heaven"),
        52: ("踏天目望", "tread Heaven and gaze out"),
        53: ("踏天一步", "One Heaven-Treading Step"),
        54: ("一式踏天道", "a Heaven-Treading Dao technique"),
        55: ("踏天而去", "tread Heaven and depart"),
        57: ("踏天之意", "the desire to tread Heaven"),
        58: ("踏天而起", "rise to tread Heaven"),
        59: ("踏天一步", "One Heaven-Treading Step"),
        64: ("我已然踏天", "I had already attained Heaven-Treading"),
        65: ("一起踏天", "tread Heaven together"),
        67: ("踏天而来", "come treading Heaven"),
        69: ("踏天一步", "One Heaven-Treading Step"),
    }
    for n, (source_unit, english) in u05_units.items():
        set_overlay_unit(overlays, paragraphs, f"U05-HEAVEN-{n:02d}", source_unit, english)
    for n in (45,):
        set_overlay_unit(overlays, paragraphs, f"U05-HEAVEN-{n:02d}", "几座踏天之桥", "how many Heaven-Treading Bridges")

    # U03: explicit D replacements for the five widened source units.
    u03_updates = {
        "U03-THIRD-06": ("以三步大能为奴的活人", "a living person with a Third-Step powerhouse for a slave", "Keep the living person as the subject who has a powerhouse for a slave; do not reverse the relation."),
        "U03-THIRD-09": ("三步大能毕竟太过稀少", "Third-Step powerhouses were, after all, exceedingly rare", "Preserve the rarity statement and its local voice."),
        "U03-THIRD-19": ("成就三步大能后", "after becoming a Third-Step powerhouse", "This is a past attainment relative to the source event."),
        "U03-THIRD-23": ("这三步大能之术", "this technique of a Third-Step powerhouse", "Use of; do not duplicate the source head."),
        "U03-THIRD-37": ("恒古以来的三步大能之空境", "the age-old void realm of Third-Step powerhouses", "Keep the local poetic claim; do not create a registered Void Realm."),
    }
    for oid, (unit, english, preserve) in u03_updates.items():
        set_overlay_unit(overlays, paragraphs, oid, unit, english)
        overlays[oid]["preserve"] = preserve

    nie_units = {
        8: ("第三步涅空境", "the Void-Nie Realm of the Third Step", ["NOM-002974", "NOM-001055"]),
        9: ("涅空境", "the Void-Nie Realm", ["NOM-001055"]),
        10: ("三步涅空境", "the Void-Nie Realm of the Third Step", ["NOM-002974", "NOM-001055"]),
        11: ("涅空", "the Void-Nie Realm", ["NOM-001055"]),
        12: ("成为三步涅空后", "after reaching the Void-Nie Realm of the Third Step", ["NOM-002974", "NOM-001055"]),
        13: ("三步涅空修士", "cultivators in the Void-Nie Realm of the Third Step", ["NOM-002974", "NOM-001055"]),
    }
    for n, (unit, english, targets) in nie_units.items():
        oid = f"U03-NIE-{n:02d}"
        set_overlay_unit(overlays, paragraphs, oid, unit, english)
        overlays[oid]["target_item_ids"] = targets
    overlays["U06-EMPTY-SPIRIT"]["target_item_ids"] = []
    overlays["U06-EMPTY-SPIRIT"]["english_unit"] = "an aura of utter extinction"
    overlays["U06-EMPTY-SPIRIT"]["decision"] = (
        "One integrated local image. Keep the English phrase; semantic target is empty. Preserve the original 001009 "
        "trigger only as audit history. Do not split 空/灵 into entities or assert that Void Spirit Realm is extinguished."
    )

    # Replace W's incomplete 383P77 phrase with a true local unresolved record.
    uncertainty = next(row for row in rows if row.get("record") == "bounded_local_uncertainty")
    uncertainty["english_unit"] = None
    uncertainty["target_item_ids"] = []
    uncertainty["decision"] = (
        "D withdraws 'seek a breakthrough at the source’s unresolved jie stage'. The only supportable fragment is "
        "'seek a breakthrough', which covers 想要突破 but not 结期. Do not emit it as a complete unit, choose a direction, "
        "supply 丹, delete 结期, or invent Jie Stage. Keep this exact source unit out of unconditional English assembly."
    )
    uncertainty["reader_task_id"] = TASK_D

    # Update only the stale installation condition; the exact evidence remains locked to D758.
    for row in rows:
        if row.get("record") == "conditional_source_binding":
            row["request"] = (
                "The exact M1 correction is installed in B571. This decision is still bound to the locked D758 span; "
                "after current M2 passes, obtain a new paragraph hash and exact segment lock before rebinding."
            )
            row["until_patch"] = (
                "Do not treat this D758 record or hash as a current B571 binding. Rebind only the exact corrected span "
                "after M2 passes, preserving the local observer/condition and without normalizing other uses."
            )

    # Manifest-level projection counts and templates follow the explicitly adjudicated 109-row distribution.
    manifest["d1_layer_routes"] = {
        "NOM-002783": 17,
        "NOM-002786": 3,
        "NOM-002795": 22,
        "NOM-000110": 4,
        "parent_template_NOM-000053": 63,
    }
    manifest["d1_english_templates"]["estimates"] = (
        "Preserve approximation: around the [ordinal] layer of the Qi Condensation Stage for 左右; "
        "around the [ordinal] or [ordinal] layer of the Qi Condensation Stage for paired estimates; "
        "never round either form to one child."
    )

    # Add three actually selected short uses, three set uses, and two explicit local exclusions from D's bounded scan.
    extras = [
        new_overlay(paragraphs, "U03-THIRD-SUP-001", "SU-001393-P0020", "三步修为", "Third-Step cultivation",
                    ["NOM-002974"], "Short form is a cultivation-scale reference to the Third Step; retain old Suzaku's accusatory voice.",
                    ["Attribution is local to Old Suzaku; it does not say Wang Lin attained the Third Step."]),
        new_overlay(paragraphs, "U03-THIRD-SUP-002", "SU-001460-P0061", "两大三步之修", "two mighty Third-Step cultivators",
                    ["NOM-002974"], "This is a two-person Third-Step cultivator reference; preserve the number and the local aid relation.",
                    ["The two cultivators help Wang Lin; the chair's counterforce still grows. Keep both points."]),
        new_overlay(paragraphs, "U03-THIRD-SUP-003", "SU-001653-P0017", "成为了三步", "reached the Third Step of Cultivation",
                    ["NOM-002974"], "This predicate names actual attainment of the macro Third Step in the local account.",
                    ["Keep the small-number report and the separate claim about who survived the eighth Profound Ordeal."]),
        new_overlay(paragraphs, "U03-STEP-SET-480-36", "SU-000480-P0036", "修道，分为三步", "cultivation is divided into three steps",
                    ["NOM-002698", "NOM-002699", "NOM-002974"], "Set phrase names the three-step sequence as a whole; do not route it to NOM-002974 alone.",
                    ["The adjacent 第一歩 statement remains a distinct first-step use."]),
        new_overlay(paragraphs, "U03-STEP-SET-694-15", "SU-000694-P0015", "修道三步", "the three steps of cultivation",
                    ["NOM-002698", "NOM-002699", "NOM-002974"], "Set phrase names all three macro steps; the later 第三步内 remains a separate third-step use.",
                    ["Do not absorb the separately routed third-step realm subdivision."]),
        new_overlay(paragraphs, "U03-STEP-SET-836-10", "SU-000836-P0010", "只有这三步么", "only these three steps?",
                    ["NOM-002698", "NOM-002699", "NOM-002974"], "Question refers to the three-step cultivation framework as a set.",
                    ["Preserve the question and its uncertainty; do not force an answer about later steps."]),
        new_overlay(paragraphs, "U03-STEP-EXC-1935-19", "SU-001935-P0019", "骗道也是三步", "the way of deception has three steps too",
                    [], "Local analogy for the Deception Dao sequence, not the macro cultivation Third Step item.",
                    ["The macro 修道第三步 in the same paragraph remains separately routed to NOM-002974."]),
        new_overlay(paragraphs, "U03-STEP-EXC-2006-32", "SU-002006-P0032", "十三步", None,
                    [], "The 三步 character sequence is inside 十三步, a counted movement sequence; not a macro Third Step use.",
                    ["No NOM-002974 target; do not emit an item-level English name for this substring."]),
    ]

    # Preserve source row order and insert supplemental local overlays before the conditional records.
    final_rows = []
    inserted = False
    for row in rows:
        if not inserted and row.get("record") in {"conditional_source_binding", "bounded_local_uncertainty"}:
            final_rows.extend(extras)
            inserted = True
        final_rows.append(row)
    if not inserted:
        final_rows.extend(extras)

    overlay_ids = [row["overlay_id"] for row in final_rows if row.get("record") == "literary_use_overlay"]
    if len(overlay_ids) != len(set(overlay_ids)):
        raise RuntimeError("Overlay ID collision after supplemental uses")
    return final_rows, manifest


def verify_final(items: list[dict], rows: list[dict], paragraphs: dict[str, dict]) -> dict:
    item_ids = [row["item_id"] for row in items]
    if len(items) != 94 or len(set(item_ids)) != 94:
        raise RuntimeError(f"Expected 94 unique item rows, got {len(items)}")
    forms = {}
    for row in items:
        for form in row.get("current_forms", []):
            if form["form_id"] in forms:
                raise RuntimeError(f"Duplicate form id {form['form_id']}")
            forms[form["form_id"]] = {**form, "parent_item_id": row["item_id"]}
    if len(forms) != 14:
        raise RuntimeError(f"Expected 14 current forms, got {len(forms)}")

    overlays = [row for row in rows if row.get("record") == "literary_use_overlay"]
    route_d1 = [row for row in rows if row.get("src") == "d1"]
    route_d2 = [row for row in rows if row.get("src") == "d2"]
    if (len(route_d1), len(route_d2), len(overlays)) != (243, 1034, 356):
        raise RuntimeError(f"Unexpected route/overlay counts: d1={len(route_d1)} d2={len(route_d2)} overlays={len(overlays)}")

    # Deterministic span/hash/link checks only; no linguistic or literary judgment is inferred here.
    source_checks = 0
    for row in rows:
        if row.get("record") == "routing_manifest":
            continue
        anchor = row.get("source_anchor") or row.get("a")
        if not anchor or "#heading" in anchor:
            continue
        if "#heading" in anchor:
            source_id = anchor.split("#", 1)[0]
            text = HEADING_TEXTS[source_id]
            actual_hash = None
        else:
            paragraph = paragraphs[anchor]
            text = paragraph["zh_critical"]
            actual_hash = paragraph["critical_sha256"].upper()
        expected_hash = row.get("source_paragraph_sha256")
        if expected_hash and actual_hash and expected_hash.upper() != actual_hash:
            raise RuntimeError(f"Paragraph hash mismatch at {anchor}/{row.get('overlay_id')}")
        span = row.get("source_span") or row.get("x")
        surface = row.get("source_surface") if "source_surface" in row else row.get("s")
        if span and surface is not None:
            start, end = span
            if text[start:end] != surface:
                raise RuntimeError(f"Span/surface mismatch at {anchor}: {span} {surface!r}")
            source_checks += 1

    id_map = {row.get("overlay_id"): row for row in overlays}
    expected = {
        "U04-GRADE-39": ("最少也是上品次空涅", "is at least in the upper tier of secondary Void-Nie grade", ["NOM-001055"]),
        "U04-GRADE-40": ("甚至很有可能是圆满次空涅", "may very well even be at the peak of secondary Void-Nie grade", ["NOM-001055"]),
        "U06-EMPTY-SPIRIT": ("空灵俱灭的气息", "an aura of utter extinction", []),
    }
    for oid, (source, english, targets) in expected.items():
        row = id_map[oid]
        if row["expanded_source_unit"] != source or row["english_unit"] != english or row["target_item_ids"] != targets:
            raise RuntimeError(f"Unresolved adjudicated selector {oid}")
    if id_map["U04-GRADE-40"]["reader_task_id"] != TASK_J:
        raise RuntimeError("J P attribution missing on U04-GRADE-40")
    uncertainty = next(row for row in rows if row.get("record") == "bounded_local_uncertainty")
    if uncertainty["english_unit"] is not None or uncertainty["target_item_ids"]:
        raise RuntimeError("383P77 must remain excluded from unconditional English output")
    manifest = rows[0]
    if manifest["d1_layer_routes"] != {
        "NOM-002783": 17, "NOM-002786": 3, "NOM-002795": 22,
        "NOM-000110": 4, "parent_template_NOM-000053": 63,
    }:
        raise RuntimeError("109 layer distribution does not match D decision")
    return {
        "item_count": len(items),
        "unique_item_ids": len(set(item_ids)),
        "form_count": len(forms),
        "d1_route_rows": len(route_d1),
        "d2_route_rows": len(route_d2),
        "literary_use_overlay_rows": len(overlays),
        "conditional_source_binding_rows": sum(row.get("record") == "conditional_source_binding" for row in rows),
        "bounded_local_uncertainty_rows": sum(row.get("record") == "bounded_local_uncertainty" for row in rows),
        "verified_anchor_span_pairs": source_checks,
        "critical_source_sha256": sha256(ROOT_READ / "zh-critical.txt"),
        "paragraph_manifest_sha256": sha256(PARAGRAPHS),
        "formal_pipeline_qa_performed": False,
        "literary_acceptance_claimed": False,
    }, forms


def render_report(items: list[dict], forms: dict, inherited: list[str], reworked: list[str],
                  historical_conditional: list[str], conditional: list[str], verification: dict) -> str:
    form_lines = ["| Form | Chinese | English | Parent item |", "|---|---|---|---|"]
    for form_id in sorted(forms):
        form = forms[form_id]
        form_lines.append(
            f"| {form_id} | {form['zh_form']} | {form['producer_choice']} | {form['parent_item_id']} |"
        )
    return """# M3-N2N4-0079 保义表示合成稿（未接受）

## 产物与边界

本 job 将 W 的 94 项 item choices 与完整使用路由作为基稿，依次应用 D 的明确覆盖和 J 对 U04-GRADE-40 的单处覆盖。输出是可供真正文学 P 确认的合成候选，不是正式 subject、receipt、QA 通过或 M3 accepted。旧英文冲突值已从当前字段移除；锁定输入仍保存历史。

- [94 项选择及其 alternatives、N2 source IDs/claim IDs、scope、forms 与精确使用绑定](item-choices.jsonl)
- [243 条 d1 + 1,034 条 d2 路由、完整实际用法 overlays、局部条件与排除](derived-use-routing.jsonl)
- [输入/输出 SHA-256、范围化 P/C/A 来源链与机械核验](handoff-locks.json)
- [可复现的受控合成脚本](assemble_representation.py)

## 14 个现行 forms

下表由 94 项 JSONL 中的 `current_forms` 原结构逐条提取，未新增 form 或正式 ID。

""" + "\n".join(form_lines) + f"""

## 六项文学测试的承接

原独立 C 的六项结论按其锁定范围作为组级证据保留；没有把它们扩写成 94 份新的逐项评语或分数。当前行保留每项 `meaningful_alternative`、N3 比较、producer rationale、N2 边界和用法限制；D 只在 decisions.md 明确覆盖的争点应用新决定。

1. **语义与叙事生态：**可在本书局部造名，不把专业构件证据冒充整词认证；早期/后期阶梯、阴虚阳实/阴阳二意、境阶/过程、不同类别劫不合并。
2. **声源与披露：**保十四层不同说话者、空灵/空劫问句、神之始与卖方概率、朱雀猜测到成就再到温养等局部知识界限。
3. **语法与形态：**实际区分期/过程、层/期、初中后、半步、单次劫/九次集合；D 的复数、约数、数量边界和短语头词已写入具体行。
4. **声律、节奏与语域：**保留独立 C 对短境名及长仪式性专名的既有判断；不以个人偏好自动阻断可读构式。
5. **误联想：**Nie 不强制扩成 Nirvana；Void 不证明空等于虚；Ordeal 不改为 kalpa；阴阳、半/假神及空灵不引入未证本体。
6. **备选路线：**94 项 `meaningful_alternative` 及其 disposition/comparison 原样保留；五项 D 明确替换选择/备选的条目在当前 JSONL 中仅保留一个可竞争的未选路线。

## 已合成的关键交叉规则

- **选择器优先级：**锁定根 A 的范围/限制 → D 的明确决定覆盖 W → J 的 U04-GRADE-40 精确差分覆盖 D/W。未列差异处继承 W 的有效选择与 C 限制。J 的 `[49,61)` 完整消费“甚至很有可能是圆满次空涅”；U04-39 `[38,47)` 独立消费上品判断，省略号和后续引语不吞入。
- **109 层位：**17×NOM-002783、3×NOM-002786、22×NOM-002795、4×NOM-000110、63×NOM-000053 父模板。含“左右”的 73/76/104/105 保留 around，104/105 回退到父模板；d2 n58 使用 Second Step of Cultivation，术法为 it、提问为未来意愿。
- **三步：**三步短称实际增加 SU-001393-P0020、SU-001460-P0061、SU-001653-P0017；另把 SU-000480-P0036、SU-000694-P0015、SU-000836-P0010 的“三步集合”明确路由到已有三个 step items。U03-NIE-08—13 保当地涅空/三步关系。欺骗之道的三环节不路由宏观 NOM-002974；“十三步”中的三字不算该项。D 的有界扫描记有 89 个迈步/退步实际运动匹配，不把它们算作命名对象或重新展开成 9,666 路由。
- **核心词与边界：**元婴按实体/境阶/修士句法区分；婴变分别保留早期司徒南与 406 章声源/顺序；问鼎境名、争雄动词和晶石分开；阴阳二意是 The Two Insights: Yin and Yang；Void Ordeal 不预答 Apex；Half-/False-Spirit-Transformation 两项保全 Spirit Transformation 词根但不合并；Nine-Turn 的三劫计数只限 1399P34。
- **实际使用：**玄劫 145 个 selector 按单次、计数、序数、未知、总集合或修为尺度投影，绝不从邻近词头推定；次空涅 77 项限定为 artifact grade，保存气息/假品级/真玉佩、十九斩击、两个独立估计；踏天 69 项区分裸根、Way、桥、目、动作、境、One Heaven-Treading Step。
- **不确定及跨接口：**空灵俱灭的气息为 `an aura of utter extinction` 且 target 为空；7 个涅空丹仍交 NOM-000963，6 个境界/身份用法调用 NOM-001055 与 NOM-002974；三处单字绑定仍锁旧 D758 span，需当前 M2 通过后重锁 B571 段；383P77 只保留“seek a breakthrough”这一不完整谓词片段，完整命名单位不进入无条件英语装配。

## 责任链和当前待办

W 与原 0079 P/C/A 署属仍在来源 JSONL 和输入 locks 中；59 项继承项不重署为本次新研究。W 行内的 `producer_rework_task_id` 和 `p_rework_disposition` 保留的是 W 基稿当时的署属与状态；当前裁定链见 handoff-locks.json，不能把 W 当时的“待 C/A”读成现在仍待审。D 的 P/C/A 链负责 32 项续修、R01—R08/U01—U06 的明确覆盖及实际用法；J 的独立 P/C/A 链仅负责 U04-GRADE-40。具体真实 `task_id`、锁稿路径和 hash 在 handoff-locks.json 按 scope 对应。

最终表示还须由真正 P 确认本 JSONL 的实际合成值、由另一真实 C 审查当前锁稿、由有资格 A 明确裁定并完成原标准 QA。此合成任务未签 task_id、未改写任何锁稿或根表，也未把 M2 当前版本接受写成已完成。

机械计数：{verification['item_count']} 项，{verification['form_count']} forms；d1 {verification['d1_route_rows']} 行，d2 {verification['d2_route_rows']} 行，literary overlays {verification['literary_use_overlay_rows']} 行；实际锚跨度核对 {verification['verified_anchor_span_pairs']} 处。W 历史分流为继承 {len(inherited)}、续修 {len(reworked)}、条件 {len(historical_conditional)}；其旧条件项为 {', '.join(sorted(historical_conditional))}。当前三处 M1 源绑定条件为 {', '.join(sorted(conditional))}。D 的有界 A 已裁定 W 续修项中 31 项；NOM-001055 的 U04-GRADE-40 由 J/A 随后单独裁定。历史 W 条件项的本地处理见 D/J 决定，当前 M1 重绑定仍须等 M2 通过后锁定新段。
"""


def main() -> None:
    global HEADING_TEXTS
    input_records = verify_input_hashes()
    items = read_jsonl(W_CHOICES)
    routes = read_jsonl(W_ROUTING)
    if len(items) != 94 or len(routes) != 1630:
        raise RuntimeError(f"Unexpected W base rows: items={len(items)} routing={len(routes)}")
    paragraphs = load_paragraphs(routes, [
        "SU-001393-P0020", "SU-001460-P0061", "SU-001653-P0017",
        "SU-000480-P0036", "SU-000694-P0015", "SU-000836-P0010",
        "SU-001935-P0019", "SU-002006-P0032",
    ])
    needed_heading_ids = {
        row["source_anchor"].split("#", 1)[0]
        for row in routes
        if row.get("source_anchor") and "#heading" in row["source_anchor"]
    }
    with SOURCE_UNITS.open("r", encoding="utf-8-sig") as stream:
        for line in stream:
            unit = json.loads(line)
            if unit.get("source_unit_id") in needed_heading_ids:
                HEADING_TEXTS[unit["source_unit_id"]] = unit["heading_critical"]
    if needed_heading_ids - HEADING_TEXTS.keys():
        raise RuntimeError(f"Missing D758 heading units: {sorted(needed_heading_ids - HEADING_TEXTS.keys())}")

    inherited, reworked, historical_conditional, conditional = apply_item_decisions(items)
    final_routes, manifest = apply_route_decisions(routes, paragraphs)
    verification, forms = verify_final(items, final_routes, paragraphs)

    out_items = JOB / "item-choices.jsonl"
    out_routes = JOB / "derived-use-routing.jsonl"
    out_report = JOB / "representation.md"
    out_handoff = JOB / "handoff-locks.json"
    write_jsonl(out_items, items)
    write_jsonl(out_routes, final_routes)
    out_report.write_text(render_report(items, forms, inherited, reworked, historical_conditional, conditional, verification), encoding="utf-8", newline="\n")

    # Output hashes are captured after the candidate files are written. This manifest does not self-hash.
    output_records = []
    for path in (out_items, out_routes, out_report, JOB / "assemble_representation.py"):
        output_records.append({
            "path": path.name,
            "sha256": sha256(path),
            "bytes": path.stat().st_size,
            "status": "job-local review candidate; not accepted",
        })

    old_ids = set(row["item_id"] for row in items)
    chain = {
        "original_0079_chain": {
            "scope": "The locked 94-item/14-form baseline; the prior A set the batch to rework-required and the C marked 59 item decisions as boundedly inheritable. This is provenance, not formal M3 acceptance.",
            "producer": {"task_id": TASK_OLD_P, "artifact": "build/cli-construction/m3-0079-literary-producer-20261006-m/job-01/producer.md", "sha256": "F9AEEA8A0F5902C26BC19C0131BED33A221106356AB5C8563FABECFC9B6B8955"},
            "counter_reviewer": {"task_id": TASK_OLD_C, "artifact": "build/cli-construction/m3-0079-literary-counter-20261006-r/job-01/counter-review.md", "sha256": "136B866AB41E0E28B6ABA42A7AC72E5C42F38FB49A93DD6C166414E99EEE0C11"},
            "adjudicator": {"task_id": TASK_ROOT, "artifact": "data/nomenclature/batches/attempts/M3-N2N4-0079-20261006/adjudication.md", "sha256": "5C27E552531DDA8797A605160365F250E365824C07BC2BA44ACB7EC0306E57A6"},
            "item_ids": sorted(old_ids),
        },
        "W_rework_base": {
            "scope": "94 item rows and 1,630 existing route records are the unmodified input base. W's 32 rows were a frozen proposal waiting for their own distinct C/A; conflicting fields are superseded by D/J below.",
            "producer": {"task_id": TASK_W, "artifact": "build/cli-construction/m3-0079-bounded-rework-producer-20261006-w/job-01/producer.md", "sha256": "1AEF13DE5B50364A826CBD0920B658AABD5676EC6282375B5EBC1A8E34370321"},
            "input_locks": {
                "handoff": "7CBD03C42F6839CCFA69686990B14C0C95859AFBEA385C80008838AE9C930953",
                "item_choices": "34C0109BE9938DA041B6011489E6B04EFEA4946BB6C6E2C3A00CFA1C27C393D0",
                "derived_use_routing": "6A83CF975AFD14F0C88A23C701E876761299B3C01395BAEC641983D2CA27146E",
            },
            "rework_item_ids": sorted(reworked),
            "historical_source_disposition": {
                "counts": {"inherited": len(inherited), "rework_proposal": len(reworked), "conditional_proposal": len(historical_conditional)},
                "inherited_item_ids": sorted(inherited),
                "rework_proposal_item_ids": sorted(reworked),
                "conditional_proposal_item_ids": sorted(historical_conditional),
                "note": "These are W's frozen source-row dispositions, retained as provenance. They are not the current D/J adjudication status; current decisions and the three corrected-source bindings are listed separately.",
            },
        },
        "D_current_chain": {
            "scope": "Bounded P/C/A decisions in the 9F6 adjudication: rework choices; R01-R08 and U01-U06; 109 layer rows; 145 Profound-Ordeal uses; 77 grade uses; 69 Heaven-Treading uses; 42 inherited short forms plus bounded additions; 13 Nie uses; three conditional M1 bindings; and the local unresolved 383P77 unit.",
            "producer": {"task_id": "01a113fc-91f1-79c1-8d46-cfd0b047fc48", "artifact": "build/cli-construction/m3-0079-literary-resume-20261007-d/job-01/producer.md", "sha256": "0C90591E46BB686781517766CB3E2CB3F902251181983F4D7D65263F6AA5071C"},
            "decisions": {"artifact": "build/cli-construction/m3-0079-literary-resume-20261007-d/job-01/decisions.md", "sha256": "15D61306BF09097F251CD88FA02313848E001927480727BF1EB36B437553E816"},
            "counter_reviewer": {"task_id": "01a11415-75be-7e03-99d4-52612ffa3241", "artifacts": [
                {"path": "build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01/counter-review.md", "sha256": "B7609E6566ED90966CAFE5D5E3FD36C57BED1574460EEF8A1D851CD600C4ACEB"},
                {"path": "build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01/case-review.md", "sha256": "28A73E42648439959E922D1495D984F380505918C5EDE16B3B94605EC96B6EDA"},
                {"path": "build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01/source-limits.md", "sha256": "0A20153478B51A39A386C4C2D7F8AF7883D202FDD33672CD0B7249071911EB2E"}
            ]},
            "adjudicator": {"task_id": TASK_ROOT, "artifact": "data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-bounded/adjudication.md", "sha256": "9F6BAC19EBFD6EE8AFEC5364F0E21EF884CBA907844566A5FF17EFF06EC3FAEF"},
            "inherited_item_ids": sorted(inherited),
            "continued_rework_item_ids": sorted(reworked),
            "conditional_item_ids": sorted(conditional),
            "current_source_binding_note": "Current corrected-segment bindings are NOM-000096, NOM-000177 and NOM-000193. W's historical conditional proposal list is NOM-000177, NOM-000193 and NOM-001009; D resolves the latter local image with an empty semantic target. The three corrected-source bindings still require current M2 pass and new exact segment locks.",
            "route_overlay_selectors": sorted(row["overlay_id"] for row in final_routes if row.get("record") == "literary_use_overlay" and row["overlay_id"] != "U04-GRADE-40"),
            "route_table_selectors": ["d1/CL/n=1..109 (D's full 109-row read; four exact left-right updates)", "d2/n=58 (Second Step of Cultivation)"],
        },
        "J_exact_override_chain": {
            "scope": "Only U04-GRADE-40 / NOM-001055 / SU-001036-P0016 / D758 full source span [49,61); adjacent U04-GRADE-39 remains D's separate span [38,47).",
            "producer": {"task_id": TASK_J, "artifact": "build/cli-construction/m3-0079-probability-followup-producer-20261007-j/job-01/producer.md", "sha256": "5D2537364C9CB527AC29A2EFAB21BDFE1853006DE63822A7783196A57B3312D9"},
            "counter_reviewer": {"task_id": TASK_J_C, "artifact": "build/cli-construction/m3-0079-probability-followup-counter-20261007-l/job-01/counter-review.md", "sha256": "0CCB036BE43F50EE5378BF9A9856316BF10ECB429415D4307E4193306F5F3F1A"},
            "adjudicator": {"task_id": TASK_ROOT, "artifact": "data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-probability-final/adjudication.md", "sha256": "7D98EE0400042FDBB4774E8DB972F39D679A56C1C5EA4260225F7986B194CF28"},
            "selector": "U04-GRADE-40",
        },
    }
    handoff = {
        "artifact": "M3-N2N4-0079 bounded reviewed-representation merge candidate",
        "status": "not formally accepted; not a project receipt or subject",
        "scope": {"items": 94, "current_forms": 14, "full_9666_rebuild": False},
        "input_files": input_records,
        "decision_chains_by_scope": chain,
        "source_version": {
            "fixed_literary_input": "build/cli-construction/root-m3-read-source-20261007-a/build/zh-critical.txt",
            "sha256": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
            "paragraph_manifest_sha256": "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB",
            "m1_context": "B571 is installed per the current task route; this job did not rebind D758 selectors to B571. The three exact bindings remain pending current M2 pass and new segment locks.",
        },
        "mechanical_verification": verification,
        "outputs": output_records,
        "remaining_chain": [
            "A distinct real literary P confirms this exact assembled representation.",
            "A different real bilingual C reviews the locked assembled output and its exact English units.",
            "The authorized adjudicator examines the locked P/C chain and records explicit disposition; run only the existing standard QA/receipt route thereafter.",
        ],
        "nonclaims": [
            "No formal item subject, M3 acceptance, receipt, tail ID or root-table write is produced here.",
            "No current M2 acceptance is claimed; D758 remains the exact literature version of the reviewed chain.",
            "No task_id is claimed for this assembler; host identity is taken only from this job's thread.started record.",
        ],
        "self_hash_policy": "This handoff-locks.json does not self-hash. Host-maintained prompt.txt, request.json, stdout.jsonl, stderr.log and result.md were not modified.",
    }
    write_json(out_handoff, handoff)
    # Refresh output list after handoff exists; exclude the handoff from its own output hash list.
    print(json.dumps({"verification": verification, "outputs": output_records, "handoff": out_handoff.name}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
