"""Independent technical checks; generated fixtures never constitute acceptance.

Run: python -B review_tests.py
Reads the locked producer harness without changing it. All temporary paths and
retained artifacts are inside this job. No production validator is mocked.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import io
import json
import shutil
import sys
import types
import unittest
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
REPO = next(p for p in JOB.parents if (p / "scripts/novel_pipeline.py").is_file())
PJOB = REPO / "build/cli-construction/resume-m2-lineage-qualification-20261004-i/job-01"
LOCKS = {
    REPO / "scripts/novel_pipeline.py": "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294",
    REPO / "scripts/m2_recovery_successor.py": "FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81",
    PJOB / "handoff.md": "7F3F219274674FE57589AE84E7A78DF8C7BB37E7AFE0AFD6ADECE4277004805A",
    PJOB / "lineage-uncertain-qualified-inheritance.patch": "4CE74F26FF4BB9B1809D19DB3393426C59A91DDCEA77DB06FBB967A98F97D828",
    PJOB / "test_lineage_qualification_candidate.py": "A21BC7E3F4E0E391BC49B1461B2A9889E7299FE949864B6A9B5FBCE7EDA5CDA5",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


for locked_path, expected in LOCKS.items():
    assert digest(locked_path) == expected, locked_path

# Execute the exact locked harness, only rebasing its job/output globals. This
# leaves P's source and its test methods unchanged and puts git apply in C's job.
harness_path = PJOB / "test_lineage_qualification_candidate.py"
producer = types.ModuleType("locked_producer_tests")
producer.__file__ = str(JOB / "producer-harness-in-memory.py")
sys.modules[producer.__name__] = producer
exec(compile(harness_path.read_bytes(), str(harness_path), "exec"), producer.__dict__)
producer.PATCH = PJOB / "lineage-uncertain-qualified-inheritance.patch"
PTests = producer.LineageQualificationCandidateTests

sys.path.insert(0, str(REPO))
baseline_spec = importlib.util.spec_from_file_location(
    "scripts._review_frozen_baseline", REPO / "scripts/novel_pipeline.py"
)
baseline = importlib.util.module_from_spec(baseline_spec)
sys.modules[baseline_spec.name] = baseline
baseline_spec.loader.exec_module(baseline)

CALLS = Counter()
CALL_FILES = {}
REPORTS = []
TARGETS = {
    "validate_nomenclature", "validate_m2_external_screening",
    "_validate_m2_external_inherited_chain", "validate_m2_nomenclature_snapshot",
    "validate_m2_external_project_artifacts",
}


def profile(frame, event, arg):
    if event == "call" and frame.f_code.co_name in TARGETS:
        filename = Path(frame.f_code.co_filename).resolve()
        if filename.is_relative_to(JOB):
            CALLS[frame.f_code.co_name] += 1
            key = str(filename.relative_to(JOB))
            if key not in CALL_FILES:
                CALL_FILES[key] = digest(filename)


class IndependentTests(unittest.TestCase):
    setUp = PTests.setUp
    tearDownClass = PTests.__dict__["tearDownClass"]
    prepare_uncertain_inherited = PTests.prepare_uncertain_inherited
    _reseal_projection = PTests._reseal_projection

    @classmethod
    def setUpClass(cls):
        PTests.setUpClass.__func__(cls)
        assert cls.fixtures.p is cls.p
        assert cls.helpers.p is cls.p
        assert Path(cls.p.validate_nomenclature.__code__.co_filename).is_relative_to(JOB)
        candidate_path = Path(cls.p.__file__)
        saved = JOB / "candidate/scripts/novel_pipeline.py"
        saved.parent.mkdir(parents=True, exist_ok=True)
        # Reproducible generated copy of the full module after P's exact git patch.
        shutil.copy2(candidate_path, saved)

    def record(self, report, label="candidate"):
        REPORTS.append({
            "test": self._testMethodName, "label": label,
            "valid": report["valid"],
            "chinese_research_complete": report["chinese_research_complete"],
            "supported_upstream_origin_claims": report["supported_upstream_origin_claims"],
            "errors": report["errors"],
        })
        return report

    def validate(self):
        return self.record(self.fx.validate())

    def assert_invalid(self, fragment):
        report = self.validate()
        self.assertFalse(report["valid"])
        self.assertFalse(report["chinese_research_complete"])
        self.assertIn(fragment, "\n".join(report["errors"]))
        return report

    def baseline_validate(self):
        names = (
            "ROOT", "NOMENCLATURE_DIR", "NOMENCLATURE_MANIFEST_PATH",
            "M2_EXTERNAL_INPUT_LOCKS", "M2_EXTERNAL_TP_COUNT", "M2_EXTERNAL_TP_CRITICAL",
            "TASK_RECEIPTS_PATH", "M2_NOMENCLATURE_SNAPSHOT_PATH", "RESEARCH_SOURCES_PATH",
            "TERMBASE_DIR", "ISSUE_SCOPES_PATH",
        )
        with ExitStack() as stack:
            for name in names:
                stack.enter_context(mock.patch.object(baseline, name, getattr(self.p, name)))
            result = baseline.validate_nomenclature(
                self.fx.corpus, self.fx.critical, nomenclature_dir=self.fx.nom,
                research_sources_path=self.fx.sources, receipt_path=self.fx.registry,
                termbase_dir=self.fx.terms, required_seed_forms=set(),
                m2_snapshot_path=self.fx.snapshot,
            )
        return self.record(result, "frozen-baseline")

    def test_real_full_validator_before_after(self):
        self.prepare_uncertain_inherited()
        old = self.baseline_validate()
        current = self.validate()
        self.assertFalse(old["valid"])
        self.assertIn("not a qualified Chinese cultural source", "\n".join(old["errors"]))
        self.assertEqual(old["supported_upstream_origin_claims"], 0)
        self.assertTrue(current["valid"], current["errors"])
        self.assertEqual(current["supported_upstream_origin_claims"], 1)

    def test_non_external_route_equal_to_baseline_for_both_lineages(self):
        self.fx.add_external("reuse")
        self.fx.manifest.pop("acceptance_profile")
        self.fx.manifest.pop("screening_evidence")
        self.fx.manifest["schema_version"] = 1
        for lineage in ("uncertain", "daoist-religious"):
            with self.subTest(lineage=lineage):
                self.fx.tables["chinese-origins"][0]["lineage"] = lineage
                self.fx.sync()
                self.fx.manifest.pop("screening_evidence", None)
                self.fx.write(self.fx.nom / "manifest.json", self.fx.manifest)
                self.assertEqual(self.baseline_validate(), self.validate())

    def test_qualified_non_uncertain_inheritance_equal_to_baseline(self):
        self.helpers.InheritedChainTests.prepare_inherited(self)
        before = self.baseline_validate()
        after = self.validate()
        self.assertTrue(after["valid"], after["errors"])
        self.assertEqual(before, after)

    def test_incomplete_pool_does_not_publish_inherited_membership(self):
        positive, _, _ = self.prepare_uncertain_inherited()
        self.fx.screening["dispositions"] = [positive]
        self.fx.sync()
        result = self.assert_invalid("M2 screening missing inputs")
        self.assertIn(positive["group_id"], result["external_screening"]["inherited_group_ids"])
        self.assertEqual(result["external_screening"]["inherited_membership"], {})
        self.assertEqual(result["supported_upstream_origin_claims"], 0)
        self.assertIn("not a qualified Chinese cultural source", "\n".join(result["errors"]))

    def test_unselected_uncertain_sibling_does_not_inherit_item_permission(self):
        _, _, claim = self.prepare_uncertain_inherited()
        sibling = dict(claim, claim_id="ZHOR-000002")
        self.fx.tables["chinese-origins"].append(sibling)
        self.fx.sync()
        report = self.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["supported_upstream_origin_claims"], 1)
        self.assertEqual(report["external_screening"]["inherited_membership"]["NOM-000001"]["claim_ids"], ["ZHOR-000001"])

    def test_selected_extra_claim_requires_exact_member_claims(self):
        positive, member, claim = self.prepare_uncertain_inherited()
        self.fx.tables["chinese-origins"].append(dict(claim, claim_id="ZHOR-000002"))
        positive["required_claim_ids"].append("ZHOR-000002")
        self._reseal_projection(positive, member)
        report = self.assert_invalid("claim membership differs from required claims")
        self.assertEqual(report["supported_upstream_origin_claims"], 0)

    def test_wrong_source_membership_fails_even_with_current_projection(self):
        positive, member, _ = self.prepare_uncertain_inherited()
        member["source_ids"] = ["SRC-WRONG"]
        self._reseal_projection(positive, member)
        self.assert_invalid("source membership differs from current claims")

    def test_blank_claim_locator_still_blocks_complete_result(self):
        positive, member, claim = self.prepare_uncertain_inherited()
        claim["locator"] = ""
        self._reseal_projection(positive, member)
        self.assert_invalid("supported claim requires locator")

    def test_unsupported_claim_cannot_inherit(self):
        positive, member, claim = self.prepare_uncertain_inherited()
        claim["status"] = "uncertain"
        self._reseal_projection(positive, member)
        self.assert_invalid("required cultural evidence is absent or not attached")

    def test_source_metadata_drift_still_blocks(self):
        self.prepare_uncertain_inherited()
        self.fx.source_rows[0]["title"] = "合成变更来源题名"
        self.fx.sync()
        self.assert_invalid("projection has drifted")

    def test_underqualified_authority_cannot_use_valid_tier_as_escape(self):
        positive, member, _ = self.prepare_uncertain_inherited()
        self.fx.source_rows[0]["authority_level"] = "project-only"
        self._reseal_projection(positive, member)
        report = self.assert_invalid("not a qualified Chinese cultural source")
        self.assertEqual(report["supported_upstream_origin_claims"], 0)

    def test_local_source_kind_cannot_hide_under_qualified_tier(self):
        positive, member, _ = self.prepare_uncertain_inherited()
        self.fx.source_rows[0]["source_kind"] = "local-corpus"
        self._reseal_projection(positive, member)
        self.assert_invalid("tier/source_kind/authority_level combination is invalid")

    def test_excluded_platform_still_fails_after_synthetic_chain_passes(self):
        positive, member, _ = self.prepare_uncertain_inherited()
        chain = positive["inherited_chain"]
        old_locator = self.fx.source_rows[0]["locator"]
        new_locator = "https://webnovel.com/synthetic-never-accessed"
        self.fx.source_rows[0]["locator"] = new_locator
        previous_hashes = {role: chain[role]["artifact"]["sha256"]
                           for role in ("producer", "counter_review", "adjudication")}
        # Rebuild only generated synthetic P/C/A, proving rejection comes from
        # the independent platform guard, not merely a failed locator lock.
        for role in ("producer", "counter_review", "adjudication"):
            ref = chain[role]["artifact"]
            path = self.fx.root / ref["path"]
            value = path.read_text(encoding="utf-8").replace(old_locator, new_locator)
            for predecessor in ("producer", "counter_review"):
                value = value.replace(previous_hashes[predecessor], chain[predecessor]["artifact"]["sha256"])
            path.write_text(value, encoding="utf-8")
            ref["sha256"] = self.p.sha256_bytes(path.read_bytes())
        chain["counter_review"]["locks_producer_sha256"] = chain["producer"]["artifact"]["sha256"]
        chain["adjudication"]["locks_counter_review_sha256"] = chain["counter_review"]["artifact"]["sha256"]
        member["reviewed_scope"]["sha256"] = chain["counter_review"]["artifact"]["sha256"]
        self._reseal_projection(positive, member)
        report = self.assert_invalid("excluded novel translation/platform source")
        self.assertIn("NOM-000001", report["external_screening"]["inherited_membership"])

    def test_missing_original_output_bytes_cannot_inherit(self):
        positive, _, _ = self.prepare_uncertain_inherited()
        # Deleting only a generated synthetic file under this test's own root.
        path = (self.fx.root / positive["inherited_chain"]["counter_review"]["artifact"]["path"]).resolve()
        self.assertTrue(path.is_relative_to(JOB))
        path.unlink()
        self.assert_invalid("M2 evidence missing or drifted")

    def test_counter_predecessor_hash_is_required(self):
        positive, _, _ = self.prepare_uncertain_inherited()
        positive["inherited_chain"]["counter_review"]["locks_producer_sha256"] = "0" * 64
        self.fx.sync()
        self.assert_invalid("does not lock the inherited producer")

    def test_adjudicator_predecessor_hash_is_required(self):
        positive, _, _ = self.prepare_uncertain_inherited()
        positive["inherited_chain"]["adjudication"]["locks_counter_review_sha256"] = "0" * 64
        self.fx.sync()
        self.assert_invalid("does not lock the inherited counter-review")

    def test_reviewed_scope_hash_is_required(self):
        positive, member, _ = self.prepare_uncertain_inherited()
        member["reviewed_scope"]["sha256"] = "0" * 64
        self._reseal_projection(positive, member)
        self.assert_invalid("reviewed scope text hash has drifted")

    def test_project_still_requires_every_positive_group(self):
        positive, _, _ = self.prepare_uncertain_inherited()
        # A second positive group sharing the same real fixture attachment is
        # legal here; the PROJECT must nevertheless explicitly review both.
        extra = copy.deepcopy(positive)
        extra.pop("inherited_chain")
        extra.update(group_id="M2-SCREEN-SECOND", input_ids=["TP-001"])
        self.fx.screening["dispositions"][1] = extra
        self.fx.sync()
        report = self.validate()
        self.assertTrue(report["valid"], report["errors"])
        records = [{"group_id": group["group_id"],
                    "record_sha256": self.p.canonical_payload_sha256(group),
                    "disposition": "pass", "checked_input_ids": group["input_ids"]}
                   for group in report["external_screening"]["groups"]]
        missing = self.helpers.InheritedChainTests.project_with_reviews(self, report, records[:1])
        self.assertFalse(missing["complete"])
        self.assertIn("groups missing", "\n".join(missing["errors"]))
        full = self.helpers.InheritedChainTests.project_with_reviews(self, report, records, create=False)
        self.assertTrue(full["complete"], full["errors"])


def main():
    output = io.StringIO()
    results = {}
    sys.setprofile(profile)
    try:
        for label, test_class in (("locked_P_tests", PTests), ("independent_C_tests", IndependentTests)):
            output.write("=== " + label + " ===\n")
            result = unittest.TextTestRunner(stream=output, verbosity=2).run(
                unittest.defaultTestLoader.loadTestsFromTestCase(test_class)
            )
            results[label] = {"run": result.testsRun, "failures": len(result.failures),
                              "errors": len(result.errors), "successful": result.wasSuccessful()}
    finally:
        sys.setprofile(None)
    for path, expected in LOCKS.items():
        assert digest(path) == expected, path
    assert all(CALLS[key] > 0 for key in TARGETS), CALLS
    info = {
        "command": "python -B review_tests.py", "python": sys.version,
        "producer_harness_sha256": digest(harness_path),
        "candidate_sha256": digest(JOB / "candidate/scripts/novel_pipeline.py"),
        "results": results, "actual_candidate_validator_calls": dict(CALLS),
        "actual_called_module_hashes": CALL_FILES,
        "reports": REPORTS,
        "frozen_inputs_unchanged": {str(p.relative_to(REPO)): digest(p) for p in LOCKS},
    }
    (JOB / "test-results.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (JOB / "test-output.txt").write_text(output.getvalue(), encoding="utf-8")
    print(output.getvalue())
    print(json.dumps({"results": results, "calls": dict(CALLS), "candidate_sha256": info["candidate_sha256"]}, indent=2))
    return 0 if all(r["successful"] for r in results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
