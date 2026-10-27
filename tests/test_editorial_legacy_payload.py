"""Exact extraction from real temporary locked packets, not installation QA."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

from scripts import editorial_delta as delta
from tests import test_editorial_legacy_review_chain as legacy


class EditorialLegacyPayloadTests(unittest.TestCase):
    def setUp(self):
        self.fixture = legacy.EditorialLegacyReviewChainTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        self.item = self.fixture.SCOPE[0]

    def packet(self, name, value, *, raw=None):
        if raw is None:
            raw = (b"\n".join(json.dumps(row, ensure_ascii=False).encode() for row in value) + b"\n"
                   if name.endswith(".jsonl") else json.dumps(value, ensure_ascii=False).encode())
        return self.fixture.put("build/packet/" + name, raw)

    def chain(self, packets, *, inputs=()):
        def mutate(label, document):
            if label == "p-input": document["files"] += list(inputs)
            if label == "p-lock": document["files"] = document["files"][:2] + packets
        self.fixture.build_chain(mutate)
        return self.fixture.read()

    def test_complete_rows_and_parent_owned_envelopes_keep_exact_original_content(self):
        field = {"item_id": self.item, "document": "data/p.json", "pointer": "/condition",
                 "before": {"voice": "old", "exception": [1, 2]}, "after": {"voice": "new", "exception": [1, 2]}}
        rendering = {"item_id": self.item, "local_key": "LOCAL-1", "semantic_review": "Full conditions; no formal ID."}
        nested = {"local_key": "LOCAL-2", "conditions": {"speaker": "quoted", "exception": "retain"}}
        precedent = {"item_id": self.item, "local_key": "PRE-1", "limits": "component only"}
        carrier = {"asset": "data/rows.jsonl", "record_1_based": 2, "selector": {"item_id": self.item},
                   "operations": [{"op": "replace-string-occurrence", "line_1_based": 8,
                                   "expected_occurrences": 1, "pointer": "/text", "before": "old", "after": "new"}]}
        mirror = {"current_asset": "data/mirror.jsonl", "current_line_1_based": 2,
                  "operation": "same exact operations; not a new occurrence"}
        use = {"source_key_sha256": "A" * 64, "raw_record_sha256": "B" * 64, "cross_asset_mirrors": [mirror],
               "operations": [{"pointer": "/meaning", "before": "old", "after": "new"}],
               "destinations": [{"current_asset": "data/uses.jsonl", "current_line_1_based": 3,
                                 "operations": [{"before": "full old", "after": "full new"}]}]}
        proposal = {"items": [{"item_id": self.item, "proposed_rendering": nested,
                                "proposed_english_precedent": precedent, "voice": "complete"}]}
        refs = [self.packet("exact-field-deltas.json", {"field_changes": [field], "new_rendering_records": [rendering],
                    "new_english_precedents": [precedent], "historical_preservation": "Do not rewrite P."}),
                self.packet("current-carrier-deltas.json", {"records": [carrier], "condition": "whole record"}),
                self.packet("current-use-deltas.jsonl", [use]), self.packet("six-item-proposal.json", proposal)]
        chain = self.chain(refs)
        result = delta.read_effective_legacy_payload(chain)
        self.assertEqual(result["field_rows"], [field])
        self.assertEqual(result["carrier_rows"], [carrier])
        self.assertEqual(result["current_use_rows"], [use])
        self.assertEqual(result["mirror_rows"], [mirror])
        envelope = result["rendering_rows"][1]
        self.assertEqual(envelope["row"], nested)
        self.assertNotIn("item_id", envelope["row"])
        self.assertEqual(envelope["item_id"], self.item)
        self.assertEqual(envelope["origin"]["pointer"], "/items/0/proposed_rendering")
        self.assertEqual(result["row_origins"]["mirror_rows"][0]["parent_pointer"], "/0")
        self.assertEqual(result["documents"][refs[0]["path"]]["historical_preservation"], "Do not rewrite P.")
        self.assertEqual(result["proposal_payloads"][0]["payload"], proposal)
        for key in ("formal_acceptance", "publishable", "mechanically_prepared"):
            self.assertFalse(result[key])
        self.assertTrue(result["extraction_complete"])
        envelope["row"]["conditions"].clear()
        self.assertEqual(delta.read_effective_legacy_payload(chain)["rendering_rows"][1]["row"], nested)

    def test_blank_jsonl_lines_preserve_physical_origins_and_all_other_metadata(self):
        row = {"item_id": self.item, "before_absent": True, "after": {"reason": "whole"}}
        raw = b"\r\n" + json.dumps(row).encode() + b"\r\n\r\n" + json.dumps(row).encode() + b"\r\n"
        ref = self.packet("current-carrier-deltas.jsonl", [], raw=raw)
        result = delta.read_effective_legacy_payload(self.chain([ref]))
        self.assertEqual(result["carrier_rows"], [row, row])
        self.assertEqual([x["line_1_based"] for x in result["row_origins"]["carrier_rows"]], [2, 4])
        self.assertEqual(result["jsonl_line_numbers"][ref["path"]], [2, 4])
        self.assertEqual((self.root / ref["path"]).read_bytes(), raw)

    def test_pilot_and_support_payload_keep_document_baseline_and_full_prose(self):
        pilot = {"document": "data/editorial/pilot-approval.json", "before_raw_sha256": "A" * 64,
                 "operations": [{"pointer": "/pilot/text", "before": "old", "after": "new"}],
                 "prose_change_beyond_the_names": "Requires actual M4 successor review."}
        support = {"records": [{"conditions": "full", "emissions": [{"voice": "quoted"}]}], "exception": "unchanged"}
        refs = [self.packet("m4-impact-proposal.json", pilot), self.packet("source-bound-constructions.json", support)]
        result = delta.read_effective_legacy_payload(self.chain(refs))
        self.assertEqual(result["pilot_field_deltas"], pilot["operations"])
        self.assertEqual(result["documents"][refs[0]["path"]], pilot)
        self.assertEqual(result["support_payloads"][0]["payload"], support)
        self.assertFalse(result["mechanically_prepared"])

    def test_locked_actual_use_prose_is_complete_current_support_not_new_json_judgments(self):
        raw = "# 原用途\r\n\r\n保留兽、人物与混合段的条件。  \r\n".encode("utf-8")
        ref = self.packet("actual-use-review.md", None, raw=raw)
        result = delta.read_effective_legacy_payload(self.chain([ref]))
        self.assertEqual(result["support_payloads"], [
            {"payload": raw.decode("utf-8"), "origin": {"path": ref["path"],
             "sha256": ref["sha256"], "pointer": ""}}])
        self.assertEqual(result["current_use_rows"], [])
        self.assertEqual(result["unsupported"], [])
        self.assertFalse(result["formal_acceptance"])

    def test_source_reference_reads_only_exact_declared_source_and_retains_limits(self):
        source = {"sources": [{"local_key": "SRC", "read_scope": "bounded", "limits": "not full book"}],
                  "failed_accesses": [{"url": "https://invalid.example", "result": "failed"}]}
        source_ref = self.packet("professional-sources.json", source)
        proposal = {"items": [{"item_id": self.item}], "source_evidence": {**source_ref, "reuse": "no fresh reading"}}
        proposal_ref = self.packet("two-item-proposal.json", proposal)
        chain = self.chain([proposal_ref], inputs=[source_ref, {"path": "build/not-read.txt", "sha256": "B" * 64}])
        result = delta.read_effective_legacy_payload(chain)
        self.assertEqual(result["source_payloads"][0]["payload"], source)
        self.assertEqual(result["source_references"][0]["row"]["reuse"], "no fresh reading")
        self.assertNotIn("build/not-read.txt", result["documents"])
        (self.root / source_ref["path"]).write_bytes(b"drift")
        with self.assertRaises(delta.EditorialDeltaError): delta.read_effective_legacy_payload(chain)

    def test_unlocked_source_reference_and_conflicting_enclosing_item_reject(self):
        source_ref = self.packet("professional-sources.json", {"sources": []})
        bad_source = self.packet("proposal.json", {"items": [{"item_id": self.item}], "source_evidence": source_ref})
        with self.assertRaisesRegex(delta.EditorialDeltaError, "not bound"):
            delta.read_effective_legacy_payload(self.chain([bad_source]))
        bad_item = self.packet("proposal.json", {"items": [{"item_id": self.item,
            "proposed_rendering": {"item_id": self.fixture.SCOPE[1], "local_key": "wrong-owner"}}]})
        with self.assertRaisesRegex(delta.EditorialDeltaError, "enclosing item"):
            delta.read_effective_legacy_payload(self.chain([bad_item]))

    def test_replacement_uses_full_payload_and_addition_is_extracted_once(self):
        self.fixture.build_mapped_chain()
        result = delta.read_effective_legacy_payload(self.fixture.read())
        self.assertEqual(len(result["field_rows"]), 2)
        self.assertTrue(all(row["after"] == "corrected proposal" for row in result["field_rows"]))
        self.assertNotIn("build/current-v2/exact-repair-deltas.json", result["documents"])
        self.assertIn("build/current-v2/exact-repair-deltas.json", [r["path"] for r in result["evidence_only"]])
        self.fixture.build_mapped_chain("addition")
        result = delta.read_effective_legacy_payload(self.fixture.read())
        self.assertEqual(len(result["field_rows"]), 3)
        self.assertEqual(result["row_origins"]["field_rows"][-1]["pointer"], "")
        self.assertEqual(result["field_rows"][-1]["pointer"], "/condition")

    def test_astral_and_unknown_effective_payload_are_not_silently_dropped(self):
        naming = [{"item_id": self.item, "current_P_pointer": "/item_records/0",
                   "before": {}, "after": {"candidate": {"rendering_id": "PENDING:one"}, "conditions": "whole"}}]
        routing = [{"source_key_sha256": "A" * 64, "before": {"owner": "old"}, "after": {"spans": [[1, 3]]}}]
        refs = [self.packet("exact-naming-delta.jsonl", naming), self.packet("exact-use-delta.jsonl", routing),
                self.packet("future-new-payload.json", {"important_conditions": ["all retained"]})]
        result = delta.read_effective_legacy_payload(self.chain(refs))
        self.assertFalse(result["extraction_complete"])
        self.assertEqual(len(result["unsupported"]), 1)
        self.assertEqual(result["documents"][refs[0]["path"]], naming)
        self.assertEqual(result["documents"][refs[1]["path"]], routing)
        self.assertEqual(result["field_rows"], [])
        self.assertEqual(result["naming_rows"], naming)
        self.assertEqual(result["routing_rows"], routing)
        self.assertEqual(result["row_origins"]["naming_rows"][0]["line_1_based"], 1)

    def test_duplicate_keys_bad_shape_drift_and_duplicate_selection_reject(self):
        malformed = self.packet("exact-field-deltas.json", {}, raw=b'{"field_changes":[],"field_changes":[]}')
        with self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate JSON key"):
            delta.read_effective_legacy_payload(self.chain([malformed]))
        malformed = self.packet("exact-field-deltas.json", {"field_changes": ["not a row"]})
        with self.assertRaises(delta.EditorialDeltaError): delta.read_effective_legacy_payload(self.chain([malformed]))
        ref = self.packet("exact-field-deltas.json", {"field_changes": []})
        chain = self.chain([ref])
        chain["effective_producer_outputs"].append(copy.deepcopy(ref))
        with self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate effective"):
            delta.read_effective_legacy_payload(chain)
        chain = self.chain([ref])
        (self.root / ref["path"]).write_bytes(b"changed after chain read")
        with self.assertRaises(delta.EditorialDeltaError): delta.read_effective_legacy_payload(chain)


if __name__ == "__main__":
    unittest.main()
