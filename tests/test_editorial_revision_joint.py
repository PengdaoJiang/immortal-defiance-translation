"""Integration boundaries for the offline joint solver; no model calls."""
from contextlib import redirect_stderr
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tests import benchmark_editorial_latency as benchmark


class JointRevisionEntryTests(unittest.TestCase):
    def test_cli_solving_requires_no_cli_and_rejects_execution(self):
        with mock.patch.object(benchmark, "solve_revisions") as solve:
            self.assertEqual(benchmark.main(["--solve-revisions", "--output", "build/test-only"]), 0)
            solve.assert_called_once_with(Path("build/test-only"))
        for flags in (["--execute"], ["--exe", "codex.exe"], ["--case", "residual-moment"],
                      ["--source-store", "existing"], ["--analyze-revisions"]):
            with self.subTest(flags=flags), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                benchmark.main(["--solve-revisions", "--output", "build/test-only", *flags])

    def test_saved_model_inputs_and_capacity_solutions_without_external_writes(self):
        with tempfile.TemporaryDirectory(prefix="joint-model-entry-") as directory:
            root = Path(directory)
            for name in ("editorial_revision_model.py", "editorial_revision_cases.py", "benchmark_editorial_latency.py"):
                path = root / "tests" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("synthetic implementation identity", encoding="utf-8")
            output = root / "build" / "solution"
            fixture = {"cases": {"fixture": {"resources": {"model_slots": 3, "publish_slots": 1}}},
                       "validation": {"fixture": {"synthetic": True}}, "evidence": []}
            with mock.patch.object(benchmark, "ROOT", root), \
                 mock.patch("tests.editorial_revision_cases.build_real_cases", return_value=fixture), \
                 mock.patch("tests.editorial_revision_model.solve_case", side_effect=lambda c: {"search": {"slots": c["resources"]["model_slots"]}}), \
                 mock.patch.object(benchmark, "verify_errata_model_projection", return_value={"synthetic": True}), \
                 mock.patch.object(benchmark.subprocess, "run", side_effect=AssertionError("no subprocess")):
                report = benchmark.solve_revisions(output)
                self.assertEqual(json.loads((output / "model-inputs.json").read_text(encoding="utf-8"))["cases"], fixture["cases"])
                self.assertEqual(report["solutions"]["fixture"], {"search": {"slots": 3}})
                self.assertEqual({key: value["search"]["slots"] for key, value in report["capacity_comparisons"]["fixture"].items()},
                                 {"1": 1, "2": 2, "4": 4, "16": 16})
                self.assertEqual(fixture["cases"]["fixture"]["resources"]["model_slots"], 3)
                self.assertFalse(report["construction_resumed"])
                self.assertFalse(report["global_formal_30_60_proven"])
                with self.assertRaisesRegex(ValueError, "new build"):
                    benchmark.solve_revisions(output)
                with self.assertRaisesRegex(ValueError, "new build"):
                    benchmark.solve_revisions(root / "outside-build")

    def test_real_shared_values_reconstruct_all_frozen_operations(self):
        root = Path(__file__).resolve().parents[1]
        bundle = root / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/emptiness-family"
        if not (bundle / "current-use-deltas.jsonl").is_file():
            self.skipTest("local frozen research bundle unavailable")
        result = benchmark.verify_errata_model_projection(root)
        self.assertEqual(result["use_count"], 1490)
        self.assertEqual(result["operation_count"], 10290)
        self.assertEqual(result["unique_after_values"], 383)
        self.assertEqual(result["before_values_supplied_to_planner"], 0)
        self.assertTrue(result["exact_rows_equal_to_frozen_oracle"])
        self.assertEqual(result["unresolved"], [])
        self.assertFalse(result["formal_installation"])

    def test_solved_root_subset_drives_only_its_bound_errata(self):
        from tests.editorial_revision_cases import build_emptiness_case
        from tests.editorial_revision_model import solve_case
        root = Path(__file__).resolve().parents[1]
        if not (root / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/emptiness-family/output-locks.json").is_file():
            self.skipTest("local frozen research bundle unavailable")
        case = build_emptiness_case(root, ["NOM-000825"])
        solution = solve_case(case)
        keys = {node.removeprefix("use:") for node in solution["impact"]["definite"] if node.startswith("use:")}
        self.assertEqual(len(keys), 2)
        result = benchmark.verify_errata_model_projection(root, keys)
        self.assertEqual(result["use_count"], 2)
        self.assertEqual(result["operation_count"], 14)
        self.assertTrue(result["exact_rows_equal_to_frozen_oracle"])
        self.assertFalse(result["formal_installation"])


if __name__ == "__main__":
    unittest.main()
