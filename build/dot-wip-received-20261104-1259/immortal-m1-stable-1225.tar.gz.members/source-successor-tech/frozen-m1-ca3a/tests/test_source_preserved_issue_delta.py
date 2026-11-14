"""Synthetic byte comparisons only: no real receipts or literary acceptance."""
from __future__ import annotations

import copy
import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from scripts import novel_pipeline as p


def tsv(header, rows):
    return ("\t".join(header) + "\n" + "".join(
        "\t".join(row[key] for key in header) + "\n" for row in rows)).encode()


class PreservedSourceIssueDeltaTests(unittest.TestCase):
    def setUp(self):
        self.lines = ["　　甲犯人乙", "　　甲一切未知乙", "　　甲凄后乙"]
        specifications = [("SU-000001-P0001", 1, "犯人", 3, 5),
                          ("SU-000001-P0002", 2, "一切未知", 3, 7),
                          ("SU-000002-P0001", 3, "凄后", 3, 5)]
        paragraphs, issues, links, anchors = [], [], [], []
        for index, (pid, line, observed, start, end) in enumerate(specifications, 1):
            sid = pid.rsplit("-P", 1)[0]
            value = self.lines[line - 1]
            issue_id = f"ISSUE-TEST-{index:04d}"
            paragraphs.append(dict(paragraph_id=pid, source_unit_id=sid, source_line=line,
                zh_diplomatic=value, zh_critical=value, diplomatic_sha256=p.sha256_text(value),
                critical_sha256=p.sha256_text(value)))
            issues.append(dict(zip(p.ISSUE_HEADER, [issue_id, "high", "interpretive", "accepted",
                str(line), observed, "Synthetic retained reading, not a source judgment.", "high",
                "Synthetic test evidence only.", "No receipt or acceptance is created."])))
            links.append(dict(zip(p.ISSUE_SCOPE_HEADER,
                [issue_id, sid, "unresolved-source-condition", "Synthetic comparison fixture."])))
            anchors.append(dict(issue_id=issue_id, paragraph_id=pid, source_line=line,
                start=start, end=end, observed=observed, paragraph_sha256=p.sha256_text(value)))
        source = {"baseline": ("\r\n".join(self.lines) + "\r\n").encode(),
                  "critical": ("\r\n".join(self.lines) + "\r\n").encode(),
                  "paragraphs": ("\n".join(json.dumps(row, ensure_ascii=False) for row in paragraphs) + "\n").encode(),
                  "source_units": b'{"test": "non-production source projection"}\n'}
        before = {"data/editorial/patches.json": b'{"patches": []}\n',
                  "data/editorial/typo-candidates.tsv": b"candidate_id\tstatus\n",
                  "data/editorial/issues.tsv": tsv(p.ISSUE_HEADER, []),
                  "data/editorial/issue-scopes.tsv": tsv(p.ISSUE_SCOPE_HEADER, [])}
        after = dict(before)
        after["data/editorial/issues.tsv"] = tsv(p.ISSUE_HEADER, issues)
        after["data/editorial/issue-scopes.tsv"] = tsv(p.ISSUE_SCOPE_HEADER, links)
        self.prior_rows = [dict(zip(p.CHINESE_REVIEW_HEADER, [
            f"SU-{number:06d}", "source-unit", "V01", str(number), "1", "approved", "A" * 64,
            "", "", "", "", "", "", "Existing synthetic scope payload."])) for number in range(1, 5)]
        self.next_rows = copy.deepcopy(self.prior_rows)
        notes = {"SU-000001": "Two synthetic retained readings.", "SU-000002": "One synthetic retained reading."}
        for row in self.next_rows:
            sid = row["scope_id"]
            if sid in notes:
                row.update(review_status="unresolvable", notes=notes[sid],
                           issue_ids=";".join(link["issue_id"] for link in links if link["scope_id"] == sid))
        self.kw = dict(before_ledgers=before, after_ledgers=after,
            reviewed=dict(schema_version=1, source_sha256s={key: p.sha256_bytes(raw) for key, raw in source.items()},
                          issues=issues, issue_scopes=links, anchors=anchors, scope_notes=notes),
            before_source=source, after_source=dict(source),
            before_alignment=tsv(p.CHINESE_REVIEW_HEADER, self.prior_rows),
            after_alignment=tsv(p.CHINESE_REVIEW_HEADER, self.next_rows),
            batch_scope_ids=["SU-000001", "SU-000002", "SU-000003"])

    def check(self):
        return p._source_preserved_issue_delta(**self.kw)

    def reseal_rows(self):
        self.kw["after_alignment"] = tsv(p.CHINESE_REVIEW_HEADER, self.next_rows)

    def reseal_appends(self):
        self.kw["after_ledgers"]["data/editorial/issues.tsv"] = tsv(p.ISSUE_HEADER, self.kw["reviewed"]["issues"])
        self.kw["after_ledgers"]["data/editorial/issue-scopes.tsv"] = tsv(p.ISSUE_SCOPE_HEADER, self.kw["reviewed"]["issue_scopes"])

    def test_exact_three_issue_delta_is_only_a_comparison(self):
        result = self.check()
        self.assertTrue(result["checked_delta_only"])
        self.assertTrue(result["source_unchanged"])
        self.assertEqual(len(result["issue_ids"]), 3)
        self.assertEqual([row["scope_id"] for row in result["changed_scopes"]], ["SU-000001", "SU-000002"])
        self.assertNotIn("accepted", result)
        self.assertNotIn("valid", result)
        self.assertEqual(len(result["before_ledger_locks"]), 4)

    def test_pure_no_io_no_input_mutation(self):
        before = copy.deepcopy(self.kw)
        with mock.patch.object(Path, "open", side_effect=AssertionError("unexpected IO")), \
                mock.patch.object(p, "validate_task_receipts", side_effect=AssertionError("unexpected receipts")):
            self.check()
        self.assertEqual(self.kw, before)

    def test_each_source_class_change_is_rejected(self):
        for name in self.kw["after_source"]:
            with self.subTest(name=name):
                old = self.kw["after_source"][name]
                self.kw["after_source"][name] += b" "
                with self.assertRaises(p.PipelineError): self.check()
                self.kw["after_source"][name] = old

    def test_source_identity_must_match_reviewed_hash(self):
        self.kw["reviewed"]["source_sha256s"]["critical"] = "F" * 64
        with self.assertRaises(p.PipelineError): self.check()

    def test_unchanged_patch_and_typo_bytes_required(self):
        for name in ("data/editorial/patches.json", "data/editorial/typo-candidates.tsv"):
            with self.subTest(name=name):
                old = self.kw["after_ledgers"][name]
                self.kw["after_ledgers"][name] += b"\n"
                with self.assertRaises(p.PipelineError): self.check()
                self.kw["after_ledgers"][name] = old

    def test_old_ledger_bytes_cannot_be_reserialized(self):
        self.kw["after_ledgers"]["data/editorial/issues.tsv"] = self.kw["after_ledgers"]["data/editorial/issues.tsv"].replace(b"\n", b"\r\n")
        with self.assertRaises(p.PipelineError): self.check()

    def test_unreviewed_extra_append_is_rejected(self):
        self.kw["after_ledgers"]["data/editorial/issues.tsv"] += tsv(p.ISSUE_HEADER, [self.kw["reviewed"]["issues"][0]]).split(b"\n", 1)[1]
        with self.assertRaises(p.PipelineError): self.check()

    def test_unreviewed_proposal_edit_is_rejected(self):
        self.kw["after_ledgers"]["data/editorial/issues.tsv"] = self.kw["after_ledgers"]["data/editorial/issues.tsv"].replace(b"retained reading", b"invented correction", 1)
        with self.assertRaises(p.PipelineError): self.check()

    def test_duplicate_fresh_ids_are_rejected(self):
        self.kw["reviewed"]["issues"][1]["issue_id"] = self.kw["reviewed"]["issues"][0]["issue_id"]
        self.reseal_appends()
        with self.assertRaises(p.PipelineError): self.check()

    def test_preexisting_issue_id_is_not_fresh(self):
        self.kw["before_ledgers"]["data/editorial/issues.tsv"] = tsv(p.ISSUE_HEADER, [self.kw["reviewed"]["issues"][0]])
        self.kw["after_ledgers"]["data/editorial/issues.tsv"] = tsv(p.ISSUE_HEADER, [self.kw["reviewed"]["issues"][0], *self.kw["reviewed"]["issues"]])
        with self.assertRaises(p.PipelineError): self.check()

    def test_wrong_issue_category_or_disposition_rejected(self):
        for field, value in (("category", "variant"), ("status", "approved"), ("status", "open")):
            with self.subTest(field=field, value=value):
                original = self.kw["reviewed"]["issues"][0][field]
                self.kw["reviewed"]["issues"][0][field] = value
                self.reseal_appends()
                with self.assertRaises(p.PipelineError): self.check()
                self.kw["reviewed"]["issues"][0][field] = original
                self.reseal_appends()

    def test_approved_repair_link_rejected(self):
        self.kw["reviewed"]["issue_scopes"][0]["relation"] = "repair-applied"
        self.reseal_appends()
        with self.assertRaises(p.PipelineError): self.check()

    def test_misrouted_link_rejected(self):
        self.kw["reviewed"]["issue_scopes"][0]["scope_id"] = "SU-000003"
        self.reseal_appends()
        with self.assertRaises(p.PipelineError): self.check()

    def test_anchor_offsets_keep_fullwidth_indent(self):
        self.kw["reviewed"]["anchors"][0]["start"] -= 2
        self.kw["reviewed"]["anchors"][0]["end"] -= 2
        with self.assertRaises(p.PipelineError): self.check()

    def test_wrong_line_hash_or_observed_text_rejected(self):
        for field, value in (("source_line", 2), ("paragraph_sha256", "0" * 64), ("observed", "凡人"), ("start", True)):
            with self.subTest(field=field):
                old = self.kw["reviewed"]["anchors"][0][field]
                self.kw["reviewed"]["anchors"][0][field] = value
                with self.assertRaises(p.PipelineError): self.check()
                self.kw["reviewed"]["anchors"][0][field] = old

    def test_missing_or_duplicate_anchor_rejected(self):
        anchors = self.kw["reviewed"]["anchors"]
        self.kw["reviewed"]["anchors"] = anchors[:-1]
        with self.assertRaises(p.PipelineError): self.check()
        self.kw["reviewed"]["anchors"] = [anchors[0], anchors[0], anchors[2]]
        with self.assertRaises(p.PipelineError): self.check()

    def test_unreviewed_notes_rejected(self):
        self.next_rows[0]["notes"] += " An extra conclusion."
        self.reseal_rows()
        with self.assertRaises(p.PipelineError): self.check()

    def test_other_batch_governance_must_be_byte_projectively_unchanged(self):
        self.next_rows[3]["producer_receipt_id"] = "not-an-issued-receipt"
        self.reseal_rows()
        with self.assertRaises(p.PipelineError): self.check()

    def test_other_local_scope_payload_cannot_change(self):
        self.next_rows[2]["notes"] = "Changed unrelated judgment."
        self.reseal_rows()
        with self.assertRaises(p.PipelineError): self.check()

    def test_new_source_hash_cannot_be_hidden(self):
        self.next_rows[0]["source_critical_sha256"] = "F" * 64
        self.reseal_rows()
        with self.assertRaises(p.PipelineError): self.check()

    def test_no_repaired_status_shortcut(self):
        self.next_rows[0]["review_status"] = "repaired"
        self.reseal_rows()
        with self.assertRaises(p.PipelineError): self.check()

    def test_scope_order_coverage_and_batch_boundary(self):
        raw = self.kw["after_alignment"]
        self.next_rows.reverse()
        self.reseal_rows()
        with self.assertRaises(p.PipelineError): self.check()
        self.kw["after_alignment"] = raw
        self.kw["batch_scope_ids"] = ["SU-000001", "SU-000003"]
        with self.assertRaises(p.PipelineError): self.check()

    def test_empty_notes_and_multiline_fields_rejected(self):
        self.kw["reviewed"]["scope_notes"]["SU-000001"] = ""
        with self.assertRaises(p.PipelineError): self.check()
        self.kw["reviewed"]["scope_notes"]["SU-000001"] = "bad\nnotes"
        with self.assertRaises(p.PipelineError): self.check()

    def test_malformed_anchor_identity_is_pipeline_error(self):
        self.kw["reviewed"]["anchors"][0]["issue_id"] = []
        with self.assertRaises(p.PipelineError): self.check()

    def test_no_active_reconstructor_wiring_is_added(self):
        import ast
        module = ast.parse(Path(p.__file__).read_text())
        call_sites = [node for node in ast.walk(module) if isinstance(node, ast.Call)
                      and isinstance(node.func, ast.Name) and node.func.id == "_source_preserved_issue_delta"]
        self.assertEqual(call_sites, [])


if __name__ == "__main__":
    unittest.main()
