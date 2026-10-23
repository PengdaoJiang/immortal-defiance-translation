"""Bounded independent review; no formal writes, assembly, or whole-project QA."""
from pathlib import Path
import copy
import hashlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-successor-wiring-20261023"
sys.path.insert(0, str(AUTHOR))

READS = {}

def record(path):
    raw = path.read_bytes()
    key = path.relative_to(ROOT).as_posix()
    entry = dict(path=key, sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert key not in READS or READS[key] == entry, "input changed: " + key
    READS[key] = entry
    return raw

def import_checks():
    spec = importlib.util.spec_from_file_location("eight_source_author_checks_readonly", AUTHOR / "targeted_checks.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module

def main():
    expected = {
        "REPORT.md": "7887428077E3DB5B6AE1E87A87F190550319B935E4A0E5F410C4A5EC20256565",
        "candidate.patch": "487E288C5B3C51FC71195E242EAA7D402B019D1C60A6ECC26DF3BB1E54534B8F",
        "output-locks.json": "4E823AE85D86AEAB106F8DD452F20F62B4FB49D57DF1C36EB9AF31D3DE03A59A",
    }
    for name, digest in expected.items():
        assert hashlib.sha256(record(AUTHOR / name)).hexdigest().upper() == digest
    locks = json.loads(record(AUTHOR / "output-locks.json"))
    for item in locks["files"]:
        raw = record(ROOT / item["path"])
        assert hashlib.sha256(raw).hexdigest().upper() == item["sha256"] and len(raw) == item["bytes"]
    formal = record(ROOT / "scripts/novel_pipeline.py")
    assert hashlib.sha256(formal).hexdigest().upper() == "1FE6718045DB56B89AFBC4A75BAE386A8780EC3CC2C035CB2FB68EF20375F94C"
    checks = import_checks()
    _, after = checks.candidate_source()
    assert hashlib.sha256(after.encode()).hexdigest().upper() == "4829CD4CA250BE8671A3B90D36990BE37F759B618A7911CD0F33DA56F85573C4"
    log = io.StringIO()
    real_temporary_directory = tempfile.TemporaryDirectory
    def own_temporary(*args, **kwargs):
        kwargs["dir"] = HERE
        return real_temporary_directory(*args, **kwargs)
    with mock.patch.object(tempfile, "TemporaryDirectory", side_effect=own_temporary):
        regression = unittest.TextTestRunner(stream=log, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(checks.Checks))
    (HERE / "author-tests-independent-replay.log").write_text(log.getvalue(), encoding="utf-8", newline="\n")

    # Exact existing old M1 package. Only four global ledger locks in its current
    # manifest differ. The whole existing artifact validator, real old P/C/A and
    # subject remain active. No real source-successor precheck is run here.
    p = checks.p
    producer, manifest, ids = checks.old["M1-V01-02"]
    batch = dict(batch_id=producer["batch_id"], scope_ids=[row["scope_id"] for row in producer["scope_records"]])
    rows = {sid: checks.prior_rows[sid] for sid in batch["scope_ids"]}
    kwargs = dict(batch=batch, rows_by_scope=rows, receipts=checks.receipts,
        producer_receipt_id=ids[0], review_receipt_id=ids[1], adjudication_receipt_id=ids[2],
        dossier_path=checks.by_id[ids[0]]["output_path"], subject_sha256=producer["subject_sha256"])
    current = {**copy.deepcopy(manifest), "locked_inputs": checks.after_locks}
    callback_calls = []
    def arbitrary_callback(*args):
        callback_calls.append(dict(current_batch=args[0]["batch_id"], receipt_ids=list(args[2])))
        return producer["input_manifest_sha256"]
    with mock.patch.object(p, "chinese_alignment_batch_input_manifest", return_value=current):
        ordinary_errors = p.validate_m1_alignment_batch_artifacts(object(), **kwargs)
        with mock.patch.object(p, "_m1_source_successor_reconstructor", side_effect=AssertionError("real precheck must not run in this counterexample")):
            exact_token_errors = p.validate_m1_alignment_batch_artifacts(object(), **kwargs,
                _input_reconstructor=(arbitrary_callback, p._M1_SOURCE_RECONSTRUCTOR_CAPABILITY))
    observation = dict(
        case="caller-supplied callback with exposed exact capability token",
        source_precheck_executed=False, batch_id=batch["batch_id"], receipt_ids=list(ids),
        actual_old_input_sha256=producer["input_manifest_sha256"],
        simulated_current_input_sha256=p.canonical_payload_sha256(current),
        ordinary_errors=ordinary_errors, exact_token_errors=exact_token_errors,
        callback_calls=callback_calls,
        gap_reproduced=bool(ordinary_errors) and not exact_token_errors and len(callback_calls) == 1,
        no_full_entrypoint_or_formal_acceptance_claim=True)
    for key, entry in checks.READS.items():
        if key in READS:
            assert READS[key] == entry
        READS[key] = entry
    result = dict(
        candidate_lf_sha256=hashlib.sha256(after.encode()).hexdigest().upper(),
        author_output_locks_verified=len(locks["files"]),
        author_regression=dict(methods=regression.testsRun, failures=len(regression.failures), errors=len(regression.errors)),
        counterexample=observation,
        real_new_chain_positive_executed=False,
        full_QA_or_assembly_executed=False,
        formal_writes=False)
    (HERE / "bounded-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (HERE / "test-inputs.json").write_text(json.dumps(dict(files=list(READS.values())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if regression.wasSuccessful() and observation["gap_reproduced"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
