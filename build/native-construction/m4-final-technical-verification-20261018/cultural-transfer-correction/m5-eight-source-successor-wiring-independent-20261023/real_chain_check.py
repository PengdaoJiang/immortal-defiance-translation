"""Actual 12 rows, private post-state data view; not formal source installation."""
from pathlib import Path
import copy
import csv
import hashlib
import io
import json
import sys
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-successor-wiring-20261023"
sys.path.insert(0, str(AUTHOR))
sys.path.insert(0, str(ROOT))
from candidate_loader import load_candidate
from scripts import pipeline_governance as governance

READS = {}
REAL_READ = Path.read_bytes
REAL_OPEN = Path.open

def read(path):
    raw = REAL_READ(path)
    key = path.relative_to(ROOT).as_posix()
    entry = dict(path=key, sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert key not in READS or READS[key] == entry, "input changed: " + key
    READS[key] = entry
    return raw

def doc(path):
    return json.loads(read(path))

def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))

def main():
    p = load_candidate()
    source_root = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-materialization-20261023"
    witness_path = source_root / "materialization-results.json"
    witness = doc(witness_path)
    allocation = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction"
    increments = [
        allocation / "m5-eight-source-m1-receipt-allocation-20261023/actual-producer-receipts.tsv",
        allocation / "m5-eight-source-m1-counter-receipt-allocation-20261023/actual-counter-receipts.tsv",
        allocation / "m5-eight-source-m1-adjudication-receipt-allocation-20261023/actual-adjudication-receipts.tsv",
    ]
    registry_path = ROOT / "data/governance/task-receipts.tsv"
    registry_raw = read(registry_path)
    fixture_rows = rows(registry_raw)
    actual_rows = [row for path in increments for row in rows(read(path))]
    assert len(actual_rows) == 12
    assert {row["receipt_id"] for row in actual_rows} == {f"RCP-20261023-{number}" for number in range(7601, 7613)}
    assert not {row["receipt_id"] for row in actual_rows} & {row["receipt_id"] for row in fixture_rows}
    changed_batches = {package["batch_id"] for package in witness["m1_packages"]}
    closed = []
    for row in fixture_rows:
        if row["stage"] == "M1" and row["scope_id"] in changed_batches and row["status"] in {"completed", "accepted"}:
            closed.append(row["receipt_id"])
            row["status"] = "superseded"
    assert len(closed) == 12
    fixture_rows += actual_rows
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, fieldnames=governance.TASK_RECEIPT_HEADER, delimiter="\t", lineterminator="\r\n")
    writer.writeheader()
    writer.writerows(fixture_rows)
    fixture_registry_raw = text.getvalue().encode("utf-8")
    fixture_by_id = {row["receipt_id"]: row for row in fixture_rows}
    unchanged_ids = [f"RCP-20261011-{role}003" for role in (1, 2, 3)]
    selected = closed + [row["receipt_id"] for row in actual_rows] + unchanged_ids
    def receipt_reader(logical):
        if logical == "data/governance/task-receipts.tsv":
            return fixture_registry_raw
        return read(ROOT / logical)
    receipts = governance.validate_selected_task_receipts(selected, workspace_root=ROOT, byte_reader=receipt_reader)
    result = dict(
        test_fixture_only=True, actual_new_ids=[row["receipt_id"] for row in actual_rows],
        simulated_lifecycle_closed_old_ids=closed,
        formal_registry_sha256=hashlib.sha256(registry_raw).hexdigest().upper(),
        fixture_registry_sha256=hashlib.sha256(fixture_registry_raw).hexdigest().upper(),
        selected_receipt_check=dict(valid=receipts["valid"], errors=receipts["errors"], selected_count=len(selected)),
        real_source_precheck_executed=False, standard_assembly_or_whole_QA_executed=False,
        formal_writes=False, notes="Selected output validation only; no fabricated receipt or ID; no accepted production candidate is emitted.")
    assert receipts["valid"], receipts["errors"]
    ledger_view = {}
    for logical, ref in witness["candidate_ledgers"].items():
        raw = read(ROOT / ref["path"])
        assert hashlib.sha256(raw).hexdigest().upper() == ref["sha256"]
        old = read(ROOT / logical)
        assert hashlib.sha256(old).hexdigest().upper() == witness["before_ledgers"][logical]["sha256"]
        ledger_view[(ROOT / logical).resolve()] = raw
    # Data routing is exact four logical read_bytes calls only. It neither
    # replaces manifest/hash/validation functions nor writes the formal ledgers.
    def simulated_read_bytes(path):
        return ledger_view.get(path.resolve()) if path.resolve() in ledger_view else read(path)
    def simulated_open(path, mode="r", buffering=-1, encoding=None, errors=None, newline=None):
        key = path.resolve()
        if key not in ledger_view:
            return REAL_OPEN(path, mode, buffering=buffering, encoding=encoding, errors=errors, newline=newline)
        assert mode in {"r", "rt", "rb"}, "test ledger view is read-only"
        raw = ledger_view[key]
        return io.BytesIO(raw) if "b" in mode else io.StringIO(raw.decode(encoding or "utf-8", errors=errors or "strict"), newline=newline)
    source_inputs = (witness_path, allocation / "m5-eight-source-allocation-20261022/patches.append.json",
        ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/candidate-build/zh-critical.txt")
    with mock.patch.object(Path, "read_bytes", simulated_read_bytes), mock.patch.object(Path, "open", simulated_open):
        config = p.load_config()
        _, _, original_lines, _ = p.read_and_validate_baseline(config)
        after_patch = witness["candidate_ledgers"]["data/editorial/patches.json"]
        records, _ = p.apply_patches(original_lines, {**config, "patches_path": after_patch["path"]})
        corpus = p.segment_corpus(records, original_lines, config)
        critical_sha = p.sha256_bytes(("\r\n".join(record.text for record in records) + "\r\n").encode())
        assert critical_sha == "B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0"
        reconstructor = p._m1_source_successor_reconstructor(corpus, receipts, source_inputs)
        result["real_source_precheck_executed"] = True
        result["real_source_precheck_result"] = "passed exact real four M1 P/C/A, four signed ledger inputs, eight append rows/five changed scopes, standard old/new source reproduction"
        result["after_critical_sha256"] = critical_sha
        old_id = unchanged_ids[0]
        producer = p.load_json(ROOT / fixture_by_id[old_id]["output_path"])
        batch = next(batch for batch in p.chinese_alignment_batches(corpus) if batch["batch_id"] == "M1-V01-02")
        current_manifest = p.chinese_alignment_batch_input_manifest(corpus, batch)
        old_input = reconstructor[0](current_manifest, producer, tuple(unchanged_ids))
        assert old_input == producer["input_manifest_sha256"]
        ledger_rows = rows(read(ROOT / "build/cli-construction/root-m1-thirty-install-20261011/candidate-root/data/alignment/zh-review.tsv"))
        by_scope = {row["scope_id"]: row for row in ledger_rows}
        errors = p.validate_m1_alignment_batch_artifacts(corpus, batch=batch, rows_by_scope=by_scope,
            receipts=receipts, producer_receipt_id=unchanged_ids[0], review_receipt_id=unchanged_ids[1],
            adjudication_receipt_id=unchanged_ids[2], dossier_path=fixture_by_id[old_id]["output_path"],
            subject_sha256=producer["subject_sha256"], _input_reconstructor=reconstructor)
        result["actual_unchanged_batch_after_real_precheck"] = dict(batch_id=batch["batch_id"], reconstructed_input_sha256=old_input, errors=errors)
        assert errors == [], errors
        negatives = []
        for package in witness["m1_packages"]:
            current = p.load_json(ROOT / package["canonical_input"]["path"])
            try:
                reconstructor[0](current, producer, tuple(unchanged_ids))
            except p.PipelineError as exc:
                negatives.append(dict(batch_id=package["batch_id"], rejected=True, error=str(exc)))
            else:
                raise AssertionError("changed package permitted old input fallback")
        result["changed_four_cannot_fallback"] = negatives
    # Compare original bytes again, outside the simulated view.
    assert read(registry_path) == registry_raw
    for logical, ref in witness["before_ledgers"].items():
        assert hashlib.sha256(read(ROOT / logical)).hexdigest().upper() == ref["sha256"]
    (HERE / "real-chain-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (HERE / "real-chain-inputs.json").write_text(json.dumps(dict(files=list(READS.values())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
