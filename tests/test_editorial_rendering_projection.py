"""Current rendering IDs are mechanical; frozen literary evidence stays intact."""
from __future__ import annotations

import copy
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline


class ReviewedRenderingProjectionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="rendering-projection-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.rendering_path = "data/nomenclature/rendering-candidates.tsv"
        self.carrier_path = "data/current-handoffs.jsonl"
        # Different names/locations from the real historical packet are valid.
        self.proposal_path = "evidence/scoped-names.jsonl"
        self.proposal = {
            "local_key": "CT-NAMES-NOM-001122", "item_id": "NOM-001122",
            "english_form": "Demonic Venerable of the Nine Heavens", "strategy": "semantic-calque",
            "status": "proposed", "review_receipt_id": "",
            "semantic_review": "Nine Heavens is title imagery, not a territorial claim.",
            "morphology_review": "Nine Heavens only when this person is the referent; preserve speaker and avatar conditions.",
            "historical_selected_rendering_id": "REND-005053", "notes": "Private candidate key; historical evidence remains."}
        self.schema = pipeline.NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]
        self.old = dict.fromkeys(self.schema, "")
        self.old.update(rendering_id="REND-005053", item_id="NOM-001122", english_form="Demonic Venerable Jiutian",
                        strategy="hybrid", status="approved", review_receipt_id="RCP-OLD-C", semantic_review="old exact reason")
        self.other = {**self.old, "rendering_id": "REND-006985", "item_id": "NOM-009999", "status": "rejected"}
        owner = dict.fromkeys(pipeline.TERMBASE_TABLE_SCHEMAS["entities"], "")
        owner.update(entity_id="ENT-0522", en_preferred=self.proposal["english_form"])
        self.owner = owner
        frozen = {"rendering_id": "REND-005053", "english_form": "Demonic Venerable Jiutian"}
        self.carrier = {"item_id": "NOM-001122", "rendering_id": "REND-005053",
                        "proposed_main": self.proposal["english_form"], "strategy": "semantic-calque",
                        "conditions": ["rumor", "not a claim of identity"],
                        "effective_sources": {"effective_A": {"path": "historical/A.md"}},
                        "frozen_P_payloads": [{"raw_frozen_P_record": frozen}]}
        self.item = {"item_id": "NOM-001122", "selected_rendering_id": "REND-005053",
                     "item_subject_sha256": "historical-subject-not-rewritten",
                     "n3_rendering_design": {"candidate_ids": ["REND-005053"], "selected_rendering_id": "REND-005053",
                         "cultural_transfer_successor": {"current_candidate_local_key": self.proposal["local_key"], "use_policy": "only this referent"}},
                     "n4_system_review": {"canonical_rendering": self.proposal["english_form"]},
                     "exact_current_projection": {
                         "selection": {"item_id": "NOM-001122", "rendering_id": "REND-005053",
                             "english_main": self.proposal["english_form"], "raw_selected_expression": self.proposal["english_form"],
                             "selection_locator": "historical/P.md:148", "effective_A_path": "historical/A.md",
                             "conditional_limit": "no new cultural identity"},
                         "promotion": {"owner_rows": [owner]}, "rendering_candidates": [copy.deepcopy(self.old)],
                         "english_precedents": [{"precedent_id": "ENPR-000001", "status": "unchanged"}]},
                     "effective_inherited_literary_chain": {"original_P": "/root/old_p", "selected_english_main": "Demonic Venerable Jiutian"},
                     "actual_uses": {"exact_scope_handoff_asset": self.carrier_path,
                         "current_cultural_transfer_successor": {"local_use_keys": [f"USE-{i}" for i in range(95)], "conditions": "complete"}}}
        self.raw_files = {}
        for folder, schemas in (("termbase", pipeline.TERMBASE_TABLE_SCHEMAS), ("nomenclature", pipeline.NOMENCLATURE_TABLE_SCHEMAS)):
            for name, schema in schemas.items():
                rows = [self.old, self.other] if name == "rendering-candidates" else [owner] if name == "entities" else []
                if name == "english-precedents":
                    rows = [{**dict.fromkeys(schema, ""), "precedent_id": "ENPR-000001", "item_id": "NOM-001122", "status": "excluded"}]
                self.raw_files[f"data/{folder}/{name}.tsv"] = self.tsv(schema, rows)
        self.raw_files[self.carrier_path] = delta._encoded(self.carrier) + b"\n"
        self.view = self.view_for(self.raw_files, "current")
        binding = {"path": self.carrier_path, "sha256": delta._sha(self.raw_files[self.carrier_path]), "bytes": len(self.raw_files[self.carrier_path])}
        self.items = [{"item_id": "NOM-001122", "item_record": copy.deepcopy(self.item), "bindings": [copy.deepcopy(binding)], "batch_id": "PERSONS"},
                      {"item_id": "NOM-009999", "item_record": {"item_id": "NOM-009999", "unchanged": {"conditions": ["original"]}},
                       "bindings": [copy.deepcopy(binding)], "batch_id": "UNCHANGED"}]
        self.lock_proposals([self.proposal])

    @staticmethod
    def tsv(schema, rows):
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(schema)
        writer.writerows([[row[key] for key in schema] for row in rows])
        return stream.getvalue().encode()

    def view_for(self, files, prefix):
        refs = []
        for index, (logical, raw) in enumerate(files.items()):
            storage = f"{prefix}/{index}.blob"
            path = self.root / storage
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            refs.append({"path": logical, "storage_path": storage, "sha256": delta._sha(raw)})
        return delta.PinnedEditorialView(self.root, refs)

    def lock_proposals(self, proposals):
        files = {self.proposal_path: b"".join(delta._encoded(row) + b"\n" for row in proposals),
                 "evidence/P.txt": b"complete P", "evidence/C.txt": b"complete C", "evidence/A.txt": b"complete A; conditional scope retained"}
        refs = {name: {"path": name, "sha256": delta._sha(raw), "bytes": len(raw)} for name, raw in files.items()}
        self.chain = {"evidence_view": self.view_for(files, "evidence"),
                      "recorded_task_ids": ["/root/producer", "/root/counter", "/root/adjudicator"],
                      "scope": list(dict.fromkeys(row["item_id"] for row in proposals)),
                      "reports": [refs[f"evidence/{role}.txt"] for role in ("P", "C", "A")],
                      "producer_outputs": [refs[self.proposal_path], refs["evidence/P.txt"]]}

    def lock_document(self, document):
        name = "evidence/reviewed-packet.json"
        raw = delta._encoded(document)
        files = {name: raw, "evidence/P.txt": b"complete P", "evidence/C.txt": b"complete C", "evidence/A.txt": b"complete A"}
        refs = {path: {"path": path, "sha256": delta._sha(value)} for path, value in files.items()}
        self.chain = {"evidence_view": self.view_for(files, "envelopes"),
                      "recorded_task_ids": ["/root/producer", "/root/counter", "/root/adjudicator"],
                      "scope": [item["item_id"] for item in self.items],
                      "reports": [refs[f"evidence/{role}.txt"] for role in ("P", "C", "A")],
                      "producer_outputs": [refs[name], refs["evidence/P.txt"]]}
        def envelope(row, pointer, item_id="NOM-001122"):
            return {"row": copy.deepcopy(row), "item_id": item_id, "origin": {**refs[name], "pointer": pointer}}
        return envelope

    def project(self, **kwargs):
        return delta.project_reviewed_rendering_candidates(self.view, self.items, [self.proposal], self.chain,
                                                           proposed_path=self.proposal_path, **kwargs)

    def test_real_personal_six_shape_is_consistent_without_rewriting_evidence_or_uses(self):
        before = copy.deepcopy(self.items)
        result = self.project()
        self.assertEqual(result["allocations"], {"CT-NAMES-NOM-001122": "REND-006986"})
        self.assertTrue(result["candidate_only"])
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])
        current = result["item_bindings"][0]["item_record"]
        self.assertEqual(current["selected_rendering_id"], "REND-006986")
        self.assertEqual(current["n3_rendering_design"]["candidate_ids"], ["REND-005053", "REND-006986"])
        self.assertEqual(current["n3_rendering_design"]["selected_rendering_id"], "REND-006986")
        self.assertEqual(current["exact_current_projection"]["selection"]["rendering_id"], "REND-006986")
        self.assertEqual(current["exact_current_projection"]["selection"]["effective_A_path"], "evidence/A.txt")
        self.assertEqual(current["current_rendering_selection_chain"]["recorded_task_ids"], self.chain["recorded_task_ids"])
        for key in ("item_subject_sha256", "actual_uses", "effective_inherited_literary_chain"):
            self.assertEqual(current[key], before[0]["item_record"][key])
        self.assertEqual(result["item_bindings"][1]["item_record"], before[1]["item_record"])
        records = list(csv.DictReader(io.StringIO(result["files"][self.rendering_path].decode()), delimiter="\t"))
        self.assertEqual(records[0], {**self.old, "status": "shortlisted"})
        self.assertEqual(records[1], self.other)
        self.assertEqual(records[2]["review_receipt_id"], "")
        self.assertEqual(records[2]["register"], "")
        self.assertEqual(records[2]["semantic_review"], self.proposal["semantic_review"])
        self.assertEqual(records[2]["morphology_review"], self.proposal["morphology_review"])
        carrier = json.loads(result["files"][self.carrier_path])
        self.assertEqual(carrier["rendering_id"], "REND-006986")
        for key in ("frozen_P_payloads", "effective_sources", "conditions"):
            self.assertEqual(carrier[key], self.carrier[key])
        for binding in result["item_bindings"]:
            self.assertEqual(binding["bindings"][0]["sha256"], delta._sha(result["files"][self.carrier_path]))
        self.assertEqual(self.items, before)
        self.assertEqual(self.view.read_bytes(self.rendering_path), self.raw_files[self.rendering_path])

    def test_prepared_bytes_take_precedence_and_other_files_survive(self):
        carrier = {**self.carrier, "other_exact_field_edit": "already reviewed"}
        supplied = {self.carrier_path: delta._encoded(carrier) + b"\n", "data/new-use.jsonl": b'{"local_use_key":"u"}\n'}
        result = self.project(current_files=supplied)
        self.assertEqual(json.loads(result["files"][self.carrier_path])["other_exact_field_edit"], "already reviewed")
        self.assertEqual(result["files"]["data/new-use.jsonl"], supplied["data/new-use.jsonl"])
        self.assertEqual(json.loads(supplied[self.carrier_path])["rendering_id"], "REND-005053")

    def test_locked_source_content_not_basename_and_no_acceptance_boolean(self):
        result = delta.project_reviewed_rendering_candidates(self.view, self.items, [self.proposal], self.chain)
        self.assertEqual(result["allocations"][self.proposal["local_key"]], "REND-006986")
        self.chain["accepted"] = True
        self.chain["reports"][1]["sha256"] = "0" * 64
        with self.assertRaises(delta.EditorialDeltaError):
            self.project()

    def test_payload_must_be_complete_and_exact(self):
        for change in ({"semantic_review": "unreviewed reason"}, {"local_key": "another-key"}):
            with self.subTest(change=change), self.assertRaises(delta.EditorialDeltaError):
                delta.project_reviewed_rendering_candidates(self.view, self.items, [{**self.proposal, **change}], self.chain,
                                                            proposed_path=self.proposal_path)
        with self.assertRaises(delta.EditorialDeltaError):
            delta.project_reviewed_rendering_candidates(self.view, self.items, [self.proposal], self.chain,
                                                        proposed_path="../escape.jsonl")

    def test_missing_distinct_roles_scope_and_binding_rejected(self):
        for mutation in (lambda c: c["recorded_task_ids"].__setitem__(1, "/root/producer"),
                         lambda c: c.__setitem__("scope", []),
                         lambda c: c["reports"][2].__setitem__("path", "evidence/unbound.txt")):
            self.lock_proposals([self.proposal])
            mutation(self.chain)
            with self.assertRaises(delta.EditorialDeltaError):
                self.project()

    def test_id_conflicts_and_exhaustion_fail_closed(self):
        for rows in ([self.old, self.old], [self.old, {**self.other, "rendering_id": "REND-x"}],
                     [self.old, {**self.other, "rendering_id": "REND-999999"}]):
            with self.subTest(rows=rows), self.assertRaises(delta.EditorialDeltaError):
                self.project(current_files={self.rendering_path: self.tsv(self.schema, rows)})

    def test_candidate_duplicates_unknown_fields_and_old_id_rejected(self):
        for proposal in ({**self.proposal, "historical_selected_rendering_id": "REND-006985"},
                         {**self.proposal, "new_literary_field": "cannot silently drop"},
                         {**self.proposal, "review_receipt_id": "RCP-OLD-C"}):
            self.lock_proposals([proposal])
            with self.assertRaises(delta.EditorialDeltaError):
                delta.project_reviewed_rendering_candidates(self.view, self.items, [proposal], self.chain)
        self.lock_proposals([self.proposal, self.proposal])
        with self.assertRaises(delta.EditorialDeltaError):
            delta.project_reviewed_rendering_candidates(self.view, self.items, [self.proposal, self.proposal], self.chain)

    def test_current_selection_owner_and_carrier_conflicts_rejected(self):
        original = copy.deepcopy(self.items)
        for mutation in (lambda item: item.__setitem__("selected_rendering_id", "REND-000001"),
                         lambda item: item["n3_rendering_design"].__setitem__("candidate_ids", []),
                         lambda item: item["exact_current_projection"]["selection"].__setitem__("english_main", "old"),
                         lambda item: item["exact_current_projection"]["promotion"]["owner_rows"][0].__setitem__("en_preferred", "old")):
            self.items = copy.deepcopy(original)
            mutation(self.items[0]["item_record"])
            with self.assertRaises(delta.EditorialDeltaError):
                self.project()
        self.items = original
        bad_carrier = {**self.carrier, "rendering_id": "REND-000001"}
        with self.assertRaises(delta.EditorialDeltaError):
            self.project(current_files={self.carrier_path: delta._encoded(bad_carrier) + b"\n"})
        bad_owner = {**self.owner, "en_preferred": "old"}
        with self.assertRaises(delta.EditorialDeltaError):
            self.project(current_files={"data/termbase/entities.tsv": self.tsv(pipeline.TERMBASE_TABLE_SCHEMAS["entities"], [bad_owner])})

    def test_invalid_header_width_paths_and_missing_bound_file_rejected(self):
        for files in ({self.rendering_path: b"rendering_id\titem_id\n"},
                      {self.rendering_path: self.raw_files[self.rendering_path] + b"short\trow\n"},
                      {"../escape.tsv": b""}, {"DATA/x.tsv": b"", "data/x.tsv": b""}):
            with self.subTest(files=files), self.assertRaises(delta.EditorialDeltaError):
                self.project(current_files=files)
        self.view = self.view_for({self.carrier_path: self.raw_files[self.carrier_path]}, "incomplete")
        with self.assertRaises(delta.EditorialDeltaError):
            self.project()

    def test_zero_change_is_copied_and_cannot_grant_acceptance(self):
        result = delta.project_reviewed_rendering_candidates(self.view, self.items, [], self.chain)
        self.assertEqual(result["item_bindings"], self.items)
        self.assertEqual(result["allocations"], {})
        self.assertEqual(result["files"], {})
        self.assertFalse(result["formal_acceptance"])
        result["item_bindings"][0]["item_record"].clear()
        self.assertEqual(self.items[0]["item_record"], self.item)

    def test_multiple_candidates_allocate_by_local_key_not_packet_order(self):
        second = {**self.proposal, "local_key": "A-FIRST", "item_id": "NOM-000001",
                  "historical_selected_rendering_id": "REND-000007", "english_form": "Another Reviewed Name"}
        old = {**self.old, "item_id": second["item_id"], "rendering_id": "REND-000007"}
        owner = {**self.owner, "entity_id": "ENT-0001", "en_preferred": second["english_form"]}
        item = copy.deepcopy(self.item)
        item.update(item_id=second["item_id"], selected_rendering_id="REND-000007")
        item["n3_rendering_design"].update(candidate_ids=["REND-000007"], selected_rendering_id="REND-000007")
        item["n3_rendering_design"]["cultural_transfer_successor"]["current_candidate_local_key"] = second["local_key"]
        item["n4_system_review"]["canonical_rendering"] = second["english_form"]
        item["exact_current_projection"]["selection"].update(item_id=second["item_id"], rendering_id="REND-000007",
                                                             english_main=second["english_form"], raw_selected_expression=second["english_form"])
        item["exact_current_projection"]["promotion"]["owner_rows"] = [owner]
        item["exact_current_projection"]["rendering_candidates"] = [old]
        self.items.append({"item_id": second["item_id"], "item_record": item, "bindings": copy.deepcopy(self.items[0]["bindings"])})
        carrier = {**self.carrier, "item_id": second["item_id"], "rendering_id": "REND-000007", "proposed_main": second["english_form"]}
        files = {self.rendering_path: self.tsv(self.schema, [self.old, self.other, old]),
                 "data/termbase/entities.tsv": self.tsv(pipeline.TERMBASE_TABLE_SCHEMAS["entities"], [self.owner, owner]),
                 self.carrier_path: self.raw_files[self.carrier_path] + delta._encoded(carrier) + b"\n"}
        outputs = []
        for proposals in ([self.proposal, second], [second, self.proposal]):
            self.lock_proposals(proposals)
            outputs.append(delta.project_reviewed_rendering_candidates(self.view, self.items, proposals, self.chain,
                                                                        current_files=files, proposed_path=self.proposal_path))
        self.assertEqual(outputs[0]["allocations"], {"A-FIRST": "REND-006986", self.proposal["local_key"]: "REND-006987"})
        self.assertEqual(outputs[0]["allocations"], outputs[1]["allocations"])
        self.assertEqual(outputs[0]["files"][self.rendering_path], outputs[1]["files"][self.rendering_path])

    def test_carrier_identity_must_be_unique_and_current_binding_explicit(self):
        with self.assertRaises(delta.EditorialDeltaError):
            self.project(current_files={self.carrier_path: self.raw_files[self.carrier_path] * 2})
        self.items[0]["bindings"] = []
        with self.assertRaises(delta.EditorialDeltaError):
            self.project()

    def test_three_realms_nested_candidate_and_complete_precedent_are_preserved(self):
        candidate = {key: value for key, value in self.proposal.items() if key not in {"item_id", "historical_selected_rendering_id"}}
        precedent = {"local_key": "CT-ENPR-NESTED", "item_id": "NOM-001122", "english_form": candidate["english_form"],
                     "evidence_type": "analytical-equivalent", "status": "recorded", "source_local_keys": ["DILA", "SEP"],
                     "sense_scope": "Culture component only; full compound is the producer's design.",
                     "cultural_assumptions": "Literary reuse is not doctrinal identity.", "risks": "Preserve source voice.",
                     "notes": "Original source/precedent IDs unallocated."}
        envelope = self.lock_document({"items": [{"item_id": "NOM-001122", "proposed_rendering": candidate,
                                                   "proposed_english_precedent": precedent}]})
        result = delta.project_reviewed_rendering_candidates(self.view, self.items,
            [envelope(candidate, "/items/0/proposed_rendering")], self.chain,
            precedent_rows=[envelope(precedent, "/items/0/proposed_english_precedent")])
        self.assertEqual(result["allocations"][candidate["local_key"]], "REND-006986")
        self.assertEqual(result["precedent_allocations"], {"CT-ENPR-NESTED": "ENPR-000002"})
        item = result["item_bindings"][0]["item_record"]
        self.assertEqual(item["current_rendering_selection_chain"]["reviewed_candidate"], candidate)
        self.assertEqual(item["current_english_precedent_chains"][0]["reviewed_candidate"], precedent)
        self.assertEqual(item["exact_current_projection"]["english_precedents"][:-1], self.item["exact_current_projection"]["english_precedents"])
        row = item["exact_current_projection"]["english_precedents"][-1]
        self.assertEqual(row["sense_scope"], precedent["sense_scope"])
        self.assertEqual(row["source_id"], "")
        self.assertEqual(row["locator"], "evidence/reviewed-packet.json#/items/0/proposed_english_precedent")
        self.assertFalse(result["formal_acceptance"])

    def test_void_and_heavenly_null_transition_preserves_alternatives_and_local_key(self):
        candidate = {key: value for key, value in self.proposal.items() if key != "historical_selected_rendering_id"}
        candidate["competitive_alternatives"] = "The alternative remains defensible; this scope chooses the explicit current name."
        envelope = self.lock_document({"new_rendering_records": [candidate]})
        item = self.items[0]["item_record"]
        item["selected_rendering_id"] = None
        item["n3_rendering_design"]["selected_rendering_id"] = None
        item["n3_rendering_design"]["current_cultural_transfer"] = {"current_local_key": candidate["local_key"], "alternatives": candidate["competitive_alternatives"]}
        selection = item["exact_current_projection"]["selection"]
        selection.update(rendering_id=None, current_local_candidate_key=candidate["local_key"], effective_A_path=None)
        result = delta.project_reviewed_rendering_candidates(self.view, self.items,
            [envelope(candidate, "/new_rendering_records/0")], self.chain)
        current = result["item_bindings"][0]["item_record"]
        self.assertEqual(current["selected_rendering_id"], "REND-006986")
        self.assertEqual(current["n3_rendering_design"]["current_cultural_transfer"], item["n3_rendering_design"]["current_cultural_transfer"])
        self.assertEqual(current["current_rendering_selection_chain"]["reviewed_candidate"], candidate)
        self.assertEqual(current["exact_current_projection"]["selection"]["effective_A_path"], "evidence/A.txt")
        selection["current_local_candidate_key"] = "wrong-key"
        with self.assertRaises(delta.EditorialDeltaError):
            delta.project_reviewed_rendering_candidates(self.view, self.items, [envelope(candidate, "/new_rendering_records/0")], self.chain)

    def test_precedent_aliases_and_unchanged_rendering_only_registration(self):
        for aliases in ({"evidence_type": "attested", "limits": "Only the component, not the fictional mechanism."},
                        {"correspondence_type": "analytical-equivalent", "scope": "Fictional whole name is not externally attested."}):
            precedent = {"local_key": "CT-ENPR", "item_id": "NOM-001122", "english_form": "a recorded correspondence",
                         "status": "proposed", "source_local_keys": ["ORIGINAL-SOURCE"], "review_receipt_id": "", **aliases}
            envelope = self.lock_document({"new_english_precedents": [precedent]})
            result = delta.project_reviewed_rendering_candidates(self.view, self.items, [], self.chain,
                precedent_rows=[envelope(precedent, "/new_english_precedents/0")])
            self.assertEqual(result["allocations"], {})
            self.assertNotIn(self.rendering_path, result["files"])
            current = result["item_bindings"][0]["item_record"]
            self.assertEqual(current["selected_rendering_id"], "REND-005053")
            row = current["exact_current_projection"]["english_precedents"][-1]
            self.assertEqual(row["evidence_type"], aliases.get("evidence_type", aliases.get("correspondence_type")))
            self.assertEqual(row["sense_scope"], aliases.get("limits", aliases.get("scope")))
            self.assertEqual(row["status"], "recorded")
            self.assertEqual(current["current_english_precedent_chains"][0]["reviewed_candidate"], precedent)

    def test_envelope_rejects_changed_row_wrong_origin_and_invented_enclosing_identity(self):
        candidate = {key: value for key, value in self.proposal.items() if key != "item_id"}
        make = self.lock_document({"items": [{"item_id": "NOM-001122", "proposed_rendering": candidate}]})
        good = make(candidate, "/items/0/proposed_rendering")
        for change in (lambda value: value["row"].__setitem__("semantic_review", "not locked"),
                       lambda value: value.__setitem__("item_id", "NOM-009999"),
                       lambda value: value["origin"].__setitem__("sha256", "0" * 64),
                       lambda value: value["origin"].__setitem__("pointer", "/items/01/proposed_rendering"),
                       lambda value: value["origin"].__setitem__("path", "../escaped.json")):
            value = copy.deepcopy(good)
            change(value)
            with self.assertRaises(delta.EditorialDeltaError):
                delta.project_reviewed_rendering_candidates(self.view, self.items, [value], self.chain)

    def test_current_use_local_keys_close_ids_without_mutating_frozen_or_prior_rows(self):
        path = "data/active-uses.jsonl"
        prior = {"current_projection": {"current_rendering_local_key": "PRIOR-PACKAGE", "standard_rendering_id": "REND-006985"}}
        original = {"current_projection": {"standard_rendering_id": "REND-005053", "associated_rendering_ids": ["REND-005053"]},
                    "raw_source": {"rendering_id": "REND-005053"}, "full_exact_use_record": {"conditions": "unchanged speaker"}}
        raw = delta._encoded(prior) + b"\n" + delta._encoded(original) + b"\n"
        self.view = self.view_for({**self.raw_files, path: raw}, "use-current")
        current = copy.deepcopy(original)
        current["current_projection"].update(standard_rendering_id=None, associated_rendering_ids=[], current_rendering_local_key=self.proposal["local_key"])
        result = self.project(current_files={path: delta._encoded(prior) + b"\n" + delta._encoded(current) + b"\n"})
        lines = result["files"][path].splitlines()
        self.assertEqual(lines[0], delta._encoded(prior))
        row = json.loads(lines[1])
        self.assertEqual(row["current_projection"]["standard_rendering_id"], "REND-006986")
        self.assertEqual(row["current_projection"]["associated_rendering_ids"], ["REND-006986"])
        self.assertEqual(row["raw_source"], original["raw_source"])
        self.assertEqual(row["full_exact_use_record"], original["full_exact_use_record"])
        self.assertNotIn("reviewed_candidate", row["current_projection"]["current_rendering_selection_chains"][0])

    def reviewed_use_fixture(self, *, multiple=False):
        key = "PENDING:NOM-001122:Reviewed-Name"
        self.proposal["local_key"] = key
        self.items[0]["item_record"]["n3_rendering_design"]["cultural_transfer_successor"]["current_candidate_local_key"] = key
        self.lock_proposals([self.proposal])
        after = {"direct_item_ids": ["NOM-001122"], "linked_item_ids": ["NOM-001122"], "packages": ["persons"],
                 "current_item_id": "NOM-001122", "standard_rendering_id": key,
                 "selected_english_main": self.proposal["english_form"], "associated_item_ids": ["NOM-001122"],
                 "associated_rendering_ids": [key], "associated_english_mains": [self.proposal["english_form"]],
                 "spans": [{"item_id": "NOM-001122", "english": self.proposal["english_form"], "rendering_id": key,
                            "start": 2, "end": 4, "text": "原文", "condition": "speaker remains uncertain"},
                           {"item_id": "NOM-001122", "english": self.proposal["english_form"], "start": 6, "end": 8}]}
        if multiple:
            self.other.update(status="approved", english_form="Existing Commandery")
            self.items[1]["item_record"]["selected_rendering_id"] = self.other["rendering_id"]
            self.raw_files[self.rendering_path] = self.tsv(self.schema, [self.old, self.other])
            for field in ("direct_item_ids", "linked_item_ids", "associated_item_ids"):
                after[field].append("NOM-009999")
            after["associated_rendering_ids"].append(self.other["rendering_id"])
            after["associated_english_mains"].append(self.other["english_form"])
            after["packages"].append("places")
            for field in ("current_item_id", "standard_rendering_id", "selected_english_main"):
                after[field] = ""
            after["spans"].append({"item_id": "NOM-009999", "english": self.other["english_form"],
                                   "rendering_id": self.other["rendering_id"], "start": 10, "end": 13})
        reviewed = {"source_key_sha256": "A" * 64, "anchor": "SU-LOCKED-P0001", "critical_sha256": "B" * 64,
                    "before": {"old_identity": "preserve original evidence"}, "after": copy.deepcopy(after),
                    "reason": "The already-reviewed source occurrence has this exact referent.",
                    "preserve": "Original raw text, source relationships and conditions remain."}
        path, source = "data/astral-current.jsonl", "evidence/exact-use-delta.jsonl"
        raw = b"\n" + delta._encoded(reviewed) + b"\r\n"
        evidence_files = {name: self.chain["evidence_view"].read_bytes(name) for name in self.chain["evidence_view"].paths}
        self.chain["evidence_view"] = self.view_for({**evidence_files, source: raw}, "reviewed-use-evidence")
        origin = {"path": source, "sha256": delta._sha(raw), "line_1_based": 2}
        self.chain["effective_producer_outputs"] = [*self.chain["producer_outputs"],
                                                    {"path": source, "sha256": origin["sha256"]}]
        association = {field: copy.deepcopy(after[field]) for field in ("direct_item_ids", "linked_item_ids", "packages")}
        association.update(source_key_sha256=reviewed["source_key_sha256"], source_tuple=["unchanged", 4])
        projection = {("item_id" if field == "current_item_id" else field): copy.deepcopy(after[field])
                      for field in ("current_item_id", "standard_rendering_id", "selected_english_main", "associated_item_ids",
                                    "associated_rendering_ids", "associated_english_mains")}
        projection["payload"] = {"current_literary_record": {"item_id": "old-owner", "producer_choice": "old choice"},
                                 "source_record": {"anchor": reviewed["anchor"], "condition": "unchanged source reading"}}
        projection["current_reviewed_use"] = {"reviewed_delta": copy.deepcopy(reviewed),
                                             "rendering_local_keys": {"NOM-001122": key}, "origin": origin}
        record = {"association": association, "current_projection": projection,
                  "raw_source": {"selected_rendering_id": "REND-005053"}, "history": {"local_key": key}}
        self.view = self.view_for({**self.raw_files, path: b'{"unrelated": "keep spacing"}\r\n'}, "reviewed-use-current")
        return path, record, reviewed

    def test_reviewed_use_resolves_only_current_ids_and_keeps_locked_delta_and_old_payload(self):
        path, record, reviewed = self.reviewed_use_fixture()
        before = copy.deepcopy(record)
        prefix = self.view.read_bytes(path)
        result = self.project(current_files={path: prefix + delta._encoded(record) + b"\r\n"})
        self.assertTrue(result["files"][path].startswith(prefix))
        current = delta._json(result["files"][path].splitlines()[1])
        projection, old_projection = current["current_projection"], before["current_projection"]
        overlay = projection["current_reviewed_use"]
        for field in ("reviewed_delta", "rendering_local_keys", "origin"):
            self.assertEqual(overlay[field], old_projection["current_reviewed_use"][field])
        self.assertEqual(overlay["rendering_allocations"], {self.proposal["local_key"]: "REND-006986"})
        self.assertEqual(projection["standard_rendering_id"], "REND-006986")
        self.assertEqual(projection["associated_rendering_ids"], ["REND-006986"])
        expected = copy.deepcopy(reviewed["after"])
        expected.update(standard_rendering_id="REND-006986", associated_rendering_ids=["REND-006986"])
        expected["spans"][0]["rendering_id"] = "REND-006986"
        self.assertEqual(overlay["resolved_after"], expected)
        self.assertNotIn("rendering_id", overlay["resolved_after"]["spans"][1])
        self.assertEqual(projection["payload"], old_projection["payload"])
        self.assertEqual(projection["current_rendering_selection_chains"][0]["recorded_task_ids"], self.chain["recorded_task_ids"])
        self.assertNotIn("reviewed_candidate", projection["current_rendering_selection_chains"][0])
        for field in ("association", "raw_source", "history"):
            self.assertEqual(current[field], before[field])
        self.assertEqual(record, before)
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])

    def test_reviewed_multi_use_keeps_empty_standard_and_inherited_selection(self):
        path, record, reviewed = self.reviewed_use_fixture(multiple=True)
        result = self.project(current_files={path: delta._encoded(record) + b"\n"})
        projection = delta._json(result["files"][path])["current_projection"]
        overlay = projection["current_reviewed_use"]
        self.assertEqual(projection["standard_rendering_id"], "")
        self.assertEqual(projection["associated_rendering_ids"], ["REND-006986", "REND-006985"])
        self.assertEqual(overlay["resolved_after"]["standard_rendering_id"], "")
        self.assertEqual(overlay["resolved_after"]["spans"][2], reviewed["after"]["spans"][2])
        self.assertEqual(overlay["reviewed_delta"], reviewed)
        self.assertEqual(len(projection["current_rendering_selection_chains"]), 1)

    def test_reviewed_use_refuses_unknown_shape_or_unlocked_origin_and_changed_original(self):
        path, record, _ = self.reviewed_use_fixture()
        for mutate in (lambda o: o.__setitem__("reviewed_naming", o.pop("reviewed_delta")),
                       lambda o: o["reviewed_delta"].__setitem__("reason", "unreviewed"),
                       lambda o: o["origin"].__setitem__("path", "unbound.jsonl"),
                       lambda o: o["origin"].__setitem__("sha256", "0" * 64),
                       lambda o: o["origin"].__setitem__("line_1_based", 3),
                       lambda o: o["origin"].__setitem__("line_1_based", True),
                       lambda o: o["rendering_local_keys"].clear(),
                       lambda o: o["rendering_local_keys"].__setitem__("NOM-009999", self.proposal["local_key"])):
            row = copy.deepcopy(record)
            mutate(row["current_projection"]["current_reviewed_use"])
            with self.subTest(mutation=mutate), self.assertRaises(delta.EditorialDeltaError):
                self.project(current_files={path: delta._encoded(row) + b"\n"})

    def test_reviewed_use_refuses_stale_current_relations_or_unresolved_allocations(self):
        path, record, _ = self.reviewed_use_fixture(multiple=True)
        for mutate in (lambda r: r["association"].__setitem__("source_key_sha256", "C" * 64),
                       lambda r: r["association"].__setitem__("direct_item_ids", ["NOM-009999"]),
                       lambda r: r["current_projection"].__setitem__("associated_rendering_ids", ["REND-005053"]),
                       lambda r: r["current_projection"].__setitem__("standard_rendering_id", None),
                       lambda r: r["current_projection"].__setitem__("associated_english_mains", ["unreviewed name"])):
            row = copy.deepcopy(record)
            mutate(row)
            with self.subTest(mutation=mutate), self.assertRaisesRegex(delta.EditorialDeltaError, "after relation"):
                self.project(current_files={path: delta._encoded(row) + b"\n"})
        self.items[1]["item_record"]["selected_rendering_id"] = "REND-000001"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "effective item selection"):
            self.project(current_files={path: delta._encoded(record) + b"\n"})
        self.items[1]["item_record"]["selected_rendering_id"] = "REND-006985"
        self.proposal["local_key"] = "PENDING:NOM-001122:different"
        self.items[0]["item_record"]["n3_rendering_design"]["cultural_transfer_successor"]["current_candidate_local_key"] = self.proposal["local_key"]
        self.lock_proposals([self.proposal])
        # Retain the exact use evidence while replacing only candidate evidence.
        old_origin = record["current_projection"]["current_reviewed_use"]["origin"]
        reviewed = record["current_projection"]["current_reviewed_use"]["reviewed_delta"]
        evidence_files = {name: self.chain["evidence_view"].read_bytes(name) for name in self.chain["evidence_view"].paths}
        evidence_files[old_origin["path"]] = b"\n" + delta._encoded(reviewed) + b"\r\n"
        self.chain["evidence_view"] = self.view_for(evidence_files, "unresolved-evidence")
        self.chain["effective_producer_outputs"] = [*self.chain["producer_outputs"],
                                                    {key: old_origin[key] for key in ("path", "sha256")}]
        with self.assertRaisesRegex(delta.EditorialDeltaError, "unresolved rendering local key"):
            self.project(current_files={path: delta._encoded(record) + b"\n"})

    def attach_complete_use_review(self, record):
        overlay = record["current_projection"]["current_reviewed_use"]
        key = record["association"]["source_key_sha256"]
        anchor = record["current_projection"]["payload"]["source_record"]["anchor"]
        review_path = "evidence/complete-use-review.md"
        raw = ("Original review conditions: quotation, speaker, no identity merger.\r\n"
               f"| {anchor} | {key} | Preserve the exact referent and narrative uncertainty. |\r\n").encode()
        files = {name: self.chain["evidence_view"].read_bytes(name) for name in self.chain["evidence_view"].paths}
        self.chain["evidence_view"] = self.view_for({**files, review_path: raw}, "complete-review")
        ref = {"path": review_path, "sha256": delta._sha(raw)}
        self.chain["effective_producer_outputs"] = [*self.chain.get("effective_producer_outputs", self.chain["producer_outputs"]), ref]
        overlay["use_review_origin"] = {**ref, "line_1_based": 2}
        overlay["adjudication_origin"] = {key: self.chain["reports"][2][key] for key in ("path", "sha256")}

    def test_routed_use_keeps_complete_review_and_adjudication_origins(self):
        path, record, _ = self.reviewed_use_fixture()
        self.attach_complete_use_review(record)
        result = self.project(current_files={path: delta._encoded(record) + b"\n"})
        actual = delta._json(result["files"][path])["current_projection"]["current_reviewed_use"]
        for key, value in record["current_projection"]["current_reviewed_use"].items():
            self.assertEqual(actual[key], value)
        self.assertEqual(actual["resolved_after"]["standard_rendering_id"], "REND-006986")
        for mutate in (lambda o: o["use_review_origin"].__setitem__("line_1_based", 1),
                       lambda o: o["use_review_origin"].__setitem__("sha256", "0" * 64),
                       lambda o: o["adjudication_origin"].__setitem__("path", "evidence/C.txt"),
                       lambda o: o.pop("adjudication_origin")):
            current = copy.deepcopy(record)
            mutate(current["current_projection"]["current_reviewed_use"])
            with self.subTest(mutation=mutate), self.assertRaises(delta.EditorialDeltaError):
                self.project(current_files={path: delta._encoded(current) + b"\n"})

    def retained_naming_use_fixture(self):
        envelope, naming = self.naming_envelope()
        source_key, anchor = "C" * 64, "SU-LOCKED-P0016"
        main, local = naming["after"]["english_main"], naming["after"]["selected_rendering_id"]
        paragraph = {"path": "build/manifests/paragraphs.jsonl", "sha256": "D" * 64,
                     "paragraph_id": anchor, "critical_sha256": "E" * 64}
        self.chain["producer_input_files"] = [{key: paragraph[key] for key in ("path", "sha256")}]
        record = {"association": {"source_key_sha256": source_key, "direct_item_ids": ["NOM-001122"],
                                  "linked_item_ids": ["NOM-001122"], "packages": ["original-package"], "conditions": "original"},
                  "current_projection": {"item_id": "NOM-001122", "associated_item_ids": ["NOM-001122"],
                      "standard_rendering_id": local, "associated_rendering_ids": [local],
                      "selected_english_main": main, "associated_english_mains": [main],
                      "payload": {"source_record": {"anchor": anchor}, "mixed_historical_owners": ["old-owner", "old-place"]},
                      "current_reviewed_use": {"reviewed_naming": naming,
                          "origin": {key: value for key, value in envelope["origin"].items() if key != "pointer"},
                          "rendering_local_keys": {"NOM-001122": local}, "source_key_sha256": source_key,
                          "source_paragraph": paragraph}},
                  "raw_source": {"selected_rendering_id": "REND-005053"}, "history": {"owners": ["original", "alternate"]}}
        self.attach_complete_use_review(record)
        path = "data/retained-current.jsonl"
        self.view = self.view_for({**self.raw_files, path: b'{"unrelated": "unchanged"}\r\n'}, "retained-current")
        return path, record, envelope

    def test_retained_naming_use_resolves_four_slots_without_inventing_spans_or_altering_metadata(self):
        path, record, envelope = self.retained_naming_use_fixture()
        original = copy.deepcopy(record)
        result = delta.project_reviewed_rendering_candidates(self.view, self.items, [envelope], self.chain,
            current_files={path: delta._encoded(record) + b"\n"})
        actual = delta._json(result["files"][path])
        projection, overlay = actual["current_projection"], actual["current_projection"]["current_reviewed_use"]
        for key, value in original["current_projection"]["current_reviewed_use"].items():
            self.assertEqual(overlay[key], value)
        self.assertEqual(overlay["resolved_after"], {
            "standard_rendering_id": "REND-006986", "associated_rendering_ids": ["REND-006986"],
            "selected_english_main": self.proposal["english_form"], "associated_english_mains": [self.proposal["english_form"]]})
        self.assertNotIn("spans", overlay["resolved_after"])
        self.assertEqual(overlay["rendering_allocations"], {envelope["local_key"]: "REND-006986"})
        for key, value in overlay["resolved_after"].items():
            self.assertEqual(projection[key], value)
        self.assertEqual(projection["payload"], original["current_projection"]["payload"])
        for key in ("association", "raw_source", "history"):
            self.assertEqual(actual[key], original[key])
        self.assertEqual(record, original)
        self.assertFalse(result["formal_acceptance"])

    def test_retained_use_rejects_wrong_owner_source_lock_or_unsupported_metadata(self):
        path, record, envelope = self.retained_naming_use_fixture()
        for mutate in (lambda r: r["association"].__setitem__("linked_item_ids", ["NOM-009999"]),
                       lambda r: r["current_projection"].__setitem__("associated_item_ids", ["NOM-009999"]),
                       lambda r: r["current_projection"].__setitem__("selected_english_main", "stale name"),
                       lambda r: r["current_projection"]["current_reviewed_use"]["source_paragraph"].__setitem__("sha256", "F" * 64),
                       lambda r: r["current_projection"]["current_reviewed_use"]["source_paragraph"].__setitem__("paragraph_id", "SU-OTHER"),
                       lambda r: r["current_projection"]["current_reviewed_use"]["reviewed_naming"]["after"].__setitem__("english_main", "unreviewed"),
                       lambda r: r["current_projection"]["current_reviewed_use"].__setitem__("source_key_sha256", "F" * 64),
                       lambda r: r["current_projection"]["current_reviewed_use"].__setitem__("spans", [])):
            current = copy.deepcopy(record)
            mutate(current)
            with self.subTest(mutation=mutate), self.assertRaises(delta.EditorialDeltaError):
                delta.project_reviewed_rendering_candidates(self.view, self.items, [envelope], self.chain,
                    current_files={path: delta._encoded(current) + b"\n"})
        self.chain["producer_input_files"] = []
        with self.assertRaisesRegex(delta.EditorialDeltaError, "paragraph"):
            delta.project_reviewed_rendering_candidates(self.view, self.items, [envelope], self.chain,
                current_files={path: delta._encoded(record) + b"\n"})

    def test_void_explicit_semantic_relation_not_old_generic_item_controls_id(self):
        path = "data/semantic-uses.jsonl"
        original = {"current_projection": {"standard_rendering_id": "REND-006985", "associated_rendering_ids": ["REND-006985"], "payload": {}},
                    "raw_source": {"generic_item_id": "NOM-009999"}}
        self.view = self.view_for({**self.raw_files, path: delta._encoded(original) + b"\n"}, "semantic-current")
        current = copy.deepcopy(original)
        current["current_projection"].update(standard_rendering_id=None, associated_rendering_ids=[])
        transfer = {"consumer": {"proposed_semantic_item_ids": ["NOM-001122"], "emission_mode": "defer to exact construction; emit once", "conditions": "no new realm"}}
        current["current_projection"]["payload"]["current_cultural_transfer_consumer"] = transfer
        result = self.project(current_files={path: delta._encoded(current) + b"\n"})
        row = json.loads(result["files"][path])
        self.assertEqual(row["current_projection"]["standard_rendering_id"], "REND-006986")
        self.assertEqual(row["current_projection"]["payload"]["current_cultural_transfer_consumer"], transfer)
        self.assertEqual(row["raw_source"], original["raw_source"])
        transfer["consumer"]["proposed_semantic_item_ids"] = ["NOM-UNKNOWN"]
        with self.assertRaises(delta.EditorialDeltaError):
            self.project(current_files={path: delta._encoded(current) + b"\n"})

    def test_heavenly_structural_route_empty_id_is_unallocated_not_conflicting(self):
        path = "data/structural-actual-use-current.jsonl"
        original = {"current_projection": {"route": "existing-structural-or-original-package-route",
            "item_id": "NOM-009999", "standard_rendering_id": "", "associated_rendering_ids": [], "payload": {}},
            "raw_source": {"item_id": "NOM-009999", "conditions": "title interface, not a title re-selection"}}
        self.view = self.view_for({**self.raw_files, path: delta._encoded(original) + b"\n"}, "structural-current")
        current = copy.deepcopy(original)
        transfer = {"item_id": "NOM-001122", "consumed_span": [8, 13],
                    "precedence": "Consume the complete source construction once; internal title emits no second name."}
        current["current_projection"]["payload"]["current_cultural_transfer_consumer"] = transfer
        result = self.project(current_files={path: delta._encoded(current) + b"\n"})
        row = json.loads(result["files"][path])
        self.assertEqual(row["current_projection"]["standard_rendering_id"], "REND-006986")
        self.assertEqual(row["current_projection"]["associated_rendering_ids"], ["REND-006986"])
        self.assertEqual(row["current_projection"]["item_id"], "NOM-009999")
        self.assertEqual(row["current_projection"]["payload"]["current_cultural_transfer_consumer"], transfer)
        self.assertEqual(row["raw_source"], original["raw_source"])
        current["current_projection"]["standard_rendering_id"] = "REND-006985"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "standard ID conflicts"):
            self.project(current_files={path: delta._encoded(current) + b"\n"})

    def test_explicit_empty_semantic_relation_retains_reviewed_command_without_new_id(self):
        path = "data/lexical-actual-use-current.jsonl"
        original = {"current_projection": {"standard_rendering_id": "REND-005053",
            "associated_rendering_ids": ["REND-005053"], "payload": {}}, "raw_source": {"condition": "quiet command"}}
        self.view = self.view_for({**self.raw_files, path: delta._encoded(original) + b"\n"}, "lexical-current")
        current = copy.deepcopy(original)
        current["current_projection"].update(standard_rendering_id=None, associated_rendering_ids=[])
        transfer = {"consumer": {"proposed_semantic_item_ids": [], "consumer_kind": "arrow invocation",
            "english_component": "Void Nirvana!", "conditions": "Neither Realm nor a named Laws/Spellpower art.",
            "emission_mode": "one lexical use at this source span"}}
        current["current_projection"]["payload"]["current_cultural_transfer_consumer"] = transfer
        supplied = delta._encoded(current) + b"\n"
        result = self.project(current_files={path: supplied})
        self.assertEqual(result["files"][path], supplied)
        self.assertNotIn("current_rendering_selection_chains", json.loads(result["files"][path])["current_projection"])
        for bad_fields in ({"standard_rendering_id": "REND-005053"},
                           {"associated_rendering_ids": ["REND-005053"]},
                           {"current_rendering_selection_chains": [{"rendering_id": "REND-005053"}]},
                           {"current_rendering_local_key": self.proposal["local_key"]}):
            bad = copy.deepcopy(current)
            bad["current_projection"].update(bad_fields)
            with self.subTest(fields=bad_fields), self.assertRaises(delta.EditorialDeltaError):
                self.project(current_files={path: delta._encoded(bad) + b"\n"})

    def test_complete_current_literary_indexes_bind_exact_item_without_inference(self):
        path = "data/current-literary-index.jsonl"
        original = {"current_projection": {"item_id": "NOM-001122", "standard_rendering_id": "REND-005053",
            "associated_item_ids": ["NOM-001122"], "associated_rendering_ids": ["REND-005053"],
            "selected_english_main": self.old["english_form"], "payload": {"item_id": "NOM-001122"}},
            "raw_source": {"old_A": "unchanged"}}
        self.view = self.view_for({**self.raw_files, path: delta._encoded(original) + b"\n"}, "literary-index-current")
        current = copy.deepcopy(original)
        current["current_projection"].update(standard_rendering_id=None, associated_rendering_ids=[],
            selected_english_main=self.proposal["english_form"])
        literary = {"item_id": "NOM-001122", "producer_choice": self.proposal["english_form"],
            "use_policy": "Complete original conditions; one literary representation, not another occurrence."}
        current["current_projection"]["payload"]["current_literary_record"] = literary
        for consumer in (None, {"item_id": "NOM-001122", "kind": "source or P selection index, not an additional occurrence"}):
            row = copy.deepcopy(current)
            if consumer is not None:
                row["current_projection"]["payload"]["current_cultural_transfer_consumer"] = {"consumer": consumer}
            with self.subTest(consumer=consumer):
                result = self.project(current_files={path: delta._encoded(row) + b"\n"})
                actual = json.loads(result["files"][path])
                self.assertEqual(actual["current_projection"]["standard_rendering_id"], "REND-006986")
                self.assertEqual(actual["current_projection"]["associated_rendering_ids"], ["REND-006986"])
                self.assertEqual(actual["current_projection"]["payload"], row["current_projection"]["payload"])
                self.assertEqual(actual["raw_source"], original["raw_source"])
        for mutation in (lambda p: p.__setitem__("item_id", "NOM-009999"),
                         lambda p: p["payload"].__setitem__("item_id", "NOM-009999"),
                         lambda p: p["payload"]["current_literary_record"].__setitem__("item_id", "NOM-009999"),
                         lambda p: p.__setitem__("associated_item_ids", ["NOM-001122", "NOM-009999"]),
                         lambda p: p.__setitem__("selected_english_main", "different choice"),
                         lambda p: p["payload"]["current_literary_record"].__setitem__("producer_choice", "different choice"),
                         lambda p: p["payload"].__setitem__("current_cultural_transfer_consumer", {"consumer": {"item_id": "NOM-009999"}})):
            row = copy.deepcopy(current)
            mutation(row["current_projection"])
            with self.assertRaises(delta.EditorialDeltaError):
                self.project(current_files={path: delta._encoded(row) + b"\n"})

    def test_preserved_construction_targets_never_become_single_standard_name(self):
        path = "data/current-derived-uses.jsonl"
        original = {"current_projection": {"item_id": "", "standard_rendering_id": "", "associated_rendering_ids": [],
            "payload": {"target_item_ids": ["NOM-001122", "NOM-009999"]}},
            "association": {"conditions": "original target roles"}, "raw_source": {"unchanged": True}}
        self.view = self.view_for({**self.raw_files, path: delta._encoded(original) + b"\n"}, "derived-current")
        current = copy.deepcopy(original)
        consumer = {"preserve_original_target_ids": ["NOM-001122", "NOM-009999"],
            "after_english_unit": "the complete phrase", "conditions": "conditional composite; emit once"}
        current["current_projection"]["payload"]["current_cultural_transfer_consumer"] = {"consumer": consumer}
        supplied = delta._encoded(current) + b"\n"
        result = self.project(current_files={path: supplied})
        self.assertEqual(result["files"][path], supplied)
        self.assertNotIn("current_rendering_selection_chains", json.loads(result["files"][path])["current_projection"])

    def test_json_current_binding_and_nested_handoff_ids_close_without_recursive_rewrite(self):
        path = "data/original-current-bindings.json"
        old = {"bindings": [{"selected_rendering_id": "REND-005053", "raw": {"selected_rendering_id": "REND-005053"}}]}
        self.view = self.view_for({**self.raw_files, path: delta._encoded(old)}, "binding-current")
        changed = copy.deepcopy(old)
        changed["bindings"][0].update(selected_rendering_id=None,
                                     current_cultural_transfer={"current_local_key": self.proposal["local_key"], "scope": "metadata only"})
        carrier = {**self.carrier, "proposed_main": {"rendering_id": None, "english_main": self.proposal["english_form"]},
                   "selected_rendering_fields": {**self.old, "rendering_id": None, "english_form": self.proposal["english_form"], "strategy": self.proposal["strategy"]},
                   "exact_current_selection": {"rendering_id": None, "conditional_limit": "unchanged"}}
        carrier.pop("rendering_id")
        result = self.project(current_files={path: delta._encoded(changed), self.carrier_path: delta._encoded(carrier) + b"\n"})
        row = json.loads(result["files"][path])["bindings"][0]
        self.assertEqual(row["selected_rendering_id"], "REND-006986")
        self.assertEqual(row["raw"], old["bindings"][0]["raw"])
        projected = json.loads(result["files"][self.carrier_path])
        for field in ("proposed_main", "selected_rendering_fields", "exact_current_selection"):
            self.assertEqual(projected[field]["rendering_id"], "REND-006986")
        self.assertEqual(projected["proposed_main"]["effective_A_path"], "evidence/A.txt")
        self.assertEqual(projected["frozen_P_payloads"], self.carrier["frozen_P_payloads"])

    def naming_envelope(self, *, alias=False):
        fields = ("english_form", "strategy", "register", "semantic_review", "ecological_review", "phonology_review",
                  "morphology_review", "false_association_review", "derivatives", "notes")
        candidate = {key: self.proposal.get(key, "Complete original " + key) for key in fields}
        local_key = "PENDING:NOM-001122:Exact-Reviewed-Name"
        document = {"item_id": "NOM-001122", "owner_id": "ENT-0522",
                    "before": {"selected_rendering_id": "REND-005053", "english_main": self.old["english_form"]},
                    "after": {"selected_rendering_id": local_key, "english_main": candidate["english_form"], "candidate": candidate},
                    "n2": {"full_original_analysis": ["retain separately; no new ENPR needed"]}}
        if alias:
            document["before"].update(alias_id="ALIAS-0021", alias_en_alias=self.old["english_form"])
            document["after"]["alias_en_alias"] = candidate["english_form"]
            owner = {**self.owner, "en_preferred": "Distinct owner head"}
            alias_row = dict.fromkeys(pipeline.TERMBASE_TABLE_SCHEMAS["aliases"], "")
            alias_row.update(alias_id="ALIAS-0021", entity_id="ENT-0522", en_alias=candidate["english_form"],
                             relation_type="title", status="approved", valid_from_unit="SU-000001", notes="Original limits")
            projection = self.items[0]["item_record"]["exact_current_projection"]
            projection["promotion"].update(owner_id="ENT-0522", owner_table="entities", owner_rows=[owner],
                                           matching_alias_rows=[copy.deepcopy(alias_row)])
            projection["selection"]["standard_owner_id"] = "ENT-0522"
            self.raw_files["data/termbase/entities.tsv"] = self.tsv(pipeline.TERMBASE_TABLE_SCHEMAS["entities"], [owner])
            self.raw_files["data/termbase/aliases.tsv"] = self.tsv(pipeline.TERMBASE_TABLE_SCHEMAS["aliases"], [alias_row])
            self.view = self.view_for(self.raw_files, "alias-current")
        item = self.items[0]["item_record"]
        item["exact_current_projection"]["selection"]["current_local_candidate_key"] = local_key
        item["n3_rendering_design"]["cultural_transfer_successor"]["current_candidate_local_key"] = local_key
        path = "evidence/naming-with-original-layout.jsonl"
        raw = b"\r\n" + delta._encoded(document) + b"\r\n"
        files = {path: raw, "evidence/P.txt": b"complete P", "evidence/C.txt": b"complete C", "evidence/A.txt": b"complete A"}
        refs = {name: {"path": name, "sha256": delta._sha(value)} for name, value in files.items()}
        self.chain = {"evidence_view": self.view_for(files, "nested-naming"),
                      "recorded_task_ids": ["/root/producer", "/root/counter", "/root/adjudicator"],
                      "scope": ["NOM-001122", "NOM-009999"],
                      "reports": [refs[f"evidence/{role}.txt"] for role in ("P", "C", "A")],
                      "producer_outputs": [refs[path], refs["evidence/P.txt"]]}
        return {"row": copy.deepcopy(candidate), "item_id": "NOM-001122", "local_key": local_key,
                "origin": {**refs[path], "line_1_based": 2, "pointer": "/after/candidate"}}, document

    def test_nested_jsonl_candidate_keeps_original_ten_fields_and_both_locators_without_enpr(self):
        envelope, document = self.naming_envelope()
        source_before = self.chain["evidence_view"].read_bytes(envelope["origin"]["path"])
        result = delta.project_reviewed_rendering_candidates(self.view, self.items, [envelope], self.chain)
        reference = result["item_bindings"][0]["item_record"]["current_rendering_selection_chain"]
        self.assertEqual(reference["reviewed_candidate"], document["after"]["candidate"])
        self.assertEqual(len(reference["reviewed_candidate"]), 10)
        self.assertEqual(reference["local_key"], document["after"]["selected_rendering_id"])
        self.assertEqual(reference["candidate_source"], envelope["origin"])
        selection = result["item_bindings"][0]["item_record"]["exact_current_projection"]["selection"]
        self.assertEqual(selection["selection_locator"], envelope["origin"]["path"] + ":2#/after/candidate")
        self.assertEqual(selection["rendering_id"], "REND-006986")
        self.assertNotIn("data/nomenclature/english-precedents.tsv", result["files"])
        self.assertEqual(result["precedent_allocations"], {})
        rows = list(csv.DictReader(io.StringIO(result["files"][self.rendering_path].decode()), delimiter="\t"))
        self.assertEqual(rows[-1]["review_receipt_id"], "")
        self.assertEqual(self.chain["evidence_view"].read_bytes(envelope["origin"]["path"]), source_before)
        self.assertFalse(result["formal_acceptance"])

    def test_nested_candidate_rejects_changed_outer_key_item_line_pointer_and_literary_bytes(self):
        envelope, _ = self.naming_envelope()
        for mutation in (lambda e: e.__setitem__("local_key", "PENDING:NOM-001122:Different"),
                         lambda e: e.__setitem__("item_id", "NOM-009999"),
                         lambda e: e["origin"].__setitem__("line_1_based", 1),
                         lambda e: e["origin"].__setitem__("pointer", "/after"),
                         lambda e: e["origin"].pop("line_1_based"),
                         lambda e: e["row"].__setitem__("notes", "unreviewed replacement"),
                         lambda e: e["row"].__setitem__("status", "approved")):
            candidate = copy.deepcopy(envelope)
            mutation(candidate)
            with self.assertRaises(delta.EditorialDeltaError):
                delta.project_reviewed_rendering_candidates(self.view, self.items, [candidate], self.chain)

    def test_explicit_alias_uses_its_alias_row_and_preserves_distinct_shared_owner_head(self):
        envelope, _ = self.naming_envelope(alias=True)
        before = copy.deepcopy(self.items[0]["item_record"]["exact_current_projection"]["promotion"])
        result = delta.project_reviewed_rendering_candidates(self.view, self.items, [envelope], self.chain)
        item = result["item_bindings"][0]["item_record"]
        self.assertEqual(item["exact_current_projection"]["promotion"], before)
        self.assertEqual(item["exact_current_projection"]["selection"]["rendering_id"], "REND-006986")
        self.assertNotIn("data/termbase/entities.tsv", result["files"])
        self.assertNotIn("data/termbase/aliases.tsv", result["files"])
        self.assertNotEqual(before["owner_rows"][0]["en_preferred"], envelope["row"]["english_form"])

    def test_alias_identity_ambiguity_stale_owner_and_stale_alias_table_are_rejected(self):
        envelope, _ = self.naming_envelope(alias=True)
        original = copy.deepcopy(self.items)
        for mutation in (lambda p: p["promotion"].__setitem__("owner_id", "ENT-OTHER"),
                         lambda p: p["selection"].__setitem__("standard_owner_id", "ENT-OTHER"),
                         lambda p: p["promotion"]["owner_rows"][0].__setitem__("en_preferred", "stale owner"),
                         lambda p: p["promotion"]["matching_alias_rows"][0].__setitem__("entity_id", "ENT-OTHER"),
                         lambda p: p["promotion"]["matching_alias_rows"].append(copy.deepcopy(p["promotion"]["matching_alias_rows"][0]))):
            self.items = copy.deepcopy(original)
            mutation(self.items[0]["item_record"]["exact_current_projection"])
            with self.assertRaises(delta.EditorialDeltaError):
                delta.project_reviewed_rendering_candidates(self.view, self.items, [envelope], self.chain)
        self.items = original
        aliases = copy.deepcopy(original[0]["item_record"]["exact_current_projection"]["promotion"]["matching_alias_rows"])
        aliases[0]["en_alias"] = "stale alias"
        with self.assertRaises(delta.EditorialDeltaError):
            delta.project_reviewed_rendering_candidates(self.view, self.items, [envelope], self.chain,
                current_files={"data/termbase/aliases.tsv": self.tsv(pipeline.TERMBASE_TABLE_SCHEMAS["aliases"], aliases)})

    def test_precedent_duplicate_id_exhaustion_and_conflicting_aliases_rejected(self):
        precedent = {"local_key": "CT-ENPR", "item_id": "NOM-001122", "english_form": "word", "status": "recorded", "evidence_type": "attested"}
        make = self.lock_document({"new_english_precedents": [precedent]})
        envelope = make(precedent, "/new_english_precedents/0")
        columns = pipeline.NOMENCLATURE_TABLE_SCHEMAS["english-precedents"]
        existing = {**dict.fromkeys(columns, ""), "precedent_id": "ENPR-000001"}
        for rows in ([existing, existing], [{**existing, "precedent_id": "ENPR-999999"}]):
            with self.assertRaises(delta.EditorialDeltaError):
                delta.project_reviewed_rendering_candidates(self.view, self.items, [], self.chain, precedent_rows=[envelope],
                    current_files={"data/nomenclature/english-precedents.tsv": self.tsv(columns, rows)})
        bad = {**precedent, "correspondence_type": "analytical-equivalent"}
        make = self.lock_document({"new_english_precedents": [bad]})
        with self.assertRaises(delta.EditorialDeltaError):
            delta.project_reviewed_rendering_candidates(self.view, self.items, [], self.chain,
                precedent_rows=[make(bad, "/new_english_precedents/0")])


if __name__ == "__main__":
    unittest.main()
