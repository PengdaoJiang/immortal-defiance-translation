"""Contract tests for direct, hash-locked inheritance of readable M2 P/C/A."""
import copy
import unittest

import test_m2_external_route as fixtures

p = fixtures.p
TASKS = [
    "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
    "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
    "cccccccc-cccc-cccc-cccc-cccccccccccc",
]


class InheritedChainTests(unittest.TestCase):
    setUp = fixtures.ExternalRouteTests.setUp

    def prepare_inherited(self, *, include_name=False):
        self.fx.add_external("reuse")
        self.fx.tables["dossiers"] = []
        self.fx.receipts = []
        claim = self.fx.tables["chinese-origins"][0]
        claim["evidence_receipt_id"] = ""
        positive = self.fx.group
        positive["input_ids"] = ["item:NOM-000001"]
        positive["evidence"] = []
        excerpt = "NOM-000001：合成文化义与本书改写有别。SU-000001-P0001"
        if include_name:
            name = {field: "" for field in p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"]}
            name.update(
                name_analysis_id="NAME-000001",
                item_id="NOM-000001",
                structure_type="nickname",
                literal_elements="昵称结构",
                status="reviewed",
            )
            self.fx.tables["name-analysis"] = [name]
            excerpt = "NOM-000001：昵称结构；合成文化义与本书改写有别。SU-000001-P0001"

        folder = self.fx.root / "data/nomenclature/discovery"
        producer_path = folder / "inherited.producer.md"
        review_path = folder / "inherited.counter-review.md"
        adjudication_path = folder / "inherited.adjudication.md"
        producer_path.parent.mkdir(parents=True, exist_ok=True)
        producer_text = (
            "Producer scope NOM-000001. Source https://example.test/chinese. "
            "Local use SU-000001-P0001. 合成文化义与本书改写有别。"
        )
        if include_name:
            producer_text += "\nsubject_sha256: " + "A" * 64 + "\n"
        producer_path.write_text(producer_text, encoding="utf-8")
        producer_ref = self.fx.ref(producer_path)
        review_path.write_text(
            f"Counter task {TASKS[1]} reviewed producer task {TASKS[0]}; "
            f"producer output SHA256 {producer_ref['sha256']}. "
            "NOM-000001 SU-000001-P0001 合成文化义与本书改写有别。",
            encoding="utf-8",
        )
        review_ref = self.fx.ref(review_path)
        disposition_excerpt = "Disposition adopted-with-limits."
        adjudication_path.write_text(
            f"Adjudicator {TASKS[2]}; producer {TASKS[0]}; counter-reviewer {TASKS[1]}. "
            f"Locked producer SHA256 {producer_ref['sha256']} and counter-review SHA256 {review_ref['sha256']}. "
            f"{disposition_excerpt} {excerpt}",
            encoding="utf-8",
        )
        adjudication_ref = self.fx.ref(adjudication_path)
        refs = [producer_ref, review_ref, adjudication_ref]
        positive["evidence"] = refs
        member = {
            "item_id": "NOM-000001",
            "input_ids": ["item:NOM-000001"],
            "external_claims": [],
            "reviewed_scope": {
                "artifact": review_ref, "start_line": 1, "end_line": 1,
                "sha256": p.sha256_text(review_path.read_text(encoding="utf-8")),
            },
            "claim_ids": ["ZHOR-000001"],
            "source_ids": ["SRC-TEST-CULTURE"],
            "name_analysis_ids": ["NAME-000001"] if include_name else [],
            "local_anchors": copy.deepcopy(positive["local_anchors"]),
            "adjudication_excerpt": excerpt,
            "projection_sha256": "",
        }
        member["projection_sha256"] = p.canonical_payload_sha256(
            p._m2_external_inherited_member_projection(
                positive,
                member,
                tables=self.fx.tables,
                source_metadata={row["source_id"]: row for row in self.fx.source_rows},
            )
        )
        positive["inherited_chain"] = {
            "schema_version": 2,
            "producer": {"task_id": TASKS[0], "artifact": producer_ref},
            "counter_review": {
                "task_id": TASKS[1],
                "artifact": review_ref,
                "locks_producer_sha256": producer_ref["sha256"],
            },
            "adjudication": {
                "task_id": TASKS[2],
                "artifact": adjudication_ref,
                "locks_counter_review_sha256": review_ref["sha256"],
                "disposition": "adopted-with-limits",
                "disposition_excerpt": disposition_excerpt,
            },
            "members": [member],
        }
        if include_name:
            # A reviewed name requires an actual matching review record, even
            # when its cultural chain is inherited. These are fixture IDs only.
            for index, (role, ref) in enumerate(zip(
                    ("producer", "counter-reviewer", "adjudicator"), refs)):
                self.fx.receipts.append(dict(
                    receipt_id=f"RCP-20261003-{index + 1:04d}", task_id=TASKS[index],
                    role=role, stage="M2", scope_id="M2-N1-INHERITED-TEST",
                    input_sha256="A" * 64 if index == 0 else refs[index - 1]["sha256"],
                    output_path=ref["path"], output_sha256=ref["sha256"],
                    review_of_receipt_id="" if index == 0 else f"RCP-20261003-{index:04d}",
                    context_policy="isolated-context" if index == 1 else "full-context",
                    status="accepted" if index == 2 else "completed",
                    created_at=f"2026-10-03T10:00:0{index}Z",
                    notes="SYNTHETIC FIXTURE ONLY; not real task attribution."))
            self.fx.tables["name-analysis"][0]["review_receipt_id"] = "RCP-20261003-0002"
        negative = copy.deepcopy(positive)
        negative.pop("inherited_chain")
        negative.update(
            group_id="M2-SCREEN-TP-001",
            input_ids=["TP-001"],
            mode="no-additional-external",
            item_ids=[],
            required_claim_ids=[],
            evidence=[self.fx.locks[2]],
            destination=None,
        )
        self.fx.screening["dispositions"] = [positive, negative]
        self.fx.sync()
        return positive, member

    def assert_inherited_invalid(self, message):
        self.fx.sync()
        report = self.fx.validate()
        self.assertFalse(report["valid"], report["errors"])
        self.assertIn(message, "\n".join(report["errors"]))

    def project_with_reviews(self, report, review_records, *, create=True):
        if create:
            self.fx.project(report)
        _, review_row, adjudication_row = self.fx.receipts[-3:]
        review_path = self.fx.root / review_row["output_path"]
        review = p.load_json(review_path)
        review["group_reviews"] = review_records
        self.fx.write(review_path, review)
        review_row["output_sha256"] = p.sha256_bytes(review_path.read_bytes())
        adjudication_row["input_sha256"] = review_row["output_sha256"]
        adjudication_path = self.fx.root / adjudication_row["output_path"]
        adjudication = p.load_json(adjudication_path)
        adjudication["review_output_sha256"] = review_row["output_sha256"]
        adjudication["group_adjudications"] = [
            {**row, "disposition": "accepted"} for row in review_records
        ]
        self.fx.write(adjudication_path, adjudication)
        adjudication_row["output_sha256"] = p.sha256_bytes(adjudication_path.read_bytes())
        self.fx.tsv(self.fx.registry, p.TASK_RECEIPT_HEADER, self.fx.receipts)
        return p.validate_m2_nomenclature_snapshot(
            report, self.fx.critical, snapshot_path=self.fx.snapshot, receipt_path=self.fx.registry
        )

    def test_valid_inherited_readable_chain_needs_no_future_n1_json_or_receipts(self):
        self.prepare_inherited()
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["chinese_research_complete"], report["errors"])
        self.assertEqual(report["external_screening"]["inherited_item_ids"], ["NOM-000001"])
        self.assertEqual(report["accepted_m2_dossiers"], 1)

    def test_same_task_id_is_rejected(self):
        positive, _ = self.prepare_inherited()
        positive["inherited_chain"]["counter_review"]["task_id"] = TASKS[0]
        self.assert_inherited_invalid("three distinct task_id")

    def test_counter_review_and_adjudication_must_lock_predecessor_outputs(self):
        positive, _ = self.prepare_inherited()
        positive["inherited_chain"]["counter_review"]["locks_producer_sha256"] = "0" * 64
        self.assert_inherited_invalid("does not lock the inherited producer")
        positive["inherited_chain"]["counter_review"]["locks_producer_sha256"] = (
            positive["inherited_chain"]["producer"]["artifact"]["sha256"]
        )
        positive["inherited_chain"]["adjudication"]["locks_counter_review_sha256"] = "0" * 64
        self.assert_inherited_invalid("does not lock the inherited counter-review")

    def test_unrelated_member_is_rejected(self):
        positive, member = self.prepare_inherited()
        unrelated = copy.deepcopy(member)
        unrelated["item_id"] = "NOM-000002"
        unrelated["input_ids"] = ["TP-001"]
        positive["input_ids"].append("TP-001")
        self.fx.screening["dispositions"].pop()
        positive["inherited_chain"]["members"].append(unrelated)
        self.assert_inherited_invalid("member item is unknown")

    def test_changed_claim_payload_is_rejected(self):
        self.prepare_inherited()
        self.fx.tables["chinese-origins"][0]["claim_text"] = "改写为未裁定的新主张。"
        self.assert_inherited_invalid("projection has drifted")

    def test_changed_source_metadata_is_rejected(self):
        self.prepare_inherited()
        self.fx.source_rows[0]["title"] = "改写后的来源题名"
        self.assert_inherited_invalid("projection has drifted")

    def test_changed_anchor_is_rejected(self):
        positive, member = self.prepare_inherited()
        positive["local_anchors"][0]["sha256"] = "0" * 64
        member["local_anchors"][0]["sha256"] = "0" * 64
        self.assert_inherited_invalid("local source anchor is unknown")

    def test_missing_adjudication_disposition_is_rejected(self):
        positive, _ = self.prepare_inherited()
        positive["inherited_chain"]["adjudication"].pop("disposition")
        self.assert_inherited_invalid("inherited adjudication structure differs")

    def test_name_analysis_uses_inherited_counter_review_identity(self):
        self.prepare_inherited(include_name=True)
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.fx.tables["name-analysis"][0]["review_receipt_id"] = ""
        self.assert_inherited_invalid("independent Chinese name review: task receipt is missing or unknown")
        self.fx.tables["name-analysis"][0]["review_receipt_id"] = "RCP-20261004-0001"
        member = self.fx.group["inherited_chain"]["members"][0]
        member["projection_sha256"] = p.canonical_payload_sha256(
            p._m2_external_inherited_member_projection(
                self.fx.group,
                member,
                tables=self.fx.tables,
                source_metadata={row["source_id"]: row for row in self.fx.source_rows},
            )
        )
        self.assert_inherited_invalid("independent Chinese name review: task receipt is missing or unknown")

    def test_no_additional_research_ignores_unrelated_invalid_active_dossier(self):
        dossier = {field: "" for field in p.NOMENCLATURE_TABLE_SCHEMAS["dossiers"]}
        dossier.update(
            dossier_id="DOS-000099",
            item_id="NOM-000001",
            stage="M2",
            research_batch_id="M2-N1-OLD-INVALID",
            dossier_path="data/governance/dossiers/missing.json",
            producer_receipt_id="RCP-20261004-9991",
            review_receipt_id="RCP-20261004-9992",
            adjudication_receipt_id="RCP-20261004-9993",
            status="accepted",
        )
        self.fx.tables["dossiers"] = [dossier]
        self.fx.sync()
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["chinese_research_complete"], report["errors"])

    def test_referenced_failed_n1_chain_still_blocks_positive_group(self):
        self.fx.add_external("reuse")
        self.fx.tables["dossiers"][0]["status"] = "unresolved"
        self.fx.receipts[-1]["status"] = "unresolved"
        self.fx.sync()
        report = self.fx.validate()
        self.assertFalse(report["valid"], report["errors"])
        self.assertIn("required external research", "\n".join(report["errors"]))

    def test_positive_mapping_is_project_bound_without_second_literary_research(self):
        self.prepare_inherited()
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        group = self.fx.group
        record = {"group_id": group["group_id"], "record_sha256": p.canonical_payload_sha256(group),
                  "disposition": "pass", "checked_input_ids": group["input_ids"]}
        # Current PROJECT checks exact inheritance/projection, not sources anew.
        self.assertFalse(self.project_with_reviews(report, [])["complete"])
        snapshot = self.project_with_reviews(report, [record], create=False)
        self.assertTrue(snapshot["complete"], snapshot["errors"])
        self.fx.group["limits"] = "A different current limit."
        self.fx.sync()
        changed = self.fx.validate()
        stale = p.validate_m2_nomenclature_snapshot(
            changed, self.fx.critical, snapshot_path=self.fx.snapshot, receipt_path=self.fx.registry
        )
        self.assertFalse(stale["complete"])

    def test_identity_change_remains_project_reviewed(self):
        self.fx.group["identity_change"] = True
        self.fx.sync()
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        unchecked = self.project_with_reviews(report, [])
        self.assertFalse(unchecked["complete"])
        group = report["external_screening"]["groups"][0]
        record = {
            "group_id": group["group_id"],
            "record_sha256": p.canonical_payload_sha256(group),
            "disposition": "pass",
            "checked_input_ids": group["input_ids"],
        }
        checked = self.project_with_reviews(report, [record], create=False)
        self.assertTrue(checked["complete"], checked["errors"])


if __name__ == "__main__":
    unittest.main()
