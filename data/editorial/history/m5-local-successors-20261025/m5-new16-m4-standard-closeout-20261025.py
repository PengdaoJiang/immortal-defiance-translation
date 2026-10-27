"""Save the actual standard M4 assembly before updating existing gate locks.

This recorder delegates acceptance to the existing pipeline. It never invents
literary receipts or replays an uncertain transaction.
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
EXPECTED = {
    "scripts/novel_pipeline.py": "81634765813850C7223C2E324AB7BDD183EF89A9F971CEF8166C02CC4525436F",
    "data/governance/task-receipts.tsv": "E3342A5AE7D1CA0FBC00538491FF48D9F2055F1D2139D834B41BE1BF21CD13B1",
    "data/editorial/pilot-approval.json": "653E32E342D998ECFDE551BD4E28A830C371DEBBC5F7CF080983FEC0C47E09AD",
    "data/editorial/style-freeze.json": "466A9F2BA21C0B169713CA39F1007402B7499E13867A659B0493E84547D0C98F",
    "data/editorial/gate.json": "00E70130E2CBC06DBAC686756EF838B902F98C2978B59D7D513228C55D16EEC5",
    "data/editorial/m2-chinese-nomenclature-snapshot.json": "0CE4A1F2561273CBC0F1C30F889A66FAF8FB988F21463E6FF6995BA9AA49D904",
    "data/editorial/m3-english-naming-snapshot.json": "5CF857F5379A1CDD0D59DE7A44B72F33D686AD6AB8BAB9FB48D2578CC8C37999",
    "build/zh-critical.txt": "B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0",
}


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


def formal_state():
    return {name: identity(ROOT / name) for name in EXPECTED}


def main():
    parser = argparse.ArgumentParser()
    for label in ("pilot", "style", "receipts"):
        parser.add_argument("--" + label, required=True)
        parser.add_argument("--" + label + "-sha256", required=True)
    args = parser.parse_args()
    if REPORT.exists():
        raise SystemExit("Actual record exists; inspect state and never replay this recorder.")
    candidates = {}
    for label in ("pilot", "style", "receipts"):
        path = (ROOT / getattr(args, label)).resolve()
        path.relative_to(ROOT)
        assert identity(path)["sha256"] == getattr(args, label + "_sha256"), label
        candidates[label] = path
    for name, sha in EXPECTED.items():
        assert identity(ROOT / name)["sha256"] == sha, name
    histories = {}
    for name in ("data/editorial/pilot-approval.json", "data/editorial/style-freeze.json"):
        source = ROOT / name
        history = source.parent / "history" / f"{source.stem}-{EXPECTED[name]}.json"
        assert identity(history) == identity(source)
        histories[history.relative_to(ROOT).as_posix()] = identity(history)

    record = {
        "formal_writer_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "started_at_utc": now(),
        "state": "standard M4 assembly starting; pilot/style gates inactive",
        "before_files": formal_state(),
        "candidates": {label: {"path": path.relative_to(ROOT).as_posix(), **identity(path)}
                       for label, path in candidates.items()},
        "candidate_subjects": {label: p.governed_subject_sha256(p.load_json(candidates[label]))
                               for label in ("pilot", "style")},
        "stale_control_archives": histories,
        "limits": "Actual complete standard return; unchanged literary work inherited. M5 drafts unapproved. No M6/M7 or remote operation.",
    }
    save(record)
    result = None

    def assemble_once():
        nonlocal result
        result = p.assemble_m4_task_receipts(candidates["receipts"])

    print("Actual standard M4 assembly started; do not replay.", flush=True)
    try:
        p._atomic_replace_file_set({
            p.PILOT_APPROVAL_PATH: candidates["pilot"].read_bytes(),
            p.STYLE_FREEZE_PATH: candidates["style"].read_bytes(),
        }, verify=assemble_once)
        record.update(state="controls installed and receipts registered; gate not yet updated",
                      assembly_finished_at_utc=now(), actual_assembly_result=result,
                      after_assembly=formal_state())
        save(record)
        assert result["valid"] and result["pilot_report"]["complete"] and result["style_report"]["complete"]
        assert identity(p.GATE_PATH)["sha256"] == EXPECTED["data/editorial/gate.json"]
        gate = p.load_json(p.GATE_PATH)
        for decision, control in (("pilot_translation_approved", p.PILOT_APPROVAL_PATH),
                                  ("style_guide_frozen", p.STYLE_FREEZE_PATH)):
            assert not gate["editorial_decisions"][decision]
            relative = control.relative_to(ROOT).as_posix()
            matches = [row for row in gate["artifact_locks"][decision] if row["path"] == relative]
            assert len(matches) == 1
            matches[0]["sha256"] = identity(control)["sha256"]
            gate["editorial_decisions"][decision] = True

        def check_gate():
            actual = p.load_json(p.GATE_PATH)
            decisions = p.validate_editorial_decisions(actual)
            checks = p.validate_gate_artifact_locks(actual, decisions)
            assert all(decisions.values()) and all(checks["verified"].values())
            record["actual_gate_lock_check"] = checks

        p._atomic_replace_file_set({p.GATE_PATH: (json.dumps(gate, ensure_ascii=False, indent=2) + "\n").encode("utf-8")}, verify=check_gate)
        record.update(state="standard M4 assembly and necessary gate locks complete",
                      finished_at_utc=now(), after_files=formal_state())
        save(record)
        print(json.dumps({"state": record["state"], "receipt_count": result["receipt_count"],
                          "pilot_complete": result["pilot_report"]["complete"],
                          "style_complete": result["style_report"]["complete"],
                          "report_sha256": identity(REPORT)["sha256"]}, ensure_ascii=False), flush=True)
    except BaseException as exc:
        record.update(state="raised; inspect actual saved result and formal state before continuation",
                      failed_at_utc=now(), exception_type=type(exc).__name__, exception=str(exc),
                      traceback=traceback.format_exc(), exception_report=getattr(exc, "report", None),
                      after_exception=formal_state())
        if result is not None:
            record["actual_assembly_result"] = result
        save(record)
        raise


if __name__ == "__main__":
    main()
