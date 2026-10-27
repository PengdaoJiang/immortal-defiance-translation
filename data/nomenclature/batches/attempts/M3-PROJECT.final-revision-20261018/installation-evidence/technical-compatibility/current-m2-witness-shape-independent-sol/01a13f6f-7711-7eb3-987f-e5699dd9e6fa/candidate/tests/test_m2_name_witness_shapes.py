"""Isolated M2 NAME-view regressions; no project guard or acceptance is mocked.

The three test-only identities and receipts never leave temporary fixtures.
Only workspace paths are redirected; registry, P/C/A and NAME helper are real.
"""
import ast
import copy
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_promotion_representation import JOB, CANDIDATE, p, write_json, write_tsv


class NameFixture:
    def __init__(self, root, shape):
        self.root, self.shape = root, shape
        self.snapshot_path = root / "data/editorial/m2-chinese-nomenclature-snapshot.json"
        self.registry_path = root / "data/governance/fixture-receipts.tsv"
        self.ids = [f"RCP-20261013-99{i:02d}" for i in (1, 2, 3)]
        self.tasks = [f"/root/test_only_name_witness_{role}" for role in ("producer", "reviewer", "adjudicator")]
        self.paths = [f"data/fixture/{role}.json" for role in ("producer", "reviewer", "adjudicator")]
        self.candidate_root = "build/fixture-candidate"
        self.name_path = self.candidate_root + "/nomenclature/name-analysis.tsv"
        self.input_path = "build/fixture-input-manifest.json"
        self.locks_path = "build/fixture-output-locks.json"
        self.snapshot = {"schema_version": 2, "acceptance_profile": p.M2_EXTERNAL_PROFILE,
            "status": "captured", "chinese_projection_sha256": "A" * 64,
            "screening_sha256": "B" * 64, "source_critical_sha256": "C" * 64,
            "producer_receipt_id": self.ids[0], "review_receipt_id": self.ids[1],
            "adjudication_receipt_id": self.ids[2], "dossier_path": self.paths[0]}
        self.subject = p.governed_subject_sha256(self.snapshot)
        self.historical = []
        for i, status in enumerate(("reviewed", "proposed", "superseded"), 1):
            row = {key: "" for key in p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"]}
            row.update(name_analysis_id=f"NAME-{i:06d}", item_id=f"NOM-{i:06d}",
                structure_type="surname-given", surname_zh="测", given_name_zh="试",
                literal_elements="测试", disclosure_constraint="保留原条件", status=status,
                review_receipt_id=self.ids[1], notes="Synthetic technical fixture only.")
            self.historical.append(row)
        self.current = copy.deepcopy(self.historical)
        write_tsv(root / self.name_path, p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], self.historical)
        name_ref = {"path": self.name_path, "sha256": p.sha256_bytes((root / self.name_path).read_bytes())}
        self.manifest = {"schema_version": 2, "stage": "M2", "scope_id": "PROJECT",
            "subject_sha256": self.subject, "chinese_projection_sha256": "A" * 64,
            "screening_sha256": "B" * 64, "candidate_files": [copy.deepcopy(name_ref)],
            "prepared_by_mechanical_task": "/root/test_only_mechanical_preparer",
            "actual_producer_not_signed_here": True}
        self.locks = {"files": [copy.deepcopy(name_ref)]}
        if shape == "legacy":
            self.manifest = {"files": [copy.deepcopy(name_ref)], "locked_input_count": 1}
            self.locks.update(candidate_root=self.candidate_root, subject_sha256=self.subject, task_id=self.tasks[0])
            self.locks["files"][0]["path"] = "nomenclature/name-analysis.tsv"
        self.producer = {"schema_version": 2, "stage": "M2", "scope_id": "PROJECT",
            "task_id": self.tasks[0], "subject_sha256": self.subject,
            "chinese_projection_sha256": "A" * 64, "screening_sha256": "B" * 64,
            "input_manifest": {"path": self.input_path},
            "candidate_output_locks": {"path": self.locks_path},
            "candidate_root": {"path": self.candidate_root} if shape == "legacy" else self.candidate_root}
        # Legacy metadata stays valid: it is not part of the reference key pair.
        if shape == "legacy":
            self.producer["input_manifest"]["locked_input_count"] = 1
            self.producer["candidate_output_locks"]["candidate_file_count"] = 1
        self.freeze_inputs()
        self.freeze_chain()

    def freeze_inputs(self):
        write_json(self.root / self.input_path, self.manifest)
        write_json(self.root / self.locks_path, self.locks)
        self.input_hash = p.sha256_bytes((self.root / self.input_path).read_bytes())
        self.producer["input_manifest"]["sha256"] = self.input_hash
        self.producer["candidate_output_locks"]["sha256"] = p.sha256_bytes((self.root / self.locks_path).read_bytes())

    def freeze_chain(self):
        write_json(self.snapshot_path, self.snapshot)
        write_json(self.root / self.paths[0], self.producer)
        p_hash = p.sha256_bytes((self.root / self.paths[0]).read_bytes())
        write_json(self.root / self.paths[1], {"subject_sha256": self.subject,
            "producer_output_sha256": p_hash, "test_only": True})
        c_hash = p.sha256_bytes((self.root / self.paths[1]).read_bytes())
        write_json(self.root / self.paths[2], {"subject_sha256": self.subject,
            "review_output_sha256": c_hash, "disposition": "accepted", "test_only": True})
        hashes = [p.sha256_bytes((self.root / path).read_bytes()) for path in self.paths]
        self.rows = []
        for i, role in enumerate(("producer", "counter-reviewer", "adjudicator")):
            self.rows.append({"receipt_id": self.ids[i], "task_id": self.tasks[i], "role": role,
                "stage": "M2", "scope_id": "PROJECT", "input_sha256": self.input_hash if i == 0 else hashes[i - 1],
                "output_path": self.paths[i], "output_sha256": hashes[i],
                "review_of_receipt_id": "" if i == 0 else self.ids[i - 1], "context_policy": "full-context",
                "status": "accepted" if i == 2 else "completed", "created_at": f"2026-10-13T00:0{i}:00Z",
                "notes": "Synthetic fixture, never a project receipt."})
        self.write_registry()

    def write_registry(self):
        write_tsv(self.registry_path, p.TASK_RECEIPT_HEADER, self.rows)

    def run(self):
        with mock.patch.multiple(p, ROOT=self.root, M2_NOMENCLATURE_SNAPSHOT_PATH=self.snapshot_path):
            receipts = p.validate_task_receipts(self.registry_path)
            return p._m2_external_accepted_name_view(self.current, snapshot_path=self.snapshot_path, receipts=receipts)


