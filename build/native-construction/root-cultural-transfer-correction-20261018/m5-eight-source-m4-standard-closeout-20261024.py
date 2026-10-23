"""Run the existing M4 assembly once on the independently accepted exact controls.

This generated local runner does not replace literary review or pipeline QA.
The complete actual assembly return is saved before updating the two M4 gate
decisions. Never rerun after an uncertain outcome without inspecting the record
and the real receipt registry.
"""
from datetime import datetime, timezone
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import novel_pipeline as p


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def encode_datetime(value):
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(f"Unsupported report value: {type(value).__name__}")


def save(path, record):
    p.atomic_write_text(path, json.dumps(record, ensure_ascii=False, indent=2,
                                       default=encode_datetime) + "\n")


def main():
    parser = argparse.ArgumentParser()
    for label in ("pilot", "style", "receipts"):
        parser.add_argument("--" + label, required=True)
        parser.add_argument("--" + label + "-sha256", required=True)
    args = parser.parse_args()
    candidates = {}
    for label in ("pilot", "style", "receipts"):
        path = (ROOT / getattr(args, label)).resolve()
        path.relative_to(ROOT)
        assert digest(path) == getattr(args, label + "_sha256"), label
        candidates[label] = path

    expected = {
        "scripts/novel_pipeline.py": "8C3ADC8CC4E3CFA53156A652F93C1064C046410BB6EB50967A4F1EA2A18E2F4B",
        "data/governance/task-receipts.tsv": "C1C036282EAC5BA94CDE5DA36ED273AD62A600000C259561827D7A0CA3D4829C",
        "data/editorial/pilot-approval.json": "A874127BCD50625E18F1AA1B89C27D54BCF03F48B359573A59261AD664CE8CB1",
        "data/editorial/style-freeze.json": "A7117E91EDDBFFA513F52A448E99FA8AF179CCDFAEF98A266D65EE2C22A09888",
        "data/editorial/gate.json": "D2F50136688ADEF9CCFC4DCCE001E3DE3A9C3A76FCAEB72872238F9B1B14EEAA",
        "data/editorial/m2-chinese-nomenclature-snapshot.json": "FE2190EE37CEE873F9EBF95ADDF9E302C22E53A84192B98EE54D2C97BF854829",
        "data/editorial/m3-english-naming-snapshot.json": "EB2EFB0F92F3952654C7D24ECE073951D523A4C23410E172DEC1B173E0D59DAD",
        "build/zh-critical.txt": "B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0",
    }
    for name, sha in expected.items():
        assert digest(ROOT / name) == sha, name
    assert digest(candidates["pilot"]) == "F08B65518773F55BA7AFC3C7F38FA2BA45D4B2B4D4A33D466DA7D7CFD5717178"
    assert p.governed_subject_sha256(p.load_json(candidates["pilot"])) == "A6C4ACF60670C54B6C67F713C3AB0294B24353C1E5AFFA2D44447210AC5C6A75"
    assert p.governed_subject_sha256(p.load_json(candidates["style"])) == "66D5018A1DC0648E586D21B45C441D7D15807007A02D46B44BE1058A1C294D5C"

    out = Path(__file__).with_suffix(".json")
    assert not out.exists(), "Do not overwrite an actual attempt record"
    record = {
        "formal_writer_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "standard assembly starting; M4 gate remains inactive",
        "formal_before": expected,
        "candidates": {label: {"path": path.relative_to(ROOT).as_posix(),
                               "sha256": digest(path)}
                       for label, path in candidates.items()},
        "limits": "Actual full returned reports, no fabricated acceptance or repeated summary QA. M5 drafts remain unapproved. No M6/M7 or remote actions.",
    }
    save(out, record)
    result = None

    def assemble_once():
        nonlocal result
        result = p.assemble_m4_task_receipts(candidates["receipts"])

    try:
        p._atomic_replace_file_set({
            p.PILOT_APPROVAL_PATH: candidates["pilot"].read_bytes(),
            p.STYLE_FREEZE_PATH: candidates["style"].read_bytes(),
        }, verify=assemble_once)
        record["assembly_result"] = result
        record["assembly_completed_at_utc"] = datetime.now(timezone.utc).isoformat()
        record["status"] = "controls installed and receipts registered; complete actual assembly result saved before gate"
        record["formal_after_assembly"] = {name: digest(ROOT / name) for name in expected}
        save(out, record)
        assert result["valid"] and result["pilot_report"]["complete"] and result["style_report"]["complete"]
        gate = p.load_json(p.GATE_PATH)
        for decision, control in (("pilot_translation_approved", p.PILOT_APPROVAL_PATH),
                                  ("style_guide_frozen", p.STYLE_FREEZE_PATH)):
            relative = control.relative_to(ROOT).as_posix()
            matches = [row for row in gate["artifact_locks"][decision] if row["path"] == relative]
            assert len(matches) == 1
            matches[0]["sha256"] = digest(control)
            gate["editorial_decisions"][decision] = True

        def check_gate():
            actual_gate = p.load_json(p.GATE_PATH)
            decisions = p.validate_editorial_decisions(actual_gate)
            lock_report = p.validate_gate_artifact_locks(actual_gate, decisions)
            assert all(decisions.values()) and all(lock_report["verified"].values())
            record["gate_lock_check"] = lock_report

        p._atomic_replace_file_set({p.GATE_PATH: (json.dumps(gate, ensure_ascii=False, indent=2) + "\n").encode("utf-8")}, verify=check_gate)
        record["formal_after"] = {name: digest(ROOT / name) for name in expected}
        record["status"] = "standard M4 assembly and necessary gate locks complete"
        record["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
        save(out, record)
        print(json.dumps({"status": record["status"], "receipt_count": result["receipt_count"],
                          "pilot_complete": result["pilot_report"]["complete"],
                          "style_complete": result["style_report"]["complete"],
                          "report_sha256": digest(out)}, ensure_ascii=False))
    except Exception as exc:
        record["status"] = "interrupted; inspect actual state before any retry"
        record["error"] = f"{type(exc).__name__}: {exc}"
        if result is not None:
            record["assembly_result"] = result
        record["formal_after_exception"] = {name: digest(ROOT / name) for name in expected}
        save(out, record)
        raise


if __name__ == "__main__":
    main()
