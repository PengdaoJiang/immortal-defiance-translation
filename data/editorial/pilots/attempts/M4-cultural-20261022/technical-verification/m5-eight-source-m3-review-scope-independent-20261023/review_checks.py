"""Independent one-helper review: frozen tests and tiny layout boundaries."""
from pathlib import Path
import ast
import copy
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-m3-review-scope-repair-20261023"
READS = {}
def read(path):
    raw = path.read_bytes()
    entry = dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert entry["path"] not in READS or READS[entry["path"]] == entry
    READS[entry["path"]] = entry
    return raw
def save(name, value):
    if name == "input-locks.json": name = "replayed-inputs.json"
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
def main():
    import sys
    sys.dont_write_bytecode = True
    for name, expected in {
        "REPORT.md": "2BDBD682D04D19892DB0D1E26E73DC37B37E6F0078EC968C9F20DD61EB8DE4FB",
        "candidate.patch": "2A4318B6217844CCAA4AF9DD8226E4F993156B11FF9EE6938F6D416F10CD12AA",
        "input-locks.json": "FF15787329E083F81095B9C158B799463EA347AF36577CD42E2D9E303757274A",
        "output-locks.json": "1CD2CD56FED8F8FEFBC050F8966C8340D31D575EDE0D7AADEFBB92B4F440DDFA",
    }.items(): assert hashlib.sha256(read(AUTHOR / name)).hexdigest().upper() == expected
    inputs = json.loads(read(AUTHOR / "input-locks.json"))
    outputs = json.loads(read(AUTHOR / "output-locks.json"))
    for entry in inputs["files"] + outputs["files"]:
        raw = read(ROOT / entry["path"])
        assert hashlib.sha256(raw).hexdigest().upper() == entry["sha256"] and len(raw) == entry["bytes"]
    tree = ast.parse(read(AUTHOR / "checks.py").decode("utf-8-sig"))
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    # Preserve all frozen test statements. Remove only file-output generation
    # for the author report/locks and the duplicate patch; keep the patch value
    # for independent exact reconstruction below.
    body = []
    for node in function.body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "report" for target in node.targets):
            break
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute) and node.value.func.attr == "write_text" and "candidate.patch" in ast.unparse(node):
            continue
        body.append(node)
    body.append(ast.Expr(value=ast.Call(func=ast.Name(id="CAPTURE", ctx=ast.Load()), args=[ast.Call(func=ast.Name(id="locals", ctx=ast.Load()), args=[], keywords=[])], keywords=[])))
    function.body = body
    ast.fix_missing_locations(tree)
    env = dict(__name__="independent_review_scope_checks", __file__=str(AUTHOR / "checks.py"))
    captured = {}
    def capture(values):
        assert values["patch"].encode() == read(AUTHOR / "candidate.patch")
        digest = hashlib.sha256(values["candidate"].encode()).hexdigest().upper()
        assert digest == "AF38D537420024EEE805CD840B0C69154F49D269599412F8E74DEAB94183D18B"
        assert values["modified"] == ["_m3_package_inherited_review_reason"]
        P = values["P"]
        producer, review, _, context, _ = values["packages"][0]
        item = values["positives"][0]["item_id"]
        record = next(row for row in review["item_reviews"] if row["item_id"] == item)
        helper = P._m3_package_inherited_review_reason
        bad = copy.deepcopy(producer)
        bad["current_source_successor_scope"]["item_ids"] = [""]
        assert helper(bad, review, record, item, context) is None
        invalid_context = copy.deepcopy(context); invalid_context["package_predecessor"] = False
        assert helper(producer, review, record, item, invalid_context) is None
        # Layout unit only: old explicit [] still works without a source-scope
        # marker. This does not create or accept a newly signed P/C artifact.
        legacy_p = copy.deepcopy(producer); legacy_p.pop("current_source_successor_scope")
        legacy_c = copy.deepcopy(review); legacy_c["review_scope"]["current_route_only_items"] = []
        assert helper(legacy_p, legacy_c, record, item, context) == values["original_helper"](legacy_p, legacy_c, record, item, context) == review["review_scope"]["inherited_review"]
        captured.update(candidate_LF_sha256=digest, modified_functions=values["modified"], actual_positive_interfaces=len(values["positives"]),
            frozen_negative_cases=len(values["negatives"]), additional_empty_source_id_and_invalid_context_rejected=True,
            legacy_explicit_empty_without_source_scope_preserved=True, actual_reason_is_locked_C_text=True)
    env["CAPTURE"] = capture
    exec(compile(tree, str(AUTHOR / "checks.py"), "exec"), env, env)
    env["HERE"] = HERE
    env["save"] = save
    before_open = Path.open
    env["main"]()
    assert Path.open is before_open
    for key, entry in env["READS"].items():
        assert key not in READS or READS[key] == entry
        READS[key] = entry
    for key, entry in READS.items(): assert hashlib.sha256((ROOT / key).read_bytes()).hexdigest().upper() == entry["sha256"], key
    result = json.loads((HERE / "results.json").read_bytes())
    assert len(result["positives"]) == 8 and len(result["negatives"]) == 22
    assert result["source_prechecks"] == result["guards"] == result["full_QA"] == result["assemblies"] == result["formal_writes"] == 0
    save("review-results.json", dict(reviewer_task_id="/root/m3_final_delivery_verification_sol", author_inputs_checked=len(inputs["files"]), author_outputs_checked=len(outputs["files"]),
        **captured, source_prechecks=0, guards=0, whole_package_QA=0, formal_writes=0, no_literary_reason_generated=True))
    save("test-inputs.json", dict(files=sorted(READS.values(), key=lambda row: row["path"])))
    print(json.dumps(dict(actual_interfaces=8, frozen_negatives=22, additional_negatives=2, explicit_legacy_positive=True, no_source_guard_or_QA_calls=True, passed=True)), flush=True)
if __name__ == "__main__": main()
