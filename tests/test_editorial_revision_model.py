"""Offline constraint tests; all evidence references and identities are fixtures."""
from copy import deepcopy
import unittest

from tests.editorial_revision_model import ModelError, solve_case


SHA = "A" * 64
REFS = [{"path": "fixture/verified-record.json", "sha256": SHA}]
STATE = {"content": SHA, "conditions": SHA, "responsibility": SHA}


def dep(task, kind="information"):
    return {"task": task, "kind": kind, "evidence": deepcopy(REFS)}


def rep(name="raw", covers=None, size=100):
    return {"id": name, "covers": covers or [], "bytes": size, "evidence": deepcopy(REFS)}


def task(name, seconds=1, *, kind="mechanical", parents=(), requires=(), size=100, role=None):
    row = {"id": name, "kind": kind, "depends_on": [dep(p) for p in parents],
           "requires": list(requires),
           "duration": {"kind": "observed", "seconds": seconds, "evidence": deepcopy(REFS)}}
    if kind == "model":
        row.update(identity="fixture-" + name, representations=[rep(covers=list(requires), size=size)])
        row["duration"]["representation_id"] = "raw"
    if role:
        row["role"] = role
    return row


def simple_case(tasks=None, decision=("M",), delivery=("delivery",)):
    tasks = tasks or [task("M", 5, kind="model"), task("delivery", parents=("M",), kind="consumer")]
    return {"schema_version": 1, "case_id": "offline-fixture", "nodes": [{"id": "changed", "kind": "literary"}],
            "roots": ["changed"], "edges": [], "atoms": [], "tasks": tasks,
            "obligations": [{"id": "judge", "node": "changed", "mode": "judge", "tasks": list(delivery),
                             "evidence": deepcopy(REFS)}],
            "contract": {"mode": "research-hypothesis", "reason": "Offline scheduling counterexample; not editorial acceptance."},
            "decision_tasks": list(decision), "delivery_tasks": list(delivery),
            "resources": {"model_slots": 2, "publish_slots": 1}}


def pca_case():
    common = ["source", "candidate", "condition"]
    case = simple_case([
        task("P", 5, kind="model", requires=common, role="P", size=100),
        task("C", 5, kind="model", parents=("P",), requires=common + ["P-report"], role="C", size=140),
        task("A", 5, kind="model", parents=("P", "C"), requires=common + ["P-report", "C-report"], role="A", size=180),
        task("assemble", 6, parents=("P",)),
        task("publish", 2, kind="publish", parents=("A", "assemble")),
        task("delivery", 1, kind="consumer", parents=("publish",)),
    ], decision=("A",))
    case["atoms"] = [{"id": atom, "kind": atom, "sha256": SHA} for atom in common]
    case["atoms"] += [{"id": role + "-report", "kind": "prior-report", "sha256": SHA,
                       "produced_by": role} for role in ("P", "C")]
    case["contract"] = {"mode": "current-pca", "chains": [{"producer": "P", "counter": "C", "adjudicator": "A"}]}
    return case


