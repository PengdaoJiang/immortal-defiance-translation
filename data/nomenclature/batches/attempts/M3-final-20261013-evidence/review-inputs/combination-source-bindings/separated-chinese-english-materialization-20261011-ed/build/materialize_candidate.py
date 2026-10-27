"""Build the job-local M3 English materialization from locked adjudications.

This is a projection tool only. It does not create editorial receipts, modify
official tables, or make linguistic choices.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.metadata
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[5]
JOB = Path(__file__).resolve().parent.parent
BASE = ROOT / "build/cli-construction/m3-current-adjudications-consolidation-20261011-dv/job-01/candidate-delivery-v7"
OUT = JOB / "build/candidate-delivery"
EXPECTED = {
    "delivery.md": "495EEA3FC78515C3DF6DC46C7F25F2A40F8949DBD6ED81831FC0AC13C4183395",
    "handoff-locks.json": "27DDCEE58CCDD93AC6FD94D23611F4D8132A7CEEB9467ACA0C1685403480AAE6",
    "input-locks.json": "4D9268B498C650E7D46BC47B833D3D913E1D9BCFCE51D9DDD2281F51B201FF34",
}
EXPECTED_REPRODUCER = "7637DED6CF7E805CFF6B0DA9147E4D5C02DFCD5217B4271871BAD8AB2DF29274"
SOURCE_CANDIDATE = ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate"
SOURCE_CANDIDATE_CRITICAL = SOURCE_CANDIDATE / "candidate-build/zh-critical.txt"
SOURCE_CANDIDATE_PARAGRAPHS = SOURCE_CANDIDATE / "candidate-build/manifests/paragraphs.jsonl"
SOURCE_CANDIDATE_SOURCE_UNITS = SOURCE_CANDIDATE / "candidate-build/manifests/source-units.jsonl"
SOURCE_CANDIDATE_PATCHES = SOURCE_CANDIDATE / "candidate-patches.json"
SOURCE_CANDIDATE_IMPACT = SOURCE_CANDIDATE / "source-version-impact.json"
SOURCE_CANDIDATE_HANDOFF = SOURCE_CANDIDATE / "handoff-locks.json"
SOURCE_CANDIDATE_HASH = "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
SOURCE_CANDIDATE_PARAGRAPHS_HASH = "EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204"
SOURCE_CANDIDATE_SOURCE_UNITS_HASH = "EA5035101542553EB03324434E023E7B57A21A11868B577740519E84A03FAB64"
SOURCE_CANDIDATE_PATCH_HASH = "EDEE72D5AE94D31E4DEF6242BD83AC677088E9AA59F22135D3B976ED4B653586"
SOURCE_IMPACT_HASH = "8F7FFEC531ABC119DB464E0E03C6EEBDC1B2207E6E3D0A7818C3BC3957D025EE"
SOURCE_CANDIDATE_HANDOFF_HASH = "18587319442054AEBC3B63510798B91E9FCA5E974217B28032966409533CBA5E"
P0080_PRECISE_DELTA = ROOT / "build/cli-construction/m3-0080-local-followup-producer-20261007-h/job-01/precise-delta.json"
P0080_PRECISE_DELTA_HASH = "2311701D6C7DC9EA81D188717ED618E74AD4113FDCCD1668B91FE4C74099A508"
DR_HANDOFF = ROOT / "build/cli-construction/m3-source-successor-independent-verification-20261011-dr/job-01/handoff-locks.json"
DR_HANDOFF_HASH = "07B87DAE34B649CB93DA3C6C5F46D01640B463DAE0844E531358941B7F2A20B8"
DX_P_HANDOFF_ID = "5FF94ECA5E82A8B088A805052BB66DBF5E3787BCEA83AD13DFCF608406518786"
THREAD_LOG = JOB / "stdout.jsonl"
SUPPLEMENTAL_LOCKS = {
    "data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md": "0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3",
    "data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-item-index.tsv": "C0FE404AF887B498C69B32543EEB2C51A53573EC4A3910496240C6EC5364C280",
    "data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final/adjudication.md": "D0E393B981C9055170A2B067CC25B08A75085812FBAEFF9AA97BAF2864C4D51A",
    "data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final/P-precise-payload.json": "3984CD902C360808D532F6B34F3AA9CB505654F3C6B0AB77F378677D3FE2EBF8",
    "data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final/P-actual-use-routes.jsonl": "FFF26BFEC56D490E3EEFA5B00FC8DEA6F65FBE6C6E6B3429D1F6FB19170E59AD",
    "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/adjudication.md": "1D628F8BD114426832066E40439756D0E3EDA4F3DE556D0C74C76AB5266C43DB",
    "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/P-precise-operations.json": "C1BEF5DC4EEC53052FCF22F9015134101CB574F5E29A505CD3F88528353C79AF",
    "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/P-affected-uses.jsonl": "F680509603A3E5AD4B796AFF9B004D46DAB875D45DC39DB741FDD2C808CCE2E7",
    "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final/adjudication.md": "BF13956D1CCA8383815EF58F208715303062473162ECAD573F12921CBFDC999E",
    "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final/P-DP-english-span-successor.json": "54E1B4E62FC1A999ABE19124B48D772FD7F655C46F98F88EA73801071B82E57D",
}

A_LAYER_BY_PACKAGE = {
    "persons": "M3-persons-20261007-complete",
    "species": "M3-species-20261007-complete",
    "organizations": "M3-organizations-20261007-complete",
    "artifacts": "M3-artifacts-20261007-complete",
    "other": "M3-other-20261007-complete",
    "abilities": "M3-abilities-20261007-complete",
    "culture": "M3-cultural-20261011-complete",
    "techniques": "M3-techniques-20261011-delegated-final",
    "titles": "M3-titles-20261011-delegated-final",
    "places": "M3-places-20261011-delegated-final",
    "allusions": "M3-allusions-20261011-delegated-final",
    "formations": "M3-formations-20261007-complete",
    "measures": "M3-measures-20261007-complete",
    "wanglin": "M3-wanglin-20261007-complete",
    "materials": "M3-materials-20261007-complete",
    "0078": "M3-N2N4-0078-20261007-representation",
    "0079": "M3-N2N4-0079-20261011-remaining",
    "0080": "M3-N2N4-0080-20261007-representation",
}

SUPPLEMENTAL_COPY_FILES = {
    "titles": [
        "adjudication.md", "adoption-index.json", "handoff-locks.json",
        "input-locks.json", "P-precise-payload.json", "P-actual-use-routes.jsonl",
        "P-handoff-locks.json", "P-local-use-bindings.json",
        "P-local-use-decisions.json", "C-handoff-locks.json", "C-review.md",
        "C-route-dispositions.tsv", "C-local-use-review.json", "C-delta-review.md",
        "C-delta-review.json", "C-use-review.md",
    ],
    "realms": [
        "adjudication.md", "disposition-index.json", "handoff-locks.json",
        "input-locks.json", "P-precise-operations.json", "P-affected-uses.jsonl",
        "P-handoff-locks.json", "C-handoff-locks.json", "C-counter-review.md",
        "C-decisions.json", "C-operation-review.md",
    ],
    "techniques": [
        "adjudication.md", "adoption-index.json", "handoff-locks.json",
        "input-locks.json", "P-DP-english-span-successor.json",
        "P-DP-handoff-locks.json", "C-DW-actual-use-review.tsv",
        "C-DW-handoff-locks.json", "C-DW-delta-review.md", "C-DW-review.md",
        "C-DW-usage-review.md",
    ],
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def verify_base() -> None:
    for name, digest in EXPECTED.items():
        actual = sha((BASE / name).read_bytes())
        if actual != digest:
            raise RuntimeError(f"locked DV v7 input changed: {name} {actual}")
    reproducer = BASE.parent / "reproduce_candidate.py"
    if sha(reproducer.read_bytes()) != EXPECTED_REPRODUCER:
        raise RuntimeError("locked DV v7 reproducer hash mismatch")
    locks = json.loads((BASE / "handoff-locks.json").read_text(encoding="utf-8-sig"))
    for output in locks["outputs"]:
        path = BASE / Path(output["path"])
        if sha(path.read_bytes()) != output["sha256"]:
            raise RuntimeError(f"locked DV v7 output changed: {output['path']}")
    for relative, digest in SUPPLEMENTAL_LOCKS.items():
        actual = sha((ROOT / relative).read_bytes())
        if actual != digest:
            raise RuntimeError(f"locked local adjudication input changed: {relative} {actual}")
    if sha(SOURCE_CANDIDATE_PATCHES.read_bytes()) != SOURCE_CANDIDATE_PATCH_HASH:
        raise RuntimeError("locked DO candidate patch ledger hash mismatch")
    if sha(SOURCE_CANDIDATE_CRITICAL.read_bytes()) != SOURCE_CANDIDATE_HASH:
        raise RuntimeError("locked DO candidate critical text hash mismatch")
    if sha(SOURCE_CANDIDATE_PARAGRAPHS.read_bytes()) != SOURCE_CANDIDATE_PARAGRAPHS_HASH:
        raise RuntimeError("locked DO candidate paragraph manifest hash mismatch")
    if sha(SOURCE_CANDIDATE_SOURCE_UNITS.read_bytes()) != SOURCE_CANDIDATE_SOURCE_UNITS_HASH:
        raise RuntimeError("locked DO candidate source-unit manifest hash mismatch")
    if sha(SOURCE_CANDIDATE_IMPACT.read_bytes()) != SOURCE_IMPACT_HASH:
        raise RuntimeError("locked DO source-impact map hash mismatch")
    if sha(SOURCE_CANDIDATE_HANDOFF.read_bytes()) != SOURCE_CANDIDATE_HANDOFF_HASH:
        raise RuntimeError("locked DO candidate handoff hash mismatch")
    if sha(DR_HANDOFF.read_bytes()) != DR_HANDOFF_HASH:
        raise RuntimeError("locked DR handoff-locks hash mismatch")
    if sha(P0080_PRECISE_DELTA.read_bytes()) != P0080_PRECISE_DELTA_HASH:
        raise RuntimeError("locked 0080 F01-F05 P delta hash mismatch")
    if OUT.exists():
        raise RuntimeError(f"refusing to overwrite existing candidate: {OUT}")


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def write_tsv(path: Path, header: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=header, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"invalid JSONL at {path}:{line_no}: {exc}") from exc
    return rows


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def copy_locked_base() -> None:
    shutil.copytree(BASE / "candidate", OUT / "candidate")


def table_cells(line: str) -> list[str]:
    value = line.strip()
    if not value.startswith("|"):
        return []
    return [cell.strip() for cell in value.strip("|").split("|")]


def markdown_lines(path: Path):
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        yield number, line


def main_clause(value: str) -> str:
    value = value.strip()
    value = re.sub(r"\s*(?:；|;|。|，|\|).*$", "", value)
    value = re.split(r"(?<=[.!?])\s*(?=[\u3400-\u9fff])", value, maxsplit=1)[0]
    value = re.sub(r"\s*[（(](?:P|D|T|UNI).*?$", "", value)
    value = re.sub(r"\*\*(.*?)\*\*", r"\1", value)
    value = re.sub(r"\*(.*?)\*", r"\1", value)
    value = re.sub(r"\s*[（(](?:P|D|T|UNI)(?:/[A-Z]+)*[）)]\s*$", "", value)
    return value.strip().strip("` ")


def culture_choice(value: str) -> str:
    """Extract only the first explicitly ordered English selection from a locked CU row."""
    value = value.strip()
    cells = table_cells(value)
    if cells:
        if re.fullmatch(r"NOM-\d{6}", cells[0]):
            candidate = cells[2] if len(cells) > 2 else ""
        elif re.match(r"NOM-\d{6}\s+", cells[0]):
            candidate = cells[1] if len(cells) > 1 else ""
        else:
            candidate = value
    else:
        candidate = re.sub(
            r"^\*\*NOM-\d{6}[^*]*\*\*\s*[:：]\s*", "", value
        )
    bold_values = [x.strip() for x in re.findall(r"\*\*(.+?)\*\*", candidate)]
    selected_bold = next(
        (
            x for x in bold_values
            if not re.search(r"NOM-\d{6}|[\u3400-\u9fff]", x)
        ),
        None,
    )
    if selected_bold:
        return selected_bold
    candidate = re.sub(r"\*\*(.*?)\*\*", r"\1", candidate)
    return re.sub(r"\s*(?:；|;|。|，|\|).*$", "", candidate).strip().strip("` ")


def record_selection(
    found: dict[str, dict[str, str]], item_id: str, english: str,
    source: Path, line: int | str, package: str, *, replace: bool = False,
) -> None:
    item_id = item_id.strip()
    english = str(english or "").strip()
    if not re.fullmatch(r"NOM-\d{6}", item_id) or not english:
        return
    record = {
        "item_id": item_id,
        "english_main": english,
        "package": package,
        "source_path": rel(source),
        "source_line": str(line),
        "source_sha256": sha(source.read_bytes()),
        "source_locator": f"{rel(source)}:{line}",
    }
    old = found.get(item_id)
    if old and old["english_main"] != english and not replace:
        raise RuntimeError(
            f"conflicting locked main forms for {item_id}: "
            f"{old['english_main']!r} vs {english!r} ({record['source_locator']})"
        )
    if not old or replace:
        found[item_id] = record


def overlay_selection(
    found: dict[str, dict[str, str]], item_id: str, english: str,
    source: Path, locator: str, expected_package: str,
) -> None:
    row = found.get(item_id)
    if row is None or row["package"] != expected_package:
        raise RuntimeError(f"local adjudication overlay lacks expected base item: {item_id}")
    row.update({
        "english_main": english,
        "source_path": rel(source),
        "source_line": locator,
        "source_sha256": sha(source.read_bytes()),
        "source_locator": f"{rel(source)}:{locator}",
    })


def parse_table_choices(
    found: dict[str, dict[str, str]], path: Path, package: str,
    *, first_cell: bool = True, selected_column: int = 1,
    expression: str = r"(NOM-\d{6})",
    selection_pattern: str | None = None,
    replace: bool = False,
) -> None:
    for number, line in markdown_lines(path):
        cells = table_cells(line)
        if len(cells) <= selected_column:
            continue
        match = re.search(expression, cells[0] if first_cell else line)
        if not match:
            continue
        item_id = match.group(1)
        candidate = cells[selected_column]
        if selection_pattern:
            choice = re.search(selection_pattern, candidate)
            if not choice:
                continue
            english = choice.group(1).strip()
        else:
            bold = re.search(r"\*\*(.+?)\*\*", candidate)
            english = bold.group(1).strip() if bold else main_clause(candidate)
        record_selection(found, item_id, english, path, number, package, replace=replace)


def parse_selection_sources() -> dict[str, dict[str, str]]:
    found: dict[str, dict[str, str]] = {}
    attempts = ROOT / "data/nomenclature/batches/attempts"

    # Persons: current adjudication replaces only the inherited rows it names.
    person_dir = attempts / "M3-persons-20261007-complete"
    parse_table_choices(found, person_dir / "inherited-decisions.md", "persons")
    parse_table_choices(found, person_dir / "current-decisions.md", "persons", replace=True)

    # Species decisions are the exact selected forms; the later local A is a
    # narrow overlay and is retained separately below.
    species_dir = attempts / "M3-species-20261007-complete"
    parse_table_choices(found, species_dir / "decisions-inherited.md", "species")

    # Organizations have an item-level reviewed locator in the frozen A chain.
    org_path = attempts / "M3-organizations-20261007-complete/item-opinions.tsv"
    _, org_rows = read_tsv(org_path)
    for line, row in enumerate(org_rows, 2):
        value = row["reviewed_P_selection"]
        match = re.search(r"→\s*(.+)$", value)
        if not match:
            match = re.search(r"／\s*(.+)$", value)
        if match:
            english = re.split(r"[；〔]", match.group(1), maxsplit=1)[0].strip()
            record_selection(found, row["item_id"], english, org_path, line, "organizations")

    # Artifacts: two frozen P generations form the exact 316-item effective set.
    artifact_paths = [
        ROOT / "build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03/artifact-naming.md",
        ROOT / "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03/artifact-naming.md",
    ]
    for source_no, path in enumerate(artifact_paths):
        for number, line in markdown_lines(path):
            if source_no == 0 and line.lstrip().startswith("###"):
                match = re.search(r"(NOM-\d{6}).*?→\s*(.+)$", line)
                if match:
                    record_selection(found, match.group(1), main_clause(match.group(2)), path, number, "artifacts", replace=True)
                continue
            if not line.lstrip().startswith("|"):
                continue
            cells = table_cells(line)
            if not cells:
                continue
            if source_no == 0:
                match = re.search(r"(NOM-\d{6}).*?[—–-]\s*\*\*(.+?)\*\*", cells[0])
                if match:
                    record_selection(found, match.group(1), match.group(2), path, number, "artifacts", replace=True)
            else:
                # AY uses the six-digit NOM suffix in the producer table.
                match = re.search(r"(NOM-\d{6}).*?[—–-]\s*\*\*(.+?)\*\*", cells[0])
                if match:
                    record_selection(found, match.group(1), match.group(2), path, number, "artifacts", replace=True)
                    continue
                match = re.match(r"(\d{1,6})\s+.+?[—–-]\s*\*\*(.+?)\*\*", cells[0])
                if match:
                    suffix = match.group(1).zfill(6)
                    record_selection(found, f"NOM-{suffix}", match.group(2), path, number, "artifacts", replace=True)

    # Other nomenclature items use the locked BP item table.
    other_path = ROOT / "build/cli-construction/m3-final-natural-producers-20261007-bp/job-02/literary.md"
    parse_table_choices(found, other_path, "other")

    # Ability choices are reproduced from the exact item-by-item C locator in
    # the package A, whose text points to the locked effective P row.
    ability_path = attempts / "M3-abilities-20261007-complete/counter-item-review.md"
    parse_table_choices(found, ability_path, "abilities", selected_column=2)

    # The current A adopts the six-document CU/BL/BZ composition. Its exact
    # current index has 206 item rows; the older 57-row CU excerpt is not used.
    culture_path = attempts / "M3-cultural-20261011-complete/P-CU-item-index.tsv"
    _, culture_rows = read_tsv(culture_path)
    for line, row in enumerate(culture_rows, 2):
        english = culture_choice(row["choice_text"])
        record_selection(found, row["item_id"], english, culture_path, line,
                         "culture", replace=True)

    # Techniques: the adjudicated dispositions bind each exact effective row.
    technique_path = attempts / "M3-techniques-20261011-delegated-final/dispositions.tsv"
    _, technique_rows = read_tsv(technique_path)
    for line, row in enumerate(technique_rows, 2):
        if row["kind"] == "item" and row["english_effective"].strip():
            record_selection(found, row["key"], row["english_effective"], technique_path, line, "techniques")

    # Titles: use the actual A-reviewed effective field, preserving its limits.
    title_path = attempts / "M3-titles-20261011-delegated-final/item-adjudication.tsv"
    _, title_rows = read_tsv(title_path)
    for line, row in enumerate(title_rows, 2):
        if row["reviewed_effective_rendering"].strip():
            record_selection(found, row["item_id"], row["reviewed_effective_rendering"], title_path, line, "titles")

    # Places: the locked A row points to the exact P line. The first semicolon-
    # delimited expression is the main form; all remaining variants are retained
    # in the evidence package.
    place_path = attempts / "M3-places-20261011-delegated-final/item-form-adjudication.tsv"
    _, place_rows = read_tsv(place_path)
    for row_number, row in enumerate(place_rows, 2):
        link = re.search(r"./(.*?):(\d+)", row["P_location_locked"])
        if not link:
            continue
        source = ROOT / Path(link.group(1))
        line_number = int(link.group(2))
        source_line = source.read_text(encoding="utf-8-sig").splitlines()[line_number - 1]
        cells = table_cells(source_line)
        if len(cells) < 2:
            continue
        item_match = re.search(r"NOM-\d{6}", row["id"])
        if not item_match:
            continue
        record_selection(found, item_match.group(0), main_clause(cells[1]), source, line_number, "places", replace=True)

    # These 21 place forms were already adopted in the locked P/A chain and
    # carried forward by the present A outside the 348-row table. The exact
    # adopted spellings are taken from the current task's effective inheritance
    # record; no new place choice is made here.
    inherited_place_forms = {
        "NOM-000399": "the ancient Immortal Realm",
        "NOM-000745": "the Thunder Realm",
        "NOM-001230": "Kunxu Yiling",
        "NOM-001248": "Abode World",
        "NOM-001301": "Three Hundred Remnant Realms",
        "NOM-001306": "Donglin Pool",
        "NOM-001313": "Heavenly Ox Province",
        "NOM-001314": "Southern Region",
        "NOM-001315": "Central Region",
        "NOM-001316": "Eastern Region",
        "NOM-001350": "Ghost Peak",
        "NOM-001390": "Nirvana Grounds of Celestial Worthies",
        "NOM-001482": "Zhoulin",
        "NOM-001483": "Tianla Province",
        "NOM-001484": "Wuxuan",
        "NOM-001486": "Tianfang Province",
        "NOM-001490": "Nichen Liang Realm",
        "NOM-001491": "Nichen Realm",
        "NOM-002763": "Sanmo Tower",
        "NOM-003054": "Four Great Star Domains of the Inner Realm",
        "NOM-003126": "Temple of Green Demon Scorpion",
    }
    place_A = attempts / "M3-places-20261011-delegated-final/adjudication.md"
    for item_id, english in inherited_place_forms.items():
        record_selection(found, item_id, english, place_A,
                         f"inherited-selection:{item_id}", "places", replace=True)

    # Allusions: the exact first English option follows the arrow; choices are
    # extracted from A's item-level disposition, not inferred from a glossary.
    allusion_path = attempts / "M3-allusions-20261011-delegated-final/item-adjudication.md"
    for number, line in markdown_lines(allusion_path):
        cells = table_cells(line)
        if len(cells) < 2:
            continue
        id_match = re.search(r"NOM-\d{6}", cells[0])
        choice = re.search(r"→\s*(.+?)(?:；|\s\|\s*|$)", cells[1])
        if id_match and choice:
            record_selection(found, id_match.group(0), main_clause(choice.group(1)), allusion_path, number, "allusions")

    # Formations, measures, Wang Lin, and materials have direct producer tables.
    formation_path = ROOT / "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/formation-renderings.tsv"
    _, formation_rows = read_tsv(formation_path)
    for line, row in enumerate(formation_rows, 2):
        record_selection(found, row["item_id"], row["main_english"], formation_path, line, "formations")

    measure_path = ROOT / "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/producer.md"
    parse_table_choices(found, measure_path, "measures", selected_column=1)

    wanglin_path = ROOT / "build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01/choices.md"
    for number, line in markdown_lines(wanglin_path):
        cells = table_cells(line)
        if len(cells) < 2:
            continue
        match = re.search(r"NOM-\d{6}", cells[0])
        selected = re.search(r"\*\*(.+?)\*\*", cells[1])
        if match and selected:
            record_selection(found, match.group(0), selected.group(1), wanglin_path, number, "wanglin")

    material_path = attempts / "M3-materials-20261007-complete/producer-choices.md"
    for number, line in markdown_lines(material_path):
        cells = table_cells(line)
        if len(cells) < 2:
            continue
        match = re.search(r"NOM-\d{6}", cells[0])
        if match:
            record_selection(found, match.group(0), main_clause(cells[1]), material_path, number, "materials")

    # The already locked 0078, 0079 and 0080 item decisions complete the
    # disjoint 392-object remainder. These are candidate rows only.
    package_0078 = BASE / "candidate/packages/0078/producer-candidate.json"
    p78 = json.loads(package_0078.read_text(encoding="utf-8-sig"))
    for index, row in enumerate(p78["item_records"]):
        selection = row.get("selected_english")
        if selection:
            record_selection(found, row["item_id"], selection, package_0078,
                             f"/item_records/{index}", "0078")

    package_0079 = BASE / "candidate/packages/0079/rendering-decisions.jsonl"
    for line, raw in enumerate(package_0079.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not raw.strip():
            continue
        row = json.loads(raw)
        record_selection(found, row["item_id"], row["english_form"], package_0079,
                         line, "0079")

    package_0080 = BASE / "candidate/packages/0080/item-decisions.jsonl"
    for line, raw in enumerate(package_0080.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not raw.strip():
            continue
        row = json.loads(raw)
        record_selection(found, row["item_id"], row["producer_selected_english"],
                         package_0080, line, "0080")

    # The three new adjudications in this handoff are effective overlays on
    # already locked rows; preserve their precise outputs as source locators.
    title_payload = attempts / "M3-titles-20261011-fourteen-interfaces-final/P-precise-payload.json"
    overlay_selection(found, "NOM-000332", "outer division", title_payload,
                      "adopted-operation", "titles")
    overlay_selection(found, "NOM-000705", "second-grade envoy of the Hall of the Thunder Immortals",
                      title_payload, "adopted-operation", "titles")
    realm_payload = attempts / "M3-realms-20261011-two-roots-final/P-precise-operations.json"
    if "NOM-000952" in found:
        overlay_selection(found, "NOM-000952", "First Impairment, Two Ordeals",
                          realm_payload, "adopted-operation", "0079")
    else:
        record_selection(found, "NOM-000952", "First Impairment, Two Ordeals",
                         realm_payload, "adopted-operation", "0079")
    technique_payload = ROOT / "build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-02/english-span-successor.json"
    # This payload changes actual-use spans, not item-level main renderings.

    return found


def current_thread_identity() -> dict[str, str]:
    with THREAD_LOG.open("rb") as handle:
        first_line = handle.readline()
    if not first_line:
        raise RuntimeError("stdout.jsonl has no thread.started event")
    event = json.loads(first_line.decode("utf-8"))
    if event.get("type") != "thread.started" or not event.get("thread_id"):
        raise RuntimeError("first stdout.jsonl event is not this thread's thread.started")
    return {
        "thread_id": event["thread_id"],
        "source_path": rel(THREAD_LOG),
        "first_line_sha256": sha(first_line),
        "first_line_bytes": str(len(first_line)),
    }


def copy_locked_support(candidate: Path) -> list[dict[str, Any]]:
    locks: list[dict[str, Any]] = []
    overlay_root = candidate / "materialization/local-adjudication-overlays"
    for short_name, filenames in SUPPLEMENTAL_COPY_FILES.items():
        if short_name == "titles":
            source_dir = ROOT / "data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final"
        elif short_name == "realms":
            source_dir = ROOT / "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final"
        else:
            source_dir = ROOT / "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final"
        for filename in filenames:
            source = source_dir / filename
            if not source.is_file():
                raise RuntimeError(f"required locked overlay input missing: {source}")
            data = source.read_bytes()
            destination = overlay_root / short_name / filename
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            locks.append({
                "source_path": rel(source),
                "source_sha256": sha(data),
                "bytes": len(data),
                "candidate_copy": destination.relative_to(candidate).as_posix(),
            })

    copied_controls = []
    for source_rel, destination_rel in (
        ("data/nomenclature/manifest.json", "nomenclature/manifest.json"),
        ("data/nomenclature/dossiers.tsv", "nomenclature/dossiers.tsv"),
        ("data/nomenclature/n0-inventory-coverage.tsv", "nomenclature/n0-inventory-coverage.tsv"),
    ):
        source = ROOT / source_rel
        data = source.read_bytes()
        destination = candidate / destination_rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        copied_controls.append({
            "source_path": source_rel,
            "source_sha256": sha(data),
            "bytes": len(data),
            "candidate_copy": destination_rel,
        })
    write_json(candidate / "materialization/overlay-input-locks.json", {
        "status": "copied exact source bytes; no formal acceptance implied",
        "supplemental_chain_files": locks,
        "read_only_project_control_files": copied_controls,
        "task_declared_locks": SUPPLEMENTAL_LOCKS,
    })
    return locks


def normalize_candidate_table_boms(candidate: Path) -> list[dict[str, str]]:
    """Remove only a leading UTF-8 BOM from copied table files for schema readers."""
    changes: list[dict[str, str]] = []
    candidate_sources = candidate / "research/sources.tsv"
    base_sources = BASE / "candidate/research/sources.tsv"
    official_sources = ROOT / "data/research/sources.tsv"
    candidate_source_rows = read_tsv(base_sources)[1]
    official_source_rows = read_tsv(official_sources)[1]
    if candidate_source_rows[:len(official_source_rows)] != official_source_rows:
        raise RuntimeError("DV source registry no longer preserves official source rows as an exact row-value prefix")
    official_source_bytes = official_sources.read_bytes()
    base_source_lines = base_sources.read_bytes().splitlines(keepends=True)
    official_line_count = len(official_source_bytes.splitlines(keepends=True))
    if len(base_source_lines) < official_line_count:
        raise RuntimeError("DV source registry is shorter than the official source byte prefix")
    appended_source_bytes = b"".join(base_source_lines[official_line_count:])
    exact_prefix_candidate = official_source_bytes + appended_source_bytes
    candidate_sources.write_bytes(exact_prefix_candidate)
    if read_tsv(candidate_sources)[1] != candidate_source_rows:
        raise RuntimeError("byte-prefix source registry rebuild changed decoded row values")
    changes.append({
        "candidate_path": candidate_sources.relative_to(candidate).as_posix(),
        "before_sha256": sha(base_sources.read_bytes()),
        "after_sha256": sha(exact_prefix_candidate),
        "change": "restored exact official source bytes as prefix; preserved all 15 DV candidate source rows verbatim",
    })

    for directory in (candidate / "nomenclature", candidate / "termbase"):
        for path in sorted(directory.glob("*.tsv")):
            before = path.read_bytes()
            if not before.startswith(b"\xef\xbb\xbf"):
                continue
            after = before[3:]
            path.write_bytes(after)
            changes.append({
                "candidate_path": path.relative_to(candidate).as_posix(),
                "before_sha256": sha(before),
                "after_sha256": sha(after),
                "change": "removed leading UTF-8 BOM only; decoded TSV cell values unchanged",
            })
    write_json(candidate / "materialization/tsv-encoding-normalization.json", {
        "status": "job-local candidate file normalization for the standard schema reader",
        "rows_or_fields_changed": False,
        "files": changes,
    })
    return changes


def build_source_version_bindings() -> dict[str, Any]:
    if sha(P0080_PRECISE_DELTA.read_bytes()) != P0080_PRECISE_DELTA_HASH:
        raise RuntimeError("0080 F01-F05 precise P delta changed after input verification")
    sys.path.insert(0, str(ROOT / "scripts"))
    import novel_pipeline as pipeline

    config = pipeline.load_config()
    raw, diplomatic_text, original_lines, stats = pipeline.read_and_validate_baseline(config)
    baseline_records, _ = pipeline.apply_patches(original_lines, config)
    baseline_critical = "\r\n".join(row.text for row in baseline_records) + "\r\n"
    baseline_hash = sha(baseline_critical.encode("utf-8"))
    if baseline_hash != "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0":
        raise RuntimeError(f"standard pipeline did not reproduce current B571 input: {baseline_hash}")
    baseline_corpus = pipeline.segment_corpus(baseline_records, original_lines, config)

    candidate_bytes = SOURCE_CANDIDATE_CRITICAL.read_bytes()
    candidate_hash = sha(candidate_bytes)
    if candidate_hash != SOURCE_CANDIDATE_HASH:
        raise RuntimeError(f"source successor no longer reproduces locked D9A4: {candidate_hash}")
    baseline_paragraphs = {row.paragraph_id: row for row in baseline_corpus.paragraphs}
    candidate_manifest_rows = read_jsonl(SOURCE_CANDIDATE_PARAGRAPHS)
    candidate_paragraphs = {row["paragraph_id"]: row for row in candidate_manifest_rows}
    candidate_source_units = read_jsonl(SOURCE_CANDIDATE_SOURCE_UNITS)
    if len(candidate_source_units) != 2079 or len(candidate_paragraphs) != 120697:
        raise RuntimeError("locked D9A4 manifest counts differ from the stated candidate scope")
    if baseline_paragraphs.keys() != candidate_paragraphs.keys():
        raise RuntimeError("B571 and D9A4 paragraph identities differ; no exact source rebinding emitted")

    use_delta_path = BASE / "candidate/packages/0080/use-delta.jsonl"
    use_delta = read_jsonl(use_delta_path)
    exact_delta_rows: list[dict[str, Any]] = []
    for row in use_delta:
        anchor = row["anchor"]
        current = baseline_paragraphs.get(anchor)
        successor = candidate_paragraphs.get(anchor)
        if current is None or successor is None:
            raise RuntimeError(f"0080 use anchor missing from current/candidate corpus: {anchor}")
        start, end = row["span_0_based"]
        current_surface = current.zh_critical[start:end]
        successor_surface = successor["zh_critical"][start:end]
        exact_delta_rows.append({
            "delta_id": row.get("delta_id", ""),
            "item_ids": row.get("item_ids", []),
            "anchor": anchor,
            "span_0_based": [start, end],
            "surface_in_locked_delta": row.get("surface", ""),
            "surface_B571": current_surface,
            "surface_D9A4_candidate": successor_surface,
            "paragraph_sha256_B571": current.critical_sha256,
            "paragraph_sha256_D9A4_candidate": successor["critical_sha256"],
            "locked_delta_paragraph_sha256": row.get("paragraph_sha256", ""),
            "anchor_unchanged_across_source_candidates": current.critical_sha256 == successor["critical_sha256"],
            "span_matches_locked_surface_in_B571": current_surface == row.get("surface", ""),
            "span_matches_locked_surface_in_D9A4": successor_surface == row.get("surface", ""),
            "reader_status": row.get("read_evidence", []),
        })

    precise = json.loads(P0080_PRECISE_DELTA.read_text(encoding="utf-8-sig"))
    f_records: list[dict[str, Any]] = []
    for replacement in precise.get("use_delta_replacements", []):
        finding = replacement.get("finding_id", "")
        if finding not in {"F01", "F02", "F03", "F04", "F05"}:
            continue
        after = replacement["after"]
        anchor = after["anchor"]
        current = baseline_paragraphs.get(anchor)
        successor = candidate_paragraphs.get(anchor)
        if current is None or successor is None:
            raise RuntimeError(f"0080 F01-F05 source anchor absent: {anchor}")
        start, end = after["span_0_based"]
        current_surface = current.zh_critical[start:end]
        successor_surface = successor["zh_critical"][start:end]
        f_records.append({
            "finding_id": finding,
            "delta_id": after["delta_id"],
            "anchor": anchor,
            "span_0_based": after["span_0_based"],
            "source_surface": after["surface"],
            "english_projection_retained_from_locked_A": after.get("english", ""),
            "paragraph_sha256_B571": current.critical_sha256,
            "paragraph_sha256_D9A4_candidate": successor["critical_sha256"],
            "locked_P_after_paragraph_sha256": after.get("paragraph_sha256", ""),
            "source_surface_exact_in_B571": current_surface == after["surface"],
            "source_surface_exact_in_D9A4": successor_surface == after["surface"],
            "anchor_unchanged_across_source_candidates": current.critical_sha256 == successor["critical_sha256"],
            "evidence_path": rel(P0080_PRECISE_DELTA),
            "evidence_sha256": P0080_PRECISE_DELTA_HASH,
        })
    if len(f_records) != 8 or {row["finding_id"] for row in f_records} != {"F01", "F02", "F03", "F04", "F05"}:
        raise RuntimeError(f"expected all eight exact-use rows for 0080 F01-F05; found {len(f_records)}")

    impact = json.loads(SOURCE_CANDIDATE_IMPACT.read_text(encoding="utf-8-sig"))
    change_by_paragraph = {row["paragraph_id"]: row for row in impact["changed_lines"]}
    source_changes = []
    for paragraph_id, change in change_by_paragraph.items():
        source_changes.append({
            "paragraph_id": paragraph_id,
            "source_unit_id": change["source_unit_id"],
            "source_line": change["source_line"],
            "patch_id": change["patch_id"],
            "old_paragraph_sha256": change["old_paragraph_sha256"],
            "new_paragraph_sha256": change["new_paragraph_sha256"],
            "candidate_change_is_installed": False,
            "binding_action": "preserve exact linked M3/A scope; source successor remains candidate pending root-controlled M1/M2 binding",
        })
    return {
        "status": "candidate source rebind verification only; no formal M1/M2 digest or receipt",
        "current_official_versions": {
            "critical_sha256": baseline_hash,
            "paragraph_count": len(baseline_paragraphs),
            "physical_source_lines": len(original_lines),
            "patch_ledger_sha256": "7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA",
            "m2_snapshot_sha256": "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA",
            "m2_chinese_projection_sha256": "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C",
        },
        "source_successor_candidate": {
            "DO_candidate_path": rel(SOURCE_CANDIDATE_CRITICAL),
            "critical_sha256": candidate_hash,
            "patch_ledger_path": rel(SOURCE_CANDIDATE_PATCHES),
            "patch_ledger_sha256": SOURCE_CANDIDATE_PATCH_HASH,
            "source_impact_path": rel(SOURCE_CANDIDATE_IMPACT),
            "source_impact_sha256": sha(SOURCE_CANDIDATE_IMPACT.read_bytes()),
            "source_patches": len(impact.get("changed_lines", [])),
            "physical_source_lines": len(candidate_bytes.splitlines()),
            "source_unit_manifest_sha256": SOURCE_CANDIDATE_SOURCE_UNITS_HASH,
            "paragraph_manifest_sha256": SOURCE_CANDIDATE_PARAGRAPHS_HASH,
            "source_unit_manifest_rows": len(candidate_source_units),
            "paragraph_manifest_rows": len(candidate_paragraphs),
            "DR_handoff_path": rel(DR_HANDOFF),
            "DR_handoff_sha256": DR_HANDOFF_HASH,
            "DR_disposition": "independent mechanical verification completed; source remains candidate, no install/acceptance",
            "DX_M1_P_handoff_sha256": DX_P_HANDOFF_ID,
            "EB_counter_review": "in progress; not consumed and not treated as accepted M1 successor chain",
        },
        "0080_use_delta_rebinds": {
            "source_path": rel(use_delta_path),
            "source_sha256": sha(use_delta_path.read_bytes()),
            "records": len(exact_delta_rows),
            "records_all_surface_exact_in_B571": all(row["span_matches_locked_surface_in_B571"] for row in exact_delta_rows),
            "records_all_surface_exact_in_D9A4": all(row["span_matches_locked_surface_in_D9A4"] for row in exact_delta_rows),
            "records_source_paragraph_unchanged": sum(row["anchor_unchanged_across_source_candidates"] for row in exact_delta_rows),
            "anchor_records": exact_delta_rows,
        },
        "0080_F01_F05_rebinds": {
            "locked_A_path": "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-local-final/adjudication.md",
            "locked_A_sha256": "DC0B6C04291D7D8ABC4117405247F8314FF0431D2C28A671AE0B4CAF13F17A41",
            "source_P_delta_path": rel(P0080_PRECISE_DELTA),
            "source_P_delta_sha256": P0080_PRECISE_DELTA_HASH,
            "exact_use_records": f_records,
            "all_source_surfaces_exact_in_B571": all(row["source_surface_exact_in_B571"] for row in f_records),
            "all_source_surfaces_exact_in_D9A4": all(row["source_surface_exact_in_D9A4"] for row in f_records),
        },
        "candidate_source_changed_paragraphs": source_changes,
        "structural_note": "The immutable source has 126,983 physical lines; generated candidate critical text has 126,984 because it includes the source structure terminator. These counts are not interchangeable.",
    }


def materialize_0079(candidate: Path, selections: dict[str, dict[str, str]]) -> dict[str, Any]:
    package = BASE / "candidate/packages/0079"
    candidate_items_path = candidate / "nomenclature/items.tsv"
    candidate_terms_path = candidate / "termbase/terms.tsv"
    candidate_rend_path = candidate / "nomenclature/rendering-candidates.tsv"
    item_header, item_rows = read_tsv(candidate_items_path)
    term_header, term_rows = read_tsv(candidate_terms_path)
    rend_header, rend_rows = read_tsv(candidate_rend_path)
    item_by_id = {row["item_id"]: row for row in item_rows}
    term_ids = {row["term_id"] for row in term_rows}
    rend_by_id = {row["rendering_id"]: row for row in rend_rows}

    decisions = read_jsonl(package / "rendering-decisions.jsonl")
    proposals = read_jsonl(package / "proposed-rendering-rows.jsonl")
    effective = read_jsonl(package / "effective-ap-projections.jsonl")
    owners_header, owner_rows = read_tsv(package / "proposed-owner-mappings.tsv")
    decisions_by_item = {row["item_id"]: row for row in decisions}
    effective_by_item = {row["item_id"]: row for row in effective}
    if len(decisions_by_item) != 94 or len(effective_by_item) != 94 or len(proposals) != 84:
        raise RuntimeError("0079 locked input counts differ from its 94/84/28 scope")
    if not any(row["item_id"] == "NOM-000952" for row in decisions):
        raise RuntimeError("0079 local Loss-root mask row missing")

    numeric_rend_ids = [int(re.search(r"\d+$", row["rendering_id"]).group()) for row in rend_rows]
    if max(numeric_rend_ids) != 4264:
        raise RuntimeError(f"DV v7 highest REND id changed: {max(numeric_rend_ids)}")
    rendering_id_by_key: dict[str, str] = {}
    rendering_id_by_item: dict[str, str] = {}
    rendering_map_rows: list[dict[str, str]] = []

    # NOM-000053 is the exact older proposed row whose strategy is revised by
    # the locked 0079 A. Its other candidate fields remain empty as sourced.
    if "REND-003601" in rend_by_id:
        raise RuntimeError("REND-003601 unexpectedly already exists in DV v7")
    old_row_diff = ROOT / "build/cli-construction/m3-0079-existing-fields-projection-20261007-ap/job-01/packages/0079/row-diff.tsv"
    old_diff_lines = old_row_diff.read_text(encoding="utf-8-sig").splitlines()
    old_line = next((line for line in old_diff_lines if line.startswith("REND-003601\t")), None)
    if old_line is None or "NOM-000053\tQi Condensation Stage" not in old_line:
        raise RuntimeError("locked 0079 REND-003601 source row is missing or mismatched")
    revised = {key: "" for key in rend_header}
    revised.update({
        "rendering_id": "REND-003601",
        "item_id": "NOM-000053",
        "english_form": "Qi Condensation Stage",
        "strategy": "hybrid",
        "status": "proposed",
    })
    rend_rows.append(revised)
    rend_by_id[revised["rendering_id"]] = revised
    rendering_id_by_item["NOM-000053"] = "REND-003601"
    rendering_map_rows.append({
        "item_id": "NOM-000053", "local_candidate_key": "",
        "rendering_id": "REND-003601", "english_form": revised["english_form"],
        "strategy": revised["strategy"], "action": "revise-existing-A-proposal",
        "input_path": rel(old_row_diff), "input_sha256": sha(old_row_diff.read_bytes()),
    })

    next_rend = 4265
    for proposal in proposals:
        item_id = proposal["item_id"]
        key = proposal["local_candidate_key"]
        decision = decisions_by_item[item_id]
        if key in rendering_id_by_key:
            raise RuntimeError(f"duplicate 0079 local candidate key {key}")
        if item_id == "NOM-000952":
            if proposal.get("english_form") is not None or proposal.get("installable") is not False:
                raise RuntimeError("0079 NOM-000952 historical held row unexpectedly changed")
            english = selections[item_id]["english_main"]
            if english != "First Impairment, Two Ordeals":
                raise RuntimeError("new realms A selection not present for NOM-000952")
        else:
            english = str(proposal["english_form"])
            if decision.get("english_form") != english:
                raise RuntimeError(f"0079 P/A selection mismatch for {item_id}")
            if selections[item_id]["english_main"] != english:
                raise RuntimeError(f"effective selected form differs from 0079 A for {item_id}")
        if proposal["strategy"] != decision.get("strategy"):
            raise RuntimeError(f"0079 inherited exact strategy mismatch for {item_id}")
        if decision.get("row_action") != "new-proposal":
            raise RuntimeError(f"0079 new row action mismatch for {item_id}")

        rendering_id = f"REND-{next_rend:06d}"
        next_rend += 1
        if rendering_id in rend_by_id:
            raise RuntimeError(f"allocated REND id already exists: {rendering_id}")
        row = {key_name: "" for key_name in rend_header}
        row.update({
            "rendering_id": rendering_id,
            "item_id": item_id,
            "english_form": english,
            "strategy": proposal["strategy"],
            "status": "proposed",
            "notes": (
                f"Materialized from locked 0079 local key {key}; candidate only; "
                f"see {rel(package / 'proposed-rendering-rows.jsonl')} and "
                f"{rel(package / 'effective-ap-projections.jsonl')}."
            ),
        })
        if item_id == "NOM-000952":
            row["notes"] += " The English form follows the later locked local realms A; the old Loss form remains historical."
        rend_rows.append(row)
        rend_by_id[rendering_id] = row
        rendering_id_by_key[key] = rendering_id
        rendering_id_by_item[item_id] = rendering_id
        rendering_map_rows.append({
            "item_id": item_id, "local_candidate_key": key,
            "rendering_id": rendering_id, "english_form": english,
            "strategy": proposal["strategy"], "action": "new-proposal",
            "input_path": rel(package / "proposed-rendering-rows.jsonl"),
            "input_sha256": sha((package / "proposed-rendering-rows.jsonl").read_bytes()),
        })

    for decision in decisions:
        item_id = decision["item_id"]
        action = decision.get("row_action")
        if action == "new-proposal":
            continue
        if action == "new-proposal-preserve-old":
            rendering_id = decision.get("existing_exact_row", "")
            row = rend_by_id.get(rendering_id)
            if not row or row["item_id"] != item_id or row["english_form"] != decision.get("english_form"):
                raise RuntimeError(f"0079 preserved REND linkage mismatch: {item_id}/{rendering_id}")
            rendering_id_by_item[item_id] = rendering_id
            rendering_map_rows.append({
                "item_id": item_id, "local_candidate_key": "",
                "rendering_id": rendering_id, "english_form": row["english_form"],
                "strategy": row["strategy"], "action": "preserve-exact-existing-row",
                "input_path": rel(package / "rendering-decisions.jsonl"),
                "input_sha256": sha((package / "rendering-decisions.jsonl").read_bytes()),
            })
        elif action == "revise-ap-proposal":
            if item_id != "NOM-000053" or rendering_id_by_item.get(item_id) != "REND-003601":
                raise RuntimeError(f"unexpected 0079 row revision action {item_id}")
            if selections[item_id]["english_main"] != "Qi Condensation Stage":
                raise RuntimeError("NOM-000053 selected form differs from revised row")
        else:
            raise RuntimeError(f"unknown 0079 row action for {item_id}: {action}")

    if next_rend != 4349 or len(rendering_id_by_key) != 84:
        raise RuntimeError("0079 REND allocation did not produce the 84-row local range")
    for item_id, rendering_id in rendering_id_by_item.items():
        if selections[item_id]["english_main"] != rend_by_id[rendering_id]["english_form"]:
            raise RuntimeError(f"0079 candidate REND does not match selected main form: {item_id}")

    term_map: dict[str, str] = {}
    try:
        from pypinyin import lazy_pinyin
    except ImportError as exc:
        raise RuntimeError("pypinyin is required to mechanically materialize 0079 term owners") from exc
    pypinyin_version = importlib.metadata.version("pypinyin")
    if pypinyin_version != "0.55.0":
        raise RuntimeError(f"pypinyin version differs from locked preparation: {pypinyin_version}")
    term_numeric = [int(re.search(r"\d+$", row["term_id"]).group()) for row in term_rows]
    if max(term_numeric) != 760:
        raise RuntimeError(f"DV v7 highest TERM id changed: {max(term_numeric)}")
    term_map_rows: list[dict[str, str]] = []
    for index, mapping in enumerate(owner_rows, 1):
        item_id = mapping["item_id"]
        old_id = mapping["proposed_owner_id"]
        new_id = f"TERM-{760 + index:04d}"
        if new_id in term_ids:
            raise RuntimeError(f"allocated TERM id already exists: {new_id}")
        item = item_by_id.get(item_id)
        if not item:
            raise RuntimeError(f"0079 owner mapping item missing: {item_id}")
        item["canonical_owner_id"] = new_id
        term_map[old_id] = new_id
        term_ids.add(new_id)
        english = selections[item_id]["english_main"]
        term_rows.append({
            "term_id": new_id,
            "zh": mapping["zh"],
            "pinyin": "".join(lazy_pinyin(mapping["zh"])).lower(),
            "category": mapping["category"],
            "en_preferred": english,
            "en_forbidden": "",
            "status": "proposed",
            "first_source_unit": mapping["first_source_unit"],
            "definition_or_scope": mapping["definition_or_scope"],
            "evidence": "internal usage",
            "notes": (
                f"Candidate owner projected from {rel(package / 'proposed-owner-mappings.tsv')} "
                f"({old_id} -> {new_id}); linked M3 choice {english!r}; not formally accepted."
            ),
        })
        term_map_rows.append({
            "item_id": item_id, "proposed_owner_id": old_id,
            "candidate_owner_id": new_id, "table": "terms",
            "pinyin_generator": f"pypinyin {pypinyin_version}",
            "source_path": rel(package / "proposed-owner-mappings.tsv"),
            "source_sha256": sha((package / "proposed-owner-mappings.tsv").read_bytes()),
        })
    if len(owner_rows) != 28 or len(set(term_map.values())) != 28:
        raise RuntimeError("0079 TERM owner candidate mapping must contain 28 unique rows")

    write_tsv(candidate_items_path, item_header, item_rows)
    write_tsv(candidate_terms_path, term_header, term_rows)
    write_tsv(candidate_rend_path, rend_header, rend_rows)
    write_tsv(candidate / "materialization/0079-rendering-id-map.tsv", [
        "item_id", "local_candidate_key", "rendering_id", "english_form", "strategy", "action", "input_path", "input_sha256",
    ], rendering_map_rows)
    write_tsv(candidate / "materialization/0079-owner-id-map.tsv", [
        "item_id", "proposed_owner_id", "candidate_owner_id", "table", "pinyin_generator", "source_path", "source_sha256",
    ], term_map_rows)

    # Join each source use row to its exact item-level A projection. The output
    # keeps source spans and reader-status byte-for-byte as data; it adds no
    # phrase translation beyond the locked main form and use policy.
    actual_rows = read_jsonl(package / "actual-n4-use-map.jsonl")
    inherited_routes_path = package / "inherited-use-routing.jsonl"
    projection_rows: list[dict[str, Any]] = []
    for source_index, source_row in enumerate(actual_rows, 1):
        for item_id in source_row.get("candidate_item_ids", []):
            item_projection = effective_by_item.get(item_id)
            if item_projection is None:
                continue
            current = item_projection.get("current_literary_record", {})
            if item_id == "NOM-000952":
                policy = None
                policy_source = "superseded only within the adopted R1 field/use scope; see local realms overlay"
            else:
                policy = current.get("use_policy")
                policy_source = rel(package / "effective-ap-projections.jsonl")
            projection_rows.append({
                "source_record_index": source_index,
                "source_record_sha256": sha(json.dumps(source_row, ensure_ascii=False, separators=(",", ":")).encode("utf-8")),
                "item_id": item_id,
                "selected_english_main": selections[item_id]["english_main"],
                "use_policy": policy,
                "use_policy_source": policy_source,
                "exact_use_record": source_row,
                "adjudicated_reader_status": source_row.get("reader_status"),
                "source_map_path": rel(package / "actual-n4-use-map.jsonl"),
                "inherited_routing_path": rel(inherited_routes_path),
                "inherited_routing_sha256": sha(inherited_routes_path.read_bytes()),
            })
    write_jsonl(candidate / "materialization/0079-actual-use-projection.jsonl", projection_rows)

    return {
        "rendering_new_rows": 84,
        "rendering_revised_existing_proposal": "REND-003601",
        "rendering_id_range": ["REND-004265", "REND-004348"],
        "term_owner_rows": 28,
        "term_id_range": ["TERM-0761", "TERM-0788"],
        "pypinyin_version": pypinyin_version,
        "actual_use_map_rows": len(actual_rows),
        "actual_use_projection_rows": len(projection_rows),
        "inherited_route_rows": len(read_jsonl(inherited_routes_path)),
        "items_path": "candidate/nomenclature/items.tsv",
        "terms_path": "candidate/termbase/terms.tsv",
        "rendering_candidates_path": "candidate/nomenclature/rendering-candidates.tsv",
    }


def apply_0080_name_analysis(candidate: Path) -> dict[str, Any]:
    package_json = json.loads((BASE / "candidate/packages/0080/producer-candidate.json").read_text(encoding="utf-8-sig"))
    path = candidate / "nomenclature/name-analysis.tsv"
    header, rows = read_tsv(path)
    by_id = {row["name_analysis_id"]: row for row in rows}
    projection_count = 0
    changed_fields: Counter[str] = Counter()
    for item in package_json["item_records"]:
        projection = item.get("name_analysis_projection")
        if not projection:
            continue
        analysis_id = projection["name_analysis_id"]
        target = by_id.get(analysis_id)
        if target is None or target["item_id"] != item["item_id"]:
            raise RuntimeError(f"0080 name-analysis projection points to a mismatched row: {analysis_id}/{item['item_id']}")
        for field in ("pinyin_form", "recommended_strategy", "status"):
            value = str(projection[field])
            if target[field] != value:
                changed_fields[field] += 1
                target[field] = value
        projection_count += 1
    if projection_count != 252:
        raise RuntimeError(f"0080 name-analysis projection expected 252 rows, found {projection_count}")
    write_tsv(path, header, rows)
    return {
        "rows_projected": projection_count,
        "changed_fields_by_name": dict(changed_fields),
        "source_path": rel(BASE / "candidate/packages/0080/producer-candidate.json"),
        "source_sha256": sha((BASE / "candidate/packages/0080/producer-candidate.json").read_bytes()),
    }


def build_use_projection_0080(candidate: Path) -> dict[str, Any]:
    source = BASE / "candidate/packages/0080/use-delta.jsonl"
    coverage = BASE / "candidate/packages/0080/coverage-map.jsonl"
    write_jsonl(candidate / "materialization/0080-use-delta-linked.jsonl", read_jsonl(source))
    write_jsonl(candidate / "materialization/0080-use-coverage-linked.jsonl", read_jsonl(coverage))
    return {
        "use_delta_path": rel(source), "use_delta_sha256": sha(source.read_bytes()),
        "use_delta_rows": len(read_jsonl(source)),
        "coverage_path": rel(coverage), "coverage_sha256": sha(coverage.read_bytes()),
        "coverage_rows": len(read_jsonl(coverage)),
        "use_binding": "exact source anchors and source spans are separately rechecked in source-version-bindings.json; no use phrase is regenerated here",
    }


def build_membership_and_source_indexes(
    candidate: Path, selections: dict[str, dict[str, str]],
) -> dict[str, Any]:
    candidate_items = candidate / "nomenclature/items.tsv"
    _, items = read_tsv(candidate_items)
    active_ids = {row["item_id"] for row in items if row["research_status"] != "deprecated"}
    if len(active_ids) != 3318:
        raise RuntimeError(f"candidate active object count differs from 3318: {len(active_ids)}")
    if set(selections) != active_ids:
        missing = sorted(active_ids - set(selections))
        extra = sorted(set(selections) - active_ids)
        raise RuntimeError(f"English selections do not exactly cover active IDs; missing={missing[:12]} extra={extra[:12]}")

    layer_rows = read_jsonl(candidate / "literary-layer-index.jsonl")
    layer_by_id = {row["adjudication_id"]: row for row in layer_rows}
    dossier_header, dossiers = read_tsv(candidate / "nomenclature/dossiers.tsv")
    dossier_rows_by_item: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in dossiers:
        if row.get("stage") == "M2":
            dossier_rows_by_item[row["item_id"]].append(row)

    local_overlay = {
        "NOM-000332": ("M3-titles-20261011-fourteen-interfaces-final", "titles"),
        "NOM-000705": ("M3-titles-20261011-fourteen-interfaces-final", "titles"),
        "NOM-000952": ("M3-realms-20261011-two-roots-final", "realms"),
    }
    if len(layer_by_id) < 60:
        raise RuntimeError("DV v7 literary layer index is incomplete")

    dossier_links: list[dict[str, Any]] = []
    membership: list[dict[str, Any]] = []
    use_index: list[dict[str, Any]] = []
    package_use_sources = {
        "0078": [("candidate/packages/0078/effective-uses.jsonl", sha((candidate / "packages/0078/effective-uses.jsonl").read_bytes()))],
        "0079": [("materialization/0079-actual-use-projection.jsonl", sha((candidate / "materialization/0079-actual-use-projection.jsonl").read_bytes()))],
        "0080": [
            ("materialization/0080-use-delta-linked.jsonl", sha((candidate / "materialization/0080-use-delta-linked.jsonl").read_bytes())),
            ("materialization/0080-use-coverage-linked.jsonl", sha((candidate / "materialization/0080-use-coverage-linked.jsonl").read_bytes())),
        ],
    }
    package_use_counts: Counter[str] = Counter()
    for row in read_jsonl(candidate / "packages/0078/effective-uses.jsonl"):
        package_use_counts[row.get("item_id", "0078")] += 1
    for row in read_jsonl(candidate / "materialization/0079-actual-use-projection.jsonl"):
        package_use_counts[row.get("item_id", "0079")] += 1
    for row in read_jsonl(BASE / "candidate/packages/0080/use-delta.jsonl"):
        for item_id in row.get("item_ids", []):
            package_use_counts[item_id] += 1

    for item_id in sorted(active_ids):
        selection = selections[item_id]
        package = selection["package"]
        layer_id = A_LAYER_BY_PACKAGE.get(package)
        if not layer_id or layer_id not in layer_by_id:
            raise RuntimeError(f"no exact DV literary A layer reference for {item_id}/{package}")
        layer = layer_by_id[layer_id]
        a_source = layer["effective_A_source"]
        dossier_ids: list[str] = []
        for dossier in dossier_rows_by_item.get(item_id, []):
            dossier_ids.append(dossier["dossier_id"])
            dossier_links.append({
                "item_id": item_id,
                "dossier_id": dossier["dossier_id"],
                "stage": dossier["stage"],
                "research_batch_id": dossier["research_batch_id"],
                "dossier_path": dossier["dossier_path"],
                "status": dossier["status"],
                "producer_receipt_id": dossier["producer_receipt_id"],
                "review_receipt_id": dossier["review_receipt_id"],
                "adjudication_receipt_id": dossier["adjudication_receipt_id"],
            })
        overlay_id, overlay_type = local_overlay.get(item_id, ("", ""))
        member = {
            "item_id": item_id,
            "kind": next(row["kind"] for row in items if row["item_id"] == item_id),
            "package": package,
            "selected_english_main": selection["english_main"],
            "selection_locator": selection["source_locator"],
            "selection_source_sha256": selection["source_sha256"],
            "effective_package_A_id": layer_id,
            "effective_package_A_path": a_source["path"],
            "effective_package_A_sha256": a_source["sha256"],
            "effective_local_overlay_id": overlay_id,
            "effective_local_overlay_kind": overlay_type,
            "m2_dossier_ids": ";".join(dossier_ids),
            "status": "candidate materialization; not formal M3 acceptance",
        }
        membership.append(member)
        use_paths = package_use_sources.get(package, [])
        use_index.append({
            "item_id": item_id,
            "package": package,
            "effective_A_id": layer_id,
            "effective_A_path": a_source["path"],
            "effective_A_sha256": a_source["sha256"],
            "use_payload_paths": ";".join(path for path, _ in use_paths) if use_paths else a_source["path"],
            "use_payload_sha256s": ";".join(digest for _, digest in use_paths) if use_paths else a_source["sha256"],
            "explicit_projection_row_count": str(package_use_counts.get(item_id, "")),
            "selection_locator": selection["source_locator"],
            "local_overlay_id": overlay_id,
            "reader_status_limit": "retain exact status from each linked payload; no inference of full-context reading",
        })

    write_tsv(candidate / "materialization/m3-package-membership.tsv", [
        "item_id", "kind", "package", "selected_english_main", "selection_locator", "selection_source_sha256",
        "effective_package_A_id", "effective_package_A_path", "effective_package_A_sha256",
        "effective_local_overlay_id", "effective_local_overlay_kind", "m2_dossier_ids", "status",
    ], membership)
    write_jsonl(candidate / "materialization/m2-dossier-membership.jsonl", dossier_links)
    write_tsv(candidate / "materialization/effective-use-source-index.tsv", [
        "item_id", "package", "effective_A_id", "effective_A_path", "effective_A_sha256",
        "use_payload_paths", "use_payload_sha256s", "explicit_projection_row_count",
        "selection_locator", "local_overlay_id", "reader_status_limit",
    ], use_index)

    # Preserve the already locked sixty-layer A index unchanged and create an
    # additional direct index for the three local adjudication overlays.
    overlay_index = []
    for name, a_id, a_path, files in (
        ("titles", "M3-titles-20261011-fourteen-interfaces-final", "data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final/adjudication.md", ["P-actual-use-routes.jsonl", "C-route-dispositions.tsv", "adoption-index.json"]),
        ("realms", "M3-realms-20261011-two-roots-final", "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/adjudication.md", ["P-affected-uses.jsonl", "disposition-index.json"]),
        ("techniques", "M3-techniques-20261011-notes-roots-final", "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final/adjudication.md", ["P-DP-english-span-successor.json", "adoption-index.json"]),
    ):
        if a_id not in {row["effective_local_overlay_id"] for row in membership} and name != "techniques":
            raise RuntimeError(f"new local A overlay is not linked into membership: {a_id}")
        for filename in files:
            src_copy = candidate / f"materialization/local-adjudication-overlays/{name}/{filename}"
            overlay_index.append({
                "local_adjudication_id": a_id,
                "adjudication_path": a_path,
                "adjudication_sha256": sha((ROOT / a_path).read_bytes()),
                "payload_path": src_copy.relative_to(candidate).as_posix(),
                "payload_sha256": sha(src_copy.read_bytes()),
            })
    write_jsonl(candidate / "materialization/local-use-overlay-index.jsonl", overlay_index)

    return {
        "active_items": len(active_ids),
        "package_membership_rows": len(membership),
        "m2_dossier_link_rows": len(dossier_links),
        "effective_use_source_rows": len(use_index),
        "local_use_overlay_index_rows": len(overlay_index),
    }


def build_rendering_linkage(
    candidate: Path, selections: dict[str, dict[str, str]],
) -> dict[str, Any]:
    rend_rows = read_tsv(candidate / "nomenclature/rendering-candidates.tsv")[1]
    by_item_form: defaultdict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    by_id = {row["rendering_id"]: row for row in rend_rows}
    for row in rend_rows:
        by_item_form[(row["item_id"], row["english_form"])].append(row)

    p78 = json.loads((BASE / "candidate/packages/0078/producer-candidate.json").read_text(encoding="utf-8-sig"))
    p80 = json.loads((BASE / "candidate/packages/0080/producer-candidate.json").read_text(encoding="utf-8-sig"))
    direct_ids: dict[str, str] = {}
    for row in p78["item_records"]:
        design = row.get("n3_rendering_design", {})
        if design.get("selected_rendering_id"):
            direct_ids[row["item_id"]] = design["selected_rendering_id"]
    p79_map = read_tsv(candidate / "materialization/0079-rendering-id-map.tsv")[1]
    for row in p79_map:
        direct_ids[row["item_id"]] = row["rendering_id"]
    p80_gaps = {row["item_id"]: row for row in p80.get("remaining_projection_gaps", [])}
    for row in p80["item_records"]:
        design = row.get("n3_rendering_design", {})
        if design.get("selected_rendering_id"):
            direct_ids[row["item_id"]] = design["selected_rendering_id"]

    linkage: list[dict[str, str]] = []
    gaps: list[dict[str, str]] = []
    single_field: list[dict[str, str]] = []
    for item_id in sorted(selections):
        selection = selections[item_id]
        english = selection["english_main"]
        chosen_id = direct_ids.get(item_id, "")
        status = ""
        candidates: list[dict[str, str]] = []
        if chosen_id:
            row = by_id.get(chosen_id)
            if row is None or row["item_id"] != item_id or row["english_form"] != english:
                status = "explicit-id-form-mismatch"
                candidates = [row] if row else []
            else:
                status = "exact-explicit-package-rendering-id"
                candidates = [row]
        elif item_id in p80_gaps:
            status = "explicit-package-projection-gap"
            gap = p80_gaps[item_id]
            candidates = [by_id[candidate["rendering_id"]] for candidate in gap.get("current_candidates", []) if candidate.get("rendering_id") in by_id]
            single_field.append({
                "item_id": item_id,
                "field": "rendering-candidates.tsv selected rendering id and exact row",
                "current_value": "; ".join(f"{row['rendering_id']}={row['english_form']} [{row['status']}]" for row in candidates),
                "locked_selected_english": english,
                "limitation": "locked 0080 A/P selects this complete expression; no existing row is an exact selected-form match; retain the formal projection gap",
                "source_locator": selection["source_locator"],
            })
        elif re.search(r"\s[/／]\s", english):
            status = "locked-multi-expression-single-field-limit"
            candidates = by_item_form.get((item_id, english), [])
            single_field.append({
                "item_id": item_id,
                "field": "rendering-candidates.tsv english_form",
                "current_value": english,
                "locked_selected_english": english,
                "limitation": "retain the locked slash expression byte-for-byte; do not select one side or split the adjudicated expression",
                "source_locator": selection["source_locator"],
            })
        else:
            candidates = by_item_form.get((item_id, english), [])
            if len(candidates) == 1 and candidates[0]["status"] != "rejected":
                chosen_id = candidates[0]["rendering_id"]
                status = "exact-form-single-row"
            elif len(candidates) == 1:
                status = "exact-form-row-rejected"
            elif len(candidates) > 1:
                status = "multiple-exact-form-rows"
            else:
                status = "no-exact-rendering-row"

        if chosen_id and chosen_id in by_id:
            selected_row = by_id[chosen_id]
            if selected_row["status"] == "rejected":
                status = "explicit-or-exact-row-rejected"
        linkage.append({
            "item_id": item_id,
            "package": selection["package"],
            "english_main": english,
            "rendering_id": chosen_id,
            "linkage_status": status,
            "candidate_rendering_ids": ";".join(row["rendering_id"] for row in candidates),
            "candidate_rendering_forms": ";".join(row["english_form"] for row in candidates),
            "candidate_rendering_statuses": ";".join(row["status"] for row in candidates),
            "selection_locator": selection["source_locator"],
        })
        if status not in {"exact-explicit-package-rendering-id", "exact-form-single-row"}:
            gaps.append({
                "item_id": item_id,
                "english_main": english,
                "linkage_status": status,
                "candidate_rendering_ids": ";".join(row["rendering_id"] for row in candidates),
                "candidate_rendering_forms": ";".join(row["english_form"] for row in candidates),
                "candidate_rendering_statuses": ";".join(row["status"] for row in candidates),
                "source_locator": selection["source_locator"],
            })
    write_tsv(candidate / "materialization/rendering-linkage.tsv", [
        "item_id", "package", "english_main", "rendering_id", "linkage_status",
        "candidate_rendering_ids", "candidate_rendering_forms", "candidate_rendering_statuses", "selection_locator",
    ], linkage)
    write_tsv(candidate / "materialization/rendering-linkage-gaps.tsv", [
        "item_id", "english_main", "linkage_status", "candidate_rendering_ids",
        "candidate_rendering_forms", "candidate_rendering_statuses", "source_locator",
    ], gaps)
    write_tsv(candidate / "materialization/single-field-limits.tsv", [
        "item_id", "field", "current_value", "locked_selected_english", "limitation", "source_locator",
    ], single_field)
    return {
        "rows": len(linkage),
        "exact_or_explicit_links": sum(row["linkage_status"] in {"exact-explicit-package-rendering-id", "exact-form-single-row"} for row in linkage),
        "gaps": len(gaps),
        "single_field_limits": len(single_field),
        "gap_items": [row["item_id"] for row in gaps],
    }


def build_retired_destination_index(candidate: Path) -> int:
    _, rows = read_tsv(candidate / "nomenclature/items.tsv")
    retired = [row for row in rows if row["research_status"] == "deprecated"]
    if len(retired) != 20:
        raise RuntimeError(f"expected 20 retired NOM records, found {len(retired)}")
    output = []
    for row in retired:
        destinations = sorted(set(re.findall(r"NOM-\d{6}", row["notes"])))
        output.append({
            "retired_item_id": row["item_id"],
            "zh_form": row["zh_form"],
            "kind": row["kind"],
            "first_source_unit": row["first_source_unit"],
            "recorded_destination_ids_in_existing_notes": ";".join(destinations),
            "full_existing_notes": row["notes"],
            "status": "preserved from DV v7; no destination inferred",
        })
    write_tsv(candidate / "materialization/retired-destination-index.tsv", [
        "retired_item_id", "zh_form", "kind", "first_source_unit",
        "recorded_destination_ids_in_existing_notes", "full_existing_notes", "status",
    ], output)
    return len(output)


def build_source_bindings(candidate: Path, selections: dict[str, dict[str, str]]) -> dict[str, Any]:
    candidate_sources_path = candidate / "research/sources.tsv"
    source_header, source_rows = read_tsv(candidate_sources_path)
    source_by_id = {row["source_id"]: row for row in source_rows}
    official_source_path = ROOT / "data/research/sources.tsv"
    official_bytes = official_source_path.read_bytes()
    candidate_bytes = candidate_sources_path.read_bytes()
    candidate_without_bom = candidate_bytes.removeprefix(b"\xef\xbb\xbf")
    official_header, official_rows = read_tsv(official_source_path)
    data_prefix = source_rows[:len(official_rows)] == official_rows
    official_byte_prefix = candidate_without_bom.startswith(official_bytes)

    precedents = read_tsv(candidate / "nomenclature/english-precedents.tsv")[1]
    precedent_bindings: list[dict[str, str]] = []
    for row in precedents:
        source = source_by_id.get(row["source_id"], {})
        precedent_bindings.append({
            **row,
            "source_registered": "true" if source else "false",
            "source_tier": source.get("tier", ""),
            "source_language": source.get("language", ""),
            "source_kind": source.get("source_kind", ""),
            "source_title": source.get("title", ""),
            "source_locator": source.get("locator", ""),
            "source_accessed_at": source.get("accessed_at", ""),
            "source_allowed_use": source.get("allowed_use", ""),
            "source_registry_notes": source.get("notes", ""),
        })
    precedent_header = list(precedent_bindings[0].keys()) if precedent_bindings else []
    write_tsv(candidate / "materialization/english-precedent-source-bindings.tsv", precedent_header, precedent_bindings)

    explicit: list[dict[str, str]] = []
    def add_source_ids(item_id: str, source_object: Any, source_path: str, field_path: str) -> None:
        if not isinstance(source_object, dict):
            return
        keys = ("source_ids", "english_source_ids", "locked_source_ids", "selected_m2_source_ids")
        for key in keys:
            value = source_object.get(key)
            if not isinstance(value, list):
                continue
            for source_id in value:
                if not isinstance(source_id, str) or not source_id:
                    continue
                registry = source_by_id.get(source_id, {})
                explicit.append({
                    "item_id": item_id,
                    "source_id": source_id,
                    "source_role_field": f"{field_path}.{key}",
                    "source_record_path": source_path,
                    "source_record_sha256": sha((ROOT / source_path).read_bytes()),
                    "source_registered": "true" if registry else "false",
                    "source_tier": registry.get("tier", ""),
                    "source_language": registry.get("language", ""),
                    "source_kind": registry.get("source_kind", ""),
                    "source_title": registry.get("title", ""),
                    "source_locator": registry.get("locator", ""),
                    "source_accessed_at": registry.get("accessed_at", ""),
                    "source_allowed_use": registry.get("allowed_use", ""),
                    "source_registry_notes": registry.get("notes", ""),
                    "rationale": str(source_object.get("rationale", source_object.get("correspondence", ""))),
                    "limits": str(source_object.get("limits", source_object.get("n2_type", ""))),
                })

    p78_path = BASE / "candidate/packages/0078/producer-candidate.json"
    p78 = json.loads(p78_path.read_text(encoding="utf-8-sig"))
    for row in p78["item_records"]:
        add_source_ids(row["item_id"], row.get("n2_correspondence"), rel(p78_path), f"item_records[{row['item_id']}].n2_correspondence")
    p79_path = BASE / "candidate/packages/0079/effective-ap-projections.jsonl"
    for row in read_jsonl(p79_path):
        add_source_ids(row["item_id"], row.get("n2_source_projection_after_A_mapping"), rel(p79_path), f"{row['item_id']}.n2_source_projection_after_A_mapping")
    p80_path = BASE / "candidate/packages/0080/producer-candidate.json"
    p80 = json.loads(p80_path.read_text(encoding="utf-8-sig"))
    for row in p80["item_records"]:
        add_source_ids(row["item_id"], row.get("n2_correspondence"), rel(p80_path), f"item_records[{row['item_id']}].n2_correspondence")
        add_source_ids(row["item_id"], row.get("n2_source_projection"), rel(p80_path), f"item_records[{row['item_id']}].n2_source_projection")

    # De-duplicate the same exact source reference only; distinct source roles
    # and independently locked package records remain visible.
    unique_explicit: dict[tuple[str, str, str, str], dict[str, str]] = {}
    for row in explicit:
        key = (row["item_id"], row["source_id"], row["source_role_field"], row["source_record_path"])
        unique_explicit[key] = row
    explicit = list(unique_explicit.values())
    explicit_header = list(explicit[0].keys()) if explicit else ["item_id", "source_id"]
    write_tsv(candidate / "materialization/explicit-n2-source-bindings.tsv", explicit_header, explicit)

    missing_sources = sorted({row["source_id"] for row in explicit if row["source_registered"] != "true"})
    missing_precedent_sources = sorted({row["source_id"] for row in precedent_bindings if row["source_id"] and row["source_registered"] != "true"})
    source_prefix = {
        "official_registry_path": rel(official_source_path),
        "official_registry_sha256": sha(official_bytes),
        "official_rows": len(official_rows),
        "candidate_registry_path": rel(candidate_sources_path),
        "candidate_registry_sha256": sha(candidate_bytes),
        "candidate_rows": len(source_rows),
        "candidate_bom_removed_for_prefix_check": candidate_bytes.startswith(b"\xef\xbb\xbf"),
        "official_row_values_are_exact_candidate_prefix": data_prefix,
        "official_raw_bytes_are_prefix_after_candidate_BOM": official_byte_prefix,
        "candidate_source_table_written_or_metadata_changed_by_this_job": False,
    }
    write_json(candidate / "materialization/source-registry-prefix-check.json", source_prefix)
    return {
        "source_rows": len(source_rows),
        "precedent_rows_bound": len(precedent_bindings),
        "explicit_n2_source_links": len(explicit),
        "unregistered_explicit_source_ids": missing_sources,
        "unregistered_precedent_source_ids": missing_precedent_sources,
        "official_source_prefix": source_prefix,
    }


def build_effective_open_masks(candidate: Path) -> dict[str, Any]:
    base_pending_path = candidate / "pending-successors.jsonl"
    pending = read_jsonl(base_pending_path)
    out: list[dict[str, Any]] = []
    source = rel(base_pending_path)
    for index, row in enumerate(pending, 1):
        scope = row.get("scope", "")
        if scope.startswith("DP / title-side"):
            out.append({
                "mask_id": "DP-title-remaining-outside-final-A",
                "source_pending_record": {"path": source, "line": index, "sha256": sha(base_pending_path.read_bytes())},
                "status": "only the precisely stated outside-scope interfaces remain open; final A consumed within its locked scope",
                "closed_by_locked_local_A": ["NOM-000332", "NOM-001716", "NOM-001718", "NOM-001719", "NOM-002583", "NOM-003305", "NOM-002471", "NOM-003165", "NOM-003069", "NOM-003178", "NOM-000705", "NOM-002369", "NOM-002383", "NOM-000649", "FORM6 exact fields and 287 routes"],
                "remaining_open_scope": ["AH410 / NOM-000410", "NOM-000693 institutional scope", "SU-000368 title interface"],
                "reason": "the final titles A explicitly leaves these out of scope; no other title interface remains masked by the earlier DP pending row",
            })
        elif scope.startswith("DQ / 0079 Loss root"):
            remaining = [field for field in row.get("fields", []) if "NOM-000952" not in field]
            out.append({
                "mask_id": "DQ-0079-loss-root-remaining",
                "source_pending_record": {"path": source, "line": index, "sha256": sha(base_pending_path.read_bytes())},
                "status": "尚待后继",
                "fields": remaining,
                "superseded_fields": [field for field in row.get("fields", []) if "NOM-000952" in field],
                "superseding_adjudication_id": "M3-realms-20261011-two-roots-final",
                "superseding_adjudication_sha256": SUPPLEMENTAL_LOCKS["data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/adjudication.md"],
                "reason": "only the NOM-000952 Loss mask was superseded; remaining nested-loss/use fields stay bounded and pending",
            })
        else:
            out.append({
                "mask_id": f"inherited-{index:02d}",
                "source_pending_record": {"path": source, "line": index, "sha256": sha(base_pending_path.read_bytes())},
                **row,
            })

    shared_path = candidate / "packages/0079/shared-root-pending.jsonl"
    for index, row in enumerate(read_jsonl(shared_path), 1):
        raw_ids = re.findall(r"NOM-\d{6}", str(row.get("item_id", "")))
        kept_ids = [item_id for item_id in raw_ids if item_id != "NOM-000952"]
        if raw_ids and not kept_ids:
            continue
        copy = dict(row)
        if raw_ids and len(kept_ids) != len(raw_ids):
            copy["item_id"] = "/".join(kept_ids)
        out.append({
            "mask_id": f"0079-shared-root-{index:03d}",
            "source_pending_record": {"path": rel(shared_path), "line": index, "sha256": sha(shared_path.read_bytes())},
            **copy,
        })

    out.extend([
        {
            "mask_id": "DP-techniques-chinese-notes",
            "status": "尚待后继; Chinese successor remains in flight and is not consumed",
            "fields": ["NOM-001224.notes", "NOM-001388.notes", "X1/X2 non-operative explanation boundary"],
            "source_pending_record": {"path": source, "line": next(i for i, row in enumerate(pending, 1) if row.get("scope", "").startswith("DP / techniques")), "sha256": sha(base_pending_path.read_bytes())},
        },
        {
            "mask_id": "DY-1370-1386-counter-review",
            "status": "C in progress; do not consume or bind",
            "item_ids": ["NOM-001370", "NOM-001386"],
            "source_note": "current task declaration; no in-flight job files read",
        },
        {
            "mask_id": "EA-older-title-carriers",
            "status": "bounded outside-scope carriers remain open",
            "scopes": ["AH410 / NOM-000410", "NOM-000693 institutional scope", "SU-000368 title interface"],
            "source_note": "final title A outside_scope_not_closed; no new English value inferred",
        },
    ])
    write_jsonl(candidate / "materialization/effective-open-masks.jsonl", out)
    return {
        "mask_rows": len(out),
        "NOM_000952_loss_mask_removed": True,
        "open_scopes": [
            "DN reserved 37 organization candidates: NOM-3359..NOM-3395, no English/FORM/owner assigned",
            "DP techniques Chinese notes: NOM-001224 and NOM-001388; X1/X2 limits",
            "DQ loss nesting: NOM-001283, NOM-001982, NOM-003276, NOM-003320",
            "DQ/DU Yuanshen fields and exact use routes",
            "DS artifact notes: NOM-001793 and NOM-002290",
            "DY NOM-001370/NOM-001386 counter-review in progress",
            "EA title carriers: AH410/NOM-000410, NOM-000693, SU-000368",
            "D9A4 source successor and DX/EB chain pending root-controlled M1/M2 binding",
        ],
        "no_inflight_job_payload_consumed": True,
    }


def build_table_differences(candidate: Path) -> dict[str, Any]:
    table_pairs = [
        ("nomenclature/items.tsv", "nomenclature/items.tsv", "item_id"),
        ("nomenclature/chinese-origins.tsv", "nomenclature/chinese-origins.tsv", "claim_id"),
        ("nomenclature/forms.tsv", "nomenclature/forms.tsv", "form_id"),
        ("nomenclature/name-analysis.tsv", "nomenclature/name-analysis.tsv", "name_analysis_id"),
        ("nomenclature/rendering-candidates.tsv", "nomenclature/rendering-candidates.tsv", "rendering_id"),
        ("nomenclature/english-precedents.tsv", "nomenclature/english-precedents.tsv", "precedent_id"),
        ("termbase/entities.tsv", "termbase/entities.tsv", "entity_id"),
        ("termbase/terms.tsv", "termbase/terms.tsv", "term_id"),
        ("termbase/aliases.tsv", "termbase/aliases.tsv", "alias_id"),
        ("termbase/relations.tsv", "termbase/relations.tsv", "relation_id"),
        ("termbase/term-variants.tsv", "termbase/term-variants.tsv", "term_variant_id"),
        ("research/sources.tsv", "research/sources.tsv", "source_id"),
    ]
    results: list[dict[str, Any]] = []
    for base_rel, candidate_rel, id_field in table_pairs:
        original_path = BASE / "candidate" / base_rel
        candidate_path = candidate / candidate_rel
        old_header, old_rows = read_tsv(original_path)
        new_header, new_rows = read_tsv(candidate_path)
        old_by_id = {row[id_field]: row for row in old_rows}
        new_by_id = {row[id_field]: row for row in new_rows}
        added = sorted(set(new_by_id) - set(old_by_id))
        removed = sorted(set(old_by_id) - set(new_by_id))
        changed: list[dict[str, Any]] = []
        for identifier in sorted(set(old_by_id) & set(new_by_id)):
            fields = [field for field in new_header if old_by_id[identifier].get(field, "") != new_by_id[identifier].get(field, "")]
            if fields:
                changed.append({"id": identifier, "changed_fields": fields})
        results.append({
            "table": base_rel,
            "id_field": id_field,
            "base_row_count": len(old_rows),
            "candidate_row_count": len(new_rows),
            "base_sha256": sha(original_path.read_bytes()),
            "candidate_sha256": sha(candidate_path.read_bytes()),
            "added_ids": added,
            "removed_ids": removed,
            "changed_existing_rows": changed,
            "header_unchanged": old_header == new_header,
        })
    out = {"status": "job-local candidate table diff against exact DV v7 base", "tables": results}
    write_json(candidate / "materialization/table-differences.json", out)
    return out


def run_standard_candidate_validators(candidate: Path) -> dict[str, Any]:
    sys.path.insert(0, str(ROOT / "scripts"))
    import novel_pipeline as pipeline

    config = pipeline.load_config()
    _raw, source_text, original_lines, _stats = pipeline.read_and_validate_baseline(config)
    records, _patch_log = pipeline.apply_patches(original_lines, config)
    corpus = pipeline.segment_corpus(records, original_lines, config)
    critical_text = "\r\n".join(row.text for row in records) + "\r\n"
    critical_hash = sha(critical_text.encode("utf-8"))
    if critical_hash != "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0":
        raise RuntimeError("standard validators did not load current official B571 source")
    nomenclature = pipeline.validate_nomenclature(
        corpus,
        critical_hash,
        nomenclature_dir=candidate / "nomenclature",
        manifest_path=candidate / "nomenclature/manifest.json",
        research_sources_path=candidate / "research/sources.tsv",
        receipt_path=ROOT / "data/governance/task-receipts.tsv",
        coverage_path=candidate / "nomenclature/n0-inventory-coverage.tsv",
        termbase_dir=candidate / "termbase",
        m2_snapshot_path=ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json",
    )
    termbase = pipeline.validate_termbase(
        config,
        corpus,
        source_text,
        original_lines,
        records,
        termbase_dir=candidate / "termbase",
    )
    return {
        "status": "standard validators run against unaccepted job-local candidate; no receipts written",
        "current_critical_sha256": critical_hash,
        "nomenclature": nomenclature,
        "termbase": termbase,
    }


def validation_summary_markdown(validation: dict[str, Any]) -> str:
    lines = [
        "# Standard candidate validation",
        "",
        "Candidate status: not formally accepted. No task receipts or official tables were written.",
        "",
        f"Current critical input: `{validation['current_critical_sha256']}`.",
        "",
    ]
    for name in ("nomenclature", "termbase"):
        result = validation[name]
        valid = result.get("valid", result.get("passed", False))
        errors = result.get("errors", [])
        warnings = result.get("warnings", [])
        lines.extend([
            f"## {name}",
            "",
            f"Valid flag: `{valid}`; errors: {len(errors)}; warnings: {len(warnings)}.",
            "",
        ])
        if errors:
            lines.append("Reported errors:")
            lines.extend(f"- {str(value)}" for value in errors[:80])
            lines.append("")
        if warnings:
            lines.append("Reported warnings:")
            lines.extend(f"- {str(value)}" for value in warnings[:80])
            lines.append("")
    return "\n".join(lines) + "\n"


def write_handoff(
    identity: dict[str, str], counts: dict[str, Any], output_summaries: dict[str, Any],
    candidate: Path, table_diff: dict[str, Any], validation: dict[str, Any],
) -> None:
    script_path = Path(__file__).resolve()
    diff_lines = []
    for row in table_diff["tables"]:
        if row["added_ids"] or row["removed_ids"] or row["changed_existing_rows"]:
            diff_lines.append(
                f"- `{row['table']}`: {row['base_row_count']} → {row['candidate_row_count']} rows; "
                f"added {len(row['added_ids'])}, removed {len(row['removed_ids'])}, "
                f"changed existing {len(row['changed_existing_rows'])}."
            )
    if not diff_lines:
        diff_lines.append("- No nomenclature or termbase rows changed.")
    text = [
        "# Job 03 candidate handoff",
        "",
        "This is one reproducible, job-local M3 English materialization candidate based on locked DV v7. It is not formally accepted and does not issue or imitate P/C/A receipts.",
        "",
        "## Identity and input locks",
        "",
        f"- This run's thread identity came from the first `thread.started` event in `{identity['source_path']}`: `{identity['thread_id']}`; first-line SHA-256 `{identity['first_line_sha256']}`.",
        f"- DV v7 delivery, handoff, input locks, reproducer and all 138 output hashes were verified by `{rel(script_path)}`.",
        f"- Current official source remains B571 (`{output_summaries['source_version']['current_official_versions']['critical_sha256']}`); D9A4 (`{output_summaries['source_version']['source_successor_candidate']['critical_sha256']}`) is a source candidate only.",
        "- The named DX P handoff is retained as a reference; EB counter-review is in progress and was not consumed. No M1/M2 successor acceptance or digest is asserted.",
        "",
        "## Materialized scope",
        "",
        f"- Selected English main forms: {counts['active_items']} / 3318 active objects; retired rows preserved: {counts['retired_rows']}.",
        f"- Existing package A membership links: {counts['package_membership_rows']} rows; M2 dossier links: {counts['m2_dossier_link_rows']}.",
        f"- 0079: {output_summaries['0079']['rendering_new_rows']} new REND rows, revised proposal REND-003601, {output_summaries['0079']['term_owner_rows']} term owners; actual-use map {output_summaries['0079']['actual_use_map_rows']} rows and projected occurrence-item links {output_summaries['0079']['actual_use_projection_rows']} rows.",
        f"- 0080: {output_summaries['0080_name_analysis']['rows_projected']} name-analysis rows projected; use-delta {output_summaries['0080_use']['use_delta_rows']} rows and coverage {output_summaries['0080_use']['coverage_rows']} rows linked.",
        f"- Rendering linkage: {output_summaries['rendering_linkage']['exact_or_explicit_links']} exact/explicit rows; {output_summaries['rendering_linkage']['gaps']} unresolved formal row links. See `candidate/materialization/rendering-linkage-gaps.tsv` and `single-field-limits.tsv`.",
        "- 0080 projection gap NOM-001452 keeps the exact selected form `Great Heavenly Venerable Song Tian`; REND-003252 and REND-003253 remain as shortlisted/rejected alternatives. No REND row was invented.",
        f"- Candidate source registry: {output_summaries['sources']['official_source_prefix']['candidate_rows']} rows; all {output_summaries['sources']['official_source_prefix']['official_rows']} official rows are the exact decoded prefix and exact raw-byte prefix is `{output_summaries['sources']['official_source_prefix']['official_raw_bytes_are_prefix_after_candidate_BOM']}`. No source metadata was edited.",
        f"- Open masks: {output_summaries['masks']['mask_rows']} effective records; NOM-000952's former Loss mask is superseded only by the final local realms A.",
        "",
        "## Table differences from DV v7",
        "",
        *diff_lines,
        "",
        "Detailed row-level changes are in `candidate/materialization/table-differences.json`; selected forms and exact source locators are in `candidate/nomenclature/english-selection-projection.tsv`.",
        "",
        "## Validation",
        "",
        "The standard nomenclature and termbase validators were run against this unaccepted candidate and current B571 input. Their complete output is in `candidate/materialization/validation.json`; the concise report is in `candidate/materialization/validation-summary.md`. Validator findings remain visible and have not been repaired by invented literary choices or receipts.",
        f"- Nomenclature validator errors: {len(validation['nomenclature'].get('errors', []))}; termbase validator errors: {len(validation['termbase'].get('errors', []))}. The report includes the inherited manifest/receipt findings, the 0079 proposed-term status findings, the retained 0080 projection gaps, and the pre-existing source-attachment discrepancy.",
        "",
        "## Reproduction",
        "",
        f"Run `{rel(script_path)}` from this job directory after removing only its prior own output directory `{OUT.relative_to(JOB).as_posix()}`. It rechecks every locked input and writes only under this job's `build/` directory.",
        f"Script SHA-256: `{sha(script_path.read_bytes())}`.",
        "",
    ]
    (OUT / "handoff.md").write_text("\n".join(text), encoding="utf-8")


def main() -> None:
    verify_base()
    identity = current_thread_identity()
    source_version = build_source_version_bindings()
    copy_locked_base()
    candidate = OUT / "candidate"
    encoding_normalizations = normalize_candidate_table_boms(candidate)
    overlay_locks = copy_locked_support(candidate)
    selections = parse_selection_sources()
    expected_counts = {
        "persons": 199, "species": 106, "organizations": 211,
        "artifacts": 316, "other": 129, "abilities": 171,
        "culture": 206, "techniques": 445, "titles": 343,
        "places": 369, "allusions": 174, "formations": 78,
        "measures": 18, "wanglin": 15, "materials": 146,
        "0078": 18, "0079": 94, "0080": 280,
    }
    package_counts = Counter(row["package"] for row in selections.values())
    for package, expected in expected_counts.items():
        actual = package_counts.get(package, 0)
        print(f"{package}: {actual}/{expected}")
        if actual != expected:
            raise RuntimeError(f"locked selection coverage count differs for {package}: {actual}/{expected}")
    if len(selections) != 3318:
        raise RuntimeError(f"active English main selection count differs from 3318: {len(selections)}")
    write_tsv(candidate / "nomenclature/english-selection-projection.tsv",
              ["item_id", "english_main", "package", "source_path", "source_line", "source_sha256", "source_locator"],
              sorted(selections.values(), key=lambda row: row["item_id"]))

    summary_0079 = materialize_0079(candidate, selections)
    summary_0080_name = apply_0080_name_analysis(candidate)
    summary_0080_use = build_use_projection_0080(candidate)
    summary_membership = build_membership_and_source_indexes(candidate, selections)
    summary_rendering = build_rendering_linkage(candidate, selections)
    retired_count = build_retired_destination_index(candidate)
    summary_sources = build_source_bindings(candidate, selections)
    summary_masks = build_effective_open_masks(candidate)
    table_diff = build_table_differences(candidate)

    write_json(candidate / "materialization/source-version-bindings.json", source_version)
    write_json(candidate / "materialization/execution-identity.json", {
        "role": "mechanical M3 candidate preparation and verification; not literary P/C/A",
        "thread_identity": identity,
        "candidate_status": "not formally accepted",
        "formal_receipt_written": False,
    })
    counts = {
        "active_items": len(selections),
        "retired_rows": retired_count,
        "package_membership_rows": summary_membership["package_membership_rows"],
        "m2_dossier_link_rows": summary_membership["m2_dossier_link_rows"],
    }
    summaries = {
        "0079": summary_0079,
        "0080_name_analysis": summary_0080_name,
        "0080_use": summary_0080_use,
        "membership": summary_membership,
        "rendering_linkage": summary_rendering,
        "sources": summary_sources,
        "masks": summary_masks,
        "source_version": source_version,
        "overlay_input_file_count": len(overlay_locks),
    }
    materialization_manifest = {
        "status": "reproducible candidate; not accepted",
        "construction_scope": "M3 English materialization only; current 3318 active objects and 20 retired-row destinations",
        "base": {
            "candidate_path": rel(BASE / "candidate"),
            "delivery_sha256": EXPECTED["delivery.md"],
            "handoff_locks_sha256": EXPECTED["handoff-locks.json"],
            "input_locks_sha256": EXPECTED["input-locks.json"],
            "reproducer_sha256": EXPECTED_REPRODUCER,
            "locked_output_hashes_verified": 138,
        },
        "task_identity": identity,
        "selection_category_counts": dict(package_counts),
        "counts": counts,
        "outputs": summaries,
        "candidate_encoding_normalizations": encoding_normalizations,
        "new_identifier_ranges": {
            "REND": ["REND-004265", "REND-004348"],
            "TERM": ["TERM-0761", "TERM-0788"],
            "ENT": [], "ENPR": [], "ALIAS": [], "TERMVAR": [],
            "reserved_unassigned_NOM": ["NOM-003359", "NOM-003395"],
        },
        "formal_acceptance": False,
        "formal_receipts_written": False,
        "M4_TP5_pilot_or_full_translation": False,
    }
    write_json(candidate / "materialization/m3-materialization-manifest.json", materialization_manifest)

    validation = run_standard_candidate_validators(candidate)
    write_json(candidate / "materialization/validation.json", validation)
    (candidate / "materialization/validation-summary.md").write_text(validation_summary_markdown(validation), encoding="utf-8")
    write_handoff(identity, counts, summaries, candidate, table_diff, validation)
    print(json.dumps({
        "candidate": rel(candidate),
        "active_items": len(selections),
        "retired_rows": retired_count,
        "rendering_linkage_gaps": summary_rendering["gaps"],
        "source_anchors_checked": source_version["0080_use_delta_rebinds"]["records"],
        "0080_F01_F05_anchors_checked": len(source_version["0080_F01_F05_rebinds"]["exact_use_records"]),
        "validation_nomenclature_errors": len(validation["nomenclature"].get("errors", [])),
        "validation_termbase_errors": len(validation["termbase"].get("errors", [])),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
