"""Bounded offline successor checks. Never call corpus/QA/guard/assembly.

Only fixture files below this script's directory are writable. Snapshot tests
reuse an actually validated current registry map as an in-process test adapter;
the real new PROJECT chain, subject and snapshot validators are NOT mocked.
The saved old captured witnesses are explicitly synthetic test fixtures, not
historical evidence or new acceptance records.
"""
from __future__ import annotations

import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
WORKSPACE = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(WORKSPACE))
from scripts import novel_pipeline as p

BASE = Path(__file__).resolve().parent
OBSERVATIONS: list[dict] = []
READS: set[Path] = set()
READS.update([p.TASK_RECEIPTS_PATH, p.M3_NAMING_SNAPSHOT_PATH,
              p.M2_NOMENCLATURE_SNAPSHOT_PATH, WORKSPACE / "build/reports/nomenclature-qa.json"])
OFFICIAL = p.validate_task_receipts()
if not OFFICIAL["valid"]:
    raise RuntimeError(OFFICIAL["errors"])
REPORT = p.load_json(WORKSPACE / "build/reports/nomenclature-qa.json")
SNAPSHOT = p.load_json(p.M3_NAMING_SNAPSHOT_PATH)
CRITICAL = SNAPSHOT["source_critical_sha256"]
PROTECTED = [p.TASK_RECEIPTS_PATH, p.M3_NAMING_SNAPSHOT_PATH,
             p.M2_NOMENCLATURE_SNAPSHOT_PATH, p.PILOT_APPROVAL_PATH,
             p.STYLE_FREEZE_PATH, p.GATE_PATH,
             WORKSPACE / "scripts/novel_pipeline.py"]
BEFORE = {str(path.relative_to(WORKSPACE)): p.sha256_bytes(path.read_bytes()) for path in PROTECTED}


