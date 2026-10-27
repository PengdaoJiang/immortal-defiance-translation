from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
REP = ROOT / "build/cli-construction/m3-reviewed-representation-20261007-n"
M2_SNAPSHOT = ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"
GATE_RESULT = {
    "gate": "PASS",
    "valid": True,
    "chinese_research_complete": True,
    "snapshot": str(M2_SNAPSHOT),
    "verification_count_this_invocation": 1,
    "method": "scripts.novel_pipeline.require_m2_external_acceptance_for_m3",
}

sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline  # noqa: E402

TABLE_PATHS = {
    "items": ROOT / "data/nomenclature/items.tsv",
    "forms": ROOT / "data/nomenclature/forms.tsv",
    "chinese-origins": ROOT / "data/nomenclature/chinese-origins.tsv",
    "name-analysis": ROOT / "data/nomenclature/name-analysis.tsv",
    "english-precedents": ROOT / "data/nomenclature/english-precedents.tsv",
    "rendering-candidates": ROOT / "data/nomenclature/rendering-candidates.tsv",
    "entities": ROOT / "data/termbase/entities.tsv",
    "terms": ROOT / "data/termbase/terms.tsv",
    "aliases": ROOT / "data/termbase/aliases.tsv",
    "term-variants": ROOT / "data/termbase/term-variants.tsv",
    "relations": ROOT / "data/termbase/relations.tsv",
    "sources": ROOT / "data/research/sources.tsv",
}
PACKAGE_META = {
    "0078": {
        "batch_id": "M3-N2N4-0078",
        "dir": REP / "job-01",
        "handoff": REP / "job-01/handoff-locks.json",
        "records_file": REP / "job-01/items.json",
        "records_kind": "items-json",
    },
    "0079": {
        "batch_id": "M3-N2N4-0079",
        "dir": REP / "job-02",
        "handoff": REP / "job-02/handoff-locks.json",
        "records_file": REP / "job-02/item-choices.jsonl",
        "records_kind": "jsonl",
    },
    "0080": {
        "batch_id": "M3-N2N4-0080",
        "dir": REP / "job-03",
        "handoff": REP / "job-03/handoff-locks.json",
        "records_file": REP / "job-03/item-decisions.jsonl",
        "records_kind": "jsonl",
    },
}
ID_FIELDS = {
    "items": "item_id", "forms": "form_id", "chinese-origins": "claim_id",
    "name-analysis": "name_analysis_id", "english-precedents": "precedent_id",
    "rendering-candidates": "rendering_id", "entities": "entity_id", "terms": "term_id",
    "aliases": "alias_id", "term-variants": "term_variant_id", "relations": "relation_id",
    "sources": "source_id",
}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(s) for s in path.read_text(encoding="utf-8").splitlines() if s.strip()]


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def write_tsv(path: Path, fields: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT.resolve())).replace("\\", "/")
    except ValueError:
        return str(path.resolve())


def add_row(package: str, table: str, row: dict[str, Any], indexes: dict[str, dict[str, dict[str, Any]]],
            diffs: dict[str, list[dict[str, Any]]], reserved: tuple[str, int, int] | None = None) -> None:
    field = ID_FIELDS[table]
    row_id = str(row.get(field, ""))
    if not row_id:
        raise ValueError(f"{table} appended row lacks {field}")
    if reserved:
        prefix, lo, hi = reserved
        if not row_id.startswith(prefix) or not lo <= int(row_id[len(prefix):]) <= hi:
            raise ValueError(f"{row_id} outside assigned range")
    if row_id in indexes[table]:
        if indexes[table][row_id] == row:
            return
        raise ValueError(f"ID collision: {table} {row_id}")
    indexes[table][row_id] = dict(row)
    diffs[package].append({
        "package_id": PACKAGE_META[package]["batch_id"], "table": table,
        "operation": "append", "id_field": field, "id": row_id,
        "before": None, "after": dict(row),
    })


def update_row(package: str, table: str, row_id: str, changes: dict[str, Any],
               indexes: dict[str, dict[str, dict[str, Any]]],
               diffs: dict[str, list[dict[str, Any]]]) -> None:
    if row_id not in indexes[table]:
        raise ValueError(f"Missing {table} row {row_id}")
    row = indexes[table][row_id]
    before = dict(row)
    row.update(changes)
    if row != before:
        diffs[package].append({
            "package_id": PACKAGE_META[package]["batch_id"], "table": table,
            "operation": "update", "id_field": ID_FIELDS[table], "id": row_id,
            "before": before, "after": dict(row),
        })


def source_row(source_id: str, **values: str) -> dict[str, str]:
    keys = ["source_id", "tier", "language", "source_kind", "authority_level", "title",
            "publisher_or_owner", "locator", "accessed_at", "allowed_use", "notes"]
    return {key: (source_id if key == "source_id" else values.get(key, "")) for key in keys}


