"""Isolated accepted-current M2 inheritance; no real corpus, QA or install."""
import copy
import csv
import io
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest import mock

from scripts import novel_pipeline as p
from scripts import project_paths
from scripts import m2_recovery_successor as recovery
from tests.test_m3_successor import chain


class CurrentM2InheritanceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="m2-current-inheritance-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.package = self.root / "data/nomenclature/discovery/attempts/current"
        self.critical = p.sha256_bytes(b"critical")
        self.census = p.sha256_bytes(b"accepted immutable input universe")
        self.candidate = "build/retired-candidate"
        self.tables = {name: [] for name in ("items", "forms", "chinese-origins", "name-analysis", "dossiers")}
        def row(name, **fields):
            return {**dict.fromkeys(p.NOMENCLATURE_TABLE_SCHEMAS[name], ""), **fields}
        self.tables["items"] = [row("items", item_id="NOM-000001", zh_form="甲", kind="person",
                                         research_status="zh-reviewed", notes="Chinese source condition")]
        self.tables["forms"] = [row("forms", form_id="FORM-000001", item_id="NOM-000001")]
        self.tables["chinese-origins"] = [row("chinese-origins", claim_id="ZHOR-000001",
                                             item_id="NOM-000001", source_id="SRC-TEST", status="supported")]
        self.tables["name-analysis"] = [row("name-analysis", name_analysis_id="NAME-000001",
                                           item_id="NOM-000001", status="reviewed", notes="Chinese name limit")]
        self.source = {**dict.fromkeys(p.RESEARCH_SOURCE_HEADER, ""), "source_id": "SRC-TEST"}
        self.groups = [{"group_id": "M2-SCREEN-TEST", "input_ids": ["TP-001", "item:NOM-000001"],
                        "item_ids": ["NOM-000001"], "mode": "no-additional-external", "required_claim_ids": [],
                        "evidence": [], "local_anchors": [], "destination": None}]
        screening = {"schema_version": 2, "source_critical_sha256": self.critical, "input_locks": [],
                     "tp_source_migration": None, "prior_snapshot": None, "dispositions": self.groups, "notes": "fixture"}
        screening_raw = self.encoded(screening)
        self.screening_hash = p.sha256_bytes(screening_raw)
        self.put(self.package / "inputs" / f"input-dispositions-{self.screening_hash[:12]}.json", screening_raw)
        self.manifest = {"schema_version": 2, "acceptance_profile": p.M2_EXTERNAL_PROFILE,
                         "source_layer": "zh-critical", "source_critical_sha256": self.critical,
                         "inventory_frozen": True, "chinese_research_complete": True,
                         "external_novel_translations": "excluded", "screening_evidence": {
                             "path": "build/retired/input-dispositions.json", "sha256": self.screening_hash}}
        self.put(self.root / "data/nomenclature/manifest.json", self.encoded(self.manifest))
        external = {"input_total": 2, "input_census_sha256": self.census, "screening_sha256": self.screening_hash,
                    "groups": self.groups, "covered_item_ids": {"NOM-000001"}, "prior_snapshot": None}
        projection = p._nomenclature_chinese_projection_sha256(self.critical, self.manifest,
            {row["item_id"]: row for row in self.tables["items"]}, self.tables, {"SRC-TEST": self.source},
            external_screening=external)
        self.context = ExitStack()
        self.addCleanup(self.context.close)
        self.context.enter_context(mock.patch.object(p, "M2_EXTERNAL_TP_COUNT", 1))
        self.snapshot = p.m2_nomenclature_snapshot_document({"acceptance_profile": p.M2_EXTERNAL_PROFILE,
            "external_screening": external, "chinese_projection_sha256": projection, "item_count": 1}, self.critical)
        subject = p.governed_subject_sha256(self.snapshot)
        refs = []
        for name, records in self.tables.items():
            raw = p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS[name], records).encode()
            digest = p.sha256_bytes(raw)
            self.put(self.root / "data/nomenclature" / f"{name}.tsv", raw)
            self.put(self.package / "locked-inputs" / f"{name}-{digest[:12]}.tsv", raw)
            refs.append({"path": f"{self.candidate}/nomenclature/{name}.tsv", "sha256": digest, "bytes": len(raw)})
        raw = p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, [self.source]).encode()
        digest = p.sha256_bytes(raw)
        self.put(self.root / "data/research/sources.tsv", raw)
        self.put(self.package / "locked-inputs" / f"sources-{digest[:12]}.tsv", raw)
        refs.append({"path": f"{self.candidate}/research/sources.tsv", "sha256": digest, "bytes": len(raw)})
        common = {"schema_version": 2, "stage": "M2", "scope_id": "PROJECT", "subject_sha256": subject,
                  "chinese_projection_sha256": projection, "screening_sha256": self.screening_hash,
                  "source_critical_sha256": self.critical, "candidate_root": self.candidate}
        input_ref = self.attachment("PROJECT-input-manifest.json", {**common, "candidate_files": refs})
        output_ref = self.attachment("candidate-output-locks.json", {"files": refs})
        calculation_ref = self.attachment("subject-calculation.json", {"final": {
            "subject": subject, "projection": projection, "pure_snapshot_payload": copy.deepcopy(self.snapshot),
            "input_census_sha256": self.census, "input_count": 2, "item_count": 1, "group_count": 1}})
        self.receipts = chain(100, "M2", "PROJECT")
        for record in self.receipts:
            record["task_id"] = record["task_id"].replace("-", "_")
        for record, name in zip(self.receipts, ("producer.json", "counter-review.json", "adjudication.json"), strict=True):
            record["output_path"] = (self.package / name).relative_to(self.root).as_posix()
        producer = {**common, "task_id": self.receipts[0]["task_id"], "input_manifest": input_ref,
                    "candidate_output_locks": output_ref, "standard_calculation": calculation_ref}
        raw = self.encoded(producer)
        self.put(self.package / "producer.json", raw)
        self.receipts[0].update(input_sha256=input_ref["sha256"], output_sha256=p.sha256_bytes(raw))
        for index, field, link in ((1, "group_reviews", "producer_output_sha256"),
                                   (2, "group_adjudications", "review_output_sha256")):
            raw = self.encoded({**common, "task_id": self.receipts[index]["task_id"], field: [],
                                link: self.receipts[index - 1]["output_sha256"]})
            self.put(self.root / self.receipts[index]["output_path"], raw)
            self.receipts[index].update(input_sha256=self.receipts[index - 1]["output_sha256"],
                                        output_sha256=p.sha256_bytes(raw))
        self.write_registry()
        self.snapshot.update(producer_receipt_id=self.receipts[0]["receipt_id"], review_receipt_id=self.receipts[1]["receipt_id"],
                             adjudication_receipt_id=self.receipts[2]["receipt_id"], dossier_path=self.receipts[0]["output_path"],
                             captured_at="2026-10-18T00:00:01Z")
        self.snapshot_path = self.root / "data/editorial/m2-chinese-nomenclature-snapshot.json"
        self.put(self.snapshot_path, self.encoded(self.snapshot))
        required = ("local_source_structure_policy_accepted", "target_language_confirmed", "intended_use_confirmed",
                    "full_text_alignment_completed", "chinese_nomenclature_research_completed")
        self.decisions = dict.fromkeys(required, True)
        self.put(self.root / "data/editorial/gate.json", self.encoded({"artifact_locks": {}}))
        for name in ("project.json", "source.txt", "patches.json", "data/source/baseline.json"):
            self.put(self.root / name, b"fixture")
        for name, value in {"ROOT": p.Path(self.root), "CONFIG_PATH": p.Path(self.root / "project.json"),
                "TASK_RECEIPTS_PATH": p.Path(self.root / "data/governance/task-receipts.tsv"),
                "M2_NOMENCLATURE_SNAPSHOT_PATH": p.Path(self.snapshot_path),
                "NOMENCLATURE_DIR": p.Path(self.root / "data/nomenclature"),
                "NOMENCLATURE_MANIFEST_PATH": p.Path(self.root / "data/nomenclature/manifest.json"),
                "RESEARCH_SOURCES_PATH": p.Path(self.root / "data/research/sources.tsv"),
                "GATE_PATH": p.Path(self.root / "data/editorial/gate.json")}.items():
            self.context.enter_context(mock.patch.object(p, name, value))
        self.context.enter_context(mock.patch.object(p, "load_config", return_value={"source_path": "source.txt", "patches_path": "patches.json"}))
        self.context.enter_context(mock.patch.object(p, "_current_corpus_for_assembly", return_value=(None, self.critical)))
        self.context.enter_context(mock.patch.object(p, "validate_editorial_decisions", return_value=self.decisions))
        self.context.enter_context(mock.patch.object(p, "validate_gate_artifact_locks", return_value={"verified": self.decisions}))
        self.context.enter_context(mock.patch.object(project_paths, "_load_index", create=True, side_effect=AssertionError("legacy index forbidden")))
        for name in ("validate_nomenclature", "validate_chinese_alignment", "validate_task_receipts"):
            self.context.enter_context(mock.patch.object(p, name, side_effect=AssertionError("full historical validation forbidden")))

    @staticmethod
    def encoded(document):
        return json.dumps(document, ensure_ascii=False, indent=2).encode()

    def put(self, path, raw):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)

    def attachment(self, name, document):
        raw = self.encoded(document)
        self.put(self.package / name, raw)
        return {"path": "build/retired/" + name, "sha256": p.sha256_bytes(raw), "bytes": len(raw)}

    def write_registry(self):
        self.put(self.root / "data/governance/task-receipts.tsv", p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.receipts).encode())

    def run_guard(self):
        return p.require_m2_external_acceptance_for_m3(p.M2_NOMENCLATURE_SNAPSHOT_PATH)

    def change_table(self, name, field, value):
        changed = copy.deepcopy(self.tables[name])
        changed[0][field] = value
        self.put(self.root / "data/nomenclature" / f"{name}.tsv", p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS[name], changed).encode())

    def test_exact_accepted_current_is_narrow_and_read_only(self):
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = self.run_guard()
        self.assertTrue(result["m2_snapshot"]["complete"])
        self.assertEqual(result["validation_scope"], "accepted-current-m2-inheritance")
        self.assertFalse(result["historical_research_revalidated"])
        self.assertNotIn("accepted_m2_dossiers", result)
        self.assertEqual(before, {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()})
        self.assertFalse((self.root / "build").exists())

    def test_changed_subject_excluded_chinese_notes_and_responsibility_reject(self):
        for table, field in (("items", "notes"), ("name-analysis", "notes"),
                             ("name-analysis", "review_receipt_id"), ("chinese-origins", "evidence_receipt_id")):
            with self.subTest(table=table, field=field):
                self.change_table(table, field, "unaccepted change")
                with self.assertRaises(p.PipelineError):
                    self.run_guard()
                self.put(self.root / "data/nomenclature" / f"{table}.tsv", p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS[table], self.tables[table]).encode())

    def test_changed_chinese_member_status_rejects_but_m3_owned_fields_do_not(self):
        self.change_table("items", "research_status", "inventoried")
        with self.assertRaises(p.PipelineError):
            self.run_guard()
        self.change_table("items", "canonical_owner_id", "TERM-000001")
        self.change_table("name-analysis", "pinyin_form", "Jia")
        self.assertTrue(self.run_guard()["valid"])

    def test_source_and_gate_drift_reject(self):
        self.assertTrue(self.run_guard()["valid"])
        with mock.patch.object(p, "_current_corpus_for_assembly", return_value=(None, "F" * 64)):
            with self.assertRaisesRegex(p.PipelineError, "source changed"):
                self.run_guard()
        for decision in ("full_text_alignment_completed", "chinese_nomenclature_research_completed"):
            with self.subTest(decision=decision):
                self.decisions[decision] = False
                try:
                    with self.assertRaisesRegex(p.PipelineError, "gate locks"):
                        self.run_guard()
                finally:
                    self.decisions[decision] = True

    def test_changed_shared_source_metadata_rejects(self):
        changed = {**self.source, "title": "unaccepted title"}
        self.put(self.root / "data/research/sources.tsv", p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, [changed]).encode())
        with self.assertRaisesRegex(p.PipelineError, "source metadata"):
            self.run_guard()

    def test_missing_or_changed_signed_calculation_rejects(self):
        path = self.package / "subject-calculation.json"
        path.write_bytes(b"{}")
        with self.assertRaisesRegex(p.PipelineError, "missing or drifted"):
            self.run_guard()
        path.unlink()
        with self.assertRaisesRegex(p.PipelineError, "missing or drifted"):
            self.run_guard()

    def test_changed_screening_never_uses_old_path_or_latest_substitute(self):
        path = self.package / "inputs" / f"input-dispositions-{self.screening_hash[:12]}.json"
        path.write_bytes(b"{}")
        with self.assertRaises(p.PipelineError):
            self.run_guard()

    def test_same_identity_or_nonaccepted_receipt_chain_rejects(self):
        for change in ("identity", "status"):
            saved = copy.deepcopy(self.receipts)
            if change == "identity":
                self.receipts[1]["task_id"] = self.receipts[0]["task_id"]
            else:
                self.receipts[2]["status"] = "stale"
            self.write_registry()
            with self.subTest(change=change), self.assertRaises(p.PipelineError):
                self.run_guard()
            self.receipts = saved
            self.write_registry()

    def test_unselected_receipt_bytes_are_not_a_new_current_prerequisite(self):
        extra = chain(200, "M2", "OLD-UNSELECTED")
        for row in extra:
            row["task_id"] = row["task_id"].replace("-", "_")
            row["status"] = "superseded"
        self.receipts.extend(extra)
        self.write_registry()
        self.assertTrue(self.run_guard()["valid"])


