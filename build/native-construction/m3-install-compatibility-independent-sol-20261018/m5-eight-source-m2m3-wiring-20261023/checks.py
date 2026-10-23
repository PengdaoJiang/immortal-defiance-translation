"""Bounded locator tests and actual two-item subject changes, no installation."""
from pathlib import Path
import ast
import copy
import csv
import hashlib
import io
import json
import sys
import unittest
from unittest import mock
from candidate_loader import HERE, ROOT, candidate_source, load_candidate

sys.path.insert(0, str(ROOT))
from scripts import pipeline_governance as governance

READS = {}
def read(path):
    raw = path.read_bytes()
    value = {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    assert value["path"] not in READS or READS[value["path"]] == value
    READS[value["path"]] = value
    return raw
def doc(path): return json.loads(read(path))
def rows(path): return list(csv.DictReader(io.StringIO(read(path).decode("utf-8-sig")), delimiter="\t"))
def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

P = load_candidate()
MATERIAL = HERE.parent / "m5-eight-source-materialization-20261023"
SOURCE_INPUTS = (MATERIAL / "materialization-results.json",
    ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-allocation-20261022/patches.append.json",
    ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/candidate-build/zh-critical.txt")
NEW_CRITICAL = "B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0"

class LocatorContracts(unittest.TestCase):
    def setUp(self):
        self.refs = [{key: value for key, value in dict(path=path.relative_to(ROOT).as_posix(),
            sha256=hashlib.sha256(read(path)).hexdigest().upper()).items()} for path in SOURCE_INPUTS]

    def test_exact_real_refs_parse_but_do_not_issue_acceptance(self):
        self.assertEqual(P._m1_source_input_references({"source_inputs": self.refs}, NEW_CRITICAL), SOURCE_INPUTS)
        self.assertIsNone(P._m1_source_input_references({}, NEW_CRITICAL))

    def test_count_duplicates_and_wrong_source_rejected(self):
        for refs, critical in ((self.refs[:2], NEW_CRITICAL), ([self.refs[0]] * 3, NEW_CRITICAL),
                (self.refs, "A" * 64), (list(reversed(self.refs)), NEW_CRITICAL)):
            with self.subTest(refs=refs, critical=critical), self.assertRaises((P.PipelineError, ValueError)):
                P._m1_source_input_references({"source_inputs": refs}, critical)

    def test_invalid_hash_extra_key_escape_and_drift_rejected(self):
        for changed in ({**self.refs[0], "sha256": "a" * 64}, {**self.refs[0], "extra": True},
                {**self.refs[0], "path": "../outside.json"}, {**self.refs[0], "sha256": "A" * 64}):
            with self.subTest(changed=changed), self.assertRaises(P.PipelineError):
                P._m1_source_input_references({"source_inputs": [changed, *self.refs[1:]]}, NEW_CRITICAL)

    def test_default_and_explicit_both_call_real_precheck_entry(self):
        # Routing contract only, not a fabricated PROJECT or a source positive.
        corpus, receipts, marker = object(), {"valid": True}, object()
        with mock.patch.object(P, "_m1_registered_source_inputs", return_value=SOURCE_INPUTS) as resolve, \
                mock.patch.object(P, "_m1_source_successor_reconstructor", return_value=marker) as check:
            self.assertIs(P._m1_alignment_reconstructor(corpus, receipts), marker)
            resolve.assert_called_once_with(receipts)
            check.assert_called_once_with(corpus, receipts, SOURCE_INPUTS)
        with mock.patch.object(P, "_m1_registered_source_inputs", side_effect=AssertionError("explicit route must not discover")), \
                mock.patch.object(P, "_m1_source_successor_reconstructor", return_value=marker) as check:
            self.assertIs(P._m1_alignment_reconstructor(corpus, receipts, SOURCE_INPUTS), marker)
            check.assert_called_once_with(corpus, receipts, SOURCE_INPUTS)

    def test_absent_locator_keeps_old_normal_path_and_precheck_errors_propagate(self):
        with mock.patch.object(P, "_m1_registered_source_inputs", return_value=None), \
                mock.patch.object(P, "_m1_source_successor_reconstructor", side_effect=AssertionError("no-delta must not precheck")):
            self.assertIsNone(P._m1_alignment_reconstructor(object(), {}))
        with mock.patch.object(P, "_m1_registered_source_inputs", return_value=SOURCE_INPUTS), \
                mock.patch.object(P, "_m1_source_successor_reconstructor", side_effect=P.PipelineError("missing actual four chains")):
            with self.assertRaisesRegex(P.PipelineError, "actual four chains"):
                P._m1_alignment_reconstructor(object(), {})

    def test_actual_current_project_without_source_locator_preserves_old_behavior(self):
        snapshot = doc(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json")
        registry = {row["receipt_id"]: row for row in rows(ROOT / "data/governance/task-receipts.tsv")}
        producer = doc(ROOT / registry[snapshot["producer_receipt_id"]]["output_path"])
        manifest = doc(ROOT / producer["input_manifest"]["path"])
        self.assertNotIn("source_inputs", manifest["accepted_successor"])
        # Actual outputs and immediate chain are selected, not a full registry QA.
        ids = [snapshot[key] for key in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
        receipts = governance.validate_selected_task_receipts(ids, workspace_root=ROOT)
        self.assertTrue(receipts["valid"], receipts["errors"])
        self.assertIsNone(P._m1_registered_source_inputs(receipts))

    def test_only_two_m1_call_sites_change_other_base_AST_same(self):
        before, candidate = candidate_source()
        def nodes(text): return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(text).body
            if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        old, new = nodes(before), nodes(candidate)
        self.assertEqual(sorted(name for name in old if old[name] != new.get(name)),
            ["assemble_m1_alignment_ledger", "validate_chinese_alignment"])
        self.assertEqual(sorted(set(new) - set(old)),
            ["_m1_alignment_reconstructor", "_m1_registered_source_inputs", "_m1_source_input_references"])
        self.assertIn('old.get("source_critical_sha256") != snapshot.get("source_critical_sha256")', before)
        self.assertIn('old.get("source_critical_sha256") != snapshot.get("source_critical_sha256")', candidate)


def actual_item_checks():
    consumer = ROOT / "build/native-construction/m4-bilingual-counter-20261018/m5-eight-source-m2-consumers-20261023"
    changes = doc(consumer / "exact-chinese-field-deltas.json")
    assert len(changes) == 3
    tables = {name: rows(ROOT / f"data/nomenclature/{name}.tsv") for name in
        ("items", "forms", "chinese-origins", "name-analysis", "english-precedents", "rendering-candidates")}
    termbase = {name: rows(ROOT / f"data/termbase/{name}.tsv") for name in P.TERMBASE_TABLE_SCHEMAS}
    sources = {row["source_id"]: row for row in rows(ROOT / "data/research/sources.tsv")}
    current = {row["item_id"]: row for row in tables["items"]}
    after = copy.deepcopy(current)
    after_termbase = copy.deepcopy(termbase)
    for change in changes:
        table = rows(ROOT / change["table"])
        found = [row for row in table if all(row[key] == value for key, value in change["key"].items())]
        assert len(found) == 1 and found[0][change["field"]] == change["before"]
        if change["table"] == "data/nomenclature/items.tsv":
            after[change["key"]["item_id"]][change["field"]] = change["after"]
        else:
            matched = [row for row in after_termbase[Path(change["table"]).stem]
                if all(row[key] == value for key, value in change["key"].items())]
            assert len(matched) == 1
            matched[0][change["field"]] = change["after"]
    result = []
    for item_id in ("NOM-000103", "NOM-002029"):
        item = {}
        for stage in ("M2", "M3"):
            kwargs = dict(tables=tables, research_source_metadata=sources, termbase_tables=termbase)
            before = P.nomenclature_item_subject_sha256(item_id, stage, item_owners=current, **kwargs)
            proposed = P.nomenclature_item_subject_sha256(item_id, stage, item_owners=after,
                **{**kwargs, "termbase_tables": after_termbase})
            assert before != proposed
            item[stage] = {"before": before, "proposed_after": proposed, "changed": True}
        result.append({"item_id": item_id, "subjects": item})
    return result

if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LocatorContracts))
    assert result.wasSuccessful()
    item_checks = actual_item_checks()
    save("checks.json", {"locator_methods": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
        "actual_two_item_subjects": item_checks, "real_new_M2_PROJECT_positive": False,
        "current_source_still_old": True, "M2_same_source_guard_and_M3_dependency_AST_unchanged": True,
        "no_formal_writes_or_whole_QA_guard_build_assembly": True})
    save("test-inputs.json", {"files": sorted(READS.values(), key=lambda item: item["path"])})
