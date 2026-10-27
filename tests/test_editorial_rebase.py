"""Unchanged-row rebasing only; temporary fixtures grant no literary authority."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import tempfile
import unittest

from scripts import editorial_delta as delta


class EditorialRebaseTests(unittest.TestCase):
    table = "data/terms.tsv"
    carrier = "data/carrier.jsonl"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.old_line = b'{"item_id":"NOM-1","value":"old","conditions":["keep"],"raw_source":{"text":"source"}}\r\n'
        self.old = {self.table: b"id\tname\tlimit\r\none\told\tspeaker-only\r\ntwo\toriginal\tkeep\r\n",
                    self.carrier: self.old_line + b'{"item_id":"NOM-2","value":"original"}\n'}
        self.current = {self.table: self.old[self.table].replace(b"two\toriginal", b"two\tprior-successor"),
                        self.carrier: self.old_line + b'{"item_id":"NOM-2","value":"prior-successor"}\n'}
        self.fields = [{"item_id": "NOM-1", "table": self.table, "row_key": {"id": "one"},
                        "field": "name", "before": "old", "after": "new"}]
        self.carriers = [{"item_id": "NOM-1", "asset": self.carrier, "line_1_based": 1,
                          "raw_line_sha256": delta._sha(self.old_line.rstrip(b"\r\n")),
                          "pointer": "/value", "before": "old", "after": "new"}]

    def put(self, name, raw):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return path

    def views(self):
        views = []
        for label, raws in (("original", self.old), ("current", self.current)):
            bindings = []
            for name, raw in raws.items():
                storage = f"build/{label}/{name}"
                self.put(storage, raw)
                bindings.append({"path": name, "storage_path": storage, "sha256": delta._sha(raw)})
            views.append(delta.PinnedEditorialView(self.root, bindings))
        return views

    def locks(self):
        return [{"path": name, "sha256": delta._sha(raw), "bytes": len(raw)} for name, raw in self.old.items()]

    def rebase(self, fields=None, carriers=None, locks=None):
        return delta.rebase_legacy_current_rows(*self.views(),
            self.fields if fields is None else fields, self.carriers if carriers is None else carriers,
            self.locks() if locks is None else locks)

    def test_other_rows_are_inherited_and_original_packets_stay_unchanged(self):
        fields, carriers = copy.deepcopy(self.fields), copy.deepcopy(self.carriers)
        result = self.rebase()
        self.assertEqual(self.fields, fields)
        self.assertEqual(self.carriers, carriers)
        self.assertFalse(result["formal_acceptance"])
        self.assertNotIn("valid", result)
        self.assertEqual(result["current_hashes"], {name: delta._sha(raw) for name, raw in self.current.items()})
        self.assertEqual(result["field_rows"][0]["table_sha256"], delta._sha(self.current[self.table]))
        self.assertEqual(result["carrier_rows"][0]["asset_sha256"], delta._sha(self.current[self.carrier]))
        self.assertEqual(result["carrier_rows"][0]["raw_line_sha256"], carriers[0]["raw_line_sha256"])
        self.assertEqual([row["original_row"] for row in result["original_mappings"]], fields + carriers)
        result["field_rows"][0]["row_key"]["id"] = "caller mutation"
        self.assertEqual(result["original_mappings"][0]["original_row"], fields[0])
        for label, raws in (("original", self.old), ("current", self.current)):
            for name, raw in raws.items():
                self.assertEqual((self.root / f"build/{label}/{name}").read_bytes(), raw)

    def test_rebased_rows_apply_to_current_without_reverting_previous_successor(self):
        result = self.rebase()
        fields = self.put("build/rebased-fields.json", delta._encoded({"field_changes": result["field_rows"]}))
        carriers = self.put("build/rebased-carriers.jsonl", b"\n".join(map(delta._encoded, result["carrier_rows"])) + b"\n")
        current = self.views()[1]
        prepared = delta.prepare_editorial_delta(self.root, [fields], [], self.root / "build/prepared",
            current_view=current, carrier_delta_paths=[carriers], baseline_hashes=result["current_hashes"])
        candidates = {row["path"]: (self.root / "build/prepared" / row["candidate"]).read_bytes() for row in prepared["targets"]}
        self.assertIn(b"two\tprior-successor\tkeep", candidates[self.table])
        self.assertIn(b"one\tnew\tspeaker-only", candidates[self.table])
        self.assertEqual(candidates[self.carrier].splitlines(keepends=True)[1], self.current[self.carrier].splitlines(keepends=True)[1])
        self.assertEqual(json.loads(candidates[self.carrier].splitlines()[0])["value"], "new")

    def test_reviewed_whole_file_lock_required_and_inline_conflicts_rejected(self):
        with self.assertRaisesRegex(delta.EditorialDeltaError, "whole-file"):
            self.rebase(locks=[])
        for key, rows in (("table_sha256", self.fields), ("asset_sha256", self.carriers)):
            old = copy.deepcopy(rows)
            rows[0][key] = "0" * 64
            with self.subTest(key=key), self.assertRaisesRegex(delta.EditorialDeltaError, "hashes disagree"):
                self.rebase()
            rows[:] = old
        locks = self.locks()
        locks[0]["bytes"] += 1
        with self.assertRaisesRegex(delta.EditorialDeltaError, "byte count"):
            self.rebase(locks=locks)
        locks = self.locks()
        locks[0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(delta.EditorialDeltaError, "original file"):
            self.rebase(locks=locks)

    def test_inline_original_locks_work_without_redundant_input_copy(self):
        self.fields[0]["table_sha256"] = delta._sha(self.old[self.table])
        self.carriers[0]["asset_sha256"] = delta._sha(self.old[self.carrier])
        result = self.rebase(locks=[])
        self.assertEqual(len(result["original_mappings"]), 2)

    def test_target_whole_row_changes_conflict_even_when_target_value_is_unchanged(self):
        saved = dict(self.current)
        for name, raw in ((self.table, self.current[self.table].replace(b"speaker-only", b"unbounded")),
                          (self.carrier, self.current[self.carrier].replace(b'["keep"]', b'[]'))):
            self.current = {**saved, name: raw}
            with self.subTest(name=name), self.assertRaisesRegex(delta.EditorialDeltaError, "rebase conflict"):
                self.rebase()

    def test_already_after_is_conflict_not_silent_idempotence(self):
        saved = dict(self.current)
        for name in (self.table, self.carrier):
            self.current = {**saved, name: saved[name].replace(b"old", b"new")}
            with self.subTest(name=name), self.assertRaisesRegex(delta.EditorialDeltaError, "rebase conflict"):
                self.rebase()

    def test_original_before_and_raw_line_checks_are_not_replaced_by_current_hash(self):
        for rows, key, value in ((self.fields, "before", "wrong"), (self.carriers, "before", "wrong"),
                                 (self.carriers, "raw_line_sha256", "0" * 64)):
            saved = copy.deepcopy(rows)
            rows[0][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(delta.EditorialDeltaError):
                self.rebase()
            rows[:] = saved

    def test_tsv_unique_key_header_and_full_multiline_row_bytes(self):
        saved = dict(self.current)
        for raw in (saved[self.table] + b"one\told\tspeaker-only\r\n",
                    saved[self.table].replace(b"id\tname\tlimit", b"id\tlimit\tname"),
                    saved[self.table].replace(b"one\told\tspeaker-only\r\n", b"one\told\tspeaker-only\n")):
            self.current = {**saved, self.table: raw}
            with self.subTest(raw=raw), self.assertRaises(delta.EditorialDeltaError):
                self.rebase()
        old = b'id\tname\tlimit\r\none\told\t"speaker\r\nonly"\r\ntwo\toriginal\tkeep\r\n'
        self.old[self.table], self.current[self.table] = old, old.replace(b"two\toriginal", b"two\tchanged")
        self.assertEqual(len(self.rebase()["field_rows"]), 1)
        # Moving an unchanged keyed row is not renumbering its identity.
        self.current[self.table] = b'id\tname\tlimit\r\ntwo\tchanged\tkeep\r\none\told\t"speaker\r\nonly"\r\n'
        self.assertEqual(len(self.rebase()["field_rows"]), 1)

    def test_carrier_absent_is_not_null_and_provenance_is_protected(self):
        self.carriers[0].update(pointer="/new", before=None, before_is_absent=True, after={"limit": "keep"})
        self.assertEqual(len(self.rebase()["carrier_rows"]), 1)
        self.carriers[0]["pointer"] = "/value"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "absent"):
            self.rebase()
        self.carriers[0].update(pointer="/raw_source/new")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "provenance"):
            self.rebase()

    def test_missing_current_binding_and_changed_carrier_position_never_fall_back(self):
        self.current.pop(self.carrier)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            self.rebase()
        self.current[self.carrier] = b'{"new":"preceding row"}\n' + self.old[self.carrier]
        with self.assertRaisesRegex(delta.EditorialDeltaError, "rebase conflict"):
            self.rebase()
        self.carriers[0]["line_1_based"] = True
        with self.assertRaisesRegex(delta.EditorialDeltaError, "carrier line"):
            self.rebase()

    def test_document_rows_id_changes_and_ambiguous_input_locks_are_rejected(self):
        with self.assertRaisesRegex(delta.EditorialDeltaError, "only explicit TSV"):
            self.rebase(fields=[{"document": "data/P.json", "pointer": "/item_records/0/name"}])
        self.fields[0].update(field="id", before="one", after="renumbered")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "selector/field"):
            self.rebase()
        self.fields[0].update(field="name", before="old", after="new")
        locks = self.locks()
        for ref in (locks[0], {**locks[0], "path": "DATA/TERMS.TSV"}):
            with self.subTest(ref=ref), self.assertRaisesRegex(delta.EditorialDeltaError, "input lock"):
                self.rebase(locks=locks + [ref])


if __name__ == "__main__":
    unittest.main()
