"""Bounded producer-context checks; private TSV negatives use real dossiers.

No real receipt, dossier, context declaration or acceptance is rewritten.
"""
from __future__ import annotations
import copy
import csv
import hashlib
import importlib.util
from importlib.machinery import SourceFileLoader
import io
import json
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[4]
sys.path.insert(0, str(ROOT))
from scripts import pipeline_governance as current

IMPLEMENTATION = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/m2-successor-implementation"
CANDIDATE = ROOT / "build/native-construction/root-cultural-transfer-correction-20261018/jidu-m2-candidate-v1/candidate-root/task-receipts.tsv"
old_path = IMPLEMENTATION / "pipeline_governance.py.before-producer-context"
spec = importlib.util.spec_from_file_location("before_producer_context", old_path,
    loader=SourceFileLoader("before_producer_context", str(old_path)))
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sha = lambda value: hashlib.sha256(value).hexdigest().upper()
IDS = ("RCP-20261018-7401", "RCP-20261018-7402", "RCP-20261018-7403")
with CANDIDATE.open(encoding="utf-8-sig", newline="") as stream:
    ROWS = [row for row in csv.DictReader(stream, delimiter="\t") if row["receipt_id"] in IDS]
ROWS.sort(key=lambda row: IDS.index(row["receipt_id"]))
PROTECTED = [ROOT / "AGENTS.md", ROOT / "data/governance/task-receipts.tsv", CANDIDATE,
             ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json",
             ROOT / "data/editorial/m3-english-naming-snapshot.json", ROOT / "data/editorial/pilot-approval.json",
             ROOT / "data/editorial/style-freeze.json", ROOT / "data/editorial/gate.json",
             ROOT / "scripts/pipeline_governance.py"] + [ROOT / row["output_path"] for row in ROWS]
BEFORE = {path.relative_to(ROOT).as_posix(): sha(path.read_bytes()) for path in PROTECTED}
OUTCOMES: dict = {}


def private_registry(rows, name):
    path = BASE / (name + ".tsv")
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=current.TASK_RECEIPT_HEADER, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    path.write_text(buffer.getvalue(), encoding="utf-8")
    return path


def chain(receipts):
    return current.validate_receipt_chain(receipts, producer_receipt_id=IDS[0], review_receipt_id=IDS[1],
        adjudication_receipt_id=IDS[2], stage="M2", scope_id="PROJECT", dossier_path=ROWS[0]["output_path"],
        subject_sha256="233F455B5F6CF1BB660932D971C1F2EE513F601F42D701149948264412EE45CB")


class ProducerContextChecks(unittest.TestCase):
    def test_actual_complete_candidate_and_three_role_chain(self):
        self.assertEqual(sha(CANDIDATE.read_bytes()), "F6C6E387C0A8137FFE763B9BF4D8633DA860492A78173CF7728B42D8FC1FAACE")
        result = current.validate_task_receipts(CANDIDATE, workspace_root=ROOT)
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(chain(result), [])
        documents = [json.loads((ROOT / row["output_path"]).read_bytes()) for row in ROWS]
        self.assertEqual(len({row["task_id"] for row in ROWS}), 3)
        self.assertEqual([row["context_policy"] for row in ROWS], ["isolated-context", "isolated-context", "full-context"])
        for row, document in zip(ROWS, documents, strict=True):
            self.assertEqual(document["task_id"], row["task_id"])
            self.assertEqual(document["context_policy"], row["context_policy"])
            self.assertEqual(document["subject_sha256"], documents[0]["subject_sha256"])
            self.assertEqual(sha((ROOT / row["output_path"]).read_bytes()), row["output_sha256"])
        self.assertEqual(sha((ROOT / documents[0]["input_manifest"]["path"]).read_bytes()), ROWS[0]["input_sha256"])
        OUTCOMES["actual_candidate"] = {key: result[key] for key in ("valid", "receipt_count", "accepted_chains", "errors")}
        OUTCOMES["actual_rows"] = ROWS
        OUTCOMES["actual_chain_errors"] = chain(result)

    def test_exact_prepatch_registry_obstruction(self):
        result = old.validate_task_receipts(CANDIDATE, workspace_root=ROOT)
        self.assertFalse(result["valid"])
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("producer must use full-context", result["errors"][0])
        OUTCOMES["old_actual_candidate_errors"] = result["errors"]

    def test_producer_blind_and_unknown_remain_rejected(self):
        for value in ("blind-review", "unknown"):
            rows = copy.deepcopy(ROWS); rows[0]["context_policy"] = value
            result = current.validate_task_receipts(private_registry(rows, "P-" + value), workspace_root=ROOT)
            with self.subTest(value=value):
                self.assertFalse(result["valid"])
                self.assertTrue(any("producer must use full or isolated" in error for error in result["errors"]))

    def test_nonfull_adjudicator_remains_rejected(self):
        for value in ("isolated-context", "blind-review", "unknown"):
            rows = copy.deepcopy(ROWS); rows[2]["context_policy"] = value
            result = current.validate_task_receipts(private_registry(rows, "A-" + value), workspace_root=ROOT)
            with self.subTest(value=value):
                self.assertFalse(result["valid"])
                self.assertTrue(any("adjudicator must reconcile with full-context" in error for error in result["errors"]))

    def test_bad_output_or_chain_hashes_remain_rejected(self):
        for index, field in ((0, "output_sha256"), (1, "input_sha256"), (2, "input_sha256")):
            rows = copy.deepcopy(ROWS); rows[index][field] = "0" * 64
            result = current.validate_task_receipts(private_registry(rows, f"bad-hash-{index}"), workspace_root=ROOT)
            with self.subTest(index=index, field=field):
                self.assertFalse(result["valid"])
                self.assertTrue(any("drifted" in error or "breaks the chain" in error for error in result["errors"]))

    def test_same_identity_in_any_two_roles_fails_chain(self):
        for first, second in ((0, 1), (0, 2), (1, 2)):
            rows = copy.deepcopy(ROWS); rows[second]["task_id"] = rows[first]["task_id"]
            result = current.validate_task_receipts(private_registry(rows, f"same-id-{first}-{second}"), workspace_root=ROOT)
            with self.subTest(first=first, second=second):
                self.assertTrue(result["valid"], result["errors"])
                self.assertIn("production, counter-review, and adjudication require distinct Codex tasks", chain(result))


if __name__ == "__main__":
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ProducerContextChecks))
    after = {path.relative_to(ROOT).as_posix(): sha(path.read_bytes()) for path in PROTECTED}
    data = {"tests_run": result.testsRun,
            "failures": [{"test": str(t), "traceback": s} for t, s in result.failures],
            "errors": [{"test": str(t), "traceback": s} for t, s in result.errors],
            "outcomes": OUTCOMES, "formal_before": BEFORE, "formal_after": after,
            "protected_files_unchanged": BEFORE == after}
    (BASE / "independent-results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (BASE / "independent-tests.log").write_text(stream.getvalue(), encoding="utf-8")
    print(stream.getvalue())
    print(json.dumps({"tests_run": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "protected_files_unchanged": BEFORE == after}))
