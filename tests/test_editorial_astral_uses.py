"""Isolated exact-route fixtures: no literary acceptance or ID allocation."""
import copy
import tempfile
from pathlib import Path
import unittest

from scripts import editorial_delta as d


class EditorialAstralUseTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="editorial-astral-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.asset = "data/isolated/species/actual-use-current.jsonl"
        self.paragraphs = "build/manifests/paragraphs.jsonl"
        self.delta = "build/isolated-p/exact-use-delta.jsonl"
        self.keys = {"NOM-PERSON": "PENDING:NOM-PERSON:Rahu"}
        self.text = "　　罗睺与罗睺郡"
        self.critical = d._sha(self.text.encode())
        self.before = {
            "direct_item_ids": ["NOM-BEAST"], "linked_item_ids": ["NOM-BEAST"], "packages": ["species"],
            "current_item_id": "NOM-BEAST", "standard_rendering_id": "REND-003283",
            "selected_english_main": "Luohou", "associated_item_ids": ["NOM-BEAST"],
            "associated_rendering_ids": ["REND-003283"], "associated_english_mains": ["Luohou"],
        }
        self.after = {
            "direct_item_ids": ["NOM-PERSON"], "linked_item_ids": ["NOM-PERSON"], "packages": ["persons"],
            "current_item_id": "NOM-PERSON", "standard_rendering_id": self.keys["NOM-PERSON"],
            "selected_english_main": "Rahu", "associated_item_ids": ["NOM-PERSON"],
            "associated_rendering_ids": [self.keys["NOM-PERSON"]], "associated_english_mains": ["Rahu"],
            "spans": [{"start": 2, "end": 4, "text": "罗睺", "item_id": "NOM-PERSON", "english": "Rahu"}],
        }
        self.rows = [{"source_key_sha256": key * 64, "anchor": f"SU-ISOLATED-P000{i}",
                      "critical_sha256": self.critical, "before": copy.deepcopy(self.before),
                      "after": copy.deepcopy(self.after), "reason": "Reported person, not the beast.",
                      "preserve": "Keep every historical reading and source field."}
                     for i, key in enumerate(("A", "B"), 1)]
        for state in (self.rows[1]["before"], self.rows[1]["after"]):
            state["direct_item_ids"].append("NOM-PLACE")
            state["linked_item_ids"].append("NOM-PLACE")
            state["packages"].append("places")
            state["associated_item_ids"].append("NOM-PLACE")
            state["associated_rendering_ids"].append("REND-005283")
            state["associated_english_mains"].append("Rahu Commandery")
            for key in ("current_item_id", "standard_rendering_id", "selected_english_main"):
                state[key] = ""
        self.rows[1]["after"]["spans"].append({"start": 5, "end": 8, "text": "罗睺郡",
            "item_id": "NOM-PLACE", "english": "Rahu Commandery", "rendering_id": "REND-005283"})
        self.records = [self.record(row) for row in self.rows]
        self.other = b'{ "unrelated": "original bytes and spacing" }'
        self.original_raw = self.other + b"\r\n" + b"".join(d._encoded(row) + b"\r\n" for row in self.records)
        self.paragraph_raw = b"".join(d._encoded({"paragraph_id": row["anchor"], "zh_critical": self.text,
                                                   "critical_sha256": self.critical}) + b"\n" for row in self.rows)
        self.configure()

    def record(self, row):
        before = row["before"]
        association = {key: copy.deepcopy(before[key]) for key in ("direct_item_ids", "linked_item_ids", "packages")}
        association.update(source_key_sha256=row["source_key_sha256"], source_tuple=["old-route", "old/path", "C" * 64, 9])
        projection = {("item_id" if key == "current_item_id" else key): copy.deepcopy(value)
                      for key, value in before.items() if key not in association}
        projection["payload"] = {"source_record": {"anchor": row["anchor"], "reading": "old-reading",
                                                     "n4_complete": False}, "historical_full_text": "Do not edit."}
        return {"association": association, "current_projection": projection,
                "raw_source": {"raw_record_sha256": "D" * 64}, "history": {"old": "Luohou"}}

    def view(self, prefix, files):
        refs = []
        for logical, raw in files.items():
            storage = f"build/{prefix}/{logical}"
            target = self.root / storage
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            refs.append({"path": logical, "storage_path": storage, "sha256": d._sha(raw)})
        return d.PinnedEditorialView(self.root, refs)

    def configure(self, *, old=None, current=None):
        old = self.original_raw if old is None else old
        current = old if current is None else current
        delta_raw = b"".join(d._encoded(row) + b"\n" for row in self.rows)
        self.chain = {
            "producer_input_files": [{"path": self.asset, "sha256": d._sha(old)},
                                     {"path": self.paragraphs, "sha256": d._sha(self.paragraph_raw)}],
            "effective_producer_outputs": [{"path": self.delta, "sha256": d._sha(delta_raw)}],
            "evidence_view": self.view("p-output", {self.delta: delta_raw}),
        }
        self.baseline = {"evidence_view": self.view("original", {self.asset: old, self.paragraphs: self.paragraph_raw}),
                         "current_view": self.view("current", {self.asset: current}), "item_bindings": []}
        for item, rendering in (("NOM-BEAST", "REND-003283"), ("NOM-PERSON", "REND-003364"), ("NOM-PLACE", "REND-005283")):
            record = {"selected_rendering_id": rendering}
            bindings = []
            if item == "NOM-BEAST":
                record["actual_uses"] = {"current_use_asset": self.asset,
                                         "source_key_sha256s": [row["source_key_sha256"] for row in self.rows]}
                bindings = [{"field": "current_use_asset", "path": self.asset, "sha256": d._sha(current)}]
            self.baseline["item_bindings"].append({"item_id": item, "item_record": record, "bindings": bindings})

    def normalize(self):
        return d.normalize_reviewed_astral_use_rows(self.chain, self.baseline, self.rows, self.keys)

    def enable_retained(self):
        """Add a third, mixed-paragraph beast use and real locked fixture bytes."""
        self.keys["NOM-BEAST"] = "PENDING:NOM-BEAST:Rahu"
        self.naming = {"item_id": "NOM-BEAST", "current_P_pointer": "ISOLATED:/item_records/0",
                       "before": {"selected_rendering_id": "REND-003283", "english_main": "Luohou"},
                       "after": {"selected_rendering_id": self.keys["NOM-BEAST"], "english_main": "Rahu",
                                 "candidate": {"conditions": "Reported soul; other owners remain separate."}}}
        retained = {"source_key_sha256": "C" * 64, "anchor": "SU-ISOLATED-P0003", "before": self.before}
        self.retained_record = self.record(retained)
        self.retained_record["current_projection"]["payload"]["mixed_owners"] = ["NOM-BEAST", "NOM-PLACE", "NOM-PERSON"]
        self.original_raw += d._encoded(self.retained_record) + b"\r\n"
        self.paragraph_raw += d._encoded({"paragraph_id": retained["anchor"], "zh_critical": self.text,
                                          "critical_sha256": self.critical}) + b"\n"
        self.configure()
        binding = self.baseline["item_bindings"][0]
        binding["batch_id"] = "ISOLATED"
        binding["item_record"]["actual_uses"]["source_key_sha256s"].append("C" * 64)
        producer = "data/isolated/inherited-producer.json"
        original_item = {"item_id": "NOM-BEAST", **copy.deepcopy(binding["item_record"])}
        producer_raw = d._encoded({"batch_id": "ISOLATED", "item_records": [original_item]})
        self.baseline["package_responsibilities"] = [{"batch_id": "ISOLATED", "receipts": [
            {"role": "producer", "output_path": producer, "output_sha256": d._sha(producer_raw)}]}]
        self.baseline["evidence_view"] = self.view("retained-original", {
            self.asset: self.original_raw, self.paragraphs: self.paragraph_raw, producer: producer_raw})
        self.chain["producer_input_files"].append({"path": producer, "sha256": d._sha(producer_raw)})
        self.naming_path, self.review_path = "build/isolated-p/exact-naming-delta.jsonl", "build/isolated-p/actual-use-review.md"
        self.output_files = {self.delta: b"".join(d._encoded(row) + b"\n" for row in self.rows),
                             self.naming_path: d._encoded(self.naming) + b"\n"}
        review = "# Complete use review\n\n| paragraph | key | conditions |\n|---|---|---|\n"
        for i, key in enumerate(("A", "B", "C"), 1):
            review += f"| SU-ISOLATED-P000{i} | {key * 64} | Keep exact speaker, uncertainty and distinct co-occurring owners. |\n"
        self.output_files[self.review_path] = review.encode()
        self.output_files.update({f"build/isolated-{role}/report.md": f"Complete synthetic {role} report; no magic acceptance wording.".encode()
                                  for role in ("p", "c", "a")})
        self.chain["reports"] = [{"path": f"build/isolated-{role}/report.md",
                                   "sha256": d._sha(self.output_files[f"build/isolated-{role}/report.md"])} for role in ("p", "c", "a")]
        self.chain["scope"] = ["NOM-BEAST"]
        self.lock_outputs()

    def lock_outputs(self):
        self.chain["effective_producer_outputs"] = [{"path": path, "sha256": d._sha(raw)} for path, raw in self.output_files.items()
                                                     if not path.endswith("report.md")]
        self.chain["evidence_view"] = self.view("retained-output", self.output_files)

    def normalize_retained(self, naming=None):
        return d.normalize_reviewed_astral_use_rows(self.chain, self.baseline, self.rows, self.keys,
                                                     naming_rows=[self.naming] if naming is None else naming)

    def test_exact_routes_roundtrip_through_existing_preparation(self):
        original_rows = copy.deepcopy(self.rows)
        result = self.normalize()
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])
        self.assertEqual([row["current_line_1_based"] for row in result["rows"]], [2, 3])
        normalized = d.normalize_reviewed_use_rows(self.chain, self.baseline, result["rows"])["rows"]
        rebased = d.rebase_legacy_current_use_rows(self.baseline["evidence_view"], self.baseline["current_view"],
                                                  normalized, self.chain["producer_input_files"])["rows"]
        packet = self.root / "build/use.jsonl"
        packet.write_bytes(b"".join(d._encoded(row) + b"\n" for row in rebased))
        output = self.root / "build/candidate"
        summary = d.prepare_editorial_delta(self.root, [], [packet], output, current_view=self.baseline["current_view"])
        raw = (output / summary["targets"][0]["candidate"]).read_bytes()
        self.assertEqual(raw.splitlines(keepends=True)[0], self.other + b"\r\n")
        for index, line in enumerate(raw.splitlines()[1:]):
            record = d._json(line)
            projection = record["current_projection"]
            overlay = projection["current_reviewed_use"]
            self.assertEqual(overlay["reviewed_delta"], self.rows[index])
            self.assertEqual(overlay["origin"], {**self.chain["effective_producer_outputs"][0], "line_1_based": index + 1})
            self.assertEqual(overlay["rendering_local_keys"], self.keys)
            for key in ("raw_source", "history"):
                self.assertEqual(record[key], self.records[index][key])
            self.assertEqual(projection["payload"], self.records[index]["current_projection"]["payload"])
            self.assertEqual(record["association"]["source_tuple"], self.records[index]["association"]["source_tuple"])
            self.assertEqual(projection["associated_rendering_ids"], self.rows[index]["after"]["associated_rendering_ids"])
        self.assertEqual(d._json(raw.splitlines()[2])["current_projection"]["standard_rendering_id"], "")
        self.assertEqual(self.rows, original_rows)
        self.assertEqual(self.baseline["evidence_view"].read_bytes(self.asset), self.original_raw)
        self.assertFalse((self.root / self.asset).exists())  # No live-path fallback.

    def test_packet_and_pending_keys_must_be_the_exact_locked_values(self):
        self.rows[0]["reason"] = "changed by caller"
        with self.assertRaisesRegex(d.EditorialDeltaError, "complete locked"):
            self.normalize()
        self.configure()
        self.keys["NOM-PERSON"] = "PENDING:NOM-PERSON:another"
        with self.assertRaisesRegex(d.EditorialDeltaError, "original local key"):
            self.normalize()

    def test_wrong_before_and_inherited_rendering_are_rejected(self):
        self.rows[0]["before"]["packages"] = ["wrong"]
        self.configure()
        with self.assertRaisesRegex(d.EditorialDeltaError, "before"):
            self.normalize()
        self.rows[0]["before"]["packages"] = ["species"]
        self.rows[1]["after"]["associated_rendering_ids"][1] = "REND-999999"
        self.configure()
        with self.assertRaisesRegex(d.EditorialDeltaError, "inherited rendering"):
            self.normalize()

    def test_missing_dependencies_duplicate_keys_and_output_binding_fail(self):
        self.baseline["item_bindings"][0]["bindings"] = []
        with self.assertRaisesRegex(d.EditorialDeltaError, "asset binding"):
            self.normalize()
        self.configure(old=self.original_raw + d._encoded(self.records[0]) + b"\n")
        with self.assertRaisesRegex(d.EditorialDeltaError, "duplicated"):
            self.normalize()
        self.configure()
        self.chain["evidence_view"] = self.view("missing-output", {"build/other.txt": b"unrelated"})
        with self.assertRaises(d.EditorialDeltaError):
            self.normalize()

    def test_current_target_and_whole_file_locks_are_checked(self):
        changed = copy.deepcopy(self.records[0])
        changed["history"]["old"] = "changed"
        current = self.other + b"\r\n" + d._encoded(changed) + b"\r\n" + d._encoded(self.records[1]) + b"\r\n"
        self.configure(current=current)
        with self.assertRaisesRegex(d.EditorialDeltaError, "current record changed"):
            self.normalize()
        self.configure()
        self.chain["producer_input_files"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(d.EditorialDeltaError, "P's input lock"):
            self.normalize()

    def test_other_current_changes_do_not_allow_a_duplicate_destination_key(self):
        current = self.original_raw + b'{"unrelated": "a later package"}\n'
        self.configure(current=current)
        self.assertEqual(len(self.normalize()["rows"]), 2)
        self.configure(current=current + d._encoded(self.records[0]) + b"\n")
        with self.assertRaisesRegex(d.EditorialDeltaError, "not unique"):
            self.normalize()

    def test_spans_require_the_frozen_exact_source_not_a_live_cache(self):
        self.rows[0]["after"]["spans"][0]["start"] = 1
        self.configure()
        with self.assertRaisesRegex(d.EditorialDeltaError, "span differs"):
            self.normalize()
        self.rows[0]["after"]["spans"][0]["start"] = 2
        self.rows[0]["critical_sha256"] = "0" * 64
        self.configure()
        with self.assertRaisesRegex(d.EditorialDeltaError, "critical SHA"):
            self.normalize()
        self.rows[0]["critical_sha256"] = self.critical
        self.configure()
        self.baseline["evidence_view"] = self.view("missing-paragraph", {self.asset: self.original_raw})
        with self.assertRaises(d.EditorialDeltaError):
            self.normalize()

    def test_unknown_routing_fields_and_existing_overlay_are_not_overwritten(self):
        self.rows[0]["after"]["raw_source"] = "not allowed"
        self.configure()
        with self.assertRaisesRegex(d.EditorialDeltaError, "unsupported exact row shape"):
            self.normalize()
        del self.rows[0]["after"]["raw_source"]
        changed = copy.deepcopy(self.records)
        changed[0]["current_projection"]["current_reviewed_use"] = {"existing": True}
        self.configure(old=self.other + b"\r\n" + b"".join(d._encoded(row) + b"\r\n" for row in changed))
        with self.assertRaisesRegex(d.EditorialDeltaError, "absent object key"):
            self.normalize()

    def test_retained_four_slots_and_separate_asset_binding_preserve_mixed_history(self):
        self.enable_retained()
        result = self.normalize_retained()
        self.assertEqual((len(result["rows"]), result["retained_rows"]), (3, 1))
        retained = result["rows"][-1]
        self.assertEqual([op["pointer"] for op in retained["operations"][:4]], [
            "/current_projection/standard_rendering_id", "/current_projection/selected_english_main",
            "/current_projection/associated_rendering_ids", "/current_projection/associated_english_mains"])
        normalized = d.normalize_reviewed_use_rows(self.chain, self.baseline, result["rows"])["rows"]
        rebased = d.rebase_legacy_current_use_rows(self.baseline["evidence_view"], self.baseline["current_view"], normalized,
                                                  self.chain["producer_input_files"])["rows"]
        packet = self.root / "build/retained-use.jsonl"
        packet.write_bytes(b"".join(d._encoded(row) + b"\n" for row in rebased))
        output = self.root / "build/retained-candidate"
        summary = d.prepare_editorial_delta(self.root, [], [packet], output, current_view=self.baseline["current_view"])
        after = d._json((output / summary["targets"][0]["candidate"]).read_bytes().splitlines()[-1])
        for field in ("association", "raw_source", "history"):
            self.assertEqual(after[field], self.retained_record[field])
        self.assertEqual(after["current_projection"]["payload"], self.retained_record["current_projection"]["payload"])
        overlay = after["current_projection"]["current_reviewed_use"]
        self.assertEqual(overlay["reviewed_naming"], self.naming)
        self.assertNotIn("reviewed_delta", overlay)  # No fabricated original exact-use row.
        self.assertEqual(overlay["use_review_origin"]["path"], self.review_path)
        self.assertEqual(overlay["source_paragraph"]["critical_sha256"], self.critical)
        bindings = {row["item_id"]: row for row in result["item_use_bindings"]}
        beast = bindings["NOM-BEAST"]
        self.assertEqual(beast["original_actual_uses"]["source_key_sha256s"], [key * 64 for key in ("A", "B", "C")])
        self.assertEqual(beast["current_reviewed_use_assets"][0]["source_key_sha256s"], ["C" * 64])
        person = bindings["NOM-PERSON"]["current_reviewed_use_assets"][0]
        self.assertEqual(person["current_asset"], self.asset)
        self.assertEqual(person["source_key_sha256s"], ["A" * 64, "B" * 64])
        self.assertEqual(person["reviewed_source_key_sha256s"], [key * 64 for key in ("A", "B", "C")])
        self.assertEqual(self.baseline["item_bindings"][1]["item_record"], {"selected_rendering_id": "REND-003364"})

    def test_retained_scope_requires_exact_original_use_domain_not_just_a_count(self):
        self.enable_retained()
        self.output_files[self.review_path] = self.output_files[self.review_path].replace(b"C" * 64, b"D" * 64)
        self.lock_outputs()
        with self.assertRaisesRegex(d.EditorialDeltaError, "use-review domain"):
            self.normalize_retained()
        self.output_files[self.review_path] = self.output_files[self.review_path].replace(b"D" * 64, b"C" * 64)
        self.lock_outputs()
        self.baseline["item_bindings"][0]["item_record"]["actual_uses"]["source_key_sha256s"][-1] = "D" * 64
        with self.assertRaisesRegex(d.EditorialDeltaError, "use domain differs"):
            self.normalize_retained()

    def test_retained_naming_is_matched_by_exact_origin_not_row_count_or_report_phrase(self):
        self.enable_retained()
        other = {"item_id": "NOM-UNRELATED", "before": {"english_main": "old"}, "after": {"english_main": "new"}}
        self.output_files["build/other-p/exact-naming-delta.jsonl"] = d._encoded(other) + b"\n"
        self.lock_outputs()
        self.assertEqual(self.normalize_retained([other, self.naming])["retained_rows"], 1)
        wrong = copy.deepcopy(self.naming)
        wrong["after"]["english_main"] = "invented"
        with self.assertRaisesRegex(d.EditorialDeltaError, "exact locked origin"):
            self.normalize_retained([wrong])
        self.chain["producer_input_files"][-1]["sha256"] = "0" * 64
        with self.assertRaisesRegex(d.EditorialDeltaError, "producer differs"):
            self.normalize_retained()

    def test_retained_wrong_before_or_missing_review_binding_is_rejected(self):
        self.enable_retained()
        original_before = self.naming["before"]["english_main"]
        self.naming["before"]["english_main"] = "wrong"
        self.output_files[self.naming_path] = d._encoded(self.naming) + b"\n"
        self.lock_outputs()
        with self.assertRaisesRegex(d.EditorialDeltaError, "before"):
            self.normalize_retained()
        self.naming["before"]["english_main"] = original_before
        self.output_files[self.naming_path] = d._encoded(self.naming) + b"\n"
        del self.output_files[self.review_path]
        self.lock_outputs()
        with self.assertRaisesRegex(d.EditorialDeltaError, "review/adjudication references"):
            self.normalize_retained()


if __name__ == "__main__":
    unittest.main()
