"""Independent bounded checks. Only private build fixtures may be written.

Real registry/NAME checks are read-only. Transaction fixtures intentionally stub
literary validators and are NOT acceptance evidence. Shared dependency negative
fixtures use the actual TP96-0042 graph, changing only a private in-memory copy.
"""
from __future__ import annotations

import copy
import csv
import io
import json
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[4]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p
from tests import test_m2_accepted_successor as author_tests

TEMP = BASE / "independent-temp"
TEMP.mkdir(exist_ok=True)
tempfile.tempdir = str(TEMP)
OBSERVATIONS: list[dict] = []


def rows(path, header):
    return p._read_exact_tsv_rows(path, header, label="independent read-only fixture")


PROTECTED_PATHS = [p.TASK_RECEIPTS_PATH, p.M2_NOMENCLATURE_SNAPSHOT_PATH,
                   p.M3_NAMING_SNAPSHOT_PATH, p.PILOT_APPROVAL_PATH,
                   p.STYLE_FREEZE_PATH, p.GATE_PATH,
                   ROOT / "scripts/novel_pipeline.py"]
BEFORE = {str(x.relative_to(ROOT)): p.sha256_bytes(x.read_bytes()) for x in PROTECTED_PATHS}
ACTUAL_RECEIPTS = p.validate_task_receipts()
if not ACTUAL_RECEIPTS["valid"]:
    raise RuntimeError(ACTUAL_RECEIPTS["errors"])
ACTUAL_NAMES = rows(p.NOMENCLATURE_DIR / "name-analysis.tsv", p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"])
WITNESS = p._m2_external_name_witness(snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH,
                                      receipts=ACTUAL_RECEIPTS)


@contextmanager
def transaction_fixture():
    fixture = author_tests.AcceptedTransactionTests("test_dry_run_zero_writes")
    fixture.setUp()
    try:
        yield fixture
    finally:
        fixture.doCleanups()


def connect_signed_transaction(fixture):
    row, document = fixture.signed_manifest_fixture()
    fixture.new[0].update(row)
    registry = fixture.candidate / "task-receipts.tsv"
    registry_rows = rows(registry, p.TASK_RECEIPT_HEADER)
    for value in registry_rows:
        if value["receipt_id"] == row["receipt_id"]:
            value.update(row)
    registry.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, registry_rows), encoding="utf-8")
    return document


class ActualNameChecks(unittest.TestCase):
    def test_default_actual_view_stays_strict_for_chinese_and_notes(self):
        good = p._m2_external_accepted_name_view(
            ACTUAL_NAMES, snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=ACTUAL_RECEIPTS)
        self.assertEqual(len(good), len(ACTUAL_NAMES))
        for field in ("literal_elements", "notes"):
            changed = copy.deepcopy(ACTUAL_NAMES)
            row = next(x for x in changed if x["name_analysis_id"] == "NAME-001275")
            row[field] += " [independent test, not proposed wording]"
            with self.subTest(field=field), self.assertRaisesRegex(p.PipelineError, "has drifted"):
                p._m2_external_accepted_name_view(
                    changed, snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=ACTUAL_RECEIPTS)

    def test_actual_1299_row_splice_preserves_every_current_english_cell(self):
        candidate = copy.deepcopy(WITNESS)
        # Governance is current, not the obsolete receipt cells in the witness.
        current_by_id = {row["name_analysis_id"]: row for row in ACTUAL_NAMES}
        for row in candidate:
            row["review_receipt_id"] = current_by_id[row["name_analysis_id"]]["review_receipt_id"]
        next(x for x in candidate if x["name_analysis_id"] == "NAME-001275")["literal_elements"] += " [offline only]"
        result = p._m2_successor_name_splice(ACTUAL_NAMES, WITNESS, candidate)
        for before, after in zip(ACTUAL_NAMES, result, strict=True):
            self.assertTrue(all(before[k] == after[k] for k in p.M2_NAME_ENGLISH_FIELDS))
        changed = [x for x, y in zip(result, ACTUAL_NAMES, strict=True) if x != y]
        self.assertEqual([x["name_analysis_id"] for x in changed], ["NAME-001275"])
        self.assertEqual(next(x for x in result if x["name_analysis_id"] == "NAME-001276"),
                         next(x for x in ACTUAL_NAMES if x["name_analysis_id"] == "NAME-001276"))


