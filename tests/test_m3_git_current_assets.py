"""Exact Git storage for selected M3 originals; no new literary acceptance."""
import copy
import csv
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

from scripts import editorial_delta as editorial
from scripts import novel_pipeline as p
from tests.test_m3_successor import chain


class M3GitCurrentAssetTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="m3-git-current-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        patch = mock.patch.object(p, "ROOT", p.Path(self.root))
        patch.start()
        self.addCleanup(patch.stop)
        self.path = "data/nomenclature/batches/attempts/current/current-assets/actual-use-current.jsonl"
        self.target = self.root / self.path
        self.target.parent.mkdir(parents=True)
        self.raw = b'{"actual_use":"unchanged literary condition"}\n'
        self.target.write_bytes(self.raw)
        self.environment = {key: value for key, value in os.environ.items()
                            if not key.upper().startswith("GIT_")}
        self.git("init", "-q")
        self.git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "--allow-empty", "-qm", "older predecessor")
        self.predecessor = self.git("rev-parse", "HEAD").decode().strip()
        self.git("add", self.path)
        self.git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "frozen current attachment")
        self.revision = self.git("rev-parse", "HEAD").decode().strip()
        self.producer = {
            "input_manifest_sha256": "INPUT", "subject_sha256": "SUBJECT",
            "item_records": [{"item_id": "one", "item_subject_sha256": "one-M3",
                "m2_item_subject_sha256": "one-M2", "selected_rendering_id": "one-REND",
                "actual_uses": {"current_use_asset": self.path}, "n4_system_review": {}}],
            "attachments": [{"formal_target_path": self.path, "bytes": len(self.raw),
                             "sha256": p.sha256_bytes(self.raw)}],
        }
        self.kwargs = dict(item_ids=["one"], item_subjects={"one": "one-M3"},
            m2_item_subjects={"one": "one-M2"},
            renderings_by_item={"one": [{"status": "approved", "rendering_id": "one-REND"}]},
            precedents_by_item={"one": []}, source_metadata={})

    def git(self, *arguments):
        return subprocess.run(["git", "-C", str(self.root), *arguments], env=self.environment,
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout

    def read(self, **kwargs):
        return p._m3_inherited_scope_metadata(self.producer, **self.kwargs, **kwargs)

    def test_absent_current_asset_reads_exact_git_bytes_without_restoring(self):
        expected = self.read()
        original = copy.deepcopy(self.producer)
        self.target.unlink()
        with self.assertRaises(p.PipelineError):
            self.read()
        self.assertEqual(self.read(m3_evidence_commit_oid=self.revision), expected)
        self.assertEqual(self.producer, original)
        self.assertFalse(self.target.exists())

    def test_wrong_revision_hash_size_and_live_drift_still_fail(self):
        self.target.unlink()
        for revision in (self.predecessor, "HEAD", "0" * 40):
            with self.subTest(revision=revision), self.assertRaises(p.PipelineError):
                self.read(m3_evidence_commit_oid=revision)
        lock = self.producer["attachments"][0]
        for change in ({"sha256": "A" * 64}, {"bytes": len(self.raw) + 1}):
            with self.subTest(change=change), mock.patch.dict(lock, change), self.assertRaises(p.PipelineError):
                self.read(m3_evidence_commit_oid=self.revision)
        self.target.write_bytes(b"different live original")
        with self.assertRaises(p.PipelineError):
            self.read(m3_evidence_commit_oid=self.revision)

    def test_actual_batch_inheritance_keeps_prestate_and_evidence_commits_separate(self):
        self.target.unlink()
        rows = chain(100, "M3", "M3-N2N4-FIXTURE")
        rows[0]["input_sha256"] = "INPUT"
        tables = {"rendering-candidates": [{"item_id": "one", "status": "approved", "rendering_id": "one-REND"}],
                  "english-precedents": []}
        with mock.patch.object(p, "m3_n2n4_batch_input_manifest_sha256", return_value="INPUT"), \
             mock.patch.object(p, "nomenclature_item_subject_sha256", side_effect=lambda item, stage, **_: item + "-" + stage), \
             mock.patch.object(p, "_read_m1_json_artifact", return_value=(self.producer, [])), \
             mock.patch.object(p, "_m3_inherited_m2_input_sha256", return_value="INPUT") as inherited:
            result = p.validate_m3_n2n4_batch_artifacts(
                batch={"batch_id": "M3-N2N4-FIXTURE", "item_ids": ["one"]}, item_owners={},
                tables=tables, research_source_metadata={}, termbase_tables={},
                receipts={"by_id": {row["receipt_id"]: row for row in rows}},
                producer_receipt_id=rows[0]["receipt_id"], review_receipt_id=rows[1]["receipt_id"],
                adjudication_receipt_id=rows[2]["receipt_id"], dossier_path=rows[0]["output_path"],
                subject_sha256="SUBJECT", accepted_m3_predecessor={}, changed_scopes=set(),
                predecessor_commit_oid=self.predecessor, m3_evidence_commit_oid=self.revision)
        self.assertEqual(result["errors"], [])
        self.assertTrue(result["inherited_previous_acceptance"])
        self.assertEqual(result["current_use_attachment_count"], 1)
        self.assertEqual(inherited.call_args.kwargs["predecessor_commit_oid"], self.predecessor)
        self.assertFalse(self.target.exists())


class M3GitEvidenceCliTests(unittest.TestCase):
    def test_isolated_store_does_not_silently_ignore_formal_evidence_source(self):
        args = p.build_parser().parse_args(["nomenclature-qa", "--editorial-store", "data/fixture",
                                           "--m3-evidence-commit", "2" * 40])
        with mock.patch.object(p, "_command_editorial_current_check") as isolated, self.assertRaises(p.PipelineError):
            args.func(args)
        isolated.assert_not_called()

    def test_evidence_option_reaches_real_command_owners(self):
        revision = "2" * 40
        cases = [
            ("m3-assemble", "assemble_m3_naming_system", {"approved_renderings": 1, "accepted_m3_batches": 1, "formal_write_count": 0}),
            ("m3-receipts-assemble", "assemble_m3_task_receipts", {"receipt_count": 3, "accepted_chains": 1}),
            ("m4-receipts-assemble", "assemble_m4_task_receipts", {"receipt_count": 3, "accepted_chains": 1}),
            ("build", "run_build", ({}, None)),
            ("nomenclature-qa", "run_build", ({"nomenclature": {"chinese_research_complete": True,
                "english_naming_complete": True, "item_count": 1, "warnings": [], "errors": [], "valid": True}}, None)),
        ]
        for command, owner, value in cases:
            with self.subTest(command=command):
                args = p.build_parser().parse_args([command, "--m3-evidence-commit", revision])
                with mock.patch.object(p, owner, return_value=value) as called, redirect_stdout(io.StringIO()):
                    self.assertEqual(args.func(args), 0)
                self.assertEqual(called.call_args.kwargs["m3_evidence_commit_oid"], revision)
                self.assertNotIn("predecessor_commit_oid", called.call_args.kwargs)


class M3GitRefreshCliTests(unittest.TestCase):
    def test_all_other_build_commands_forward_only_an_explicit_revision(self):
        # Stop at the mocked build boundary: freeze/master production and all
        # filesystem writes are intentionally outside these CLI wiring tests.
        for command in (["audit"], ["chinese-qa"], ["freeze-stage", "M5"], ["master"]):
            for revision in (None, "2" * 40):
                with self.subTest(command=command, revision=revision):
                    args = p.build_parser().parse_args(command +
                        (["--m3-evidence-commit", revision] if revision else []))
                    with mock.patch.object(p, "run_build", side_effect=RuntimeError("stopped at build")) as build:
                        with self.assertRaisesRegex(RuntimeError, "stopped at build"):
                            args.func(args)
                    expected = {"quiet": True}
                    if revision:
                        expected["m3_evidence_commit_oid"] = revision
                    build.assert_called_once_with(**expected)

    def test_gate_and_milestones_use_the_same_revision_for_cache_and_refresh(self):
        for command in ("gate", "milestones"):
            for revision in (None, "2" * 40):
                for fresh in (False, True):
                    with self.subTest(command=command, revision=revision, fresh=fresh):
                        args = p.build_parser().parse_args([command] +
                            (["--m3-evidence-commit", revision] if revision else []))
                        config = {"build_dir": "build"}
                        with mock.patch.object(p, "load_config", return_value=config), \
                             mock.patch.object(p, "build_is_fresh", return_value=fresh) as check, \
                             mock.patch.object(p, "run_build") as build, \
                             mock.patch.object(p, "load_json", return_value={"ready_for_full_translation": False, "blockers": ["unchanged hold"]}), \
                             mock.patch.object(p, "milestones_markdown", return_value="unchanged status"), \
                             redirect_stdout(io.StringIO()):
                            self.assertEqual(args.func(args), 1 if command == "gate" else 0)
                        options = {"m3_evidence_commit_oid": revision} if revision else {}
                        check.assert_called_once_with(config, **options)
                        if fresh:
                            build.assert_not_called()
                        else:
                            build.assert_called_once_with(quiet=True, **options)

    def test_status_isolated_store_rejects_formal_evidence_option(self):
        for command in ("gate", "milestones"):
            with self.subTest(command=command):
                args = p.build_parser().parse_args([command, "--editorial-store", "data/fixture",
                                                   "--m3-evidence-commit", "2" * 40])
                with mock.patch.object(p, "_command_editorial_current_status") as isolated, \
                     mock.patch.object(p, "run_build") as build, \
                     mock.patch.object(p, "build_is_fresh") as freshness, \
                     self.assertRaises(p.PipelineError):
                    args.func(args)
                isolated.assert_not_called()
                build.assert_not_called()
                freshness.assert_not_called()


@unittest.skipUnless(os.environ.get("IMMORTAL_CURRENT_READ_INTEGRATION") == "1",
                     "opt-in read-only current project evidence check")
class CurrentM3GitStorageIntegration(unittest.TestCase):
    def test_all_23_current_assets_are_read_from_exact_git_with_physical_reads_forbidden(self):
        root = Path(p.ROOT).resolve()
        revision = "242df26b1efe6139c420bf3d34b7f1e602ccaccb"
        with (root / "data/nomenclature/dossiers.tsv").open(encoding="utf-8-sig", newline="") as handle:
            paths = sorted({row["dossier_path"] for row in csv.DictReader(handle, delimiter="\t")
                            if row["stage"] == "M3" and row["status"] == "accepted"})
        self.assertEqual(len(paths), 19)
        producers = [json.loads((root / path).read_text(encoding="utf-8-sig")) for path in paths]
        selected = set()
        def select(value, locks):
            if isinstance(value, str) and value in locks:
                selected.add(value)
            elif isinstance(value, dict):
                for child in value.values():
                    select(child, locks)
            elif isinstance(value, list):
                for child in value:
                    select(child, locks)
        for producer in producers:
            locks = {ref["formal_target_path"] for ref in producer["attachments"] if "formal_target_path" in ref}
            for item in producer["item_records"]:
                select(item["actual_uses"], locks)
        retired = {name for name in selected if "/current-assets/" in name}
        self.assertEqual((len(selected), len(retired)), (151, 23))
        absolute = {root / name for name in retired}
        def arguments(producer):
            records = producer["item_records"]
            return dict(item_ids=[row["item_id"] for row in records],
                item_subjects={row["item_id"]: row["item_subject_sha256"] for row in records},
                m2_item_subjects={row["item_id"]: row["m2_item_subject_sha256"] for row in records},
                renderings_by_item={row["item_id"]: [{"status": "approved", "rendering_id": row["selected_rendering_id"]}] for row in records},
                precedents_by_item={row["item_id"]: [] for row in records}, source_metadata={},
                m3_evidence_commit_oid=revision)
        # Before retirement this uses retained physical originals. Afterwards
        # the same check remains runnable against their explicit Git revision.
        expected = [p._m3_inherited_scope_metadata(producer, **arguments(producer)) for producer in producers]
        native_is_file, native_read = Path.is_file, Path.read_bytes
        pinned_read = editorial.GitPinnedEditorialView._read_bound
        observed = set()
        def is_file(path):
            return False if Path(path) in absolute else native_is_file(path)
        def read_bytes(path):
            if Path(path) in absolute:
                raise AssertionError("retired attachment physical read forbidden: " + str(path))
            return native_read(path)
        def read_git(view, logical):
            self.assertEqual(view._commit_oid, revision)
            observed.add(logical)
            return pinned_read(view, logical)
        with mock.patch.object(Path, "is_file", is_file), \
             mock.patch.object(Path, "read_bytes", read_bytes), \
             mock.patch.object(editorial.GitPinnedEditorialView, "_read_bound", read_git):
            actual = [p._m3_inherited_scope_metadata(producer, **arguments(producer)) for producer in producers]
        self.assertEqual(actual, expected)
        self.assertEqual(observed, retired)


if __name__ == "__main__":
    unittest.main()