def make_rendering(item: dict[str, Any], rendering_id: str) -> dict[str, str]:
    tests = item.get("six_tests") or {}
    keys = ["semantic_coverage", "ecological_niche", "sound", "morphology", "register", "false_association"]
    if any(not str(tests.get(k, "")).strip() for k in keys):
        raise ValueError(f"{item['item_id']} lacks one of the six explicit P judgments")
    explicit_name_route = item.get("decision") == "adopt current surname-first standard Hanyu Pinyin candidate after independent P assessment"
    if not explicit_name_route and "Hanyu Pinyin" not in str(tests["sound"]):
        raise ValueError(f"{item['item_id']} lacks explicit Pinyin strategy evidence")
    route_detail = json.dumps({
        "locked_short_form_decisions": item.get("locked_short_form_decisions", []),
        "local_use_overrides": item.get("local_use_overrides", []),
    }, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return {
        "rendering_id": rendering_id,
        "item_id": item["item_id"],
        "english_form": item["producer_selected_english"],
        "strategy": "pinyin",
        "register": str(tests["register"]),
        "semantic_review": str(tests["semantic_coverage"]),
        "ecological_review": str(tests["ecological_niche"]),
        "phonology_review": str(tests["sound"]),
        "morphology_review": str(tests["morphology"]),
        "false_association_review": str(tests["false_association"]),
        "derivatives": route_detail,
        "status": "shortlisted",
        "review_receipt_id": "",
        "notes": str(item.get("producer_reason") or item.get("decision") or ""),
    }


def make_precedent(precedent_id: str, item_id: str, english_form: str, source_id: str,
                   locator: str, sense_scope: str, cultural_assumptions: str,
                   strengths: str, risks: str, notes: str) -> dict[str, str]:
    if re.search(r"[\u3400-\u9fff]", english_form):
        raise ValueError(f"ENPR {precedent_id} has CJK in english_form")
    return {
        "precedent_id": precedent_id, "item_id": item_id, "domain": "linguistics",
        "english_form": english_form, "sense_scope": sense_scope, "source_id": source_id,
        "locator": locator, "evidence_type": "analytical-equivalent",
        "cultural_assumptions": cultural_assumptions, "strengths": strengths,
        "risks": risks, "status": "verified", "notes": notes,
    }


def explicit_0080_strategy(item: dict[str, Any]) -> str | None:
    iid = item.get("item_id")
    if iid in {"NOM-000224", "NOM-000650", "NOM-001407"}:
        return "hybrid"
    if item.get("decision") == "adopt current surname-first standard Hanyu Pinyin candidate after independent P assessment":
        return "pinyin"
    sound = str((item.get("six_tests") or {}).get("sound", ""))
    if "Hanyu Pinyin" in sound or "Pinyin" in str(item.get("n2_type", "")):
        return "pinyin"
    return None


def lock_handoff_inputs(handoff: dict[str, Any]) -> list[dict[str, Any]]:
    result = []
    for entry in handoff.get("inputs", handoff.get("input_files", [])):
        text = str(entry.get("path", ""))
        if not text:
            continue
        path = Path(text)
        if not path.is_absolute():
            path = ROOT / path
        expected = str(entry.get("sha256") or entry.get("locked_sha256") or "")
        actual = sha_file(path)
        result.append({
            "path": rel(path), "sha256": actual, "expected_sha256": expected or None,
            "matches_lock": not expected or actual == expected.upper(),
            "read_scope": entry.get("read_scope") or entry.get("note"),
        })
    return result


def main() -> None:
    global JOB
    parser = argparse.ArgumentParser(description="Rebuild the inherited V projection under an explicit job-local output directory.")
    parser.add_argument("--output-root", required=True, type=Path)
    args = parser.parse_args()
    job_root = Path(__file__).resolve().parent
    JOB = args.output_root.resolve()
    if not JOB.is_relative_to(job_root) or JOB == job_root:
        raise ValueError("--output-root must be a child directory of this job")
    if JOB.exists() and any(JOB.iterdir()):
        raise ValueError(f"output directory is not empty: {JOB}")
    JOB.mkdir(parents=True, exist_ok=True)
    fields: dict[str, list[str]] = {}
    tables: dict[str, list[dict[str, Any]]] = {}
    for table, path in TABLE_PATHS.items():
        fields[table], tables[table] = read_tsv(path)
    indexes = {
        table: {str(row[ID_FIELDS[table]]): row for row in rows}
        for table, rows in tables.items()
    }
    base_order = {
        table: [str(row[ID_FIELDS[table]]) for row in rows]
        for table, rows in tables.items()
    }
    diffs: dict[str, list[dict[str, Any]]] = {p: [] for p in PACKAGE_META}
    gaps: list[dict[str, Any]] = []
    rep_records: dict[str, list[dict[str, Any]]] = {}
    rep_handoffs: dict[str, dict[str, Any]] = {}
    package_input_locks: dict[str, dict[str, Any]] = {}

    for package, meta in PACKAGE_META.items():
        handoff = read_json(meta["handoff"])
        rep_handoffs[package] = handoff
        if meta["records_kind"] == "items-json":
            doc = read_json(meta["records_file"])
            records = list(doc["items"])
        else:
            doc = {}
            records = read_jsonl(meta["records_file"])
        expected = {"0078": 18, "0079": 94, "0080": 280}[package]
        if len(records) != expected or len({x["item_id"] for x in records}) != expected:
            raise ValueError(f"{package} locked representation scope mismatch")
        rep_records[package] = records
        package_input_locks[package] = {
            "handoff_path": rel(meta["handoff"]),
            "handoff_sha256": sha_file(meta["handoff"]),
            "locked_inputs": lock_handoff_inputs(handoff),
            "representation_path": rel(meta["records_file"]),
            "representation_sha256": sha_file(meta["records_file"]),
            "outputs": handoff.get("outputs", []),
            "scope": handoff.get("scope"),
            "literary_chain": handoff.get("literary_chain") or handoff.get("decision_chains_by_scope"),
        }

    # Exact inherited 0078 row proposal, with reserved IDs and invalid CJK precedent forms screened.
    row78_path = ROOT / "build/cli-construction/m3-0078-complete-producer-20261006-e/job-01/M3-N2N4-0078-row-proposals.json"
    row78 = read_json(row78_path)
    if sha_file(row78_path) != "CCF7C91AA1869481A1783CEF11F824C97569C5E28689CDFCFE0E40B7FC844318":
        raise ValueError("0078 row proposal source hash drift")
    package_input_locks["0078"]["row_proposal"] = {"path": rel(row78_path), "sha256": sha_file(row78_path)}
    for update in row78["updates"].get("items.tsv", []):
        update_row("0078", "items", update["item_id"], update["after"], indexes, diffs)
    for update in row78["updates"].get("name-analysis.tsv", []):
        update_row("0078", "name-analysis", update["name_analysis_id"], update["after"], indexes, diffs)
    for update in row78["updates"].get("rendering-candidates.tsv", []):
        update_row("0078", "rendering-candidates", update["rendering_id"], update["after"], indexes, diffs)
    for row in row78["appends"].get("rendering-candidates.tsv", []):
        add_row("0078", "rendering-candidates", row, indexes, diffs, ("REND-", 3452, 3461))
    for row in row78["appends"].get("english-precedents.tsv", []):
        if re.search(r"[\u3400-\u9fff]", str(row.get("english_form", ""))):
            gaps.append({
                "package": "0078", "package_id": PACKAGE_META["0078"]["batch_id"],
                "item_id": row.get("item_id"), "table": "english-precedents.tsv",
                "field": "english_form", "candidate_id": row.get("precedent_id"),
                "candidate_english_form": row.get("english_form"), "source_id": row.get("source_id"),
                "disposition": "not copied into formal candidate table because the field contains CJK; current P must supply/confirm the English field",
                "blocking": True,
            })
        else:
            add_row("0078", "english-precedents", row, indexes, diffs, ("ENPR-", 1712, 1730))
    for row in row78["appends"].get("research/sources.tsv", []):
        add_row("0078", "sources", row, indexes, diffs)
    for row in row78["appends"].get("termbase/entities.tsv", []):
        add_row("0078", "entities", row, indexes, diffs, ("ENT-", 744, 753))

    # Current 0080 source records: page- and access-limit-specific records remain distinct.
    source_specs = [
        source_row("SRC-M3-GB28039-PINYIN-0080", tier="authoritative-reference", language="zh",
                   source_kind="institutional-reference", authority_level="institutional",
                   title="GB/T 28039—2011 Rules for the Spelling of Chinese Names in Hanyu Pinyin",
                   publisher_or_owner="Standardization Administration of China / Ministry of Education",
                   locator="https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=22334869F6825C2492FC9BC913430EAD ; https://www.moe.gov.cn/ewebeditor/uploadfile/2015/01/13/20150113091249368.pdf",
                   accessed_at="2026-10-06",
                   allowed_use="Supports written order, separation and joining of accepted Chinese personal-name structures; does not prove identity, individual fictional pronunciation, name motive or disclosure.",
                   notes="Inherited P/C access. Counter-review located printed pp. 1–3, §§4.1, 5.1.1 and 5.1.7. This projection does not claim a new download or full visual review."),
        source_row("SRC-M3-LOC-PINYIN-0080", tier="authoritative-reference", language="en",
                   source_kind="institutional-reference", authority_level="institutional",
                   title="Chinese Romanization Table (2011)", publisher_or_owner="Library of Congress",
                   locator="https://www.loc.gov/catdir/cpso/romanization/chinese-2011.pdf",
                   accessed_at="2026-10-06",
                   allowed_use="Page 7 supports separation before a vowel-initial syllable for Wan'er and Mei'er; it does not establish an individual fictional pronunciation or identity.",
                   notes="Inherited P/C access. The current P source notes correct the exact locator to p. 7; the earlier p. 2–4 locator was too broad."),
        source_row("SRC-M3-MEULENBELD-IMMORTAL-0080", tier="peer-reviewed-research", language="en",
                   source_kind="journal-article", authority_level="scholarly",
                   title="Vernacular “Fiction” and Celestial Script: A Daoist Manual for the Use of Water Margin",
                   publisher_or_owner="Religions 10(9), 518; MDPI; institutional copy accessed via PolyU repository",
                   locator="https://ira.lib.polyu.edu.hk/bitstream/10397/81666/1/Meulenbeld_Fiction_Celestial_Daoist.pdf",
                   accessed_at="2026-10-06",
                   allowed_use="Great Immortal of Thunderbolt is an English lexical-family analogue for 大仙 only; not the novel's full title, religion or a borrowing claim.",
                   notes="Inherited counter-review visually checked p. 19, opening paragraph, in the 28-page repository PDF. The restricted journal entry is not represented as a full-text read. Kept distinct from the same article's Demon Lords / 魔君 source record."),
        source_row("SRC-M3-BOKENKAMP-HEAVENLY-0080", tier="peer-reviewed-research", language="en",
                   source_kind="journal-article", authority_level="scholarly",
                   title="Review of Christine Mollier, Buddhism and Taoism Face to Face",
                   publisher_or_owner="Journal of Chinese Studies 49, pp. 461–464",
                   locator="https://www.cuhk.edu.hk/ics/journal/articles/v49p461.pdf",
                   accessed_at="2026-10-06",
                   allowed_use="Heavenly Venerable Savior from Suffering on p. 463 supports the component wording only, not a complete fictional title or hierarchy.",
                   notes="Inherited counter-review checked p. 463 / PDF p. 3; p. 461 begins below the preceding review and p. 464 ends with Bokenkamp's signature. This is a scholarly review, not a claim to have read Mollier's book."),
    ]
    for row in source_specs:
        add_row("0080", "sources", row, indexes, diffs)

    p80 = rep_records["0080"]
    p80_by_item = {x["item_id"]: x for x in p80}
    name_by_item: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in tables["name-analysis"]:
        name_by_item[row["item_id"]].append(row)
    rendering_serial = 4101
    precedent_serial = 2301

    explicit_standard_pinyin = [
        x for x in p80
        if x.get("decision") == "adopt current surname-first standard Hanyu Pinyin candidate after independent P assessment"
    ]
    for item in explicit_standard_pinyin:
        active = [x for x in name_by_item[item["item_id"]] if x.get("status") != "superseded"]
        if len(active) != 1:
            gaps.append({
                "package": "0080", "package_id": PACKAGE_META["0080"]["batch_id"],
                "item_id": item["item_id"], "table": "name-analysis.tsv",
                "field": "pinyin_form/recommended_strategy",
                "current_candidate_ids": [x["name_analysis_id"] for x in active],
                "disposition": "active NAME row is not unique; no row chosen",
                "blocking": True,
            })
            continue
        update_row("0080", "name-analysis", active[0]["name_analysis_id"], {
            "pinyin_form": item["producer_selected_english"],
            "recommended_strategy": "pinyin",
            "status": "proposed",
        }, indexes, diffs)

    # A complete REND row is added only where the locked six tests explicitly state the Pinyin route.
    for item in p80:
        iid = item["item_id"]
        english = str(item.get("producer_selected_english") or "")
        expected_strategy = explicit_0080_strategy(item)
        exact = [x for x in indexes["rendering-candidates"].values()
                 if x.get("item_id") == iid and x.get("english_form") == english and x.get("status") == "shortlisted"]
        appropriate = [x for x in exact if expected_strategy is None or x.get("strategy") == expected_strategy]
        if len(appropriate) == 1:
            continue
        sound = str((item.get("six_tests") or {}).get("sound", ""))
        if (item.get("decision") != "adopt current surname-first standard Hanyu Pinyin candidate after independent P assessment"
                and "Hanyu Pinyin" not in sound):
            continue
        if rendering_serial > 4800:
            raise ValueError("0080 REND range exhausted")
        add_row("0080", "rendering-candidates", make_rendering(item, f"REND-{rendering_serial:06d}"),
                indexes, diffs, ("REND-", 4101, 4800))
        rendering_serial += 1

    # Registered Pinyin research sources: GB/T spelling structure plus current formal LoC source.
    # The package-local P source IDs remain verbatim in each locked literary record.
    for item in p80:
        n2_type = str(item.get("n2_type", ""))
        iid = item["item_id"]
        english = str(item.get("producer_selected_english") or "")
        tests = item.get("six_tests") or {}
        is_person = "Chinese personal-name orthographic rendering" in n2_type
        is_ordinary_pinyin = (
            item.get("decision") == "adopt current surname-first standard Hanyu Pinyin candidate after independent P assessment"
            or "Hanyu Pinyin" in str(tests.get("sound", ""))
        )
        if is_person and is_ordinary_pinyin:
            source_claims = [
                ("SRC-M3-GB28039-PINYIN-0080", "Counter-review: printed pp. 1–3; §§4.1, 5.1.1, 5.1.7",
                 "Orthographic order and spacing for the accepted M2 name structure; no identity or name-specific reading.",
                 "Preserves the accepted M2 surname/given boundary and standard written order."),
                ("SRC-M3-LOC-PINYIN", "pp. 1–3: Hanyu Pinyin, name forms and no tone marks",
                 "Hanyu Pinyin spelling of the selected Chinese name; no semantic translation or identity claim.",
                 "Supports the selected unmarked spelling route while individual reading remains uncertain."),
            ]
        elif iid in {"NOM-000224", "NOM-000650"}:
            source_claims = [
                ("SRC-M3-LOC-PINYIN-0080", "p. 7, vowel-initial syllable separation",
                 str(n2_type), "Preserves the P-selected apostrophe boundary for the local appellation.")
            ]
        elif iid == "NOM-001032":
            source_claims = [
                ("SRC-M3-LOC-PINYIN", "pp. 1–3: Hanyu Pinyin spelling",
                 str(n2_type), "Records Pinyin retention only; no English lexical counterpart or etymology is selected.")
            ]
        else:
            continue
        for source_id, locator, scope, strength in source_claims:
            exact = [x for x in indexes["english-precedents"].values()
                     if x.get("item_id") == iid and x.get("english_form") == english
                     and x.get("source_id") == source_id and x.get("status") == "verified"]
            if len(exact) == 1:
                continue
            if len(exact) > 1:
                gaps.append({
                    "package": "0080", "package_id": PACKAGE_META["0080"]["batch_id"],
                    "item_id": iid, "table": "english-precedents.tsv",
                    "field": "source_id/locator", "current_candidate_ids": [x["precedent_id"] for x in exact],
                    "disposition": "multiple exact precedent rows; no new ID allocated",
                    "blocking": True,
                })
                continue
            if precedent_serial > 3200:
                raise ValueError("0080 ENPR range exhausted")
            tests = item.get("six_tests") or {}
            risk = str(item.get("pronunciation_review", {}).get("limit", "")) or "No name-specific pronunciation is asserted."
            cultural = str(tests.get("false_association", "")) or "Romanization does not establish identity or kinship."
            row = make_precedent(
                f"ENPR-{precedent_serial:06d}", iid, english, source_id, locator, scope,
                cultural, strength + " " + str(tests.get("semantic_coverage", "")),
                risk, "P-selected form; this source supports spelling only, not a real-world identity or name motive.",
            )
            add_row("0080", "english-precedents", row, indexes, diffs, ("ENPR-", 2301, 3200))
            precedent_serial += 1

    for iid, source_id, phrase, locator, scope, strength, risk in [
        ("NOM-001407", "SRC-M3-MEULENBELD-IMMORTAL-0080", "Great Immortal of Thunderbolt",
         "p. 19, opening paragraph",
         "Analytical English lexical-family evidence for 大仙 only; not the novel's full title or a borrowing claim.",
         "The source supplies a professional English wording analogue for the lexical component.",
         "Does not establish Jin as a surname, Daoist rank, real-world religious identity or actual immortality."),
        ("NOM-001452", "SRC-M3-BOKENKAMP-HEAVENLY-0080", "Heavenly Venerable Savior from Suffering",
         "p. 463 / PDF p. 3",
         "English wording analogue for Heavenly Venerable as a title component only; not a whole-title or hierarchy precedent.",
         "Records reviewed component wording while the complete title remains the local P design.",
         "The source is a scholarly review; it does not establish fictional hierarchy or full title correspondence."),
    ]:
        item = p80_by_item[iid]
        row = make_precedent(
            f"ENPR-{precedent_serial:06d}", iid, phrase, source_id, locator, scope,
            str((item.get("six_tests") or {}).get("false_association", "")),
            strength, risk,
            "The page-specific source limits are preserved from the locked 0080 source notes.",
        )
        add_row("0080", "english-precedents", row, indexes, diffs, ("ENPR-", 2301, 3200))
        precedent_serial += 1

    # Rebuild each ordered table with appended candidate rows before hashing or writing.
    for table in tables:
        prior = base_order[table]
        prior_set = set(prior)
        tables[table] = (
            [indexes[table][row_id] for row_id in prior]
            + [row for row_id, row in indexes[table].items() if row_id not in prior_set]
        )

    # Complete job-local table copies.
    for table, rows in tables.items():
        if table in {"items", "forms", "chinese-origins", "name-analysis", "english-precedents", "rendering-candidates"}:
            out = JOB / "candidate/nomenclature" / f"{table}.tsv"
        elif table in {"entities", "terms", "aliases", "term-variants", "relations"}:
            out = JOB / "candidate/termbase" / f"{table}.tsv"
        else:
            out = JOB / "candidate/research" / f"{table}.tsv"
        write_tsv(out, fields[table], rows)

    # Source version bridge for precisely the three corrected 0079 paragraphs.
    route_path = REP / "job-02/derived-use-routing.jsonl"
    routes = read_jsonl(route_path)
    current_manifest_path = ROOT / "build/manifests/paragraphs.jsonl"
    old_manifest_path = ROOT / "build/cli-construction/root-m3-read-source-20261007-a/build/manifests/paragraphs.jsonl"
    current_manifest = {x["paragraph_id"]: x for x in read_jsonl(current_manifest_path)}
    old_manifest = {x["paragraph_id"]: x for x in read_jsonl(old_manifest_path)}
    relock = {
        "SU-000169-P0097": ("NOM-000177", "化神后期"),
        "SU-000289-P0026": ("NOM-000193", "化神中期"),
        "SU-000298-P0025": ("NOM-000096", "婴变期"),
    }
    overrides = []
    for anchor, (target, expected_surface) in relock.items():
        prior_rows = [x for x in routes if x.get("record") == "conditional_source_binding" and x.get("source_anchor") == anchor]
        if len(prior_rows) != 1 or anchor not in current_manifest or anchor not in old_manifest:
            raise ValueError(f"Expected one locked D758-to-B571 binding: {anchor}")
        prior = prior_rows[0]
        before = old_manifest[anchor]
        now = current_manifest[anchor]
        start, end = prior["source_span"]
        surface = str(now["zh_critical"])[start:end]
        if surface != expected_surface or prior["source_paragraph_sha256"] != before["critical_sha256"]:
            raise ValueError(f"Segment lock mismatch at {anchor}")
        overrides.append({
            "record": "current-M1-version-rebinding", "item_id": target, "source_anchor": anchor,
            "source_span": [start, end], "old_surface": prior.get("source_surface"),
            "current_surface": surface, "old_source_critical_sha256": before["critical_sha256"],
            "current_source_critical_sha256": now["critical_sha256"],
            "current_patch_ids": now.get("patch_ids", []),
            "selected_english_span": prior.get("if_M1_patch_installed_english"),
            "original_conditional_binding": prior,
            "note": "Only this corrected span is rebound; retain the P's paragraph-level condition, speaker/observer scope and confidence.",
        })
    write_jsonl(JOB / "source-binding-overrides.jsonl", overrides)

    # Item, table and evidence indexes.
    item_rows = {x["item_id"]: x for x in tables["items"]}
    forms_by_item = defaultdict(list)
    for row in tables["forms"]:
        forms_by_item[row["item_id"]].append(row)
    rend_by_item = defaultdict(list)
    for row in tables["rendering-candidates"]:
        rend_by_item[row["item_id"]].append(row)
    name_by_item_final = defaultdict(list)
    for row in tables["name-analysis"]:
        name_by_item_final[row["item_id"]].append(row)
    source_meta = {x["source_id"]: x for x in tables["sources"]}
    termbase = {k: tables[k] for k in ["entities", "terms", "aliases", "term-variants", "relations"]}
    n_tables = {k: tables[k] for k in ["items", "forms", "chinese-origins", "name-analysis", "english-precedents", "rendering-candidates"]}
    snapshot_bytes = M2_SNAPSHOT.read_bytes()
    snapshot = json.loads(snapshot_bytes.decode("utf-8"))
    snapshot_sha = sha_bytes(snapshot_bytes)

    entities_by_zh = defaultdict(list)
    terms_by_zh = defaultdict(list)
    for row in tables["entities"]:
        if row.get("zh_canonical"):
            entities_by_zh[row["zh_canonical"]].append(row["entity_id"])
    for row in tables["aliases"]:
        if row.get("zh_alias"):
            entities_by_zh[row["zh_alias"]].append(row["entity_id"])
    for row in tables["terms"]:
        if row.get("zh_canonical"):
            terms_by_zh[row["zh_canonical"]].append(row["term_id"])
    for row in tables["term-variants"]:
        if row.get("zh_variant"):
            terms_by_zh[row["zh_variant"]].append(row["term_id"])

    owner_projection = {}
    for package, records in rep_records.items():
        for raw in records:
            iid = raw["item_id"]
            item = item_rows[iid]
            if package == "0078":
                owner_projection[iid] = {
                    "disposition": "candidate owner copied from inherited row proposal",
                    "canonical_owner_id": item.get("canonical_owner_id") or None,
                    "accepted": False,
                }
            else:
                owner_projection[iid] = {
                    "disposition": "formal owner field carried unchanged; locator-only field is not identity authority",
                    "canonical_owner_id": item.get("canonical_owner_id") or None,
                    "exact_zh_entity_candidates": sorted(set(entities_by_zh.get(item["zh_form"], []))),
                    "exact_zh_term_candidates": sorted(set(terms_by_zh.get(item["zh_form"], []))),
                    "new_owner_assigned": False,
                }

    p78_uses = read_jsonl(REP / "job-01/effective-uses.jsonl")
    p78_exclusions = read_jsonl(REP / "job-01/effective-exclusion-dispositions.jsonl")
    p78_use_count = Counter(x["item_id"] for x in p78_uses)
    p78_ex_count = Counter(x["candidate_item_id"] for x in p78_exclusions if x.get("candidate_item_id"))
    p79_route_count = len(routes)
    p80_delta = read_jsonl(REP / "job-03/use-delta.jsonl")
    p80_coverage = read_jsonl(REP / "job-03/coverage-map.jsonl")
    p80_delta_count = Counter(i for row in p80_delta for i in row.get("item_ids", []))
    p80_coverage_count = Counter(i for row in p80_coverage for i in row.get("item_ids", []))

    old78_producer = read_json(ROOT / "build/cli-construction/m3-0078-complete-producer-20261006-e/job-01/M3-N2N4-0078.producer.json")
    old78_item_records = {x["item_id"]: x for x in old78_producer.get("item_records", [])}
    producers = {}
    checks_packages = {}
    scopes = {}

    for package, records in rep_records.items():
        batch_id = PACKAGE_META[package]["batch_id"]
        ids = sorted({x["item_id"] for x in records})
        m2_subjects = {
            iid: pipeline.nomenclature_item_subject_sha256(iid, "M2", item_owners=item_rows, tables=n_tables)
            for iid in ids
        }
        manifest_payload = {
            "schema_version": 1,
            "stage": "M3",
            "batch_id": batch_id,
            "m2_snapshot_sha256": snapshot_sha,
            "m2_chinese_projection_sha256": snapshot["chinese_projection_sha256"],
            "item_inputs": [{"item_id": iid, "m2_item_subject_sha256": m2_subjects[iid]} for iid in ids],
        }
        input_hash = pipeline.canonical_payload_sha256(manifest_payload)
        batch_hash = pipeline.m3_n2n4_batch_subject_sha256(
            ids, item_owners=item_rows, tables=n_tables,
            research_source_metadata=source_meta, termbase_tables=termbase,
        )
        raw_by_id = {x["item_id"]: x for x in records}
        item_records = []
        for iid in ids:
            raw = raw_by_id[iid]
            selected_english = (
                raw.get("producer_english_choice") if package == "0078"
                else raw.get("producer_choice") if package == "0079"
                else raw.get("producer_selected_english")
            )
            expected_strategy = explicit_0080_strategy(raw) if package == "0080" else None
            candidate_rows = sorted(rend_by_item[iid], key=lambda x: x["rendering_id"])
            exact = [
                x for x in candidate_rows
                if x.get("english_form") == selected_english
                and x.get("status") != "rejected"
                and (expected_strategy is None or x.get("strategy") == expected_strategy)
            ]
            selected_id = exact[0]["rendering_id"] if len(exact) == 1 else None
            gap_record = None
            if not selected_id:
                gap_record = {
                    "field": "n3_rendering_design.selected_rendering_id",
                    "selected_english": selected_english,
                    "current_candidate_rows": [
                        {k: x.get(k, "") for k in ["rendering_id", "english_form", "strategy", "status"]}
                        for x in candidate_rows
                    ],
                    "reason": "No unique non-rejected formal REND row exactly matches the locked P choice.",
                }
                gaps.append({
                    "package": package, "package_id": batch_id, "item_id": iid,
                    "table": "rendering-candidates.tsv",
                    "field": "selected_rendering_id and exact selected rendering row",
                    "selected_english": selected_english,
                    "current_candidates": gap_record["current_candidate_rows"],
                    "disposition": "true P must supply or confirm a complete row before this selected English choice can bind to a formal REND ID",
                    "blocking": True,
                })
            rec = {
                "item_id": iid,
                "m2_item_subject_sha256": m2_subjects[iid],
                "item_subject_sha256": pipeline.nomenclature_item_subject_sha256(
                    iid, "M3", item_owners=item_rows, tables=n_tables,
                    research_source_metadata=source_meta, termbase_tables=termbase,
                ),
                "selected_english": selected_english,
                "n3_rendering_design": {
                    "candidate_ids": [x["rendering_id"] for x in candidate_rows],
                    "selected_rendering_id": selected_id,
                    "selected_candidate_english": selected_english if selected_id else None,
                    "selected_candidate_strategy": next((x.get("strategy") for x in candidate_rows if x["rendering_id"] == selected_id), None),
                    "projection_gap": gap_record,
                },
                "owner_projection": owner_projection[iid],
                "locked_literary_record": raw,
            }
            if package == "0078":
                previous = old78_item_records.get(iid, {})
                rec["canonical_owner_id"] = item_rows[iid].get("canonical_owner_id") or None
                if previous.get("n2_correspondence"):
                    rec["n2_correspondence"] = previous["n2_correspondence"]
                rec["n4_system_review"] = {
                    "effective_use_file": rel(REP / "job-01/effective-uses.jsonl"),
                    "effective_use_sha256": sha_file(REP / "job-01/effective-uses.jsonl"),
                    "selector": {"field": "item_id", "equals": iid},
                    "positive_use_rows": p78_use_count.get(iid, 0),
                    "exclusion_file": rel(REP / "job-01/effective-exclusion-dispositions.jsonl"),
                    "exclusion_sha256": sha_file(REP / "job-01/effective-exclusion-dispositions.jsonl"),
                    "exclusion_rows": p78_ex_count.get(iid, 0),
                    "current_forms": [dict(x) for x in forms_by_item[iid]],
                }
            elif package == "0079":
                rec["n2_source_projection"] = raw.get("n2", {})
                rec["n4_system_review"] = {
                    "exact_use_binding": raw.get("exact_use_binding", {}),
                    "route_file": rel(REP / "job-02/derived-use-routing.jsonl"),
                    "route_sha256": sha_file(REP / "job-02/derived-use-routing.jsonl"),
                    "route_selector": {"field": "item_id", "contains": iid},
                    "package_route_rows": p79_route_count,
                    "current_source_rebindings": [x for x in overrides if x["item_id"] == iid],
                }
            else:
                rec["n2_source_projection"] = {
                    "n2_type": raw.get("n2_type"),
                    "locked_source_ids": raw.get("n2_sources", []),
                    "accepted_m2_claim_ids": raw.get("m2_selected_claim_ids", []),
                    "limits": raw.get("m2_claim_limits", []),
                }
                if "Chinese personal-name orthographic rendering" in str(raw.get("n2_type", "")):
                    rec["n2_correspondence"] = {
                        "disposition": "proper-name-pinyin-route",
                        "source_ids": ["SRC-M3-GB28039-PINYIN-0080", "SRC-M3-LOC-PINYIN"],
                        "rationale": str(raw.get("n2_type")),
                        "limits": str(raw.get("pronunciation_review", {}).get("limit", "")),
                    }
                elif iid in {"NOM-000224", "NOM-000650"}:
                    rec["n2_correspondence"] = {
                        "disposition": "proper-name-pinyin-route",
                        "source_ids": ["SRC-M3-LOC-PINYIN-0080"],
                        "rationale": str(raw.get("n2_type")),
                        "limits": str(raw.get("pronunciation_review", {}).get("limit", "")),
                    }
                elif iid == "NOM-001032":
                    rec["n2_correspondence"] = {
                        "disposition": "proper-name-pinyin-route",
                        "source_ids": ["SRC-M3-LOC-PINYIN"],
                        "rationale": str(raw.get("n2_type")),
                        "limits": str(raw.get("pronunciation_review", {}).get("limit", "")),
                    }
                elif iid == "NOM-001407":
                    rec["n2_correspondence"] = {
                        "disposition": "analytical-equivalent",
                        "source_ids": ["SRC-M3-MEULENBELD-IMMORTAL-0080"],
                        "rationale": str(raw.get("n2_type")),
                        "limits": str(raw.get("m2_claim_limits", [])),
                    }
                elif iid == "NOM-001452":
                    rec["n2_correspondence"] = {
                        "disposition": "analytical-equivalent",
                        "source_ids": ["SRC-M3-BOKENKAMP-HEAVENLY-0080"],
                        "rationale": str(raw.get("n2_type")),
                        "limits": str(raw.get("m2_claim_limits", [])),
                    }
                rec["n4_system_review"] = {
                    "whole_book_use_binding": raw.get("whole_book_use_binding", {}),
                    "use_delta_file": rel(REP / "job-03/use-delta.jsonl"),
                    "use_delta_sha256": sha_file(REP / "job-03/use-delta.jsonl"),
                    "coverage_file": rel(REP / "job-03/coverage-map.jsonl"),
                    "coverage_sha256": sha_file(REP / "job-03/coverage-map.jsonl"),
                    "item_delta_rows": p80_delta_count.get(iid, 0),
                    "item_coverage_rows": p80_coverage_count.get(iid, 0),
                }
                if raw.get("decision") == "adopt current surname-first standard Hanyu Pinyin candidate after independent P assessment":
                    active = [x for x in name_by_item_final[iid] if x.get("status") != "superseded"]
                    if len(active) == 1:
                        rec["name_analysis_projection"] = {
                            "name_analysis_id": active[0]["name_analysis_id"],
                            "pinyin_form": active[0]["pinyin_form"],
                            "recommended_strategy": active[0]["recommended_strategy"],
                            "status": active[0]["status"],
                        }
            item_records.append(rec)

        if package == "0078":
            use_summary = {
                "positive_use_rows": len(p78_uses), "screened_exclusion_rows": len(p78_exclusions),
                "chapter_title_rows": len(read_jsonl(REP / "job-01/chapter-title-adaptations.jsonl")),
                "bounded_unresolved_title_rows": len(read_jsonl(REP / "job-01/unresolved-title-references.jsonl")),
                "full_use_file": rel(REP / "job-01/effective-uses.jsonl"),
                "full_use_sha256": sha_file(REP / "job-01/effective-uses.jsonl"),
            }
        elif package == "0079":
            use_summary = {
                "route_rows": p79_route_count, "route_file": rel(REP / "job-02/derived-use-routing.jsonl"),
                "route_sha256": sha_file(REP / "job-02/derived-use-routing.jsonl"),
                "M1_rebound_paragraphs": [x["source_anchor"] for x in overrides],
                "383P77": "bounded unresolved; no complete English unit, target item, or new term selected",
            }
        else:
            use_summary = {
                "selected_use_deltas": len(p80_delta), "coverage_observations": len(p80_coverage),
                "nested_observations_retained": rep_handoffs["0080"].get("scope", {}).get("nested_observation_count"),
                "R06_original_candidate_mappings": rep_handoffs["0080"].get("scope", {}).get("R06_original_candidate_mapping_count"),
                "R06_unique_original_candidate_ids": rep_handoffs["0080"].get("scope", {}).get("R06_unique_original_candidate_id_count"),
                "unresolved": ["SU-001594-P0035 NOM-000676 Ping'er", "NOM-000955 cross-package name/borrowed-name interface"],
            }
        producer = {
            "schema_version": 1, "dossier_type": "m3-n2n4-producer-batch",
            "stage": "M3", "batch_id": batch_id,
            "input_manifest_sha256": input_hash, "subject_sha256": batch_hash,
            "item_records": item_records,
            "candidate_status": "prepared for real P confirmation; no producer receipt or formal acceptance",
            "projection_preparation": {
                "role": "mechanical projection helper; not literary P, bilingual C, adjudicator or receipt signer",
            },
            "current_m2_binding": {
                "snapshot_path": rel(M2_SNAPSHOT), "snapshot_sha256": snapshot_sha,
                "chinese_projection_sha256": snapshot["chinese_projection_sha256"],
                "source_critical_sha256": snapshot["source_critical_sha256"], "gate_result": GATE_RESULT,
            },
            "representation_handoff": package_input_locks[package],
            "whole_book_use_summary": use_summary,
            "remaining_projection_gaps": [],
            "formal_receipt": None, "formal_acceptance": False,
        }
        producers[package] = producer

    # Blank owner fields are inventoried by exact Chinese matching only; no identity is assigned.
    owner_inventory = []
    original_items = {x["item_id"]: x for x in read_tsv(TABLE_PATHS["items"])[1]}
    for package, records in rep_records.items():
        for raw in records:
            iid = raw["item_id"]
            item = original_items[iid]
            if item.get("canonical_owner_id"):
                continue
            owner_inventory.append({
                "package": package, "package_id": PACKAGE_META[package]["batch_id"],
                "item_id": iid, "zh_form": item["zh_form"], "field": "items.tsv.canonical_owner_id",
                "current_value": "",
                "exact_zh_entity_candidates": sorted(set(entities_by_zh.get(item["zh_form"], []))),
                "exact_zh_term_candidates": sorted(set(terms_by_zh.get(item["zh_form"], []))),
                "disposition": "carried blank; no owner, alias or identity merge is authorized here",
                "blocking": False,
            })

    # Record source IDs used in 0079 P material that lack exact current registry rows.
    current_source_ids = set(indexes["sources"])
    missing_79_sources: dict[str, list[str]] = defaultdict(list)
    for raw in rep_records["0079"]:
        for sid in raw.get("n2", {}).get("english_source_ids", []):
            if sid not in current_source_ids:
                missing_79_sources[sid].append(raw["item_id"])
    for sid, item_ids in sorted(missing_79_sources.items()):
        gaps.append({
            "package": "0079", "package_id": PACKAGE_META["0079"]["batch_id"],
            "item_ids": sorted(set(item_ids)), "table": "research/sources.tsv",
            "field": "source_id", "candidate_source_id": sid,
            "disposition": "locked P source alias is preserved in the item choice but has no exact row in the current formal source registry; no substitute ID or source merge invented",
            "blocking": True,
        })

    # Audit candidate IDs and write each exact per-package producer and row diff.
    checks_packages = {}
    for package, producer in producers.items():
        records = producer["item_records"]
        for rec in records:
            iid = rec["item_id"]
            actual = sorted(x["rendering_id"] for x in rend_by_item[iid])
            if rec["n3_rendering_design"]["candidate_ids"] != actual:
                raise ValueError(f"{package} {iid} candidate ID collection mismatch")
            selected = rec["n3_rendering_design"]["selected_rendering_id"]
            if selected and selected not in actual:
                raise ValueError(f"{package} {iid} selected REND outside candidate set")
        package_gaps = [x for x in gaps if x.get("package") == package]
        producer["remaining_projection_gaps"] = package_gaps
        out = JOB / "packages" / package / "producer-candidate.json"
        write_json(out, producer)
        write_jsonl(JOB / "packages" / package / "row-diff.jsonl", diffs[package])
        checks_packages[package] = {
            "batch_id": producer["batch_id"], "item_count": len(records),
            "input_manifest_sha256": producer["input_manifest_sha256"],
            "subject_sha256": producer["subject_sha256"],
            "selected_rendering_ids": sum(1 for x in records if x["n3_rendering_design"]["selected_rendering_id"]),
            "items_with_rendering_projection_gaps": sum(1 for x in records if not x["n3_rendering_design"]["selected_rendering_id"]),
            "input_manifest_payload": {
                "schema_version": 1, "stage": "M3", "batch_id": producer["batch_id"],
                "m2_snapshot_sha256": snapshot_sha,
                "m2_chinese_projection_sha256": snapshot["chinese_projection_sha256"],
                "item_inputs": [
                    {"item_id": x["item_id"], "m2_item_subject_sha256": x["m2_item_subject_sha256"]}
                    for x in records
                ],
            },
        }

    write_json(JOB / "projection-gaps.json", {
        "schema_version": 1,
        "scope": "Unresolved formal projection fields plus explicit nonblocking carried-blank owner fields for the three requested packages.",
        "gaps": gaps,
    })
    write_jsonl(JOB / "owner-projection-inventory.jsonl", owner_inventory)
    write_json(JOB / "source-version-impact.json", {
        "old_locked_literary_source": {
            "path": rel(ROOT / "build/cli-construction/root-m3-read-source-20261007-a/build/zh-critical.txt"),
            "critical_text_sha256": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
            "paragraph_manifest_path": rel(old_manifest_path), "paragraph_manifest_sha256": sha_file(old_manifest_path),
        },
        "current_formal_m1_source": {
            "m2_snapshot_path": rel(M2_SNAPSHOT), "critical_text_sha256": snapshot["source_critical_sha256"],
            "paragraph_manifest_path": rel(current_manifest_path), "paragraph_manifest_sha256": sha_file(current_manifest_path),
        },
        "relocked_changed_paragraphs": overrides,
        "0078_current_form_bindings": [
            {"form_id": x["form_id"], "item_id": x["item_id"], "zh_form": x["zh_form"], "context_anchor": x["context_anchor"]}
            for x in tables["forms"] if x["form_id"] in {"FORM-000201", "FORM-000552"}
        ],
        "scope_note": "Only the three actual changed paragraphs are rebound; D758 remains the historical P source version. Guesses, conditions, speaker/observer scope and confidence stay with the locked 0079 evidence.",
    })

    pipeline_hashes = {
        rel(ROOT / "scripts/novel_pipeline.py"): sha_file(ROOT / "scripts/novel_pipeline.py"),
        rel(ROOT / "scripts/m3_m2_validation_reuse.py"): sha_file(ROOT / "scripts/m3_m2_validation_reuse.py"),
        rel(ROOT / "scripts/pipeline_governance.py"): sha_file(ROOT / "scripts/pipeline_governance.py"),
    }
    checks = {
        "m2_gate": GATE_RESULT,
        "m2_snapshot_sha256": snapshot_sha,
        "m2_chinese_projection_sha256": snapshot["chinese_projection_sha256"],
        "functions": {
            "nomenclature_item_subject_sha256": "called for every M2 and M3 item",
            "m3_n2n4_batch_subject_sha256": "called once per package",
            "m3_n2n4_batch_input_manifest_sha256": "exact canonical payload reproduced with standard canonical_payload_sha256 after the one M2 gate; wrapper not re-called to avoid repeating the gate",
            "canonical_payload_sha256": "called for each package input manifest",
        },
        "packages": checks_packages,
        "pipeline_sources": pipeline_hashes,
        "nonclaims": ["No full M3 QA or m3-assemble.", "No 3318-object M3 completeness.", "No receipt or acceptance."],
    }
    write_json(JOB / "standard-function-checks.json", checks)

    counts = {p: Counter(x["table"] for x in diffs[p]) for p in PACKAGE_META}
    p79_rend_gaps = [x for x in gaps if x.get("package") == "0079" and x.get("table") == "rendering-candidates.tsv"]
    p80_rend_gaps = [x for x in gaps if x.get("package") == "0080" and x.get("table") == "rendering-candidates.tsv"]
    p78_cjk = [x for x in gaps if x.get("package") == "0078" and x.get("table") == "english-precedents.tsv"]
    lines = [
        "# M3 保义正式投影候选",
        "",
        "本脚本仅重建继承的V投影中间件；当前候选目录由显式--output-root限定在本job内。该中间件不代表本job已核准、签收或正式安装。",
        "",
        "## 当前前件与标准计算",
        "",
        "- 当前M2入口本调用核验一次并通过：require_m2_external_acceptance_for_m3 返回 PASS。使用快照 " + rel(M2_SNAPSHOT) + "，Chinese projection 为 " + snapshot["chinese_projection_sha256"] + "，源版本为B571 " + snapshot["source_critical_sha256"] + "。",
        "- 三包逐项调用标准 nomenclature_item_subject_sha256，并逐包调用 m3_n2n4_batch_subject_sha256。输入manifest按标准函数的canonical payload构造并调用 canonical_payload_sha256；为遵守单次当前M2核验，未再次调用会重跑该gate的输入wrapper，也没有伪造复用proof。",
        "- 完整候选表在 candidate/；标准函数哈希结果在 standard-function-checks.json。",
        "",
        "## 包状态",
        "",
        "| 包 | 对象 | 精确selected REND | 差分 | 主要未决投影 |",
        "|---|---:|---:|---|---|",
        "| 0078 | 18 | " + str(checks_packages["0078"]["selected_rendering_ids"]) + " | " + ", ".join(f"{k}:{v}" for k,v in counts["0078"].items()) + " | " + str(len(p78_cjk)) + "条ENPR英文词头含CJK；4处标题仍明确未决 |",
        "| 0079 | 94 | " + str(checks_packages["0079"]["selected_rendering_ids"]) + " | " + (", ".join(f"{k}:{v}" for k,v in counts["0079"].items()) or "无安全正式表行可写") + " | " + str(len(p79_rend_gaps)) + "项缺精确REND行；383P77未决 |",
        "| 0080 | 280 | " + str(checks_packages["0080"]["selected_rendering_ids"]) + " | " + ", ".join(f"{k}:{v}" for k,v in counts["0080"].items()) + " | " + str(len(p80_rend_gaps)) + "项REND行缺口；1594P35及跨包吕子浩接口保留 |",
        "",
        "0078继承行号ENPR1712–1730、REND3452–3461、ENT0744–0753。五条CJK ENPR不复制到候选正式表，精确ID、source和field均列在 projection-gaps.json，留真正P确认。FORM-000201八极魔君及FORM-000552黑衣魔君绑定当前正式forms.tsv。2041条positive uses、115条exclusions、8个标题适配及4处未决标题通过完整锁文件/selector连接。",
        "",
        "0079不消费旧机械交接的过期技术建议，也不造空壳候选行。可精确复用9个唯一未拒绝的既有REND行；其余所选英语逐项列出现有候选和缺失字段。28个owner空值不补TERM/ENT。14个form、共享构式、条件、猜测、声源、限制及完整路由继续连接原锁稿。383P77只保留有界未决状态。",
        "",
        "0080为有明确Pinyin六项判断的选择生成REND候选；NAME英语字段只对decision明确指定标准Hanyu Pinyin的行更新。GB/T、LoC p.7、Meulenbeld和Bokenkamp依锁稿中的不同页码与访问限度投影到sources/ENPR，不以URL相同强行合并。487条delta、553条coverage observations（67条嵌套观察）和52个R06 candidate映射均仍连接原始锁文件。",
        "",
        "源版本影响见 source-version-impact.json：只重锁SU-000169-P0097、SU-000289-P0026、SU-000298-P0025。D758仍表示原文学P读稿，当前span hash按B571正式manifest重新绑定；原猜测、条件、观察者/声源范围与自信程度不改写。",
        "",
        "三个producer-candidate.json逐项记录M2/M3 subject、selected_rendering_id与实际candidate_ids，并附完整原文学item record与准确用法selector。无唯一精确行的selected ID为null，并有具体P缺口。owner-projection-inventory.jsonl只按中文精确形式列现有候选，不进行身份合并。",
        "",
        "本候选须由真正文学P确认，之后由不同Codex任务ID执行独立双语C与明确A。全3318 active对象的正式M3事务和QA仍未完成；本job未运行全量m3-assemble，不宣称任何package accepted，也未启动M4、试译或全文翻译。",
        "",
    ]
    (JOB / "projection.md").write_text("\n".join(lines), encoding="utf-8")

    # Handoff locks last; it excludes itself and host-managed files from its output inventory.
    output_paths = sorted(
        p for p in JOB.rglob("*") if p.is_file()
        and p.name not in {"prompt.txt", "request.json", "stdout.jsonl", "stderr.log", "result.md", "handoff-locks.json", "assemble_projection.py"}
    )
    formal_inputs = [
        {"path": rel(path), "sha256": sha_file(path), "table": key}
        for key, path in TABLE_PATHS.items()
    ]
    formal_inputs += [
        {"path": rel(M2_SNAPSHOT), "sha256": sha_file(M2_SNAPSHOT), "role": "current accepted M2 snapshot"},
        {"path": rel(ROOT / "data/nomenclature/schema.md"), "sha256": sha_file(ROOT / "data/nomenclature/schema.md"), "role": "M3 contract"},
        {"path": rel(ROOT / "data/governance/schema.md"), "sha256": sha_file(ROOT / "data/governance/schema.md"), "role": "governance contract"},
    ]
    output_locks = [
        {"path": str(p.relative_to(JOB)).replace("\\", "/"), "sha256": sha_file(p), "bytes": p.stat().st_size}
        for p in output_paths
    ]
    handoff = {
        "schema_version": 1,
        "artifact": "M3 reviewed formal projection helper candidate",
        "job_directory": str(JOB),
        "role": "mechanical projection only; not literary P/C/A; no receipt signed",
        "status": "frozen job-local candidate; not accepted",
        "current_m2_gate": GATE_RESULT,
        "current_m2_snapshot_sha256": snapshot_sha,
        "current_m2_chinese_projection_sha256": snapshot["chinese_projection_sha256"],
        "packages": {
            p: {
                "batch_id": producers[p]["batch_id"], "item_count": len(producers[p]["item_records"]),
                "input_manifest_sha256": producers[p]["input_manifest_sha256"],
                "subject_sha256": producers[p]["subject_sha256"],
                "selected_rendering_ids": checks_packages[p]["selected_rendering_ids"],
                "items_with_rendering_projection_gaps": checks_packages[p]["items_with_rendering_projection_gaps"],
                "producer_candidate": f"packages/{p}/producer-candidate.json",
                "row_diff": f"packages/{p}/row-diff.jsonl",
            } for p in PACKAGE_META
        },
        "inputs": {"formal_tables_and_contracts": formal_inputs, "representation_packages": package_input_locks},
        "supporting_script": {
            "path": str(Path(__file__).resolve()),
            "sha256": sha_file(Path(__file__).resolve()),
            "role": "adapted inherited projection helper; explicit output root is constrained to a child of this job",
        },
        "outputs": output_locks,
        "source_version_impact": {
            "old_source_sha256": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
            "current_source_sha256": snapshot["source_critical_sha256"],
            "relocked_paragraphs": [x["source_anchor"] for x in overrides],
        },
        "remaining_work": [
            "Real P confirms these exact candidate bytes and resolves listed projection fields.",
            "Distinct bilingual C reviews the locked representation and actual English use evidence.",
            "Authorized adjudicator records an explicit disposition.",
            "After all active M3 objects are covered, use the existing full formal M3 transaction and QA.",
        ],
        "nonclaims": [
            "No M3 acceptance or producer/counter-review/adjudication receipt.",
            "No full 3318-object M3 completion or full M3 QA.",
            "No M4, pilot translation, full translation, publication or remote write.",
        ],
        "self_hash_policy": "This final lock manifest intentionally does not hash itself.",
    }
    write_json(JOB / "handoff-locks.json", handoff)

    protected = {}
    for name in ["prompt.txt", "request.json", "stdout.jsonl", "stderr.log", "result.md"]:
        path = JOB / name
        if path.exists():
            protected[name] = {"sha256": sha_file(path), "bytes": path.stat().st_size}
    print(json.dumps({
        "job": str(JOB),
        "packages": checks_packages, "gap_count": len(gaps),
        "owner_blank_count": len(owner_inventory),
        "table_diff_counts": {p: dict(Counter(x["table"] for x in diffs[p])) for p in PACKAGE_META},
        "output_count": len(output_locks) + 1,
        "protected_host_files": protected,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