class SignedTransactionChecks(unittest.TestCase):
    def test_real_signed_input_checker_connected_to_transaction(self):
        with transaction_fixture() as fixture:
            document = connect_signed_transaction(fixture)
            with mock.patch.object(p, "_m2_signed_successor_inputs", author_tests.SIGNED_SUCCESSOR_INPUTS), \
                 mock.patch.object(p, "m2_nomenclature_snapshot_document", return_value=document):
                result = fixture.run_transaction()
            self.assertTrue(result["formal_acceptance"])  # Synthetic mechanical fixture only.
            installed = rows(fixture.name_path, p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"])[0]
            self.assertEqual(installed["literal_elements"], "new Chinese")
            self.assertEqual(installed["pinyin_form"], "Existing")
            OBSERVATIONS.append({"signed_checker_connected": True,
                                 "literary_validators": "stubs; no real P/C/A acceptance claimed"})

    def test_inconsistent_signed_candidate_input_output_rejected_before_writes(self):
        with transaction_fixture() as fixture:
            document = connect_signed_transaction(fixture)
            output_path = fixture.root / "output.json"
            output = json.loads(output_path.read_bytes())
            output["files"][0]["sha256"] = "F" * 64
            output_path.write_text(json.dumps(output), encoding="utf-8")
            producer_path = fixture.root / "producer.json"
            producer = json.loads(producer_path.read_bytes())
            producer["candidate_output_locks"]["sha256"] = p.sha256_bytes(output_path.read_bytes())
            producer_path.write_text(json.dumps(producer), encoding="utf-8")
            fixture.new[0]["output_sha256"] = p.sha256_bytes(producer_path.read_bytes())
            registry = fixture.candidate / "task-receipts.tsv"
            registry_rows = rows(registry, p.TASK_RECEIPT_HEADER)
            for row in registry_rows:
                if row["receipt_id"] == fixture.new[0]["receipt_id"]:
                    row.update(fixture.new[0])
            registry.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, registry_rows), encoding="utf-8")
            with mock.patch.object(p, "_m2_signed_successor_inputs", author_tests.SIGNED_SUCCESSOR_INPUTS), \
                 mock.patch.object(p, "m2_nomenclature_snapshot_document", return_value=document), \
                 mock.patch.object(p, "_atomic_replace_file_set") as install:
                with self.assertRaisesRegex(p.PipelineError, "input/output binding"):
                    fixture.run_transaction()
                install.assert_not_called()
            fixture.assert_unchanged()


