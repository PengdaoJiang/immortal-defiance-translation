"""Isolated exact-carrier adaptation checks; no literary acceptance is mocked."""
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


class EditorialCarrierNormalizationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="carrier-normalization-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.asset = "data/carriers.jsonl"
        self.full = "data/full.json"
        self.record = {
            "item_id": "NOM-ISOLATED", "association": {"source_key_sha256": "A" * 64},
            "raw_source": {"raw_record_sha256": "B" * 64, "original": "immutable"},
            "current_projection": {"name": "old", "conditions": ["speaker only", "exception retained"]},
            "text": "First untouched\r\nold phrase here\nLast untouched",
            "historical_content_utf8_exact": "old history", "content_utf8_exact": "old raw",
            "flag": 1,
        }
        self.line = b" " + json.dumps(self.record, ensure_ascii=False).encode() + b" "
        self.keep = b' { "unrelated": "original" } \r\n'
        self.tail = b'{"tail":true}\n'
        self.originals = {
            self.asset: self.keep + self.line + b"\r\n" + self.tail,
            self.full: json.dumps({"sections": [{"text": "old", "reason": "complete"}],
                                   "untouched": {"voice": "quoted"}, "raw_source": {"proof": "old"}}).encode(),
        }
        self.current = dict(self.originals)
        self.current[self.asset] = self.originals[self.asset].replace(b'"original"', b'"parent-update"', 1)
        self.reset_views()

    def put(self, name, raw):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return path

    def reset_views(self):
        old, current = [], []
        for name, raw in self.originals.items():
            self.put(name, raw)
            storage = "build/parent/" + name
            self.put(storage, self.current[name])
            old.append({"path": name, "storage_path": name, "sha256": sha(raw)})
            current.append({"path": name, "storage_path": storage, "sha256": sha(self.current[name])})
        self.chain = {"producer_input_files": [{"path": name, "sha256": sha(raw)} for name, raw in self.originals.items()]}
        self.baseline = {"evidence_view": delta.PinnedEditorialView(self.root, old),
                         "current_view": delta.PinnedEditorialView(self.root, current)}

    def row(self, **changes):
        row = {"item_id": "NOM-ISOLATED", "asset": self.asset, "line_1_based": 2,
               "raw_line_sha256": sha(self.line), "source_key_sha256": "A" * 64,
               "pointer": "/current_projection/name", "before": "old", "after": "new"}
        row.update(changes)
        return row

    def normalize(self, rows):
        before = copy.deepcopy(rows)
        result = delta.normalize_reviewed_carrier_rows(self.chain, self.baseline, rows)
        self.assertEqual(rows, before)
        for name, raw in self.originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw)
        return result

    def test_inline_asset_lock_must_match_the_actual_reviewed_input(self):
        self.normalize([self.row(asset_sha256=sha(self.originals[self.asset]).lower())])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "inline identity"):
            self.normalize([self.row(asset_sha256="F" * 64)])

    def prepare(self, normalized, label="out"):
        fields = self.put("build/fields.json", json.dumps({"field_changes": normalized["field_rows"]}).encode())
        uses = self.put("build/uses.jsonl", b"\n".join(json.dumps(row).encode() for row in normalized["use_rows"]) + b"\n")
        return delta.prepare_editorial_delta(self.root, [fields] if normalized["field_rows"] else [],
            [uses] if normalized["use_rows"] else [], self.root / "build" / label,
            current_view=self.baseline["current_view"], baseline_hashes=normalized["current_hashes"])

    def test_jsonl_singular_aliases_select_true_line_and_keep_provenance_hash(self):
        for aliases in (False, True):
            row = self.row()
            if aliases:
                row["record_1_based"] = row.pop("line_1_based")
                row["raw_line_sha256_utf8_no_eol"] = row.pop("raw_line_sha256")
            result = self.normalize([row])
            self.assertEqual(result["original_operations"], 1)
            self.assertEqual(result["current_hashes"][self.asset], sha(self.current[self.asset]))
            use = result["use_rows"][0]
            self.assertEqual(use["raw_record_sha256"], "B" * 64)
            self.assertNotEqual(use["raw_record_sha256"], sha(self.line))
            self.assertEqual(use["current_line_1_based"], 2)
            self.assertEqual(use["source_key_sha256"], "A" * 64)
            self.assertEqual(use["operations"], [{"op": "replace", "pointer": "/current_projection/name", "before": "old", "after": "new"}])

    def test_before_absent_alias_and_selector_require_an_actually_missing_key(self):
        for absent in ("before_absent", "before_is_absent"):
            row = self.row(pointer="/current_projection/new", before=None, operation="add",
                           selector={"item_id": "NOM-ISOLATED"}, **{absent: True})
            result = self.normalize([row])
            operation = result["use_rows"][0]["operations"][0]
            self.assertEqual(operation["op"], "add")
            self.assertTrue(operation["before_is_absent"])
            self.assertNotIn("before_absent", operation)
            row["pointer"] = "/current_projection/name"
            with self.assertRaises(delta.EditorialDeltaError): self.normalize([row])

    def test_json_full_pointer_keeps_exact_file_lock_and_unmodified_values(self):
        row = {"asset": self.full, "operations": [{"op": "replace", "pointer": "/sections/0/text", "before": "old", "after": "new"}]}
        result = self.normalize([row])
        self.assertEqual(result["use_rows"], [])
        self.assertEqual(result["field_rows"][0]["document_sha256"], sha(self.originals[self.full]))
        report = self.prepare(result)
        candidate = json.loads((self.root / "build/out/candidate" / self.full).read_bytes())
        expected = json.loads(self.originals[self.full]); expected["sections"][0]["text"] = "new"
        self.assertEqual(candidate, expected)
        self.assertFalse(report["formal_acceptance"])
        self.assertFalse(report["publishable"])

    def test_bounded_text_replacement_preserves_other_lines_and_other_jsonl_records(self):
        row = {"asset": self.asset, "record_1_based": 2,
               "operations": [{"op": "replace-string-occurrence", "pointer": "/text", "line_1_based": 2,
                               "expected_occurrences": 1, "before": "old phrase", "after": "new wording"}]}
        result = self.normalize([row])
        op = result["use_rows"][0]["operations"][0]
        self.assertEqual(op["before"], self.record["text"])
        self.assertEqual(op["after"], "First untouched\r\nnew wording here\nLast untouched")
        self.prepare(result)
        candidate = (self.root / "build/out/candidate" / self.asset).read_bytes()
        self.assertEqual(candidate.splitlines(keepends=True)[0], self.current[self.asset].splitlines(keepends=True)[0])
        self.assertTrue(candidate.endswith(self.tail))
        record = json.loads(candidate.splitlines()[1])
        expected = {**self.record, "text": op["after"]}
        self.assertEqual(record, expected)
        self.assertEqual((self.root / self.asset).read_bytes(), self.originals[self.asset])

    def test_bounded_text_rejects_wrong_line_count_before_and_repeated_line(self):
        operation = {"op": "replace-string-occurrence", "pointer": "/text", "line_1_based": 2,
                     "expected_occurrences": 1, "before": "old phrase", "after": "new"}
        for change in ({"line_1_based": 1}, {"line_1_based": True}, {"expected_occurrences": 2}, {"before": "missing"}, {"before": ""}):
            row = {"asset": self.asset, "record_1_based": 2, "operations": [{**operation, **change}]}
            with self.subTest(change=change), self.assertRaises(delta.EditorialDeltaError): self.normalize([row])
        row = {"asset": self.asset, "record_1_based": 2, "operations": [operation, copy.deepcopy(operation)]}
        with self.assertRaises(delta.EditorialDeltaError): self.normalize([row])

    def test_wrong_before_selector_source_key_and_raw_line_hash_reject(self):
        for change in ({"before": "stale"}, {"selector": {"item_id": "wrong"}}, {"source_key_sha256": "C" * 64},
                       {"raw_line_sha256": "B" * 64}, {"line_1_based": 0}, {"line_1_based": True}):
            with self.subTest(change=change), self.assertRaises(delta.EditorialDeltaError): self.normalize([self.row(**change)])

    def test_missing_original_lock_and_touched_record_or_json_drift_reject(self):
        self.chain["producer_input_files"] = []
        with self.assertRaises(delta.EditorialDeltaError): self.normalize([self.row()])
        self.reset_views()
        self.chain["producer_input_files"][0]["sha256"] = "0" * 64
        with self.assertRaises(delta.EditorialDeltaError): self.normalize([self.row()])
        self.current[self.asset] = self.current[self.asset].replace(b'"name": "old"', b'"name": "changed"')
        self.reset_views()
        with self.assertRaises(delta.EditorialDeltaError): self.normalize([self.row()])
        self.current[self.full] = self.current[self.full] + b" "
        self.reset_views()
        with self.assertRaises(delta.EditorialDeltaError): self.normalize([{
            "asset": self.full, "pointer": "/sections/0/text", "before": "old", "after": "new"}])

    def test_inherited_history_is_protected_for_plain_and_text_operations(self):
        for pointer, before in (("/raw_source/original", "immutable"), ("/historical_content_utf8_exact", "old history"),
                                ("/content_utf8_exact", "old raw")):
            with self.subTest(pointer=pointer), self.assertRaises(delta.EditorialDeltaError):
                self.normalize([self.row(pointer=pointer, before=before)])
            row = {"asset": self.asset, "record_1_based": 2, "operations": [{"op": "replace-string-occurrence",
                "pointer": pointer, "line_1_based": 1, "expected_occurrences": 1, "before": before, "after": "new"}]}
            with self.subTest(text_pointer=pointer), self.assertRaises(delta.EditorialDeltaError): self.normalize([row])

    def test_conflicting_line_and_hash_aliases_cannot_silently_select_one(self):
        for change in ({"record_1_based": 3}, {"raw_line_sha256_utf8_no_eol": "C" * 64}):
            with self.subTest(change=change), self.assertRaises(delta.EditorialDeltaError): self.normalize([self.row(**change)])

    def test_selector_comparison_is_exact_json_not_bool_equals_number(self):
        with self.assertRaises(delta.EditorialDeltaError):
            self.normalize([self.row(selector={"flag": True})])


if __name__ == "__main__":
    unittest.main()
