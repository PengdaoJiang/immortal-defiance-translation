"""Independent checks of explicit representations at actual M3 consumers."""
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

from scripts import editorial_delta as editorial
from scripts import novel_pipeline as p
from scripts import record_versions
from tests import test_judgment_references as judgment_fixture


class SelectedRecordConsumerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="selected-record-consumer-")
        self.addCleanup(temporary.cleanup)
        directory = Path(temporary.name).resolve()
        self.root, stage = directory / "source", directory / "candidate"
        self.root.mkdir()
        patch = mock.patch.object(p, "ROOT", p.Path(self.root))
        patch.start()
        self.addCleanup(patch.stop)
        self.bundle = "data/nomenclature/history/record-versions/fixture/bundle.json"
        self.names = {"first": "data/nomenclature/fixture/first.jsonl",
                      "second": "data/nomenclature/fixture/second.jsonl"}
        self.raw = {"first": b'{"same_anchor":"SU-1-P1","condition":"first exact scope"}\n',
                    "second": b'{"same_anchor":"SU-1-P1","condition":"different exact scope"}\n'}
        for version, name in self.names.items():
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(self.raw[version])
        report = record_versions.build_record_bundle(
            self.root, self.bundle, self.names, stage, base_version="first")
        for name in report["candidate_files"]:
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((stage / name).read_bytes())
        self.producer = {"input_manifest_sha256": "INPUT", "subject_sha256": "SUBJECT",
                         "item_records": [], "attachments": []}
        for version, name in self.names.items():
            self.producer["item_records"].append({
                "item_id": version, "item_subject_sha256": version + "-M3",
                "m2_item_subject_sha256": version + "-M2", "selected_rendering_id": version + "-REND",
                "actual_uses": {"current_use_asset": name}, "n4_system_review": {}})
            self.producer["attachments"].append({"formal_target_path": name,
                "sha256": p.sha256_bytes(self.raw[version]), "bytes": len(self.raw[version])})
        self.arguments = dict(item_ids=list(self.names),
            item_subjects={name: name + "-M3" for name in self.names},
            m2_item_subjects={name: name + "-M2" for name in self.names},
            renderings_by_item={name: [{"status": "approved", "rendering_id": name + "-REND"}] for name in self.names},
            precedents_by_item={name: [] for name in self.names}, source_metadata={})
        self.expected = self.consume()
        (self.root / self.names["second"]).unlink()

    def consume(self, **changes):
        return p._m3_inherited_scope_metadata(self.producer, **(self.arguments | changes))

    def no_git(self):
        return mock.patch.object(editorial, "GitPinnedEditorialView",
                                 side_effect=AssertionError("unexpected Git fallback"))

    def test_actual_metadata_reads_both_selected_versions_not_one_latest_version(self):
        original = copy.deepcopy(self.producer)
        observed = {}
        read = p._m3_selected_domain_evidence
        def capture(reference, **kwargs):
            path, raw = read(reference, **kwargs)
            observed[reference["path"]] = raw
            return path, raw
        with self.no_git(), mock.patch.object(p, "_m3_selected_domain_evidence", side_effect=capture):
            with p.m3_evidence_storage(record_bundles=[self.bundle]) as selected:
                actual = self.consume(m3_evidence_commit_oid="2" * 40)
                self.assertEqual(set(selected.reads), {("records-bytes", name) for name in self.names.values()})
        self.assertEqual(actual, self.expected)
        self.assertEqual(actual["current_use_attachment_count"], 2)
        for item in self.producer["item_records"]:
            self.assertEqual(observed[item["actual_uses"]["current_use_asset"]], self.raw[item["item_id"]])
        self.assertNotEqual(observed[self.names["first"]], observed[self.names["second"]])
        self.assertEqual(self.producer, original)
        self.assertFalse((self.root / self.names["second"]).exists())

    def test_scope_exit_and_exception_do_not_leave_a_hidden_reader(self):
        self.assertIsNone(p._m3_evidence_views.get())
        with p.m3_evidence_storage(record_bundles=[self.bundle]):
            self.assertEqual(self.consume(), self.expected)
        self.assertIsNone(p._m3_evidence_views.get())
        with self.no_git(), self.assertRaises(p.PipelineError):
            self.consume()
        with self.assertRaisesRegex(RuntimeError, "stop fixture"):
            with p.m3_evidence_storage(record_bundles=[self.bundle]):
                raise RuntimeError("stop fixture")
        self.assertIsNone(p._m3_evidence_views.get())

    def test_bad_consumer_lock_is_not_masked_by_a_valid_bundle_or_git(self):
        lock = self.producer["attachments"][1]
        for change in ({"sha256": "F" * 64}, {"bytes": lock["bytes"] + 1}):
            with self.subTest(change=change), self.no_git(), mock.patch.dict(lock, change):
                with self.assertRaises(p.PipelineError):
                    with p.m3_evidence_storage(record_bundles=[self.bundle]):
                        self.consume(m3_evidence_commit_oid="2" * 40)

    def test_wrong_or_duplicate_bundle_selection_fails_without_implicit_discovery(self):
        path = self.root / self.bundle
        document = json.loads(path.read_bytes())
        wrong = copy.deepcopy(document)
        wrong["versions"] = [wrong["versions"][0]]
        other = path.with_name("different-scope.json")
        other.write_text(json.dumps(wrong), encoding="utf-8")
        with self.no_git(), self.assertRaises(p.PipelineError):
            with p.m3_evidence_storage(record_bundles=[other.relative_to(self.root).as_posix()]):
                self.consume()
        with self.assertRaisesRegex(p.PipelineError, "conflicting"):
            with p.m3_evidence_storage(record_bundles=[self.bundle, self.bundle]):
                self.fail("duplicate selection must fail before consumption")
        self.assertIsNone(p._m3_evidence_views.get())

    def test_existing_original_drift_is_not_hidden_by_selected_bundle(self):
        (self.root / self.names["second"]).write_bytes(b"drifted local original\n")
        with self.no_git(), self.assertRaises(p.PipelineError):
            with p.m3_evidence_storage(record_bundles=[self.bundle]):
                self.consume(m3_evidence_commit_oid="2" * 40)

    def test_active_M3_scope_rejects_base_changed_after_actual_consumer_read(self):
        with self.no_git(), self.assertRaises(p.PipelineError):
            with p.m3_evidence_storage(record_bundles=[self.bundle]):
                self.assertEqual(self.consume(), self.expected)
                (self.root / self.names["first"]).write_bytes(b"changed after consumption\n")
        self.assertIsNone(p._m3_evidence_views.get())
        self.assertIsNone(editorial._ACTIVE_READ_SCOPE.get())

    def test_existing_outer_read_scope_retains_the_actual_M3_dependencies(self):
        with self.no_git(), self.assertRaises(editorial.EditorialDeltaError):
            with editorial._editorial_read_scope(self.root):
                with p.m3_evidence_storage(record_bundles=[self.bundle]):
                    self.assertEqual(self.consume(), self.expected)
                # M3's selection has ended, but the caller's verification
                # boundary still owns all physical dependencies it consumed.
                (self.root / self.names["first"]).write_bytes(b"changed before outer exit\n")
        self.assertIsNone(p._m3_evidence_views.get())
        self.assertIsNone(editorial._ACTIVE_READ_SCOPE.get())

    def test_cli_option_enters_context_at_actual_consumer_and_exits(self):
        args = p.build_parser().parse_args(["build", "--m3-record-bundle", self.bundle])
        def build(**kwargs):
            self.assertIsNotNone(p._m3_evidence_views.get())
            self.assertEqual(self.consume(), self.expected)
            return {}, None
        with self.no_git(), mock.patch.object(p, "run_build", side_effect=build) as owner, redirect_stdout(io.StringIO()):
            self.assertEqual(args.func(args), 0)
        owner.assert_called_once()
        self.assertIsNone(p._m3_evidence_views.get())

    def test_write_command_finishes_read_checks_before_simulated_formal_write(self):
        registry_name = "data/governance/fixture-registry.tsv"
        registry = self.root / registry_name
        registry.parent.mkdir(parents=True, exist_ok=True)
        before, after = b"original formal registry\n", b"simulated installed registry\n"
        registry.write_bytes(before)
        args = p.build_parser().parse_args(["m3-assemble", "--m3-record-bundle", self.bundle])
        def simulate_install(*args, **kwargs):
            # Do not carry a read-only request across the writer's commit point.
            self.assertIsNone(editorial._ACTIVE_READ_SCOPE.get())
            formal = editorial.PinnedEditorialView(self.root, [{"path": registry_name,
                "storage_path": registry_name, "sha256": p.sha256_bytes(before)}])
            self.assertEqual(formal.read_bytes(registry_name), before)
            formal.verify()
            self.assertEqual(self.consume(), self.expected)
            self.assertIsNone(editorial._ACTIVE_READ_SCOPE.get())
            registry.write_bytes(after)  # Fixture only; no real installer runs.
            return {"approved_renderings": 2, "accepted_m3_batches": 1, "formal_write_count": 1}
        with self.no_git(), mock.patch.object(p, "assemble_m3_naming_system", side_effect=simulate_install), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(args.func(args), 0)
        self.assertEqual(registry.read_bytes(), after)
        self.assertIsNone(editorial._ACTIVE_READ_SCOPE.get())
        self.assertIsNone(p._m3_evidence_views.get())

    def test_write_mode_still_verifies_base_drift_inside_each_read_before_return(self):
        reconstruct = record_versions._reconstruct
        def change_during_read(*args, **kwargs):
            result = reconstruct(*args, **kwargs)
            (self.root / self.names["first"]).write_bytes(b"changed inside read callback\n")
            return result
        with self.no_git(), mock.patch.object(record_versions, "_reconstruct", side_effect=change_during_read):
            with self.assertRaises(p.PipelineError):
                with p.m3_evidence_storage(record_bundles=[self.bundle], read_only=False):
                    self.consume()
        self.assertIsNone(editorial._ACTIVE_READ_SCOPE.get())
        self.assertIsNone(p._m3_evidence_views.get())

    def test_isolated_store_and_daily_translation_qa_reject_unused_selection(self):
        commands = (
            ["nomenclature-qa", "--editorial-store", "data/frozen", "--m3-record-bundle", self.bundle],
            ["translation-qa", "--m3-record-bundle", self.bundle],
        )
        for command in commands:
            args = p.build_parser().parse_args(command)
            with self.subTest(command=command), mock.patch.object(p, "run_build") as owner:
                with self.assertRaises(p.PipelineError):
                    args.func(args)
                owner.assert_not_called()
        self.assertIsNone(p._m3_evidence_views.get())

    def test_explicit_full_stage_translation_qa_allows_scoped_selection(self):
        args = p.build_parser().parse_args(["translation-qa", "--full-stage", "--m3-record-bundle", self.bundle])
        def stop_build(**kwargs):
            self.assertEqual(self.consume(), self.expected)
            raise RuntimeError("fixture stops before full build")
        with self.no_git(), mock.patch.object(p, "run_build", side_effect=stop_build):
            with self.assertRaisesRegex(RuntimeError, "fixture stops"):
                args.func(args)
        self.assertIsNone(p._m3_evidence_views.get())


