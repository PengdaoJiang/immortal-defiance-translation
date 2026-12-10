"""Exact Git storage for selected M3 originals; no new literary acceptance."""
import copy
import builtins
import csv
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from contextlib import contextmanager, redirect_stdout
from unittest import mock

from scripts import m5_bounded_freeze
from scripts import editorial_delta as editorial
from scripts import novel_pipeline as p
from scripts import pipeline_governance as governance
from tests.test_m3_successor import chain


@contextmanager
def _deny_physical_reads(paths):
    """Guard exact test-owned paths, not a production relocation mechanism."""
    denied = {os.path.normcase(os.path.abspath(path)) for path in paths}
    observed = []
    def block(original):
        def checked(file, *args, **kwargs):
            if (isinstance(file, (str, bytes, os.PathLike)) and
                    os.path.normcase(os.path.abspath(file)) in denied):
                observed.append(os.fsdecode(file))
                raise AssertionError("retired physical evidence read forbidden")
            return original(file, *args, **kwargs)
        return checked
    with mock.patch("builtins.open", block(builtins.open)), \
         mock.patch("io.open", block(io.open)), mock.patch("os.open", block(os.open)):
        yield observed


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
        return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}", "-C", str(self.root), *arguments], env=self.environment,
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
             mock.patch.object(p, "_read_m3_json_artifact", return_value=(self.producer, [])), \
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
        for command in (["audit"], ["chinese-qa"], ["freeze-stage", "M5"], ["master", "--full-stage"]):
            for revision in (None, "2" * 40):
                with self.subTest(command=command, revision=revision):
                    args = p.build_parser().parse_args(command +
                        (["--m3-evidence-commit", revision] if revision else []))
                    if command == ["freeze-stage", "M5"] and revision is None:
                        # Default M5 now has its own bounded entry. Stop there,
                        # rather than letting a wiring test read the real checkout.
                        with mock.patch.object(m5_bounded_freeze, "prepare", side_effect=RuntimeError("stopped at bounded freeze")) as bounded, \
                             mock.patch.object(p, "run_build") as build:
                            with self.assertRaisesRegex(RuntimeError, "stopped at bounded freeze"):
                                args.func(args)
                            bounded.assert_called_once()
                            build.assert_not_called()
                        continue
                    with (mock.patch.object(p, "_master_reader_notes", return_value=({}, {})),
                          mock.patch.object(p, "LOCAL_MASTER_CHECKSUMS_PATH") as historical_control,
                          mock.patch.object(p, "run_build", side_effect=RuntimeError("stopped at build")) as build):
                        historical_control.is_file.return_value = True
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
                        args = p.build_parser().parse_args([command, "--refresh"] +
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
    EVIDENCE_COMMIT = "242df26b1efe6139c420bf3d34b7f1e602ccaccb"

    @staticmethod
    def _producer_original(name, rows):
        matches = [row for row in rows if row["output_path"] == name
                   and row["stage"] == "M3" and row["role"] == "producer"]
        if len(matches) != 1:
            raise AssertionError(f"expected one exact registered M3 producer: {name}")
        receipt = matches[0]
        _, raw = p._m3_selected_domain_evidence(
            {"path": name, "sha256": receipt["output_sha256"]},
            evidence_commit_oid=CurrentM3GitStorageIntegration.EVIDENCE_COMMIT)
        return receipt, raw, json.loads(raw.decode("utf-8-sig"))

    @staticmethod
    def _current_producers():
        root = Path(p.ROOT).resolve()
        with (root / "data/nomenclature/dossiers.tsv").open(encoding="utf-8-sig", newline="") as handle:
            current = [row for row in csv.DictReader(handle, delimiter="\t")
                       if row["stage"] == "M3" and row["status"] == "accepted"]
        with (root / "data/governance/task-receipts.tsv").open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        producers = []
        for name in sorted({row["dossier_path"] for row in current}):
            receipt, _, producer = CurrentM3GitStorageIntegration._producer_original(name, rows)
            if {row["producer_receipt_id"] for row in current if row["dossier_path"] == name} != {receipt["receipt_id"]}:
                raise AssertionError(f"current dossier differs from its registered producer: {name}")
            producers.append(producer)
        return producers

    @staticmethod
    def duplicate_carrier_selection():
        """Bounded test inputs, not a runtime relocation/compatibility table."""
        root = Path(p.ROOT).resolve()
        producers = CurrentM3GitStorageIntegration._current_producers()
        selected = {}
        def select(value, locks):
            if isinstance(value, str) and value in locks:
                selected[value] = locks[value]
            elif isinstance(value, dict):
                for child in value.values():
                    select(child, locks)
            elif isinstance(value, list):
                for child in value:
                    select(child, locks)
        for producer in producers:
            locks = {ref["formal_target_path"]: ref for ref in producer["attachments"]
                     if "formal_target_path" in ref}
            for item in producer["item_records"]:
                select(item["actual_uses"], locks)
        base = "data/nomenclature/batches/attempts/"
        keepers = [base + name for name in (
            "M3-N2N4-20261011-0078.final-20261013/shared-additional-source-records.jsonl",
            "M3-N2N4-20261011-0078.final-20261013/shared-package-bounded-records.jsonl",
            "M3-N2N4-20261011-0079.final-20261013/shared-package-bounded-records.jsonl",
            "M3-N2N4-20261011-MEASURES.final-m2-20261015/current-map-overrides.jsonl",
            "M3-N2N4-20261011-MEASURES.final-20261013/current-source-bindings-and-limits.json",
        )]
        candidates = {}
        for retained in keepers:
            for name, lock in selected.items():
                if name != retained and lock["sha256"] == selected[retained]["sha256"]:
                    candidates[name] = {"bytes": lock["bytes"], "sha256": lock["sha256"],
                                        "retained_identical_copy": retained}
        cultural = base + ("M3-N2N4-20261011-PLACES.cultural-20261022/current-assets/"
                           "M3-N2N4-20261011-PLACES.final-20261013/exact-P-scope-handoffs.jsonl")
        candidates[cultural] = {"bytes": selected[cultural]["bytes"],
                               "sha256": selected[cultural]["sha256"],
                               "retained_current_successor": base + "M5-local-naming-20261022/PLACES-exact-P-scope-handoffs.jsonl"}
        return producers, selected, candidates

    def test_35_duplicate_carriers_use_242_from_current_P_and_paused_SU215_locks(self):
        root = Path(p.ROOT).resolve()
        revision = "242df26b1efe6139c420bf3d34b7f1e602ccaccb"
        producers, selected, candidates = self.duplicate_carrier_selection()
        self.assertEqual((len(producers), len(selected), len(candidates)), (19, 151, 35))
        self.assertEqual(sum(ref["bytes"] for ref in candidates.values()), 13005353)
        view = editorial.GitPinnedEditorialView(root, [
            {"path": name, "storage_path": name, "sha256": ref["sha256"]}
            for name, ref in candidates.items()
        ], commit_oid=revision)
        for name, ref in candidates.items():
            raw = view.read_bytes(name)
            self.assertEqual(len(raw), ref["bytes"])
            if (root / name).is_file():
                self.assertEqual(raw, (root / name).read_bytes())
            if "retained_identical_copy" in ref:
                retained = ref["retained_identical_copy"]
                lock = selected[retained]
                _, retained_raw = p._m3_selected_domain_evidence(
                    {"path": retained, "sha256": lock["sha256"], "bytes": lock["bytes"]},
                    evidence_commit_oid=revision)
                self.assertEqual(raw, retained_raw)
        view.verify()
        def arguments(producer):
            records = producer["item_records"]
            return dict(item_ids=[row["item_id"] for row in records],
                item_subjects={row["item_id"]: row["item_subject_sha256"] for row in records},
                m2_item_subjects={row["item_id"]: row["m2_item_subject_sha256"] for row in records},
                renderings_by_item={row["item_id"]: [{"status": "approved", "rendering_id": row["selected_rendering_id"]}] for row in records},
                precedents_by_item={row["item_id"]: [] for row in records}, source_metadata={},
                m3_evidence_commit_oid=revision)
        expected = [p._m3_inherited_scope_metadata(producer, **arguments(producer)) for producer in producers]
        absolute = {root / name for name in candidates}
        expected_git_reads = set(candidates) | {name for name in selected if not (root / name).is_file()}
        native_is_file, pinned_read = Path.is_file, editorial.GitPinnedEditorialView._read_bound
        observed = set()
        def is_file(path):
            return False if Path(path) in absolute else native_is_file(path)
        def read_git(bound, name):
            self.assertEqual(bound._commit_oid, revision)
            observed.add(name)
            return pinned_read(bound, name)
        with mock.patch.object(Path, "is_file", is_file), \
             mock.patch.object(editorial.GitPinnedEditorialView, "_read_bound", read_git), \
             _deny_physical_reads(absolute) as physical:
            actual = [p._m3_inherited_scope_metadata(producer, **arguments(producer)) for producer in producers]
            self.assertEqual(physical, [])
        self.assertEqual(actual, expected)
        self.assertEqual(observed, expected_git_reads)

        cultural = next(name for name, ref in candidates.items() if "retained_current_successor" in ref)
        successor = candidates[cultural]["retained_current_successor"]
        old_rows = {row["item_id"]: row for row in map(json.loads, view.read_bytes(cultural).decode("utf-8-sig").splitlines())}
        successor_lock = selected[successor]
        _, successor_raw = p._m3_selected_domain_evidence(
            {"path": successor, "sha256": successor_lock["sha256"], "bytes": successor_lock["bytes"]},
            evidence_commit_oid=revision)
        new_rows = {row["item_id"]: row for row in map(json.loads, successor_raw.decode("utf-8-sig").splitlines())}
        self.assertEqual(set(old_rows), set(new_rows))
        self.assertEqual({key for key in old_rows if old_rows[key] != new_rows[key]}, {"NOM-002791", "NOM-002792"})
        places = next(producer for producer in producers if any(
            row["actual_uses"].get("exact_scope_handoff_asset") == successor for row in producer["item_records"]))
        self.assertEqual({row["item_id"] for row in places["item_records"]
                          if row["actual_uses"].get("exact_scope_handoff_asset") == successor}, {"NOM-002791", "NOM-002792"})
        locks = (
            "data/editorial/m5/local-20261025/su215-local-chinese/original-evidence/m4-bilingual-counter-20261018/input-locks.json",
            "data/editorial/m5/local-20261025/su213-215-draft/original-evidence/m3-final-four-repairs-c-20261018/input-locks-SU215.json",
        )
        before = {name: (root / name).read_bytes() for name in locks}
        with _deny_physical_reads(absolute) as physical:
            for name, raw in before.items():
                refs = [ref for ref in governance.handoff_file_refs(json.loads(raw), kind="inputs")
                        if ref["path"] == cultural]
                self.assertEqual(len(refs), 1, name)
                report = governance.verify_handoff_files(
                    {"inputs": refs}, kind="inputs", workspace_root=root, byte_reader=view.read_bytes)
                self.assertEqual(report, {"kind": "inputs", "checked_files": 1})
            view.verify()
            self.assertEqual(physical, [])
        self.assertEqual(before, {name: (root / name).read_bytes() for name in locks})

    def test_current_0080_actual_prior_P_retains_280_records_through_exact_git(self):
        root = Path(p.ROOT).resolve()
        revision = "242df26b1efe6139c420bf3d34b7f1e602ccaccb"
        name = "data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-m2-20261015.producer.json"
        with (root / "data/governance/task-receipts.tsv").open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        receipt, original, producer = self._producer_original(name, rows)
        prior = producer["final_binding_and_inheritance"]["actual_prior_P"]
        self.assertEqual(prior["path"], "data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.rework-01-20261015.producer.json")
        self.assertEqual(prior["bytes"], 7111022)
        receipts = {"by_id": {row["receipt_id"]: row for row in rows}}
        args = (producer, receipt, receipts, None)
        options = {"m3_evidence_commit_oid": revision}
        expected = p._m3_locked_inherited_item_context(*args, **options)
        target = root / prior["path"]
        native_is_file = Path.is_file
        def is_file(path):
            return False if Path(path) == target else native_is_file(path)
        with mock.patch.object(Path, "is_file", is_file), _deny_physical_reads([target]) as physical:
            actual = p._m3_locked_inherited_item_context(*args, **options)
            self.assertEqual(physical, [])
        self.assertEqual(actual, expected)
        self.assertEqual(actual["author"], "/root/m3_p_names_titles")
        self.assertEqual(len(actual["records"]), 280)
        self.assertEqual(self._producer_original(name, rows)[1], original)

    def test_all_151_current_attachments_read_git_including_remaining_128_without_physical_reads(self):
        root = Path(p.ROOT).resolve()
        revision = "242df26b1efe6139c420bf3d34b7f1e602ccaccb"
        producers = self._current_producers()
        self.assertEqual(len(producers), 19)
        selected = {}
        def select(value, locks):
            if isinstance(value, str) and value in locks:
                if value in selected:
                    self.assertEqual((selected[value]["sha256"], selected[value]["bytes"]),
                                     (locks[value]["sha256"], locks[value]["bytes"]))
                selected[value] = locks[value]
            elif isinstance(value, dict):
                for child in value.values():
                    select(child, locks)
            elif isinstance(value, list):
                for child in value:
                    select(child, locks)
        for producer in producers:
            locks = {ref["formal_target_path"]: ref for ref in producer["attachments"] if "formal_target_path" in ref}
            for item in producer["item_records"]:
                select(item["actual_uses"], locks)
        previous = {name for name in selected if "/current-assets/" in name}
        remaining = set(selected) - previous
        self.assertEqual((len(selected), len(previous), len(remaining)), (151, 23, 128))
        self.assertEqual(sum(selected[name]["bytes"] for name in remaining), 81072034)
        absolute = {root / name for name in selected}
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
        native_is_file = Path.is_file
        pinned_read = editorial.GitPinnedEditorialView._read_bound
        observed = set()
        def is_file(path):
            return False if Path(path) in absolute else native_is_file(path)
        def read_git(view, logical):
            self.assertEqual(view._commit_oid, revision)
            observed.add(logical)
            return pinned_read(view, logical)
        with mock.patch.object(Path, "is_file", is_file), \
             mock.patch.object(editorial.GitPinnedEditorialView, "_read_bound", read_git), \
             _deny_physical_reads(absolute) as physical:
            with self.assertRaisesRegex(AssertionError, "physical evidence"):
                next(iter(absolute)).read_bytes()
            physical.clear()
            actual = [p._m3_inherited_scope_metadata(producer, **arguments(producer)) for producer in producers]
            self.assertEqual(physical, [])
        self.assertEqual(actual, expected)
        self.assertEqual(observed, set(selected))

    def test_two_old_titles_and_three_historical_reports_are_not_live_cache_inputs(self):
        root = Path(p.ROOT).resolve()
        revision = "242df26b1efe6139c420bf3d34b7f1e602ccaccb"
        base = "data/nomenclature/batches/attempts/"
        with (root / "data/governance/task-receipts.tsv").open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        _, _, producer = self._producer_original(base + "M3-N2N4-20261011-TITLES.final-m2-20261015.producer.json", rows)
        titles = [base + f"M3-N2N4-20261011-TITLES.{version}/actual-use-current.jsonl"
                  for version in ("final-20261013", "final-m2-20261015")]
        bindings, sizes = [], {}
        for name in titles:
            refs = [ref for ref in producer["attachments"] if ref.get("formal_target_path") == name]
            self.assertEqual(len(refs), 1)
            bindings.append({"path": name, "storage_path": name, "sha256": refs[0]["sha256"]})
            sizes[name] = refs[0]["bytes"]
        archive = producer["complete_literary_evidence_archive"]
        name = archive["formal_target_path"]
        self.assertEqual(name, base + "M3-final-20261013-evidence/archive-index-v35.json")
        bindings.append({"path": name, "storage_path": name, "sha256": archive["sha256"]})
        sizes[name] = 14637121
        report_inputs = (
            (base + "M3-PROJECT.final-revision-20261018/counter-review/input-locks.json", "inputs",
             "root-m3-final-install-20261018/installation-result.json",
             base + "M3-PROJECT.final-revision-20261018/installation-evidence/formal-installation-20261018/installation-result.json", 18703986),
            (base + "M3-N2N4-0080-20261006/original-evidence/01a11092-cbfa-7170-ab82-4317a746262f/handoff-locks.json", "outputs",
             "english-output-audit.jsonl",
             base + "M3-N2N4-0080-20261006/original-evidence/01a11092-cbfa-7170-ab82-4317a746262f/english-output-audit.jsonl", 11825401),
        )
        for lock, kind, suffix, storage, size in report_inputs:
            refs = [ref for ref in governance.handoff_file_refs(
                json.loads((root / lock).read_text(encoding="utf-8-sig")), kind=kind)
                if ref["path"].endswith(suffix)]
            self.assertEqual(len(refs), 1)
            bindings.append({"path": refs[0]["path"], "storage_path": storage, "sha256": refs[0]["sha256"]})
            sizes[refs[0]["path"]] = size
        self.assertEqual((len(bindings), sum(sizes.values())), (5, 54545698))
        originals = {row["path"]: (root / row["storage_path"]).read_bytes()
                     for row in bindings if (root / row["storage_path"]).is_file()}
        view = editorial.GitPinnedEditorialView(root, bindings, commit_oid=revision)
        with _deny_physical_reads([root / row["storage_path"] for row in bindings]) as physical:
            for row in bindings:
                raw = view.read_bytes(row["path"])
                self.assertEqual(len(raw), sizes[row["path"]])
                if row["path"] in originals:
                    self.assertEqual(raw, originals[row["path"]])
            view.verify()
            # This checks the live consumer boundary, not old literary acceptance.
            digest = p.build_input_fingerprint(p.load_config(), m3_evidence_commit_oid=revision)
            self.assertRegex(digest, r"^[A-F0-9]{64}$")
            self.assertEqual(physical, [])


if __name__ == "__main__":
    unittest.main()
