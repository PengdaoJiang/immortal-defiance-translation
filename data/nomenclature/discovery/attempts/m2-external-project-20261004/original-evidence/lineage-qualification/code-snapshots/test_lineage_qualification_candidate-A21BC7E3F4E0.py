"""Run focused regressions against the proposed patch in an isolated module."""
from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path


JOB = Path(__file__).resolve().parent
REPO = next(
    parent for parent in JOB.parents
    if (parent / "scripts" / "novel_pipeline.py").is_file()
)
SOURCE = REPO / "scripts" / "novel_pipeline.py"
PATCH = JOB / "lineage-uncertain-qualified-inheritance.patch"


def _load_candidate_and_existing_fixtures():
    candidate_area = tempfile.TemporaryDirectory(prefix="candidate-module-", dir=JOB)
    candidate_root = Path(candidate_area.name)
    candidate_script = candidate_root / "scripts" / "novel_pipeline.py"
    candidate_script.parent.mkdir(parents=True)
    shutil.copy2(SOURCE, candidate_script)
    candidate_prefix = candidate_root.relative_to(REPO).as_posix()
    subprocess.run(
        ["git", "apply", f"--directory={candidate_prefix}", "--check", str(PATCH)],
        cwd=REPO,
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        ["git", "apply", f"--directory={candidate_prefix}", str(PATCH)],
        cwd=REPO,
        check=True,
        capture_output=True,
        text=True,
    )

    sys.path.insert(0, str(REPO))
    candidate_name = "scripts._candidate_lineage_pipeline"
    candidate_spec = importlib.util.spec_from_file_location(candidate_name, candidate_script)
    candidate = importlib.util.module_from_spec(candidate_spec)
    sys.modules[candidate_name] = candidate
    candidate_spec.loader.exec_module(candidate)
    # Keep project constants pointed at the repository; each fixture patches
    # the mutable paths it owns to a temporary directory under this job.
    candidate.ROOT = REPO

    fixture_area = tempfile.TemporaryDirectory(prefix="fixture-area-", dir=JOB)
    fixture_path = REPO / "tests" / "test_m2_external_route.py"
    fixture_source = fixture_path.read_text(encoding="utf-8")
    old_area = "TEST_AREA = Path(__file__).resolve().parents[1] / 'build/test-m2-external-route'"
    new_area = f"TEST_AREA = Path({str(Path(fixture_area.name))!r})"
    if fixture_source.count(old_area) != 1:
        raise AssertionError("could not redirect the existing fixture's write area")
    fixture_source = fixture_source.replace(old_area, new_area, 1)
    fixtures = types.ModuleType("test_m2_external_route")
    fixtures.__file__ = str(fixture_path)
    sys.modules[fixtures.__name__] = fixtures
    exec(compile(fixture_source, str(fixture_path), "exec"), fixtures.__dict__)
    fixtures.p = candidate

    helper_path = REPO / "tests" / "test_m2_inherited_chain.py"
    helper_spec = importlib.util.spec_from_file_location(
        "_candidate_inherited_chain_helpers", helper_path
    )
    helpers = importlib.util.module_from_spec(helper_spec)
    sys.modules[helper_spec.name] = helpers
    helper_spec.loader.exec_module(helpers)
    return candidate_area, fixture_area, candidate, fixtures, helpers


class LineageQualificationCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (
            cls.candidate_area,
            cls.fixture_area,
            cls.p,
            cls.fixtures,
            cls.helpers,
        ) = _load_candidate_and_existing_fixtures()

    @classmethod
    def tearDownClass(cls):
        for name in (
            "_candidate_inherited_chain_helpers",
            "test_m2_external_route",
            "scripts._candidate_lineage_pipeline",
        ):
            sys.modules.pop(name, None)
        cls.fixture_area.cleanup()
        cls.candidate_area.cleanup()

    def setUp(self):
        previous = self.fixtures.p
        self.fixtures.p = self.p
        self.addCleanup(setattr, self.fixtures, "p", previous)
        self.fixtures.ExternalRouteTests.setUp(self)

    def prepare_uncertain_inherited(self):
        positive, member = self.helpers.InheritedChainTests.prepare_inherited(self)
        claim = self.fx.tables["chinese-origins"][0]
        claim["lineage"] = "uncertain"
        source_metadata = {
            row["source_id"]: row for row in self.fx.source_rows
        }
        member["projection_sha256"] = self.p.canonical_payload_sha256(
            self.p._m2_external_inherited_member_projection(
                positive,
                member,
                tables=self.fx.tables,
                source_metadata=source_metadata,
            )
        )
        self.fx.sync()
        return positive, member, claim

    def assert_invalid(self, fragment=None):
        report = self.fx.validate()
        self.assertFalse(report["valid"], report["errors"])
        self.assertFalse(report["chinese_research_complete"])
        if fragment:
            self.assertIn(fragment, "\n".join(report["errors"]))
        return report

    def test_reviewed_uncertain_claim_counts_and_project_checks_remain_required(self):
        self.prepare_uncertain_inherited()
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["chinese_research_complete"], report["errors"])
        self.assertTrue(report["required_external_research_complete"], report["errors"])
        self.assertEqual(report["supported_upstream_origin_claims"], 1)

        unchecked = self.helpers.InheritedChainTests.project_with_reviews(
            self, report, [], create=True
        )
        self.assertFalse(unchecked["complete"])
        group = report["external_screening"]["groups"][0]
        review_record = {
            "group_id": group["group_id"],
            "record_sha256": self.p.canonical_payload_sha256(group),
            "disposition": "pass",
            "checked_input_ids": group["input_ids"],
        }
        checked = self.helpers.InheritedChainTests.project_with_reviews(
            self, report, [review_record], create=False
        )
        self.assertTrue(checked["complete"], checked["errors"])

    def test_uncertain_claim_without_inherited_chain_is_still_rejected(self):
        positive, _, _ = self.prepare_uncertain_inherited()
        positive.pop("inherited_chain")
        self.fx.sync()
        report = self.assert_invalid("not a qualified Chinese cultural source")
        self.assertEqual(report["supported_upstream_origin_claims"], 0)

    def test_uncertain_claim_on_existing_n1_path_is_not_waived(self):
        self.fx.add_external("reuse")
        self.fx.tables["chinese-origins"][0]["lineage"] = "uncertain"
        self.fx.sync()
        report = self.assert_invalid("not a qualified Chinese cultural source")
        self.assertEqual(report["supported_upstream_origin_claims"], 0)

    def test_wrong_reviewed_scope_cannot_qualify_uncertain_claim(self):
        positive, member, _ = self.prepare_uncertain_inherited()
        member["reviewed_scope"]["artifact"] = positive["inherited_chain"]["adjudication"]["artifact"]
        self.fx.sync()
        report = self.assert_invalid("outside the original reviewed chain")
        self.assertIn("not a qualified Chinese cultural source", "\n".join(report["errors"]))

    def test_missing_counter_review_cannot_qualify_uncertain_claim(self):
        positive, _, _ = self.prepare_uncertain_inherited()
        positive["inherited_chain"].pop("counter_review")
        self.fx.sync()
        report = self.assert_invalid("inherited chain keys/version mismatch")
        self.assertIn("not a qualified Chinese cultural source", "\n".join(report["errors"]))

    def test_missing_adjudication_cannot_qualify_uncertain_claim(self):
        positive, _, _ = self.prepare_uncertain_inherited()
        positive["inherited_chain"].pop("adjudication")
        self.fx.sync()
        report = self.assert_invalid("inherited chain keys/version mismatch")
        self.assertIn("not a qualified Chinese cultural source", "\n".join(report["errors"]))

    def test_reused_task_identity_cannot_qualify_uncertain_claim(self):
        positive, _, _ = self.prepare_uncertain_inherited()
        chain = positive["inherited_chain"]
        chain["counter_review"]["task_id"] = chain["producer"]["task_id"]
        self.fx.sync()
        report = self.assert_invalid("three distinct task_id values")
        self.assertIn("not a qualified Chinese cultural source", "\n".join(report["errors"]))

    def test_underqualified_chinese_source_cannot_qualify_uncertain_claim(self):
        positive, member, _ = self.prepare_uncertain_inherited()
        source = self.fx.source_rows[0]
        source.update(
            tier="project-authority",
            source_kind="local-corpus",
            authority_level="project-only",
        )
        self._reseal_projection(positive, member)
        report = self.assert_invalid("required external evidence is not a qualified Chinese cultural source")
        self.assertIn("upstream claim requires a qualified primary or scholarly source", "\n".join(report["errors"]))

    def test_english_source_cannot_qualify_uncertain_claim(self):
        positive, member, _ = self.prepare_uncertain_inherited()
        self.fx.source_rows[0]["language"] = "en"
        self._reseal_projection(positive, member)
        report = self.assert_invalid("M2 Chinese-origin claims must not use an English-language source")
        self.assertIn("not a qualified Chinese cultural source", "\n".join(report["errors"]))

    def test_missing_source_locator_cannot_qualify_uncertain_claim(self):
        positive, member, _ = self.prepare_uncertain_inherited()
        self.fx.source_rows[0]["locator"] = ""
        self._reseal_projection(positive, member)
        self.assert_invalid("source locator is outside the original P/C/A evidence")

    def test_missing_source_id_cannot_qualify_uncertain_claim(self):
        _, _, claim = self.prepare_uncertain_inherited()
        claim["source_id"] = "SRC-MISSING"
        self.fx.sync()
        self.assert_invalid("unknown source_id")

    def test_changed_local_anchor_cannot_qualify_uncertain_claim(self):
        positive, member, _ = self.prepare_uncertain_inherited()
        member["local_anchors"][0]["sha256"] = "0" * 64
        self.fx.sync()
        self.assert_invalid("member anchor differs from the screened anchor")

    def test_stale_projection_cannot_qualify_uncertain_claim(self):
        _, _, claim = self.prepare_uncertain_inherited()
        claim["claim_text"] = "投影锁定后发生变化的合成主张。"
        self.fx.sync()
        report = self.assert_invalid("projection has drifted")
        self.assertIn("not a qualified Chinese cultural source", "\n".join(report["errors"]))

    def test_non_external_v1_path_keeps_its_existing_incomplete_result(self):
        self.fx.add_external("reuse")
        self.fx.tables["chinese-origins"][0]["lineage"] = "uncertain"
        self.fx.manifest.pop("acceptance_profile")
        self.fx.manifest.pop("screening_evidence")
        self.fx.manifest["schema_version"] = 1
        self.fx.sync()
        self.fx.manifest.pop("screening_evidence", None)
        self.fx.write(self.fx.nom / "manifest.json", self.fx.manifest)
        report = self.fx.validate()
        self.assertFalse(report["valid"])
        self.assertEqual(report["supported_upstream_origin_claims"], 0)
        self.assertIn("N0", "\n".join(report["errors"]))

    def _reseal_projection(self, positive, member):
        member["projection_sha256"] = self.p.canonical_payload_sha256(
            self.p._m2_external_inherited_member_projection(
                positive,
                member,
                tables=self.fx.tables,
                source_metadata={row["source_id"]: row for row in self.fx.source_rows},
            )
        )
        self.fx.sync()


if __name__ == "__main__":
    unittest.main(verbosity=2)
