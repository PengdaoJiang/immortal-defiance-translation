"""Daily saved-text checks and cache dependencies are not historical audits."""
from contextlib import ExitStack, redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from tests.receipt_helpers import ReceiptWorkspace


class CurrentInputFingerprintTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="current-fingerprint-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        original_root = p.ROOT
        for name, value in list(vars(p).items()):
            if isinstance(value, Path) and value.is_absolute() and value.is_relative_to(original_root):
                self.stack.enter_context(mock.patch.object(p, name, self.root / value.relative_to(original_root)))
        self.stack.enter_context(mock.patch.object(p, "ROOT", self.root))
        self.workspace = ReceiptWorkspace(p, self.root)
        self.chain = self.workspace.add_accepted_chain(
            stage="M3", scope_id="PROJECT", subject_sha256="A" * 64, label="current")
        self.old = self.workspace.add_accepted_chain(
            stage="M2", scope_id="OLD", subject_sha256="B" * 64, label="old")
        # Selection follows actual edges, not a status heuristic.
        self.write(p.M3_NAMING_SNAPSHOT_PATH, {"adjudication_receipt_id": self.chain.adjudication_receipt_id})
        for path in (p.GATE_PATH, p.DELIVERY_GATE_PATH, p.LOCAL_MASTER_CHECKSUMS_PATH, p.NOMENCLATURE_MANIFEST_PATH):
            self.write(path, {})
        self.config = {key: "absent.txt" for key in ("cleaning_log_path", "source_path", "patches_path")}

    def write(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((json.dumps(value)).encode('utf-8'))

    def fingerprint(self):
        with mock.patch.object(p, "validate_task_receipts", side_effect=AssertionError("full history read")):
            return p.build_input_fingerprint(self.config)

    def test_current_note_selection_and_its_sources_are_fingerprinted(self):
        selected = self.root / "translation/en/reader-notes.json"
        source = "data/editorial/commentary.json"
        target = self.root / source
        self.write(target, {"note": "A reading."})
        before = self.fingerprint()
        self.write(selected, {"coverage": "whole-book", "segments": {}, "placements": [{
            "target_id": "SU-000001-T0001", "source_ids": ["SU-000001-P0001"],
            "position": "adjacent", "en_sha256": "a"*64, "reader_sha256": "b"*64,
            "source": {"path": source, "sha256": p.sha256_bytes(target.read_bytes()).lower(), "pointer": "/note"},
        }]})
        selected_fingerprint = self.fingerprint()
        self.assertNotEqual(selected_fingerprint, before)
        self.write(target, {"note": "A changed reading."})
        self.assertNotEqual(self.fingerprint(), selected_fingerprint)

    def test_unselected_history_drift_and_removal_do_not_invalidate_current_cache(self):
        before = self.fingerprint()
        for row in self.workspace._rows[3:]:
            target = self.root / row["output_path"]
            target.write_bytes(b"changed old history")
            self.assertEqual(before, self.fingerprint())
            target.unlink()
            self.assertEqual(before, self.fingerprint())

    def test_every_current_review_ancestor_and_registry_identity_is_fingerprinted(self):
        before = self.fingerprint()
        for row in self.workspace._rows[:3]:
            target = self.root / row["output_path"]
            original = target.read_bytes()
            target.write_bytes(original + b"changed")
            self.assertNotEqual(before, self.fingerprint())
            target.unlink()
            self.assertNotEqual(before, self.fingerprint())
            target.write_bytes(original)
        self.workspace._rows[2]["task_id"] = self.workspace._rows[0]["task_id"]
        self.workspace._write_registry()
        self.assertNotEqual(before, self.fingerprint())

    def test_current_screening_and_its_direct_witness_still_change_freshness(self):
        witness = self.root / "data/research/witness.json"
        self.write(witness, {"condition": "keep the speaker's uncertainty"})
        screening = self.root / "data/research/screening.json"
        self.write(screening, {"evidence": {"path": witness.relative_to(self.root).as_posix(), "sha256": "A" * 64}})
        self.write(p.NOMENCLATURE_MANIFEST_PATH, {"screening_evidence": {
            "path": screening.relative_to(self.root).as_posix(), "sha256": "B" * 64}})
        before = self.fingerprint()
        witness.write_bytes(witness.read_bytes() + b" ")
        self.assertNotEqual(before, self.fingerprint())

    def test_domain_screening_is_used_without_resurrecting_old_build_path(self):
        producer = self.root / self.chain.dossier_path
        self.write(p.M2_NOMENCLATURE_SNAPSHOT_PATH, {"dossier_path": self.chain.dossier_path})
        self.write(p.NOMENCLATURE_MANIFEST_PATH, {"screening_evidence": {
            "path": "build/retired/screening.json", "sha256": "B" * 64}})
        retained = producer.parent / "inputs" / ("input-dispositions-" + "B" * 12 + ".json")
        self.write(retained, {"limits": "uncertain"})
        before = self.fingerprint()
        retained.write_bytes(retained.read_bytes() + b" ")
        self.assertNotEqual(before, self.fingerprint())
        self.assertFalse((self.root / "build").exists())
        current = self.fingerprint()
        old = self.root / "build/retired/screening.json"
        self.write(old, {"irrelevant": "old physical address appeared"})
        self.assertEqual(current, self.fingerprint())
        old.write_bytes(b"changed obsolete bytes")
        self.assertEqual(current, self.fingerprint())
        old.unlink()
        self.assertEqual(current, self.fingerprint())

    def test_historical_compatibility_subtree_is_not_a_current_input(self):
        historical = self.root / "data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json"
        self.write(historical, {"artifact": {"path": "old.json", "sha256": "A" * 64}})
        self.write(self.root / "old.json", {})
        before = self.fingerprint()
        historical.write_bytes(b"changed history")
        (self.root / "old.json").unlink()
        self.assertEqual(before, self.fingerprint())

    def test_current_m2_direct_proofs_and_signed_tables_invalidate_without_old_tree_replay(self):
        package = self.root / "data/nomenclature/discovery/attempts/current"
        producer_path = package / "producer.json"
        candidate_root = "build/retired-candidate"
        names = ("items", "forms", "chinese-origins", "name-analysis", "dossiers", "sources")
        table_raw = b"signed table\n"
        table_identity = p.sha256_bytes(table_raw)
        table_refs = [{"path": f"{candidate_root}/{'research' if name == 'sources' else 'nomenclature'}/{name}.tsv",
                       "sha256": table_identity} for name in names]
        proof_names = {"input_manifest": "PROJECT-input-manifest.json",
                       "candidate_output_locks": "candidate-output-locks.json",
                       "standard_calculation": "subject-calculation.json"}
        producer = {"candidate_root": candidate_root, **{
            field: {"path": f"build/retired-project/{name}", "sha256": "B" * 64}
            for field, name in proof_names.items()}}
        self.write(producer_path, producer)
        self.write(p.M2_NOMENCLATURE_SNAPSHOT_PATH, {
            "schema_version": 2, "acceptance_profile": p.M2_EXTERNAL_PROFILE, "status": "captured",
            "dossier_path": producer_path.relative_to(self.root).as_posix()})
        for name in proof_names.values():
            self.write(package / name, {"candidate_files": table_refs} if name == proof_names["input_manifest"] else {})
        locked = package / "locked-inputs"
        locked.mkdir()
        for name in names:
            (locked / f"{name}-{table_identity[:12]}.tsv").write_bytes(table_raw)
        targets = [package / name for name in proof_names.values()] + list(locked.glob("*.tsv"))
        before = self.fingerprint()
        for target in targets:
            with self.subTest(path=target.name):
                raw = target.read_bytes()
                target.write_bytes(raw + b" ")
                self.assertNotEqual(before, self.fingerprint())
                target.unlink()
                self.assertNotEqual(before, self.fingerprint())
                target.write_bytes(raw)
        self.assertFalse((self.root / "build").exists())
        for reference in list(producer[field] for field in proof_names) + table_refs:
            old = self.root / reference["path"]
            old.parent.mkdir(parents=True, exist_ok=True)
            old.write_bytes(b"obsolete candidate reappeared")
            self.assertEqual(before, self.fingerprint())
            old.write_bytes(b"changed obsolete bytes")
            self.assertEqual(before, self.fingerprint())
            old.unlink()
            self.assertEqual(before, self.fingerprint())

    def test_m2_same_signed_formal_bytes_survive_retained_copy_retirement(self):
        package = self.root / "data/nomenclature/discovery/attempts/current"
        producer_path = package / "producer.json"
        candidate_root = "build/retired-candidate"
        raw = b"origin_id\nORIGIN-1\n"
        identity = p.sha256_bytes(raw)
        reference = {"path": f"{candidate_root}/nomenclature/chinese-origins.tsv",
                     "sha256": identity, "bytes": len(raw)}
        self.write(producer_path, {"candidate_root": candidate_root,
            "input_manifest": {"path": "build/retired/PROJECT-input-manifest.json", "sha256": "A" * 64}})
        self.write(package / "PROJECT-input-manifest.json", {"candidate_files": [reference]})
        self.write(p.M2_NOMENCLATURE_SNAPSHOT_PATH, {
            "schema_version": 2, "acceptance_profile": p.M2_EXTERNAL_PROFILE, "status": "captured",
            "dossier_path": producer_path.relative_to(self.root).as_posix()})
        retained = package / "locked-inputs" / f"chinese-origins-{identity[:12]}.tsv"
        retained.parent.mkdir()
        retained.write_bytes(raw)
        formal = p.NOMENCLATURE_DIR / "chinese-origins.tsv"
        formal.write_bytes(raw)
        before = self.fingerprint()
        retained.unlink()
        self.assertEqual(before, self.fingerprint())
        # The actual current guard also ignores a wrong retained copy when the
        # formal copy has the exact signed bytes; this is not a hidden alias.
        retained.write_bytes(b"unusable retained bytes")
        self.assertEqual(before, self.fingerprint())
        retained.write_bytes(raw)
        formal.write_bytes(raw + b"changed current input")
        self.assertNotEqual(before, self.fingerprint())
        formal.write_bytes(raw)
        retained.unlink()
        formal.write_bytes(raw + b"no valid original remains")
        self.assertNotEqual(before, self.fingerprint())
        formal.unlink()
        self.assertNotEqual(before, self.fingerprint())

    def current_asset(self):
        asset = self.root / "data/nomenclature/current-assets/actual.jsonl"
        asset.parent.mkdir(parents=True)
        raw = b'{"actual_use":"speaker uncertainty retained"}\n'
        asset.write_bytes(raw)
        name = asset.relative_to(self.root).as_posix()
        producer = self.root / "data/nomenclature/current-producer.json"
        self.write(producer, {"item_records": [{"actual_uses": {"current_use_asset": name}}],
            "attachments": [{"formal_target_path": name, "sha256": p.sha256_bytes(raw), "bytes": len(raw)},
                            {"formal_target_path": "data/research/absent-history.json", "sha256": "B" * 64, "bytes": 10}]})
        self.workspace._rows[0]["output_path"] = producer.relative_to(self.root).as_posix()
        self.workspace._rows[0]["output_sha256"] = p.sha256_bytes(producer.read_bytes())
        self.workspace._rows[1]["input_sha256"] = self.workspace._rows[0]["output_sha256"]
        self.workspace._write_registry()
        dossier = dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS["dossiers"], "")
        dossier.update(stage="M3", status="accepted", producer_receipt_id=self.chain.producer_receipt_id,
                       dossier_path=producer.relative_to(self.root).as_posix())
        (p.NOMENCLATURE_DIR / "dossiers.tsv").write_bytes((p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS["dossiers"], [dossier])).encode('utf-8'))
        return asset

    def test_selected_current_asset_bytes_and_absence_are_not_just_its_lock(self):
        asset = self.current_asset()
        with mock.patch.object(p, "_m3_selected_domain_evidence", wraps=p._m3_selected_domain_evidence) as read:
            before = self.fingerprint()
        self.assertEqual({call.args[0]["path"] for call in read.call_args_list},
                         {asset.relative_to(self.root).as_posix(), self.workspace._rows[0]["output_path"]})
        raw = asset.read_bytes()
        asset.write_bytes(raw + b"changed")
        with self.assertRaises(p.PipelineError):
            self.fingerprint()
        asset.unlink()
        self.assertNotEqual(before, self.fingerprint())

    def test_referenced_historical_m3_chain_does_not_expand_its_old_use_tree(self):
        self.current_asset()
        old_producer = self.root / "data/nomenclature/old-producer.json"
        self.write(old_producer, {
            "item_records": [{"actual_uses": {"current_use_asset": "data/history/absent-old-use.jsonl"}}],
            "attachments": [{"formal_target_path": "data/history/absent-old-use.jsonl", "sha256": "B" * 64, "bytes": 20}]})
        for row in self.workspace._rows[3:]:
            row["stage"] = "M3"
            row["status"] = "superseded"
        self.workspace._rows[3]["output_path"] = old_producer.relative_to(self.root).as_posix()
        self.workspace._rows[3]["output_sha256"] = p.sha256_bytes(old_producer.read_bytes())
        self.workspace._write_registry()
        self.write(p.M3_NAMING_SNAPSHOT_PATH, {"adjudication_receipt_id": self.chain.adjudication_receipt_id,
            "retained_history": {"adjudication_receipt_id": self.old.adjudication_receipt_id}})
        with mock.patch.object(p, "_m3_selected_domain_evidence", wraps=p._m3_selected_domain_evidence) as read:
            self.fingerprint()
        self.assertNotIn("absent-old-use", str(read.call_args_list))
        self.assertNotIn("old-producer", str(read.call_args_list))

    def test_explicit_git_reads_missing_selected_bytes_without_restoring_or_masking_drift(self):
        asset = self.current_asset()
        raw = asset.read_bytes()
        env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
        def git(*args):
            return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}", "-C", str(self.root), *args], env=env, check=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
        git("init", "-q")
        git("add", asset.relative_to(self.root).as_posix())
        git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "current evidence")
        revision = git("rev-parse", "HEAD")
        live = self.fingerprint()
        explicit = p.build_input_fingerprint(self.config, m3_evidence_commit_oid=revision)
        self.assertNotEqual(live, explicit)
        asset.unlink()
        self.assertEqual(explicit, p.build_input_fingerprint(self.config, m3_evidence_commit_oid=revision))
        self.assertFalse(asset.exists())
        self.assertNotEqual(live, self.fingerprint())
        for invalid in ("HEAD", "0" * 40):
            with self.subTest(revision=invalid), self.assertRaises(p.PipelineError):
                p.build_input_fingerprint(self.config, m3_evidence_commit_oid=invalid)
        asset.write_bytes(raw + b"live drift")
        with self.assertRaises(p.PipelineError):
            p.build_input_fingerprint(self.config, m3_evidence_commit_oid=revision)

    def test_cache_and_build_forward_the_explicit_revision_without_defaulting(self):
        revision = "a" * 40
        for value in (None, revision):
            expected = {"m3_evidence_commit_oid": value} if value else {}
            with mock.patch.object(Path, "exists", return_value=True), \
                    mock.patch.object(p, "load_json", return_value={"input_fingerprint": "old"}), \
                    mock.patch.object(p, "build_input_fingerprint", return_value="new") as fingerprint:
                self.assertFalse(p.build_is_fresh({"build_dir": "build"}, **expected))
            fingerprint.assert_called_once_with({"build_dir": "build"}, **expected)
            with mock.patch.object(p, "load_config", return_value={}), \
                    mock.patch.object(p, "validate_baseline_manifest"), \
                    mock.patch.object(p, "build_input_fingerprint", side_effect=RuntimeError("stop before build writes")) as fingerprint:
                with self.assertRaisesRegex(RuntimeError, "stop before build writes"):
                    p.run_build(**expected)
            fingerprint.assert_called_once_with({}, **expected)


