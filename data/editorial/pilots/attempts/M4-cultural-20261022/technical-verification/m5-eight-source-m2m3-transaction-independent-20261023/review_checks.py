"""Bounded transaction/M1 review; no new PROJECT or formal writes."""
from pathlib import Path
import ast
import copy
import csv
import difflib
import hashlib
import importlib.util
import io
import json
import sys
import tempfile
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-m2m3-transaction-20261023/integration-candidate"
sys.path.insert(0, str(AUTHOR))
READS = {}
REAL_OPEN = Path.open
REAL_READ = Path.read_bytes

def read(path):
    raw = REAL_READ(path)
    key = path.relative_to(ROOT).as_posix()
    entry = dict(path=key, sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert key not in READS or READS[key] == entry, "input changed: " + key
    READS[key] = entry
    return raw
def doc(path): return json.loads(read(path))
def rows(raw): return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))
def save(name, value): (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

@contextmanager
def read_view(mapping):
    view = {path.resolve(): raw for path, raw in mapping.items()}
    def opened(path, mode="r", buffering=-1, encoding=None, errors=None, newline=None):
        key = path.resolve()
        if key not in view:
            return REAL_OPEN(path, mode, buffering=buffering, encoding=encoding, errors=errors, newline=newline)
        if mode not in {"r", "rt", "rb"}: raise AssertionError("private data view is read-only")
        raw = view[key]
        return io.BytesIO(raw) if "b" in mode else io.StringIO(raw.decode(encoding or "utf-8", errors=errors or "strict"), newline=newline)
    with mock.patch.object(Path, "open", opened): yield

def main():
    for name, expected in {
        "REPORT.md": "B0916C4EF4226F23DC377BB5884A2645FC388586151069CFB6FB7068D5B5A5E0",
        "input-locks.json": "A518DF9A61E898BD0BD7804070941E94FAB2F401431D629E585B9A2ECA701E79",
        "output-locks.json": "1B2072410FE3EC6F3A3E8E5745E25FB3CB89FA3057F2BB4AA29393855EF386A9",
        "candidate.patch": "BD648F30AB9556BA335BC1DBB1ECD3D3C70E646A0E2F6852BAFEE34E1ED2C2A5",
    }.items(): assert hashlib.sha256(read(AUTHOR / name)).hexdigest().upper() == expected
    locks = doc(AUTHOR / "output-locks.json")
    for item in locks["files"]:
        raw = read(ROOT / item["path"])
        assert hashlib.sha256(raw).hexdigest().upper() == item["sha256"] and len(raw) == item["bytes"]
    formal_code = read(ROOT / "scripts/novel_pipeline.py")
    import candidate_loader as loader
    before, candidate = loader.candidate_source()
    assert hashlib.sha256(candidate.encode()).hexdigest().upper() == "3AB6A2544DA45433BB36AF78737A6F0EA882247EEFB23529D1346EF05146BFB4"
    generated = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    assert generated.encode() == read(AUTHOR / "candidate.patch")

    # Author's unchanged 29 contracts, but all HERE/temp/output locations are
    # redirected here at import. The sole AST edit removes the imported HERE;
    # test methods and all production code remain exact frozen bytes.
    bounded_source = read(AUTHOR / "bounded_checks.py").decode("utf-8-sig")
    tree = ast.parse(bounded_source)
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "candidate_loader":
            node.names = [alias for alias in node.names if alias.name != "HERE"]
    old_tempdir = tempfile.tempdir
    env = dict(__name__="independent_transaction_contracts", __file__=str(AUTHOR / "bounded_checks.py"), HERE=HERE)
    try:
        exec(compile(tree, str(AUTHOR / "bounded_checks.py"), "exec"), env, env)
        env["main"]()
    finally:
        tempfile.tempdir = old_tempdir
    contracts = doc(HERE / "bounded-results.json")
    assert contracts["tests"] == 29 and contracts["failures"] == contracts["errors"] == 0
    READS.pop((HERE / "bounded-results.json").relative_to(ROOT).as_posix(), None)
    p = env["P"]
    material = AUTHOR.parents[1] / "m5-eight-source-materialization-20261023"
    witness_path = material / "materialization-results.json"
    witness = doc(witness_path)
    combination = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023/physical-m2"
    registry_path = ROOT / "data/governance/task-receipts.tsv"
    current_registry = read(registry_path)
    post_registry = read(combination / "proposed-post-M1-registry.tsv")
    assert hashlib.sha256(post_registry).hexdigest().upper() == "C70E2E1959A47F7BB1AA6BB18633A561555E875A40FF27E8FBADCDBA5E0D9517"
    mapping = {ROOT / logical: read(ROOT / ref["path"]) for logical, ref in witness["candidate_ledgers"].items()}
    mapping[registry_path] = post_registry
    protected = {path: read(path) for path in mapping}
    target_path = AUTHOR / "m1-poststate-v4/zh-review.tsv"
    target_raw = read(target_path)
    assert hashlib.sha256(target_raw).hexdigest().upper() == "A3BA1062D2D94031A264F63C85BEA4F00C2FE2609D17D7CFDBE3B997A5B8F7AD"
    target_rows = rows(target_raw)
    old_alignment = read(ROOT / "data/alignment/zh-review.tsv")
    before_rows = rows(old_alignment)
    assert len(target_rows) == len(before_rows) == 2093
    assert [row["scope_id"] for row in target_rows] == [row["scope_id"] for row in before_rows]
    metadata = {"producer_receipt_id", "review_receipt_id", "adjudication_receipt_id", "dossier_path", "updated_at"}
    changed = [a["scope_id"] for a,b in zip(target_rows,before_rows) if a != b]
    changed_content = [a["scope_id"] for a,b in zip(target_rows,before_rows) if {k:v for k,v in a.items() if k not in metadata} != {k:v for k,v in b.items() if k not in metadata}]
    expected_scope_ids = set()
    for package in witness["m1_packages"]:
        new_p = doc(ROOT / f"data/alignment/batches/{package['batch_id']}.m5-eight-source-20261023.production.json")
        expected_scope_ids.update(row["scope_id"] for row in new_p["scope_records"])
    assert set(changed) == expected_scope_ids and len(changed) == 46
    assert set(changed_content) == set(witness["changed_units"]) and len(changed_content) == 5
    gate_path = ROOT / "data/editorial/gate.json"
    old_gate_raw = read(gate_path)
    proposed_gate_raw = read(AUTHOR / "m1-poststate-v4/gate.proposed.json")
    assert hashlib.sha256(proposed_gate_raw).hexdigest().upper() == "27408AD641EAEC4A0711C6BAD07173F989DD19A98B939A212B9247673AEF447F"
    old_gate, proposed_gate = json.loads(old_gate_raw), json.loads(proposed_gate_raw)
    old_no_m1, new_no_m1 = copy.deepcopy(old_gate), copy.deepcopy(proposed_gate)
    old_no_m1["artifact_locks"].pop("full_text_alignment_completed")
    new_no_m1["artifact_locks"].pop("full_text_alignment_completed")
    assert old_no_m1 == new_no_m1
    source_inputs = (witness_path, ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-allocation-20261022/patches.append.json",
        ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/candidate-build/zh-critical.txt")
    real_precheck = p._m1_source_successor_reconstructor
    issued = []
    def observed(*args):
        value = real_precheck(*args)
        issued.append(value)
        return value
    print("Independent standard M1 validation starts; actual frozen target, no assembler or validator stubs", flush=True)
    with read_view(mapping), p._pipeline_governance.receipt_validation_context():
        config, _, lines, records, corpus, critical = p._current_corpus_for_assembly()
        assert critical == "B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0"
        with mock.patch.object(p, "_m1_source_successor_reconstructor", side_effect=observed):
            m1 = p.validate_chinese_alignment(corpus, status_path=target_path, source_inputs=source_inputs)
        save("actual-M1-validation.json", m1)
        assert m1["valid"] and m1["complete_for_translation"] and m1["errors"] == [], m1["errors"]
        assert m1["final_scope_count"] == 2093 and m1["final_batch_count"] == 182
        assert len(issued) == 1
        receipts = p.validate_task_receipts()
        batch = next(row for row in p.chinese_alignment_batches(corpus) if row["batch_id"] == "M1-V01-02")
        ids = tuple(f"RCP-20261011-{role}003" for role in (1,2,3))
        producer = doc(ROOT / receipts["by_id"][ids[0]]["output_path"])
        by_scope = {row["scope_id"]: row for row in target_rows}
        unrelated = next(sid for sid in batch["scope_ids"] if by_scope[sid]["review_status"] == "approved")
        bad_rows = copy.deepcopy(by_scope)
        bad_rows[unrelated]["review_status"] = "repaired"
        bad_repaired = p.validate_m1_alignment_batch_artifacts(corpus, batch=batch, rows_by_scope=bad_rows,
            receipts=receipts, producer_receipt_id=ids[0], review_receipt_id=ids[1], adjudication_receipt_id=ids[2],
            dossier_path=receipts["by_id"][ids[0]]["output_path"], subject_sha256=producer["subject_sha256"], _input_reconstructor=issued[0])
        assert bad_repaired and any("does not match" in error for error in bad_repaired)
        gate_check = p.validate_gate_artifact_locks(proposed_gate, p.validate_editorial_decisions(proposed_gate))
        # Gate's M1 ledger is still the old formal target in this outer view;
        # bind its actual proposed bytes solely for exact M1 lock verification.
        with read_view({**mapping, ROOT / "data/alignment/zh-review.tsv":target_raw}):
            gate_check = p.validate_gate_artifact_locks(proposed_gate, p.validate_editorial_decisions(proposed_gate))
        assert gate_check["verified"]["full_text_alignment_completed"]
        # An actual accepted old M2 document cannot masquerade as the new one.
        snapshot = doc(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
        try:
            p._m2_signed_source_transaction_context(corpus, critical, snapshot, receipts, candidate_root=combination,
                originals={path: b"" for path in p._m2_successor_formal_paths()})
        except p.PipelineError as exc:
            old_project_rejection = str(exc)
        else:
            raise AssertionError("old M2 PROJECT became cross-source authority")

    # One additional routing unit: another thread observes physical current
    # bytes; exact watched evidence drift is rejected after Path.open restores.
    with tempfile.TemporaryDirectory(prefix="independent-read-domain-", dir=HERE) as name:
        root = Path(name)
        paths = [root / f"input-{i}.txt" for i in range(8)]
        for path in paths: path.write_bytes(b"new")
        originals = {path: b"new" for path in paths}
        bindings = {path:b"old" for path in paths}
        watched = root / "locked.json"
        watched.write_bytes(b"locked")
        watched_ref = dict(path=watched.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(b"locked").hexdigest().upper())
        prior_open = Path.open
        with mock.patch.object(p, "_m2_source_old_read_bindings", return_value=(bindings, object(), "D"*64, source_inputs, {}, [watched_ref])):
            with p._m2_source_predecessor_reads(None, "N"*64, {}, {}, candidate_root=root, originals=originals):
                assert paths[0].read_bytes() == b"old"
                with ThreadPoolExecutor(max_workers=1) as pool:
                    assert pool.submit(paths[0].read_bytes).result() == b"new"
            assert Path.open is prior_open
            try:
                with p._m2_source_predecessor_reads(None, "N"*64, {}, {}, candidate_root=root, originals=originals):
                    watched.write_bytes(b"changed")
            except p.PipelineError:
                assert Path.open is prior_open
            else: raise AssertionError("watched locked evidence drift was ignored")
    assert read(ROOT / "scripts/novel_pipeline.py") == formal_code
    assert read(registry_path) == current_registry
    assert read(gate_path) == old_gate_raw
    assert read(ROOT / "data/alignment/zh-review.tsv") == old_alignment
    for path, raw in protected.items(): assert read(path) == raw
    result = dict(author_outputs_verified=len(locks["files"]), exact_candidate_patch=True,
        candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(), contracts=contracts,
        actual_M1=dict(valid=m1["valid"], complete=m1["complete_for_translation"], scopes=m1["final_scope_count"], batches=m1["final_batch_count"],
            changed_rows=len(changed), content_changed_scope_ids=changed_content, unchanged_package_rows=2047, inherited_content_records=41,
            actual_full_source_precheck_calls=len(issued)),
        unrelated_repaired_mutation=dict(scope_id=unrelated, errors=bad_repaired),
        old_actual_M2_not_new_authority=old_project_rejection,
        gate_only_M1_five_locks_and_all_other_fields_unchanged=True,
        extra_thread_read_is_current=True, extra_watched_drift_rejected_with_open_restored=True,
        real_new_M2_cross_source_positive=False, no_new_PCA_or_receipts=True,
        no_formal_writes_or_Git_full_QA_guard_build_or_actual_assembly=True)
    save("review-results.json", result)
    save("test-inputs.json", dict(files=list(READS.values())))
    print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)

if __name__ == "__main__": main()
