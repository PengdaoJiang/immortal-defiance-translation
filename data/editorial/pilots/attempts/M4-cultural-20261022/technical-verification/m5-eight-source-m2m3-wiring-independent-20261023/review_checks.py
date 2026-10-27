"""Bounded independent locator review; no new M2 PROJECT is manufactured."""
from pathlib import Path
import ast
import copy
import difflib
import hashlib
import importlib.util
import io
import json
import sys
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-m2m3-wiring-20261023"
sys.path.insert(0, str(AUTHOR))
READS = {}

def read(path):
    raw = path.read_bytes()
    key = path.relative_to(ROOT).as_posix()
    entry = dict(path=key, sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert key not in READS or READS[key] == entry, "input changed: " + key
    READS[key] = entry
    return raw

def doc(path): return json.loads(read(path))

def main():
    for name, expected in {
        "REPORT.md": "C211D2F0B34E8F3FB6208CD022DDD60A4740172B02E7A74C213849B11F0D02C7",
        "input-locks.json": "0B360C54527B2EB11B719222EC7D2654E8EF1E7EE76EC9ED3476049FB6812492",
        "output-locks.json": "355FF6331615E00DF7B3976CF99A8C31085A959B5EAFCDF91C2F8F698D8F0228",
        "candidate.patch": "B84AE574A8A4F86126EC5C4C2C799F090FE9196B4E5157DDEE9EC179CAFD9541",
    }.items():
        assert hashlib.sha256(read(AUTHOR / name)).hexdigest().upper() == expected
    locks = doc(AUTHOR / "output-locks.json")
    for item in locks["files"]:
        raw = read(ROOT / item["path"])
        assert hashlib.sha256(raw).hexdigest().upper() == item["sha256"] and len(raw) == item["bytes"]
    read(ROOT / "scripts/novel_pipeline.py")
    spec = importlib.util.spec_from_file_location("independent_locator_author_checks", AUTHOR / "checks.py")
    checks = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = checks
    spec.loader.exec_module(checks)
    p = checks.P
    log = io.StringIO()
    tests = unittest.TextTestRunner(stream=log, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(checks.LocatorContracts))
    (HERE / "seven-method-replay.log").write_text(log.getvalue(), encoding="utf-8", newline="\n")
    assert tests.wasSuccessful(), log.getvalue()
    before, candidate = checks.candidate_source()
    assert hashlib.sha256(candidate.encode()).hexdigest().upper() == "25EF8C4BFCAF98AB9F8ED34D89101D4155FD002EB20223488AD839C930F5A8FE"
    patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    assert patch.encode() == read(AUTHOR / "candidate.patch")
    snapshot = doc(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
    ids = [snapshot[key] for key in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
    def bound_reader(logical): return read(ROOT / logical)
    receipts = checks.governance.validate_selected_task_receipts(ids, workspace_root=ROOT, byte_reader=bound_reader)
    assert receipts["valid"], receipts["errors"]
    producer_row = receipts["by_id"][ids[0]]
    producer_path = ROOT / producer_row["output_path"]
    producer = doc(producer_path)
    manifest_path = ROOT / producer["input_manifest"]["path"]
    manifest = doc(manifest_path)
    assert "source_inputs" not in manifest["accepted_successor"]
    assert p._m1_registered_source_inputs(receipts) is None
    with mock.patch.object(p, "_m1_source_successor_reconstructor", side_effect=AssertionError("actual old path must not invent source authority")):
        assert p._m1_alignment_reconstructor(object(), receipts) is None

    malformed = []
    for value in (None, "not-a-list", {}, [], [None, None, None]):
        try:
            p._m1_source_input_references({"source_inputs": value}, checks.NEW_CRITICAL)
        except (p.PipelineError, ValueError) as exc:
            malformed.append(dict(value=value, rejected=True, error=str(exc)))
        else:
            raise AssertionError("malformed declared source inputs were treated as absent")

    # Negative branch fixtures only. The actual old signed raw files remain
    # unchanged; parser-return dictionaries are deliberately varied in memory
    # to isolate each field/chain guard. No new accepted P/C/A is created and
    # this is not a valid future-project positive test.
    manifest_with_locator = copy.deepcopy(manifest)
    manifest_with_locator["accepted_successor"]["source_inputs"] = [dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(read(path)).hexdigest().upper()) for path in checks.SOURCE_INPUTS]
    actual_load = p.load_json
    branch_results = []
    for kind in ("invalid receipt report", "P receipt input mismatch", "same P/C identity", "A not accepted",
                 "P task mismatch", "P subject mismatch", "manifest stage mismatch", "manifest scope mismatch",
                 "manifest subject mismatch", "Chinese projection mismatch", "screening mismatch"):
        current_receipts, current_producer, current_manifest = copy.deepcopy(receipts), copy.deepcopy(producer), copy.deepcopy(manifest_with_locator)
        if kind == "invalid receipt report": current_receipts["valid"] = False
        elif kind == "P receipt input mismatch": current_receipts["by_id"][ids[0]]["input_sha256"] = "0" * 64
        elif kind == "same P/C identity": current_receipts["by_id"][ids[1]]["task_id"] = current_receipts["by_id"][ids[0]]["task_id"]
        elif kind == "A not accepted": current_receipts["by_id"][ids[2]]["status"] = "rework-required"
        elif kind == "P task mismatch": current_producer["task_id"] = "/independent-negative-only"
        elif kind == "P subject mismatch": current_producer["subject_sha256"] = "0" * 64
        elif kind == "manifest stage mismatch": current_manifest["stage"] = "M3"
        elif kind == "manifest scope mismatch": current_manifest["scope_id"] = "NOT-PROJECT"
        elif kind == "manifest subject mismatch": current_manifest["subject_sha256"] = "0" * 64
        elif kind == "Chinese projection mismatch": current_manifest["chinese_projection_sha256"] = "0" * 64
        else: current_manifest["screening_sha256"] = "0" * 64
        def parsed_fixture(path):
            resolved = Path(path).resolve()
            if resolved == producer_path.resolve(): return current_producer
            if resolved == manifest_path.resolve(): return current_manifest
            return actual_load(path)
        with mock.patch.object(p, "load_json", side_effect=parsed_fixture), mock.patch.object(p, "_m1_source_input_references", side_effect=AssertionError("bad binding must reject before resolving source refs")):
            try:
                p._m1_registered_source_inputs(current_receipts)
            except p.PipelineError as exc:
                branch_results.append(dict(case=kind, rejected=True, error=str(exc), routing_negative_fixture_only=True))
            else:
                raise AssertionError("bad declared binding silently skipped: " + kind)
    # Ensure the source input helper error cannot become the old no-delta route.
    with mock.patch.object(p, "_m1_registered_source_inputs", side_effect=p.PipelineError("malformed signed source declaration")), mock.patch.object(p, "_m1_source_successor_reconstructor", side_effect=AssertionError("must not continue after bad declaration")):
        try:
            p._m1_alignment_reconstructor(object(), receipts)
        except p.PipelineError as exc:
            assert str(exc) == "malformed signed source declaration"
        else:
            raise AssertionError("bad source declaration was swallowed")
    for key, entry in checks.READS.items():
        assert key not in READS or READS[key] == entry
        READS[key] = entry
    for key, entry in READS.items():
        assert hashlib.sha256((ROOT / key).read_bytes()).hexdigest().upper() == entry["sha256"], "input drift: " + key
    result = dict(
        reviewer_task_id="/root/m3_final_delivery_verification_sol",
        candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(),
        author_output_count_verified=len(locks["files"]), exact_patch_reconstructed=True,
        seven_methods=dict(run=tests.testsRun, failures=len(tests.failures), errors=len(tests.errors)),
        actual_existing_M2_PROJECT=dict(receipt_ids=ids, selected_outputs_valid=True, has_source_inputs=False,
            recovered_inputs=None, ordinary_M1_precheck_not_called=True),
        malformed_declared_refs=malformed, binding_negative_fixtures=branch_results,
        bad_declaration_propagates=True,
        real_new_M2_PROJECT_positive=False, new_PCA_or_receipts_created=False,
        old_nine_29_61_or_full_source_precheck_rerun=False,
        full_QA_guard_build_assembly_or_formal_writes=False)
    (HERE / "review-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (HERE / "test-inputs.json").write_text(json.dumps(dict(files=list(READS.values())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__": main()