class SnapshotBoundary(unittest.TestCase):
    def setUp(self):
        self.directory = BASE / "fixtures" / self._testMethodName
        self.directory.mkdir(parents=True, exist_ok=True)
        self.path = self.directory / "m3.json"
        self.old = copy.deepcopy(SNAPSHOT)
        self.old.update(status="stale", producer_receipt_id="RCP-20260827-1300",
                        review_receipt_id="RCP-20260827-1301",
                        adjudication_receipt_id="RCP-20260827-1302",
                        dossier_path="data/nomenclature/batches/M3-PROJECT.producer.md")
        self.adapter = mock.patch.object(p, "validate_task_receipts", return_value=OFFICIAL)
        self.root_adapter = mock.patch.object(p, "ROOT", self.directory)
        self.adapter.start()
        self.root_adapter.start()
        self.addCleanup(self.root_adapter.stop)
        self.addCleanup(self.adapter.stop)

    def seed(self, *, witness=True):
        self.raw = (json.dumps(self.old, ensure_ascii=False, indent=4) + "\r\n").encode()
        self.path.write_bytes(self.raw)
        if witness:
            captured_raw = (json.dumps({**self.old, "status": "captured"},
                                       ensure_ascii=False, indent=4) + "\r\n").encode()
            history = self.directory / "history"
            history.mkdir(exist_ok=True)
            self.witness = history / f"m3-{p.sha256_bytes(captured_raw)}.json"
            self.witness.write_bytes(captured_raw)

    def capture(self, **kwargs):
        return p.capture_m3_naming_snapshot(
            REPORT, CRITICAL, output_path=self.path,
            m2_snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH,
            captured_at=SNAPSHOT["captured_at"], **kwargs)

    def test_new_project_subject_validator_is_real_and_complete(self):
        self.seed()
        result = self.capture(replace_stale=True)
        self.assertTrue(result["valid"] and result["complete"])
        after = json.loads(self.path.read_bytes())
        self.assertEqual(after["adjudication_receipt_id"], SNAPSHOT["adjudication_receipt_id"])
        self.assertEqual(after["english_projection_sha256"], REPORT["english_projection_sha256"])

    def test_explicit_option_is_required(self):
        self.seed()
        with self.assertRaises(p.PipelineError):
            self.capture()
        self.assertEqual(self.path.read_bytes(), self.raw)

    def test_missing_captured_archive_is_rejected(self):
        self.seed(witness=False)
        with self.assertRaisesRegex(p.PipelineError, "captured predecessor archive"):
            self.capture(replace_stale=True)
        self.assertEqual(self.path.read_bytes(), self.raw)

    def test_invalid_captured_output_cannot_be_overwritten(self):
        self.old["status"] = "captured"
        self.seed()
        with self.assertRaisesRegex(p.PipelineError, "invalid or stale captured"):
            self.capture(replace_stale=True)
        self.assertEqual(self.path.read_bytes(), self.raw)

    def test_changed_stale_prestate_is_rejected(self):
        self.seed()
        actual_validate = p.validate_m3_naming_snapshot
        def mutate_after_validation(*args, **kwargs):
            result = actual_validate(*args, **kwargs)
            self.path.write_bytes(self.raw + b" ")
            return result
        with mock.patch.object(p, "validate_m3_naming_snapshot", side_effect=mutate_after_validation):
            with self.assertRaisesRegex(p.PipelineError, "changed during capture"):
                self.capture(replace_stale=True)
        self.assertEqual(self.path.read_bytes(), self.raw + b" ")

    def test_required_exact_stale_bytes_are_preserved_before_replace(self):
        self.seed()
        result = self.capture(replace_stale=True)
        stale_archive = self.directory / "history" / f"m3-{p.sha256_bytes(self.raw)}.json"
        OBSERVATIONS.append({"finding": "F1", "new_snapshot_complete": result["complete"],
                             "stale_sha256": p.sha256_bytes(self.raw),
                             "required_archive_exists": stale_archive.exists(),
                             "fixture": str(self.path.relative_to(BASE))})
        self.assertTrue(stale_archive.exists(), "Exact stale raw bytes were overwritten without archival")
        self.assertEqual(stale_archive.read_bytes(), self.raw)

    def test_non_m3_closed_chain_cannot_authorize_stale_replacement(self):
        self.old.update(producer_receipt_id="RCP-20260809-0001",
                        review_receipt_id="RCP-20260809-0002",
                        adjudication_receipt_id="RCP-20260809-0003",
                        dossier_path=OFFICIAL["by_id"]["RCP-20260809-0001"]["output_path"])
        self.seed()
        witness_validation = p.validate_m3_naming_snapshot(
            REPORT, CRITICAL, snapshot_path=self.witness,
            m2_snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH)
        self.assertFalse(witness_validation["valid"])
        try:
            result = self.capture(replace_stale=True)
        except p.PipelineError:
            return
        OBSERVATIONS.append({"finding": "F2", "invalid_old_stage": "M0/PROJECT",
                             "old_witness_errors": witness_validation["errors"],
                             "new_snapshot_complete": result["complete"],
                             "fixture": str(self.path.relative_to(BASE))})
        self.fail("A hash-named synthetic archive and three closed M0 receipts authorized replacement")

    def test_reversed_old_roles_cannot_authorize_stale_replacement(self):
        self.old["producer_receipt_id"], self.old["review_receipt_id"] = (
            self.old["review_receipt_id"], self.old["producer_receipt_id"])
        self.seed()
        try:
            result = self.capture(replace_stale=True)
        except p.PipelineError:
            return
        OBSERVATIONS.append({"finding": "F2", "invalid_old_roles": "counter-reviewer/producer/adjudicator",
                             "new_snapshot_complete": result["complete"],
                             "fixture": str(self.path.relative_to(BASE))})
        self.fail("Old role/edge mismatch authorized replacement")

    def test_mismatching_old_scope_edge_hash_or_terminal_status_is_rejected(self):
        self.seed()
        mutations = (
            ("RCP-20260827-1300", "scope_id", "PROJECT-M4-PILOT"),
            ("RCP-20260827-1300", "review_of_receipt_id", "RCP-20260827-1301"),
            ("RCP-20260827-1301", "review_of_receipt_id", "RCP-20260827-1302"),
            ("RCP-20260827-1302", "review_of_receipt_id", "RCP-20260827-1300"),
            ("RCP-20260827-1301", "input_sha256", "0" * 64),
            ("RCP-20260827-1302", "input_sha256", "0" * 64),
            ("RCP-20260827-1300", "status", "superseded"),
        )
        for receipt_id, field, bad_value in mutations:
            with self.subTest(receipt_id=receipt_id, field=field):
                # Mutation fixtures deliberately violate registry contracts.
                # The public registry validator is not claimed to accept them.
                invalid_map = copy.deepcopy(OFFICIAL)
                invalid_map["by_id"][receipt_id][field] = bad_value
                with mock.patch.object(p, "validate_task_receipts", return_value=invalid_map):
                    with self.assertRaisesRegex(p.PipelineError, "closed old chain"):
                        self.capture(replace_stale=True)
                self.assertEqual(self.path.read_bytes(), self.raw)

    def test_stale_archive_collision_rejects_without_touching_snapshot(self):
        self.seed()
        archive = self.directory / "history" / f"m3-{p.sha256_bytes(self.raw)}.json"
        archive.write_bytes(b"independent collision fixture")
        with self.assertRaisesRegex(p.PipelineError, "stale snapshot archive collision"):
            self.capture(replace_stale=True)
        self.assertEqual(self.path.read_bytes(), self.raw)
        self.assertEqual(archive.read_bytes(), b"independent collision fixture")

    def test_archive_and_capture_rollback_when_second_replace_fails(self):
        self.seed()
        archive = self.directory / "history" / f"m3-{p.sha256_bytes(self.raw)}.json"
        self.assertFalse(archive.exists())
        real_replace = p.os.replace
        def fail_output_replace(source, destination):
            if Path(destination) == self.path:
                raise OSError("independent capture replacement failure")
            return real_replace(source, destination)
        with mock.patch.object(p.os, "replace", side_effect=fail_output_replace):
            with self.assertRaisesRegex(OSError, "independent capture replacement failure"):
                self.capture(replace_stale=True)
        self.assertEqual(self.path.read_bytes(), self.raw)
        self.assertFalse(archive.exists())
        self.assertFalse(list(self.directory.rglob(".*.json.*")))

    def test_identical_existing_stale_archive_is_preserved(self):
        self.seed()
        archive = self.directory / "history" / f"m3-{p.sha256_bytes(self.raw)}.json"
        archive.write_bytes(self.raw)
        result = self.capture(replace_stale=True)
        self.assertTrue(result["complete"])
        self.assertEqual(archive.read_bytes(), self.raw)