class M2NameWitnessShapeTests(unittest.TestCase):
    def fixture(self, shape="plain"):
        tmp = tempfile.TemporaryDirectory(prefix="name-witness-test-", dir=JOB)
        self.addCleanup(tmp.cleanup)
        return NameFixture(Path(tmp.name), shape)

    def test_both_signed_shapes_recover_only_the_historical_english_view(self):
        for shape in ("legacy", "plain"):
            with self.subTest(shape=shape):
                f = self.fixture(shape)
                before = copy.deepcopy(f.current)
                self.assertEqual(f.run(), f.historical)
                for row in f.current[:2]:
                    row.update(pinyin_form="Synthetic English", recommended_strategy="pinyin", status="approved",
                               review_receipt_id="RCP-20261013-9909")
                changed = copy.deepcopy(f.current)
                view = f.run()
                for old, actual in zip(f.historical, view):
                    for key in ("pinyin_form", "recommended_strategy", "status"):
                        self.assertEqual(actual[key], old[key])
                self.assertEqual(f.current, changed)  # No rewrite of actual M3 cells.
                self.assertNotEqual(before, changed)

    def test_input_manifest_must_exist_be_locked_and_bind_the_producer_receipt(self):
        for shape in ("legacy", "plain"):
            for change in ("absent", "not-object", "wrong-hash", "wrong-path", "receipt-input", "drift"):
                with self.subTest(shape=shape, change=change):
                    f = self.fixture(shape)
                    if change == "absent": del f.producer["input_manifest"]
                    elif change == "not-object": f.producer["input_manifest"] = f.input_path
                    elif change == "wrong-hash": f.producer["input_manifest"]["sha256"] = "D" * 64
                    elif change == "wrong-path": f.producer["input_manifest"]["path"] = "build/missing.json"
                    f.freeze_chain()
                    if change == "receipt-input":
                        f.rows[0]["input_sha256"] = "D" * 64; f.write_registry()
                    if change == "drift":
                        path = f.root / f.input_path; path.write_bytes(path.read_bytes() + b" \n")
                    with self.assertRaises(p.PipelineError): f.run()

    def test_canonical_manifest_wrong_subject_projection_scope_or_screening_is_rejected(self):
        for key in ("subject_sha256", "chinese_projection_sha256", "stage", "scope_id", "screening_sha256"):
            for absent in (False, True):
                with self.subTest(key=key, absent=absent):
                    f = self.fixture()
                    if absent: del f.manifest[key]
                    else: f.manifest[key] += "-wrong"
                    f.freeze_inputs(); f.freeze_chain()
                    with self.assertRaisesRegex(p.PipelineError, "canonical input manifest binding"): f.run()

    def test_producer_identity_subject_and_projection_cannot_be_borrowed(self):
        for key in ("task_id", "subject_sha256", "chinese_projection_sha256", "screening_sha256"):
            with self.subTest(key=key):
                f = self.fixture(); f.producer[key] += "-wrong"; f.freeze_chain()
                with self.assertRaises(p.PipelineError): f.run()
        f = self.fixture()
        f.producer["task_id"] = f.manifest["prepared_by_mechanical_task"]
        f.freeze_chain()
        with self.assertRaises(p.PipelineError): f.run()

    def test_legacy_output_lock_binding_is_still_required(self):
        for key in ("task_id", "subject_sha256", "candidate_root"):
            with self.subTest(key=key):
                f = self.fixture("legacy"); f.locks[key] += "-wrong"
                f.freeze_inputs(); f.freeze_chain()
                with self.assertRaisesRegex(p.PipelineError, "output locks lack"): f.run()

    def test_exact_name_entry_is_unique_in_both_locks_and_canonical_manifest(self):
        for source in ("locks", "manifest"):
            for change in ("duplicate", "missing", "sibling", "relative-only", "bad-list"):
                with self.subTest(source=source, change=change):
                    f = self.fixture()
                    parent, key = (f.locks, "files") if source == "locks" else (f.manifest, "candidate_files")
                    if change == "duplicate": parent[key].append(copy.deepcopy(parent[key][0]))
                    elif change == "missing": parent[key] = []
                    elif change == "sibling": parent[key][0]["path"] = "build/sibling/nomenclature/name-analysis.tsv"
                    elif change == "relative-only": parent[key][0]["path"] = "nomenclature/name-analysis.tsv"
                    else: parent[key] = {"not": "a list"}
                    f.freeze_inputs(); f.freeze_chain()
                    with self.assertRaises(p.PipelineError): f.run()

    def test_name_bytes_and_manifest_output_hash_agreement_are_required(self):
        for change in ("manifest-hash", "output-hash", "both-false-hash", "name-byte-drift", "lock-byte-drift"):
            with self.subTest(change=change):
                f = self.fixture()
                if change in ("manifest-hash", "both-false-hash"): f.manifest["candidate_files"][0]["sha256"] = "D" * 64
                if change in ("output-hash", "both-false-hash"): f.locks["files"][0]["sha256"] = "D" * 64
                f.freeze_inputs(); f.freeze_chain()
                if change in ("name-byte-drift", "lock-byte-drift"):
                    path = f.root / (f.name_path if change == "name-byte-drift" else f.locks_path)
                    path.write_bytes(path.read_bytes() + b" \n")
                with self.assertRaises(p.PipelineError): f.run()

    def test_root_and_reference_escape_and_bad_shapes_raise_pipeline_error(self):
        for shape in ("legacy", "plain"):
            for root in (None, [], 1, "", "../escape", "C:/outside"):
                with self.subTest(shape=shape, root=root):
                    f = self.fixture(shape)
                    f.producer["candidate_root"] = {"path": root} if shape == "legacy" else root
                    f.freeze_chain()
                    with self.assertRaises(p.PipelineError): f.run()
        for ref in (None, "bad-ref", [], 1):
            f = self.fixture(); f.producer["candidate_output_locks"] = ref; f.freeze_chain()
            with self.assertRaises(p.PipelineError): f.run()
        for ref in ("input_manifest", "candidate_output_locks"):
            f = self.fixture(); f.producer[ref]["path"] = "../outside.json"; f.freeze_chain()
            with self.assertRaises(p.PipelineError): f.run()

    def test_real_registry_rejects_invalid_incomplete_same_task_or_drifted_chains(self):
        for change in ("missing-C", "missing-A", "stale", "unaccepted", "same-task", "scope", "edge", "input-edge", "P-bytes", "C-bytes", "A-bytes"):
            with self.subTest(change=change):
                f = self.fixture()
                if change == "missing-C": f.rows.pop(1)
                elif change == "missing-A": f.rows.pop()
                elif change == "stale":
                    for row in f.rows: row["status"] = "stale"
                elif change == "unaccepted": f.rows[2]["status"] = "unresolved"
                elif change == "same-task": f.rows[2]["task_id"] = f.rows[0]["task_id"]
                elif change == "scope": f.rows[1]["scope_id"] = "OTHER"
                elif change == "edge": f.rows[2]["review_of_receipt_id"] = f.ids[0]
                elif change == "input-edge": f.rows[1]["input_sha256"] = "D" * 64
                else:
                    path = f.root / f.paths[("P-bytes", "C-bytes", "A-bytes").index(change)]
                    path.write_bytes(path.read_bytes() + b" \n")
                f.write_registry()
                with self.assertRaisesRegex(p.PipelineError, "accepted PROJECT P/C/A"): f.run()

    def test_all_chinese_cells_membership_duplicates_and_retirement_stay_protected(self):
        english = {"pinyin_form", "recommended_strategy", "status", "review_receipt_id"}
        for key in set(p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"]) - english:
            with self.subTest(key=key):
                f = self.fixture(); f.current[0][key] += "改"
                with self.assertRaises(p.PipelineError): f.run()
        for change in ("removed", "duplicate", "new", "retire", "revive", "demote"):
            with self.subTest(change=change):
                f = self.fixture()
                if change == "removed": f.current.pop()
                elif change == "duplicate": f.current.append(copy.deepcopy(f.current[0]))
                elif change == "new":
                    f.current.append({**f.current[0], "name_analysis_id": "NAME-000099"})
                elif change == "retire": f.current[0]["status"] = "superseded"
                elif change == "revive": f.current[2]["status"] = "approved"
                else: f.current[0]["status"] = "proposed"
                with self.assertRaises(p.PipelineError): f.run()

    def test_preacceptance_returns_current_but_captured_view_requires_formal_path(self):
        f = self.fixture()
        f.snapshot["status"] = "draft"; f.freeze_chain()
        self.assertIs(f.run(), f.current)
        f.snapshot["status"] = "captured"; f.freeze_chain()
        with mock.patch.multiple(p, ROOT=f.root, M2_NOMENCLATURE_SNAPSHOT_PATH=f.root / "other.json"):
            with self.assertRaisesRegex(p.PipelineError, "formal accepted snapshot path"):
                p._m2_external_accepted_name_view(f.current, snapshot_path=f.snapshot_path,
                    receipts=p.validate_task_receipts(f.registry_path))

    def test_all_other_code_including_m3_english_permissions_is_unchanged(self):
        source = JOB.parents[3] / "build/native-construction/root-m3-technical-combined-review-20261013/candidate/scripts/novel_pipeline.py"
        trees = [ast.parse(path.read_text(encoding="utf-8")) for path in (source, CANDIDATE / "scripts/novel_pipeline.py")]
        for tree in trees:
            tree.body = [node for node in tree.body if not (isinstance(node, ast.FunctionDef)
                and node.name == "_m2_external_accepted_name_view")]
        self.assertEqual(ast.dump(trees[0]), ast.dump(trees[1]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
