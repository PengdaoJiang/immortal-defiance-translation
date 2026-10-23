"""Small read-only/private checks. No real new M1 acceptance is simulated."""
from pathlib import Path
import ast
import copy
import csv
import hashlib
import io
import json
import sys
import tempfile
import unittest
from unittest import mock
from candidate_loader import ROOT, HERE, PRIOR, candidate_source, load_candidate

sys.path.insert(0, str(ROOT))
from scripts import pipeline_governance as governance
p = load_candidate()
MATERIAL = HERE.parent / "m5-eight-source-materialization-20261023"
ALLOCATION = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-allocation-20261022"
M1AUTHOR = ROOT / "build/native-construction/m4-bilingual-counter-20261018/m5-eight-source-m1-author-20261023"
READS, CASES = {}, []

def read(path):
    raw = path.read_bytes()
    key = path.relative_to(ROOT).as_posix()
    entry = {"path": key, "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    assert key not in READS or READS[key] == entry, "input drift: " + key
    READS[key] = entry
    return raw
def doc(path): return json.loads(read(path))
def tsv(path): return list(csv.DictReader(io.StringIO(read(path).decode("utf-8-sig")), delimiter="\t"))
witness = doc(MATERIAL / "materialization-results.json")
reviewed = doc(ALLOCATION / "patches.append.json")
registry = tsv(ROOT / "data/governance/task-receipts.tsv")
by_id = {r["receipt_id"]: r for r in registry}
old_ids = [f"RCP-20261011-{role}{batch:03d}" for batch in (2, 3, 5, 6, 7) for role in (1, 2, 3)]
receipts = governance.validate_selected_task_receipts(old_ids, workspace_root=ROOT)
assert receipts["valid"], receipts["errors"]
old = {}
for rid in old_ids:
    read(ROOT / by_id[rid]["output_path"])
for number in (2, 3, 5, 6, 7):
    ids = tuple(f"RCP-20261011-{role}{number:03d}" for role in (1, 2, 3))
    producer = doc(ROOT / by_id[ids[0]]["output_path"])
    old[producer["batch_id"]] = (producer, doc(ROOT / producer["input_manifest_path"]), ids)
new_ps = {name: doc(M1AUTHOR / f"{name}.production.json") for name in ("M1-V01-01", "M1-V01-04", "M1-V01-05", "M1-V02-01")}
batches = [{"batch_id": package["batch_id"], "scope_ids": [r["scope_id"] for r in new_ps[package["batch_id"]]["scope_records"]]} for package in witness["m1_packages"]]
source_inputs = (MATERIAL / "materialization-results.json", ALLOCATION / "patches.append.json",
    ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/candidate-build/zh-critical.txt")
read(source_inputs[2])
prior_rows = {r["scope_id"]: r for r in tsv(ROOT / "build/cli-construction/root-m1-thirty-install-20261011/candidate-root/data/alignment/zh-review.tsv")}
after_locks = [{"path": path, "sha256": witness["candidate_ledgers"][path]["sha256"]} for path in p.M1_ALIGNMENT_INPUT_PATHS]
before_locks = [{"path": path, "sha256": witness["before_ledgers"][path]["sha256"]} for path in p.M1_ALIGNMENT_INPUT_PATHS]

def reconstruction_branch():
    """Extract only the closure body for algebra tests, not an evidence grant.

    The real preflight is always tested separately and rejects missing new A.
    No real new IDs, C/A, snapshot or accepted result are manufactured.
    """
    node = next(n for n in ast.parse((HERE / "m1_source_helper.py").read_text()).body if isinstance(n, ast.FunctionDef))
    nested = next(n for n in node.body if isinstance(n, ast.FunctionDef) and n.name == "reconstruct")
    env = dict(p.__dict__, changed_batches={r["batch_id"] for r in batches}, after_locks=after_locks, prior_locks=before_locks, receipts=receipts)
    exec(compile(ast.Module(body=[nested], type_ignores=[]), "<mechanical-closure-branch-only>", "exec"), env, env)
    return env["reconstruct"]

class Checks(unittest.TestCase):
    def test_exact_actual_three_TSV_appends_and_bad_prefix_or_scope(self):
        function = next(n for n in ast.parse((HERE / "m1_source_helper.py").read_text()).body if isinstance(n, ast.FunctionDef))
        start = next(i for i, n in enumerate(function.body) if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id == "appended")
        end = next(i for i, n in enumerate(function.body) if i > start and isinstance(n, ast.Assign) and any(isinstance(t, ast.Tuple) for t in n.targets))
        code = compile(ast.Module(body=function.body[start:end], type_ignores=[]), "<exact-ledger-append-branch-only>", "exec")
        changed = set(witness["changed_units"])
        def check(value):
            env = dict(p.__dict__, witness=value, expected_changed=changed, delta=[{**r, "status": "approved"} for r in reviewed["patches"]])
            exec(code, env, env)
        check(witness)
        logical = "data/editorial/issue-scopes.tsv"
        raw = read(ROOT / witness["candidate_ledgers"][logical]["path"])
        for kind in ("old-byte", "missing", "wrong-issue", "wrong-scope"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory(prefix="source-append-fixture-", dir=HERE) as temporary:
                current = copy.deepcopy(witness)
                if kind == "old-byte": changed_raw = b"X" + raw[1:]
                elif kind == "missing": changed_raw = b"\n".join(raw.splitlines()[:-1]) + b"\n"
                elif kind == "wrong-issue": changed_raw = raw.replace(b"ISSUE-M5-20261022-L2288", b"ISSUE-TEST-ONLY-UNRELATED")
                else: changed_raw = raw.replace(b"SU-000060", b"SU-999999")
                path = Path(temporary) / "issue-scopes.tsv"
                path.write_bytes(changed_raw)
                current["candidate_ledgers"][logical] = {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(changed_raw).hexdigest().upper()}
                with self.assertRaises(p.PipelineError): check(current)
        CASES.append({"case": "actual three TSV prefixes/eight rows plus altered old byte, missing row, wrong issue and wrong scope", "result": "exact passes; four mutations reject; no new acceptance"})

    def test_actual_four_P_payload_and_input_scope_unchanged(self):
        for package in witness["m1_packages"]:
            name = package["batch_id"]
            producer = new_ps[name]
            prepared = doc(ROOT / package["unsigned_scope_payload"]["path"])
            manifest = doc(ROOT / package["canonical_input"]["path"])
            self.assertEqual(producer["scope_records"], prepared["scope_records"])
            self.assertEqual(producer["subject_sha256"], package["subject_sha256"])
            self.assertEqual(p.canonical_payload_sha256(manifest), producer["input_manifest_sha256"])
            self.assertEqual(manifest["locked_inputs"], after_locks)
        CASES.append({"case": "four actual P canonical/scope payload", "result": "equal; not accepted"})

    def test_real_unregistered_new_chains_rejected_before_source_processing(self):
        with mock.patch.object(p, "chinese_alignment_batches", return_value=batches), mock.patch.object(p, "read_and_validate_baseline", side_effect=AssertionError("must not process source without actual A")):
            with self.assertRaisesRegex(p.PipelineError, "lacks actual accepted new chain"):
                p._m1_source_successor_reconstructor(object(), receipts, source_inputs)
        CASES.append({"case": "real registry lacks registered accepted four new M1 chains; later literary A freeze is not registration", "result": "rejected before source processing"})

    def test_old_accepted_chain_and_bad_path_are_not_source_authority(self):
        mutated = copy.deepcopy(witness)
        mutated["m1_packages"][0]["subject_sha256"] = old[mutated["m1_packages"][0]["batch_id"]][0]["subject_sha256"]
        actual_load = p.load_json
        manifest = doc(ROOT / mutated["m1_packages"][0]["canonical_input"]["path"])
        def isolated_load(path): return mutated if Path(path) == source_inputs[0] else actual_load(path)
        with mock.patch.object(p, "load_json", side_effect=isolated_load), mock.patch.object(p, "chinese_alignment_batches", return_value=batches), mock.patch.object(p, "chinese_alignment_batch_input_manifest", return_value=manifest):
            with self.assertRaisesRegex(p.PipelineError, "canonical input/real P binding differs"):
                p._m1_source_successor_reconstructor(object(), receipts, source_inputs)
        for inputs in (list(source_inputs), (ROOT.parent / "outside-witness.json", source_inputs[1], source_inputs[2])):
            with self.assertRaisesRegex(p.PipelineError, "exact three evidence paths"):
                p._m1_source_successor_reconstructor(object(), receipts, inputs)

    def test_existing_standard_entrypoints_reject_missing_A_before_writes(self):
        for name in ("validate_chinese_alignment", "assemble_m1_alignment_ledger"):
            with self.subTest(entry=name), mock.patch.object(p, "validate_task_receipts", return_value=receipts), mock.patch.object(p, "chinese_alignment_batches", return_value=batches), mock.patch.object(p, "atomic_write_text", side_effect=AssertionError("no write authorized")):
                with self.assertRaisesRegex(p.PipelineError, "lacks actual accepted new chain"):
                    getattr(p, name)(object(), source_inputs=source_inputs)

    def test_exact_unchanged_old_input_reconstruction_branch(self):
        producer, predecessor, ids = old["M1-V01-02"]
        current = {**copy.deepcopy(predecessor), "locked_inputs": after_locks}
        self.assertEqual(reconstruction_branch()(current, producer, ids), producer["input_manifest_sha256"])
        CASES.append({"case": "V01-02 mechanical reconstruction branch with actual old accepted chain", "result": "equal; source preflight not bypassed or claimed passed"})

    def test_changed_packages_neighbors_ledger_and_scope_cannot_reconstruct(self):
        producer, predecessor, ids = old["M1-V01-02"]
        baseline = {**copy.deepcopy(predecessor), "locked_inputs": after_locks}
        for kind in ("neighbor", "paragraph", "ledger", "scope", "changed-package"):
            with self.subTest(kind=kind):
                current = copy.deepcopy(baseline)
                if kind == "neighbor": current["scope_inputs"][0]["previous_scope"]["source_critical_sha256"] = "0" * 64
                elif kind == "paragraph": current["scope_inputs"][0]["paragraphs"][0]["critical_sha256"] = "0" * 64
                elif kind == "ledger": current["locked_inputs"][0]["sha256"] = "0" * 64
                elif kind == "scope": current["scope_inputs"].pop()
                else: current["batch_id"] = "M1-V01-04"
                with self.assertRaises(p.PipelineError): reconstruction_branch()(current, producer, ids)

    def test_ordinary_M1_artifact_path_no_delta_passes_and_bad_callback_rejected(self):
        producer, manifest, ids = old["M1-V01-02"]
        batch = {"batch_id": producer["batch_id"], "scope_ids": [r["scope_id"] for r in producer["scope_records"]]}
        rows = {sid: prior_rows[sid] for sid in batch["scope_ids"]}
        kwargs = dict(batch=batch, rows_by_scope=rows, receipts=receipts, producer_receipt_id=ids[0], review_receipt_id=ids[1], adjudication_receipt_id=ids[2], dossier_path=by_id[ids[0]]["output_path"], subject_sha256=producer["subject_sha256"])
        with mock.patch.object(p, "chinese_alignment_batch_input_manifest", return_value=manifest):
            self.assertEqual(p.validate_m1_alignment_batch_artifacts(object(), **kwargs), [])
        current = {**copy.deepcopy(manifest), "locked_inputs": after_locks}
        with mock.patch.object(p, "chinese_alignment_batch_input_manifest", return_value=current):
            for bad in (lambda *args: producer["input_manifest_sha256"], (lambda *args: producer["input_manifest_sha256"], object())):
                result = p.validate_m1_alignment_batch_artifacts(object(), **kwargs, _input_reconstructor=bad)
                self.assertTrue(any("lacks actual verified" in text for text in result))
        CASES.append({"case": "ordinary actual old M1 no-delta and arbitrary callback", "result": "ordinary passes; unverified callback rejected"})

    def test_M2_M3_and_24_predecessor_unchanged(self):
        before, after = candidate_source()
        def definitions(text): return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(text).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        old_nodes, new_nodes = definitions(before), definitions(after)
        changed = sorted(name for name in old_nodes if old_nodes[name] != new_nodes.get(name))
        self.assertEqual(changed, ["assemble_m1_alignment_ledger", "validate_chinese_alignment", "validate_m1_alignment_batch_artifacts"])
        for name in ("_m2_signed_successor_inputs", "_m2_accepted_successor_evidence", "_m3_inherited_m2_input_sha256", "_m3_verify_unchanged_m2_dependencies", "_assemble_m2_external_repair"):
            self.assertEqual(old_nodes[name], new_nodes[name])
        self.assertEqual(len(p._m2_successor_formal_paths()), 24)
        CASES.append({"case": "M2/M3 same-source protection and exact 24 predecessor set", "result": "same AST and count24"})

if __name__ == "__main__":
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Checks))
    (HERE / "tests.log").write_text(log.getvalue(), encoding="utf-8", newline="\n")
    data = {"methods": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "cases": CASES,
        "actual_new_M1_chain_accepted": False, "no_whole_current_corpus_rebuild_or_QA": True}
    (HERE / "test-results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (HERE / "test-inputs.json").write_text(json.dumps({"files": list(READS.values())}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(log.getvalue())
    raise SystemExit(not result.wasSuccessful())
