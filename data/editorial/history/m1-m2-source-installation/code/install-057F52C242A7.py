"""Finite root-controlled installation of the locked, already adjudicated M1 repair."""
from pathlib import Path
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone

ROOT = Path(r".")
OUT = Path(__file__).resolve().parent
JOB = ROOT / "build/cli-construction/m3-resume-readers-assembly-20261007-b/job-07"
CANDIDATE = JOB / "build/candidate-root"
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def require_hash(path, expected):
    data = path.read_bytes()
    if digest(data) != expected:
        raise RuntimeError(f"Precondition hash differs: {path}")
    return data


def encoded(document):
    return (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def main():
    require_hash(ROOT / "scripts/novel_pipeline.py", "B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A")
    request = json.loads((JOB / "request.json").read_text(encoding="utf-8"))
    if request["status"] != "completed":
        raise RuntimeError("Mechanical handoff is not yet frozen/completed")
    if request["task_id"] != "01a113fa-c1f2-7960-82e7-285f7628351e":
        raise RuntimeError("Unexpected mechanical task identity")
    handoff = json.loads(require_hash(JOB / "handoff-locks.json", "790807B083476CB193DF7DF51BDD78AA4C8D8EC3909FE306A29F1E307533823C"))
    for kind, base in (("input_locks", ROOT), ("output_locks", JOB)):
        for item in handoff[kind]:
            require_hash(base / item["path"], item["sha256"])
    plan_bytes = require_hash(JOB / "build/root-install-plan.json", "4F7BDEDE771B8E1584E7FF205AEBC2A1C8B72312BAC1458C72F7D1E6C652522D")
    plan = json.loads(plan_bytes)
    qa = json.loads(require_hash(JOB / "build/standard-validation-results.json", "CB3C988D303248BCE11F752077705AB6CFBB2A0039B8598C7BEF5DECC05BA270"))
    if not qa["final_validate_chinese_alignment"]["complete_for_translation"] or qa["final_validate_chinese_alignment"]["errors"]:
        raise RuntimeError("Locked candidate M1 QA is not complete")
    payloads = {}
    for item in plan["exact_root_write_set"]:
        target = ROOT / item["path"]
        require_hash(target, item["preinstall_root_sha256"])
        payloads[target] = require_hash(CANDIDATE / item["path"], item["candidate_sha256"])

    # M2 reopening records only source-version staleness, not a new literary decision.
    snapshot_path = ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"
    old_snapshot = require_hash(snapshot_path, "104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B")
    snapshot = json.loads(old_snapshot)
    if snapshot["status"] != "captured":
        raise RuntimeError("Expected captured M2 predecessor")
    snapshot["status"] = "stale"
    snapshot["notes"] += " Source-version binding reopened by main task 01a0b8cd-4168-7bb2-a7fd-afa33b150d85 after the accepted three-character M1 repair (data/alignment/carryover/m3-local-three-20261006/adjudication.md). Historical research, exclusions and receipt identities remain preserved; the two approved local form repairs and exact source/evidence rebinding require a new Chinese-only PROJECT P/C/A chain."
    stale_bytes = encoded(snapshot)
    stale_digest = digest(stale_bytes)
    archive_dir = ROOT / "data/editorial/history"
    old_archive = archive_dir / f"m2-chinese-nomenclature-snapshot-{digest(old_snapshot)}.json"
    stale_archive = archive_dir / f"m2-chinese-nomenclature-snapshot-{stale_digest}.json"
    for path, content in ((old_archive, old_snapshot), (stale_archive, stale_bytes)):
        if path.exists() and path.read_bytes() != content:
            raise RuntimeError(f"Immutable archive collision: {path}")
        payloads[path] = content
    payloads[snapshot_path] = stale_bytes
    gate_path = ROOT / "data/editorial/gate.json"
    gate = json.loads(payloads[gate_path])
    if gate["editorial_decisions"]["english_naming_system_approved"]:
        raise RuntimeError("Unexpected accepted M3")
    gate["editorial_decisions"]["chinese_nomenclature_research_completed"] = False
    payloads[gate_path] = encoded(gate)

    protected = {relative: digest((ROOT / relative).read_bytes()) for relative in (
        "仙逆.txt", "scripts/novel_pipeline.py", "data/editorial/typo-candidates.tsv",
        "data/nomenclature/items.tsv", "data/nomenclature/forms.tsv", "data/nomenclature/chinese-origins.tsv",
        "data/nomenclature/manifest.json", "data/nomenclature/english-precedents.tsv",
        "data/nomenclature/rendering-candidates.tsv", "data/nomenclature/n0-inventory-coverage.tsv",
        "data/research/sources.tsv",
    )}
    # Recovery copy of the exact prestate, including generated critical/paragraphs.
    for target in payloads:
        if target.exists():
            backup = OUT / "prestate" / target.relative_to(ROOT)
            backup.parent.mkdir(parents=True, exist_ok=True)
            original = target.read_bytes()
            if backup.exists() and backup.read_bytes() != original:
                raise RuntimeError(f"Prestate backup already differs: {backup}")
            if not backup.exists():
                pipeline.atomic_write_bytes(backup, original)
    result = {}

    def verify():
        for target, content in payloads.items():
            if target.read_bytes() != content:
                raise RuntimeError(f"Formal byte mismatch: {target}")
        config, source, lines, records, corpus, critical = pipeline._current_corpus_for_assembly()
        if critical != "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0":
            raise RuntimeError("Formal source generation differs")
        receipts = pipeline.validate_task_receipts()
        alignment = pipeline.validate_chinese_alignment(corpus)
        current_gate = pipeline.load_json(gate_path)
        decisions = pipeline.validate_editorial_decisions(current_gate)
        locks = pipeline.validate_gate_artifact_locks(current_gate, decisions)
        if not receipts["valid"] or receipts["receipt_count"] != 2835:
            raise RuntimeError(f"Formal receipts failed: {receipts['errors']}")
        if not alignment["valid"] or not alignment["complete_for_translation"]:
            raise RuntimeError(f"Formal M1 failed: {alignment['errors']}")
        if not locks["verified"].get("full_text_alignment_completed") or decisions["chinese_nomenclature_research_completed"]:
            raise RuntimeError("Formal M1 gate or bounded M2 reopen differs")
        for relative, expected in protected.items():
            require_hash(ROOT / relative, expected)
        result.update(completed_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            root_task_id="01a0b8cd-4168-7bb2-a7fd-afa33b150d85", formal_M1_complete=True,
            formal_M2_current_version_complete=False, formal_M3_complete=False,
            critical_sha256=critical, receipt_count=receipts["receipt_count"],
            alignment_counts={key: alignment.get(key) for key in ("row_count", "final_scope_count", "final_batch_count", "status_counts")},
            old_M2_captured_archive={"path": old_archive.relative_to(ROOT).as_posix(), "sha256": digest(old_snapshot)},
            exact_stale_M2_predecessor={"path": stale_archive.relative_to(ROOT).as_posix(), "sha256": stale_digest},
            installed={path.relative_to(ROOT).as_posix(): digest(content) for path, content in payloads.items()},
            preserved=protected, errors=[])

    pipeline._atomic_replace_file_set(payloads, verify=verify)
    pipeline.write_json(OUT / "installation-result.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
