"""Recover the lost N0 adjudication inputs from immutable Codex JSONL history.

The script is deliberately hash-gated.  It writes only beside itself and stops
at the first historical-phase or final-artifact mismatch.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SESSIONS = Path(r"[local-profile]\.codex\sessions")

MAIN = SESSIONS / r"2026\08\08\rollout-2026-08-08T14-42-17-019fe01b-acc1-7ae3-938f-aafcc089fead.jsonl"
PARENT = SESSIONS / r"2026\08\31\rollout-2026-08-31T02-43-25-01a053fb-ca23-7091-a602-512303765a7b.jsonl"
CHUNK36 = SESSIONS / r"2026\08\31\rollout-2026-08-31T06-27-49-01a054c9-3a3b-7a30-86ce-d6df06b1ade0.jsonl"
CHUNK5 = SESSIONS / r"2026\08\31\rollout-2026-08-31T09-51-26-01a05583-a570-7ed0-9f9a-dab65244520f.jsonl"
CHUNK7 = SESSIONS / r"2026\08\31\rollout-2026-08-31T09-54-58-01a05586-e079-7711-9881-102e19ddde93.jsonl"

TARGETS = {
    "n0-manual-chunk1.json": "D05D1A66765235408F67C56BD36FFD65C499D7E60EA50E63850F0F83FD6A8BEC",
    "n0-manual-chunk2.json": "A7148E45B33109FA767BC00DD6CE04E7D9578FB6E3564F70969BD5EF61C0A594",
    "n0-manual-chunk3.json": "7EA56E31C88DEA6F1DCE49639C4EB9E3B725BA64224B356A36807FA15EF0FEB5",
    "n0-manual-chunk4.json": "B60838C2B8DB0F86986C62B7EB7D2528642F30EC496FC78D9F5221980314AE92",
    "n0-manual-chunk5.json": "492683CE9AAB26A42BD3D5B4EBE86BECAECCAECBE134878071E44546315E9952",
    "n0-manual-chunk6.json": "E26509084273A53297F0F3CC8C4408598FD1EFEF6A6936A5D9A1CE54EF04934B",
    "n0-manual-chunk7.json": "AD2832AEB0B415D23C403F90BBD19A9D90A1CC64581D640BC55C0E68DA366295",
    "adjudication-decisions.json": "92B66B16121DAE4CDDD1FCE9F4914CF86A9E7CBA0AA4C32BE205F50E1369D593",
}

# Each tuple is (session, add-event line, ordered actions).  A patch action is
# recovered from payload.changes; a shell action replays an exact logged,
# file-local rewrite after redirecting its one target into recovery/.
PROPOSAL_CHAINS = {
    "n0-manual-chunk1.json": (PARENT, 25144, [("patch", PARENT, 25153), ("patch", PARENT, 25164), ("patch", PARENT, 25177), ("patch", MAIN, 76871), ("patch", MAIN, 77267)]),
    "n0-manual-chunk2.json": (PARENT, 25207, [("patch", PARENT, 25216), ("shell", PARENT, 25228), ("shell", PARENT, 25232), ("patch", MAIN, 76871), ("patch", MAIN, 77272), ("patch", MAIN, 77491)]),
    "n0-manual-chunk3.json": (CHUNK36, 16280, [("patch", CHUNK36, 16294), ("patch", CHUNK36, 16303), ("patch", CHUNK36, 16317), ("patch", MAIN, 77486)]),
    "n0-manual-chunk4.json": (PARENT, 25268, [("patch", PARENT, 25277), ("shell", PARENT, 25284), ("shell", PARENT, 25291), ("shell", PARENT, 25295), ("patch", PARENT, 25316), ("shell", PARENT, 25324), ("patch", PARENT, 25339), ("shell", PARENT, 25347), ("patch", PARENT, 25366), ("shell", PARENT, 25374), ("shell", PARENT, 25407), ("shell", PARENT, 25411), ("patch", MAIN, 76945), ("patch", MAIN, 77486)]),
    "n0-manual-chunk5.json": (PARENT, 25393, [("shell", PARENT, 25426), ("shell", PARENT, 25430), ("patch", PARENT, 25450), ("shell", PARENT, 25458), ("patch", MAIN, 76945), ("patch", CHUNK5, 26664), ("patch", CHUNK5, 26677), ("patch", CHUNK5, 26686), ("patch", CHUNK5, 26698), ("patch", MAIN, 77486)]),
    "n0-manual-chunk6.json": (CHUNK36, 16497, [("patch", CHUNK36, 16521), ("patch", CHUNK36, 16543), ("patch", MAIN, 77486)]),
    "n0-manual-chunk7.json": (CHUNK7, 26670, [("patch", CHUNK7, 26682), ("patch", MAIN, 77528), ("patch", MAIN, 77589)]),
}

DECISION_GENERATOR_LINE = 75815
DECISION_NOTE_LINES = (75925, 75929, 75933)
DECISION_PATCH_LINES = (75842, 75852, 75974, 76009, 77188, 77194)
DECISION_PHASE_HASHES = {
    "generated": "10CFF6A9B2F9BB99CE6C238A4ED471761DE168C324E0F80E6CAB91B61EDA25C9",
    "special_patches": "3A2B088C642A121BA8BCB74C0BAF8C944F723F2FC0F359DCA0CB713FF804C84F",
    "note_75925": "F195FC12C5A08A0C9C4BBDAE31841B5B7CCD284ED031771E46EE409CF21931F5",
    "note_75929": "28CADE7847929D66009847E3C1AB48D2C18B7D59D2AA5E1C1F764D1E8F10923A",
    "note_75933": "3068480FA9BA4EC62F25FBB38F066900AEB45BD08379B509A3608DC942BB88D8",
}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_sha(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def load_events() -> dict[tuple[Path, int], dict]:
    wanted: dict[Path, set[int]] = {}

    def want(path: Path, line: int) -> None:
        wanted.setdefault(path, set()).add(line)

    for _, (source, add_line, actions) in PROPOSAL_CHAINS.items():
        want(source, add_line)
        for _, path, line in actions:
            want(path, line)
    want(MAIN, DECISION_GENERATOR_LINE)
    for line in DECISION_NOTE_LINES + DECISION_PATCH_LINES:
        want(MAIN, line)

    found: dict[tuple[Path, int], dict] = {}
    for path, lines in wanted.items():
        if not path.is_file():
            raise RuntimeError(f"missing source session: {path}")
        for number, raw in enumerate(path.open("r", encoding="utf-8"), 1):
            if number in lines:
                found[(path, number)] = json.loads(raw)
                if len([key for key in found if key[0] == path]) == len(lines):
                    break
        missing = sorted(line for line in lines if (path, line) not in found)
        if missing:
            raise RuntimeError(f"missing JSONL events in {path}: {missing}")
    return found


def change_for(event: dict, filename: str) -> dict:
    changes = event.get("payload", {}).get("changes")
    if not isinstance(changes, dict):
        raise RuntimeError(f"event has no patch change map for {filename}")
    matches = [value for path, value in changes.items() if PureWindowsPath(path).name == filename]
    if len(matches) != 1:
        raise RuntimeError(f"expected one change for {filename}, found {len(matches)}")
    return matches[0]


HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def apply_unified_diff(text: str, diff: str, label: str) -> str:
    """Apply an event_msg unified diff with strict context and count checks."""
    source = text.splitlines()
    patch = diff.splitlines()
    output: list[str] = []
    source_pos = 0
    i = 0
    while i < len(patch):
        match = HUNK_RE.match(patch[i])
        if not match:
            i += 1
            continue
        old_start = int(match.group(1)) - 1
        old_count = int(match.group(2) or "1")
        new_count = int(match.group(4) or "1")
        if old_start < source_pos:
            raise RuntimeError(f"overlapping hunk in {label}")
        output.extend(source[source_pos:old_start])
        source_pos = old_start
        consumed = produced = 0
        i += 1
        while i < len(patch) and not patch[i].startswith("@@ "):
            line = patch[i]
            if line.startswith("\\ No newline at end of file"):
                i += 1
                continue
            if not line:
                raise RuntimeError(f"malformed empty diff line in {label}")
            marker, value = line[0], line[1:]
            if marker == " ":
                if source_pos >= len(source) or source[source_pos] != value:
                    raise RuntimeError(f"context mismatch in {label}: {value!r}")
                output.append(value)
                source_pos += 1
                consumed += 1
                produced += 1
            elif marker == "-":
                if source_pos >= len(source) or source[source_pos] != value:
                    raise RuntimeError(f"deletion mismatch in {label}: {value!r}")
                source_pos += 1
                consumed += 1
            elif marker == "+":
                output.append(value)
                produced += 1
            else:
                break
            i += 1
        if consumed != old_count or produced != new_count:
            raise RuntimeError(
                f"hunk count mismatch in {label}: old {consumed}/{old_count}, new {produced}/{new_count}"
            )
    output.extend(source[source_pos:])
    # All recovered historical artifacts were verified as UTF-8, LF, final-LF.
    return "\n".join(output) + "\n"


def recover_proposals(events: dict[tuple[Path, int], dict]) -> None:
    for filename, (source, add_line, actions) in PROPOSAL_CHAINS.items():
        initial = change_for(events[(source, add_line)], filename)
        if initial.get("type") != "add" or not isinstance(initial.get("content"), str):
            raise RuntimeError(f"historical add event malformed for {filename}")
        text = initial["content"]
        output = OUT / filename
        output.write_bytes(text.encode("utf-8"))
        for action, path, line in actions:
            if action == "patch":
                change = change_for(events[(path, line)], filename)
                if change.get("type") != "update" or not isinstance(change.get("unified_diff"), str):
                    raise RuntimeError(f"historical update event malformed for {filename} at {path}:{line}")
                text = apply_unified_diff(
                    output.read_text(encoding="utf-8"),
                    change["unified_diff"],
                    f"{path.name}:{line}:{filename}",
                )
                output.write_text(text, encoding="utf-8", newline="\n")
            elif action == "shell":
                command = extract_shell_command(events[(path, line)]).replace(
                    f"build/staging/m2-repair-20260828-candidate/adjudication-proposals/{filename}",
                    f"build/staging/recovery/{filename}",
                )
                run_pwsh(command, f"historical proposal rewrite at {path.name}:{line}")
            else:
                raise RuntimeError(f"unknown proposal recovery action: {action}")
        actual = file_sha(output)
        if actual != TARGETS[filename]:
            raise RuntimeError(f"{filename} SHA mismatch: {actual} != {TARGETS[filename]}")
        document = json.loads(text)
        if len(document.get("batch_decisions", [])) != 18:
            raise RuntimeError(f"{filename} does not contain 18 batch decisions")


def extract_shell_command(event: dict) -> str:
    wrapper = event.get("payload", {}).get("input")
    if not isinstance(wrapper, str):
        raise RuntimeError("historical exec event has no input")
    match = re.search(r'(?:\bcmd|"cmd")\s*:\s*("(?:\\.|[^"\\])*")', wrapper, re.S)
    if not match:
        raise RuntimeError("could not extract historical shell command")
    return json.loads(match.group(1))


def run_pwsh(command: str, label: str) -> None:
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.run(
        ["pwsh", "-NoProfile", "-NonInteractive", "-Command", command],
        cwd=ROOT,
        env=env,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if proc.returncode:
        raise RuntimeError(f"{label} failed ({proc.returncode}):\n{proc.stdout}\n{proc.stderr}")


def assert_phase(path: Path, label: str) -> None:
    expected = DECISION_PHASE_HASHES[label]
    actual = file_sha(path)
    if actual != expected:
        raise RuntimeError(f"decision phase {label} SHA mismatch: {actual} != {expected}")


def recover_decisions(events: dict[tuple[Path, int], dict]) -> None:
    decision = OUT / "adjudication-decisions.json"
    command = extract_shell_command(events[(MAIN, DECISION_GENERATOR_LINE)])
    command = command.replace(
        "build/staging/m2-repair-20260828-candidate/adjudication-decisions.json",
        "build/staging/recovery/adjudication-decisions.json",
    ).replace(
        "'build/staging/m2-repair-20260828-candidate').Path",
        "'build/staging/recovery').Path",
    )
    old_items = "Import-Csv -LiteralPath 'build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv' -Delimiter \"`t\" -Encoding utf8 | ForEach-Object { $itemById[$_.item_id] = $_ }"
    formal_items = "Get-Content -LiteralPath 'data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl' -Encoding utf8 | ForEach-Object { $row = $_ | ConvertFrom-Json; $itemById[$row.item_id] = $row }"
    if old_items not in command:
        raise RuntimeError("historical generator item-source statement drifted")
    command = command.replace(old_items, formal_items)
    run_pwsh(command, "historical decision generator")
    assert_phase(decision, "generated")

    for line in DECISION_PATCH_LINES[:2]:
        diff = change_for(events[(MAIN, line)], decision.name)["unified_diff"]
        decision.write_text(
            apply_unified_diff(decision.read_text(encoding="utf-8"), diff, f"{MAIN.name}:{line}:{decision.name}"),
            encoding="utf-8",
            newline="\n",
        )
    assert_phase(decision, "special_patches")

    for line in DECISION_NOTE_LINES:
        note_command = extract_shell_command(events[(MAIN, line)]).replace(
            "build/staging/m2-repair-20260828-candidate/adjudication-decisions.json",
            "build/staging/recovery/adjudication-decisions.json",
        )
        run_pwsh(note_command, f"historical decision note command at {MAIN.name}:{line}")
        assert_phase(decision, f"note_{line}")

    for line in DECISION_PATCH_LINES[2:]:
        diff = change_for(events[(MAIN, line)], decision.name)["unified_diff"]
        decision.write_text(
            apply_unified_diff(decision.read_text(encoding="utf-8"), diff, f"{MAIN.name}:{line}:{decision.name}"),
            encoding="utf-8",
            newline="\n",
        )

    actual = file_sha(decision)
    if actual != TARGETS[decision.name]:
        raise RuntimeError(f"{decision.name} SHA mismatch: {actual} != {TARGETS[decision.name]}")
    document = json.loads(decision.read_text(encoding="utf-8"))
    if len(document.get("batch_decisions", [])) != 303:
        raise RuntimeError("recovered decision core does not contain 303 batches")
    special_ids = {
        "M2-N0-V03-02", "M2-N0-V06-15", "M2-N0-V07-04", "M2-N0-V07-05",
        "M2-N0-V07-06", "M2-N0-V07-16", "M2-N0-V08-05", "M2-N0-V09-06",
        "M2-N0-V09-21", "M2-N0-V09-25", "M2-N1-0010", "M2-N1-0014",
        "M2-N1-0036", "M2-N1-0039", "M2-N1-0042", "M2-N1-0051",
        "M2-N1-0065", "M2-N1-0120",
    }
    found = {row["batch_id"] for row in document["batch_decisions"] if row["batch_id"] in special_ids}
    if found != special_ids:
        raise RuntimeError(f"manual special batch census mismatch: {sorted(special_ids - found)}")


def main() -> int:
    if ROOT != Path(r"."):
        raise RuntimeError(f"unexpected repository root: {ROOT}")
    events = load_events()
    recover_proposals(events)
    recover_decisions(events)
    for filename, expected in TARGETS.items():
        actual = file_sha(OUT / filename)
        print(f"{filename}\t{actual}\t{'OK' if actual == expected else 'MISMATCH'}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"RECOVERY FAILED: {exc}", file=sys.stderr)
        raise
