#!/usr/bin/env python3
"""Recover the last trusted N1-high proposal from immutable Codex JSONL history.

This script intentionally reads only historical session logs.  It does not read the
current candidate tree.  The recovered artifact is written only after its bytes
match the independently recorded trusted SHA-256.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


TARGET_NAME = "n1-0085-0167-close-reading-v2.json"
TRUSTED_SHA256 = "18A86E84AEF8B962CEB4037338E5436134B2A9E012F640BBB1E4453F59E3EAFD"

ROOT_LOG = Path(
    r"[local-profile]\.codex\sessions\2026\08\08\rollout-2026-08-08T14-42-17-019fe01b-acc1-7ae3-938f-aafcc089fead.jsonl"
)
PRODUCER_LOG = Path(
    r"[local-profile]\.codex\sessions\2026\08\31\rollout-2026-08-31T09-18-53-01a05565-d972-7283-b106-f52b591496eb.jsonl"
)

SNAPSHOT_CALL_IDS = {
    "call_DAdJntKAYnKTOYeaDuUGhUC2",
    "call_Ppw1yAWR0BpT0M0N5xGWJyYm",
    "call_cslYijHLhfx1MfHJBzG1fctx",
    "call_ibvn69FtXz4KwV2Ohdq073oR",
}
ANALYST_PROOF_CALL_ID = "call_sw4GQQrBPxDIFwARBvW8X0Q6"
ORDERED_REPLACEMENT_CALL_ID = "call_bm0u0tPNAS1t4vyIUV0RZUoP"


def load_jsonl(path: Path) -> list[dict]:
    records: list[dict] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            record = json.loads(line)
            record["__line_no"] = line_no
            records.append(record)
    return records


def payload_text(payload: dict, field: str = "output") -> str:
    value = payload.get(field, "")
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(
            part.get("text", "") for part in value if isinstance(part, dict)
        )
    return ""


def recover_analyst_task_id(records: list[dict]) -> str:
    for record in records:
        payload = record.get("payload", {})
        if (
            payload.get("type") == "custom_tool_call_output"
            and payload.get("call_id") == ANALYST_PROOF_CALL_ID
        ):
            match = re.search(r"(?m)^analyst\s*:\s*(\S+)\s*$", payload_text(payload))
            if not match:
                raise RuntimeError("historical analyst_task_id proof is malformed")
            return match.group(1)
    raise RuntimeError("historical analyst_task_id proof was not found")


def recover_snapshot(records: list[dict]) -> tuple[list[dict], int]:
    outputs: list[str] = []
    proof_lines: list[int] = []
    for record in records:
        payload = record.get("payload", {})
        if (
            payload.get("type") == "custom_tool_call_output"
            and payload.get("call_id") in SNAPSHOT_CALL_IDS
        ):
            outputs.append(payload_text(payload))
            proof_lines.append(record["__line_no"])
    if len(outputs) != len(SNAPSHOT_CALL_IDS):
        raise RuntimeError(
            f"expected {len(SNAPSHOT_CALL_IDS)} snapshot outputs, found {len(outputs)}"
        )

    pattern = re.compile(
        r"\[(M2-N1-\d{4})\]\r?\n"
        r"裁决：(.*?)\r?\n"
        r"余疑：(.*?)(?:\r?\n\r?\n|$)",
        re.DOTALL,
    )
    rows: list[dict] = []
    for output in outputs:
        for match in pattern.finditer(output):
            rows.append(
                {
                    "batch_id": match.group(1),
                    "adjudicator_reading": match.group(2),
                    "remaining_uncertainty": match.group(3).rstrip("\r\n"),
                }
            )

    ids = [row["batch_id"] for row in rows]
    if len(rows) != 82 or len(set(ids)) != 82:
        raise RuntimeError(
            f"snapshot coverage mismatch: rows={len(rows)} unique={len(set(ids))}"
        )
    if ids[0] != "M2-N1-0085" or ids[-1] != "M2-N1-0167":
        raise RuntimeError(f"unexpected snapshot boundary: {ids[0]}..{ids[-1]}")
    return rows, max(proof_lines)


def find_trusted_proof_line(records: list[dict], after_line: int) -> int:
    for record in records:
        if record["__line_no"] <= after_line:
            continue
        payload = record.get("payload", {})
        if TRUSTED_SHA256 in payload_text(payload):
            return record["__line_no"]
    raise RuntimeError("trusted SHA-256 proof was not found after the snapshot")


def apply_unified_diff(text: str, diff: str, label: str) -> str:
    lines = diff.splitlines()
    index = 0
    hunk_number = 0
    while index < len(lines):
        if not lines[index].startswith("@@"):
            index += 1
            continue
        hunk_number += 1
        index += 1
        body: list[str] = []
        while index < len(lines) and not lines[index].startswith("@@"):
            body.append(lines[index])
            index += 1

        old_lines = [line[1:] for line in body if line.startswith((" ", "-"))]
        new_lines = [line[1:] for line in body if line.startswith((" ", "+"))]
        old_block = "\n".join(old_lines)
        new_block = "\n".join(new_lines)
        cardinality = text.count(old_block)
        if cardinality != 1:
            raise RuntimeError(
                f"{label} hunk {hunk_number}: old block cardinality is {cardinality}"
            )
        text = text.replace(old_block, new_block, 1)
    if hunk_number == 0:
        raise RuntimeError(f"{label}: no unified-diff hunks found")
    return text


def parse_ordered_replacements(tool_input: str) -> list[tuple[str, str]]:
    body_match = re.search(
        r"\$replacements=\[ordered\]@\{(.*?)\};\s*foreach\(\$old",
        tool_input,
        re.DOTALL,
    )
    if not body_match:
        raise RuntimeError("historical ordered replacement table is malformed")
    quoted = r"'((?:''|[^'])*)'"
    pair_pattern = re.compile(quoted + r"\s*=\s*" + quoted, re.DOTALL)
    pairs = [
        (match.group(1).replace("''", "'"), match.group(2).replace("''", "'"))
        for match in pair_pattern.finditer(body_match.group(1))
    ]
    if len(pairs) != 13:
        raise RuntimeError(f"expected 13 ordered replacements, found {len(pairs)}")
    return pairs


def replay_history(
    records: list[dict], text: str, after_line: int, before_line: int
) -> tuple[str, list[dict]]:
    replayed: list[dict] = []
    for record in records:
        line_no = record["__line_no"]
        if not (after_line < line_no < before_line):
            continue
        payload = record.get("payload", {})

        if (
            payload.get("type") == "custom_tool_call"
            and payload.get("call_id") == ORDERED_REPLACEMENT_CALL_ID
        ):
            pairs = parse_ordered_replacements(payload_text(payload, "input"))
            for old, new in pairs:
                cardinality = text.count(old)
                if cardinality != 1:
                    raise RuntimeError(
                        f"line {line_no} ordered replacement cardinality is {cardinality}: {old}"
                    )
                text = text.replace(old, new, 1)
            replayed.append(
                {"line": line_no, "kind": "ordered_replacements", "count": len(pairs)}
            )
            continue

        if (
            record.get("type") == "event_msg"
            and payload.get("type") == "patch_apply_end"
            and payload.get("success") is True
        ):
            changes = payload.get("changes", {})
            targets = [name for name in changes if name.endswith("\\" + TARGET_NAME)]
            if not targets:
                continue
            if len(targets) != 1:
                raise RuntimeError(f"line {line_no}: ambiguous target changes")
            change = changes[targets[0]]
            text = apply_unified_diff(
                text, change.get("unified_diff", ""), f"history line {line_no}"
            )
            replayed.append({"line": line_no, "kind": "successful_patch"})

    patch_count = sum(step["kind"] == "successful_patch" for step in replayed)
    replacement_count = sum(step["kind"] == "ordered_replacements" for step in replayed)
    if patch_count != 10 or replacement_count != 1:
        raise RuntimeError(
            f"historical replay coverage mismatch: patches={patch_count}, "
            f"replacement_tables={replacement_count}"
        )
    return text, replayed


def main() -> None:
    root_records = load_jsonl(ROOT_LOG)
    producer_records = load_jsonl(PRODUCER_LOG)
    analyst_task_id = recover_analyst_task_id(producer_records)
    rows, snapshot_line = recover_snapshot(root_records)
    trusted_proof_line = find_trusted_proof_line(root_records, snapshot_line)

    document = {"analyst_task_id": analyst_task_id, "batch_decisions": rows}
    text = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    text, replayed = replay_history(
        root_records, text, snapshot_line, trusted_proof_line
    )
    recovered_bytes = text.encode("utf-8")
    actual_sha256 = hashlib.sha256(recovered_bytes).hexdigest().upper()
    if actual_sha256 != TRUSTED_SHA256:
        raise RuntimeError(
            f"recovery hash mismatch: expected {TRUSTED_SHA256}, got {actual_sha256}"
        )

    output_dir = Path(__file__).resolve().parent
    output_path = output_dir / TARGET_NAME
    if output_path.exists():
        existing_sha = hashlib.sha256(output_path.read_bytes()).hexdigest().upper()
        if existing_sha != TRUSTED_SHA256:
            raise RuntimeError(
                f"refusing to overwrite existing recovery artifact with SHA {existing_sha}"
            )
    else:
        output_path.write_bytes(recovered_bytes)

    provenance = {
        "artifact": TARGET_NAME,
        "sha256": actual_sha256,
        "bytes": len(recovered_bytes),
        "source_logs": [str(ROOT_LOG), str(PRODUCER_LOG)],
        "snapshot_output_call_ids": sorted(SNAPSHOT_CALL_IDS),
        "snapshot_last_line": snapshot_line,
        "trusted_sha_proof_line": trusted_proof_line,
        "analyst_task_id": analyst_task_id,
        "replay": replayed,
        "constraints": {
            "candidate_tree_read": False,
            "prepare_candidate_run": False,
            "formal_build_or_data_write": False,
        },
    }
    provenance_path = output_dir / f"{TARGET_NAME}.provenance.json"
    provenance_bytes = (
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n"
    ).encode("utf-8")
    if provenance_path.exists():
        if provenance_path.read_bytes() != provenance_bytes:
            raise RuntimeError("refusing to overwrite a different provenance record")
    else:
        provenance_path.write_bytes(provenance_bytes)

    print(f"RECOVERED={output_path}")
    print(f"SHA256={actual_sha256}")
    print(f"BYTES={len(recovered_bytes)}")
    print(f"ROWS={len(rows)} PATCHES=10 ORDERED_REPLACEMENTS=13")
    print(f"PROVENANCE={provenance_path}")


if __name__ == "__main__":
    main()
