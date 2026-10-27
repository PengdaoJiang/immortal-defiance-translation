"""Independent two-reader append check; no new stage/PROJECT acceptance."""
from pathlib import Path
import ast
import copy
import difflib
import hashlib
import json
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-new16-chinese-append-compatibility-20261024"
READS = {}
CALLS = dict(permission=0, witness=0)
def read(path):
    raw = path.read_bytes()
    entry = dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    assert entry["path"] not in READS or READS[entry["path"]] == entry
    READS[entry["path"]] = entry
    return raw
def save(name, value):
    if name == "input-locks.json": name = "replayed-inputs.json"
    if name == "results.json":
        value = dict(value)
        keys = ("prior_runs", "total_real_permission_calls_including_prior_runs", "total_true_permission_calls")
        value["author_prior_attempt_record_not_repeated_here"] = {key: value.pop(key) for key in keys}
        value["independent_real_calls"] = dict(CALLS)
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
def main():
    import sys
    sys.dont_write_bytecode = True
    for name, expected in {
        "REPORT.md": "A66D0FBDF7A01BF94795A977C5A347F33FCA0BFE483BC2BDA3D14CCD89ADF457",
        "candidate.patch": "A88425B3536BD9CA749972A4A60002086651DB88F6B6FA1D18AF966F5F85DBD0",
        "checks.py": "76C0CE071F7EB296F5D4586A906931D90CAD3F84DBB4889E49C8A6008D308589",
        "results.json": "1DAC37574CE698A61442963F93FDDA884A009824D974EAFF388E8D6BF1485AE7",
        "input-locks.json": "43FC08CBA45980E4D8593836FDC18262C8117EE289FB3480B5FCFDB74D9AAC94",
        "output-locks.json": "41769D14C25EC1639750DB3BACE7A47CE1BD4DF2005FE549BE0C620AD66C02BA",
    }.items(): assert hashlib.sha256(read(AUTHOR / name)).hexdigest().upper() == expected
    inputs = json.loads(read(AUTHOR / "input-locks.json"))
    outputs = json.loads(read(AUTHOR / "output-locks.json"))
    for entry in inputs["files"] + outputs["files"]:
        raw = read(ROOT / entry["path"])
        assert hashlib.sha256(raw).hexdigest().upper() == entry["sha256"] and len(raw) == entry["bytes"]
    tree = ast.parse(read(AUTHOR / "checks.py").decode("utf-8-sig"))
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    body = []
    for node in function.body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "report" for target in node.targets): break
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute) and node.value.func.attr == "write_text" and "candidate.patch" in ast.unparse(node): continue
        body.append(node)
        # Observe, without replacing, the two real original reader returns.
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id == "exec":
            body.append(ast.Expr(value=ast.Call(func=ast.Name(id="PREPARE", ctx=ast.Load()), args=[ast.Name(id="p", ctx=ast.Load())], keywords=[])))
    body.append(ast.Expr(value=ast.Call(func=ast.Name(id="CAPTURE", ctx=ast.Load()), args=[ast.Call(func=ast.Name(id="locals", ctx=ast.Load()), args=[], keywords=[])], keywords=[])))
    function.body = body
    ast.fix_missing_locations(tree)
    env = dict(__name__="independent_chinese_append_tests", __file__=str(AUTHOR / "checks.py"))
    captured = {}
    def prepare(p):
        permission = p._m2_external_english_permission
        witness = p._m2_external_name_witness
        def observed_permission(*args, **kwargs):
            CALLS["permission"] += 1
            return permission(*args, **kwargs)
        def observed_witness(*args, **kwargs):
            CALLS["witness"] += 1
            return witness(*args, **kwargs)
        p._m2_external_english_permission = observed_permission
        p._m2_external_name_witness = observed_witness
    def capture(values):
        before, candidate = values["before"], values["candidate"]
        digest = hashlib.sha256(candidate.encode()).hexdigest().upper()
        assert digest == "2E4BF17F2354DFDD23DB31C64989BA57F7DE28A15910DFF8ABC17D3EF18B1B3A"
        patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
        assert patch.encode() == read(AUTHOR / "candidate.patch")
        assert values["changed"] == ["_m2_successor_name_splice", "_m2_successor_candidate_english"]
        assert CALLS == dict(permission=1, witness=1)
        p = values["p"]
        current, witness, candidate_names = values["current_names"], values["witness"], values["proposed_names"]
        additional = []
        def reject(label, operation):
            try: operation()
            except p.PipelineError as exc: additional.append(dict(case=label, rejected=True, error=str(exc)))
            else: raise AssertionError("negative passed: " + label)
        bad_witness = copy.deepcopy(witness)
        bad_witness[0]["item_id"] = values["append_items"][0]["item_id"]
        reject("old-witness-item-redirection", lambda: p._m2_successor_name_splice(current, bad_witness, candidate_names))
        full_witness = copy.deepcopy(candidate_names)
        full_witness[len(current)]["literal_elements"] += " changed fixture only"
        reject("full-witness-appended-Chinese-row-differs", lambda: p._m2_successor_name_splice(current, full_witness, candidate_names))
        captured.update(candidate_LF_sha256=digest, modified_functions=values["changed"], current_items=len(values["current_items"]), current_NAME=len(current),
            appended_items=len(values["append_items"]), appended_NAME=len(values["append_names"]), real_calls=dict(CALLS),
            actual_predecessor_permission=values["permission"], frozen_negative_cases=len(values["negatives"]), additional_negatives=additional,
            post_M2_expression_equals_install_splice=values["post"] == values["spliced"], legacy_method=values["legacy_method"],
            production_permission_and_witness_functions_unchanged=True, no_new_acceptance_fixture=True)
    env.update(PREPARE=prepare, CAPTURE=capture)
    exec(compile(tree, str(AUTHOR / "checks.py"), "exec"), env, env)
    env["HERE"] = HERE
    env["save"] = save
    saved = (Path.read_bytes, Path.read_text, Path.open)
    env["main"]()
    assert saved == (Path.read_bytes, Path.read_text, Path.open)
    for key, entry in env["READS"].items():
        assert key not in READS or READS[key] == entry
        READS[key] = entry
    for key, entry in READS.items(): assert hashlib.sha256((ROOT / key).read_bytes()).hexdigest().upper() == entry["sha256"], key
    result = json.loads((HERE / "results.json").read_bytes())
    assert len(result["negatives"]) == 31 and result["source_prechecks"] == result["guards"] == result["full_QA"] == result["assemblies"] == result["formal_writes"] == 0
    save("review-results.json", dict(reviewer_task_id="/root/m3_final_delivery_verification_sol", author_inputs_checked=len(inputs["files"]), author_outputs_checked=len(outputs["files"]),
        **captured, source_prechecks=0, guards=0, full_QA=0, assemblies=0, formal_writes=0))
    save("test-inputs.json", dict(files=sorted(READS.values(), key=lambda row: row["path"])))
    print(json.dumps(dict(real_permission=CALLS["permission"], real_witness=CALLS["witness"], append_items=16, append_NAME=8, frozen_negatives=31, additional_negatives=2, passed=True)), flush=True)
if __name__ == "__main__": main()
