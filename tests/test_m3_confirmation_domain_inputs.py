"""Bounded confirmation originals, not a replay or approval of literary work."""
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
from tests.test_m3_git_current_assets import _deny_physical_reads


class M3ConfirmationDomainInputTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="m3-confirmation-domain-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.registry = self.root / "data/governance/task-receipts.tsv"
        self.snapshot = self.root / "data/editorial/m2-chinese-nomenclature-snapshot.json"
        self.stack.enter_context(mock.patch.multiple(p, ROOT=p.Path(self.root),
            TASK_RECEIPTS_PATH=p.Path(self.registry), M2_NOMENCLATURE_SNAPSHOT_PATH=p.Path(self.snapshot)))
        self.batch = "M3-N2N4-FIXTURE"
        self.current_path = self.root / "data/nomenclature/batches/attempts/M3-FIXTURE.current.producer.json"
        self.role = self.current_path.with_name("M3-FIXTURE.current")
        self.prior_path = self.current_path.with_name("M3-FIXTURE.prior.producer.json")
        self.statement_old = "build/old-current/producer.md"
        self.manifest_old = "build/old-current/input-manifest.json"
        self.unsigned_old = "build/old-current/M3-N2N4-FIXTURE.producer.json"
        self.statement = b"The actual producer confirms the exact unchanged judgments.\n"
        snapshot = {"status": "captured", "chinese_projection_sha256": "C" * 64}
        snapshot_raw = self.encode(snapshot)
        self.write(self.snapshot, snapshot_raw)
        self.manifest = {"schema_version": 1, "stage": "M3", "batch_id": self.batch,
            "m2_snapshot_sha256": p.sha256_bytes(snapshot_raw),
            "m2_chinese_projection_sha256": snapshot["chinese_projection_sha256"]}
        self.manifest_raw = self.encode(self.manifest)
        self.write(self.role / "input-manifest.json", self.manifest_raw)
        self.write(self.role / "producer.md", self.statement)
        self.prior = {"stage": "M3", "batch_id": self.batch, "producer_task_id": "/root/prior",
            "item_records": [{"item_id": "NOM-000001", "judgment": "unchanged full conditions"}]}
        prior_raw = self.encode(self.prior)
        self.write(self.prior_path, prior_raw)
        self.historical = self.receipt("RCP-20261025-0001", "/root/prior", self.prior_path, prior_raw)
        self.producer = {"schema_version": 1, "stage": "M3", "batch_id": self.batch,
            "producer_task_id": "/root/current", "context_policy": "full-context", "subject_sha256": "S" * 64,
            "input_manifest_sha256": p.canonical_payload_sha256(self.manifest),
            "input_manifest": {"path": self.manifest_old, "sha256": p.sha256_bytes(self.manifest_raw),
                "bytes": len(self.manifest_raw), "canonical_sha256": p.canonical_payload_sha256(self.manifest)},
            "item_records": copy.deepcopy(self.prior["item_records"]), "attachments": [],
            "current_producer_confirmation": {"confirmed": True, "task_id": "/root/current",
                "producer_task_id": "/root/current", "context_policy": "full-context",
                "statement": {"path": self.statement_old, "sha256": p.sha256_bytes(self.statement),
                    "bytes": len(self.statement)}},
            "final_binding_and_inheritance": {
                "actual_package_predecessor": {"path": self.relative(self.prior_path),
                    "sha256": p.sha256_bytes(prior_raw)},
                "current_M2_snapshot": {"path": self.relative(self.snapshot),
                    "sha256": p.sha256_bytes(snapshot_raw)},
                "current_literary_change_item_ids": [], "inherited_unchanged_item_count": 1}}
        self.save_current()
        self.resolved = self.stack.enter_context(mock.patch.object(p, "resolve_accepted_receipt_scope",
            return_value={"valid": True, "adjudication_receipt_id": "RCP-20261025-0004"}))

    @staticmethod
    def encode(value):
        return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()

    def relative(self, path):
        return Path(path).relative_to(self.root).as_posix()

    @staticmethod
    def write(path, raw):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)

    def receipt(self, receipt_id, author, path, raw):
        return {**dict.fromkeys(p.TASK_RECEIPT_HEADER, ""), "receipt_id": receipt_id,
            "task_id": author, "role": "producer", "stage": "M3", "scope_id": self.batch,
            "status": "completed", "context_policy": "full-context",
            "output_path": self.relative(path), "output_sha256": p.sha256_bytes(raw)}

    def save_current(self):
        raw = self.encode(self.producer)
        self.write(self.current_path, raw)
        self.current = self.receipt("RCP-20261025-0002", "/root/current", self.current_path, raw)
        self.current["input_sha256"] = self.producer["input_manifest_sha256"]
        self.receipts = {"by_id": {row["receipt_id"]: row for row in (self.historical, self.current)}}
        self.receipts["by_id"].update({
            "RCP-20261025-0003": {"review_of_receipt_id": self.current["receipt_id"]},
            "RCP-20261025-0004": {"review_of_receipt_id": "RCP-20261025-0003"}})
        self.write(self.registry, p._tsv_rows_text(p.TASK_RECEIPT_HEADER,
            [self.historical, self.current]).encode())

    def make_unsigned(self):
        unsigned = copy.deepcopy(self.producer)
        unsigned.pop("current_producer_confirmation")
        raw = self.encode(unsigned)
        confirmation = self.producer["current_producer_confirmation"]
        confirmation.pop("statement")
        confirmation.update(exact_unsigned_input_path=self.unsigned_old,
            exact_unsigned_input_sha256=p.sha256_bytes(raw))
        self.write(self.role / Path(self.unsigned_old).name, raw)
        self.save_current()
        return raw

    def read(self, **kwargs):
        return p._m3_locked_package_predecessor_context(self.producer, self.current,
            self.receipts, p.Path(self.registry), frozenset(), **kwargs)

    def git_original(self, logical, raw):
        environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        def git(*arguments):
            return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}", "-C", str(self.root), *arguments], env=environment,
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
        git("init", "-q")
        git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "--allow-empty", "-qm", "no original yet")
        empty = git("rev-parse", "HEAD").decode().strip()
        path = self.root / logical
        self.write(path, raw)
        git("add", logical)
        git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "-qm", "exact original")
        revision = git("rev-parse", "HEAD").decode().strip()
        path.unlink()
        return empty, revision

    def test_statement_and_canonical_manifest_use_exact_role_originals(self):
        original = copy.deepcopy(self.producer)
        old = [self.root / self.statement_old, self.root / self.manifest_old]
        for path in old:
            self.write(path, b"unrelated old working copy")
        with _deny_physical_reads(old) as attempts:
            result = self.read()
        self.assertEqual(attempts, [])
        self.assertEqual(result["author"], "/root/prior")
        self.assertEqual(result["changed_item_ids"], set())
        self.assertEqual(self.producer, original)

    def test_unsigned_domain_original_preserves_complete_payload_comparison(self):
        self.make_unsigned()
        with _deny_physical_reads([self.root / self.unsigned_old]):
            self.assertEqual(self.read()["records"]["NOM-000001"]["judgment"], "unchanged full conditions")
        self.producer["item_records"][0]["judgment"] = "changed literary meaning"
        self.save_current()
        with self.assertRaisesRegex(p.PipelineError, "differs from its exact confirmed unsigned payload"):
            self.read()

    def test_unsigned_missing_domain_requires_explicit_exact_git_revision(self):
        raw = self.make_unsigned()
        empty, revision = self.git_original(self.unsigned_old, raw)
        (self.role / Path(self.unsigned_old).name).unlink()
        with self.assertRaises(p.PipelineError):
            self.read()
        for wrong in (empty, "HEAD", "0" * 40):
            with self.subTest(wrong=wrong), self.assertRaises(p.PipelineError):
                self.read(m3_evidence_commit_oid=wrong)
        with _deny_physical_reads([self.root / self.unsigned_old]):
            self.assertEqual(self.read(m3_evidence_commit_oid=revision)["author"], "/root/prior")
        self.assertFalse((self.root / self.unsigned_old).exists())

    def test_live_unsigned_drift_is_not_hidden_by_valid_git(self):
        raw = self.make_unsigned()
        _, revision = self.git_original(self.unsigned_old, raw)
        (self.role / Path(self.unsigned_old).name).write_bytes(b"changed live original")
        with self.assertRaises(p.PipelineError):
            self.read(m3_evidence_commit_oid=revision)

    def test_statement_hash_and_signed_size_are_both_checked(self):
        reference = self.producer["current_producer_confirmation"]["statement"]
        for change in ({"sha256": "A" * 64}, {"bytes": len(self.statement) + 1}):
            with self.subTest(change=change), mock.patch.dict(reference, change), self.assertRaises(p.PipelineError):
                self.read()

    def test_old_build_statement_is_not_an_implicit_domain_fallback(self):
        self.write(self.root / self.statement_old, self.statement)
        (self.role / "producer.md").unlink()
        with _deny_physical_reads([self.root / self.statement_old]), self.assertRaises(p.PipelineError):
            self.read()

    def test_confirmation_identity_fails_before_reading_any_original(self):
        self.producer["current_producer_confirmation"]["task_id"] = "/root/not_current"
        with mock.patch.object(p, "_m3_selected_domain_evidence") as reader, \
             self.assertRaisesRegex(p.PipelineError, "identity/context"):
            self.read()
        reader.assert_not_called()

    def test_statement_still_requires_actual_p_bytes_and_accepted_chain(self):
        original = copy.deepcopy(self.producer)
        self.producer["item_records"][0]["judgment"] = "unfrozen in-memory change"
        with self.assertRaisesRegex(p.PipelineError, "actual receipt bytes"):
            self.read()
        self.producer = original
        self.resolved.return_value = {"valid": False}
        with self.assertRaisesRegex(p.PipelineError, "actual accepted M3 P/C/A"):
            self.read()

    def test_canonical_manifest_uses_explicit_git_only_when_domain_absent(self):
        _, revision = self.git_original(self.manifest_old, self.manifest_raw)
        (self.role / "input-manifest.json").unlink()
        with self.assertRaises(p.PipelineError):
            self.read()
        self.assertEqual(self.read(m3_evidence_commit_oid=revision)["author"], "/root/prior")
        (self.role / "input-manifest.json").write_bytes(b"wrong live manifest")
        with self.assertRaises(p.PipelineError):
            self.read(m3_evidence_commit_oid=revision)

    def test_canonical_manifest_retains_semantic_identity_and_byte_lock(self):
        reference = self.producer["input_manifest"]
        for change in ({"canonical_sha256": "D" * 64}, {"bytes": len(self.manifest_raw) + 1},
                       {"sha256": "E" * 64}):
            with self.subTest(change=change), mock.patch.dict(reference, change), self.assertRaises(p.PipelineError):
                p._m3_locked_input_manifest(self.producer, self.current, self.batch)


if __name__ == "__main__":
    unittest.main()
