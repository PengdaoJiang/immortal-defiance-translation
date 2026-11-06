"""Frozen pre-optimization apply_patches oracle for differential tests only."""
from __future__ import annotations

def reference_apply_patches(
    original_lines: list[str], config: dict[str, Any]
) -> tuple[list[LineRecord], list[dict[str, Any]]]:
    patch_doc = load_json(ROOT / config["patches_path"])
    approved = validate_patch_ledger(patch_doc, config)
    records = [
        LineRecord(source_line=index, raw=line, text=line)
        for index, line in enumerate(original_lines, start=1)
    ]
    patch_log: list[dict[str, Any]] = []

    # Line-anchored changes are evaluated before corpus-wide exact phrases.
    for patch in (p for p in approved if p["kind"] != "replace_global"):
        patch_id = patch["patch_id"]
        source_line = int(patch["source_line"])
        indexes = [i for i, record in enumerate(records) if record.source_line == source_line]
        if len(indexes) != 1:
            raise PipelineError(
                f"{patch_id}: expected one record for source line {source_line}, got {len(indexes)}"
            )
        index = indexes[0]
        record = records[index]
        kind = patch["kind"]
        if kind == "replace_line":
            if record.raw != patch["expected"] or record.text != patch["expected"]:
                raise PipelineError(
                    f"{patch_id}: line {source_line} anchor mismatch: {record.text!r}"
                )
            replacements = patch["replacement"]
            new_records = [
                LineRecord(
                    source_line=source_line,
                    raw=record.raw,
                    text=value,
                    patch_ids=record.patch_ids + [patch_id],
                    split_part=part,
                )
                for part, value in enumerate(replacements)
            ]
            records[index : index + 1] = new_records
            applied_occurrences = 1
            output_records = len(new_records)
        elif kind == "replace_text":
            expected_count = int(patch.get("expected_occurrences", 1))
            actual_count = record.text.count(patch["expected"])
            if actual_count != expected_count:
                raise PipelineError(
                    f"{patch_id}: line {source_line} expected {expected_count} occurrences, got {actual_count}"
                )
            record.text = record.text.replace(patch["expected"], patch["replacement"])
            record.patch_ids.append(patch_id)
            applied_occurrences = actual_count
            output_records = 1
        else:
            raise PipelineError(f"{patch_id}: unsupported patch kind {kind}")
        patch_log.append(
            {
                "patch_id": patch_id,
                "issue_id": patch.get("issue_id", ""),
                "kind": kind,
                "source_line": source_line,
                "applied_occurrences": applied_occurrences,
                "output_records": output_records,
                "reason": patch.get("reason", ""),
            }
        )

    initial_global_counts = {
        patch["patch_id"]: sum(
            record.text.count(patch["expected"]) for record in records
        )
        for patch in approved
        if patch["kind"] == "replace_global"
    }
    applied_patch_ids = {entry["patch_id"] for entry in patch_log}
    for patch in (p for p in approved if p["kind"] == "replace_global"):
        patch_id = patch["patch_id"]
        expected_count = int(patch["expected_occurrences"])
        dependencies = patch.get("depends_on", [])
        unapplied_dependencies = [
            dependency for dependency in dependencies if dependency not in applied_patch_ids
        ]
        if unapplied_dependencies:
            raise PipelineError(
                f"{patch_id}: dependencies were not applied: {unapplied_dependencies}"
            )
        if not dependencies and initial_global_counts[patch_id] != expected_count:
            raise PipelineError(
                f"{patch_id}: expected count differs from the initial global layer; "
                "declare the earlier patch dependency explicitly"
            )
        actual_count = sum(record.text.count(patch["expected"]) for record in records)
        if actual_count != expected_count:
            raise PipelineError(
                f"{patch_id}: expected {expected_count} global occurrences of "
                f"{patch['expected']!r}, got {actual_count}"
            )
        touched_lines = 0
        for record in records:
            if patch["expected"] in record.text:
                record.text = record.text.replace(patch["expected"], patch["replacement"])
                record.patch_ids.append(patch_id)
                touched_lines += 1
        patch_log.append(
            {
                "patch_id": patch_id,
                "issue_id": patch.get("issue_id", ""),
                "kind": "replace_global",
                "source_line": None,
                "applied_occurrences": actual_count,
                "touched_lines": touched_lines,
                "reason": patch.get("reason", ""),
            }
        )
        applied_patch_ids.add(patch_id)

    return records, patch_log




