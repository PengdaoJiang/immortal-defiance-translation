"""Exact physical-use continuation and explicit legacy destination expansion."""
import copy
import tempfile
from pathlib import Path
import unittest

from scripts import editorial_delta as d


class EditorialUseRebaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.asset, self.mirror = "data/current.jsonl", "data/mirror.jsonl"
        self.first = {"raw_source": {"raw_record_sha256": "A" * 64},
                      "association": {"source_key_sha256": "B" * 64},
                      "current_projection": {"name": "before", "voice": "reported"}}
        self.other = {"raw_source": {"raw_record_sha256": "C" * 64},
                      "association": {"source_key_sha256": "D" * 64},
                      "current_projection": {"name": "other"}}
        self.raw = d._encoded(self.first) + b"\n" + d._encoded(self.other) + b"\n"
        self.input_locks = [{"path": path, "sha256": d._sha(self.raw)} for path in (self.asset, self.mirror)]
        self.original = self.view("original", {self.asset: self.raw, self.mirror: self.raw})
        self.current = self.view("current", {self.asset: self.raw, self.mirror: self.raw})
        self.row = {"item_id": "NOM-1", "current_asset": self.asset, "current_line_1_based": 1,
                    "raw_record_sha256": "A" * 64, "source_key_sha256": "B" * 64,
                    "operations": [{"op": "replace", "pointer": "/current_projection/name",
                                    "before": "before", "after": "after"}]}

    def view(self, prefix, files):
        refs = []
        for logical, raw in files.items():
            storage = f"build/{prefix}/{logical}"
            path = self.root / storage
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            refs.append({"path": logical, "storage_path": storage, "sha256": d._sha(raw)})
        return d.PinnedEditorialView(self.root, refs)

    def normalize(self, rows):
        return d.normalize_reviewed_use_rows(
            {"producer_input_files": self.input_locks},
            {"item_bindings": [{"item_id": "NOM-1", "item_record": {
                "actual_uses": {"current_use_asset": self.asset}}}]}, rows)

    def rebase(self, rows, current=None):
        return d.rebase_legacy_current_use_rows(self.original, current or self.current, rows, self.input_locks)

    def test_other_record_may_change_without_resigning_current_target(self):
        changed = copy.deepcopy(self.other)
        changed["current_projection"]["name"] = "already changed by other package"
        raw = d._encoded(self.first) + b"\n" + d._encoded(changed) + b"\n"
        current = self.view("changed", {self.asset: raw})
        result = self.rebase([self.row], current)
        self.assertEqual(result["rows"][0]["current_asset_sha256"], d._sha(raw))
        self.assertEqual(self.row["operations"][0]["before"], "before")

    def test_changed_target_condition_is_a_real_conflict(self):
        changed = copy.deepcopy(self.first)
        changed["current_projection"]["voice"] = "narrator"
        current = self.view("conflict", {self.asset: d._encoded(changed) + b"\n"})
        with self.assertRaisesRegex(d.EditorialDeltaError, "record changed"):
            self.rebase([self.row], current)

    def test_raw_provenance_hash_is_not_the_physical_record_hash(self):
        self.assertNotEqual(self.row["raw_record_sha256"], d._sha(d._encoded(self.first)))
        self.assertEqual(len(self.rebase([self.row])["rows"]), 1)
        wrong = {**self.row, "raw_record_sha256": d._sha(d._encoded(self.first))}
        with self.assertRaisesRegex(d.EditorialDeltaError, "raw source identity"):
            self.rebase([wrong])

    def test_association_before_and_provenance_cannot_be_changed(self):
        for row in ({**self.row, "source_key_sha256": "C" * 64},
                    {**self.row, "operations": [{**self.row["operations"][0], "before": "wrong"}]},
                    {**self.row, "operations": [{"op": "replace", "pointer": "/raw_source/raw_record_sha256",
                                                "before": "A" * 64, "after": "C" * 64}]}):
            with self.subTest(row=row), self.assertRaises(d.EditorialDeltaError):
                self.rebase([row])

    def test_omitted_asset_uses_exact_item_and_reviewed_lock_only(self):
        row = {key: value for key, value in self.row.items() if key != "current_asset"}
        self.assertEqual(self.normalize([row])["rows"][0]["current_asset"], self.asset)
        with self.assertRaisesRegex(d.EditorialDeltaError, "unambiguous"):
            self.normalize([{**row, "item_id": "UNKNOWN"}])

    def test_destinations_and_mirrors_preserve_one_original_occurrence(self):
        mirror = {"current_asset": self.mirror, "current_line_1_based": 1,
                  "operation": "same exact current operations once at this second physical carrier; not a new occurrence"}
        packet = {**self.row, "cross_asset_mirrors": [mirror]}
        normalized = self.normalize([packet])
        self.assertEqual(normalized["original_rows"], 1)
        self.assertEqual(len(normalized["rows"]), 2)
        self.assertEqual(len(self.rebase(normalized["rows"])["rows"]), 2)
        destination_packet = {"raw_record_sha256": "A" * 64, "source_key_sha256": "B" * 64,
                              "destinations": [{key: row[key] for key in ("current_asset", "current_line_1_based", "operations")}
                                               for row in normalized["rows"]]}
        self.assertEqual(len(self.normalize([destination_packet])["rows"]), 2)

    def test_old_add_spelling_is_not_a_new_literary_operation(self):
        packet = {**self.row, "operations": [{"op": "add", "pointer": "/current_projection/condition",
                                              "before_absent": True, "after": "keep uncertainty"}]}
        normalized = self.normalize([packet])["rows"]
        self.assertEqual(normalized[0]["operations"][0]["before"], None)
        self.assertEqual(len(self.rebase(normalized)["rows"]), 1)
        self.assertIn("before_absent", packet["operations"][0])

    def test_explicit_unchanged_disposition_is_verified_not_made_into_an_edit(self):
        packet = {**self.row, "operations": [], "disposition": "Ordinary verb, excluded from naming."}
        rows = self.normalize([packet])["rows"]
        self.assertEqual(self.rebase(rows)["rows"][0]["operations"], [])
        self.assertEqual(rows[0]["disposition"], packet["disposition"])
        with self.assertRaisesRegex(d.EditorialDeltaError, "no operations"):
            self.normalize([{**self.row, "operations": []}])
        with self.assertRaisesRegex(d.EditorialDeltaError, "raw source identity"):
            self.rebase([{**rows[0], "raw_record_sha256": "C" * 64}])

    def test_candidate_preparation_uses_rebased_exact_packet(self):
        rows = self.rebase(self.normalize([self.row])["rows"])["rows"]
        packet = self.root / "build/use.jsonl"
        packet.write_bytes(b"".join(d._encoded(row) + b"\n" for row in rows))
        output = self.root / "build/candidate"
        result = d.prepare_editorial_delta(self.root, [], [packet], output, current_view=self.current)
        self.assertEqual(result["unique_operations"], 1)
        candidate = (output / result["targets"][0]["candidate"]).read_bytes().splitlines()
        self.assertEqual(d._json(candidate[0])["current_projection"], {"name": "after", "voice": "reported"})
        self.assertEqual(candidate[1], d._encoded(self.other))


if __name__ == "__main__":
    unittest.main()
