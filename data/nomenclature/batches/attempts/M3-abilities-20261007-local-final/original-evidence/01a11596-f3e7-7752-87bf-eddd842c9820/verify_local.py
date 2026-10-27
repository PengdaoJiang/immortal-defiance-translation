"""Read-only input checks and in-memory local delta checks; writes this job only.

No subject/table generation, source transformation, literary decision, or gate.
After freeze, run with --stdout to avoid rewriting the locked report.
"""
from pathlib import Path
import hashlib
import json
import sys

JOB = Path(__file__).resolve().parent
ROOT = Path(r".")
TASK = "01a11596-f3e7-7752-87bf-eddd842c9820"
AF = "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01/producer.md"
AY = "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-05/producer.md"
AY_LOCK = "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-05/handoff-locks.json"
C_LOCK = "build/cli-construction/m3-ready-independent-counters-20261007-bf/job-02/handoff-locks.json"
A = "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/adjudication.md"
EXPECTED = {
    "AGENTS.md": "6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F",
    AF: "F35FCD4EBC0F38B5C35CC8CBA3C3E227B3B21CFF455596BAB977A848B81F2412",
    AY: "FF1676B5E246CAF82DBC198D16F3F83872D0CBC91B3CF613ED7DE26B7D984186",
    AY_LOCK: "A125A1C2A82E5BD4D9690CB40AF840CD02FEBEDDFA8540AA1A9C11E1620F572F",
    C_LOCK: "E84F45E6A5DE6B3E987D4AA05037B69E473F74296ECA893BE6350E9815E86626",
    A: "EE41A1A0801614C8FC8BD24418438E0DDC6FF74037C39421050DAD884F79C9FD",
    "build/zh-critical.txt": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
    "build/manifests/paragraphs.jsonl": "4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD",
    "data/editorial/m2-chinese-nomenclature-snapshot.json": "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def references(value):
    if isinstance(value, dict):
        if "path" in value and "sha256" in value:
            yield value
        else:
            for member in value.values():
                yield from references(member)
    elif isinstance(value, list):
        for member in value:
            yield from references(member)


def main():
    if (JOB / "handoff-locks.json").exists() and "--stdout" not in sys.argv:
        raise SystemExit("Frozen job: use --stdout; do not overwrite verification.json")
    checks = []
    inputs = {}
    for rel, expected in EXPECTED.items():
        actual = sha(ROOT / rel)
        assert actual == expected, rel
        inputs[rel] = {"path": rel, "sha256": actual}
    checks.append("Nine direct specified/initial input locks match")
    ref_count = 0
    for rel in (AY_LOCK, C_LOCK):
        for ref in references(read(ROOT / rel)):
            path = Path(ref["path"])
            path = path if path.is_absolute() else ROOT / path
            actual = sha(path)
            assert actual == ref["sha256"].upper(), str(path)
            normalized = path.relative_to(ROOT).as_posix()
            inputs[normalized] = {"path": normalized, "sha256": actual}
            ref_count += 1
    checks.append("Every path/hash reference in both locked handoffs matches")
    with (JOB / "stdout.jsonl").open(encoding="utf-8-sig") as stream:
        identity = json.loads(next(stream))
    assert identity == {"type": "thread.started", "thread_id": TASK}
    assert TASK not in {
        "01a11487-b58d-7141-8072-09e21240baa6",
        "01a1154b-062a-76e2-a579-8b55c69f7f61",
        "01a11568-c37d-7b10-8e17-54ee3a918880",
        "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
    }
    checks.append("Identity is first thread.started, distinct from old P/C/A")
    delta = read(JOB / "precise-delta.json")
    assert delta["producer_task_id"] == TASK and not delta["formal_acceptance"]
    original = {rel: (ROOT / rel).read_text(encoding="utf-8-sig") for rel in (AF, AY)}
    effective = dict(original)
    assert len(delta["operations"]) == 7
    ids = []
    for op in delta["operations"]:
        rel = op["input_path"]
        assert rel in original and sha(ROOT / rel) == op["input_sha256"]
        old, new = op["old"], op["new"]
        assert original[rel].count(old) == 1 and effective[rel].count(old) == 1
        assert old in original[rel].splitlines()[op["line_at_locked_input"] - 1]
        assert old != new
        effective[rel] = effective[rel].replace(old, new, 1)
        ids.append(op["id"])
    assert len(set(ids)) == 7
    # Reverse every substitution: all unselected bytes in the text view remain.
    recovered = dict(effective)
    for op in reversed(delta["operations"]):
        rel = op["input_path"]
        assert recovered[rel].count(op["new"]) == 1
        recovered[rel] = recovered[rel].replace(op["new"], op["old"], 1)
    assert recovered == original
    checks.append("Seven exact locations apply once and reverse exactly in memory")
    old_primary = original[AF].splitlines()[396]
    assert old_primary in effective[AF] and "spiritual consciousness" in old_primary
    assert "| 2330 换位 | Exchange Places；" in effective[AF]
    assert "the shift toward truth and falsity" in effective[AY]
    shift_lines = [line for line in effective[AF].splitlines() if "Shift Forms" in line]
    assert len(shift_lines) == 1 and "反例Shift Forms" in shift_lines[0]
    checks.append("Old Shift Forms survives only as rejected example; retained main names unchanged")
    evidence = read(JOB / "source-evidence.json")
    assert evidence["sha256"] == EXPECTED["build/manifests/paragraphs.jsonl"]
    paragraphs = {p["paragraph_id"]: p for p in evidence["paragraphs"]}
    assert len(paragraphs) == evidence["paragraph_count"] == 77
    expected_ids = set()
    for w in evidence["windows"]:
        expected_ids.update(f'{w["unit"]}-P{n:04}' for n in range(w["start"], w["end"] + 1))
    assert expected_ids == set(paragraphs)
    critical = (ROOT / "build/zh-critical.txt").read_text(encoding="utf-8-sig")
    matched = 0
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8-sig") as stream:
        for line in stream:
            row = json.loads(line)
            if row["paragraph_id"] in paragraphs:
                entry = paragraphs[row["paragraph_id"]]
                assert all(entry[k] == row[k] for k in entry)
                assert hashlib.sha256(entry["zh_critical"].encode("utf-8")).hexdigest().upper() == entry["critical_sha256"]
                assert entry["zh_critical"] in critical
                matched += 1
    assert matched == 77
    assert len(delta["uses"]) == 7
    for use in delta["uses"]:
        assert use["voice"] and use["conditions"] and use["english"]
        assert all(anchor in paragraphs for anchor in use["anchors"])
    checks.append("Seven continuous source windows and every local use anchor match generated source")
    snapshot = read(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json")
    assert snapshot["source_critical_sha256"] == delta["source_locks"]["critical"]
    assert snapshot["chinese_projection_sha256"] == delta["source_locks"]["projection_in_m2"]
    checks.append("M2 frozen source and projection binding remains B571/F0CA; snapshot D82B")
    for ref in inputs.values():
        assert sha(ROOT / ref["path"]) == ref["sha256"]
    checks.append("Input locks unchanged at end of this bounded check")
    report = {
        "producer_task_id": TASK, "identity_event": identity,
        "date": "2026-10-07", "result": "pass", "checks": checks,
        "handoff_reference_checks_including_duplicates": ref_count,
        "unique_locked_inputs": len(inputs), "inputs": list(inputs.values()),
        "operations": 7, "local_use_groups": 7, "source_paragraphs": 77,
        "outputs_checked": [{"path": name, "sha256": sha(JOB / name)} for name in
                            ("producer.md", "precise-delta.json", "source-evidence.json", "verify_local.py")],
        "limits": "Identity/hash/anchor/local-delta checks only; no literary C/A, new full-book reading, formal table assembly, M2 recomputation, or PROJECT acceptance. F0CA is the checked snapshot binding, not a newly calculated projection.",
    }
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if "--stdout" in sys.argv:
        print(text)
    else:
        (JOB / "verification.json").write_text(text, encoding="utf-8")
        print(json.dumps({k: report[k] for k in ("result", "handoff_reference_checks_including_duplicates", "unique_locked_inputs", "operations", "source_paragraphs")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
