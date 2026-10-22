"""Bounded metadata checks and selected existing fixtures, no installation.

Candidate source is compiled with the nominal project module filename solely
to resolve its normal runtime paths. No M2 guard/reuse proof is invoked.
The tiny registry parser wrapper uses exact AST nodes from validate_nomenclature.
"""
from __future__ import annotations
import ast
import copy
import csv
import hashlib
import io
import json
import shutil
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[4]
sys.path.insert(0, str(ROOT))


def load_pipeline(name, filename):
    module = types.ModuleType(name)
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[name] = module
    exec(compile((BASE / filename).read_bytes(), module.__file__, "exec"), module.__dict__)
    return module


before = load_pipeline("source_tier_before", "novel_pipeline.before.py")
candidate = load_pipeline("source_tier_candidate", "novel_pipeline.py")
sha = lambda raw: hashlib.sha256(raw).hexdigest().upper()
PROTECTED = [ROOT / "scripts/novel_pipeline.py", ROOT / "tests/test_nomenclature.py",
             ROOT / "data/research/sources.tsv", ROOT / "data/governance/task-receipts.tsv",
             ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json",
             ROOT / "data/editorial/m3-english-naming-snapshot.json", ROOT / "data/editorial/gate.json",
             ROOT / "data/editorial/pilot-approval.json", ROOT / "data/editorial/style-freeze.json",
             ROOT / "translation/en/units/SU-000002.json", ROOT / "translation/en/units/SU-000003.json"]
START = {path.relative_to(ROOT).as_posix(): sha(path.read_bytes()) for path in PROTECTED}
CASES = json.loads((BASE / "actual-source-cases.json").read_bytes())["cases"]
OUTCOMES = {}


def registry_parser(module, filename):
    tree = ast.parse((BASE / filename).read_text(encoding="utf-8-sig"))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "validate_nomenclature")
    start = next(i for i, n in enumerate(node.body) if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id == "research_source_metadata")
    end = next(i for i, n in enumerate(node.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "known_research_sources" for t in n.targets))
    wrapper = ast.parse("def parser(effective_research_sources_path):\n    errors = []\n    pass\n    return {'errors': errors, 'sources': research_source_metadata}\n")
    wrapper.body[0].body[1:2] = copy.deepcopy(node.body[start:end + 1])
    ast.fix_missing_locations(wrapper)
    namespace = dict(module.__dict__)
    exec(compile(wrapper, "<exact source-registry AST segment>", "exec"), namespace)
    return namespace["parser"]


OLD_PARSER = registry_parser(before, "novel_pipeline.before.py")
NEW_PARSER = registry_parser(candidate, "novel_pipeline.py")


def parse(records, *, old=False):
    path = BASE / "metadata-fixture.tsv"
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, fieldnames=candidate.RESEARCH_SOURCE_HEADER, delimiter="\t", lineterminator="\n")
    writer.writeheader(); writer.writerows(records)
    path.write_text(text.getvalue(), encoding="utf-8")
    return (OLD_PARSER if old else NEW_PARSER)(path)