class DeclaredMilestoneInheritanceTests(unittest.TestCase):
    """Small retained-proof fixture; never generates a corpus or replays M0.

    Capture the current finite proof once. The optional identity audit uses
    its exact historical Git originals in disposable fixtures, not permanent
    copies in the current checkout. Large stdout needs only its first event.
    """
    before = "FD9C9CB137A8590340A192563B64119822061D1B2EB43384938D7B0F5B328E02"
    after = "431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72"

    @classmethod
    def setUpClass(cls):
        original_open, names = project_paths.Path.open, set()
        real_root = Path(p.ROOT)
        def observe(path, *args, **kwargs):
            relative = Path(path).relative_to(real_root).as_posix()
            if not relative.startswith(("data/", "docs/")) or "legacy-path-bindings.json" in relative:
                raise AssertionError("unexpected historical or non-domain read: " + relative)
            names.add(relative)
            return original_open(path, *args, **kwargs)
        with mock.patch.object(project_paths.Path, "open", observe):
            recovery.verify_declared_milestones_inheritance(p, cls.before, cls.after)
        cls.originals = {}
        for name in names:
            with (real_root / name).open("rb") as handle:
                cls.originals[name] = handle.readline() if name.endswith("stdout.jsonl") else handle.read()
        # This is an explicit historical test input, never a runtime fallback
        # or lookup table. The original paths and complete bytes remain in Git.
        revision = "4eaa775bbaabd3e0e2be3fa1816f5569009d1d87"
        environment = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
        environment.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
        for scope, files in (
            ("resume-m2-four-retained-and-m3-list-20261004-i", ("stdout.jsonl", "request.json")),
            ("resume-m2-two-finite-technical-counter-20261004-j", ("stdout.jsonl",)),
        ):
            for filename in files:
                name = f"data/nomenclature/discovery/attempts/{scope}/raw-calls/job-02/{filename}"
                raw = subprocess.run(["git", "--no-replace-objects", "-C", str(real_root),
                    "cat-file", "blob", f"{revision}:{name}"], env=environment,
                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    check=True, timeout=30).stdout
                cls.originals[name] = raw.splitlines(keepends=True)[0] if filename == "stdout.jsonl" else raw
        cls.constant_paths = {name: Path(getattr(p, name)).relative_to(real_root).as_posix()
            for name in ("TASK_RECEIPTS_PATH", "M2_RECOVERY_ROUTE_SUCCESSOR_PATH", "M0_OPERATIONAL_COMPATIBILITY_PATH")}
        # Isolate the original selected three-row chain. Unrelated current
        # registry metadata is exercised once above, not in every negative test.
        successor = json.loads(cls.originals[cls.constant_paths["M2_RECOVERY_ROUTE_SUCCESSOR_PATH"]])
        selected = set(successor["m0_authority"]["receipt_ids"])
        registry_name = cls.constant_paths["TASK_RECEIPTS_PATH"]
        records = csv.DictReader(io.StringIO(cls.originals[registry_name].decode("utf-8")), delimiter="\t")
        cls.originals[registry_name] = p._tsv_rows_text(p.TASK_RECEIPT_HEADER,
            [row for row in records if row["receipt_id"] in selected]).encode("utf-8")

    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="declared-milestones-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        for name, raw in self.originals.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        context = ExitStack()
        self.addCleanup(context.close)
        context.enter_context(mock.patch.object(p, "ROOT", p.Path(self.root)))
        for name, relative in self.constant_paths.items():
            context.enter_context(mock.patch.object(p, name, p.Path(self.root / relative)))
        context.enter_context(mock.patch.object(project_paths, "_load_index", create=True,
                                               side_effect=AssertionError("legacy index forbidden")))
        for name in ("m0_foundation_payload", "build_audit", "validate_task_receipts"):
            context.enter_context(mock.patch.object(p, name, side_effect=AssertionError("full M0 replay forbidden")))

    def check(self, before=None, after=None, *, audit_identity_logs=False):
        return recovery.verify_declared_milestones_inheritance(
            p, before or self.before, after or self.after,
            audit_identity_logs=audit_identity_logs)

    def test_exact_declared_successor_inherits_without_live_foundation(self):
        self.assertIsNone(self.check())  # No invented complete M0 report.
        self.assertFalse((self.root / "build").exists())
        self.assertEqual(self.originals, {name: (self.root / name).read_bytes() for name in self.originals})

    def test_unknown_before_or_after_is_not_a_general_hash_waiver(self):
        for before, after in (("A" * 64, self.after), (self.before, "B" * 64)):
            with self.subTest(before=before), self.assertRaisesRegex(p.PipelineError, "exact accepted successor"):
                self.check(before, after)

    def test_missing_or_tampered_independent_adjudication_rejects(self):
        path = self.root / "data/governance/incidents/legacy-m3-list-20261004.adjudication.md"
        path.write_bytes(b"not the independent original")
        with self.assertRaisesRegex(p.PipelineError, "exact original changed"):
            self.check()
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            self.check()

    def test_missing_host_logs_do_not_reopen_accepted_identity_but_audit_requires_them(self):
        logs = [name for name in self.originals if "/raw-calls/" in name]
        self.assertEqual(3, len(logs))
        for name in logs:
            with self.subTest(path=name):
                path = self.root / name
                path.unlink()
                try:
                    self.assertIsNone(self.check())
                    with self.assertRaises(FileNotFoundError):
                        self.check(audit_identity_logs=True)
                finally:
                    path.write_bytes(self.originals[name])

    def test_explicit_audit_requires_actual_technical_identities(self):
        for name in self.originals:
            if not name.endswith("stdout.jsonl"):
                continue
            with self.subTest(path=name):
                path = self.root / name
                path.write_text(json.dumps({"type": "thread.started", "thread_id": "/root/not-the-task"}), encoding="utf-8")
                try:
                    with self.assertRaisesRegex(p.PipelineError, "actual task identity"):
                        self.check(audit_identity_logs=True)
                finally:
                    path.write_bytes(self.originals[name])

    def test_explicit_audit_still_requires_completed_producer(self):
        name = next(name for name in self.originals if "/raw-calls/" in name and name.endswith("request.json"))
        path = self.root / name
        request = json.loads(path.read_bytes())
        request["status"] = "failed"
        path.write_text(json.dumps(request), encoding="utf-8")
        with self.assertRaisesRegex(p.PipelineError, "producer did not complete"):
            self.check(audit_identity_logs=True)

    def test_tampered_locked_producer_or_counter_cannot_inherit(self):
        area = "data/nomenclature/discovery/attempts/m2-external-project-20261004/original-evidence/"
        for name in (
            area + "four-retained-and-m3-list/original-results/handoff-BC56E5038EEE.md",
            area + "two-finite-technical-counter/original-results/technical-review-C4B035EC0C73.md",
            area + "two-finite-technical-counter/original-results/counter-review-CF7B5A719F56.md",
        ):
            with self.subTest(path=name):
                path = self.root / name
                path.write_bytes(self.originals[name] + b"\nchanged")
                try:
                    with self.assertRaisesRegex(p.PipelineError, "exact original changed"):
                        self.check()
                finally:
                    path.write_bytes(self.originals[name])

    def test_other_live_milestone_changes_do_not_inherit(self):
        path = self.root / "data/editorial/milestones.json"
        original = path.read_bytes()
        for changed in (original + b"\n", original.replace(b'"M4"', b'"M3"', 1)):
            with self.subTest(sha256=p.sha256_bytes(changed)):
                self.assertNotEqual(original, changed)
                path.write_bytes(changed)
                with self.assertRaisesRegex(p.PipelineError, "exact original changed"):
                    self.check()
                with self.assertRaisesRegex(p.PipelineError, "exact accepted successor"):
                    self.check(after=p.sha256_bytes(changed))

    def test_inherited_m0_selected_chain_cannot_change_identity(self):
        successor = json.loads((self.root / self.constant_paths["M2_RECOVERY_ROUTE_SUCCESSOR_PATH"]).read_bytes())
        wanted = successor["m0_authority"]["receipt_ids"]
        registry_path = self.root / self.constant_paths["TASK_RECEIPTS_PATH"]
        records = list(csv.DictReader(io.StringIO(registry_path.read_text(encoding="utf-8")), delimiter="\t"))
        by_id = {row["receipt_id"]: row for row in records}
        by_id[wanted[1]]["task_id"] = by_id[wanted[0]]["task_id"]
        registry_path.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, records), encoding="utf-8")
        with self.assertRaises(p.PipelineError):
            self.check()

    def test_missing_original_transition_diff_cannot_inherit(self):
        path = self.root / ("data/nomenclature/discovery/attempts/m2-external-project-20261004/"
            "original-evidence/four-retained-and-m3-list/code-snapshots/milestones-CF2062D35D46.diff")
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            self.check()


if __name__ == "__main__":
    unittest.main()
