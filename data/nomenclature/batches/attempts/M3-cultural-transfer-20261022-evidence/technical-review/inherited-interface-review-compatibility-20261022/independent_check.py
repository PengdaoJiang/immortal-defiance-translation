"""Read-only bounded candidate review, author reproduction plus own cases."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import ast
import copy
import csv
import difflib
import hashlib
import importlib.util
import io
import json
import sys
import unittest

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = next(q for q in OUT.parents if (q / "AGENTS.md").is_file())
sys.path.insert(0, str(ROOT / "scripts"))
import novel_pipeline as p
D = ROOT / "build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/inherited-interface-review-compatibility-20261022"
INSTALL = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/final-combination-20261022/install-ready"
inputs = {}

def lock(q, expected=None):
    q = Path(q)
    h = hashlib.sha256()
    with q.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    record = {"path": q.resolve().relative_to(ROOT).as_posix(), "sha256": h.hexdigest().upper(), "bytes": q.stat().st_size}
    if expected is not None:
        assert record["sha256"] == expected, record
    inputs[record["path"]] = record
    return record

def read(q):
    lock(q)
    return json.loads(Path(q).read_text(encoding="utf-8-sig"))

def rows(q):
    lock(q)
    with Path(q).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def save(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

lock(D / "review.md", "467B7618E5A2443C99D37360FEE2125D4049C9FE09249A09B1E7E4CFACBCC47A")
lock(D / "candidate.patch", "2B75043609ED45C5778F0C223B68C8AB253166E6EB0805710EA0A33421406C58")
lock(D / "output-locks.json", "D17B112E855E09279349369886A3A9229CB25A931A681C52B71D3703F6E154F9")
for f in read(D / "output-locks.json")["files"]:
    lock(ROOT / f["path"], f["sha256"])
production = lock(ROOT / "scripts/novel_pipeline.py", "B10E9EC58FB69001788E4318DD661B70FA661CC805F8BB24D5DC8E4EDB1255B1")
assert lock(D / "novel_pipeline.before.py")["sha256"] == production["sha256"]
lock(D / "novel_pipeline.candidate.py", "7C55DA17FDAD49FC439CAFBA6B1ADCDA51932E7A3F45975D12085552AAC2CC28")
before = (D / "novel_pipeline.before.py").read_text(encoding="utf-8-sig")
after = (D / "novel_pipeline.candidate.py").read_text(encoding="utf-8-sig")
assert "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
    fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py")) == (D / "candidate.patch").read_text(encoding="utf-8")
compile(after, str(D / "novel_pipeline.candidate.py"), "exec")

def extract(source):
    tree = ast.parse(source)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "validate_m3_n2n4_batch_artifacts")
    i = next(i for i, n in enumerate(fn.body) if isinstance(n, ast.For) and isinstance(n.iter, ast.Name) and n.iter.id == "inherited_interface_ids")
    return tree, fn, i, compile(ast.Module(body=[copy.deepcopy(fn.body[i])], type_ignores=[]), "exact-inherited-interface-tail", "exec")

tb, fb, ib, old_tail = extract(before)
ta, fa, ia, new_tail = extract(after)
fa.body[ia] = copy.deepcopy(fb.body[ib])
assert ast.dump(tb, include_attributes=False) == ast.dump(ta, include_attributes=False)

# Import does NOT run the author's __main__, which would rewrite frozen files.
spec = importlib.util.spec_from_file_location("frozen_author_test_module", D / "check_inherited_review.py")
author = importlib.util.module_from_spec(spec)
spec.loader.exec_module(author)
log = io.StringIO()
suite = unittest.defaultTestLoader.loadTestsFromTestCase(author.InheritedReviewTests)
rep = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
(OUT / "author-test-reproduction.log").write_text(log.getvalue(), encoding="utf-8")
assert rep.wasSuccessful() and rep.testsRun == 21, log.getvalue()
data = author.InheritedReviewTests.data
for f in author.INPUTS.values():
    lock(ROOT / f["path"], f["sha256"])

def run(code, environment):
    env = {"_m2_locked_reference": p._m2_locked_reference, "load_json": p.load_json, "PipelineError": p.PipelineError,
           **copy.deepcopy(environment), "errors": []}
    exec(code, env, env)
    return sorted(env["errors"])

# Independent enumeration from actual standard eligibility, not replay-report counts.
sources = {r["source_id"]: r for r in rows(INSTALL / "data/research/sources.tsv")}
precedents = rows(INSTALL / "data/nomenclature/english-precedents.tsv")
enumerated = []
old_errors = []
new_errors = []
for pkg in data["packages"]:
    pr = pkg["chain"][0]
    ids = set()
    for r in pkg["producer"]["item_records"]:
        iid = r["item_id"]
        n4, n2 = r.get("n4_system_review"), r.get("n2_correspondence")
        carrier = n4.get("promotion_representation") if isinstance(n4, dict) else None
        kinds = []
        if isinstance(carrier, dict) and carrier.get("producer_task_id") != pr["task_id"]:
            kinds.append("N4")
        if isinstance(n2, dict) and n2.get("disposition") == "proper-name-pinyin-route" and not str(n2.get("justification") or "").strip():
            eligible = [x for x in precedents if x["item_id"] == iid and x["status"] == "verified"
                        and x["evidence_type"] == "analytical-equivalent" and x["source_id"] in n2.get("source_ids", [])
                        and p._is_chinese_orthographic_reference(sources.get(x["source_id"]))]
            if eligible:
                kinds.append("N2")
        for kind in kinds:
            enumerated.append((pr["scope_id"], iid, kind))
            ids.add(iid)
    env = dict(pkg["environment"], inherited_interface_ids=ids)
    old_errors.extend(run(old_tail, env))
    new_errors.extend(run(new_tail, env))
assert set(enumerated) == {(r["batch_id"], r["item_id"], r["kind"]) for r in data["interfaces"]}
assert len(enumerated) == 372 and len(old_errors) == 99 and not new_errors

cases = []
def case(name, env, required):
    got = run(new_tail, env)
    accepted = not got
    cases.append({"name": name, "required": required, "accepted": accepted,
                  "satisfied": accepted == (required == "accept"), "errors": got})

unchanged = next(x for x in data["packages"] if x["chain"][0]["scope_id"].endswith("-0079"))
changed = next(x for x in data["packages"] if x["chain"][0]["scope_id"].endswith("-MATERIALS"))
def env_for(pkg, iid):
    e = copy.deepcopy(pkg["environment"])
    e["inherited_interface_ids"] = {iid}
    return e

U = "NOM-000053"
C = "NOM-000469"
case("real unchanged package explanation", env_for(unchanged, U), "accept")
case("real current consumption explanation", env_for(changed, C), "accept")
e = env_for(unchanged, U)
e["review_records"][U][1]["reason"] = "Existing explicit signed reason remains a valid format."
e["producer"].pop("current_cultural_transfer_scope")
e["review"].pop("review_scope")
case("legacy explicit reason needs no new package format", e, "accept")
for value in (None, "", " ", False, []):
    e = env_for(unchanged, U)
    e["review"]["review_scope"]["inherited_review"] = value
    case("inheritance label without real package reason " + repr(value), e, "reject")
for field, value in (("recommendation", "unresolved"), ("review_basis", "current-successor-consumption-reviewed"),
                     ("item_subject_sha256", "0" * 64), ("current_P_pointer", "/item_records/9999")):
    e = env_for(unchanged, U)
    e["review_records"][U][1][field] = value
    case("unchanged rejects " + field, e, "reject")
for mode in ("no-inherited-member", "P-only-change", "both-change", "duplicate-list", "wrong-list-type"):
    e = env_for(unchanged, U)
    ps = e["producer"]["current_cultural_transfer_scope"]
    cs = e["review"]["review_scope"]
    if mode == "no-inherited-member": ps["inherited_other_item_ids"].remove(U)
    elif mode == "P-only-change": ps["literary_item_ids"].append(U)
    elif mode == "both-change":
        ps["literary_item_ids"].append(U)
        cs["current_literary_successor_items"].append(U)
    elif mode == "duplicate-list": ps["inherited_other_item_ids"].append(U)
    else: ps["inherited_other_item_ids"] = U
    case(mode, e, "reject")
for field, value in (("producer_item_pointer", "/item_records/9999"), ("effective_families", []),
                     ("effective_families", ["unregistered-family"]), ("review_basis", "unchanged-effective-chain-inherited")):
    e = env_for(changed, C)
    e["review_records"][C][1][field] = value
    case("current rejects " + field + repr(value), e, "reject")
for field in ("readable_review", "actual_reading_scope"):
    e = env_for(changed, C)
    e["review"][field]["sha256"] = "0" * 64
    case("current rejects incorrect " + field + " hash", e, "reject")
for field, value in (("reason", ""), ("disposition", "unresolved"), ("selected_rendering_id", "REND-999999"),
                     ("item_subject_sha256", "0" * 64), ("current_C_pointer", "/item_reviews/9999")):
    e = env_for(unchanged, U)
    e["adjudication_records"][U][1][field] = value
    case("A still rejects " + field, e, "reject")

# Tiny genuinely hash-resolved fixtures isolate the newly added evidence reader.
# These are not substituted for a real current C in any acceptance validator.
real_scope = read(ROOT / changed["review"]["actual_reading_scope"]["path"])
pkg_scope = next(x for x in real_scope["confirmed_package_scope"] if x["batch_id"] == changed["chain"][0]["scope_id"])
fixture0 = {"task_id": real_scope["task_id"], "confirmed_package_scope": [copy.deepcopy(pkg_scope)]}
for mode in ("valid", "same-set-reversed", "duplicate", "missing-item", "wrong-C", "wrong-P", "wrong-type"):
    fixture = copy.deepcopy(fixture0)
    row = fixture["confirmed_package_scope"][0]
    if mode == "same-set-reversed": row["literary_item_ids"].reverse()
    elif mode == "duplicate": row["literary_item_ids"].append(C)
    elif mode == "missing-item": row["literary_item_ids"].remove(C)
    elif mode == "wrong-C": fixture["task_id"] = "/root/not-the-actual-C"
    elif mode == "wrong-P": row["producer"]["sha256"] = "0" * 64
    elif mode == "wrong-type": row["literary_item_ids"] = C
    file = OUT / ("reading-scope-fixture-" + mode + ".json")
    file.write_text(json.dumps(fixture, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    identity = lock(file)
    e = env_for(changed, C)
    e["review"]["actual_reading_scope"] = identity
    case("hash-resolved scope " + mode, e, "accept" if mode in ("valid", "same-set-reversed") else "reject")
e = env_for(changed, C)
e["producer"]["current_cultural_transfer_scope"]["literary_item_ids"].reverse()
e["review"]["review_scope"]["current_literary_successor_items"].reverse()
case("same P/C change sets reordered against real reading-scope", e, "accept")

# Distinguish preserved old code from the actual execution-code successor.
old_code = ROOT / "build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/source-tier-compatibility-20261022/novel_pipeline.py"
lock(old_code, "A1B9CDA33925A2D355154077A97B12AC9397BE6619C80F8179F3BBCBA459BCA4")
older = ast.parse(old_code.read_text(encoding="utf-8-sig"))
current = ast.parse(before)
changed_defs = []
of = {n.name: ast.dump(n, include_attributes=False) for n in older.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
cf = {n.name: ast.dump(n, include_attributes=False) for n in current.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
changed_defs = sorted(n for n in of.keys() | cf.keys() if of.get(n) != cf.get(n))
assert changed_defs == ["validate_task_receipts"]
ilocks = read(INSTALL / "input-locks.json")
old_decl = next(f for f in ilocks["files"] if f["path"] == "scripts/novel_pipeline.py")
assert old_decl["sha256"] == lock(old_code)["sha256"] != production["sha256"]
for f in read(INSTALL / "output-locks.json")["files"]:
    lock(ROOT / f["path"], f["sha256"])
lock(ROOT / "AGENTS.md")
lock(ROOT / "scripts/pipeline_governance.py")
for f in list(inputs.values()):
    lock(ROOT / f["path"], f["sha256"])
result = {"candidate_sha256": inputs[(D / "novel_pipeline.candidate.py").relative_to(ROOT).as_posix()]["sha256"],
    "candidate_compiles": True, "only_existing_tail_AST_changed": True, "patch_equals_normalised_exact_diff": True,
    "author_tests_reproduced": rep.testsRun, "author_reproduction_success": rep.wasSuccessful(),
    "independently_enumerated_interfaces": len(enumerated), "interface_kinds": dict(Counter(x[2] for x in enumerated)),
    "old_tail_errors": len(old_errors), "new_tail_errors": new_errors,
    "independent_cases": cases, "independent_contract_failures": [c for c in cases if not c["satisfied"]],
    "old_direct_code_dependency": old_decl, "actual_production_code": production,
    "A1_to_B10_changed_function_definitions": changed_defs,
    "limits": ["No full validator, M2 guard/proof, assembly, full-library QA or literary adjudication.",
               "No copying complete source files, no author __main__, no formal edits, Git or M5/status reads.",
               "The failed order properties concern representation compatibility; actual locked same-order inputs pass."],
    "completed_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
save("results.json", result)
save("input-locks.json", {"files": sorted(inputs.values(), key=lambda f: f["path"])})
print(json.dumps({"author_tests": rep.testsRun, "actual_interfaces": len(enumerated), "old_errors": len(old_errors),
                  "new_errors": new_errors, "independent_cases": len(cases),
                  "contract_failures": [c["name"] for c in cases if not c["satisfied"]]}, ensure_ascii=False, indent=2))
