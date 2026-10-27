"""Actual historical event adapters: no API, publication, or invented runtime."""
from __future__ import annotations

import copy
import hashlib
from pathlib import Path
import unittest
from unittest import mock

from tests import editorial_decision_cases as cases
from tests.editorial_decision_model import decision_action_inputs, replay_decision_case, solve_decision_case


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless((ROOT / cases.FAMILY_BASE / "void-nirvana-interfaces/output-locks.json").is_file(),
                     "requires the existing frozen literary revision records")
class RealDecisionCasesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch("subprocess.run", side_effect=AssertionError("CLI/model use forbidden")) as process:
            cls.built = cases.build_real_decision_cases(ROOT)
            process.assert_not_called()

    def test_five_cases_have_separate_replays_and_no_future_initial_evidence(self):
        self.assertEqual(set(self.built["cases"]), {"wing-2445", "location-2750", "mirror-214", "names-1122", "emptiness-pending"})
        for identity, case in self.built["cases"].items():
            self.assertNotIn("replay", case)
            self.assertNotIn("validation", case)
            self.assertNotIn("expected_final", case)
            self.assertEqual(case["initial"]["evidence_ids"], [])
            self.assertIn(identity, self.built["replays"])
            self.assertFalse(case["formal_acceptance_granted"])
            self.assertLessEqual(len(case["actions"]), 6)
            self.assertTrue(all(action["duration"]["kind"] == "unknown" for action in case["actions"]))

    def test_wing_earlier_C_missed_and_A_found_actual_six_location_error(self):
        case = self.built["cases"]["wing-2445"]
        record = self.built["validation"]["wing-2445"]["event_record"]
        self.assertEqual([event["role"] for event in record["events"]], ["P", "C", "A", "P", "C", "A"])
        self.assertEqual(record["events"][1]["reported_finding"], "supported-without-mandatory-repair")
        self.assertEqual(record["events"][2]["reported_finding"], "rework-required")
        self.assertEqual(record["discovery_role"], "A")
        self.assertTrue(record["prior_C_missed_issue"])
        self.assertEqual(len(record["revisions"]), 6)
        self.assertIn("two wingbeats", record["revisions"][0]["before"])
        self.assertIn("two wings detaching in succession", record["revisions"][0]["after"])
        c_evidence = next(row for row in case["evidence"] if row["id"] == record["events"][1]["id"])
        self.assertEqual(len(c_evidence["possible_worlds"]), len(case["worlds"]))

    def test_location_seven_real_fields_do_not_create_missing_A(self):
        case = self.built["cases"]["location-2750"]
        validation = self.built["validation"]["location-2750"]
        record = validation["event_record"]
        self.assertEqual([event["role"] for event in record["events"]], ["P", "C", "P", "C"])
        self.assertEqual(len(record["revisions"]), 7)
        self.assertTrue(validation["feature_changes"]["uncertainty_marker_preserved"])
        self.assertFalse(any(row["kind"] == "approval" for row in case["evidence"]))
        self.assertTrue(validation["expected_final"]["missing_approval"])
        self.assertFalse(validation["expected_final"]["stop_allowed"])

    def test_mirror_repair_is_one_previously_written_table_value(self):
        case = self.built["cases"]["mirror-214"]
        validation = self.built["validation"]["mirror-214"]
        record = validation["event_record"]
        self.assertEqual(len(record["revisions"]), 1)
        self.assertFalse(record["semantic_judgment_changed_by_repair"])
        self.assertTrue(validation["feature_changes"]["exact_same_as_original_table_after"])
        self.assertEqual(record["revisions"][0]["pointer"], "/item_records/23/exact_current_projection/english_precedents/0/risks")
        self.assertEqual(record["events"][-1]["decision_utc"], "2026-10-18T12:02:13.5461315Z")

    def test_exact_names_inheritance_does_not_claim_today_applicability(self):
        case = self.built["cases"]["names-1122"]
        candidate = next(row for row in case["candidates"] if row["id"] == case["initial"]["candidate_id"])
        self.assertEqual(candidate["features"]["use_count"], 95)
        self.assertEqual(candidate["features"]["paragraph_count"], 90)
        self.assertEqual(len(case["initial"]["consumer_versions"]), 95)
        self.assertTrue(self.built["validation"]["names-1122"]["not_current_project_applicability_check"])
        self.assertTrue(all(value != candidate["id"] for value in case["initial"]["consumer_versions"].values()))

    def test_emptiness_unassessed_risk_is_unknown_separately_from_approval(self):
        case = self.built["cases"]["emptiness-pending"]
        validation = self.built["validation"]["emptiness-pending"]
        self.assertEqual(len(case["defects"]), 1)
        self.assertIsNone(case["defects"][0]["loss"])
        self.assertEqual(validation["feature_changes"]["source_scope_count"], 13)
        self.assertFalse(any(row["kind"] == "approval" for row in case["evidence"]))
        self.assertTrue(validation["expected_final"]["missing_approval"])
        future = next(action for action in case["actions"] if action.get("future_unobserved_action"))
        self.assertTrue(any(outcome.get("no_information") for outcome in future["outcomes"]))
        self.assertTrue(all(outcome["possible_worlds"] == [world["id"] for world in case["worlds"]] for outcome in future["outcomes"]))

    def test_approval_is_bound_to_exact_scope_source_conditions_candidate(self):
        for case in self.built["cases"].values():
            by_id = {row["id"]: row for row in case["candidates"]}
            for evidence in case["evidence"]:
                self.assertEqual({key: evidence[key] for key in ("scope", "source_version", "condition_version")},
                                 {key: by_id[evidence["candidate_id"]][key] for key in ("scope", "source_version", "condition_version")})
                if evidence["kind"] == "approval":
                    self.assertEqual(evidence["record_status"], "accepted")
                    self.assertEqual(evidence["task_id"], cases.A_ID)
                    self.assertTrue(evidence["evidence_refs"])
                    self.assertEqual(set(evidence["possible_worlds"]), {row["id"] for row in case["worlds"]})
            for candidate in case["candidates"]:
                self.assertNotIn("first_discoverer", candidate["features"])
                self.assertNotIn("prior_C_missed_error", candidate["features"])

    def test_identity_must_be_in_actual_locked_report_or_metadata(self):
        reader = cases._Evidence(ROOT)
        prefix = cases.FAMILY_BASE + "void-nirvana-interfaces/"
        with self.assertRaisesRegex(ValueError, "identity is not declared"):
            cases._event(reader, "/invented/editor", "P", "v1", prefix + "producer.md", prefix + "output-locks.json", "candidate-frozen")

    def test_archive_dispositions_are_not_probability_or_runtime_estimates(self):
        for identity in ("wing-2445", "location-2750", "mirror-214"):
            record = self.built["validation"][identity]["event_record"]
            self.assertIsNone(record["probability_estimates"])
            self.assertIsNone(record["runtime_estimates"])
            for event in record["events"]:
                self.assertIsNone(event["duration_seconds"])
                self.assertTrue(event["historical_disposition_not_correctness_truth"])
                self.assertTrue(event["identity_evidence"])

    def test_evidence_retains_unchanged_bytes_and_checkout_relative_paths(self):
        for ref in self.built["evidence"]:
            self.assertFalse(Path(ref["path"]).is_absolute())
            raw = (ROOT / ref["path"]).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest().upper(), ref["sha256"])
            self.assertEqual(len(raw), ref["bytes"])

    def test_all_case_exact_refs_carry_locked_original_byte_counts(self):
        def refs(value):
            if isinstance(value, dict):
                if "path" in value and "sha256" in value:
                    yield value
                for child in value.values():
                    yield from refs(child)
            elif isinstance(value, list):
                for child in value:
                    yield from refs(child)

        originals = {ref["path"]: ref for ref in self.built["evidence"]}
        for ref in refs(self.built):
            self.assertEqual(ref["bytes"], originals[ref["path"]]["bytes"])
            self.assertEqual(ref["sha256"], originals[ref["path"]]["sha256"])

    def test_real_replays_reach_expected_candidates_and_distinct_stop_states(self):
        for identity, case in self.built["cases"].items():
            with self.subTest(case=identity):
                replay = replay_decision_case(case, self.built["replays"][identity])
                expected = self.built["validation"][identity]["expected_final"]
                self.assertEqual(replay["final_state"]["candidate_id"], expected["candidate_id"])
                self.assertEqual(replay["final_state"]["stop_allowed"], expected["stop_allowed"])
                self.assertFalse(replay["formal_acceptance"])
                self.assertFalse(replay["publication"])
                if expected["missing_approval"]:
                    self.assertIn("no-exact-current-approval", replay["final_state"]["stop_blockers"])
                self.assertEqual(replay["final_state"]["risk"]["overall_literary_error_rate"], "unknown")

    def test_approval_does_not_itself_remove_semantic_risk(self):
        case = copy.deepcopy(self.built["cases"]["wing-2445"])
        case["initial"]["candidate_id"] = "wing-2445:v2"
        approval = next(row for row in case["evidence"] if row["kind"] == "approval")
        case["initial"]["evidence_ids"] = [approval["id"]]
        state = replay_decision_case(case, [])["final_state"]
        self.assertEqual(state["risk"]["upper_loss"], 1)
        self.assertTrue(state["matched_approval_ids"])
        self.assertFalse(state["stop_allowed"])

    def test_C_closes_recorded_issue_but_2750_still_requires_A(self):
        case = self.built["cases"]["location-2750"]
        state = replay_decision_case(case, self.built["replays"]["location-2750"])["final_state"]
        self.assertEqual(state["risk"]["upper_loss"], 0)
        self.assertEqual(state["matched_approval_ids"], [])
        self.assertFalse(state["stop_allowed"])

    def test_condition_change_invalidates_historical_reuse_without_erasing_history(self):
        case = copy.deepcopy(self.built["cases"]["names-1122"])
        candidate = next(row for row in case["candidates"] if row["id"] == case["initial"]["candidate_id"])
        candidate["condition_version"] = "0" * 64
        approval = next(row for row in case["evidence"] if row["kind"] == "approval")
        case["initial"]["evidence_ids"] = [approval["id"]]
        state = replay_decision_case(case, [])["final_state"]
        self.assertEqual(state["matched_approval_ids"], [])
        self.assertIn(approval["id"], state["received_evidence_ids"])
        self.assertFalse(state["stop_allowed"])

    def test_future_failed_response_does_not_invent_information_or_approval(self):
        case = self.built["cases"]["emptiness-pending"]
        observations = self.built["replays"]["emptiness-pending"] + [
            {"action_id": "request-unobserved-independent-review", "outcome_id": "failure-or-unavailable"}]
        state = replay_decision_case(case, observations)["final_state"]
        self.assertIsNone(state["risk"]["upper_loss"])
        self.assertFalse(state["stop_allowed"])
        self.assertEqual(state["matched_approval_ids"], [])

    def test_solver_has_complete_bounded_frontier_without_claiming_future_success(self):
        for identity, case in self.built["cases"].items():
            with self.subTest(case=identity):
                answer = solve_decision_case(case)
                self.assertTrue(answer["search"]["complete"])
                self.assertFalse(answer["formal_acceptance"])
                self.assertFalse(answer["publication"])
                if identity in {"location-2750", "emptiness-pending"}:
                    self.assertFalse(any(row["can_stop_in_some_outcome"] for row in answer["policy_frontier"]))
                if identity in {"wing-2445", "mirror-214"}:
                    self.assertTrue(any(row["can_stop_in_some_outcome"] for row in answer["policy_frontier"]))
                    self.assertFalse(any(row["guaranteed_stop"] for row in answer["policy_frontier"]))

    def test_initial_action_has_exact_candidate_source_and_conditions_entrances(self):
        for case in self.built["cases"].values():
            state = replay_decision_case(case, [])["initial_state"]
            inputs = decision_action_inputs(case, state, case["actions"][0]["id"])
            current = next(row for row in case["candidates"] if row["id"] == state["candidate_id"])
            self.assertTrue(current["evidence_refs"])
            for ref in current["evidence_refs"]:
                self.assertIn(ref, inputs["evidence_refs"])


if __name__ == "__main__":
    unittest.main()
