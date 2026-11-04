"""Selected M3 originals may live in explicit Git; literary acceptance does not move."""
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from contextlib import ExitStack
from unittest import mock

from scripts import novel_pipeline as p
from tests.test_m3_successor import chain
from tests.test_m3_git_current_assets import _deny_physical_reads
from tests import test_m3_confirmation_domain_inputs as confirmation_fixture
from tests import test_current_qa_scope as fingerprint_fixture


def git(root, *arguments):
    environment = {key: value for key, value in os.environ.items()
                   if not key.upper().startswith("GIT_")}
    return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}", "-C", str(root), *arguments], env=environment,
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()


def commit(root):
    git(root, "add", ".")
    git(root, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
        "commit", "-qm", "selected original fixture")
    return git(root, "rev-parse", "HEAD")


def judgment_view(root, name, raw, revision):
    from scripts import judgment_references
    target = root / name.replace(".json", ".reading.json")
    target.write_bytes((json.dumps({"kind": judgment_references.KIND,
        "original": {"path": name, "sha256": p.sha256_bytes(raw), "bytes": len(raw)},
        "source_git_commit": revision, "document": json.loads(raw)})).encode('utf-8'))
    return target.relative_to(root).as_posix()


class M3ExactOriginalReaderTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="m3-exact-original-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(mock.patch.object(p, "ROOT", p.Path(self.root)))
        self.batch = "M3-N2N4-FIXTURE"
        self.rows = chain(100, "M3", self.batch)
        self.subject = "B" * 64
        self.documents = [{"schema_version": 1, "stage": "M3", "batch_id": self.batch,
            "subject_sha256": self.subject, "dossier_type": "m3-n2-n4-naming-batch",
            "input_manifest_sha256": "A" * 64, "item_records": [{"item_id": "one",
                "item_subject_sha256": self.subject, "m2_item_subject_sha256": "C" * 64,
                "selected_rendering_id": "rendering", "conditions": "speaker's conjecture, not a whole-book rule"}]},
            {"schema_version": 1, "stage": "M3", "batch_id": self.batch,
                "subject_sha256": self.subject, "dossier_type": "m3-n2-n4-naming-counter-review",
                "producer_receipt_id": self.rows[0]["receipt_id"], "item_reviews": [
                    {"item_id": "one", "item_subject_sha256": self.subject,
                     "recommendation": "accepted", "reason": "Keep the condition and uncertainty."}]},
            {"schema_version": 1, "stage": "M3", "batch_id": self.batch,
                "subject_sha256": self.subject, "dossier_type": "m3-n2-n4-naming-adjudication",
                "producer_receipt_id": self.rows[0]["receipt_id"],
                "review_receipt_id": self.rows[1]["receipt_id"], "disposition": "accepted",
                "item_adjudications": [{"item_id": "one", "item_subject_sha256": self.subject,
                    "disposition": "accepted", "selected_rendering_id": "rendering",
                    "reason": "Adopt the scoped reading, not the wider claim."}]}]
        for index, (row, document) in enumerate(zip(self.rows, self.documents)):
            row["output_path"] = f"data/nomenclature/batches/attempts/fixture.{row['role']}.json"
            if index:
                row["input_sha256"] = self.rows[index - 1]["output_sha256"]
                document["producer_output_sha256" if index == 1 else "review_output_sha256"] = row["input_sha256"]
            raw = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode()
            row["output_sha256"] = p.sha256_bytes(raw)
            target = self.root / row["output_path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        self.receipts = {"by_id": {row["receipt_id"]: row for row in self.rows}}
        git(self.root, "init", "-q")
        git(self.root, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "--allow-empty", "-qm", "without originals")
        self.empty = git(self.root, "rev-parse", "HEAD")
        self.revision = commit(self.root)

    def read(self, index, **kwargs):
        return p._read_m3_json_artifact(self.rows[index]["output_path"],
            receipt=self.rows[index], label="selected M3 fixture", **kwargs)

    def validate(self, **kwargs):
        with mock.patch.object(p, "m3_n2n4_batch_input_manifest_sha256", return_value="A" * 64), \
             mock.patch.object(p, "nomenclature_item_subject_sha256",
                               side_effect=lambda item, stage, **_: self.subject if stage == "M3" else "C" * 64):
            return p.validate_m3_n2n4_batch_artifacts(batch={"batch_id": self.batch, "item_ids": ["one"]},
                item_owners={"one": {"depth": "D"}}, tables={"english-precedents": [],
                    "rendering-candidates": [{"item_id": "one", "status": "approved",
                        "rendering_id": "rendering", "english_form": "a scoped reading"}]},
                research_source_metadata={}, termbase_tables={}, receipts=self.receipts,
                producer_receipt_id=self.rows[0]["receipt_id"], review_receipt_id=self.rows[1]["receipt_id"],
                adjudication_receipt_id=self.rows[2]["receipt_id"], dossier_path=self.rows[0]["output_path"],
                subject_sha256=self.subject, **kwargs)

    def test_all_three_actual_parser_entries_keep_full_dicts_and_results(self):
        before_rows = copy.deepcopy(self.rows)
        expected = self.validate()
        self.assertEqual(expected["errors"], [])
        targets = [self.root / row["output_path"] for row in self.rows]
        for target in targets:
            target.unlink()
        with _deny_physical_reads(targets):
            for index, document in enumerate(self.documents):
                self.assertEqual(self.read(index, m3_evidence_commit_oid=self.revision), (document, []))
            self.assertEqual(self.validate(m3_evidence_commit_oid=self.revision), expected)
        self.assertEqual(self.rows, before_rows)
        self.assertTrue(all(not target.exists() for target in targets))

    def test_missing_unselected_wrong_stage_or_path_never_gets_a_fallback(self):
        selected_path = self.rows[0]["output_path"]
        target = self.root / selected_path
        target.unlink()
        self.assertIsNone(self.read(0)[0])
        for revision in (self.empty, "HEAD", "0" * 40):
            with self.subTest(revision=revision):
                self.assertIsNone(self.read(0, m3_evidence_commit_oid=revision)[0])
        for wrong in ({"stage": "M2"}, {"role": "mechanical"}, {"output_path": "data/another.json"}):
            with self.subTest(wrong=wrong), mock.patch.dict(self.rows[0], wrong), \
                 mock.patch.object(p, "_m3_selected_domain_evidence", side_effect=AssertionError("unselected Git read")):
                self.assertIsNone(p._read_m3_json_artifact(selected_path, receipt=self.rows[0],
                    label="selected M3 fixture", m3_evidence_commit_oid=self.revision)[0])
        # The existing M1/global parser has not acquired a Git source.
        self.assertEqual(p._read_m1_json_artifact(self.rows[0]["output_path"], label="M1 fixture"),
                         (None, ["M1 fixture is missing"]))

    def test_live_drift_and_wrong_signed_hash_are_not_hidden_by_git(self):
        target = self.root / self.rows[0]["output_path"]
        target.write_bytes(b'{"changed":"live literary condition"}')
        self.assertIsNone(self.read(0, m3_evidence_commit_oid=self.revision)[0])
        target.unlink()
        with mock.patch.dict(self.rows[0], {"output_sha256": "F" * 64}):
            self.assertIsNone(self.read(0, m3_evidence_commit_oid=self.revision)[0])

    def test_json_error_contract_is_unchanged_for_the_exact_signed_bytes(self):
        target = self.root / self.rows[0]["output_path"]
        for raw, expected in ((b"\xff", "must be readable UTF-8"), (b"[", "is invalid JSON:"),
                              (b"[]", "root must be an object")):
            with self.subTest(raw=raw), mock.patch.dict(self.rows[0], {"output_sha256": p.sha256_bytes(raw)}):
                target.write_bytes(raw)
                document, errors = self.read(0)
                self.assertIsNone(document)
                self.assertIn(expected, errors[0])

    def test_inherited_m2_manifest_receives_only_explicit_evidence_revision(self):
        for revision in (None, self.revision):
            with self.subTest(revision=revision), \
                 mock.patch.object(p, "_m3_locked_input_manifest", side_effect=p.PipelineError("stop at selected manifest")) as manifest:
                with self.assertRaisesRegex(p.PipelineError, "stop at selected manifest"):
                    p._m3_inherited_m2_input_sha256(producer=self.documents[0], producer_receipt=self.rows[0],
                        review_receipt=self.rows[1], adjudication_receipt=self.rows[2], batch_id=self.batch,
                        item_inputs=[], receipts=self.receipts, snapshot_path=self.root / "unused.json", tables={},
                        research_source_metadata={}, m3_evidence_commit_oid=revision)
                self.assertEqual(manifest.call_args.kwargs, {"m3_evidence_commit_oid": revision})


    def test_receipt_reader_view_only_never_falls_back_for_unselected_output(self):
        registry = self.root / "data/governance/task-receipts.tsv"
        registry.parent.mkdir(parents=True)
        registry.write_bytes((p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.rows)).encode('utf-8'))
        selected = []
        for row in self.rows:
            path = self.root / row["output_path"]
            selected.append(judgment_view(self.root, row["output_path"], path.read_bytes(), self.revision))
            path.unlink()
        with p.m3_evidence_storage(judgment_views=selected):
            reader = p._m3_receipt_evidence_reader(p.Path(registry))
            self.assertIsNotNone(reader)
            for row, document in zip(self.rows, self.documents):
                self.assertEqual(json.loads(reader(row["output_path"])), document)
            with self.assertRaises(p.PipelineError):
                reader("data/nomenclature/not-selected.json")
        # A declaration for two originals does not grant access to the third.
        with p.m3_evidence_storage(judgment_views=selected[:2]):
            reader = p._m3_receipt_evidence_reader(p.Path(registry))
            with self.assertRaises(p.PipelineError):
                reader(self.rows[2]["output_path"])
        self.assertIsNone(p._m3_receipt_evidence_reader(p.Path(registry)))

    def test_view_only_receipt_scope_still_rejects_registry_drift(self):
        registry = self.root / "data/governance/task-receipts.tsv"
        registry.parent.mkdir(parents=True)
        registry.write_bytes((p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.rows)).encode('utf-8'))
        row = self.rows[0]
        path = self.root / row["output_path"]
        selected = judgment_view(self.root, row["output_path"], path.read_bytes(), self.revision)
        path.unlink()
        @p._with_m3_receipt_evidence
        def read_then_drift():
            reader = p._m3_receipt_evidence_reader(p.Path(registry))
            reader(row["output_path"])
            registry.write_bytes(registry.read_bytes() + b"\n")
        with p.m3_evidence_storage(judgment_views=[selected]), \
             self.assertRaisesRegex(p.PipelineError, "drift|changed"):
            read_then_drift()


