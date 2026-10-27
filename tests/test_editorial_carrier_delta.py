"""Exact current-carrier line mechanics, without source-provenance substitutes."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts import editorial_delta as delta


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


class EditorialCarrierDeltaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / "build").mkdir()
        self.asset = "data/carriers.jsonl"
        self.document = {"item_id": "NOM-ISOLATED", "raw_source": {"raw_record_sha256": "A" * 64},
                         "conditions": ["only the speaker asserts this"], "voice": "character"}
        self.keep = b' { "unrelated": true } \r\n'
        self.line = b" " + json.dumps(self.document).encode() + b" "
        self.raw = self.keep + self.line + b"\r\n"
        self.put(self.asset, self.raw)
        self.row = {"item_id": "NOM-ISOLATED", "asset": self.asset, "asset_sha256": sha(self.raw),
                    "line_1_based": 2, "raw_line_sha256": sha(self.line),
                    "pointer": "/current_cultural_transfer_successor", "before": None,
                    "before_is_absent": True,
                    "after": {"selected_english_main": "Synthetic Name", "voice": "character",
                              "conditions": ["only in direct address"], "reason": "Full synthetic reason."}}

    def put(self, name, raw):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return path

    def prepare(self, rows, *, output="out", **kwargs):
        packet = self.put("build/current-carrier-deltas.jsonl",
                          b"".join(json.dumps(row).encode() + b"\n" for row in rows))
        return delta.prepare_editorial_delta(self.root, [], [], self.root / "build" / output,
                                            carrier_delta_paths=[packet], **kwargs)

    def assert_unpublished(self):
        self.assertFalse((self.root / "build/out").exists())
        self.assertFalse(list((self.root / "build").glob(".editorial-delta-*")))
        self.assertFalse(list((self.root / "build").glob("*.editorial-delta.lock")))

    def test_true_line_sha_not_raw_source_hash_controls_absent_add_and_preserves_full_record(self):
        self.assertNotEqual(self.row["raw_line_sha256"], self.document["raw_source"]["raw_record_sha256"])
        report = self.prepare([self.row])
        result = (self.root / "build/out/candidate" / self.asset).read_bytes()
        self.assertTrue(result.startswith(self.keep))
        self.assertTrue(result.endswith(b"\r\n"))
        self.assertEqual(json.loads(result.splitlines()[1]),
                         {**self.document, "current_cultural_transfer_successor": self.row["after"]})
        self.assertEqual((self.root / self.asset).read_bytes(), self.raw)
        self.assertEqual(report["targets"][0]["before_sha256"], sha(self.raw))
        self.assertIn("current-carrier JSONL exact-pointer operations", report["scope"]["prepared"])
        self.assertIn("carrier string edits", report["scope"]["unsupported"])
        self.assertFalse(report["formal_acceptance"])
        self.assertFalse(report["publishable"])

    def test_fourteen_real_shape_additions_across_five_isolated_assets(self):
        rows, originals, documents = [], {}, {}
        # Same 2/5/3/1/3 grouping and absent-object pointer as the frozen packet;
        # all contents here are synthetic and are never an acceptance fixture.
        for asset_index, count in enumerate((2, 5, 3, 1, 3)):
            name = f"data/isolated-{asset_index}/exact-P-scope-handoffs.jsonl"
            records = [{**copy.deepcopy(self.document), "item_id": f"NOM-{asset_index}-{i}"}
                       for i in range(count)]
            lines = [json.dumps(record).encode() for record in records]
            raw = self.keep + b"\n".join(lines) + b"\n"
            self.put(name, raw)
            originals[name], documents[name] = raw, records
            for index, line in enumerate(lines, 2):
                rows.append({**copy.deepcopy(self.row), "item_id": records[index - 2]["item_id"],
                             "asset": name, "asset_sha256": sha(raw),
                             "line_1_based": index, "raw_line_sha256": sha(line)})
        report = self.prepare(rows)
        self.assertEqual(report["unique_operations"], 14)
        self.assertEqual(len(report["targets"]), 5)
        for name, raw in originals.items():
            actual = (self.root / "build/out/candidate" / name).read_bytes()
            self.assertTrue(actual.startswith(self.keep))
            self.assertEqual([json.loads(line) for line in actual.splitlines()[1:]], [
                {**record, "current_cultural_transfer_successor": self.row["after"]}
                for record in documents[name]])
            self.assertEqual((self.root / name).read_bytes(), raw)

    def test_missing_or_invalid_embedded_hash_cannot_be_replaced_by_external_lock(self):
        for field in ("asset_sha256", "raw_line_sha256"):
            for value in ("missing", None, "bad", "0" * 64):
                row = copy.deepcopy(self.row)
                if value == "missing":
                    del row[field]
                else:
                    row[field] = value
                with self.subTest(field=field, value=value), self.assertRaises(delta.EditorialDeltaError):
                    self.prepare([row], baseline_hashes={self.asset: sha(self.raw)})
                self.assert_unpublished()

    def test_line_lock_detects_drift_even_when_whole_asset_lock_is_current(self):
        changed = self.raw.replace(b'"character"', b'"narrator"')
        self.put(self.asset, changed)
        row = {**self.row, "asset_sha256": sha(changed)}
        with self.assertRaisesRegex(delta.EditorialDeltaError, "raw_line_sha256 mismatch"):
            self.prepare([row])
        self.assert_unpublished()
        for line in (0, 3, True):
            with self.subTest(line=line), self.assertRaisesRegex(delta.EditorialDeltaError, "outside the baseline"):
                self.prepare([{**row, "line_1_based": line}])
            self.assert_unpublished()

    def test_absence_before_and_conflicting_operations_are_checked_on_one_baseline(self):
        cases = [
            [{**self.row, "pointer": "/voice"}],
            [{**self.row, "before_is_absent": False}],
            [{**self.row, "before": "not absent"}],
            [self.row, {**self.row, "after": {"different": True}}],
            [self.row, {**self.row, "pointer": "/conditions", "before_is_absent": False,
                       "before": ["only the speaker asserts this"], "after": []},
             {**self.row, "pointer": "/conditions/0", "before_is_absent": False,
              "before": "only the speaker asserts this", "after": "other"}],
        ]
        for rows in cases:
            with self.subTest(rows=len(rows)), self.assertRaises(delta.EditorialDeltaError):
                self.prepare(rows)
            self.assert_unpublished()
        report = self.prepare([self.row, copy.deepcopy(self.row)])
        self.assertEqual(report["duplicates_removed"], 1)
        self.assertEqual(report["unique_operations"], 1)

    def test_carrier_uses_explicit_current_view_for_a_second_increment(self):
        first = self.prepare([self.row], output="first")
        target = first["targets"][0]
        storage = "build/first/" + target["candidate"]
        view = delta.PinnedEditorialView(self.root, [{"path": self.asset, "storage_path": storage,
                                                     "sha256": target["after_sha256"]}])
        current = view.read_bytes(self.asset)
        row = {**self.row, "asset_sha256": sha(current), "raw_line_sha256": sha(current.splitlines()[1]),
               "before_is_absent": False, "before": self.row["after"],
               "after": {**self.row["after"], "conditions": ["changed exact condition"]}}
        report = self.prepare([row], current_view=view)
        self.assertEqual(report["targets"][0]["before_sha256"], target["after_sha256"])
        self.assertEqual(json.loads((self.root / "build/out/candidate" / self.asset).read_bytes().splitlines()[1])[
            "current_cultural_transfer_successor"], row["after"])
        self.assertEqual((self.root / self.asset).read_bytes(), self.raw)

    def test_missing_view_binding_does_not_fall_back_to_formal_asset(self):
        self.put("build/unrelated.json", b"{}")
        view = delta.PinnedEditorialView(self.root, [{"path": "data/unrelated.json",
            "storage_path": "build/unrelated.json", "sha256": sha(b"{}")}])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            self.prepare([self.row], current_view=view)
        self.assert_unpublished()

    def test_provenance_changes_unknown_extensions_and_duplicate_keys_are_rejected(self):
        cases = [
            {**self.row, "pointer": "/raw_source", "before_is_absent": False,
             "before": self.document["raw_source"], "after": {}},
            {**self.row, "pointer": "/raw_source/new"},
            {**self.row, "cross_asset_mirrors": [{"asset": "data/other.jsonl"}]},
            {**self.row, "new_local_rendering_records": [{"name": "not assigned"}]},
            {**self.row, "future_extension": {}},
            {**self.row, "item_id": ""},
        ]
        for row in cases:
            with self.subTest(pointer=row["pointer"]), self.assertRaises(delta.EditorialDeltaError):
                self.prepare([row])
            self.assert_unpublished()
        raw = json.dumps(self.row).encode()
        packet = self.put("build/duplicate.jsonl", b'{"asset":"data/other.jsonl",' + raw[1:])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate JSON key"):
            delta.prepare_editorial_delta(self.root, [], [], self.root / "build/out", carrier_delta_paths=[packet])
        self.assert_unpublished()


if __name__ == "__main__":
    unittest.main()
