"""Native rendering publication with actual temporary registered P/C/A chains.

The synthetic opinions exercise exact transport, not literary quality. The
allocation preview issues no ID: only the existing atomic pointer commit does.
"""
from __future__ import annotations

import contextlib
import copy
import csv
import io
import json
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_effective_version as version_fixture
from tests import test_editorial_revision_publication as revision_fixture


class EditorialRevisionRenderingTests(unittest.TestCase):
    rendering_path = "data/nomenclature/rendering-candidates.tsv"
    name_path = "data/nomenclature/name-analysis.tsv"
    owner_path = "data/termbase/entities.tsv"
    alias_path = "data/termbase/aliases.tsv"

    @staticmethod
    def table_bytes(schema, rows):
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, delimiter="\t", lineterminator="\r\n")
        writer.writerow(schema)
        writer.writerows([row.get(field, "") for field in schema] for row in rows)
        return stream.getvalue().encode()

    @staticmethod
    def table_rows(loaded, path):
        # Runtime loader diagnostics such as _line_number are not literary
        # columns and never become signed candidate/projection content.
        return list(csv.DictReader(io.StringIO(loaded["current_view"].read_text(path)), delimiter="\t"))

    def setUp(self):
        original_setup = version_fixture.EditorialEffectiveVersionTests.setUp
        schema = pipeline.NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]

        def with_current_naming(version):
            original_setup(version)
            base = version.base
            # This fixture needs no unrelated historical description edit;
            # its owner rows and projections begin with the same exact bytes.
            version.fields = version.fields[:1]
            owners = list(csv.DictReader(io.StringIO((version.root / self.owner_path).read_text(encoding="utf-8")), delimiter="\t"))
            # Supply the current Chinese inventory before the inherited
            # package/PROJECT fixture genuinely signs these exact table bytes.
            item_rows = [{"item_id": record["item_id"], "zh_form": owner["zh_canonical"],
                          "kind": "person-name", "research_status": "approved"}
                         for record, owner in zip(base.package_document["item_records"], owners)]
            item_path = "data/nomenclature/items.tsv"
            item_ref = base.write(item_path, self.table_bytes(pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"], item_rows))
            for locks in (base.formal, base.manifest["formal_projection_locks"]):
                next(row for row in locks if row["path"] == item_path).update(item_ref)
            aliases = []
            for number, owner in enumerate(owners, start=1):
                alias = dict.fromkeys(pipeline.TERMBASE_TABLE_SCHEMAS["aliases"], "")
                alias.update(alias_id=f"ALIAS-{number:06d}", entity_id=owner["entity_id"], relation_type="alias",
                             zh_alias=f"合成别称{number}", en_alias=owner["en_preferred"], status="approved",
                             notes="Complete inherited alias condition; do not change its owner or source interval.")
                aliases.append(alias)
            alias_ref = base.write(self.alias_path, self.table_bytes(pipeline.TERMBASE_TABLE_SCHEMAS["aliases"], aliases))
            for locks in (base.formal, base.manifest["formal_projection_locks"]):
                next(row for row in locks if row["path"] == self.alias_path).update(alias_ref)
            old_c = base.package["counter_reviewer"]["receipt_id"]
            self.old_rows = []
            for rid, item_id, english, status in (
                ("REND-000001", "NOM-000001", "Synthetic Name", "approved"),
                ("REND-000002", "NOM-000001", "Rejected original alternative", "rejected"),
                ("REND-000009", "NOM-000002", "Second Synthetic Name", "approved"),
            ):
                row = dict.fromkeys(schema, "")
                row.update(rendering_id=rid, item_id=item_id, english_form=english, strategy="hybrid",
                           status=status, review_receipt_id=old_c,
                           semantic_review="Full original reasoning; do not rewrite historical judgments.",
                           morphology_review="Retain the original speaker and disclosed scope.",
                           notes="An exact old candidate, not a fresh signature.")
                self.old_rows.append(row)
            raw = self.table_bytes(schema, self.old_rows)
            ref = base.write(self.rendering_path, raw)
            for locks in (base.formal, base.manifest["formal_projection_locks"]):
                next(row for row in locks if row["path"] == self.rendering_path).update(ref)
            uses = [copy.deepcopy(base.attachment_document), copy.deepcopy(version.second_carrier_document)]
            for number, (record, use) in enumerate(zip(base.package_document["item_records"], uses), start=1):
                selected = self.old_rows[0 if number == 1 else 2]
                candidates = [copy.deepcopy(row) for row in self.old_rows if row["item_id"] == record["item_id"]]
                name = dict.fromkeys(pipeline.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], "")
                # This matches the existing publication fixture's subsequent
                # exact NAME table construction, before its genuine re-signing.
                name.update(name_analysis_id=f"NAME-{number:06d}", item_id=record["item_id"],
                            structure_type="surname-given-name", status="approved",
                            notes=f"Full original name analysis {number}; retain speaker and disclosure limits.")
                record.update(selected_rendering_id=selected["rendering_id"], selected_english_main=selected["english_form"],
                              n3_rendering_design={"selected_rendering_id": selected["rendering_id"],
                                  "candidate_ids": [row["rendering_id"] for row in candidates],
                                  "rationale": "Full inherited N3 reasoning and conditions."},
                              n4_system_review={"canonical_rendering": selected["english_form"],
                                                "exceptions": ["Never collapse the second same-shaped object."]},
                              exact_current_projection={
                                  "selection": {"item_id": record["item_id"], "rendering_id": selected["rendering_id"],
                                                "english_main": selected["english_form"],
                                                "raw_selected_expression": selected["english_form"],
                                                "conditional_limit": "Only this explicit referent and speaker."},
                                  "rendering_candidates": candidates, "name_analysis": [name],
                                  "promotion": {"owner_id": owners[number - 1]["entity_id"], "owner_table": "entities",
                                                "owner_rows": [copy.deepcopy(owners[number - 1])],
                                                "matching_alias_rows": [copy.deepcopy(aliases[number - 1])]}})
                use["association"]["linked_item_ids"] = [record["item_id"]]
                use["current_projection"].update(
                    item_id=record["item_id"], standard_rendering_id=selected["rendering_id"],
                    selected_english_main=selected["english_form"], associated_item_ids=[record["item_id"]],
                    associated_rendering_ids=[selected["rendering_id"]], associated_english_mains=[selected["english_form"]])
                use["raw_source"] = {"paragraph_id": f"SU-{number}-P1", "zh_critical": "完整原文，不由译名重写。",
                                     "historical_rendering_id": selected["rendering_id"]}
                use["raw_source"]["raw_record_sha256"] = delta._sha(delta._encoded(use["raw_source"]))
                use["history"] = {"old_candidate": copy.deepcopy(selected), "voice": "quoted character"}
            raw = b"".join(delta._encoded(row) + b"\r\n" for row in uses)
            ref = base.write(base.attachment_name, raw)
            base.package_document["attachments"][0].update(sha256=ref["sha256"], bytes=len(raw))
            base.attachment_document, version.second_carrier_document = uses
            version.carriers[0].update(asset_sha256=ref["sha256"], raw_line_sha256=delta._sha(raw.splitlines()[0]))

        self.signer = revision_fixture.EditorialRevisionPublicationTests(methodName="runTest")
        # Only the synthetic fixture builder is hooked; no acceptance or
        # validator is replaced. Its original registry/P/C/A flow still runs.
        with mock.patch.object(version_fixture.EditorialEffectiveVersionTests, "setUp", with_current_naming):
            self.signer.setUp()
        self.addCleanup(self.signer.doCleanups)
        self.root, self.store = self.signer.root, self.signer.store
        self.item_id, self.asset = self.signer.item_id, self.signer.asset
        self.initial = self.signer.initial

    def proposal(self, number=1):
        return {"local_key": f"REVIEWED-NAME-{number}", "item_id": self.item_id,
                "target": {"table": self.owner_path, "row_key": {"entity_id": "ENT-ISOLATED"}, "field": "en_preferred"},
                "candidate": {
            "english_form": f"Reviewed Synthetic Name {number}",
            "strategy": "semantic-calque" if number == 1 else "established-term",
            "register": "Recurring proper name; no compulsory explanatory title.",
            "semantic_review": "Complete synthetic semantic rationale, not an English-only replacement.",
            "ecological_review": "Keep the other object's homographic expression distinct.",
            "phonology_review": "No invented pronunciation or prosodic fact.",
            "morphology_review": "Preserve address constructions and local scope.",
            "false_association_review": "No doctrinal identity is implied by cultural transfer.",
            "derivatives": "Only the explicitly reviewed address construction.",
            "notes": "Full original candidate metadata remains available outside the TSV projection.",
            "literary_conditions": {"voice": "uncertain character, not narrator assertion",
                                    "conditions": ["only when addressed", {"disclosure": "as locally stated"}],
                                    "exceptions": ["No transfer to the same-shaped second object."]},
            "competitive_alternatives": [{"english": "Unselected option", "reason": "Retain this complete comparison."}],
        }}

    def revision(self, loaded=None, *, number=1, mutate=None):
        loaded = self.signer.load() if loaded is None else loaded
        view, item = loaded["current_view"], self.signer.item(loaded)["item_record"]
        proposal = self.proposal(number)
        schema = pipeline.NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]
        projected = {key: value for key, value in proposal["candidate"].items() if key in schema}
        projected.update(local_key=proposal["local_key"], item_id=self.item_id, status="proposed", review_receipt_id="")
        plan = delta.allocate_rendering_rows(view.read_bytes(self.rendering_path), [projected], {
            self.item_id: {"selected_rendering_id": item["selected_rendering_id"],
                           "candidate_ids": item["n3_rendering_design"]["candidate_ids"]}})
        rid, english = plan["allocations"][proposal["local_key"]], proposal["candidate"]["english_form"]
        candidate_ids = [*item["n3_rendering_design"]["candidate_ids"], rid]
        changes = []
        for pointer, before, after in (
            ("/selected_rendering_id", item["selected_rendering_id"], rid),
            ("/selected_english_main", item["selected_english_main"], english),
            ("/n3_rendering_design/selected_rendering_id", item["n3_rendering_design"]["selected_rendering_id"], rid),
            ("/n3_rendering_design/candidate_ids", item["n3_rendering_design"]["candidate_ids"], candidate_ids),
            ("/n4_system_review/canonical_rendering", item["n4_system_review"]["canonical_rendering"], english),
            ("/exact_current_projection/selection/rendering_id", item["exact_current_projection"]["selection"]["rendering_id"], rid),
            ("/exact_current_projection/selection/english_main", item["exact_current_projection"]["selection"]["english_main"], english),
            ("/exact_current_projection/selection/raw_selected_expression", item["exact_current_projection"]["selection"]["raw_selected_expression"], english),
            ("/exact_current_projection/rendering_candidates", item["exact_current_projection"]["rendering_candidates"],
             [plan["rendering_rows"][key] for key in candidate_ids]),
        ):
            changes.append({"record_key": self.item_id, "pointer": pointer,
                            "before": copy.deepcopy(before), "after": copy.deepcopy(after)})
        consumers = []
        for use in pipeline.select_effective_item_uses(view, self.signer.item(loaded)):
            record, name = use["record"], use["current_asset"]
            key, before = record["association"]["source_key_sha256"], record["current_projection"]
            operations = []
            for field, after in (("standard_rendering_id", rid), ("selected_english_main", english),
                                 ("associated_rendering_ids", [rid]), ("associated_english_mains", [english])):
                operations.append({"source_key_sha256": key, "pointer": "/current_projection/" + field,
                                   "before": copy.deepcopy(before[field]), "after": after})
            consumers.append({"item_id": self.item_id, "current_asset": name,
                              "current_asset_sha256": delta._sha(view.read_bytes(name)),
                              "source_key_sha256s": [key], "operations": operations})
        name_row = next(row for row in loaded["inputs"]["nomenclature"]["name-analysis"] if row["item_id"] == self.item_id)
        consumers.append({"item_id": self.item_id, "table": self.name_path,
                          "row_key": {"name_analysis_id": name_row["name_analysis_id"]},
                          "field": "recommended_strategy", "before": name_row["recommended_strategy"],
                          "after": proposal["candidate"]["strategy"], "table_sha256": delta._sha(view.read_bytes(self.name_path))})
        promotion = item["exact_current_projection"]["promotion"]
        for path, row, primary, field in (
            (self.owner_path, promotion["owner_rows"][0], "entity_id", "en_preferred"),
            (self.alias_path, promotion["matching_alias_rows"][0], "alias_id", "en_alias"),
        ):
            consumers.append({"item_id": self.item_id, "table": path, "row_key": {primary: row[primary]},
                              "field": field, "before": row[field], "after": english,
                              "table_sha256": delta._sha(view.read_bytes(path))})
        payload = {"baseline": {"version_id": loaded["version_id"], "items": {self.item_id: copy.deepcopy(item)}},
                   "renderings": [proposal], "changes": changes, "consumers": consumers,
                   "conditions": {"reason": "Full synthetic candidate-and-use adjudication scope.",
                                  "candidate_conditions": copy.deepcopy(proposal["candidate"]["literary_conditions"]),
                                  "inheritance": "Unmodified source, voice, exceptions and other objects remain."}}
        paths = {"data/editorial/effective-items.json", self.rendering_path, self.name_path, self.owner_path, self.alias_path,
                 *(ref["path"] for ref in self.signer.item(loaded)["bindings"])}
        if mutate:
            mutate(payload)
        revision = self.signer.revision(loaded, payload=payload, input_paths=paths)
        return {**revision, "plan": plan, "proposal": proposal, "rendering_id": rid}

    def assert_current_rendering(self, loaded, revision, *, owner_english=None):
        record, view = self.signer.item(loaded)["item_record"], loaded["current_view"]
        rid, candidate = revision["rendering_id"], revision["proposal"]["candidate"]
        rows = self.table_rows(loaded, self.rendering_path)
        selected = next(row for row in rows if row["rendering_id"] == rid)
        self.assertEqual(selected["english_form"], candidate["english_form"])
        self.assertEqual(selected["status"], "approved")
        self.assertEqual(selected["review_receipt_id"], "")
        self.assertEqual(record["selected_rendering_id"], rid)
        self.assertEqual(record["selected_english_main"], candidate["english_form"])
        self.assertEqual(record["n3_rendering_design"]["selected_rendering_id"], rid)
        self.assertEqual(record["exact_current_projection"]["selection"]["rendering_id"], rid)
        self.assertEqual(record["exact_current_projection"]["selection"]["english_main"], candidate["english_form"])
        self.assertEqual(record["exact_current_projection"]["rendering_candidates"],
                         [row for row in rows if row["item_id"] == self.item_id])
        self.assertEqual(record["n3_rendering_design"]["candidate_ids"],
                         [row["rendering_id"] for row in rows if row["item_id"] == self.item_id])
        for use in pipeline.select_effective_item_uses(view, self.signer.item(loaded)):
            projection = use["record"]["current_projection"]
            self.assertEqual(projection["standard_rendering_id"], rid)
            self.assertEqual(projection["associated_rendering_ids"], [rid])
            self.assertEqual(projection["selected_english_main"], candidate["english_form"])
            self.assertEqual(projection["associated_english_mains"], [candidate["english_form"]])
        current_name = next(row for row in self.table_rows(loaded, self.name_path) if row["item_id"] == self.item_id)
        self.assertEqual(current_name["recommended_strategy"], candidate["strategy"])
        self.assertEqual(record["exact_current_projection"]["name_analysis"], [current_name])
        promotion = record["exact_current_projection"]["promotion"]
        current_owner = next(row for row in self.table_rows(loaded, self.owner_path) if row["entity_id"] == "ENT-ISOLATED")
        current_alias = next(row for row in self.table_rows(loaded, self.alias_path) if row["alias_id"] == "ALIAS-000001")
        self.assertEqual(current_owner["en_preferred"], candidate["english_form"] if owner_english is None else owner_english)
        self.assertEqual(current_alias["en_alias"], candidate["english_form"])
        self.assertEqual(promotion["owner_rows"], [current_owner])
        self.assertEqual(promotion["matching_alias_rows"], [current_alias])

    def test_two_generations_preserve_old_rows_complete_candidates_and_real_responsibility(self):
        pointer = (self.store / "current.json").read_bytes()
        first = self.revision(self.initial)
        self.assertEqual((self.store / "current.json").read_bytes(), pointer)
        self.assertEqual(self.signer.load()["current_view"].read_bytes(self.rendering_path),
                         self.initial["current_view"].read_bytes(self.rendering_path))
        self.signer.advance(first)
        middle = self.signer.load()
        self.assert_current_rendering(middle, first)
        second = self.revision(middle, number=2)
        self.assertNotEqual(second["rendering_id"], first["rendering_id"])
        self.assertEqual(second["document"]["payload"]["changes"][0]["before"], first["rendering_id"])
        self.signer.advance(second)
        final = self.signer.load()
        self.assert_current_rendering(final, second)
        rows = {row["rendering_id"]: row for row in self.table_rows(final, self.rendering_path)}
        for old in self.old_rows:
            expected = {**old, "status": "shortlisted"} if old["rendering_id"] == "REND-000001" else old
            self.assertEqual(rows[old["rendering_id"]], expected)
        middle_row = next(row for row in self.table_rows(middle, self.rendering_path)
                          if row["rendering_id"] == first["rendering_id"])
        self.assertEqual(rows[first["rendering_id"]], {**middle_row, "status": "shortlisted"})
        self.assertEqual(self.signer.item(final, "NOM-000002")["item_record"],
                         self.signer.item(self.initial, "NOM-000002")["item_record"])
        original_use = self.initial["current_view"].read_jsonl(self.asset)[0]
        current_use = final["current_view"].read_jsonl(self.asset)[0]
        for field in ("raw_source", "history", "association", "current_cultural_transfer_successor"):
            self.assertEqual(current_use[field], original_use[field])
        self.assertEqual(final["current_view"].read_bytes(self.asset).splitlines(keepends=True)[1:],
                         self.initial["current_view"].read_bytes(self.asset).splitlines(keepends=True)[1:])
        native = [entry["chain"] for entry in delta.read_current_successor_chains(final)
                  if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(native), 2)
        for chain, revision in zip(native, (first, second)):
            self.assertEqual(chain["document"], revision["document"])
            self.assertEqual(chain["document"]["payload"]["renderings"], [revision["proposal"]])
            self.assertEqual(len(set(chain["recorded_task_ids"])), 3)
            for name, raw in revision["report_bytes"].items():
                self.assertEqual(chain["evidence_view"].read_bytes(name), raw)

        # Exercise the actual default command, not just the lower-level table
        # loader. Only the temporary checkout location is substituted.
        store_name = self.store.relative_to(self.root).as_posix()
        config_path = self.root / "project.json"
        original_config = config_path.read_bytes() if config_path.exists() else None
        config_path.write_bytes(delta._encoded({"editorial_store": store_name}))
        before_read = {path.relative_to(self.root).as_posix(): path.read_bytes()
                       for path in self.root.rglob("*") if path.is_file()}
        packets = []
        try:
            for explicit in (False, True):
                arguments = ["editorial-current-read", "--item", self.item_id]
                if explicit:
                    arguments += ["--editorial-store", store_name]
                output, error = io.StringIO(), io.StringIO()
                with mock.patch.object(pipeline, "ROOT", self.root), \
                        contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
                    code = pipeline.main(arguments)
                self.assertEqual((code, error.getvalue()), (0, ""))
                packet = json.loads(output.getvalue())
                self.assertEqual(packet.pop("content_source"), "explicit-store" if explicit else "project-config-store")
                packets.append(packet)
            self.assertEqual(packets[0], packets[1])
            packet = packets[0]
            self.assertEqual(packet["version_id"], final["version_id"])
            self.assertEqual(packet["pointer_sha256"], final["publication"]["pointer_sha256"])
            self.assertEqual(packet["item_ids"], [self.item_id])
            self.assertEqual(len(packet["items"]), 1)
            selected = packet["items"][0]
            self.assertEqual(selected["item"], self.signer.item(final))
            self.assertEqual(selected["selected_candidate"], rows[second["rendering_id"]])
            self.assertEqual(selected["actual_uses"][0]["record"], current_use)
            self.assertEqual(packet["m2_current"]["items"][0]["tables"]["items"][0]["row"]["zh_form"], "合成名称")
            responsibilities = [row["revision_responsibility"] for row in packet["local_successors"]
                                if "revision_responsibility" in row]
            self.assertEqual(len(responsibilities), 2)
            for responsibility, revision in zip(responsibilities, (first, second)):
                self.assertEqual(responsibility["document"], revision["document"])
                payload = responsibility["document"]["payload"]
                self.assertEqual(payload["renderings"], [revision["proposal"]])
                self.assertEqual(payload["conditions"], revision["document"]["payload"]["conditions"])
                self.assertEqual(len(set(responsibility["recorded_task_ids"])), 3)
                self.assertEqual(len(responsibility["reports"]), 3)
                for report in responsibility["reports"]:
                    self.assertEqual(report["text"].encode(), revision["report_bytes"][report["path"]])
                self.assertFalse(responsibility["formal_acceptance"])
            self.assertEqual(before_read, {path.relative_to(self.root).as_posix(): path.read_bytes()
                                          for path in self.root.rglob("*") if path.is_file()})
        finally:
            if original_config is None:
                config_path.unlink()
            else:
                config_path.write_bytes(original_config)
        self.signer.assert_sources_unchanged()

    def test_wrong_planned_id_and_wrong_current_before_reject_without_commit(self):
        for label, mutate, pattern in (
            ("allocation", lambda p: p["changes"][0].update(after="REND-999998"), "allocation|planned|rendering|selection"),
            ("before", lambda p: p["changes"][0].update(before="REND-999997"), "before mismatch"),
        ):
            with self.subTest(label=label):
                self.signer.assert_rejected_without_pointer_change(self.revision(mutate=mutate), pattern=pattern)

    def test_missing_use_or_inherited_old_use_is_not_complete_new_naming(self):
        for label, mutate in (
            ("missing-domain", lambda p: p.update(consumers=[row for row in p["consumers"] if "table" in row])),
            ("stale-use-selection", lambda p: p["consumers"][0].update(operations=[])),
            ("missing-termbase-target", lambda p: p.update(consumers=[row for row in p["consumers"]
                if row.get("table") not in {self.owner_path, self.alias_path}])),
        ):
            with self.subTest(label=label):
                self.signer.assert_rejected_without_pointer_change(
                    self.revision(mutate=mutate), pattern="consumer|domain|rendering|selection|propagat")

    def test_explicit_alias_target_changes_alias_but_preserves_owner_main_name(self):
        original_owner = self.initial["current_view"].read_bytes(self.owner_path)
        original_promotion = copy.deepcopy(self.signer.item(self.initial)["item_record"]["exact_current_projection"]["promotion"])
        alias_target = {"table": self.alias_path, "row_key": {"alias_id": "ALIAS-000001"}, "field": "en_alias"}

        def alias_only(payload):
            payload["renderings"][0]["target"] = copy.deepcopy(alias_target)
            payload["consumers"] = [row for row in payload["consumers"] if row.get("table") != self.owner_path]

        revision = self.revision(self.initial, mutate=alias_only)
        self.assertEqual(revision["document"]["payload"]["renderings"][0]["target"], alias_target)
        self.assertFalse(any(row.get("table") == self.owner_path for row in revision["document"]["payload"]["consumers"]))
        self.signer.advance(revision)
        final = self.signer.load()
        self.assert_current_rendering(final, revision, owner_english=original_promotion["owner_rows"][0]["en_preferred"])
        self.assertEqual(final["current_view"].read_bytes(self.owner_path), original_owner)
        promotion = self.signer.item(final)["item_record"]["exact_current_projection"]["promotion"]
        self.assertEqual(promotion["owner_rows"], original_promotion["owner_rows"])
        self.assertEqual(promotion["owner_id"], original_promotion["owner_id"])
        expected_alias = {**original_promotion["matching_alias_rows"][0],
                          "en_alias": revision["proposal"]["candidate"]["english_form"]}
        self.assertEqual(promotion["matching_alias_rows"], [expected_alias])
        self.assertEqual(final["current_view"].read_bytes(self.alias_path).splitlines(keepends=True)[2:],
                         self.initial["current_view"].read_bytes(self.alias_path).splitlines(keepends=True)[2:])
        self.assertEqual(self.signer.item(final, "NOM-000002")["item_record"],
                         self.signer.item(self.initial, "NOM-000002")["item_record"])
        native = [entry["chain"] for entry in delta.read_current_successor_chains(final)
                  if entry["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(native), 1)
        self.assertEqual(native[0]["document"], revision["document"])
        self.assertEqual(len(set(native[0]["recorded_task_ids"])), 3)
        for name, raw in revision["report_bytes"].items():
            self.assertEqual(native[0]["evidence_view"].read_bytes(name), raw)
        self.signer.assert_sources_unchanged()

    def test_stale_pointer_and_changed_candidate_after_review_reject_without_commit(self):
        revision = self.revision()
        self.signer.assert_rejected_without_pointer_change(revision, pointer="0" * 64, pattern="compare-and-swap")
        changed = copy.deepcopy(revision["document"])
        changed["payload"]["renderings"][0]["candidate"]["literary_conditions"]["exceptions"].append("Unsigned exception")
        revision["path"].write_bytes(delta._encoded(changed))
        self.signer.assert_rejected_without_pointer_change(revision, pattern="subject|chain|receipt")

    def test_failed_commit_issues_no_current_id_and_retry_preserves_same_allocation(self):
        revision = self.revision()
        pointer = self.store / "current.json"
        before = pointer.read_bytes()
        with mock.patch.object(delta, "commit_editorial_pointer", side_effect=OSError("isolated rendering commit failure")) as commit:
            with self.assertRaisesRegex(OSError, "isolated rendering commit failure"):
                self.signer.advance(revision)
        self.assertEqual(commit.call_count, 1)
        self.assertEqual(pointer.read_bytes(), before)
        current = self.signer.load()
        self.assertEqual(current["current_view"].read_bytes(self.rendering_path), self.initial["current_view"].read_bytes(self.rendering_path))
        self.assertNotIn(revision["rendering_id"], {row["rendering_id"] for row in current["inputs"]["nomenclature"]["rendering-candidates"]})
        self.signer.advance(revision)
        final = self.signer.load()
        self.assert_current_rendering(final, revision)
        ids = [row["rendering_id"] for row in final["inputs"]["nomenclature"]["rendering-candidates"]]
        self.assertEqual(ids.count(revision["rendering_id"]), 1)
        committed = pointer.read_bytes()
        self.assertTrue(self.signer.advance(revision)["already_applied"])
        self.assertEqual(pointer.read_bytes(), committed)
        self.signer.assert_sources_unchanged()


if __name__ == "__main__":
    unittest.main()