class M3ExactOriginalConsumerTests(unittest.TestCase):
    def test_fingerprint_selected_counter_and_adjudicator_git_retirement_is_storage_only(self):
        fixture = fingerprint_fixture.CurrentInputFingerprintTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        (fixture.root / ".gitattributes").write_bytes(b"* -text\n")
        git(fixture.root, "init", "-q")
        revision = commit(fixture.root)
        before_without_source = fixture.fingerprint()
        before = p.build_input_fingerprint(fixture.config, m3_evidence_commit_oid=revision)
        selected_rows = fixture.workspace._rows[1:3]
        targets = [fixture.root / row["output_path"] for row in selected_rows]
        for target in targets:
            target.unlink()
        # Unselected historical outputs must not become another Git read set.
        for row in fixture.workspace._rows[3:]:
            (fixture.root / row["output_path"]).unlink()
        with _deny_physical_reads(targets), \
             mock.patch.object(p, "_m3_selected_domain_evidence", wraps=p._m3_selected_domain_evidence) as reader:
            self.assertEqual(p.build_input_fingerprint(fixture.config, m3_evidence_commit_oid=revision), before)
        self.assertEqual({call.args[0]["path"] for call in reader.call_args_list},
                         {row["output_path"] for row in selected_rows})
        self.assertNotEqual(fixture.fingerprint(), before_without_source)
        selected_rows[0]["output_sha256"] = "F" * 64
        fixture.workspace._write_registry()
        with self.assertRaises(p.PipelineError):
            p.build_input_fingerprint(fixture.config, m3_evidence_commit_oid=revision)

    def test_fingerprint_selected_counter_and_adjudicator_view_retirement_is_storage_only(self):
        fixture = fingerprint_fixture.CurrentInputFingerprintTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        selected_rows = fixture.workspace._rows[1:3]
        for row in selected_rows:
            row["output_path"] = row["output_path"].removesuffix(".md") + ".json"
            fixture.write(fixture.root / row["output_path"], {"task_id": row["task_id"],
                "role": row["role"], "judgment": "independent disposition and complete conditions"})
            row["output_sha256"] = p.sha256_bytes((fixture.root / row["output_path"]).read_bytes())
        fixture.workspace._write_registry()
        git(fixture.root, "init", "-q")
        revision = commit(fixture.root)
        selected = [judgment_view(fixture.root, row["output_path"],
            (fixture.root / row["output_path"]).read_bytes(), revision) for row in selected_rows]
        with p.m3_evidence_storage(judgment_views=selected):
            before = fixture.fingerprint()
        targets = [fixture.root / row["output_path"] for row in selected_rows]
        for target in targets:
            target.unlink()
        with p.m3_evidence_storage(judgment_views=selected), _deny_physical_reads(targets):
            self.assertEqual(fixture.fingerprint(), before)
        self.assertNotEqual(fixture.fingerprint(), before)
        selected_rows[1]["output_sha256"] = "F" * 64
        fixture.workspace._write_registry()
        with self.assertRaises(p.PipelineError):
            with p.m3_evidence_storage(judgment_views=selected):
                fixture.fingerprint()

    def test_confirmation_reads_missing_actual_p_but_still_requires_accepted_chain(self):
        fixture = confirmation_fixture.M3ConfirmationDomainInputTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        expected = fixture.read()
        _, revision = fixture.git_original(fixture.relative(fixture.current_path), fixture.current_path.read_bytes())
        with _deny_physical_reads([fixture.current_path]):
            self.assertEqual(fixture.read(m3_evidence_commit_oid=revision), expected)
            fixture.resolved.return_value = {"valid": False}
            with self.assertRaisesRegex(p.PipelineError, "actual accepted M3 P/C/A"):
                fixture.read(m3_evidence_commit_oid=revision)
        self.assertFalse(fixture.current_path.exists())

    def test_fingerprint_reads_missing_current_p_and_its_actual_attachments(self):
        fixture = fingerprint_fixture.CurrentInputFingerprintTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        asset = fixture.current_asset()
        producer = fixture.root / fixture.workspace._rows[0]["output_path"]
        git(fixture.root, "init", "-q")
        revision = commit(fixture.root)
        before = p.build_input_fingerprint(fixture.config, m3_evidence_commit_oid=revision)
        producer.unlink()
        asset.unlink()
        with _deny_physical_reads([producer, asset]):
            self.assertEqual(p.build_input_fingerprint(fixture.config, m3_evidence_commit_oid=revision), before)
        self.assertNotEqual(fixture.fingerprint(), before)
        asset.write_bytes(b"changed current-use conditions")
        with self.assertRaises(p.PipelineError):
            p.build_input_fingerprint(fixture.config, m3_evidence_commit_oid=revision)


    def test_fingerprint_view_only_does_not_skip_missing_current_p(self):
        fixture = fingerprint_fixture.CurrentInputFingerprintTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        asset = fixture.current_asset()
        name = fixture.workspace._rows[0]["output_path"]
        producer = fixture.root / name
        git(fixture.root, "init", "-q")
        revision = commit(fixture.root)
        selected = judgment_view(fixture.root, name, producer.read_bytes(), revision)
        with p.m3_evidence_storage(judgment_views=[selected]):
            before = fixture.fingerprint()
        producer.unlink()
        with p.m3_evidence_storage(judgment_views=[selected]):
            self.assertEqual(fixture.fingerprint(), before)
        asset.write_bytes(b"changed current-use conditions")
        with self.assertRaises(p.PipelineError):
            with p.m3_evidence_storage(judgment_views=[selected]):
                fixture.fingerprint()


if __name__ == "__main__":
    unittest.main()
