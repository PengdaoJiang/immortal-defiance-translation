"""Finite combined-route regressions; all literary data is synthetic."""
import copy
import unittest
from unittest import mock

import test_m2_inherited_counter as inherited

p = inherited.p


class CurrentIntegrationTests(unittest.TestCase):
    setUp = inherited.CounterTests.setUp
    prepare_inherited = inherited.CounterTests.prepare_inherited
    rehash = inherited.CounterTests.rehash
    replace_chain_texts = inherited.CounterTests.replace_chain_texts
    tp = inherited.CounterTests.tp

    def add_historical_claim(self):
        self.prepare_inherited()
        row = dict(self.fx.tables["chinese-origins"][0], claim_id="ZHOR-000002",
                   source_id="SRC-HISTORICAL-NOT-SELECTED", evidence_receipt_id="old-history")
        self.fx.tables["chinese-origins"].append(row)
        self.fx.sync()
        return row

    def source_check(self, report):
        formal = self.fx.root / "formal-prefix.tsv"
        self.fx.tsv(formal, p.RESEARCH_SOURCE_HEADER, [])
        with mock.patch.object(p, "RESEARCH_SOURCES_PATH", formal):
            p._validate_m2_external_v2_source_registry(self.fx.sources,
                candidate_origin_path=self.fx.nom / "chinese-origins.tsv", candidate_report=report)

    def test_current_nom_source_is_selected(self):
        self.prepare_inherited()
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.source_check(report)

    def test_current_tp_source_is_selected(self):
        self.tp()
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.source_check(report)

    def test_unused_append_still_rejected(self):
        self.prepare_inherited()
        extra = dict(self.fx.source_rows[0], source_id="SRC-UNSELECTED")
        self.fx.source_rows.append(extra)
        self.fx.sync()
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        with self.assertRaisesRegex(p.PipelineError, "only sources selected"):
            self.source_check(report)

    def test_invalid_current_report_cannot_install_sources(self):
        self.prepare_inherited()
        report = self.fx.validate()
        report["valid"] = False
        with self.assertRaisesRegex(p.PipelineError, "valid current nomenclature report"):
            self.source_check(report)

    def test_history_can_retain_an_unselected_source_id(self):
        row = copy.deepcopy(self.add_historical_claim())
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(row, self.fx.tables["chinese-origins"][-1])
        self.source_check(report)

    def test_historical_receipt_is_not_a_subject_cycle(self):
        row = self.add_historical_claim()
        before = self.fx.validate()
        row["evidence_receipt_id"] = "different-old-history"
        self.fx.sync()
        after = self.fx.validate()
        self.assertTrue(after["valid"], after["errors"])
        self.assertEqual(before["chinese_projection_sha256"], after["chinese_projection_sha256"])

    def test_historical_literary_content_still_changes_subject(self):
        row = self.add_historical_claim()
        original = row.copy()
        before = self.fx.validate()["chinese_projection_sha256"]
        for field, value in (("claim_text", "不同的历史命题"),
                             ("source_id", "SRC-OTHER-HISTORY"), ("status", "superseded")):
            with self.subTest(field=field):
                row.clear()
                row.update(original)
                row[field] = value
                self.fx.sync()
                self.assertNotEqual(before, self.fx.validate()["chinese_projection_sha256"])


if __name__ == "__main__":
    unittest.main()
