"""Focused executable checks for candidate-source-registry-v2.patch.

Run from any directory with the repository's Python environment. Test fixtures
write only below this job directory; the project source and formal ledgers are
read-only inputs.
"""
from pathlib import Path
import sys
import types
import unittest
from unittest import mock


JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
TEST_AREA = JOB / ".candidate-v2-tests"
TEST_AREA.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
sys.dont_write_bytecode = True

from scripts import novel_pipeline as pipeline


FORMAL_ROWS = pipeline._read_exact_tsv_rows(
    pipeline.RESEARCH_SOURCES_PATH,
    pipeline.RESEARCH_SOURCE_HEADER,
    label="formal test source registry",
)
PATCH_PATH = JOB / "candidate-source-registry-v2.patch"
PATCH_LINES = PATCH_PATH.read_text(encoding="utf-8").splitlines()
HELPER_START = next(
    index for index, line in enumerate(PATCH_LINES)
    if line.startswith("+def _validate_m2_external_v2_source_registry(")
)
HELPER_LINES = []
for line in PATCH_LINES[HELPER_START:]:
    if not line.startswith("+"):
        break
    HELPER_LINES.append(line[1:])
exec(compile("\n".join(HELPER_LINES) + "\n", str(PATCH_PATH), "exec"), pipeline.__dict__)


def load_existing_test_module(name: str, path: Path) -> types.ModuleType:
    lines = path.read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines):
        if line.startswith("TEST_AREA ="):
            lines[index] = "TEST_AREA = Path(" + repr(str(TEST_AREA)) + ")"
            break
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile("\n".join(lines) + "\n", str(path), "exec"), module.__dict__)
    return module


route_tests = load_existing_test_module(
    "test_m2_external_route", ROOT / "tests/test_m2_external_route.py"
)
inherited_tests = load_existing_test_module(
    "test_m2_inherited_chain", ROOT / "tests/test_m2_inherited_chain.py"
)
counter_tests = load_existing_test_module(
    "test_m2_inherited_counter", ROOT / "tests/test_m2_inherited_counter.py"
)


class CandidateSourceSelectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.case = route_tests.ExternalRouteTests(
            "test_positive_no_additional_external_uses_project_chain_with_old_n0_incomplete"
        )
        self.case.setUp()
        self.fx = self.case.fx
        self.formal_path = self.fx.root / "formal-sources.tsv"
        self.fx.tsv(self.formal_path, pipeline.RESEARCH_SOURCE_HEADER, FORMAL_ROWS)

    def tearDown(self) -> None:
        self.case.doCleanups()

    def write_candidate(self, rows: list[dict[str, str]]) -> Path:
        path = self.fx.root / "candidate-sources.tsv"
        self.fx.tsv(path, pipeline.RESEARCH_SOURCE_HEADER, rows)
        return path

    def call_v2(self, path: Path, report: dict, *, fixture=None) -> None:
        fixture = fixture or self.fx
        pipeline._validate_m2_external_v2_source_registry(
            path,
            candidate_origin_path=fixture.nom / "chinese-origins.tsv",
            candidate_report=report,
        )

    def test_v2_accepts_selected_claim_without_recall_projection(self) -> None:
        self.fx.add_external("new-research")
        report = self.fx.validate()
        self.assertTrue(report["valid"], report["errors"])
        path = self.write_candidate([*FORMAL_ROWS, *self.fx.source_rows])
        with (
            mock.patch.object(pipeline, "RESEARCH_SOURCES_PATH", self.formal_path),
            mock.patch.object(
                pipeline._m2_recall_projection,
                "load_effective_projection",
                side_effect=AssertionError("v2 called the retired projection"),
            ),
        ):
            self.call_v2(path, report)

    def test_v2_accepts_tp_only_source_from_validated_inherited_chain(self) -> None:
        case = counter_tests.CounterTests(
            "test_tp_positive_without_nom_is_counted_and_project_bound"
        )
        case.setUp()
        try:
            group, _ = case.tp()
            report = case.fx.validate()
            self.assertTrue(report["valid"], report["errors"])
            self.assertIn(group["group_id"], report["external_screening"]["inherited_group_ids"])
            formal_path = case.fx.root / "formal-sources.tsv"
            case.fx.tsv(formal_path, pipeline.RESEARCH_SOURCE_HEADER, FORMAL_ROWS)
            path = case.fx.root / "candidate-sources.tsv"
            case.fx.tsv(path, pipeline.RESEARCH_SOURCE_HEADER, [*FORMAL_ROWS, *case.fx.source_rows])
            with (
                mock.patch.object(pipeline, "RESEARCH_SOURCES_PATH", formal_path),
                mock.patch.object(
                    pipeline._m2_recall_projection,
                    "load_effective_projection",
                    side_effect=AssertionError("v2 called the retired projection"),
                ),
            ):
                self.call_v2(path, report, fixture=case.fx)
        finally:
            case.doCleanups()

    def test_v2_rejects_unselected_source_addition(self) -> None:
        report = self.fx.validate()
        extra = {field: "" for field in pipeline.RESEARCH_SOURCE_HEADER}
        extra.update(
            source_id="SRC-TEST-UNSELECTED",
            tier="authoritative-reference",
            language="zh",
            source_kind="dictionary",
            authority_level="institutional",
            title="fixture",
            publisher_or_owner="fixture",
            locator="https://example.invalid/x",
            accessed_at="2026-10-04",
            allowed_use="fixture",
            notes="fixture",
        )
        path = self.write_candidate([*FORMAL_ROWS, extra])
        with mock.patch.object(pipeline, "RESEARCH_SOURCES_PATH", self.formal_path):
            with self.assertRaisesRegex(pipeline.PipelineError, "only sources selected"):
                self.call_v2(path, report)

    def test_v2_rejects_changed_formal_prefix(self) -> None:
        report = self.fx.validate()
        changed = [dict(row) for row in FORMAL_ROWS]
        changed[0]["notes"] += " altered"
        path = self.write_candidate(changed)
        with mock.patch.object(pipeline, "RESEARCH_SOURCES_PATH", self.formal_path):
            with self.assertRaisesRegex(pipeline.PipelineError, "preserve every formal row exactly"):
                self.call_v2(path, report)

    def test_v2_rejects_tp_source_without_validated_inherited_group(self) -> None:
        case = counter_tests.CounterTests(
            "test_tp_positive_without_nom_is_counted_and_project_bound"
        )
        case.setUp()
        try:
            _, _ = case.tp()
            report = case.fx.validate()
            self.assertTrue(report["valid"], report["errors"])
            unvalidated = dict(report)
            unvalidated["external_screening"] = dict(
                report["external_screening"], inherited_group_ids=[]
            )
            formal_path = case.fx.root / "formal-sources.tsv"
            case.fx.tsv(formal_path, pipeline.RESEARCH_SOURCE_HEADER, FORMAL_ROWS)
            path = case.fx.root / "candidate-sources.tsv"
            case.fx.tsv(path, pipeline.RESEARCH_SOURCE_HEADER, [*FORMAL_ROWS, *case.fx.source_rows])
            with mock.patch.object(pipeline, "RESEARCH_SOURCES_PATH", formal_path):
                with self.assertRaisesRegex(pipeline.PipelineError, "only sources selected"):
                    self.call_v2(path, unvalidated, fixture=case.fx)
        finally:
            case.doCleanups()

    def test_v2_rejects_invalid_report(self) -> None:
        report = self.fx.validate()
        path = self.write_candidate(FORMAL_ROWS)
        with mock.patch.object(pipeline, "RESEARCH_SOURCES_PATH", self.formal_path):
            with self.assertRaisesRegex(pipeline.PipelineError, "valid current nomenclature report"):
                self.call_v2(path, dict(report, valid=False))

    def test_legacy_validator_retains_exact_recall_projection_rule(self) -> None:
        extra = {field: "" for field in pipeline.RESEARCH_SOURCE_HEADER}
        extra.update(
            source_id="SRC-TEST-V1-LOCKED",
            tier="authoritative-reference",
            language="zh",
            source_kind="dictionary",
            authority_level="institutional",
            title="fixture",
            publisher_or_owner="fixture",
            locator="https://example.invalid/locked",
            accessed_at="2026-10-04",
            allowed_use="fixture",
            notes="locked projection fixture",
        )
        path = self.write_candidate([*FORMAL_ROWS, extra])
        origin_path = self.fx.root / "empty-origins.tsv"
        self.fx.tsv(origin_path, pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], [])
        with (
            mock.patch.object(pipeline, "RESEARCH_SOURCES_PATH", self.formal_path),
            mock.patch.object(
                pipeline._m2_recall_projection,
                "load_effective_projection",
                return_value={"source_additions": [extra]},
        )):
            pipeline._validate_m2_repair_source_registry(path, candidate_origin_path=origin_path)
            drifted = dict(extra, notes="changed")
            self.fx.tsv(path, pipeline.RESEARCH_SOURCE_HEADER, [*FORMAL_ROWS, drifted])
            with self.assertRaisesRegex(
                pipeline.PipelineError, "differs from its trusted producer projection"
            ):
                pipeline._validate_m2_repair_source_registry(path, candidate_origin_path=origin_path)


def main() -> int:
    suite = unittest.TestSuite()
    loader = unittest.defaultTestLoader
    for module in (route_tests, inherited_tests, counter_tests):
        suite.addTests(loader.loadTestsFromModule(module))
    suite.addTests(loader.loadTestsFromTestCase(CandidateSourceSelectionTests))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