def global_count_reference_apply_patches(
    original_lines: list[str], config: dict[str, Any]
) -> tuple[list[LineRecord], list[dict[str, Any]]]:
    patch_doc = load_json(ROOT / config["patches_path"])
    approved = validate_patch_ledger(patch_doc, config)
    records = [
        LineRecord(source_line=index, raw=line, text=line)
        for index, line in enumerate(original_lines, start=1)
    ]
    patch_log: list[dict[str, Any]] = []

    # Line-anchored changes are evaluated before corpus-wide exact phrases.
    for patch in (p for p in approved if p["kind"] != "replace_global"):
        patch_id = patch["patch_id"]
        source_line = int(patch["source_line"])
        indexes = [i for i, record in enumerate(records) if record.source_line == source_line]
        if len(indexes) != 1:
            raise PipelineError(
                f"{patch_id}: expected one record for source line {source_line}, got {len(indexes)}"
            )
        index = indexes[0]
        record = records[index]
        kind = patch["kind"]
        if kind == "replace_line":
            if record.raw != patch["expected"] or record.text != patch["expected"]:
                raise PipelineError(
                    f"{patch_id}: line {source_line} anchor mismatch: {record.text!r}"
                )
            replacements = patch["replacement"]
            new_records = [
                LineRecord(
                    source_line=source_line,
                    raw=record.raw,
                    text=value,
                    patch_ids=record.patch_ids + [patch_id],
                    split_part=part,
                )
                for part, value in enumerate(replacements)
            ]
            records[index : index + 1] = new_records
            applied_occurrences = 1
            output_records = len(new_records)
        elif kind == "replace_text":
            expected_count = int(patch.get("expected_occurrences", 1))
            actual_count = record.text.count(patch["expected"])
            if actual_count != expected_count:
                raise PipelineError(
                    f"{patch_id}: line {source_line} expected {expected_count} occurrences, got {actual_count}"
                )
            record.text = record.text.replace(patch["expected"], patch["replacement"])
            record.patch_ids.append(patch_id)
            applied_occurrences = actual_count
            output_records = 1
        else:
            raise PipelineError(f"{patch_id}: unsupported patch kind {kind}")
        patch_log.append(
            {
                "patch_id": patch_id,
                "issue_id": patch.get("issue_id", ""),
                "kind": kind,
                "source_line": source_line,
                "applied_occurrences": applied_occurrences,
                "output_records": output_records,
                "reason": patch.get("reason", ""),
            }
        )

    global_patches = [patch for patch in approved if patch["kind"] == "replace_global"]
    count_text = _global_patch_count_text(records, global_patches)
    initial_global_counts = {
        patch["patch_id"]: (count_text.count(patch["expected"]) if count_text is not None else
                           sum(record.text.count(patch["expected"]) for record in records))
        for patch in global_patches
    }
    applied_patch_ids = {entry["patch_id"] for entry in patch_log}
    for patch in (p for p in approved if p["kind"] == "replace_global"):
        patch_id = patch["patch_id"]
        expected_count = int(patch["expected_occurrences"])
        dependencies = patch.get("depends_on", [])
        unapplied_dependencies = [
            dependency for dependency in dependencies if dependency not in applied_patch_ids
        ]
        if unapplied_dependencies:
            raise PipelineError(
                f"{patch_id}: dependencies were not applied: {unapplied_dependencies}"
            )
        if not dependencies and initial_global_counts[patch_id] != expected_count:
            raise PipelineError(
                f"{patch_id}: expected count differs from the initial global layer; "
                "declare the earlier patch dependency explicitly"
            )
        actual_count = (count_text.count(patch["expected"]) if count_text is not None else
                        sum(record.text.count(patch["expected"]) for record in records))
        if actual_count != expected_count:
            raise PipelineError(
                f"{patch_id}: expected {expected_count} global occurrences of "
                f"{patch['expected']!r}, got {actual_count}"
            )
        touched_lines = 0
        for record in records:
            if patch["expected"] in record.text:
                record.text = record.text.replace(patch["expected"], patch["replacement"])
                record.patch_ids.append(patch_id)
                touched_lines += 1
        if count_text is not None:
            count_text = count_text.replace(patch["expected"], patch["replacement"])
        patch_log.append(
            {
                "patch_id": patch_id,
                "issue_id": patch.get("issue_id", ""),
                "kind": "replace_global",
                "source_line": None,
                "applied_occurrences": actual_count,
                "touched_lines": touched_lines,
                "reason": patch.get("reason", ""),
            }
        )
        applied_patch_ids.add(patch_id)

    return records, patch_log




