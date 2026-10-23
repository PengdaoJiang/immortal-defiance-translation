"""Independent single-reader proposed-state compatibility check only."""
from pathlib import Path
import ast
import copy
import difflib
import hashlib
import json
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-new16-cofrozen-counter-input-repair-20261024"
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
        "REPORT.md": "086B363D8B9CF9F208DC6C23805F1E99D9BF1DD85610CA7AED4074D4BB595CD4",
        "candidate.patch": "1733FB485AB5288FE853AE04A6CE1193EACF34E6EF5F038CC3439DEEEA23DEF6",
        "results.json": "38D237E7C1FD2A4C27E94053E4009D8DB79DC80E5A38BC37379E0753D3D8259A",
        "input-locks.json": "C8A2F8E0566188C9DC0D6B25E3528DA6D1B5F688DE429D2C2AC860E68C8CA58E",
        "output-locks.json": "39A61734D3126F97CB0ABC3E32EECDF85041184284054D0B213E4CD4CA49173A",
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
        # Remove author artifact generation only, preserving all frozen tests.
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute) and node.value.func.attr == "write_text" and "candidate.patch" in ast.unparse(node): continue
        body.append(node)
    body.append(ast.Expr(value=ast.Call(func=ast.Name(id="CAPTURE", ctx=ast.Load()), args=[ast.Call(func=ast.Name(id="locals", ctx=ast.Load()), args=[], keywords=[])], keywords=[])))
    function.body = body
    ast.fix_missing_locations(tree)
    env = dict(__name__="independent_cofrozen_tests", __file__=str(AUTHOR / "checks.py"))
    captured = {}
    def capture(values):
        before, candidate = values["before"], values["candidate"]
        digest = hashlib.sha256(candidate.encode()).hexdigest().upper()
        assert digest == "25FEA2A4298F8403EEDA06467FC07A045AF787F8C162C08637A058C3C6FCCAFF"
        patch = "".join(difflib.unified_diff(before.splitlines(True), candidate.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
        assert patch.encode() == read(AUTHOR / "candidate.patch")
        assert values["changed"] == ["_validate_m2_external_inherited_chain"]
        p = values["p"]
        call = values["call"]
        cout_path = values["cout_path"]
        actual_read = Path.read_bytes
        output_reads = []
        def second_read_drift(path):
            raw = actual_read(path)
            if path.resolve() == cout_path.resolve():
                output_reads.append(True)
                if len(output_reads) > 1: return raw + b" "
            return raw
        # Initial A citation matches the real hash. A different second read
        # must fail the ordinary exact locked reference, not gain permission.
        with mock.patch.object(Path, "read_bytes", second_read_drift):
            _, errors = call(p._validate_m2_external_inherited_chain, values["first"])
        assert len(output_reads) >= 2
        assert any("counter-review output does not cite the producer output hash" in value for value in errors)
        legacy = values["legacy"]
        legacy_c = ROOT / legacy["inherited_chain"]["counter_review"]["artifact"]["path"]
        forbidden = {legacy_c.with_name(name).resolve() for name in ("input-locks.json", "output-locks.json")}
        companion_reads = []
        def no_companion_bytes(path):
            if path.resolve() in forbidden:
                companion_reads.append(str(path)); raise AssertionError("direct-full-hash path read a companion")
            return actual_read(path)
        with mock.patch.object(Path, "read_bytes", no_companion_bytes):
            _, legacy_errors = call(p._validate_m2_external_inherited_chain, legacy)
        assert not companion_reads
        assert legacy_errors == values["legacy_errors"]
        captured.update(candidate_LF_sha256=digest, modified_functions=values["changed"], actual_proposed_groups=len(values["actual"]),
            remaining_proposed_state_errors=sum(len(row["candidate_errors"]) for row in values["actual"]), frozen_negative_cases=len(values["negatives"]),
            second_read_output_drift_rejected=True, direct_full_hash_route_companion_byte_reads=companion_reads,
            direct_full_hash_unrelated_errors_retained=True)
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
    for key, entry in READS.items():
        if key == "data/governance/task-receipts.tsv": continue  # timestamped observation, not a future registry contract
        assert hashlib.sha256((ROOT / key).read_bytes()).hexdigest().upper() == entry["sha256"], key
    assert captured["actual_proposed_groups"] == 9 and captured["remaining_proposed_state_errors"] == 12 and captured["frozen_negative_cases"] == 17
    save("review-results.json", dict(reviewer_task_id="/root/m3_final_delivery_verification_sol", author_input_hashes_checked=len(inputs["files"]), author_output_hashes_checked=len(outputs["files"]),
        **captured, all_claims_and_NAME_proposed=True, no_accepted_fixture=True, source_prechecks=0, guards=0, full_QA=0, assemblies=0, formal_writes=0))
    save("test-inputs.json", dict(files=sorted(READS.values(), key=lambda row: row["path"])))
    print(json.dumps(dict(real_groups=9, remaining_proposed_errors=12, frozen_negatives=17, additional_second_read_drift_rejected=True, direct_route_byte_priority=True, passed=True)), flush=True)
if __name__ == "__main__": main()