class SharedDependencyChecks(unittest.TestCase):
    def setUp(self):
        self.directory = BASE / "shared-fixtures" / self._testMethodName
        self.directory.mkdir(parents=True, exist_ok=True)
        self.manifest_path = self.directory / "manifest.json"
        old_manifest_raw = p.NOMENCLATURE_MANIFEST_PATH.read_bytes()
        self.manifest_path.write_bytes(old_manifest_raw)
        self.old_manifest = json.loads(old_manifest_raw)
        screening = p.load_json(p._m2_locked_reference(self.old_manifest["screening_evidence"]))
        self.group = next(g for g in screening["dispositions"] if g["group_id"] == "M2-SCREEN-TP96-0042")
        self.origins = rows(p.NOMENCLATURE_DIR / "chinese-origins.tsv", p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"])
        source_rows = rows(p.RESEARCH_SOURCES_PATH, p.RESEARCH_SOURCE_HEADER)
        self.sources = {x["source_id"]: x for x in source_rows}
        self.originals = {self.manifest_path: old_manifest_raw,
                          p.RESEARCH_SOURCES_PATH: p.RESEARCH_SOURCES_PATH.read_bytes(),
                          p.NOMENCLATURE_DIR / "chinese-origins.tsv": (p.NOMENCLATURE_DIR / "chinese-origins.tsv").read_bytes()}
        package_map = p.load_json(ROOT / "build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/package-map.json")
        self.item_ids = set(next(x for x in package_map["packages"] if x["package"] == "ALLUSIONS")["item_ids"])
        self.assertIn("NOM-000890", self.item_ids)
        self.assertNotIn("NOM-002027", self.item_ids)
        self.assertEqual(set(self.group["required_claim_ids"]), {"ZHOR-019252", "ZHOR-019253"})
        self.assertIn("NOM-002027", self.group["item_ids"])

    def check(self, origins=None, sources=None, *, full_package=False):
        with mock.patch.object(p, "NOMENCLATURE_MANIFEST_PATH", self.manifest_path):
            return p._m3_verify_unchanged_m2_dependencies(
                self.originals, self.item_ids if full_package else {"NOM-000890"},
                {"chinese-origins": origins or self.origins}, sources or self.sources)

    def test_actual_complete_unchanged_allusions_must_not_reject_retained_history(self):
        try:
            self.check(full_package=True)
        except p.PipelineError as exc:
            OBSERVATIONS.append({"finding": "F1", "actual_package": "ALLUSIONS",
                                 "no_mutation": True, "error": str(exc),
                                 "historical_claim": "ZHOR-003990", "item": "NOM-002121",
                                 "not_current_selected_source": "SRC-EDUCLOUD-DAYIN-CHAOSHI"})
            self.fail(f"Completely unchanged actual package is rejected: {exc}")

    def test_actual_unchanged_shared_group_and_own_source_drift(self):
        self.check()
        changed = copy.deepcopy(self.sources)
        changed["SRC-M2-TP96-044"]["title"] += " [offline mutation]"
        with self.assertRaisesRegex(p.PipelineError, "changed Chinese source"):
            self.check(sources=changed)

    def test_shared_group_other_member_claim_change_cannot_use_old_input(self):
        changed = copy.deepcopy(self.origins)
        claim = next(x for x in changed if x["claim_id"] == "ZHOR-019253")
        self.assertEqual(claim["item_id"], "NOM-002027")
        claim["claim_text"] += " [offline shared dependency mutation]"
        try:
            self.check(origins=changed)
        except p.PipelineError:
            return
        OBSERVATIONS.append({"finding": "F2", "package": "ALLUSIONS local dependency subgraph",
                             "shared_group": "M2-SCREEN-TP96-0042", "member_in_package": "NOM-000890",
                             "other_member": "NOM-002027", "ignored_changed_claim": "ZHOR-019253"})
        self.fail("Shared group is unchanged as JSON, but its other required claim changed without rejection")

    def test_shared_group_other_member_new_source_cannot_use_old_input(self):
        changed = copy.deepcopy(self.origins)
        claim = next(x for x in changed if x["claim_id"] == "ZHOR-019253")
        source = {**self.sources[claim["source_id"]], "source_id": "SRC-OFFLINE-NEW-SHARED"}
        claim["source_id"] = source["source_id"]
        changed_sources = {**self.sources, source["source_id"]: source}
        try:
            self.check(origins=changed, sources=changed_sources)
        except p.PipelineError:
            return
        OBSERVATIONS.append({"finding": "F2", "shared_group": "M2-SCREEN-TP96-0042",
                             "ignored_claim_source_redirection": "ZHOR-019253",
                             "new_source_is_test_only": source["source_id"]})
        self.fail("An appended source selected by the shared group's other required claim was ignored")


if __name__ == "__main__":
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    after = {str(x.relative_to(ROOT)): p.sha256_bytes(x.read_bytes()) for x in PROTECTED_PATHS}
    data = {"tests_run": result.testsRun,
            "failures": [{"test": str(t), "traceback": text} for t, text in result.failures],
            "errors": [{"test": str(t), "traceback": text} for t, text in result.errors],
            "observations": OBSERVATIONS, "actual_registry_valid": ACTUAL_RECEIPTS["valid"],
            "actual_name_count": len(ACTUAL_NAMES), "formal_before": BEFORE, "formal_after": after,
            "protected_formal_files_unchanged": BEFORE == after}
    (BASE / "independent-results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (BASE / "independent-tests.log").write_text(stream.getvalue(), encoding="utf-8")
    print(stream.getvalue())
    print(json.dumps({k: data[k] for k in ("tests_run", "protected_formal_files_unchanged")}, ensure_ascii=False))
