"""Incremental check of actual 4946 landing only; reuse frozen case logic."""
from pathlib import Path
from datetime import datetime, timezone
import ast
import copy
import difflib
import hashlib
import json
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
PRIOR = OUT.parent
ROOT = next(q for q in OUT.parents if (q / "AGENTS.md").is_file())
sys.path.insert(0, str(ROOT / "scripts"))
import novel_pipeline as p
AUTHOR = ROOT / "build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/inherited-interface-review-compatibility-20261022"
INSTALL = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/final-combination-20261022/install-ready"
inputs = {}

def lock(q, expected=None):
    q = Path(q)
    raw = q.read_bytes()
    info = {"path": q.resolve().relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    if expected is not None:
        assert info["sha256"] == expected, info
    inputs[info["path"]] = info
    return info

def read(q):
    lock(q)
    return json.loads(Path(q).read_text(encoding="utf-8-sig"))

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

actual = lock(ROOT / "scripts/novel_pipeline.py", "4946CF6ECA18C65097FB166A4CC338B7FF5697F56C6074AC3F4AE304C88603A8")
lock(PRIOR / "output-locks.json", "AEF405D2434015A88D7C2D965885F9A0BFAF1CB1897296EB093A8489F7550338")
for f in read(PRIOR / "output-locks.json")["files"]:
    lock(ROOT / f["path"], f["sha256"])
lock(AUTHOR / "novel_pipeline.candidate.py", "7C55DA17FDAD49FC439CAFBA6B1ADCDA51932E7A3F45975D12085552AAC2CC28")
source = (ROOT / "scripts/novel_pipeline.py").read_text(encoding="utf-8-sig")
oldsource = (AUTHOR / "novel_pipeline.candidate.py").read_text(encoding="utf-8-sig")
current_tree, oldtree = ast.parse(source), ast.parse(oldsource)
compile(source, str(ROOT / "scripts/novel_pipeline.py"), "exec")

def scope_condition(tree):
    return next(n for n in ast.walk(tree) if isinstance(n, ast.If) and isinstance(n.test, ast.BoolOp)
                and ast.unparse(n.test).startswith("reading_scope.get('task_id') == review_receipt.get('task_id')"))

oldcondition = scope_condition(oldtree)
currentcondition = scope_condition(current_tree)
expected = ast.parse('''all(
    isinstance(ids, list)
    and all(isinstance(member, str) and member for member in ids)
    and len(ids) == len(set(ids))
    and set(ids) == set(expected)
    for ids, expected in (
        (matched[0].get("literary_item_ids"), scoped_ids[1]),
        (matched[0].get("route_only_item_ids"), scoped_ids[2]),
    )
)''', mode="eval").body
assert ast.dump(currentcondition.test.values[-1]) == ast.dump(expected)
assert [ast.dump(x) for x in currentcondition.test.values[:-1]] == [ast.dump(x) for x in oldcondition.test.values[:-2]]
modified = copy.deepcopy(current_tree)
scope_condition(modified).test = copy.deepcopy(oldcondition.test)
assert ast.dump(modified, include_attributes=False) == ast.dump(oldtree, include_attributes=False)
fn = next(n for n in current_tree.body if isinstance(n, ast.FunctionDef) and n.name == "validate_m3_n2n4_batch_artifacts")
tail = next(n for n in fn.body if isinstance(n, ast.For) and isinstance(n.iter, ast.Name) and n.iter.id == "inherited_interface_ids")
new_tail = compile(ast.Module(body=[copy.deepcopy(tail)], type_ignores=[]), "actual-4946-interface-tail", "exec")

# Reuse exact real packages, not the author's complete prepare/372 replay.
lock(INSTALL / "accepted-package-bindings.json", "34CF5A113C2FD9EA9C4CDA37278CD3FB7ED9C19F1D45926C988AEFC83E01E385")
bindings = read(INSTALL / "accepted-package-bindings.json")["packages"]
def package(suffix, iid):
    binding = next(x for x in bindings if x["batch_id"].endswith(suffix))
    pr, cr, ar = binding["chain"]
    docs = []
    for r in (pr, cr, ar):
        lock(ROOT / r["output_path"], r["output_sha256"])
        docs.append(read(ROOT / r["output_path"]))
    producer, review, adjudication = docs
    record = next(r for r in producer["item_records"] if r["item_id"] == iid)
    return {"chain": (pr, cr, ar), "producer": producer, "review": review,
        "environment": {"inherited_interface_ids": {iid}, "producer": producer, "review": review,
            "producer_receipt": pr, "review_receipt": cr, "dossier_path": pr["output_path"],
            "review_records": {r["item_id"]: (i, r) for i, r in enumerate(review["item_reviews"])},
            "adjudication_records": {r["item_id"]: (i, r) for i, r in enumerate(adjudication["item_adjudications"])},
            "item_subjects": {iid: record["item_subject_sha256"]},
            "renderings_by_item": {iid: record["exact_current_projection"]["rendering_candidates"]}}}

unchanged = package("-0079", "NOM-000053")
changed = package("-MATERIALS", "NOM-000469")
cases = []
# Execute only frozen test utility functions and original small case statements.
# No old module import, author test class, prepare, fixture writes or whole replay.
prior_tree = ast.parse((PRIOR / "independent_check.py").read_text(encoding="utf-8"))
utilities = [n for n in prior_tree.body if isinstance(n, ast.FunctionDef) and n.name in {"run", "case", "env_for"}]
exec(compile(ast.Module(body=utilities, type_ignores=[]), "frozen-case-utilities", "exec"), globals())
start = next(i for i, n in enumerate(prior_tree.body) if isinstance(n, ast.Assign)
             and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "U")
end = next(i for i, n in enumerate(prior_tree.body) if isinstance(n, ast.Assign)
           and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "real_scope")
exec(compile(ast.Module(body=prior_tree.body[start:end], type_ignores=[]), "frozen-small-cases", "exec"), globals())

for mode in ("valid", "same-set-reversed", "duplicate", "missing-item", "wrong-C", "wrong-P", "wrong-type"):
    identity = lock(PRIOR / ("reading-scope-fixture-" + mode + ".json"))
    e = env_for(changed, C)
    e["review"]["actual_reading_scope"] = identity
    case("hash-resolved scope " + mode, e, "accept" if mode in ("valid", "same-set-reversed") else "reject")
e = env_for(changed, C)
e["producer"]["current_cultural_transfer_scope"]["literary_item_ids"].reverse()
e["review"]["review_scope"]["current_literary_successor_items"].reverse()
case("same P/C change sets reordered against real reading-scope", e, "accept")
prior_cases = read(PRIOR / "results.json")["independent_cases"]
assert [c["name"] for c in cases] == [c["name"] for c in prior_cases] and len(cases) == 36

# Extra shape cases exercise both new collection checks through real hash resolution.
fixture0 = read(PRIOR / "reading-scope-fixture-valid.json")
for field in ("literary_item_ids", "route_only_item_ids"):
    for index, value in enumerate((None, {}, True, "NOM-000469", ["NOM-000469", {}], ["NOM-000469", "NOM-000469"])):
        fixture = copy.deepcopy(fixture0)
        fixture["confirmed_package_scope"][0][field] = value
        file = OUT / ("shape-" + field + "-" + str(index) + ".json")
        file.write_text(json.dumps(fixture, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        e = env_for(changed, C)
        e["review"]["actual_reading_scope"] = lock(file)
        case("new shape rejection " + field + " " + str(index), e, "reject")

failures = [c for c in cases if not c["satisfied"]]
for f in list(inputs.values()):
    lock(ROOT / f["path"], f["sha256"])
result = {"actual_script": actual, "compiles": True,
    "only_two_scope_comparisons_changed_against_7C55": True,
    "new_comparison_AST_exactly_matches_reviewed_recommendation": True,
    "original_cases_reused": 36, "additional_bad_shape_cases": 12, "cases": cases, "failures": failures,
    "prior_two_order_findings_resolved": all(c["satisfied"] for c in cases if c["name"] in
        {"hash-resolved scope same-set-reversed", "same P/C change sets reordered against real reading-scope"}),
    "author_21_or_actual_372_or_54_chains_rerun": False,
    "guard_assemble_full_QA_or_Git_run": False, "formal_writes_by_this_task": 0,
    "old_locks_rewritten": False, "completed_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
save("results.json", result)
save("input-locks.json", {"files": sorted(inputs.values(), key=lambda f: f["path"])})
print(json.dumps({"cases": len(cases), "failures": failures,
                  "order_findings_resolved": result["prior_two_order_findings_resolved"],
                  "actual_SHA": actual["sha256"], "completed_at": result["completed_at"]}, ensure_ascii=False, indent=2))