class MetadataChecks(unittest.TestCase):
    def test_three_actual_rows_are_unchanged_and_only_old_type_error_is_removed(self):
        records = [case["record"]["normalized_record"] for case in CASES]
        old, new = parse(records, old=True), parse(records)
        self.assertEqual(len(old["errors"]), 3)
        self.assertTrue(all("tier/source_kind/authority_level combination is invalid" in text for text in old["errors"]))
        self.assertEqual(new["errors"], [])
        for row in records:
            self.assertEqual(new["sources"][row["source_id"]], row)
            self.assertEqual((row["tier"], row["source_kind"], row["authority_level"]), ("authoritative-reference", "journal-article", "scholarly"))
        OUTCOMES["actual_rows"] = {"old_errors": old["errors"], "candidate_errors": new["errors"], "source_ids": [row["source_id"] for row in records]}

    def test_all_type_combinations_add_exactly_one_and_remove_none(self):
        sample = dict(CASES[0]["record"]["normalized_record"])
        old_allowed, new_allowed = set(), set()
        for tier in sorted(candidate.RESEARCH_SOURCE_TIERS):
            for kind in sorted(candidate.RESEARCH_SOURCE_KINDS):
                for authority in sorted(candidate.RESEARCH_SOURCE_AUTHORITIES):
                    row = {**sample, "tier": tier, "source_kind": kind, "authority_level": authority}
                    key = (tier, kind, authority)
                    if not parse([row], old=True)["errors"]: old_allowed.add(key)
                    if not parse([row])["errors"]: new_allowed.add(key)
        self.assertEqual(old_allowed - new_allowed, set())
        self.assertEqual(new_allowed - old_allowed, {("authoritative-reference", "journal-article", "scholarly")})
        OUTCOMES["type_matrix"] = {"cases": len(candidate.RESEARCH_SOURCE_TIERS) * len(candidate.RESEARCH_SOURCE_KINDS) * len(candidate.RESEARCH_SOURCE_AUTHORITIES), "before_allowed": len(old_allowed), "candidate_allowed": len(new_allowed), "added": sorted(new_allowed-old_allowed), "removed": []}

    def test_language_dates_required_fields_and_shape_stay_strict(self):
        sample = dict(CASES[0]["record"]["normalized_record"])
        changes = {"language": "english", "accessed_at": "2026-02-30", "title": "", "publisher_or_owner": "", "locator": "", "allowed_use": "", "source_id": "not-valid"}
        for key, value in changes.items():
            with self.subTest(field=key):
                self.assertTrue(parse([{**sample, key: value}])["errors"])


if __name__ == "__main__":
    stream = io.StringIO()
    own = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(MetadataChecks))
    # Reuse only selected existing tiny nomenclature fixtures; never current 3355.
    test_name = "private_source_tier_nomenclature_tests"
    tests = types.ModuleType(test_name)
    tests.__file__ = str(ROOT / "tests/test_nomenclature.py")
    sys.modules[test_name] = tests
    exec(compile((BASE / "test_nomenclature.py").read_bytes(), tests.__file__, "exec"), tests.__dict__)
    tests.pipeline = candidate
    tests.NomenclatureTests.setUpClass()
    names = ["test_header_only_templates_are_valid_but_incomplete", "test_research_source_registry_has_an_exact_schema", "test_chinese_scripture_edition_is_an_honest_primary_source_kind", "test_supported_m2_claim_rejects_an_english_language_source", "test_scholarly_journal_reference_need_not_assert_peer_review", "test_scholarly_journal_reference_does_not_relax_authority_or_scripture", "test_scholarly_journal_metadata_does_not_complete_literary_acceptance"]
    private = BASE / "fixture-workspace"; (private / "data").mkdir(parents=True, exist_ok=True)
    (private / "data/editorial").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "data/editorial/issues.tsv", private / "data/editorial/issues.tsv")
    with mock.patch.object(tests, "ROOT", private), mock.patch.object(candidate, "ROOT", private), mock.patch.object(tests.NomenclatureTests, "setUpClass", return_value=None):
        suite = unittest.TestSuite(tests.NomenclatureTests(name) for name in names)
        selected = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    after = {path.relative_to(ROOT).as_posix(): sha(path.read_bytes()) for path in PROTECTED}
    summary = lambda r: {"tests_run": r.testsRun, "failures": [{"test": str(t), "traceback": s} for t,s in r.failures], "errors": [{"test": str(t), "traceback": s} for t,s in r.errors]}
    result = {"metadata": summary(own), "selected_nomenclature": summary(selected), "outcomes": OUTCOMES, "protected_before": START, "protected_after": after, "protected_files_unchanged": START == after, "fixture_note": "Real candidate validator; only the test workspace roots are private. Existing fixture's alignment-scope/coverage stubs are inherited. No current M2 guard or acceptance reuse proof ran."}
    (BASE / "targeted-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    (BASE / "targeted-tests.log").write_text(stream.getvalue(), encoding="utf-8")
    print(stream.getvalue())
    print(json.dumps({"metadata_tests": own.testsRun, "selected_tests": selected.testsRun, "failures": len(own.failures)+len(selected.failures), "errors": len(own.errors)+len(selected.errors), "protected_files_unchanged": START==after}))
