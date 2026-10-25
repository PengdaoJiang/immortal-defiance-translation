"""Record one real PROJECT receipt assembly, capture, and existing M3 gate update.

Only the standard pipeline performs acceptance checks. Save each actual return
before the next write, preserving datetime-bearing receipt maps without replay.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import novel_pipeline as p

REPORT = Path(__file__).with_suffix(".json")
INSTALL = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/m5-new16-m3-standard-install-20261025-attempt3.json"
SUBJECT = "019D84F6E027F96C2CF945355F3DA81223D26187322B667A0CF6E05080531C15"
CRITICAL = "B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0"


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def identity(path):
    raw = path.read_bytes()
    return {"sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}


def encode_extra(value):
    if isinstance(value, (dt.datetime, dt.date)):
        return value.isoformat()
    if isinstance(value, Path):
        return value.resolve().relative_to(ROOT).as_posix()
    raise TypeError(f"Unsupported actual result value: {type(value).__name__}")


def save(record):
    p.write_json(REPORT, json.loads(json.dumps(record, ensure_ascii=False, default=encode_extra)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipts", required=True)
    parser.add_argument("--receipts-sha256", required=True)
    args = parser.parse_args()
    if REPORT.exists():
        raise SystemExit("Actual record exists; inspect state and never replay this recorder.")
    candidate = (ROOT / args.receipts).resolve()
    candidate.relative_to(ROOT)
    assert identity(candidate)["sha256"] == args.receipts_sha256
    assert identity(ROOT / "scripts/novel_pipeline.py")["sha256"] == "81634765813850C7223C2E324AB7BDD183EF89A9F971CEF8166C02CC4525436F"
    assert identity(INSTALL)["sha256"] == "F4B6ABCFC81A3033C6B253E48F3668633A30C2E06C6410DBD9E7D88F53DC7A9B"
    installed = p.load_json(INSTALL)
    assert installed["state"] == "returned" and installed["actual_result"]["valid"]
    expected = installed["after_files"]
    assert len(expected) == 21
    for name, value in expected.items():
        assert identity(ROOT / name) == value, name
    assert p.m3_naming_snapshot_subject_sha256(installed["actual_result"], CRITICAL) == SUBJECT

    def formal_state():
        return {name: identity(ROOT / name) for name in expected}

    record = {
        "formal_writer_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "operation": "standard M3 PROJECT receipt assembly, same-return snapshot capture, existing gate locks",
        "started_at_utc": now(),
        "state": "starting receipt assembly; no new PROJECT acceptance asserted",
        "actual_package_install": {"path": INSTALL.relative_to(ROOT).as_posix(), **identity(INSTALL)},
        "candidate": {"path": candidate.relative_to(ROOT).as_posix(), **identity(candidate)},
        "pipeline": identity(ROOT / "scripts/novel_pipeline.py"),
        "subject_sha256": SUBJECT,
        "before_files": formal_state(),
        "limits": "M4 remains inactive; M5 drafts unapproved; no M6/M7 or remote operation.",
    }
    save(record)
    print("Actual standard PROJECT receipt assembly started; do not replay.", flush=True)
    try:
        assembly = p.assemble_m3_task_receipts(candidate)
        record.update(state="receipt assembly returned; capture not yet invoked",
                      assembly_finished_at_utc=now(), actual_assembly_result=assembly,
                      after_receipts=formal_state())
        save(record)
        assert assembly["valid"] and assembly["source_critical_sha256"] == CRITICAL
        actual_naming = assembly["nomenclature_report"]
        assert p.m3_naming_snapshot_subject_sha256(actual_naming, CRITICAL) == SUBJECT
        captured = p.capture_m3_naming_snapshot(actual_naming, CRITICAL, replace_stale=True)
        record.update(state="snapshot capture returned; gate not yet updated",
                      capture_finished_at_utc=now(), actual_capture_result=captured,
                      after_capture=formal_state())
        save(record)
        assert captured["valid"] and captured["complete"]

        assert identity(p.GATE_PATH) == expected["data/editorial/gate.json"]
        gate = p.load_json(p.GATE_PATH)
        decision = "english_naming_system_approved"
        locks = gate["artifact_locks"][decision]
        assert len(locks) == 12
        assert {row["path"] for row in locks} == p.DECISION_REQUIRED_LOCK_PATHS[decision]
        assert not gate["editorial_decisions"][decision]
        assert not gate["editorial_decisions"]["pilot_translation_approved"]
        assert not gate["editorial_decisions"]["style_guide_frozen"]
        for row in locks:
            assert set(row) == {"path", "sha256"}
            assert row["path"] in expected
            row["sha256"] = identity(ROOT / row["path"])["sha256"]
        gate["editorial_decisions"][decision] = True

        def check_gate():
            actual = p.load_json(p.GATE_PATH)
            decisions = p.validate_editorial_decisions(actual)
            result = p.validate_gate_artifact_locks(actual, decisions)
            assert decisions[decision] and result["verified"][decision]
            assert all(result["verified"][name] for name, enabled in decisions.items() if enabled)
            assert not decisions["pilot_translation_approved"] and not decisions["style_guide_frozen"]
            record["actual_gate_lock_check"] = result

        p._atomic_replace_file_set({p.GATE_PATH: (json.dumps(gate, ensure_ascii=False, indent=2) + "\n").encode("utf-8")}, verify=check_gate)
        stale_archive = p.M3_NAMING_SNAPSHOT_PATH.parent / "history" / (p.M3_NAMING_SNAPSHOT_PATH.stem + "-" + expected["data/editorial/m3-english-naming-snapshot.json"]["sha256"] + ".json")
        assert identity(stale_archive) == expected["data/editorial/m3-english-naming-snapshot.json"]
        record.update(state="standard PROJECT registration, capture and M3 gate complete",
                      finished_at_utc=now(), after_files=formal_state(),
                      stale_snapshot_archive={"path": stale_archive.relative_to(ROOT).as_posix(), **identity(stale_archive)})
        save(record)
        print(json.dumps({"state": record["state"], "project_complete": captured["complete"],
                          "snapshot": identity(p.M3_NAMING_SNAPSHOT_PATH),
                          "registry": identity(p.TASK_RECEIPTS_PATH),
                          "report_sha256": identity(REPORT)["sha256"]}, ensure_ascii=False), flush=True)
    except BaseException as exc:
        record.update(state="raised; inspect saved actual step and formal state before any continuation",
                      failed_at_utc=now(), exception_type=type(exc).__name__, exception=str(exc),
                      traceback=traceback.format_exc(), exception_report=getattr(exc, "report", None),
                      after_exception=formal_state())
        save(record)
        raise


if __name__ == "__main__":
    main()
