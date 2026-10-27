"""Private, bounded v2 checks on actual TP96-0042 and one retained origin.

No literary validation, real candidate construction or formal writes.
"""
from __future__ import annotations

import copy
import csv
import io
import json
import sys
import unittest

sys.dont_write_bytecode = True
import independent_checks as prior

p = prior.p
COUNTS = {"strict_claim_fields": 0, "strict_source_fields": 0,
          "governance_only_positive": 0, "missing_dependency_negatives": 0,
          "order_only_positive": 0, "retained_origin_subject_negatives": 0}


class ActualBoundaryChecks(unittest.TestCase):
    def setUp(self):
        self.fixture = prior.SharedDependencyChecks(
            "test_actual_unchanged_shared_group_and_own_source_drift")
        self.fixture.setUp()

    def test_all_selected_claim_schema_fields_except_governance_stay_strict(self):
        f = self.fixture
        for field in p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"]:
            values = copy.deepcopy(f.origins)
            row = next(x for x in values if x["claim_id"] == "ZHOR-019253")
            row[field] += " [private bounded mutation]"
            with self.subTest(field=field):
                if field == "evidence_receipt_id":
                    f.check(origins=values)
                    COUNTS["governance_only_positive"] += 1
                else:
                    with self.assertRaisesRegex(p.PipelineError, "changed Chinese claim"):
                        f.check(origins=values)
                    COUNTS["strict_claim_fields"] += 1
        with self.assertRaisesRegex(p.PipelineError, "changed Chinese claim"):
            f.check(origins=[x for x in f.origins if x["claim_id"] != "ZHOR-019253"])
        COUNTS["missing_dependency_negatives"] += 1
        f.check(origins=list(reversed(f.origins)))
        COUNTS["order_only_positive"] += 1

    def test_all_shared_other_member_source_schema_fields_stay_strict(self):
        f = self.fixture
        source_id = "SRC-M2-TP96-045"
        for field in p.RESEARCH_SOURCE_HEADER:
            values = copy.deepcopy(f.sources)
            values[source_id][field] += " [private bounded mutation]"
            with self.subTest(field=field), self.assertRaisesRegex(p.PipelineError, "changed Chinese source"):
                f.check(sources=values)
            COUNTS["strict_source_fields"] += 1
        values = copy.deepcopy(f.sources)
        del values[source_id]
        with self.assertRaisesRegex(p.PipelineError, "changed Chinese source"):
            f.check(sources=values)
        COUNTS["missing_dependency_negatives"] += 1

    def test_unselected_retained_origin_content_still_changes_complete_m2_item_subject(self):
        f = self.fixture
        item_id = "NOM-002121"
        with (p.NOMENCLATURE_DIR / "items.tsv").open(encoding="utf-8-sig", newline="") as stream:
            item = next(row for row in csv.DictReader(stream, delimiter="\t") if row["item_id"] == item_id)
        with (p.NOMENCLATURE_DIR / "forms.tsv").open(encoding="utf-8-sig", newline="") as stream:
            forms = [row for row in csv.DictReader(stream, delimiter="\t") if row["item_id"] == item_id]
        tables = {"forms": forms, "chinese-origins": [x for x in f.origins if x["item_id"] == item_id],
                  "name-analysis": [x for x in prior.ACTUAL_NAMES if x["item_id"] == item_id]}
        claim = next(x for x in tables["chinese-origins"] if x["claim_id"] == "ZHOR-003990")
        self.assertNotIn(claim["source_id"], f.sources)
        baseline = p.nomenclature_item_subject_sha256(
            item_id, "M2", item_owners={item_id: item}, tables=tables)
        for field in ("claim_text", "source_id", "notes"):
            values = copy.deepcopy(tables)
            next(x for x in values["chinese-origins"] if x["claim_id"] == claim["claim_id"])[field] += " [offline]"
            with self.subTest(field=field):
                self.assertNotEqual(baseline, p.nomenclature_item_subject_sha256(
                    item_id, "M2", item_owners={item_id: item}, tables=values))
            COUNTS["retained_origin_subject_negatives"] += 1


if __name__ == "__main__":
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ActualBoundaryChecks))
    after = {str(x.relative_to(prior.ROOT)): p.sha256_bytes(x.read_bytes()) for x in prior.PROTECTED_PATHS}
    data = {"tests_run": result.testsRun,
            "failures": [{"test": str(t), "traceback": text} for t, text in result.failures],
            "errors": [{"test": str(t), "traceback": text} for t, text in result.errors],
            "completed_subchecks": COUNTS,
            "formal_before": prior.BEFORE, "formal_after": after,
            "protected_formal_files_unchanged": prior.BEFORE == after}
    (prior.BASE / "boundary-results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (prior.BASE / "boundary-tests.log").write_text(stream.getvalue(), encoding="utf-8")
    print(stream.getvalue())
    print(json.dumps({k: data[k] for k in ("tests_run", "completed_subchecks", "protected_formal_files_unchanged")}))
