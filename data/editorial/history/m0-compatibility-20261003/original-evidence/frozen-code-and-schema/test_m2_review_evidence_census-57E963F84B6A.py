"""Coverage tests for a read-only evidence index, not acceptance tests."""
import unittest
from scripts.m2_review_evidence_census import census


class ReviewEvidenceCensusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.summary = census()

    def test_identities_unique_within_family(self):
        keys = [(row["family"], row["identity"]) for row in self.rows]
        self.assertEqual(len(keys), len(set(keys)))

    def test_no_literary_acceptance_is_generated(self):
        self.assertFalse(self.summary["literary_acceptance"])
        self.assertTrue(all(row["literary_disposition"] == "not-determined-by-this-program" for row in self.rows))

    def test_n0_union_has_no_double_counting(self):
        repair = {r["identity"] for r in self.rows if r["family"] == "N0"}
        outside = {r["identity"] for r in self.rows if r["family"] == "N0-outside-repair-ledger"}
        self.assertFalse(repair & outside)
        # This is the recorded source topology, not a batch-size quota.
        self.assertEqual(len(repair | outside), 2093)

    def test_review_binding_uses_package_not_different_ledger_projection(self):
        for row in self.rows:
            if row["family"] in {"N0", "N1"}:
                self.assertEqual(row["refreshed_record_binding_target"], "current-package-record")
                self.assertTrue(row["refreshed_record_binding_matches"])

    def test_prior_claim_is_bound_to_its_original_path(self):
        for row in self.rows:
            previous = row.get("earlier_record")
            if previous:
                self.assertNotEqual(previous["path"], row["current_package"])
                self.assertIn(previous["path"], self.summary["input_locks"])
                self.assertEqual(previous["exact_payload_continuity"], not previous["changed_payload_fields"])
                if "counter" in previous:
                    self.assertIn(previous["counter"]["path"], self.summary["input_locks"])


if __name__ == "__main__":
    unittest.main()
