"""Bounded, evidence-declared revision planning research; never an acceptance API.

No filesystem or model calls occur here. Adapters must verify referenced bytes and
that each representation contains its declared complete atoms. Hashes are identity
declarations, not proof of literary truth. Only finite, small task graphs are solved.
"""
from __future__ import annotations

from itertools import product
from math import factorial, isfinite, prod
from fractions import Fraction
from collections import Counter
import re


class ModelError(ValueError):
    pass


def _require(condition, message):
    if not condition:
        raise ModelError(message)


def _ids(rows, label):
    _require(isinstance(rows, list), f"{label} must be a list")
    result = {}
    for row in rows:
        _require(isinstance(row, dict) and isinstance(row.get("id"), str)
                 and row["id"] and row["id"] not in result, f"invalid/duplicate {label} ID")
        result[row["id"]] = row
    return result


def _names(value, known, label):
    _require(isinstance(value, list) and all(isinstance(v, str) for v in value)
             and len(value) == len(set(value)) and set(value) <= set(known),
             f"invalid/missing {label}")
    return set(value)


def _hash(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Fa-f0-9]{64}", value) is not None


def _evidence(row, label):
    refs = row.get("evidence")
    _require(isinstance(refs, list) and refs and all(
        isinstance(r, dict) and isinstance(r.get("path"), str) and r["path"]
        and _hash(r.get("sha256")) for r in refs), f"{label} needs exact evidence references")


def _state(value):
    _require(isinstance(value, dict) and set(value) == {"content", "conditions", "responsibility"}
             and all(_hash(v) for v in value.values()), "state needs content/conditions/responsibility SHA256s")
    return {k: v.upper() for k, v in value.items()}


def _number(value, label):
    _require(type(value) in (int, float) and isfinite(value) and value >= 0,
             f"{label} must be finite and nonnegative")
    return Fraction(str(value))


def _ancestors(name, dependencies):
    result, pending = set(), list(dependencies[name])
    while pending:
        current = pending.pop()
        if current not in result:
            result.add(current)
            pending.extend(dependencies[current])
    return result


def _dag(dependencies):
    done = set()
    while len(done) < len(dependencies):
        ready = {name for name, parents in dependencies.items() if name not in done and parents <= done}
        _require(ready, "execution dependency cycle")
        done.update(ready)


def _closure(nodes, roots, edges):
    # Certainty only increases: absent -> maybe -> definite; impact cycles terminate.
    certainty = {name: 2 for name in roots}
    unknown, stopped = set(), set()
    changed = True
    while changed:
        changed = False
        for index, edge in enumerate(edges):
            source = certainty.get(edge["from"], 0)
            if not source or edge["kind"] == "history":
                continue
            if "stop" in edge and _state(edge["stop"]["before"]) == _state(edge["stop"]["after"]):
                stopped.add(index)
                continue
            level = source
            if edge["kind"] == "unknown":
                unknown.add(index)
                level = 1
            if level > certainty.get(edge["to"], 0):
                certainty[edge["to"]] = level
                changed = True
    return {"definite": sorted(n for n, v in certainty.items() if v == 2),
            "maybe": sorted(n for n, v in certainty.items() if v == 1),
            "unknown_edges": [edges[i] for i in sorted(unknown)],
            "stopped_edges": sorted(stopped)}


def _maximum(expressions):
    result = {}
    for expression in expressions:
        for variables, constant in expression.items():
            result[variables] = max(constant, result.get(variables, constant))
    return result or {frozenset(): Fraction(0)}


def _plus(expression, seconds, unknown):
    return {variables | ({unknown} if unknown else set()): constant + seconds
            for variables, constant in expression.items()}


def _expression_json(expression, deadline=None):
    terms = [{"known_seconds": float(value), "unknown_tasks": sorted(variables),
              **({"remaining_budget_seconds": float(deadline - value)} if deadline is not None else {})}
             for variables, value in sorted(expression.items(), key=lambda row: (sorted(row[0]), row[1]))]
    unknown = any(expression)
    return {"seconds": None if unknown else float(max(expression.values())),
            "lower_bound_seconds": float(max(expression.values())),
            "max_of_paths": terms}


def _dominates_expression(left, right):
    # Sufficient universal dominance for nonnegative unknown durations. We retain
    # incomparable symbolic plans; a lower bound alone never proves dominance.
    return all(any(a <= b and x <= y for b, y in right.items()) for a, x in left.items())