class SelectedJudgmentConsumerTests(unittest.TestCase):
    def setUp(self):
        self.fixture = judgment_fixture.JudgmentReferenceTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        fixture = self.fixture
        patch = mock.patch.object(p, "ROOT", p.Path(fixture.root))
        patch.start()
        self.addCleanup(patch.stop)
        (fixture.root / fixture.original_name).unlink()
        self.view = fixture.view_path.relative_to(fixture.root).as_posix()
        self.receipt = {"stage": "M3", "role": "adjudicator", "output_path": fixture.original_name,
                        "output_sha256": fixture.sha}

    def consume(self):
        return p._read_m3_json_artifact(self.fixture.original_name, label="selected A",
                                       receipt=self.receipt)

    def test_actual_M3_artifact_reader_uses_complete_judgment_document(self):
        with mock.patch.object(p, "_m3_selected_domain_evidence", side_effect=AssertionError("unexpected byte fallback")):
            with p.m3_evidence_storage(judgment_views=[self.view]) as selected:
                document, errors = self.consume()
                self.assertEqual(document, self.fixture.original)
                self.assertEqual(errors, [])
                self.assertIn(("judgment", self.fixture.original_name), selected.reads)
        self.assertIsNone(p._m3_evidence_views.get())
        self.assertFalse((self.fixture.root / self.fixture.original_name).exists())

    def test_changed_reading_judgment_cannot_pass_with_only_old_signature(self):
        self.fixture.document["unknown_literary_field"] = "altered judgment"
        self.fixture.save()
        with p.m3_evidence_storage(judgment_views=[self.view]):
            document, errors = self.consume()
        self.assertIsNone(document)
        self.assertTrue(errors)
        self.assertIsNone(p._m3_evidence_views.get())


if __name__ == "__main__":
    unittest.main()
