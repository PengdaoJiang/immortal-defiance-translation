"""Consumer selection does not broaden acceptance or require unrelated history."""
from collections import Counter
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from tests.receipt_helpers import ReceiptWorkspace


class DocumentReceiptScopeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        patcher = mock.patch.object(p, "ROOT", p.Path(self.root))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.work = ReceiptWorkspace(p, self.root)
        self.chain = self.work.add_accepted_chain(
            stage="M4", scope_id="PROJECT-M4-PILOT", subject_sha256="A" * 64, label="current")
        self.other = self.work.add_accepted_chain(
            stage="M3", scope_id="OLD", subject_sha256="B" * 64, label="unrelated")

    def read(self, document):
        return p._validate_document_receipts(document, self.work.registry_path)

    def test_nested_sample_selects_complete_chain_not_mentions_in_prose(self):
        reads = Counter()
        original = Path.read_bytes
        def counted(path):
            reads[path] += 1
            return original(path)
        with mock.patch.object(Path, "read_bytes", counted):
            result = self.read({"samples": [{"adjudication_receipt_id": self.chain.adjudication_receipt_id}],
                                "notes": self.other.adjudication_receipt_id})
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(len(result["validated_output_receipt_ids"]), 3)
        self.assertEqual(sum(reads.values()), 4)  # one registry, three actual outputs

    def test_old_missing_output_does_not_block_current_or_imply_old_acceptance(self):
        (self.root / self.other.dossier_path).unlink()
        result = self.read(self.chain.artifact_fields())
        self.assertTrue(result["valid"], result["errors"])
        errors = p.validate_receipt_chain(result, **self.other.artifact_fields(),
            stage="M3", scope_id="OLD", subject_sha256="B" * 64)
        self.assertIn("not validated", "\n".join(errors))
        self.assertFalse(p.validate_task_receipts(self.work.registry_path)["valid"])

    def test_selected_output_tampering_and_missing_ancestor_still_reject(self):
        path = self.root / self.chain.dossier_path
        path.write_bytes(b"different")
        self.assertFalse(self.read(self.chain.artifact_fields())["valid"])
        path.unlink()
        self.assertFalse(self.read({"adjudication_receipt_id": self.chain.adjudication_receipt_id})["valid"])

    def test_registry_only_validates_structure_without_claiming_output_coverage(self):
        (self.root / self.chain.dossier_path).unlink()
        result = self.read({})
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["validated_output_receipt_ids"], [])
        self.work._rows[-1]["task_id"] = "invented-person"
        self.work._write_registry()
        self.assertFalse(self.read({})["valid"])

    def test_malformed_consumer_reference_is_reported_without_full_retry(self):
        result = self.read({"producer_receipt_id": "not-a-receipt"})
        self.assertFalse(result["valid"])
        self.assertIn("invalid receipt references", "\n".join(result["errors"]))
        self.assertEqual(result["validated_output_receipt_ids"], [])

    def test_real_control_consumer_uses_only_its_declared_chain(self):
        # Not-started is deliberately not accepted; this checks the actual
        # consumer's dependency choice, not a fabricated approved M4 fixture.
        doc = {"schema_version": 1, "status": "not-started", "notes": "",
               "updated_at": None, "producer_receipt_id": None,
               "review_receipt_id": None, "adjudication_receipt_id": None,
               "dossier_path": None, **{key: None for key in (
                   "pilot_approval_sha256", "nomenclature_manifest_sha256",
                   "termbase_manifest_sha256", "style_guide_sha256", "taste_profile_sha256")}}
        with mock.patch.object(p, "load_json", return_value=doc), mock.patch.object(
            p, "_validate_document_receipts", wraps=p._validate_document_receipts
        ) as selected, mock.patch.object(p, "validate_task_receipts", side_effect=AssertionError("full history")):
            result = p.validate_style_freeze(entry_authorized=False, pilot_report={"complete": False},
                                             receipt_path=self.work.registry_path)
        selected.assert_called_once_with(doc, self.work.registry_path)
        self.assertFalse(result["complete"])


if __name__ == "__main__":
    unittest.main()
