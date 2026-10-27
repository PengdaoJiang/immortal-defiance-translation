#!/usr/bin/env python3
"""Independent mechanical verification of FB's locked owner combination.

Reads only repository and FB input/output files. It never invokes the producer
writer and writes verification artifacts only beside this script.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path


JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
AUDIT = ROOT / "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build"
OUT = AUDIT / "candidate-combination"
EXPECTED = {
    "handoff.md": "C6570E75E403D046DF25422A78E44922A4AD799F3387BE0423F2789280DB2A8C",
    "reconciliation-report.md": "AB6C3A47AA9B023E3FFAC95079807340D79E88363AD4EAC0F2DBC0DCB3A49416",
    "input-locks.json": "AF2E5AA47112B70D8DDE159E6AE3B55640AFECB8B4F873C43463A6872E30FE3A",
    "output-locks.json": "4883559C0EA339A2606030069D8EDFE1C8E9A97384F222D106F2082E4E9BD4E3",
    "candidate-combination/output-locks.json": "4AB385BBCB54784765B29C4C00BE39F5D84D14A5943E124630372B3DCA6175CB",
    "prepare_candidate.py": "3E30C0AFCE06C447B7A21CADA0CAFEA1CE6A25B655F9A8D0E10009C8FC15136F",
}
EXPECTED_LOCKS = {
    "EX candidate lock": "201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182",
    "EX outer lock": "DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773",
    "EY01 lock": "0A9E95F1AE2FDBA2F1D84904138E8FFF2E3137D5BA1D02B182D4D0FE680AD574",
    "EY02 lock": "AF8319345656985DFD4480F4AA6FB148CB590A35C0D55528E77B6B381C0FBB7D",
    "EY03 lock": "FDF560E088121B0C7E11B17685A92E1A39D630C81440E0CE967EA2161FF5B16E",
    "EY04 lock": "B82698E5B39352D1CAA594FB66C640DD652E0B215F0D76FBDF81454734A51DD8",
    "FA lock": "2760A070D20AF26BBAD3A8FC97C5C2BF016778D590CCF9FB29076534E7993CA4",
    "EZ report": "1FED153ACA53B75068BCCEC9377CB3BFA37397189F392BD869E361966CAB0C39",
    "EZ groups": "8DD8DF1EA178E7B17D56DC0D5575D5FA148D7DA3D00D11B2ADD2516BFC9F21BE",
}
AGENTS_SHA256 = "94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_tsv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def record_issue(issues, kind, location, expected, actual):
    if expected != actual:
        issues.append({"kind": kind, "location": str(location), "expected": expected, "actual": actual})


issues = []
verified_files = []
startup_path = JOB / "stdout.jsonl"
startup_events = []
if startup_path.is_file():
    for line in startup_path.read_text(encoding="utf-8-sig").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "thread.started":
            startup_events.append(event)
auditor_thread_id = startup_events[0].get("thread_id", "") if len(startup_events) == 1 else ""
record_issue(issues, "current_thread_identity_from_thread.started", "stdout.jsonl", 1, len(startup_events))
result = {
    "schema_version": 1,
    "status": "running",
    "auditor_thread_id": auditor_thread_id,
    "scope": "mechanical comparison of FB candidate against locked EX base and listed frozen inputs",
}

# Fixed handoff materials and hashes from the dispatch.
for rel, expected in EXPECTED.items():
    path = AUDIT / rel
    actual = sha_file(path) if path.is_file() else "MISSING"
    record_issue(issues, "dispatch_file_sha256", rel, expected, actual)
    verified_files.append({"set": "dispatch", "path": rel, "sha256": actual,
                           "bytes": path.stat().st_size if path.is_file() else -1,
                           "expected_sha256": expected, "status": "match" if actual == expected else "mismatch"})
agents_path = ROOT / "AGENTS.md"
agents_actual = sha_file(agents_path) if agents_path.is_file() else "MISSING"
record_issue(issues, "workspace_AGENTS_sha256", "AGENTS.md", AGENTS_SHA256, agents_actual)
verified_files.append({"set": "workspace instruction", "path": "AGENTS.md", "sha256": agents_actual,
                       "bytes": agents_path.stat().st_size if agents_path.is_file() else -1,
                       "expected_sha256": AGENTS_SHA256, "status": "match" if agents_actual == AGENTS_SHA256 else "mismatch"})

input_lock = load_json(AUDIT / "input-locks.json")
record_issue(issues, "expected_input_lock_manifest", "expected_lock_digests", EXPECTED_LOCKS,
             input_lock.get("expected_lock_digests"))

# Rehash every unique file in the frozen EX/EY/FA/EZ input closure.
for entry in input_lock.get("verified_unique_files", []):
    rel = entry["path"]
    path = ROOT / Path(rel)
    if not path.is_file():
        actual_hash, actual_bytes = "MISSING", -1
    else:
        actual_hash, actual_bytes = sha_file(path), path.stat().st_size
    record_issue(issues, "locked_input_sha256", rel, entry["sha256"].upper(), actual_hash)
    record_issue(issues, "locked_input_bytes", rel, entry["bytes"], actual_bytes)
    verified_files.append({"set": "input", "path": rel, "sha256": actual_hash,
                           "bytes": actual_bytes, "expected_sha256": entry["sha256"].upper(),
                           "status": "match" if actual_hash == entry["sha256"].upper() and actual_bytes == entry["bytes"] else "mismatch"})

# Re-open and verify every named input lock against its own exact lock digest and all member files.
input_locks_by_name = {}
for meta in input_lock.get("verified_lock_files", []):
    lock_path = ROOT / Path(meta["lock_file"])
    lock_hash = sha_file(lock_path) if lock_path.is_file() else "MISSING"
    record_issue(issues, "input_lock_sha256", meta["name"], meta["lock_sha256"].upper(), lock_hash)
    lock = load_json(lock_path) if lock_path.is_file() else {}
    verified_files.append({"set": "named input lock", "path": meta["lock_file"], "sha256": lock_hash,
                           "bytes": lock_path.stat().st_size if lock_path.is_file() else -1,
                           "expected_sha256": meta["lock_sha256"].upper(), "status": "match" if lock_hash == meta["lock_sha256"].upper() else "mismatch"})
    files = lock.get("files", [])
    record_issue(issues, "input_lock_file_count", meta["name"], meta["file_count"], len(files))
    input_locks_by_name[meta["name"]] = (meta, lock)
    lock_root = ROOT / Path(meta["root"])
    for entry in files:
        rel = entry["path"]
        file_path = lock_root / Path(rel)
        actual_hash = sha_file(file_path) if file_path.is_file() else "MISSING"
        actual_bytes = file_path.stat().st_size if file_path.is_file() else -1
        record_issue(issues, "input_member_sha256", f'{meta["name"]}:{rel}', entry["sha256"].upper(), actual_hash)
        record_issue(issues, "input_member_bytes", f'{meta["name"]}:{rel}', entry["bytes"], actual_bytes)

# Independently validate both FB output locks and every listed payload file.
outer_lock_path = AUDIT / "output-locks.json"
candidate_lock_path = OUT / "output-locks.json"
outer_lock = load_json(outer_lock_path)
candidate_lock = load_json(candidate_lock_path)
for set_name, path in (("FB outer lock", outer_lock_path), ("FB candidate lock", candidate_lock_path)):
    actual_hash = sha_file(path)
    expected_hash = EXPECTED["output-locks.json"] if set_name == "FB outer lock" else EXPECTED["candidate-combination/output-locks.json"]
    verified_files.append({"set": set_name, "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                           "sha256": actual_hash, "bytes": path.stat().st_size,
                           "expected_sha256": expected_hash, "status": "match" if actual_hash == expected_hash else "mismatch"})
record_issue(issues, "outer_output_file_count", "output-locks.json", 549, outer_lock.get("file_count"))
record_issue(issues, "candidate_output_file_count", "candidate-combination/output-locks.json", 544, candidate_lock.get("file_count"))

def verify_output_manifest(lock, lock_root, set_name):
    expected_paths = set()
    for entry in lock.get("files", []):
        rel = entry["path"]
        expected_paths.add(rel.replace("\\", "/"))
        path = lock_root / Path(rel)
        actual_hash = sha_file(path) if path.is_file() else "MISSING"
        actual_bytes = path.stat().st_size if path.is_file() else -1
        record_issue(issues, f"{set_name}_sha256", rel, entry["sha256"].upper(), actual_hash)
        record_issue(issues, f"{set_name}_bytes", rel, entry["bytes"], actual_bytes)
        verified_files.append({"set": set_name, "path": rel, "sha256": actual_hash,
                               "bytes": actual_bytes, "expected_sha256": entry["sha256"].upper(),
                               "status": "match" if actual_hash == entry["sha256"].upper() and actual_bytes == entry["bytes"] else "mismatch"})
    return expected_paths

outer_paths = verify_output_manifest(outer_lock, AUDIT, "FB outer output")
candidate_paths = verify_output_manifest(candidate_lock, OUT, "FB candidate")
actual_outer_paths = {p.relative_to(AUDIT).as_posix() for p in AUDIT.rglob("*") if p.is_file() and p != outer_lock_path}
actual_candidate_paths = {p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file() and p != candidate_lock_path}
record_issue(issues, "outer_output_tree_exact", "build/", sorted(outer_paths), sorted(actual_outer_paths))
record_issue(issues, "candidate_output_tree_exact", "candidate-combination/", sorted(candidate_paths), sorted(actual_candidate_paths))

# The base and candidate have parallel relative file names under their respective roots.
base_meta, base_lock = input_locks_by_name["EX candidate lock"]
base_root = ROOT / Path(base_meta["root"])
base_map = {entry["path"].replace("\\", "/"): entry for entry in base_lock.get("files", [])}
candidate_map = {entry["path"].replace("\\", "/"): entry for entry in candidate_lock.get("files", [])}
diff_rows = []
for rel in sorted(set(base_map) | set(candidate_map)):
    b, c = base_map.get(rel), candidate_map.get(rel)
    if b is None:
        state = "added"
    elif c is None:
        state = "removed"
    elif (b["sha256"].upper(), b["bytes"]) != (c["sha256"].upper(), c["bytes"]):
        state = "changed"
    else:
        state = "unchanged"
    diff_rows.append({"path": rel, "state": state,
                      "base_sha256": b["sha256"].upper() if b else "",
                      "candidate_sha256": c["sha256"].upper() if c else "",
                      "base_bytes": b["bytes"] if b else "",
                      "candidate_bytes": c["bytes"] if c else ""})
diff_counts = Counter(row["state"] for row in diff_rows)
record_issue(issues, "candidate_diff_counts", "EX candidate -> FB candidate",
             {"unchanged": 491, "changed": 10, "added": 43}, dict(sorted(diff_counts.items())))

# Targeted owner-ID table invariants, without choosing or adjudicating values.
owner_rows = read_tsv(OUT / "materialization/owner-id-map.tsv")
owner_keys = [(r.get("local_owner_key", ""), r.get("item_id", "")) for r in owner_rows]
record_issue(issues, "owner_row_count", "materialization/owner-id-map.tsv", 1236, len(owner_rows))
record_issue(issues, "unique_local_owner_item_pairs", "materialization/owner-id-map.tsv", 1236, len(set(owner_keys)))
package_counts = Counter(r.get("source_package", "") for r in owner_rows)
record_issue(issues, "owner_package_counts", "materialization/owner-id-map.tsv",
             {"EY01": 426, "EY02": 399, "EY03": 85, "EY04": 326}, dict(sorted(package_counts.items())))
unallocated = [r for r in owner_rows if not r.get("candidate_standard_id", "").strip()]
record_issue(issues, "unallocated_owner_rows", "materialization/owner-id-map.tsv", 4, len(unallocated))
record_issue(issues, "unallocated_category_interfaces", "materialization/owner-id-map.tsv",
             ["NOM-000929", "NOM-001934", "NOM-002134", "NOM-002989"],
             sorted(r.get("item_id", "") for r in unallocated))
entity_ids = sorted(r["candidate_standard_id"] for r in owner_rows if r.get("owner_table") == "entities" and r.get("candidate_standard_id"))
term_ids = sorted(r["candidate_standard_id"] for r in owner_rows if r.get("owner_table") == "terms" and r.get("candidate_standard_id"))
record_issue(issues, "entity_id_count", "materialization/owner-id-map.tsv", 546, len(entity_ids))
record_issue(issues, "term_id_count", "materialization/owner-id-map.tsv", 686, len(term_ids))
record_issue(issues, "allocated_id_uniqueness", "materialization/owner-id-map.tsv", len(entity_ids)+len(term_ids), len(set(entity_ids+term_ids)))
record_issue(issues, "entity_id_range", "materialization/owner-id-map.tsv", ["ENT-1012", "ENT-1557"],
             [entity_ids[0] if entity_ids else "", entity_ids[-1] if entity_ids else ""])
record_issue(issues, "term_id_range", "materialization/owner-id-map.tsv", ["TERM-1310", "TERM-1995"],
             [term_ids[0] if term_ids else "", term_ids[-1] if term_ids else ""])
record_issue(issues, "all_allocated_rows_provisional", "materialization/owner-id-map.tsv", True,
             all("provisional" in r.get("allocation_state", "").lower() for r in owner_rows if r.get("candidate_standard_id")))

# Existing English holds remain separate from current selection surfaces.
holds_path = OUT / "materialization/owner-english-field-holds.jsonl"
hold_rows = [json.loads(line) for line in holds_path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
record_issue(issues, "english_hold_count", "materialization/owner-english-field-holds.jsonl", 24, len(hold_rows))
hold_owner_blanks = []
for hold in hold_rows:
    item = hold.get("item_id", "")
    field = hold.get("field", "")
    corresponding = [r for r in owner_rows if r.get("item_id") == item]
    field_map = {"en_preferred": "en_preferred_candidate", "en_preferred interface": "en_preferred_candidate"}
    map_field = field_map.get(field)
    values = [r.get(map_field, "") for r in corresponding] if map_field else []
    hold_owner_blanks.append({"item_id": item, "field": field, "owner_rows": len(corresponding),
                             "candidate_field": map_field, "candidate_values": values,
                             "blank": bool(corresponding) and all(not v.strip() for v in values)})


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def rows_by_id(rows, field):
    grouped = {}
    for row in rows:
        grouped.setdefault(row.get(field, ""), []).append(row)
    return grouped


def normalized_json(row, drop_fields=()):
    return json.dumps({k: v for k, v in row.items() if k not in drop_fields}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


# Each owner row must point to the exact locked source row and to one unique source position.
source_rows_cache = {}
source_line_positions = []
source_pinyin_prefilled = 0
for row in owner_rows:
    source_rel = row.get("local_source_path", "")
    source_path = ROOT / Path(source_rel)
    line_no = int(row.get("local_source_line") or 0)
    if source_rel not in source_rows_cache:
        try:
            source_rows_cache[source_rel] = read_tsv(source_path)
        except Exception as exc:
            source_rows_cache[source_rel] = []
            issues.append({"kind": "owner_source_table_read", "location": source_rel, "expected": "readable locked TSV", "actual": str(exc)})
    source_table_rows = source_rows_cache[source_rel]
    raw_lines = source_path.read_bytes().splitlines(keepends=True) if source_path.is_file() else []
    if not source_path.is_file():
        actual_row_digest = "MISSING"
        source_row = {}
    elif line_no < 2 or line_no > len(raw_lines):
        actual_row_digest = "OUT_OF_RANGE"
        source_row = {}
    else:
        actual_row_digest = sha(raw_lines[line_no - 1].rstrip(b"\r\n"))
        source_index = line_no - 2
        source_row = source_table_rows[source_index] if source_index < len(source_table_rows) else {}
    record_issue(issues, "owner_source_file_sha256", row.get("local_owner_key"),
                 row.get("local_source_file_sha256", "").upper(), sha_file(source_path) if source_path.is_file() else "MISSING")
    record_issue(issues, "owner_source_row_sha256", row.get("local_owner_key"),
                 row.get("local_source_row_sha256", "").upper(), actual_row_digest)
    if source_row.get("item_id"):
        record_issue(issues, "owner_source_item_id", row.get("local_owner_key"), row.get("item_id"), source_row.get("item_id"))
    source_line_positions.append((source_rel, line_no))
    row["_audited_source_row"] = source_row
    if row.get("source_package") in {"EY01", "EY04"} and source_row.get("pinyin", "").strip():
        source_pinyin_prefilled += 1
record_issue(issues, "unique_owner_source_rows", "owner-id-map.tsv", len(owner_rows), len(set(source_line_positions)))

# Actual new standard rows must correspond to their local source row and to the provisional map.
base_entities = read_tsv(base_root / "termbase/entities.tsv")
base_terms = read_tsv(base_root / "termbase/terms.tsv")
candidate_entities = read_tsv(OUT / "termbase/entities.tsv")
candidate_terms = read_tsv(OUT / "termbase/terms.tsv")
base_entity_by_id = {r["entity_id"]: r for r in base_entities}
base_term_by_id = {r["term_id"]: r for r in base_terms}
candidate_entity_by_id = {r["entity_id"]: r for r in candidate_entities}
candidate_term_by_id = {r["term_id"]: r for r in candidate_terms}
record_issue(issues, "EX_entity_max_id", "termbase/entities.tsv", "ENT-1011",
             max((r["entity_id"] for r in base_entities), key=lambda x: int(x.split("-")[1])))
record_issue(issues, "EX_term_max_id", "termbase/terms.tsv", "TERM-1309",
             max((r["term_id"] for r in base_terms), key=lambda x: int(x.split("-")[1])))
record_issue(issues, "candidate_entity_unique_ids", "termbase/entities.tsv", len(candidate_entities), len(candidate_entity_by_id))
record_issue(issues, "candidate_term_unique_ids", "termbase/terms.tsv", len(candidate_terms), len(candidate_term_by_id))
new_entity_ids = set(candidate_entity_by_id) - set(base_entity_by_id)
new_term_ids = set(candidate_term_by_id) - set(base_term_by_id)
expected_entity_ids = {f"ENT-{n:04d}" for n in range(1012, 1558)}
expected_term_ids = {f"TERM-{n:04d}" for n in range(1310, 1996)}
record_issue(issues, "new_entity_id_range_exact", "termbase/entities.tsv", sorted(expected_entity_ids), sorted(new_entity_ids))
record_issue(issues, "new_term_id_range_exact", "termbase/terms.tsv", sorted(expected_term_ids), sorted(new_term_ids))
map_entity_ids = {r.get("candidate_standard_id", "") for r in owner_rows if r.get("owner_table") == "entities" and r.get("candidate_standard_id")}
map_term_ids = {r.get("candidate_standard_id", "") for r in owner_rows if r.get("owner_table") == "terms" and r.get("candidate_standard_id")}
record_issue(issues, "owner_map_entity_ids_match_new_table_rows", "materialization/owner-id-map.tsv", sorted(new_entity_ids), sorted(map_entity_ids))
record_issue(issues, "owner_map_term_ids_match_new_table_rows", "materialization/owner-id-map.tsv", sorted(new_term_ids), sorted(map_term_ids))
owner_by_item = {}
owner_by_key = {}
for row in owner_rows:
    owner_by_item.setdefault(row.get("item_id", ""), []).append(row)
    owner_by_key[row.get("local_owner_key", "")] = row
for row in owner_rows:
    source_row = row.get("_audited_source_row", {})
    standard_id = row.get("candidate_standard_id", "")
    if not standard_id:
        continue
    table = candidate_entity_by_id if row.get("owner_table") == "entities" else candidate_term_by_id
    actual = table.get(standard_id)
    record_issue(issues, "allocated_owner_row_present", row.get("local_owner_key"), True, actual is not None)
    if actual is None:
        continue
    id_field = "entity_id" if row.get("owner_table") == "entities" else "term_id"
    record_issue(issues, "allocated_owner_status", standard_id, "provisional", actual.get("status"))
    field_map = {
        "zh_canonical": "zh_canonical" if row.get("owner_table") == "entities" else "zh",
        "pinyin": "pinyin_candidate",
        "category": "category_candidate",
        "en_preferred": "en_preferred_candidate",
    }
    for destination_field, map_field in field_map.items():
        if destination_field in actual and map_field in row:
            record_issue(issues, "allocated_owner_field", f"{standard_id}:{destination_field}", row.get(map_field, ""), actual.get(destination_field, ""))
    source_to_target = {"zh_canonical": "zh_canonical", "zh": "zh", "first_source_unit": "first_source_unit",
                        "description": "description", "notes": "notes", "en_forbidden": "en_forbidden",
                        "definition_or_scope": "definition_or_scope", "evidence": "evidence"}
    for source_field, destination_field in source_to_target.items():
        if source_field in source_row and destination_field in actual:
            record_issue(issues, "allocated_owner_source_field", f"{standard_id}:{destination_field}",
                         source_row.get(source_field, ""), actual.get(destination_field, ""))

# All pre-existing owner rows, source histories and fixed rendering IDs remain as in EX,
# except the exact EY03 pinyin/category deltas recorded below.
record_issue(issues, "old_entity_rows_unchanged", "termbase/entities.tsv", True,
             all(candidate_entity_by_id.get(k) == v for k, v in base_entity_by_id.items()))
delta_rows = read_tsv(OUT / "materialization/owner-existing-term-field-deltas.tsv")
ey03_delta_source = ROOT / "build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-03/build/existing-term-field-deltas.tsv"
record_issue(issues, "EY03_delta_copy_sha256", "materialization/owner-existing-term-field-deltas.tsv",
             sha_file(ey03_delta_source), sha_file(OUT / "materialization/owner-existing-term-field-deltas.tsv"))
record_issue(issues, "EY03_delta_row_count", "materialization/owner-existing-term-field-deltas.tsv", 652, len(delta_rows))
delta_counts = Counter(r.get("field", "") for r in delta_rows)
record_issue(issues, "EY03_delta_field_counts", "materialization/owner-existing-term-field-deltas.tsv",
             {"pinyin": 520, "category": 132}, dict(sorted(delta_counts.items())))
delta_by_term_field = {}
for delta in delta_rows:
    key = (delta["term_id"], delta["field"])
    if key in delta_by_term_field:
        issues.append({"kind": "duplicate_term_delta", "location": str(key), "expected": "one row", "actual": "duplicate"})
    delta_by_term_field[key] = delta
record_issue(issues, "EY03_delta_distinct_terms", "materialization/owner-existing-term-field-deltas.tsv", 520,
             len({r["term_id"] for r in delta_rows}))
record_issue(issues, "EY03_delta_categories", "materialization/owner-existing-term-field-deltas.tsv", {"pinyin", "category"}, set(delta_counts))
for term_id, before in base_term_by_id.items():
    after = candidate_term_by_id.get(term_id)
    record_issue(issues, "old_term_row_present", term_id, True, after is not None)
    if after is None:
        continue
    for field, old_value in before.items():
        new_value = after.get(field)
        delta = delta_by_term_field.get((term_id, field))
        if delta:
            record_issue(issues, "term_delta_before_matches_EX", f"{term_id}:{field}", delta["before"], old_value)
            record_issue(issues, "term_delta_after_matches_candidate", f"{term_id}:{field}", delta["after_draft"], new_value)
        else:
            record_issue(issues, "old_term_unchanged_outside_deltas", f"{term_id}:{field}", old_value, new_value)
record_issue(issues, "TERM-1284_pinyin_stays_blank", "termbase/terms.tsv", "", candidate_term_by_id.get("TERM-1284", {}).get("pinyin"))
fixed_term_ids = {f"TERM-{n:04d}" for n in range(789, 1310)}
record_issue(issues, "fixed_TERM_range_exact", "termbase/terms.tsv", sorted(fixed_term_ids),
             sorted(t for t in candidate_term_by_id if t in fixed_term_ids))

# Reconcile the 652 exact deltas to the EX pending-field state: 132 category holds
# and 520 pinyin fields clear, with TERM-1284/pinyin the sole remaining pending field.
parent_category_holds = read_tsv(OUT / "materialization/parent-field-states/owner-category-holds.tsv")
current_category_holds = read_tsv(OUT / "materialization/owner-category-holds.tsv")
parent_category_keys = {(r["term_id"], r["item_id"], r["field"]) for r in parent_category_holds}
category_delta_keys = {(r["term_id"], r["item_id"], r["field"]) for r in delta_rows if r.get("field") == "category"}
record_issue(issues, "old_category_holds_match_exact_EY03_deltas", "owner-category-holds.tsv",
             sorted(parent_category_keys), sorted(category_delta_keys))
record_issue(issues, "current_category_holds_empty_after_exact_deltas", "owner-category-holds.tsv", 0, len(current_category_holds))
parent_pending = read_tsv(OUT / "materialization/parent-field-states/pending-term-fields.tsv")
current_pending = read_tsv(OUT / "materialization/pending-term-fields.tsv")
def expand_pending(rows):
    return {(r["term_id"], field) for r in rows for field in r.get("fields_pending", "").split(";") if field}
old_pending_fields = expand_pending(parent_pending)
current_pending_fields = expand_pending(current_pending)
delta_field_keys = {(r["term_id"], r["field"]) for r in delta_rows}
record_issue(issues, "pending_fields_equal_EX_minus_exact_deltas", "pending-term-fields.tsv",
             sorted(old_pending_fields - delta_field_keys), sorted(current_pending_fields))
record_issue(issues, "only_TERM1284_pinyin_remains_pending", "pending-term-fields.tsv",
             [("TERM-1284", "pinyin")], sorted(current_pending_fields))

# FA's 626 blank fills are consumed exactly; already populated values stay unchanged.
fa_diff = read_tsv(OUT / "materialization/owner-preparation-sources/FA-pinyin-diff.tsv")
fa_by_item = {r.get("item_id", ""): r for r in fa_diff}
record_issue(issues, "FA_pinyin_diff_count", "FA-pinyin-diff.tsv", 626, len(fa_diff))
record_issue(issues, "FA_pinyin_diff_unique_items", "FA-pinyin-diff.tsv", 626, len(fa_by_item))
for row in owner_rows:
    source_row = row.get("_audited_source_row", {})
    fa = fa_by_item.get(row.get("item_id", ""))
    source_pinyin = source_row.get("pinyin", "")
    mapped_pinyin = row.get("pinyin_candidate", "")
    if fa:
        record_issue(issues, "FA_before_blank", row.get("item_id"), "", fa.get("pinyin_before", ""))
        record_issue(issues, "FA_source_blank", row.get("item_id"), "", source_pinyin)
        record_issue(issues, "FA_after_owner_map", row.get("item_id"), fa.get("pinyin_after", ""), mapped_pinyin)
        record_issue(issues, "FA_state_attached", row.get("item_id"), True, "FA" in row.get("pinyin_state", ""))
    elif row.get("source_package") in {"EY01", "EY04"}:
        record_issue(issues, "prefilled_pinyin_unchanged", row.get("item_id"), source_pinyin, mapped_pinyin)
record_issue(issues, "prefilled_pinyin_count", "owner-id-map.tsv", 126, source_pinyin_prefilled)
fa_values = [r.get("pinyin_after", "") for r in fa_diff]
record_issue(issues, "4876_is_preserved_as_text", "FA-pinyin-diff.tsv", True,
             any(value == "4876" and isinstance(value, str) for value in fa_values))
reading_limits = OUT / "materialization/owner-preparation-sources/FA-reading-limits.md"
reading_text = reading_limits.read_text(encoding="utf-8-sig").casefold()
for reading in ("wu dong chan", "ca gu", "pu nan zi", "4876"):
    record_issue(issues, "FA_reading_limit_text_retained", reading, True, reading in reading_text)

# Four unresolved category interfaces retain full local payloads and no allocated ID.
unallocated_rows = read_jsonl(OUT / "materialization/unallocated-owner-drafts.jsonl")
record_issue(issues, "unallocated_full_draft_count", "materialization/unallocated-owner-drafts.jsonl", 4, len(unallocated_rows))
record_issue(issues, "unallocated_full_draft_keys", "materialization/unallocated-owner-drafts.jsonl",
             sorted(r.get("item_id", "") for r in unallocated), sorted(r.get("item_id", "") for r in unallocated_rows))
for draft in unallocated_rows:
    record_issue(issues, "unallocated_category_blank", draft.get("item_id"), "", draft.get("category_candidate", ""))
    record_issue(issues, "unallocated_prepared_category_blank", draft.get("item_id"), "", draft.get("prepared_row", {}).get("category", ""))
    record_issue(issues, "unallocated_id_blank", draft.get("item_id"), "", draft.get("candidate_standard_id", ""))
    record_issue(issues, "unallocated_prepared_row_retained", draft.get("item_id"), True, bool(draft.get("prepared_row")))
    expected_fields = ({"entity_id", "zh_canonical", "pinyin", "category", "en_preferred", "status", "first_source_unit", "description", "notes"}
                       if draft.get("owner_table") == "entities" else
                       {"term_id", "zh", "pinyin", "category", "en_preferred", "en_forbidden", "status", "first_source_unit", "definition_or_scope", "evidence", "notes"})
    record_issue(issues, "unallocated_full_prepared_schema", draft.get("item_id"), sorted(expected_fields), sorted(draft.get("prepared_row", {})))
    unallocated_owner = owner_by_key.get(draft.get("local_owner_key", ""), {})
    unallocated_source_row = unallocated_owner.get("_audited_source_row", {})
    for field in expected_fields - {"pinyin"}:
        if field in unallocated_source_row:
            record_issue(issues, "unallocated_prepared_source_value", f'{draft.get("item_id")}:{field}',
                         unallocated_source_row.get(field, ""), draft.get("prepared_row", {}).get(field, ""))
    if unallocated_owner:
        record_issue(issues, "unallocated_prepared_pinyin", draft.get("item_id"), unallocated_owner.get("pinyin_candidate", ""),
                     draft.get("prepared_row", {}).get("pinyin", ""))
items_rows = read_tsv(OUT / "nomenclature/items.tsv")
item_ids = {r.get("item_id", "") for r in items_rows}
reserved_org_ids = {f"NOM-{n:06d}" for n in range(3359, 3396)}
record_issue(issues, "37_reserved_organization_items_absent", "nomenclature/items.tsv", [], sorted(item_ids & reserved_org_ids))
record_issue(issues, "items_table_unchanged_from_EX", "nomenclature/items.tsv", True,
             sha_file(OUT / "nomenclature/items.tsv") == sha_file(base_root / "nomenclature/items.tsv"))
renderings_base = read_tsv(base_root / "nomenclature/rendering-candidates.tsv")
renderings_candidate = read_tsv(OUT / "nomenclature/rendering-candidates.tsv")
fixed_renderings_base = {r["rendering_id"]: r for r in renderings_base if 4349 <= int(r["rendering_id"].split("-")[1]) <= 6969}
fixed_renderings_candidate = {r["rendering_id"]: r for r in renderings_candidate if 4349 <= int(r["rendering_id"].split("-")[1]) <= 6969}
record_issue(issues, "fixed_REND_count", "nomenclature/rendering-candidates.tsv", 2621, len(fixed_renderings_candidate))
record_issue(issues, "fixed_REND_mapping_unchanged", "nomenclature/rendering-candidates.tsv", fixed_renderings_base, fixed_renderings_candidate)
for preserved_rel in ("termbase/aliases.tsv", "termbase/term-variants.tsv", "termbase/relations.tsv", "nomenclature/items.tsv", "nomenclature/rendering-candidates.tsv"):
    record_issue(issues, "historical_table_unchanged", preserved_rel, sha_file(base_root / preserved_rel), sha_file(OUT / preserved_rel))

# The three current-selection surfaces may gain owner IDs only. All other values,
# including EX corrections and nested raw source records, must stay byte-equivalent as data.
selection_paths = [
    "nomenclature/english-main-selections.tsv",
    "materialization/english-main-selections.jsonl",
    "materialization/english-main-selections-with-source-payloads.jsonl",
]
selection_indexes = {}
new_owner_ids_by_item = {}
for item, rows in owner_by_item.items():
    ids = {r.get("candidate_standard_id", "") for r in rows if r.get("candidate_standard_id")}
    if ids:
        new_owner_ids_by_item[item] = ids
surface_counts = {}
surface_values_by_item = {}
selection_english_by_item = {}
for rel in selection_paths:
    base_path = base_root / rel
    candidate_path = OUT / rel
    if rel.endswith(".tsv"):
        old_rows, new_rows = read_tsv(base_path), read_tsv(candidate_path)
        old_by = {r["item_id"]: r for r in old_rows}
        new_by = {r["item_id"]: r for r in new_rows}
        record_issue(issues, "selection_surface_item_set", rel, sorted(old_by), sorted(new_by))
        changed_owner_links = 0
        for item, old in old_by.items():
            new = new_by.get(item, {})
            old_rest = {k: v for k, v in old.items() if k != "standard_owner_id"}
            new_rest = {k: v for k, v in new.items() if k != "standard_owner_id"}
            record_issue(issues, "selection_surface_non_owner_fields_unchanged", f"{rel}:{item}", old_rest, new_rest)
            if old.get("standard_owner_id", ""):
                record_issue(issues, "existing_selection_owner_not_rewritten", f"{rel}:{item}", old["standard_owner_id"], new.get("standard_owner_id", ""))
            elif new.get("standard_owner_id", ""):
                changed_owner_links += 1
                record_issue(issues, "new_selection_owner_has_local_owner", f"{rel}:{item}", True,
                             new.get("standard_owner_id") in new_owner_ids_by_item.get(item, set()))
        surface_counts[rel] = {"items": len(new_rows), "new_owner_ids": changed_owner_links}
        surface_values_by_item[rel] = {item: row.get("standard_owner_id", "") for item, row in new_by.items()}
        selection_english_by_item[rel] = {item: row.get("english_main", "") for item, row in new_by.items()}
    else:
        old_rows, new_rows = read_jsonl(base_path), read_jsonl(candidate_path)
        old_by, new_by = rows_by_id(old_rows, "item_id"), rows_by_id(new_rows, "item_id")
        record_issue(issues, "selection_surface_item_set", rel, sorted(old_by), sorted(new_by))
        changed_owner_links = 0
        for item, old_group in old_by.items():
            new_group = new_by.get(item, [])
            record_issue(issues, "selection_surface_row_multiplicity", f"{rel}:{item}", len(old_group), len(new_group))
            old_norms = sorted(normalized_json(r, ("standard_owner_id", "standard_owner_id_before_combination")) for r in old_group)
            new_norms = sorted(normalized_json(r, ("standard_owner_id", "standard_owner_id_before_combination")) for r in new_group)
            record_issue(issues, "selection_surface_non_owner_fields_unchanged", f"{rel}:{item}", old_norms, new_norms)
            old_values = sorted(r.get("standard_owner_id", "") for r in old_group)
            for new in new_group:
                expected_before = old_group[0].get("standard_owner_id_before_combination", "") if len(old_group) == 1 else old_values
                record_issue(issues, "selection_history_owner_before", f"{rel}:{item}", expected_before,
                             new.get("standard_owner_id_before_combination", old_values[0] if len(old_values)==1 else old_values))
                prior = old_group[0].get("standard_owner_id", "") if old_group else ""
                if prior:
                    record_issue(issues, "existing_selection_owner_not_rewritten", f"{rel}:{item}", prior, new.get("standard_owner_id", ""))
                elif new.get("standard_owner_id", ""):
                    changed_owner_links += 1
                    record_issue(issues, "new_selection_owner_has_local_owner", f"{rel}:{item}", True,
                                 new.get("standard_owner_id") in new_owner_ids_by_item.get(item, set()))
        surface_counts[rel] = {"items": len(new_rows), "new_owner_ids": changed_owner_links}
        surface_values_by_item[rel] = {item: (rows[0].get("standard_owner_id", "") if len(rows)==1 else "MULTIPLE") for item, rows in new_by.items()}
        selection_english_by_item[rel] = {item: (rows[0].get("english_main", "") if len(rows)==1 else "MULTIPLE") for item, rows in new_by.items()}
for item in surface_values_by_item[selection_paths[0]]:
    values = [surface_values_by_item[rel].get(item, "<MISSING>") for rel in selection_paths]
    record_issue(issues, "three_selection_surfaces_owner_id_agree", item, True, len(set(values)) == 1)
for item in selection_english_by_item[selection_paths[0]]:
    values = [selection_english_by_item[rel].get(item, "<MISSING>") for rel in selection_paths]
    record_issue(issues, "three_selection_surfaces_english_agree", item, True, len(set(values)) == 1)
for held in hold_rows:
    item = held.get("item_id", "")
    base_sel = read_tsv(base_root / "nomenclature/english-main-selections.tsv")
    sel = next((r for r in base_sel if r.get("item_id") == item), None)
    record_issue(issues, "hold_current_EX_selection_preserved_in_record", item,
                 sel.get("english_main", "") if sel else "NO_SELECTION_ROW", held.get("current_EX_english_main", ""))

# Held English owner fields stay blank in the actual appended entity/term row, while
# the current selection remains the separate EX value. Seven multi-expression limits stay attached.
record_issue(issues, "all_held_owner_values_blank", "owner-english-field-holds.jsonl", True,
             all(r["blank"] for r in hold_owner_blanks))
hold_rows_with_conditions = [h for h in hold_rows if h.get("source_record", {}).get("field_hold", {}).get("multiple_expression_conditions")]
for hold in hold_rows:
    owner = owner_by_key.get(hold.get("local_owner_key", ""))
    record_issue(issues, "held_field_prepared_blank", hold.get("item_id"), "", hold.get("prepared_en_preferred", ""))
    if owner and owner.get("candidate_standard_id"):
        table = candidate_entity_by_id if owner.get("owner_table") == "entities" else candidate_term_by_id
        actual_owner = table.get(owner.get("candidate_standard_id"), {})
        record_issue(issues, "held_actual_owner_field_blank", hold.get("item_id"), "", actual_owner.get("en_preferred", ""))
    src_hold = hold.get("source_record", {}).get("field_hold", {})
    if hold.get("item_id") == "NOM-003297":
        record_issue(issues, "3297_wrong_raw_expression_retained", "owner-english-field-holds.jsonl",
                     "Wu / the state of Wu", src_hold.get("EX_raw_selected_expression", ""))
        record_issue(issues, "3297_remains_held", "owner-english-field-holds.jsonl", True,
                     "held" in hold.get("disposition", "").lower())
        record_issue(issues, "3297_main_selection_stays_blank", "nomenclature/english-main-selections.tsv", "",
                     selection_english_by_item[selection_paths[0]].get("NOM-003297", ""))

# EY/FA and EZ support payloads are copies from the locked inputs; their proposal
# status and exact access/condition limits remain visible in the combination.
owner_source_copy_paths = {
    "EY01": "build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-01/build",
    "EY02": "build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-02/build",
    "EY03": "build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-03/build",
    "EY04": "build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-04/build",
    "FA": "build/cli-construction/m3-ordinary-transliteration-preparation-20261011-fa/job-01/build",
}
owner_source_dir = OUT / "materialization/owner-preparation-sources"
owner_source_copy_checks = []
for copy_path in sorted(owner_source_dir.iterdir()):
    if not copy_path.is_file():
        continue
    matched = False
    for prefix, source_root_rel in owner_source_copy_paths.items():
        lead = prefix + "-"
        if copy_path.name.startswith(lead):
            original = ROOT / source_root_rel / copy_path.name[len(lead):]
            if original.is_file():
                matched = True
                record_issue(issues, "owner_support_copy_sha256", copy_path.name, sha_file(original), sha_file(copy_path))
                owner_source_copy_checks.append(copy_path.name)
            break
    if not matched:
        issues.append({"kind": "owner_support_copy_unmatched", "location": copy_path.name, "expected": "locked EY/FA source file", "actual": "no direct basename match"})
record_issue(issues, "EY01_conditional_construction_count", "EY01-conditional-constructions.jsonl", 3,
             len(read_jsonl(owner_source_dir / "EY01-conditional-constructions.jsonl")))
record_issue(issues, "EY04_multiple_expression_boundary_count", "EY04-four-multiple-expression-boundaries.jsonl", 4,
             len(read_jsonl(owner_source_dir / "EY04-four-multiple-expression-boundaries.jsonl")))

ez_source = ROOT / "build/cli-construction/m3-grouped-producer-row-association-screen-20261011-ez/job-01/build"
ez_report_copy = OUT / "materialization/producer-row-association-screen/association-screen-report.md"
ez_groups_copy = OUT / "materialization/producer-row-association-screen/shared-producer-row-groups.jsonl"
record_issue(issues, "EZ_report_copy_sha256", "producer-row-association-screen/association-screen-report.md",
             sha_file(ez_source / "association-screen-report.md"), sha_file(ez_report_copy))
record_issue(issues, "EZ_group_copy_sha256", "producer-row-association-screen/shared-producer-row-groups.jsonl",
             sha_file(ez_source / "shared-producer-row-groups.jsonl"), sha_file(ez_groups_copy))
ez_groups = read_jsonl(ez_groups_copy)
ez_items = [item for group in ez_groups for item in group.get("items", [])]
ez_status_counts = Counter(item.get("screen_status", "") for item in ez_items)
ez_mismatch_ids = sorted(item["item_id"] for item in ez_items if item.get("screen_status") == "unambiguous_item_to_P_row_association_mismatch")
ez_conditional_ids = sorted(item["item_id"] for item in ez_items if item.get("screen_status") == "P_C_A_resolution_needed")
record_issue(issues, "EZ_locked_group_count", "shared-producer-row-groups.jsonl", 10, len(ez_groups))
record_issue(issues, "EZ_locked_object_count", "shared-producer-row-groups.jsonl", 20, len(ez_items))
record_issue(issues, "EZ_exact_unambiguous_mismatch_ids", "shared-producer-row-groups.jsonl",
             sorted(["NOM-002566", "NOM-003078", "NOM-003081", "NOM-003084", "NOM-003289", "NOM-001674"]), ez_mismatch_ids)
record_issue(issues, "EZ_conditional_interfaces_count", "shared-producer-row-groups.jsonl", 3, len(ez_conditional_ids))

# Pending proposals must not be mistaken for formal table edits.
fgs_path = owner_source_dir / "EY02-FGS-source-representation.json"
fgs = load_json(fgs_path)
record_issue(issues, "FGS_changed_fields_only_source_kind", "EY02-FGS-source-representation.json", ["source_kind"], fgs.get("changed_fields"))
fgs_changed = [k for k in fgs.get("before", {}) if fgs.get("before", {}).get(k) != fgs.get("draft_after", {}).get(k)]
record_issue(issues, "FGS_before_after_only_source_kind", "EY02-FGS-source-representation.json", ["source_kind"], fgs_changed)
source_registry_rel = "evidence/ED03-base/candidate/research/sources.tsv"
source_registry_base = read_tsv(base_root / source_registry_rel)
source_registry_candidate = read_tsv(OUT / source_registry_rel)
fgs_source_id = fgs.get("before", {}).get("source_id", "")
fgs_registry_before = next((r for r in source_registry_base if r.get("source_id") == fgs_source_id), {})
fgs_registry_after = next((r for r in source_registry_candidate if r.get("source_id") == fgs_source_id), {})
record_issue(issues, "FGS_formal_source_row_unchanged", fgs_source_id, fgs_registry_before, fgs_registry_after)
record_issue(issues, "FGS_formal_source_kind_not_proposal_value", fgs_source_id, fgs.get("before", {}).get("source_kind"), fgs_registry_after.get("source_kind", ""))
status_proposals = read_tsv(owner_source_dir / "EY02-inherited-term-status-proposal.tsv")
record_issue(issues, "TERM_lifecycle_proposal_count", "EY02-inherited-term-status-proposal.tsv", 28, len(status_proposals))
for proposal in status_proposals:
    tid = proposal.get("term_id", "")
    record_issue(issues, "TERM_lifecycle_candidate_unapplied", tid,
                 base_term_by_id.get(tid, {}).get("status", ""), candidate_term_by_id.get(tid, {}).get("status", ""))
retirement = load_json(owner_source_dir / "EY01-retired-ENT-0348.proposal.json")
record_issue(issues, "ENT0348_retirement_two_field_proposal", "EY01-retired-ENT-0348.proposal.json", 2, len(retirement.get("changed_fields", [])))
retirement_actual_changes = [k for k in retirement.get("before", {}) if retirement.get("before", {}).get(k) != retirement.get("proposed_after", {}).get(k)]
record_issue(issues, "ENT0348_retirement_changed_fields_match", "EY01-retired-ENT-0348.proposal.json",
             sorted(retirement.get("changed_fields", [])), sorted(retirement_actual_changes))
record_issue(issues, "ENT0348_locked_before_row_matches_EX", "EY01-retired-ENT-0348.proposal.json",
             base_entity_by_id.get("ENT-0348", {}), retirement.get("before", {}))
record_issue(issues, "ENT0348_retirement_not_applied", "termbase/entities.tsv",
             base_entity_by_id.get("ENT-0348", {}), candidate_entity_by_id.get("ENT-0348", {}))
record_issue(issues, "ENT0348_retirement_pending_P", "EY01-retired-ENT-0348.proposal.json", True,
             "final P required" in retirement.get("status", ""))

# Reuse the EX handoff's identified 357 current-field repairs by confirming that
# the three linked current-consumer payloads remain exactly the locked EX files.
current_consumer_paths = [
    "packages/0079/effective-items-after-combination.jsonl",
    "packages/0079/effective-ap-projections-after-combination.jsonl",
    "packages/0079/actual-use-after-combination.jsonl",
]
for rel in current_consumer_paths:
    record_issue(issues, "EX_357_current_fields_consumer_payload_unchanged", rel,
                 sha_file(base_root / rel), sha_file(OUT / rel))

# M2 version binding is intentionally still pending in the locked candidate.
m2_pending = load_json(OUT / "materialization/current-version-binding-pending.json")
record_issue(issues, "M2_binding_not_prefilled", "current-version-binding-pending.json", True,
             m2_pending.get("status", "").startswith("not bound"))
record_issue(issues, "M2_successor_acceptance_missing", "current-version-binding-pending.json", None,
             m2_pending.get("current_M2_status", {}).get("accepted_successor_snapshot_sha256"))
record_issue(issues, "M2_future_digest_not_prefilled", "current-version-binding-pending.json", False,
             m2_pending.get("current_M2_status", {}).get("future_summary_or_digest_prefilled"))
record_issue(issues, "M2_no_acceptance_claim", "current-version-binding-pending.json", False,
             m2_pending.get("historical_M2_producer_subject", {}).get("formally_accepted"))

# Preserve aggregate data for a concise, human-readable report and TSV diff.
result.update({
    "auditor_thread_id": auditor_thread_id,
    "dispatch_file_hashes_match": not any(i["kind"] == "dispatch_file_sha256" for i in issues),
    "input_unique_file_count": len(input_lock.get("verified_unique_files", [])),
    "named_input_lock_count": len(input_locks_by_name),
    "input_lock_member_file_count": sum(len(lock.get("files", [])) for _, lock in input_locks_by_name.values()),
    "output_manifest_counts": {"outer": len(outer_lock.get("files", [])), "candidate": len(candidate_lock.get("files", []))},
    "candidate_diff_counts": dict(sorted(diff_counts.items())),
    "owner_rows": len(owner_rows),
    "owner_package_counts": dict(sorted(package_counts.items())),
    "allocated_entity_id_count": len(entity_ids),
    "allocated_term_id_count": len(term_ids),
    "provisional_ids_match_new_term_and_entity_rows": not any(i["kind"] in {"owner_map_entity_ids_match_new_table_rows", "owner_map_term_ids_match_new_table_rows", "new_entity_id_range_exact", "new_term_id_range_exact"} for i in issues),
    "unallocated_owner_items": sorted(r.get("item_id", "") for r in unallocated),
    "unallocated_owner_drafts_full": len(unallocated_rows) == 4 and all(bool(r.get("prepared_row")) for r in unallocated_rows),
    "english_hold_count": len(hold_rows),
    "all_held_owner_values_blank": all(r["blank"] for r in hold_owner_blanks),
    "english_hold_owner_blank_check": hold_owner_blanks,
    "owner_source_rows_unique": len(set(source_line_positions)),
    "prefilled_pinyin_unchanged_count": source_pinyin_prefilled,
    "owner_support_copy_count": len(owner_source_copy_checks),
    "EY03_delta_counts": dict(sorted(delta_counts.items())),
    "EY03_delta_distinct_term_count": len({r["term_id"] for r in delta_rows}),
    "fixed_TERM_range_count": len(fixed_term_ids),
    "EX_pending_term_field_count": len(old_pending_fields),
    "remaining_pending_term_fields": sorted([list(pair) for pair in current_pending_fields]),
    "previous_category_hold_count": len(parent_category_holds),
    "remaining_category_hold_count": len(current_category_holds),
    "FA_pinyin_fill_count": len(fa_diff),
    "FA_prefilled_pinyin_unchanged_count": source_pinyin_prefilled,
    "FA_4876_retained_as_string": any(value == "4876" and isinstance(value, str) for value in fa_values),
    "held_multi_expression_condition_count": len(hold_rows_with_conditions),
    "EY01_conditional_construction_count": len(read_jsonl(owner_source_dir / "EY01-conditional-constructions.jsonl")),
    "EY04_multiple_expression_boundary_count": len(read_jsonl(owner_source_dir / "EY04-four-multiple-expression-boundaries.jsonl")),
    "selection_surface_counts": surface_counts,
    "current_consumer_payloads_equal_EX": current_consumer_paths,
    "current_consumer_payload_hashes_match_EX": all(sha_file(base_root / rel) == sha_file(OUT / rel) for rel in current_consumer_paths),
    "EZ_group_status_counts": dict(sorted(Counter(g.get("group_screen_status", "") for g in ez_groups).items())),
    "EZ_exact_mismatch_ids": ez_mismatch_ids,
    "EZ_conditional_interface_ids": ez_conditional_ids,
    "output_tree_matches_locks": not any(i["kind"] in {"outer_output_tree_exact", "candidate_output_tree_exact"} for i in issues),
    "ENT0348_retirement_fields_proposed": retirement.get("changed_fields", []),
    "FGS_proposed_fields": fgs.get("changed_fields", []),
    "TERM_lifecycle_proposal_count": len(status_proposals),
    "M2_binding_status": m2_pending.get("status", ""),
    "M2_accepted_successor_snapshot_sha256": m2_pending.get("current_M2_status", {}).get("accepted_successor_snapshot_sha256"),
    "M2_future_digest_prefilled": m2_pending.get("current_M2_status", {}).get("future_summary_or_digest_prefilled"),
    "issues": issues,
    "status": "pass" if not issues else "fail",
})

with (JOB / "file-verification.jsonl").open("w", encoding="utf-8", newline="\n") as f:
    for row in verified_files:
        f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")

with (JOB / "candidate-diff.tsv").open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["path", "state", "base_sha256", "candidate_sha256", "base_bytes", "candidate_bytes"], delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(diff_rows)

(JOB / "verification-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
locked_outputs = []
for rel in ("verify_combination.py", "verification-results.json", "file-verification.jsonl", "candidate-diff.tsv", "independent-verification.md"):
    path = JOB / rel
    if path.is_file():
        locked_outputs.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha_file(path)})
verification_lock = {
    "schema_version": 1,
    "status": "independent mechanical verification artifacts; not literary acceptance or formal write",
    "auditor_thread_id": auditor_thread_id,
    "audited_task_id": "01a12af8-5fde-7c73-bc37-fe5463a29e0c",
    "audited_candidate_outer_lock_sha256": EXPECTED["output-locks.json"],
    "audited_candidate_inner_lock_sha256": EXPECTED["candidate-combination/output-locks.json"],
    "input_lock_manifest_sha256": EXPECTED["input-locks.json"],
    "verified_input_lock_digests": EXPECTED_LOCKS,
    "workspace_AGENTS_sha256": AGENTS_SHA256,
    "outputs": locked_outputs,
    "self_hash_omitted": True,
}
(JOB / "verification-locks.json").write_text(json.dumps(verification_lock, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
issue_counts = Counter(i["kind"] for i in issues)
print(json.dumps({
    "status": result["status"], "auditor_thread_id": auditor_thread_id,
    "input_unique_file_count": result["input_unique_file_count"],
    "named_input_lock_count": result["named_input_lock_count"],
    "input_lock_member_file_count": result["input_lock_member_file_count"],
    "output_manifest_counts": result["output_manifest_counts"],
    "candidate_diff_counts": result["candidate_diff_counts"],
    "owner_rows": result["owner_rows"], "owner_package_counts": result["owner_package_counts"],
    "allocated_entity_id_count": result["allocated_entity_id_count"], "allocated_term_id_count": result["allocated_term_id_count"],
    "unallocated_owner_items": result["unallocated_owner_items"], "english_hold_count": result["english_hold_count"],
    "owner_source_rows_unique": result["owner_source_rows_unique"],
    "prefilled_pinyin_unchanged_count": result["prefilled_pinyin_unchanged_count"],
    "EY03_delta_counts": result["EY03_delta_counts"], "FA_pinyin_fill_count": result["FA_pinyin_fill_count"],
    "selection_surface_counts": result["selection_surface_counts"],
    "EZ_group_status_counts": result["EZ_group_status_counts"],
    "EZ_exact_mismatch_ids": result["EZ_exact_mismatch_ids"],
    "EZ_conditional_interface_ids": result["EZ_conditional_interface_ids"],
    "issue_count": len(issues), "issue_counts": dict(sorted(issue_counts.items())), "issue_sample": issues[:12],
}, ensure_ascii=False, indent=2))
sys.exit(1 if issues else 0)