class TransactionAndInheritance(unittest.TestCase):
    def test_control_transaction_rolls_back_archives_and_three_controls(self):
        directory = BASE / "fixtures" / self._testMethodName
        directory.mkdir(parents=True, exist_ok=True)
        paths = {key: directory / Path(getattr(p, key)).name for key in (
            "M3_NAMING_SNAPSHOT_PATH", "PILOT_APPROVAL_PATH", "STYLE_FREEZE_PATH", "GATE_PATH")}
        originals = {path: getattr(p, key).read_bytes() for key, path in paths.items()}
        for path, raw in originals.items():
            path.write_bytes(raw)
        with mock.patch.multiple(p, **paths):
            payloads = p._m3_successor_control_payloads(originals)
            def fail():
                for key in ("M3_NAMING_SNAPSHOT_PATH", "PILOT_APPROVAL_PATH", "STYLE_FREEZE_PATH"):
                    self.assertEqual(json.loads(paths[key].read_bytes())["status"], "stale")
                self.assertEqual(json.loads(paths["GATE_PATH"].read_bytes())["artifact_locks"],
                                 json.loads(originals[paths["GATE_PATH"]])["artifact_locks"])
                raise p.PipelineError("independent forced post-write rejection")
            with self.assertRaisesRegex(p.PipelineError, "independent forced"):
                p._atomic_replace_file_set(payloads, verify=fail)
        self.assertEqual({path: path.read_bytes() for path in originals}, originals)
        self.assertTrue(all(not path.exists() for path in payloads if path not in originals))

    def test_real_0079_carrier_origin_can_remain_explicit_not_immediate(self):
        path = WORKSPACE / "data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015.producer.json"
        READS.add(path)
        producer = p.load_json(path)
        receipt = next(row for row in OFFICIAL["by_id"].values()
                       if row["role"] == "producer" and row["status"] == "completed"
                       and row["output_path"] == path.relative_to(WORKSPACE).as_posix())
        READS.add(WSPACE_PATH := WORKSPACE / producer["final_binding_and_inheritance"]["actual_prior_P"]["path"])
        context = p._m3_locked_inherited_item_context(producer, receipt, OFFICIAL, p.TASK_RECEIPTS_PATH)
        record = next(row for row in producer["item_records"] if row["item_id"] == "NOM-000053")
        declared = record["n4_system_review"]["promotion_representation"]["producer_task_id"]
        self.assertEqual(p._m3_inherited_item_carrier_author(
            context, record, ("n4_system_review", "promotion_representation"), declared), declared)
        self.assertNotEqual(declared, producer["producer_task_id"])
        # New identity is a test double only: this does not constitute a new P/C/A.
        successor = copy.deepcopy(producer)
        successor["producer_task_id"] = "/root/offline_test_only_successor"
        successor["current_producer_confirmation"]["task_id"] = successor["producer_task_id"]
        successor["current_producer_confirmation"]["responsibility"] = "Offline fixture, unchanged origin binding retained"
        new_context = p._m3_locked_inherited_item_context(
            successor, {**receipt, "task_id": successor["producer_task_id"]}, OFFICIAL, p.TASK_RECEIPTS_PATH)
        self.assertEqual(p._m3_inherited_item_carrier_author(
            new_context, record, ("n4_system_review", "promotion_representation"), declared), declared)
        with self.assertRaisesRegex(p.PipelineError, "item/REND/author"):
            p._m3_inherited_item_carrier_author(
                new_context, record, ("n4_system_review", "promotion_representation"), producer["producer_task_id"])
        changed = copy.deepcopy(record)
        changed["n4_system_review"]["promotion_representation"]["applicability"] = "OFFLINE_CHANGED"
        with self.assertRaisesRegex(p.PipelineError, "differs"):
            p._m3_inherited_item_carrier_author(
                new_context, changed, ("n4_system_review", "promotion_representation"), declared)
        OBSERVATIONS.append({"carrier_shape": "NOM-000053", "current_P": producer["producer_task_id"],
                             "origin_author": declared, "exact_origin_P": str(WSPACE_PATH.relative_to(WORKSPACE)),
                             "unchanged_origin_under_test_identity": True,
                             "wrong_author_and_changed_carrier_rejected": True})


if __name__ == "__main__":
    stream = io.StringIO()
    # v1 transaction/carrier checks remain frozen and unchanged; do not repeat.
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SnapshotBoundary)
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    AFTER = {str(path.relative_to(WORKSPACE)): p.sha256_bytes(path.read_bytes()) for path in PROTECTED}
    summary = {"actual_registry_valid": OFFICIAL["valid"], "actual_registry_rows": len(OFFICIAL["by_id"]),
               "tests_run": result.testsRun,
               "failures": [{"test": str(test), "traceback": trace} for test, trace in result.failures],
               "errors": [{"test": str(test), "traceback": trace} for test, trace in result.errors],
               "observations": OBSERVATIONS, "formal_before": BEFORE, "formal_after": AFTER,
               "protected_formal_files_unchanged": BEFORE == AFTER,
               "additional_read_paths": sorted(str(path.relative_to(WORKSPACE)) for path in READS)}
    (BASE / "independent-results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (BASE / "independent-tests.log").write_text(stream.getvalue(), encoding="utf-8")
    print(json.dumps({key: summary[key] for key in ("tests_run", "protected_formal_files_unchanged")}, ensure_ascii=False))
    print(stream.getvalue())
