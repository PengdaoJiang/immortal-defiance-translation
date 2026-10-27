"""Pure ID/table planning: no responsibility validation or publication."""
from __future__ import annotations

import copy
import csv
import io
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline


class RenderingRowAllocationTests(unittest.TestCase):
    def setUp(self):
        self.schema = pipeline.NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]
        self.old = dict.fromkeys(self.schema, "")
        self.old.update(rendering_id="REND-000010", item_id="NOM-A", english_form="Old name",
                        status="approved", review_receipt_id="OLD-RECEIPT", notes="Old complete condition",
                        semantic_review="Old reason must not fill a new blank")
        self.alternative = {**self.old, "rendering_id": "REND-000011", "status": "rejected"}
        self.other = {**self.old, "rendering_id": "REND-000090", "item_id": "NOM-B", "status": "rejected"}
        self.raw = self.tsv([self.old, self.alternative, self.other])
        self.proposal = {"local_key": "LOCAL-A", "item_id": "NOM-A", "english_form": "New exact name",
                         "strategy": "semantic-calque", "status": "proposed",
                         "notes": "Only this referent; keep uncertainty",
                         "morphology_review": "Complete reviewed morphology",
                         "historical_selected_rendering_id": "REND-000010"}
        self.selections = {"NOM-A": {"selected_rendering_id": "REND-000010",
                                     "candidate_ids": ["REND-000010", "REND-000011"]}}

    def tsv(self, rows, *, ending="\n"):
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, delimiter="\t", lineterminator=ending)
        writer.writerow(self.schema)
        writer.writerows([[row[key] for key in self.schema] for row in rows])
        return stream.getvalue().encode()

    def allocate(self, **kwargs):
        return delta.allocate_rendering_rows(kwargs.get("raw", self.raw),
                                              kwargs.get("proposals", [self.proposal]),
                                              kwargs.get("selections", self.selections))

    def test_global_maximum_complete_fields_and_independent_old_rows(self):
        result = self.allocate()
        self.assertEqual(result["allocations"], {"LOCAL-A": "REND-000091"})
        self.assertEqual(result["changes"], [{"item_id": "NOM-A", "local_key": "LOCAL-A",
                         "historical_selected_rendering_id": "REND-000010", "rendering_id": "REND-000091"}])
        self.assertEqual(result["entries"][0][0], self.old)
        final = result["rendering_rows"]
        self.assertEqual(final["REND-000010"], {**self.old, "status": "shortlisted"})
        self.assertEqual(final["REND-000011"], self.alternative)
        self.assertEqual(final["REND-000090"], self.other)
        new = final["REND-000091"]
        self.assertEqual(set(new), set(self.schema))
        self.assertEqual(new["notes"], self.proposal["notes"])
        self.assertEqual(new["morphology_review"], self.proposal["morphology_review"])
        self.assertEqual(new["semantic_review"], "")
        self.assertEqual(new["review_receipt_id"], "")
        self.assertEqual([row["rendering_id"] for row in final.values()
                          if row["item_id"] == "NOM-A" and row["status"] == "approved"], ["REND-000091"])

    def test_pure_no_io_and_no_input_or_return_alias_mutation(self):
        before = copy.deepcopy((self.proposal, self.selections))
        with mock.patch.object(Path, "read_bytes", side_effect=AssertionError("unexpected read")), \
                mock.patch.object(Path, "write_bytes", side_effect=AssertionError("unexpected write")):
            result = self.allocate()
        self.assertEqual((self.proposal, self.selections), before)
        result["entries"][0][0]["notes"] = "mutated old view"
        self.assertEqual(result["rendering_rows"]["REND-000010"]["notes"], self.old["notes"])
        result["rendering_rows"]["REND-000091"]["notes"] = "mutated result"
        self.assertEqual(self.allocate()["rendering_rows"]["REND-000091"]["notes"], self.proposal["notes"])

    def test_original_header_and_unrelated_raw_lines_survive(self):
        raw = b"\xef\xbb\xbf" + self.tsv([self.old, self.alternative, self.other], ending="\r\n")
        result = self.allocate(raw=raw)
        header, *originals = raw.splitlines(keepends=True)
        self.assertTrue(result["table_bytes"].startswith(header))
        self.assertIn(originals[1] + originals[2], result["table_bytes"])
        self.assertEqual([entry[1] for entry in result["entries"]], originals)
        self.assertEqual(self.allocate(raw=raw, proposals=[], selections={})["table_bytes"], raw)

    def test_duplicate_malformed_or_exhausted_formal_ids_reject(self):
        for rows in ([self.old, self.old], [self.old, {**self.other, "rendering_id": "REND-x"}],
                     [self.old, self.alternative, {**self.other, "rendering_id": "REND-999999"}]):
            with self.subTest(rows=rows), self.assertRaises(delta.EditorialDeltaError):
                self.allocate(raw=self.tsv(rows))

    def test_complete_same_item_candidate_set_and_sole_approved_selection_required(self):
        for change in ({"candidate_ids": ["REND-000010"]},
                       {"candidate_ids": ["REND-000010", "REND-000010"]},
                       {"selected_rendering_id": "REND-000090"},
                       {"accepted": True}):
            selections = {"NOM-A": {**self.selections["NOM-A"], **change}}
            with self.subTest(change=change), self.assertRaises(delta.EditorialDeltaError):
                self.allocate(selections=selections)
        for status in ("approved", "shortlisted"):
            rows = ([self.old, {**self.alternative, "status": status}, self.other] if status == "approved"
                    else [{**self.old, "status": status}, self.alternative, self.other])
            with self.subTest(status=status), self.assertRaises(delta.EditorialDeltaError):
                self.allocate(raw=self.tsv(rows))
        with self.assertRaises(delta.EditorialDeltaError):
            self.allocate(proposals=[{**self.proposal, "historical_selected_rendering_id": "REND-000011"}])

    def test_proposals_cannot_supply_ids_receipts_unknown_fields_or_duplicate_choices(self):
        invalid = [{**self.proposal, **change} for change in (
            {"rendering_id": "REND-000091"}, {"review_receipt_id": "OLD-RECEIPT"},
            {"status": "approved"}, {"new_literary_field": "not silently discarded"},
            {"strategy": ""}, {"english_form": None}, {"item_id": "NOM-NEW"})]
        for proposal in invalid:
            with self.subTest(proposal=proposal), self.assertRaises(delta.EditorialDeltaError):
                self.allocate(proposals=[proposal])
        for second in (self.proposal, {**self.proposal, "local_key": "SECOND-SAME-ITEM"}):
            with self.assertRaises(delta.EditorialDeltaError):
                self.allocate(proposals=[self.proposal, second])

    def test_two_items_allocate_by_local_key_not_input_order(self):
        other = {**self.other, "status": "approved"}
        second = {**self.proposal, "local_key": "A-FIRST", "item_id": "NOM-B",
                  "historical_selected_rendering_id": "REND-000090"}
        selections = {**self.selections, "NOM-B": {"selected_rendering_id": "REND-000090",
                                                    "candidate_ids": ["REND-000090"]}}
        outputs = [self.allocate(raw=self.tsv([self.old, self.alternative, other]),
                                  proposals=rows, selections=selections)
                   for rows in ([self.proposal, second], [second, self.proposal])]
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(outputs[0]["allocations"], {"A-FIRST": "REND-000091", "LOCAL-A": "REND-000092"})

    def test_malformed_table_or_late_failure_never_changes_inputs(self):
        for raw in (b"wrong\theader\n", self.raw + b"short\trow\n", b"\xff"):
            with self.subTest(raw=raw[:20]), self.assertRaises(delta.EditorialDeltaError):
                self.allocate(raw=raw)
        second = {**self.proposal, "local_key": "ZZ-LAST", "item_id": "NOM-B"}
        proposals, selections = [self.proposal, second], copy.deepcopy(self.selections)
        before = copy.deepcopy((proposals, selections))
        with self.assertRaises(delta.EditorialDeltaError):
            self.allocate(proposals=proposals, selections=selections)
        self.assertEqual((proposals, selections), before)


if __name__ == "__main__":
    unittest.main()
