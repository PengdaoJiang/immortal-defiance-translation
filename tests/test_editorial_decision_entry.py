"""Offline boundaries of the dynamic system experiment, not literary acceptance."""
from contextlib import redirect_stderr
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tests import benchmark_editorial_latency as benchmark
from tests.editorial_decision_cases import build_real_decision_cases, FAMILY_BASE
from tests.editorial_decision_model import replay_decision_case


class SystemDecisionEntryTests(unittest.TestCase):
    def test_execution_bridge_rejects_missing_extra_and_misordered_views(self):
        trace = {"trace": [{"action_id": "first"}, {"action_id": "second"}]}
        for rows in ([], [{"action_id": "first"}],
                     [{"action_id": "second"}, {"action_id": "first"}],
                     [{"action_id": "first"}, {"action_id": "second"}, {"action_id": "extra"}]):
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, "one exact ordered input view"):
                benchmark.schedule_observed_decision_actions({}, trace, {"actions": rows})

    def test_execution_bridge_cannot_relabel_future_check_as_mechanical(self):
        case = {"actions": [{"id": "future", "kind": "check", "future_unobserved_action": True, "evidence_refs": []}]}
        replay = {"trace": [{"action_id": "future"}]}
        views = {"actions": [{"action_id": "future"}]}
        with self.assertRaisesRegex(ValueError, "cannot relabel a future check"):
            benchmark.schedule_observed_decision_actions(case, replay, views)

    def test_offline_cli_cannot_start_models_or_mix_experiments(self):
        with mock.patch.object(benchmark, "solve_system_revisions") as solve:
            self.assertEqual(benchmark.main(["--solve-system", "--output", "build/test"]), 0)
            solve.assert_called_once_with(Path("build/test"))
        for flags in (["--execute"], ["--exe", "codex.exe"], ["--solve-revisions"],
                      ["--analyze-revisions"], ["--case", "residual-moment"],
                      ["--source-store", "store"], ["--frozen-input", "input.json"]):
            with self.subTest(flags=flags), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                benchmark.main(["--solve-system", "--output", "build/test", *flags])

    def test_future_observations_are_never_supplied_to_planning(self):
        with tempfile.TemporaryDirectory(prefix="editorial-system-entry-") as temporary:
            root = Path(temporary)
            for name in ("editorial_decision_model.py", "editorial_decision_cases.py", "benchmark_editorial_latency.py"):
                path = root / "tests" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("synthetic implementation identity", encoding="utf-8")
            case = {"id": "fixture", "targets": {"max_loss": 0}}
            observations = [{"action_id": "read", "outcome_id": "hidden-outcome"}]
            bundle = {"cases": {"fixture": case}, "replays": {"fixture": observations},
                      "evidence": [], "validation": {"fixture": {"synthetic": True}}}
            seen = []

            def solve(value):
                self.assertNotIn("hidden-outcome", json.dumps(value))
                seen.append(value)
                return {"synthetic": True, "threshold": value["targets"]["max_loss"]}

            output = root / "build" / "system"
            with mock.patch.object(benchmark, "ROOT", root), \
                 mock.patch("tests.editorial_decision_cases.build_real_decision_cases", return_value=bundle), \
                 mock.patch("tests.editorial_decision_model.solve_decision_case", side_effect=solve), \
                 mock.patch("tests.editorial_decision_model.replay_decision_case", return_value={"synthetic": True}), \
                 mock.patch.object(benchmark, "verify_decision_input_views", return_value={"synthetic": True}), \
                 mock.patch.object(benchmark, "schedule_observed_decision_actions", return_value={"synthetic": True}), \
                 mock.patch.object(benchmark.subprocess, "run", side_effect=AssertionError("no subprocess")):
                report = benchmark.solve_system_revisions(output)
                self.assertEqual(len(seen), 4)
                self.assertEqual(json.loads((output / "observed-responses.json").read_text(encoding="utf-8")), bundle["replays"])
                self.assertNotIn("hidden-outcome", (output / "model-inputs.json").read_text(encoding="utf-8"))
                self.assertEqual(case["targets"]["max_loss"], 0)
                self.assertFalse(report["construction_resumed"])
                self.assertFalse(report["formal_installation"])
                with self.assertRaisesRegex(ValueError, "new build"):
                    benchmark.solve_system_revisions(output)
                with self.assertRaisesRegex(ValueError, "new build"):
                    benchmark.solve_system_revisions(root / "outside-build")


@unittest.skipUnless((benchmark.ROOT / FAMILY_BASE / "void-nirvana-interfaces/output-locks.json").is_file(),
                     "requires the existing frozen literary revision records")
class RealSystemIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = build_real_decision_cases(benchmark.ROOT)

    def test_real_dynamic_states_feed_exact_reader_and_existing_execution_solver(self):
        for name, case in self.bundle["cases"].items():
            with self.subTest(name=name), mock.patch.object(
                benchmark.subprocess, "run", side_effect=AssertionError("offline only")
            ):
                observed = self.bundle["replays"][name]
                replay = replay_decision_case(case, observed)
                views = benchmark.verify_decision_input_views(benchmark.ROOT, case, observed)
                self.assertEqual(len(views["actions"]), len(observed))
                self.assertGreater(views["unique_verified_body_bytes"], 0)
                self.assertGreaterEqual(views["delivered_action_bytes"], views["unique_verified_body_bytes"])
                self.assertEqual([step["input_bytes"]["bytes"] for step in replay["trace"]],
                                 [view["delivered_bytes"] for view in views["actions"]])
                self.assertFalse(views["formal_installation"])
                execution = benchmark.schedule_observed_decision_actions(case, replay, views)
                expected = "conditional-unknown" if replay["final_state"]["stop_allowed"] else "blocked-scope"
                self.assertTrue(execution["solution"]["frontier"])
                self.assertEqual({plan["target_status"] for plan in execution["solution"]["frontier"]}, {expected})
                self.assertTrue(all(task["kind"] == "mechanical" for task in execution["execution_input"]["tasks"]))
                self.assertTrue(all(task["duration"]["kind"] == "unknown" for task in execution["execution_input"]["tasks"]))

    def test_changed_body_hash_is_rejected_before_read_view_can_be_used(self):
        case = copy.deepcopy(self.bundle["cases"]["wing-2445"])
        first = case["initial"]["candidate_id"]
        candidate = next(row for row in case["candidates"] if row["id"] == first)
        candidate["evidence_refs"][0]["sha256"] = "0" * 64
        with self.assertRaises((ValueError, RuntimeError)):
            benchmark.verify_decision_input_views(
                benchmark.ROOT, case, self.bundle["replays"]["wing-2445"][:1]
            )

    def test_declared_size_cannot_falsify_the_input_cost(self):
        case = copy.deepcopy(self.bundle["cases"]["wing-2445"])
        def falsify(value):
            if isinstance(value, dict):
                if "path" in value and "sha256" in value and "bytes" in value:
                    value["bytes"] = 0
                for child in value.values():
                    falsify(child)
            elif isinstance(value, list):
                for child in value:
                    falsify(child)
        falsify(case)
        with self.assertRaisesRegex(ValueError, "byte size does not match"):
            benchmark.verify_decision_input_views(
                benchmark.ROOT, case, self.bundle["replays"]["wing-2445"][:1]
            )


if __name__ == "__main__":
    unittest.main()
