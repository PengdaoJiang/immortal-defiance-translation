"""Read-only verification of this review's exact edit map; no production writes."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def expand(op):
    result = list(op.get("matching_ids", []))
    for interval in op.get("matching_id_ranges", []):
        result.extend(
            f"{op['id_prefix']}{number:0{op['id_width']}d}"
            for number in range(interval["start"], interval["end"] + 1)
        )
    assert len(result) == len(set(result)) == op["expected_matching_rows"]
    return set(result)


job = Path(__file__).resolve().parent
root = job.parents[3]
review = json.loads((job / "corrected-edits.json").read_text(encoding="utf-8"))
for lock in review["producer_locks"]:
    assert sha((root / lock["path"]).read_bytes()) == lock["sha256"]
producer = json.loads((root / review["producer_locks"][1]["path"]).read_text(encoding="utf-8"))
for p_op, c_op in zip(producer["operations"], review["operations"][:2], strict=True):
    p_ids = set(p_op.get("matching_ids", []))
    p_ids.update(
        f"NOM-{number:06d}"
        for interval in p_op.get("matching_id_ranges", [])
        for number in range(interval["start"], interval["end"] + 1)
    )
    assert p_ids == expand(c_op)
    for field in ("operation_id", "path", "input_sha256", "row_key", "field", "old_text", "new_text", "expected_matching_rows"):
        assert p_op[field] == c_op[field]

scope = json.loads((root / "data/cli-construction/legacy-assets-20261004.scope.json").read_text(encoding="utf-8"))
assert scope["snapshot_root"] == review["snapshot_root"]
assets = {asset["path"]: asset for group in scope["groups"] for asset in group["assets"]}
report = {"producer_locks_match": True, "P_operations_unchanged": True, "tables": [], "operations": []}
net_removed = 0
for lock in review["input_locks"]:
    raw = (root / review["snapshot_root"] / lock["path"]).read_bytes()
    assert sha(raw) == lock["sha256"] == assets[lock["path"]]["sha256"]
    assert len(raw) == lock["bytes"] == assets[lock["path"]]["bytes"]
    text = raw.decode("utf-8")
    rows = list(csv.DictReader(io.StringIO(text, newline=""), delimiter="\t"))
    assert len(rows) == lock["records"] == assets[lock["path"]]["rows"]
    operations = [op for op in review["operations"] if op["path"] == lock["path"]]
    key = operations[0]["row_key"]
    original = {row[key]: row for row in rows}
    assert len(original) == len(rows)
    updated = {row_id: dict(row) for row_id, row in original.items()}
    changed = set()
    for op in operations:
        ids = expand(op)
        overlap = changed.intersection(ids)
        assert not overlap or (op["operation_id"] == "C-addition-form32-retire-old-n1-work-order" and overlap == {"FORM-000032"})
        assert {row[key] for row in rows if op["old_text"] in row["notes"]} == ids
        for row_id in ids:
            note = updated[row_id]["notes"]
            assert original[row_id]["notes"].count(op["old_text"]) == note.count(op["old_text"]) == 1
            if op.get("match_mode", "exact_terminal_text") == "exact_terminal_text":
                assert note.endswith(op["old_text"])
            assert original[row_id]["source_status"] == "clean"
            new_note = note.replace(op["old_text"], op["new_text"], 1)
            assert new_note and "\t" not in new_note and "\n" not in new_note
            if "required_remaining_suffix" in op:
                assert new_note.endswith(op["required_remaining_suffix"])
            if "required_remaining_substring" in op:
                assert op["required_remaining_substring"] in new_note
            updated[row_id]["notes"] = new_note
            assert {field for field in original[row_id] if original[row_id][field] != updated[row_id][field]} == {"notes"}
            net_removed += len(note) - len(new_note)
        changed.update(ids)
        minimum = min(len(updated[row_id]["notes"]) for row_id in ids)
        assert minimum == op["minimum_resulting_notes_characters"]
        report["operations"].append({
            "operation_id": op["operation_id"], "mapped_rows": len(ids),
            "unlisted_matching_rows": 0, "occurrences_per_row": 1,
            "match_mode": op.get("match_mode", "exact_terminal_text"),
            "all_matches_terminal": all(original[row_id]["notes"].endswith(op["old_text"]) for row_id in ids),
            "minimum_resulting_notes_characters": minimum,
            "source_status_counts": dict(Counter(original[row_id]["source_status"] for row_id in ids)),
            "resulting_last_two_character_counts": dict(sorted(Counter(updated[row_id]["notes"][-2:] for row_id in ids).items()))
        })
    assert all(original[row_id] == updated[row_id] for row_id in original.keys() - changed)
    # Preserve header, ordering, line endings, and every non-notes field byte for byte.
    lines = text.splitlines(keepends=True)
    assert len(lines) == len(rows) + 1
    header = lines[0].rstrip("\r\n").split("\t")
    output = [lines[0]]
    for raw_line, original_row in zip(lines[1:], rows, strict=True):
        body = raw_line.rstrip("\r\n")
        ending = raw_line[len(body):]
        parts = body.split("\t")
        assert dict(zip(header, parts, strict=True)) == original_row
        row_id = original_row[key]
        parts[header.index("notes")] = updated[row_id]["notes"]
        candidate_line = "\t".join(parts) + ending
        assert (candidate_line != raw_line) == (row_id in changed)
        output.append(candidate_line)
    candidate = "".join(output).encode("utf-8")
    report["tables"].append({
        "path": lock["path"], "input_sha256": sha(raw), "records": len(rows),
        "notes_only_changed_rows": len(changed), "verbatim_rows": len(rows) - len(changed),
        "in_memory_candidate_sha256": sha(candidate), "candidate_written": False,
        "headers_row_order_line_endings_and_non_notes_fields_preserved": True
    })

assert net_removed == review["proposed_effect_if_all_four_operations_are_adopted"]["net_notes_characters_removed"]
report["net_notes_characters_removed"] = net_removed
schema = review["current_schema_reference"]
report["schema_reference_sha256"] = schema["sha256"]
report["current_schema_still_matches_reference"] = sha((root / schema["path"]).read_bytes()) == schema["sha256"]
report["production_files_written"] = False
report["literary_or_project_acceptance_claimed"] = False
print(json.dumps(report, ensure_ascii=False, indent=2))