class DailyTranslationQATests(unittest.TestCase):
    def test_default_cli_is_read_only_and_does_not_authorize_or_inspect_history(self):
        corpus = object()
        result = {"valid": True, "translation_files": 99, "errors": [], "warnings": []}
        with mock.patch.object(p, "run_build", side_effect=AssertionError("global build")), \
                mock.patch.object(p, "validate_baseline_manifest", side_effect=AssertionError("historical evidence")), \
                mock.patch.object(p, "_current_corpus_for_assembly", return_value=({}, "", [], [], corpus, "A" * 64)), \
                mock.patch.object(p, "validate_translation_units", return_value=result) as validate, \
                redirect_stdout(io.StringIO()) as output:
            self.assertEqual(p.command_translation_qa(SimpleNamespace(editorial_store=None, full_stage=False)), 0)
        self.assertEqual(validate.call_args.args, (corpus,))
        self.assertEqual(validate.call_args.kwargs, {"validation_only": True})
        self.assertIn("no production authorization, hold release, or stage acceptance", output.getvalue())
        self.assertNotIn("metadata:", output.getvalue())

    def test_full_stage_remains_explicit_and_not_available_for_isolated_store(self):
        args = p.build_parser().parse_args(["translation-qa", "--full-stage"])
        report = {"valid": True, "translation_files": 0, "errors": [], "warnings": []}
        with mock.patch.object(p, "run_build", return_value=({"translation_qa": report}, None)) as build, redirect_stdout(io.StringIO()):
            self.assertEqual(p.command_translation_qa(args), 0)
        build.assert_called_once_with(quiet=True)
        with self.assertRaisesRegex(p.PipelineError, "isolated editorial store"):
            p.command_translation_qa(SimpleNamespace(editorial_store=Path("store"), full_stage=True))
        self.assertFalse(p.build_parser().parse_args(["translation-qa"]).full_stage)

    def test_only_explicit_global_qa_can_select_the_m3_evidence_revision(self):
        args = p.build_parser().parse_args(["translation-qa", "--full-stage", "--m3-evidence-commit", "a" * 40])
        report = {"valid": True, "translation_files": 0, "errors": [], "warnings": []}
        with mock.patch.object(p, "run_build", return_value=({"translation_qa": report}, None)) as build, redirect_stdout(io.StringIO()):
            self.assertEqual(p.command_translation_qa(args), 0)
        build.assert_called_once_with(quiet=True, m3_evidence_commit_oid="a" * 40)
        args.full_stage = False
        with self.assertRaisesRegex(p.PipelineError, "requires --full-stage"):
            p.command_translation_qa(args)


class WorkPackageReceiptScopeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="package-receipt-scope-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.workspace = ReceiptWorkspace(p, self.root)
        self.stack.enter_context(mock.patch.object(p, "ROOT", self.root))
        self.stack.enter_context(mock.patch.object(p, "TASK_RECEIPTS_PATH", self.workspace.registry_path))
        self.stack.enter_context(mock.patch.object(p, "validate_task_receipts", side_effect=AssertionError("full history read")))
        self.metadata_path = self.root / "metadata.json"
        self.document = {"status": "approved", "segments": []}
        self.metadata_path.write_bytes((json.dumps(self.document)).encode('utf-8'))
        scope = {"scope_id": "TR-META", "kind": "metadata", "metadata_source_ids": []}
        subject = p.translation_work_package_subject_sha256(milestone_id="M6", scope=scope, documents=[self.document])
        self.chain = self.workspace.add_accepted_chain(stage="M6", scope_id="TR-META", subject_sha256=subject, label="current")
        self.workspace.add_accepted_chain(stage="M3", scope_id="OLD", subject_sha256="B" * 64, label="old")
        for row in self.workspace._rows[3:]:
            (self.root / row["output_path"]).unlink()
        not_started = {"status": "not-started", "producer_receipt_id": None, "review_receipt_id": None,
                       "adjudication_receipt_id": None, "dossier_path": None, "updated_at": None, "notes": ""}
        self.package = {"scope_id": "TR-META", "kind": "metadata", "m5": not_started,
                        "m6": {"status": "approved", **self.chain.artifact_fields(),
                               "updated_at": "2026-08-09T01:00:00Z", "notes": ""}, "notes": ""}
        self.path = self.root / "packages.json"

    def validate(self):
        self.path.write_bytes((json.dumps({"schema_version": 1, "packages": [self.package], "notes": ""})).encode('utf-8'))
        return p.validate_translation_work_packages(
            object(), {"rows": []}, {"items": []}, {},
            {"present": True, "complete_source_coverage": True, "empty_english_segments": 0, "status": "approved"},
            path=self.path, translation_dir=self.root / "no-units", metadata_path=self.metadata_path)

    def test_actual_selected_chain_survives_unrelated_missing_history(self):
        report = self.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["m6_complete"])
        self.assertFalse(report["m5_complete"])

    def test_selected_drift_identity_and_missing_receipt_cannot_inherit(self):
        target = self.root / self.workspace._rows[1]["output_path"]
        raw = target.read_bytes()
        target.write_bytes(raw + b"changed")
        self.assertFalse(self.validate()["valid"])
        target.write_bytes(raw)
        target.unlink()
        self.assertFalse(self.validate()["valid"])
        target.write_bytes(raw)
        self.workspace._rows[2]["task_id"] = self.workspace._rows[0]["task_id"]
        self.workspace._write_registry()
        self.assertFalse(self.validate()["valid"])


if __name__ == "__main__":
    unittest.main()
