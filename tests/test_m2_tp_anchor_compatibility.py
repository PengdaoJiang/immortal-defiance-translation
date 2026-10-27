"""Read-only TP packaging compatibility; no fixture implies literary acceptance."""
import unittest

from scripts import novel_pipeline as p


class TpAnchorCompatibilityTests(unittest.TestCase):
    def test_explicit_first_anchor_keeps_existing_precedence(self):
        self.assertEqual(p.m2_external_tp_anchor({"first_anchor": "SU-000010-P0002", "explicit_su_anchors": ["SU-000001-P0001"], "body": "SU-000002-P0003"}), "SU-000010-P0002")

    def test_ordered_list_is_not_sorted_into_a_new_first_attestation(self):
        self.assertEqual(p.m2_external_tp_anchor({"explicit_su_anchors": ["SU-001930-P0018", "SU-000014-P0007"], "body": "back-reference"}), "SU-001930-P0018")

    def test_readable_body_retains_first_declared_use_not_earliest_number(self):
        self.assertEqual(p.m2_external_tp_anchor({"body": "所述场景（SU-002019-P0039—P0048）；后附回看SU-000001-P0001。"}), "SU-002019-P0039")

    def test_invalid_explicit_first_is_not_silently_repaired(self):
        for bad in (None, "", "SU-1-P1", 10, "SU-002019-P00390"):
            with self.subTest(anchor=bad), self.assertRaises(p.PipelineError):
                p.m2_external_tp_anchor({"first_anchor": bad, "body": "SU-000001-P0001"})

    def test_invalid_declared_list_is_not_silently_replaced_from_body(self):
        for bad in (None, [], "SU-000001-P0001", ["wrong"], [None]):
            with self.subTest(anchors=bad), self.assertRaises(p.PipelineError):
                p.m2_external_tp_anchor({"explicit_su_anchors": bad, "body": "SU-000001-P0001"})

    def test_null_first_anchor_cannot_fall_back_to_a_valid_list(self):
        with self.assertRaises(p.PipelineError):
            p.m2_external_tp_anchor({"first_anchor": None, "explicit_su_anchors": ["SU-000002-P0001"]})

    def test_no_guessed_short_or_malformed_body_anchor(self):
        for body in ("2019P39，见标题", "SU-002019-P00390", "xSU-002019-P0039", "SU-002019-P0039-extra", "", None):
            with self.subTest(body=body), self.assertRaises(p.PipelineError):
                p.m2_external_tp_anchor({"body": body})

    def test_input_record_is_not_mutated(self):
        entry = {"id": "TP-416", "body": "SU-002019-P0039—P0048"}
        before = dict(entry)
        p.m2_external_tp_anchor(entry)
        self.assertEqual(entry, before)

    def test_real_locked_pool_all_427_have_declared_anchors(self):
        # Inspect the exact existing witness and current generated paragraph IDs.
        ref = p.M2_EXTERNAL_INPUT_LOCKS[2]
        entries = p.load_json(p._m2_locked_reference(ref))["entries"]
        self.assertEqual(len(entries), 427)
        self.assertEqual(sum("first_anchor" in entry for entry in entries), 382)
        self.assertEqual(sum("first_anchor" not in entry and "explicit_su_anchors" in entry for entry in entries), 33)
        self.assertEqual(sum("first_anchor" not in entry and "explicit_su_anchors" not in entry for entry in entries), 12)
        import json
        with (p.ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as stream:
            paragraphs = {row["paragraph_id"] for row in map(json.loads, stream)}
        for entry in entries:
            anchor = p.m2_external_tp_anchor(entry)
            with self.subTest(tp=entry["id"]):
                self.assertIn(anchor, paragraphs)
                if "first_anchor" in entry:
                    self.assertEqual(anchor, entry["first_anchor"])
        self.assertEqual(p.m2_external_tp_anchor(next(e for e in entries if e["id"] == "TP-393")), "SU-001930-P0018")
        self.assertEqual(p.m2_external_tp_anchor(next(e for e in entries if e["id"] == "TP-416")), "SU-002019-P0039")


if __name__ == "__main__":
    unittest.main()