def _signature(plan):
    def sig(expression):
        return tuple(sorted((tuple(sorted(k)), str(v)) for k, v in expression.items()))
    return (sig(plan["decision"]), sig(plan["delivery"]), plan["bytes"], plan["all_bytes"],
            tuple(sorted(plan["byte_variables"].items())), tuple(sorted(plan["all_byte_variables"].items())),
            plan["duration_kind"])


def _dominates(left, right):
    # Do not let a hypothetical duration remove a measured or unknown alternative.
    return (left["duration_kind"] == right["duration_kind"] and left["bytes"] <= right["bytes"]
            and left["all_bytes"] <= right["all_bytes"]
            and all(v <= right["byte_variables"].get(k, 0) for k, v in left["byte_variables"].items())
            and all(v <= right["all_byte_variables"].get(k, 0) for k, v in left["all_byte_variables"].items())
            and _dominates_expression(left["decision"], right["decision"])
            and _dominates_expression(left["delivery"], right["delivery"]))


def solve_case(case: dict) -> dict:
    """Return an exact bounded schedule frontier, or explicitly conditional/partial results.

    Each obligation activates its tasks and all their prerequisites. Explicit
    propagate dispositions cover mechanical objects, not literary conclusions.
    An inherit
    obligation requires equal accepted/requested content, conditions and authority
    identities; it may activate mechanical transport. A judge obligation requires
    a complete current P/C/A chain, unless a research hypothesis is explicitly set.
    Each task chooses ONE full representation; readers are billed separately.
    A symbolic prior-report has sha256=None, symbolic=True and produced_by. Its
    recipients list it in representation.unknown_bytes; bytes counts only known
    material. Such a representation has no observed duration. No missing output
    is synthesized, and model/all-task byte objectives remain symbolic.

    Exactness argument: every feasible nonpreemptive schedule induces a topological
    task order and an assignment to identical model slots. We enumerate both. For
    each induced resource order, the earliest precedence/resource schedule cannot
    worsen any completion-time objective. Thus complete enumeration contains an
    optimum for fixed durations. Unknown durations remain max-plus variables; no
    numeric optimum or future latency guarantee is claimed for them.
    """
    _require(isinstance(case, dict) and case.get("schema_version") == 1, "unsupported case schema")
    nodes = _ids(case.get("nodes"), "nodes")
    _require(all(isinstance(n.get("kind"), str) and n["kind"] for n in nodes.values()), "nodes need kinds")
    roots = _names(case.get("roots"), nodes, "root nodes")
    _require(roots, "case needs a root change")
    edges = case.get("edges")
    _require(isinstance(edges, list), "edges must be a list")
    for edge in edges:
        _require(isinstance(edge, dict) and edge.get("from") in nodes and edge.get("to") in nodes
                 and edge.get("kind") in {"semantic", "projection", "history", "unknown"}, "invalid impact edge")
        _evidence(edge, "impact edge")
        if "stop" in edge:
            _require(edge["kind"] not in {"history", "unknown"} and isinstance(edge["stop"], dict)
                     and set(edge["stop"]) == {"before", "after"}, "invalid propagation stop")
            _state(edge["stop"]["before"])
            _state(edge["stop"]["after"])
    impact = _closure(nodes, roots, edges)
    affected = set(impact["definite"] + impact["maybe"])
    tasks = _ids(case.get("tasks"), "tasks")
    atoms = _ids(case.get("atoms", []), "atoms")
    symbolic = set()
    for atom in atoms.values():
        _require(atom.get("kind") in {"source", "candidate", "condition", "prior-report", "other"}
                 and (_hash(atom.get("sha256")) or atom.get("symbolic") is True
                      and atom.get("sha256") is None and atom.get("kind") == "prior-report"
                      and "produced_by" in atom), "atom needs an exact SHA256 or an explicitly symbolic future report")
        if atom.get("symbolic"):
            _require(atom.get("sha256") is None, "symbolic atom cannot invent a hash")
            symbolic.add(atom["id"])
        if "produced_by" in atom:
            _require(atom["kind"] == "prior-report" and atom["produced_by"] in tasks,
                     "report atom has an unknown producer")
    dependencies, options, required = {}, {}, {}
    for name, task in tasks.items():
        _require(task.get("kind") in {"model", "mechanical", "publish", "consumer"}, "invalid task kind")
        parents = task.get("depends_on", [])
        _require(isinstance(parents, list), "task dependencies must be a list")
        dependencies[name] = set()
        for dep in parents:
            _require(isinstance(dep, dict) and dep.get("task") in tasks and dep["task"] not in dependencies[name]
                     and dep.get("kind") in {"information", "contract", "implementation"}, "invalid/missing task dependency")
            _evidence(dep, "task dependency")
            dependencies[name].add(dep["task"])
        required[name] = _names(task.get("requires", []), atoms, "required information atom")
        reps = _ids(task.get("representations", []), "representations")
        if not reps:
            _require(task["kind"] != "model" and not required[name], "task needs a complete representation")
            reps = {"none": {"id": "none", "covers": [], "bytes": 0}}
        for rep in reps.values():
            covers = _names(rep.get("covers"), atoms, "representation atom")
            _require(required[name] <= covers, f"representation {name}/{rep['id']} omits a required atom/condition")
            _require(type(rep.get("bytes")) is int and rep["bytes"] >= 0, "representation bytes must be measured nonnegative integers")
            unknown_bytes = rep.get("unknown_bytes", [])
            _require(isinstance(unknown_bytes, list) and all(isinstance(a, str) for a in unknown_bytes)
                     and set(unknown_bytes) == covers & symbolic,
                     "representation must retain every symbolic atom's unknown bytes")
            if rep["id"] != "none" or task.get("representations"):
                _evidence(rep, "representation")
            if "tokens" in rep and rep["tokens"] is not None:
                _require(type(rep["tokens"]) is int and rep["tokens"] >= 0, "invalid measured token count")
        options[name] = list(reps.values())
        duration = task.get("duration")
        _require(isinstance(duration, dict) and duration.get("kind") in {"observed", "scenario", "unknown"}, "task needs a duration classification")
        if duration["kind"] == "unknown":
            _require("seconds" not in duration, "unknown duration cannot be assigned zero or another numeric value")
        else:
            _number(duration.get("seconds"), "duration")
            _evidence(duration, "duration")
            if task.get("representations"):
                _require(duration.get("representation_id") in reps, "duration must bind its measured/scenario representation")
    _dag(dependencies)
    for name in tasks:
        ancestors = _ancestors(name, dependencies)
        transmitted = required[name] | set().union(*(set(r["covers"]) for r in options[name]))
        for atom in transmitted:
            producer = atoms[atom].get("produced_by")
            _require(producer is None or producer in ancestors, "transmitted report is not an execution prerequisite")
    contract = case.get("contract", {})
    mode = contract.get("mode")
    _require(mode in {"current-pca", "research-hypothesis"}, "explicit responsibility contract required")
    if mode == "research-hypothesis":
        _require(isinstance(contract.get("reason"), str) and contract["reason"].strip(), "research topology needs an explicit hypothesis")
    else:
        _require(all(isinstance(t.get("identity"), str) and t["identity"] for t in tasks.values()
                     if t["kind"] == "model"), "unidentified model task requires research-hypothesis")
    model_names = [n for n in tasks if tasks[n]["kind"] == "model"]
    for index, name in enumerate(model_names):
        for other in model_names[index + 1:]:
            if tasks[name].get("identity") and tasks[name].get("identity") == tasks[other].get("identity"):
                _require(name in _ancestors(other, dependencies) or other in _ancestors(name, dependencies),
                         "same identity tasks require explicit execution order")
    chains = contract.get("chains", [])
    _require(isinstance(chains, list), "contract chains must be a list")
    for chain in chains:
        _require(isinstance(chain, dict) and set(chain) == {"producer", "counter", "adjudicator"}, "invalid P/C/A chain")
        names = [chain[k] for k in ("producer", "counter", "adjudicator")]
        _require(all(isinstance(n, str) for n in names) and len(set(names)) == 3
                 and set(names) <= tasks.keys(), "chain needs three distinct tasks")
        identities = [tasks[n].get("identity") for n in names]
        _require(all(isinstance(i, str) and i for i in identities) and len(set(identities)) == 3,
                 "chain needs three distinct declared real identities")
        for name, role in zip(names, ("P", "C", "A")):
            _require(tasks[name]["kind"] == "model" and tasks[name].get("role") == role, "chain role mismatch")
        for recipient, sources in ((names[1], names[:1]), (names[2], names[:2])):
            for source in sources:
                _require(source in _ancestors(recipient, dependencies)
                         and any(atoms[a].get("produced_by") == source for a in required[recipient]),
                         "C/A must receive each complete actual upstream report")
    obligations = _ids(case.get("obligations"), "obligations")
    active, triggered, unresolved, judged, inherited, propagated = set(), [], [], [], [], []
    obligation_branches = {}
    for name, obligation in obligations.items():
        _require(obligation.get("node") in nodes and obligation.get("mode") in {"inherit", "judge", "unresolved", "propagate"}, "invalid literary obligation")
        _evidence(obligation, "obligation")
        entry = _names(obligation.get("tasks", []), tasks, "obligation task")
        if obligation["node"] not in affected:
            continue
        triggered.append(name)
        branch = set(entry)
        for task in entry:
            branch.update(_ancestors(task, dependencies))
        active.update(branch)
        obligation_branches[name] = branch
        if obligation["mode"] == "inherit":
            _require(_state(obligation.get("baseline")) == _state(obligation.get("current")),
                     "changed content/conditions/responsibility cannot inherit")
            inherited.append(name)
        elif obligation["mode"] == "judge":
            _require(entry and any(tasks[t]["kind"] == "model" for t in branch), "judge obligation needs effective model tasks")
            if mode == "current-pca":
                _require(any(set(chain.values()) <= branch for chain in chains), "triggered judgment lacks a complete P/C/A chain")
            judged.append(name)
        elif obligation["mode"] == "propagate":
            _require(all(tasks[t]["kind"] != "model" for t in entry), "propagate cannot directly activate a literary model judgment")
            propagated.append(name)
        else:
            unresolved.append(name)
    # Affected nodes without a declared disposition remain visible, not harmless.
    uncovered = sorted(affected - {obligations[n]["node"] for n in triggered})
    blocked = bool(impact["unknown_edges"] or unresolved or uncovered)
    decision = _names(case.get("decision_tasks", []), tasks, "decision endpoint") & active
    delivery = _names(case.get("delivery_tasks", []), tasks, "delivery endpoint") & active
    _require(not judged or decision, "new judgment needs an active decision endpoint")
    _require(not active or delivery, "active plan needs a delivery endpoint")
    decided = set(decision)
    for end in decision:
        decided.update(_ancestors(end, dependencies))
    if mode == "current-pca":
        covered_models = set()
        propagation = {}
        for index, edge in enumerate(edges):
            if edge["kind"] != "history" and index not in impact["stopped_edges"]:
                propagation.setdefault(edge["from"], set()).add(edge["to"])
        for name in judged:
            branch = obligation_branches[name]
            applicable = [c for c in chains if set(c.values()) <= branch and c["adjudicator"] in decided]
            _require(applicable, "decision endpoints omit a triggered adjudication")
            for chain in applicable:
                covered_models.update(_ancestors(chain["adjudicator"], dependencies) | {chain["adjudicator"]})
            # Execution arrays alone cannot sever the responsibility relation:
            # follow this judgment's actual impact scope to downstream handlers.
            reached, pending = set(), [obligations[name]["node"]]
            while pending:
                node = pending.pop()
                if node not in reached:
                    reached.add(node)
                    pending.extend(propagation.get(node, ()))
            publications = {t for n in triggered if obligations[n]["node"] in reached
                            for t in obligation_branches[n] if tasks[t]["kind"] == "publish"}
            for publish in publications:
                _require(all(chain["adjudicator"] in _ancestors(publish, dependencies) for chain in applicable),
                         "publication must follow an applicable branch adjudication; parallel preparation is mechanical")
        _require({n for n in active if tasks[n]["kind"] == "model"} <= covered_models,
                 "active model work lacks a triggered judgment chain; propagate is not literary authorization")
    if active:
        delivered = set(delivery)
        for end in delivery:
            delivered.update(_ancestors(end, dependencies))
        _require(active <= delivered, "delivery endpoints omit active work")
    resources = case.get("resources", {})
    requested_slots = resources.get("model_slots")
    _require(type(requested_slots) is int and requested_slots > 0 and resources.get("publish_slots") == 1,
             "research needs positive identical model slots and one publication resource")
    slots = min(requested_slots, sum(tasks[n]["kind"] == "model" for n in active))
    limits = {"max_tasks": 8, "max_plans": 20000, "max_search_states": 200000, "max_representation_combinations": 256}
    supplied = case.get("limits", {})
    _require(isinstance(supplied, dict) and set(supplied) <= limits.keys(), "unknown search limit")
    limits.update(supplied)
    _require(all(type(v) is int and v > 0 for v in limits.values()) and limits["max_tasks"] <= 10,
             "invalid finite enumeration limit")
    _require(len(active) <= limits["max_tasks"], "active task graph exceeds explicit exact-search bound")
    targets = case.get("targets", {"decision_seconds": 30, "delivery_seconds": 60})
    _require(isinstance(targets, dict) and set(targets) == {"decision_seconds", "delivery_seconds"},
             "targets need decision_seconds and delivery_seconds")
    deadlines = {name: _number(targets[name + "_seconds"], "deadline") for name in ("decision", "delivery")}
    names = sorted(active)
    combo_count = prod(len(options[n]) for n in names)
    stats = {"states": 0, "plans_examined": 0, "representation_combinations_examined": 0, "complete": True,
             "requested_model_slots": requested_slots, "effective_model_slots": slots,
             "loose_schedule_bound": factorial(len(names)) * slots ** sum(tasks[n]["kind"] == "model" for n in names) * combo_count}
    frontier, signatures = [], set()

    def search(representations, finish, schedule, resource_finish, order, duration_kind):
        if stats["states"] >= limits["max_search_states"] or stats["plans_examined"] >= limits["max_plans"]:
            stats["complete"] = False
            return
        stats["states"] += 1
        if len(finish) == len(names):
            stats["plans_examined"] += 1
            plan = {"decision": _maximum(finish[n] for n in decision),
                    "delivery": _maximum(finish[n] for n in delivery), "schedule": schedule,
                    "representations": {n: representations[n]["id"] for n in names}, "order": order,
                    "bytes": sum(representations[n]["bytes"] for n in names if tasks[n]["kind"] == "model"),
                    "all_bytes": sum(representations[n]["bytes"] for n in names),
                    "byte_variables": dict(Counter(a for n in names if tasks[n]["kind"] == "model"
                                                   for a in representations[n].get("unknown_bytes", []))),
                    "all_byte_variables": dict(Counter(a for n in names for a in representations[n].get("unknown_bytes", []))),
                    "duration_kind": duration_kind}
            signature = _signature(plan)
            if signature in signatures:
                return
            signatures.add(signature)
            if any(_dominates(old, plan) for old in frontier):
                return
            frontier[:] = [old for old in frontier if not _dominates(plan, old)]
            frontier.append(plan)
            return
        for name in names:
            if name in finish or not dependencies[name] <= finish.keys():
                continue
            task, rep = tasks[name], representations[name]
            duration = task["duration"]
            kind = duration["kind"]
            mismatch = bool(task.get("representations")) and duration.get("representation_id") != rep["id"]
            symbolic_input = bool(rep.get("unknown_bytes"))
            if kind == "unknown" or mismatch or symbolic_input:
                # Different inputs have different unobserved duration variables.
                # Equal byte counts never imply equal inference time either.
                seconds, unknown, kind = Fraction(0), name + "@" + rep["id"], "unknown"
            else:
                seconds, unknown = _number(duration["seconds"], "duration"), None
            resulting_kind = "unknown" if "unknown" in (kind, duration_kind) else (
                "scenario" if "scenario" in (kind, duration_kind) else "observed")
            choices = [f"model:{i}" for i in range(slots)] if task["kind"] == "model" else (
                ["publish"] if task["kind"] == "publish" else [None])
            seen_availability = set()
            for resource in choices:
                if task["kind"] == "model":
                    availability = tuple(sorted((tuple(sorted(k)), str(v)) for k, v in
                        resource_finish.get(resource, {frozenset(): Fraction(0)}).items()))
                    # Slot names have no semantics. Equal availability permits
                    # one representative, including only one unused slot.
                    if availability in seen_availability:
                        continue
                    seen_availability.add(availability)
                start = _maximum([*(finish[p] for p in dependencies[name]),
                                  resource_finish.get(resource, {frozenset(): Fraction(0)})])
                end = _plus(start, seconds, unknown)
                row = {"task": name, "resource": resource, "start": _expression_json(start),
                       "finish": _expression_json(end), "duration_kind": kind,
                       "duration_unknown_reason": ("future report content and input size are not observed" if symbolic_input else
                                                   "representation has no matching duration observation/scenario" if mismatch
                                                   else "duration unobserved") if unknown else None}
                next_resources = {**resource_finish, **({resource: end} if resource is not None else {})}
                search(representations, {**finish, name: end}, [*schedule, row], next_resources,
                       [*order, name], resulting_kind)
                if not stats["complete"]:
                    return

    for combination in product(*(options[n] for n in names)):
        if stats["representation_combinations_examined"] >= limits["max_representation_combinations"]:
            stats["complete"] = False
            break
        stats["representation_combinations_examined"] += 1
        search(dict(zip(names, combination)), {}, [], {}, [], "observed")
        if not stats["complete"]:
            break
    plans = []
    for plan in frontier:
        metrics = {key: _expression_json(plan[key], deadlines[key]) for key in deadlines}
        decision_defined = bool(decision) or bool(inherited) and not (judged or unresolved or uncovered)
        metrics["decision"]["completion_defined"] = decision_defined
        metrics["delivery"]["completion_defined"] = bool(delivery) or not active and not blocked
        if not decision_defined:
            metrics["decision"]["seconds"] = None
        if not metrics["delivery"]["completion_defined"]:
            metrics["delivery"]["seconds"] = None
        exceeds = any(max(plan[key].values()) > deadlines[key] for key in deadlines)
        status = ("blocked-scope" if blocked else "infeasible-fixed-envelope" if exceeds else
                  "conditional-unknown" if plan["duration_kind"] == "unknown" else
                  "scenario-feasible" if plan["duration_kind"] == "scenario" else "observed-envelope-feasible")
        plans.append({**{k: v for k, v in plan.items() if k not in {"decision", "delivery", "bytes", "all_bytes", "byte_variables", "all_byte_variables"}},
                      **metrics, "model_input_bytes": None if plan["byte_variables"] else plan["bytes"],
                      "model_input_known_bytes": plan["bytes"], "model_input_unknown_bytes": plan["byte_variables"],
                      "all_task_input_bytes": None if plan["all_byte_variables"] else plan["all_bytes"],
                      "all_task_input_known_bytes": plan["all_bytes"], "all_task_input_unknown_bytes": plan["all_byte_variables"],
                      "target_status": status,
                      "model_inputs": [{"task": n, "identity": tasks[n].get("identity"),
                                        "representation": plan["representations"][n],
                                        "bytes": next(None if r.get("unknown_bytes") else r["bytes"] for r in options[n] if r["id"] == plan["representations"][n]),
                                        "known_bytes": next(r["bytes"] for r in options[n] if r["id"] == plan["representations"][n]),
                                        "unknown_bytes": next(r.get("unknown_bytes", []) for r in options[n] if r["id"] == plan["representations"][n]),
                                        "measured_tokens": next(None if r.get("unknown_bytes") else r.get("tokens") for r in options[n] if r["id"] == plan["representations"][n])}
                                       for n in names if tasks[n]["kind"] == "model"]})
    return {"schema_version": 1, "case_id": case.get("case_id", case.get("id")), "impact": impact,
            "obligations": {"triggered": triggered, "inherited": inherited, "judged": judged,
                            "unresolved": unresolved, "propagated": propagated, "uncovered_nodes": uncovered},
            "declared_scope_complete": not blocked,
            "active_tasks": names, "inactive_tasks": sorted(set(tasks) - active), "search": stats,
            "frontier": plans, "frontier_kind": ("partial-search" if not stats["complete"] else
                "conservative-symbolic" if any(p["duration_kind"] == "unknown" for p in plans) else "exact-fixed-duration"),
            "contract_mode": mode, "formal_acceptance": False, "publication": False,
            "end_to_end_slo_proven": False,
            "limits": ["Evidence bytes and complete atom representations must be independently verified by the adapter.",
                       "Only declared reachable dependencies are modeled; unknown edges and uncovered nodes block scope closure.",
                       "Observed envelopes are historical fixed instances, not predictions or latency guarantees.",
                       "Unknown task times remain variables; lower bounds are not completed schedules.",
                       "Research topology does not replace the formal responsibility contract."]}
