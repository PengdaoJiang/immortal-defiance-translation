"""Source IDs are mechanical; locked source scope and old registry stay exact."""
import copy
import csv
import io
import tempfile
from pathlib import Path
import unittest

from scripts import editorial_delta as delta
from scripts.novel_pipeline import RESEARCH_SOURCE_HEADER


class EditorialSourceProjectionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.name = "data/research/sources.tsv"
        self.proposal_path = "build/review/source-proposals.jsonl"
        self.old = {key: "historic " + key for key in RESEARCH_SOURCE_HEADER}
        self.old["source_id"] = "SRC-HISTORIC"
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, delimiter="\t", lineterminator="\r\n")
        writer.writerow(RESEARCH_SOURCE_HEADER)
        writer.writerow([self.old[key] for key in RESEARCH_SOURCE_HEADER])
        self.registry = stream.getvalue().encode()
        self.row = {key: "complete " + key for key in RESEARCH_SOURCE_HEADER}
        self.row.update(source_id="PENDING:ROOT", accessed_at="2026-10-18",
                        allowed_use="Root only; neither fictional identity nor whole title attested.",
                        notes="Full original limits; no new reading claimed.")
        self.raw = delta._encoded(self.row) + b"\n"
        self.ref = {"path": self.proposal_path, "sha256": delta._sha(self.raw)}
        self.put(self.name, self.registry)
        self.put(self.proposal_path, self.raw)
        self.current = delta.PinnedEditorialView(self.root, [
            {"path": self.name, "storage_path": self.name, "sha256": delta._sha(self.registry)}])
        self.evidence = delta.PinnedEditorialView(self.root, [
            {**self.ref, "storage_path": self.proposal_path}])
        self.payload = {"source_payloads": [{"payload": [self.row], "origin": {**self.ref, "pointer": ""}}]}
        self.chain = {"effective_producer_outputs": [self.ref], "evidence_view": self.evidence}

    def put(self, name, raw):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)

    def project(self, **kwargs):
        return delta.project_reviewed_source_proposals(self.current, self.payload, self.chain, **kwargs)

    def test_preserves_old_bytes_and_complete_proposal_with_new_identity(self):
        result = self.project()
        self.assertTrue(result["files"][self.name].startswith(self.registry))
        allocation = result["allocations"]["PENDING:ROOT"]
        self.assertRegex(allocation["source_id"], r"^SRC-REV-[0-9A-F]{24}$")
        self.assertEqual(allocation["reviewed_source"], self.row)
        self.assertEqual(allocation["origin"], {**self.ref, "line_1_based": 1})
        rows = list(csv.DictReader(io.StringIO(result["files"][self.name].decode()), delimiter="\t"))
        self.assertEqual(rows, [self.old, {**self.row, "source_id": allocation["source_id"]}])
        self.assertEqual((self.root / self.name).read_bytes(), self.registry)
        self.assertEqual((self.root / self.proposal_path).read_bytes(), self.raw)

    def test_same_exact_replay_does_not_duplicate_or_rewrite_source(self):
        first = self.project()
        second = self.project(current_files=first["files"])
        self.assertEqual(second, first)

    def test_source_identity_conflict_rejects_without_changing_input(self):
        first = self.project()
        altered = first["files"][self.name].replace(b"Root only", b"Wrong claim")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "conflicts"):
            self.project(current_files={self.name: altered})

    def test_extracted_payload_cannot_change_literary_limits(self):
        self.payload = copy.deepcopy(self.payload)
        self.payload["source_payloads"][0]["payload"][0]["allowed_use"] = "Unbounded"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "complete locked"):
            self.project()

    def test_missing_source_columns_are_not_invented(self):
        self.row.pop("notes")
        self.raw = delta._encoded(self.row) + b"\n"
        self.put(self.proposal_path, self.raw)
        self.ref["sha256"] = delta._sha(self.raw)
        self.chain["evidence_view"] = delta.PinnedEditorialView(self.root, [
            {**self.ref, "storage_path": self.proposal_path}])
        self.payload["source_payloads"][0]["origin"]["sha256"] = self.ref["sha256"]
        with self.assertRaisesRegex(delta.EditorialDeltaError, "complete literary columns"):
            self.project()

    def test_unlocked_or_drifted_source_rejects(self):
        self.chain["effective_producer_outputs"] = []
        with self.assertRaisesRegex(delta.EditorialDeltaError, "locked producer"):
            self.project()
        self.chain["effective_producer_outputs"] = [self.ref]
        self.put(self.proposal_path, b"changed")
        with self.assertRaises(delta.EditorialDeltaError):
            self.project()

    def test_no_proposals_leaves_files_untouched(self):
        self.payload = {"source_payloads": []}
        result = self.project(current_files={"data/existing.txt": b"untouched"})
        self.assertEqual(result, {"files": {"data/existing.txt": b"untouched"}, "allocations": {}})


if __name__ == "__main__":
    unittest.main()