def line_anchor_reference_apply_patches(
    original_lines: list[str], config: dict[str, Any]
) -> tuple[list[LineRecord], list[dict[str, Any]]]:
    patch_doc = load_json(ROOT / config["patches_path"])
    approved = validate_patch_ledger(patch_doc, config)
    records = [
        LineRecord(source_line=index, raw=line, text=line)
        for index, line in enumerate(original_lines, start=1)
    ]
    patch_log: list[dict[str, Any]] = []

    # Each replacement retains its original source_line. After every anchor,
    # concatenating these sparse groups in original line order is exactly the
    # old spliced record list. Defer physical splicing until the anchor phase
    # ends: later anchors address source_line, never a shifted list position.
    record_groups: dict[int, list[LineRecord]] = {}
    # Line-anchored changes are evaluated before corpus-wide exact phrases.
    for patch in (p for p in approved if p["kind"] != "replace_global"):
        patch_id = patch["patch_id"]
        source_line = int(patch["source_line"])
        if source_line not in record_groups:
            record_groups[source_line] = ([records[source_line - 1]]
                                          if 1 <= source_line <= len(records) else [])
        line_records = record_groups[source_line]
        if len(line_records) != 1:
            raise PipelineError(
                f"{patch_id}: expected one record for source line {source_line}, got {len(line_records)}"
            )
        record = line_records[0]
        kind = patch["kind"]
        if kind == "replace_line":
            if record.raw != patch["expected"] or record.text != patch["expected"]:
                raise PipelineError(
                    f"{patch_id}: line {source_line} anchor mismatch: {record.text!r}"
                )
            replacements = patch["replacement"]
            new_records = [
                LineRecord(
                    source_line=source_line,
                    raw=record.raw,
                    text=value,
                    patch_ids=record.patch_ids + [patch_id],
                    split_part=part,
                )
                for part, value in enumerate(replacements)
            ]
            record_groups[source_line] = new_records
            applied_occurrences = 1
            output_records = len(new_records)
        elif kind == "replace_text":
            expected_count = int(patch.get("expected_occurrences", 1))
            actual_count = record.text.count(patch["expected"])
            if actual_count != expected_count:
                raise PipelineError(
                    f"{patch_id}: line {source_line} expected {expected_count} occurrences, got {actual_count}"
                )
            record.text = record.text.replace(patch["expected"], patch["replacement"])
            record.patch_ids.append(patch_id)
            applied_occurrences = actual_count
            output_records = 1
        else:
            raise PipelineError(f"{patch_id}: unsupported patch kind {kind}")
        patch_log.append(
            {
                "patch_id": patch_id,
                "issue_id": patch.get("issue_id", ""),
                "kind": kind,
                "source_line": source_line,
                "applied_occurrences": applied_occurrences,
                "output_records": output_records,
                "reason": patch.get("reason", ""),
            }
        )

    if record_groups:
        records = [current for original in records
                   for current in record_groups.get(original.source_line, (original,))]
    global_patches = [patch for patch in approved if patch["kind"] == "replace_global"]
    count_text = _global_patch_count_text(records, global_patches)
    initial_global_counts = {
        patch["patch_id"]: (count_text.count(patch["expected"]) if count_text is not None else
                           sum(record.text.count(patch["expected"]) for record in records))
        for patch in global_patches
    }
    applied_patch_ids = {entry["patch_id"] for entry in patch_log}
    for patch in (p for p in approved if p["kind"] == "replace_global"):
        patch_id = patch["patch_id"]
        expected_count = int(patch["expected_occurrences"])
        dependencies = patch.get("depends_on", [])
        unapplied_dependencies = [
            dependency for dependency in dependencies if dependency not in applied_patch_ids
        ]
        if unapplied_dependencies:
            raise PipelineError(
                f"{patch_id}: dependencies were not applied: {unapplied_dependencies}"
            )
        if not dependencies and initial_global_counts[patch_id] != expected_count:
            raise PipelineError(
                f"{patch_id}: expected count differs from the initial global layer; "
                "declare the earlier patch dependency explicitly"
            )
        actual_count = (count_text.count(patch["expected"]) if count_text is not None else
                        sum(record.text.count(patch["expected"]) for record in records))
        if actual_count != expected_count:
            raise PipelineError(
                f"{patch_id}: expected {expected_count} global occurrences of "
                f"{patch['expected']!r}, got {actual_count}"
            )
        touched_lines = 0
        for record in records:
            if patch["expected"] in record.text:
                record.text = record.text.replace(patch["expected"], patch["replacement"])
                record.patch_ids.append(patch_id)
                touched_lines += 1
        if count_text is not None:
            count_text = count_text.replace(patch["expected"], patch["replacement"])
        patch_log.append(
            {
                "patch_id": patch_id,
                "issue_id": patch.get("issue_id", ""),
                "kind": "replace_global",
                "source_line": None,
                "applied_occurrences": actual_count,
                "touched_lines": touched_lines,
                "reason": patch.get("reason", ""),
            }
        )
        applied_patch_ids.add(patch_id)

    return records, patch_log