class RevisionModelTests(unittest.TestCase):
    def test_current_chain_and_parallel_mechanical_preparation(self):
        case = pca_case()
        original = deepcopy(case)
        result = solve_case(case)
        self.assertEqual(case, original)
        self.assertTrue(result["search"]["complete"])
        plan = result["frontier"][0]
        self.assertEqual(plan["decision"]["seconds"], 15)
        self.assertEqual(plan["delivery"]["seconds"], 18)
        self.assertEqual(plan["model_input_bytes"], 420)
        self.assertEqual(len(plan["model_inputs"]), 3)
        self.assertEqual(plan["target_status"], "observed-envelope-feasible")
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["end_to_end_slo_proven"])

    def test_impact_cycle_is_fixed_point_but_history_does_not_propagate(self):
        case = simple_case()
        case["nodes"] += [{"id": "mirror", "kind": "projection"}, {"id": "archive", "kind": "history"}]
        case["edges"] = [{"from": a, "to": b, "kind": kind, "evidence": deepcopy(REFS)} for a, b, kind in
                         [("changed", "mirror", "projection"), ("mirror", "changed", "semantic"),
                          ("changed", "archive", "history")]]
        case["obligations"].append({"id": "mirror", "node": "mirror", "mode": "inherit", "tasks": [],
                                    "baseline": deepcopy(STATE), "current": deepcopy(STATE), "evidence": deepcopy(REFS)})
        result = solve_case(case)
        self.assertEqual(result["impact"]["definite"], ["changed", "mirror"])
        self.assertEqual(result["impact"]["maybe"], [])
        self.assertEqual(result["obligations"]["inherited"], ["mirror"])

    def test_only_reachable_unknown_edges_block_and_remain_maybe(self):
        case = simple_case()
        case["nodes"] += [{"id": name, "kind": "literary"} for name in ("unknown", "unrelated")]
        edge = {"from": "unrelated", "to": "unknown", "kind": "unknown", "evidence": deepcopy(REFS)}
        case["edges"] = [edge]
        self.assertEqual(solve_case(case)["frontier"][0]["target_status"], "observed-envelope-feasible")
        edge["from"] = "changed"
        result = solve_case(case)
        self.assertEqual(result["impact"]["maybe"], ["unknown"])
        self.assertEqual(result["impact"]["unknown_edges"], [edge])
        self.assertEqual(result["frontier"][0]["target_status"], "blocked-scope")
        self.assertEqual(result["obligations"]["uncovered_nodes"], ["unknown"])

    def test_execution_cycle_and_missing_dependency_rejected(self):
        case = simple_case()
        case["tasks"][0]["depends_on"] = [dep("delivery")]
        with self.assertRaisesRegex(ModelError, "cycle"):
            solve_case(case)
        case["tasks"][0]["depends_on"] = [dep("missing")]
        with self.assertRaisesRegex(ModelError, "missing task dependency"):
            solve_case(case)

    def test_same_words_with_changed_conditions_cannot_inherit_or_stop(self):
        case = simple_case()
        obligation = case["obligations"][0]
        obligation.update(mode="inherit", baseline=deepcopy(STATE), current=deepcopy(STATE))
        obligation["current"]["conditions"] = "B" * 64
        with self.assertRaisesRegex(ModelError, "conditions/responsibility cannot inherit"):
            solve_case(case)
        obligation["current"] = deepcopy(STATE)
        case["nodes"].append({"id": "dependent", "kind": "literary"})
        case["edges"] = [{"from": "changed", "to": "dependent", "kind": "semantic", "evidence": deepcopy(REFS),
                          "stop": {"before": deepcopy(STATE), "after": deepcopy(STATE)}}]
        self.assertEqual(solve_case(case)["impact"]["stopped_edges"], [0])
        case["edges"][0]["stop"]["after"]["conditions"] = "B" * 64
        self.assertIn("dependent", solve_case(case)["impact"]["definite"])

    def test_condition_atom_must_be_present_in_every_representation(self):
        case = pca_case()
        case["tasks"][1]["representations"][0]["covers"].remove("condition")
        with self.assertRaisesRegex(ModelError, "omits a required atom/condition"):
            solve_case(case)

    def test_actual_upstream_report_cannot_arrive_without_prerequisite(self):
        case = pca_case()
        case["tasks"][2]["depends_on"] = [dep("P")]
        with self.assertRaisesRegex(ModelError, "not an execution prerequisite"):
            solve_case(case)
        # Removing requires cannot hide a future report still transmitted in covers.
        case["tasks"][2]["requires"].remove("C-report")
        with self.assertRaisesRegex(ModelError, "not an execution prerequisite"):
            solve_case(case)

    def test_current_contract_does_not_accept_empty_tasks_or_early_endpoint(self):
        case = pca_case()
        case["obligations"][0]["tasks"] = []
        with self.assertRaisesRegex(ModelError, "effective model tasks"):
            solve_case(case)
        case = pca_case()
        case["decision_tasks"] = ["P"]
        with self.assertRaisesRegex(ModelError, "omit a triggered adjudication"):
            solve_case(case)
        case = pca_case()
        case["tasks"][1]["identity"] = case["tasks"][0]["identity"]
        with self.assertRaisesRegex(ModelError, "distinct declared real identities"):
            solve_case(case)

    def test_independent_readers_are_billed_separately_and_slots_change_schedule(self):
        case = simple_case([task("S", 10, kind="model", size=90), task("U", 10, kind="model", size=90),
                            task("delivery", 0, kind="consumer", parents=("S", "U"))], decision=("S", "U"))
        parallel = solve_case(case)
        self.assertEqual(parallel["frontier"][0]["decision"]["seconds"], 10)
        self.assertEqual(parallel["frontier"][0]["model_input_bytes"], 180)
        case["resources"]["model_slots"] = 1
        serial = solve_case(case)
        self.assertEqual(serial["frontier"][0]["decision"]["seconds"], 20)
        case["resources"]["model_slots"] = 16
        many = solve_case(case)
        self.assertEqual(many["search"]["effective_model_slots"], 2)
        self.assertEqual(many["search"]["states"], parallel["search"]["states"])

    def test_unique_publication_resource_cannot_overlap(self):
        case = simple_case([task("M", 1, kind="model"),
                            task("pub1", 5, kind="publish", parents=("M",)),
                            task("pub2", 5, kind="publish", parents=("M",)),
                            task("delivery", 0, kind="consumer", parents=("pub1", "pub2"))])
        plan = solve_case(case)["frontier"][0]
        pubs = sorted((r["start"]["seconds"], r["finish"]["seconds"]) for r in plan["schedule"] if r["resource"] == "publish")
        self.assertLessEqual(pubs[0][1], pubs[1][0])
        self.assertEqual(plan["delivery"]["seconds"], 11)

    def test_unknown_duration_not_zero_and_has_explicit_remaining_budget(self):
        case = simple_case()
        case["tasks"][0]["duration"] = {"kind": "unknown"}
        plan = solve_case(case)["frontier"][0]
        self.assertIsNone(plan["decision"]["seconds"])
        self.assertEqual(plan["target_status"], "conditional-unknown")
        self.assertEqual(plan["delivery"]["max_of_paths"][0]["known_seconds"], 1)
        self.assertEqual(plan["delivery"]["max_of_paths"][0]["remaining_budget_seconds"], 59)
        case["tasks"][0]["duration"]["seconds"] = 0
        with self.assertRaisesRegex(ModelError, "unknown duration cannot"):
            solve_case(case)

    def test_compact_input_cannot_reuse_unmatched_observed_latency(self):
        case = simple_case()
        case["tasks"][0]["duration"]["seconds"] = 35
        case["tasks"][0]["representations"].append(rep("compact", size=40))
        result = solve_case(case)
        plans = {p["representations"]["M"]: p for p in result["frontier"]}
        self.assertEqual(plans["raw"]["target_status"], "infeasible-fixed-envelope")
        self.assertEqual(plans["compact"]["target_status"], "conditional-unknown")
        self.assertIsNone(plans["compact"]["decision"]["seconds"])
        self.assertEqual(plans["compact"]["model_input_bytes"], 40)

    def test_distinct_unobserved_representations_do_not_share_duration_variable(self):
        case = simple_case()
        case["tasks"][0]["duration"] = {"kind": "unknown"}
        case["tasks"][0]["representations"].append(rep("compact", size=40))
        result = solve_case(case)
        self.assertEqual(len(result["frontier"]), 2)
        variables = [p["decision"]["max_of_paths"][0]["unknown_tasks"] for p in result["frontier"]]
        self.assertNotEqual(*variables)

    def test_inactive_branch_is_not_executed_or_charged(self):
        case = simple_case()
        case["nodes"].append({"id": "unrelated", "kind": "literary"})
        extra = task("unrelated", 1000, kind="model", size=9000)
        extra["duration"] = {"kind": "unknown"}
        case["tasks"].append(extra)
        case["obligations"].append({"id": "unrelated", "node": "unrelated", "mode": "judge",
                                    "tasks": ["unrelated"], "evidence": deepcopy(REFS)})
        result = solve_case(case)
        self.assertEqual(result["inactive_tasks"], ["unrelated"])
        self.assertEqual(result["frontier"][0]["model_input_bytes"], 100)
        self.assertEqual(result["frontier"][0]["decision"]["seconds"], 5)

    def test_unresolved_mechanical_case_does_not_report_zero_second_decision(self):
        case = simple_case([task("delivery", 2, kind="consumer")], decision=())
        case["obligations"][0]["mode"] = "unresolved"
        result = solve_case(case)
        plan = result["frontier"][0]
        self.assertIsNone(plan["decision"]["seconds"])
        self.assertFalse(plan["decision"]["completion_defined"])
        self.assertEqual(plan["decision"]["lower_bound_seconds"], 0)
        self.assertEqual(plan["target_status"], "blocked-scope")
        case["obligations"][0].update(mode="inherit", baseline=deepcopy(STATE), current=deepcopy(STATE))
        plan = solve_case(case)["frontier"][0]
        self.assertTrue(plan["decision"]["completion_defined"])
        self.assertEqual(plan["decision"]["seconds"], 0)

    def test_enumeration_finds_schedule_a_single_greedy_order_misses(self):
        case = simple_case([task("long", 10, kind="model"), task("short", 1, kind="model"),
                            task("expensive", 100, parents=("short",)),
                            task("delivery", 0, kind="consumer", parents=("long", "expensive"))],
                           decision=("long", "short"))
        case["resources"]["model_slots"] = 1
        result = solve_case(case)
        self.assertEqual(result["frontier_kind"], "exact-fixed-duration")
        self.assertEqual(result["frontier"][0]["delivery"]["seconds"], 101)
        self.assertEqual(result["frontier"][0]["order"][0], "short")

    def test_search_cutoff_does_not_claim_optimality(self):
        case = pca_case()
        case["limits"] = {"max_plans": 1}
        result = solve_case(case)
        self.assertFalse(result["search"]["complete"])
        self.assertEqual(result["frontier_kind"], "partial-search")
        case["limits"] = {"max_tasks": 2}
        with self.assertRaisesRegex(ModelError, "exact-search bound"):
            solve_case(case)

    def test_scenario_is_not_an_observed_instance_or_slo_proof(self):
        case = simple_case()
        case["tasks"][0]["duration"]["kind"] = "scenario"
        result = solve_case(case)
        self.assertEqual(result["frontier"][0]["target_status"], "scenario-feasible")
        self.assertFalse(result["end_to_end_slo_proven"])

    def test_explicit_projection_disposition_is_not_a_new_literary_judgment(self):
        case = simple_case()
        case["nodes"].append({"id": "carrier", "kind": "projection"})
        case["edges"] = [{"from": "changed", "to": "carrier", "kind": "projection", "evidence": deepcopy(REFS)}]
        self.assertFalse(solve_case(case)["declared_scope_complete"])
        case["obligations"].append({"id": "copy", "node": "carrier", "mode": "propagate", "tasks": ["delivery"],
                                    "evidence": deepcopy(REFS)})
        result = solve_case(case)
        self.assertTrue(result["declared_scope_complete"])
        self.assertEqual(result["obligations"]["propagated"], ["copy"])
        self.assertEqual(result["obligations"]["judged"], ["judge"])
        case["obligations"][1]["tasks"] = ["M"]
        with self.assertRaisesRegex(ModelError, "propagate cannot directly"):
            solve_case(case)

    def test_mechanical_input_cost_is_a_separate_pareto_objective(self):
        row = task("delivery", kind="consumer")
        row["representations"] = [rep(size=400), rep("factor", size=100)]
        row["duration"] = {"kind": "unknown"}
        case = simple_case([row], decision=())
        case["obligations"][0].update(mode="inherit", baseline=deepcopy(STATE), current=deepcopy(STATE))
        case["id"] = case.pop("case_id")
        result = solve_case(case)
        self.assertEqual(result["case_id"], "offline-fixture")
        plans = {p["representations"]["delivery"]: p for p in result["frontier"]}
        self.assertEqual(plans["raw"]["all_task_input_bytes"], 400)
        self.assertEqual(plans["factor"]["all_task_input_bytes"], 100)
        self.assertEqual(plans["factor"]["model_input_bytes"], 0)
        # Distinct unknown runtimes mean neither is called latency-optimal.
        self.assertEqual(len(plans), 2)

    def test_one_identity_cannot_execute_concurrently_in_two_slots(self):
        case = simple_case([task("pre", kind="model"), task("final", kind="model"),
                            task("delivery", kind="consumer", parents=("pre", "final"))], decision=("final",))
        case["tasks"][1]["identity"] = case["tasks"][0]["identity"]
        with self.assertRaisesRegex(ModelError, "same identity tasks require explicit"):
            solve_case(case)
        case["tasks"][1]["depends_on"] = [dep("pre")]
        result = solve_case(case)
        self.assertEqual(result["frontier"][0]["decision"]["seconds"], 2)

    def test_future_report_stays_symbolic_and_is_charged_per_recipient(self):
        case = simple_case([task("C", 4, kind="model"),
                            task("A", 4, kind="model", parents=("C",), requires=("future-C",)),
                            task("read", 1, kind="consumer", parents=("A",), requires=("future-C",))],
                           decision=("A",), delivery=("read",))
        case["atoms"] = [{"id": "future-C", "kind": "prior-report", "produced_by": "C", "sha256": None, "symbolic": True}]
        case["tasks"][1]["representations"][0]["unknown_bytes"] = ["future-C"]
        case["tasks"][2]["representations"] = [rep(covers=["future-C"], size=20)]
        case["tasks"][2]["representations"][0]["unknown_bytes"] = ["future-C"]
        case["tasks"][2]["duration"]["representation_id"] = "raw"
        case["obligations"][0]["mode"] = "unresolved"
        for row in case["tasks"]:
            row.pop("identity", None)
        result = solve_case(case)
        plan = result["frontier"][0]
        self.assertEqual(plan["target_status"], "blocked-scope")
        self.assertIsNone(plan["model_input_bytes"])
        self.assertEqual(plan["model_input_known_bytes"], 200)
        self.assertEqual(plan["model_input_unknown_bytes"], {"future-C": 1})
        self.assertEqual(plan["all_task_input_unknown_bytes"], {"future-C": 2})
        self.assertEqual(plan["all_task_input_known_bytes"], 220)
        self.assertIsNone(plan["decision"]["seconds"])
        row = next(r for r in plan["schedule"] if r["task"] == "A")
        self.assertEqual(row["duration_kind"], "unknown")
        self.assertIn("future report", row["duration_unknown_reason"])
        del case["tasks"][1]["representations"][0]["unknown_bytes"]
        with self.assertRaisesRegex(ModelError, "every symbolic atom"):
            solve_case(case)

    def test_publication_cannot_run_ahead_of_its_triggered_judgment(self):
        case = pca_case()
        case["tasks"][4]["depends_on"] = []
        case["obligations"][0]["tasks"] = ["A", "delivery"]
        case["delivery_tasks"] = ["A", "delivery"]
        with self.assertRaisesRegex(ModelError, "publication must follow"):
            solve_case(case)
        # Already inherited independent propagation is not gated by unrelated A.
        case = pca_case()
        case["nodes"].append({"id": "other", "kind": "accepted-object"})
        case["roots"].append("other")
        case["tasks"].append(task("other-publish", 1, kind="publish"))
        case["obligations"].append({"id": "other", "node": "other", "mode": "inherit", "tasks": ["other-publish"],
                                    "baseline": deepcopy(STATE), "current": deepcopy(STATE), "evidence": deepcopy(REFS)})
        case["delivery_tasks"].append("other-publish")
        plan = solve_case(case)["frontier"][0]
        row = next(r for r in plan["schedule"] if r["task"] == "other-publish")
        self.assertEqual(row["start"]["seconds"], 0)

    def test_propagate_cannot_hide_model_work_in_its_prerequisites(self):
        case = simple_case()
        case["contract"] = {"mode": "current-pca", "chains": []}
        case["obligations"][0]["mode"] = "propagate"
        with self.assertRaisesRegex(ModelError, "active model work lacks a triggered judgment"):
            solve_case(case)

    def test_downstream_propagate_publication_still_waits_for_scope_adjudication(self):
        case = pca_case()
        case["obligations"][0]["tasks"] = ["A"]
        case["tasks"][4]["depends_on"] = [dep("assemble")]
        case["delivery_tasks"] = ["A", "delivery"]
        case["nodes"].append({"id": "commit-node", "kind": "projection"})
        case["edges"] = [{"from": "changed", "to": "commit-node", "kind": "projection", "evidence": deepcopy(REFS)}]
        case["obligations"].append({"id": "projection", "node": "commit-node", "mode": "propagate",
                                    "tasks": ["delivery"], "evidence": deepcopy(REFS)})
        with self.assertRaisesRegex(ModelError, "publication must follow"):
            solve_case(case)
        case["tasks"][4]["depends_on"].append(dep("A"))
        plan = solve_case(case)["frontier"][0]
        publish = next(row for row in plan["schedule"] if row["task"] == "publish")
        self.assertEqual(publish["start"]["seconds"], 15)


if __name__ == "__main__":
    unittest.main()
