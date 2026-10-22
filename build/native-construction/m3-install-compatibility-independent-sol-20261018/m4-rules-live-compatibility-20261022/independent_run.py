"""Read-only exact-byte/M0/gate verification; private result writes only."""
from __future__ import annotations

import ast
import difflib
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from scripts import novel_pipeline as pipeline
from scripts import m2_recovery_successor as successor_module

def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()

def write(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

observed = {}
raw_read = Path.read_bytes
text_read = Path.read_text

def observe(path, raw):
    try:
        relative = path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return
    observed[relative] = {"path": relative, "sha256": sha(raw), "bytes": len(raw)}

def tracked_bytes(path):
    raw = raw_read(path)
    observe(path, raw)
    return raw

def tracked_text(path, *args, **kwargs):
    text = text_read(path, *args, **kwargs)
    observe(path, raw_read(path))
    return text

protected = ["AGENTS.md", "scripts/novel_pipeline.py", "scripts/m2_recovery_successor.py",
             "tests/test_m2_recovery_successor.py", "data/editorial/gate.json",
             "data/editorial/patches.json", "data/editorial/m2-chinese-nomenclature-snapshot.json",
             "data/editorial/m3-english-naming-snapshot.json", "data/governance/task-receipts.tsv",
             "data/editorial/pilot-approval.json", "data/editorial/style-freeze.json", "仙逆.txt"]
before_protection = {path: sha(tracked_bytes(ROOT / path)) for path in protected}
assert before_protection["AGENTS.md"] == "4F7C7677616F395B6A268CCD30A958CD4582DE78BCD12061C70C69D91613CFB5"
assert before_protection["scripts/novel_pipeline.py"] == "4946CF6ECA18C65097FB166A4CC338B7FF5697F56C6074AC3F4AE304C88603A8"
assert before_protection["scripts/m2_recovery_successor.py"] == "F9762395BA90BC56BD2BDF2D9C37DD4BC692C7C828D2D2490DF931B2D562A7FD"
raw = tracked_bytes(ROOT / "scripts/m2_recovery_successor.py")
removed_lines = (
    b"            # Current authorized M5 route plus accepted rules-v2 operation 2;",
    b"            # the obsolete operation 1 is deliberately not installed.",
    b'            "4F7C7677616F395B6A268CCD30A958CD4582DE78BCD12061C70C69D91613CFB5",',
)
old = b"".join(line for line in raw.splitlines(keepends=True) if line.rstrip(b"\r\n") not in removed_lines)
assert len(raw.splitlines()) - len(old.splitlines()) == 3
assert sha(old) == "9FD1396A78CE179C7462ED61DB953AF452F804AFDB20C057550472F8B01D92AA"
old_module = types.ModuleType("verified_before_recovery_successor")
exec(compile(old.decode(), "verified-before-m2-recovery-successor.py", "exec"), old_module.__dict__)
old_ast, new_ast = ast.parse(old.decode()), ast.parse(raw.decode())
new_hash_nodes = [node for node in ast.walk(new_ast) if isinstance(node, ast.Set)
                  and any(isinstance(entry, ast.Constant) and entry.value == before_protection["AGENTS.md"] for entry in node.elts)]
assert len(new_hash_nodes) == 1
new_hash_nodes[0].elts = [entry for entry in new_hash_nodes[0].elts if entry.value != before_protection["AGENTS.md"]]
assert ast.dump(old_ast, include_attributes=False) == ast.dump(new_ast, include_attributes=False)

prior_agents = subprocess.run(["git", "show", "5331bf188c111c2c5f731dbe54a7e522887b2ed8:AGENTS.md"],
                              cwd=ROOT, capture_output=True, check=True).stdout
assert sha(prior_agents) == "BA0C2ADEC5B97B7E117DE69FF13FD537B9F92A804ED4C5DFE3153928B8BDD930"
delta = json.loads(tracked_bytes(ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/rules-v2/rules-exact-deltas.json"))
operation = delta["operations"][1]
op_before, op_after = operation["before"].encode(), operation["after"].encode()
assert operation["path"] == "AGENTS.md" and prior_agents.count(op_before) == 1
rebuilt = prior_agents.replace(op_before, op_after, 1)
assert rebuilt == tracked_bytes(ROOT / "AGENTS.md")
assert delta["operations"][0]["before"].encode() not in rebuilt
assert delta["operations"][0]["after"].encode() not in rebuilt

spec = importlib.util.spec_from_file_location("existing_route_tests", ROOT / "tests/test_m2_recovery_successor.py")
test_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(test_module)
exec(compile((HERE / "regression-class.py").read_text(encoding="utf-8"), "regression-class.py", "exec"), test_module.__dict__)
suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(getattr(test_module, name))
                           for name in ("AuthorizedM4RouteTests", "AuthorizedCulturalRulesTests", "AuthorizedM5CulturalRulesTests"))
stream = io.StringIO()
with mock.patch.object(Path, "read_bytes", tracked_bytes), mock.patch.object(Path, "read_text", tracked_text):
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
print(stream.getvalue())
assert result.wasSuccessful()

recovery = json.loads(tracked_bytes(pipeline.M2_RECOVERY_ROUTE_SUCCESSOR_PATH))
m0_ids = recovery["m0_authority"]["receipt_ids"]
receipts = pipeline._pipeline_governance.validate_selected_task_receipts(m0_ids, workspace_root=ROOT,
             byte_reader=lambda relative: tracked_bytes(ROOT / relative))
assert receipts["valid"], receipts["errors"]

with mock.patch.object(Path, "read_bytes", tracked_bytes), mock.patch.object(Path, "read_text", tracked_text):
    # One real in-memory source audit, not build/guard or literary rereading.
    audit = successor_module._legacy_rebuild_audit(pipeline)
    with mock.patch.object(successor_module, "_legacy_live_target_matches", old_module._legacy_live_target_matches):
        try:
            successor_module.m0_external_route_compatibility(pipeline, audit, receipts)
        except pipeline.PipelineError as exc:
            old_error = str(exc)
        else:
            raise AssertionError("verified old matcher unexpectedly accepted current op2 bytes")
    assert old_error == "legacy asset live target differs from the exact reviewed successor: AGENTS.md"
    current_m0 = successor_module.m0_external_route_compatibility(pipeline, audit, receipts)
    assert current_m0["valid"] and current_m0["new_literary_acceptance"] is False
    gate = pipeline.load_json(pipeline.GATE_PATH)
    decisions = pipeline.validate_editorial_decisions(gate)
    # These are the actual selected M0 outputs, not fabricated validity flags.
    # The gate consumer needs no other literary scope; don't read 3,620 outputs.
    with mock.patch.object(pipeline, "validate_task_receipts", return_value=receipts), \
         mock.patch.object(successor_module, "_legacy_rebuild_audit", return_value=audit):
        with mock.patch.object(successor_module, "_legacy_live_target_matches", old_module._legacy_live_target_matches):
            old_locks = pipeline.validate_gate_artifact_locks(gate, decisions)
        new_locks = pipeline.validate_gate_artifact_locks(gate, decisions)
    assert old_locks["states"]["local_source_structure_policy_accepted"] == "drifted"
    assert new_locks["states"]["local_source_structure_policy_accepted"] == "verified"

after_protection = {path: sha(raw_read(ROOT / path)) for path in protected}
assert before_protection == after_protection, "Protected formal bytes drifted during bounded run"
for relative in ("scripts/pipeline_governance.py", "data/governance/schema.md", "docs/editorial/codex-governance.md",
                 "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/rules-v2/rules-producer.md",
                 "build/native-construction/m4-bilingual-counter-20261018/cultural-transfer-correction/rules-v2/rules-counter-review.md",
                 "build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/rules-v2/rules-adjudication.md",
                 "build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/rules-v2/rules-adjudication-output-locks.json",
                 "data/editorial/pilots/attempts/M4-cultural-20261022/style-adjudication.md"):
    tracked_bytes(ROOT / relative)
write("results.json", {"responsibility": "/root/m3_install_compatibility_independent_sol", "unittest_methods": result.testsRun,
    "failures": len(result.failures), "errors": len(result.errors), "log": stream.getvalue(),
    "old_code_sha256": sha(old), "new_code_sha256": sha(raw), "ast_delta": "one added exact hash constant only",
    "agents_exact_identity": {"git_ref": "5331bf188c111c2c5f731dbe54a7e522887b2ed8:AGENTS.md", "before_sha256": sha(prior_agents),
                              "after_sha256": sha(rebuilt), "applied_operations": [2], "operation1_applied": False},
    "old_direct_m0_error": old_error, "current_direct_m0": current_m0,
    "m0_receipt_byte_coverage": receipts["validated_output_receipt_ids"],
    "gate_decisions_unmodified": decisions, "old_gate_states": old_locks["states"], "new_gate_states": new_locks["states"],
    "receipt_validation_scope": "all registry structure, only three actual M0 outputs; same real report supplied to gate dependency",
    "source_audit": "one actual existing _legacy_rebuild_audit, cached unchanged for gate; no build or QA",
    "protected_formal_bytes": after_protection,
    "not_run": ["nomenclature QA", "guard", "assembler", "full English permission evaluation", "new acceptance"]})
write("input-locks.json", {"scope": "Observed direct Path reads and explicit runtime/authority inputs; original finite M0 proof refs reused, no tree copy",
    "git_witness": {"path": "AGENTS.md", "revision": "5331bf188c111c2c5f731dbe54a7e522887b2ed8", "sha256": sha(prior_agents), "bytes": len(prior_agents)},
    "files": [observed[path] for path in sorted(observed)]})
test_source = (ROOT / "tests/test_m2_recovery_successor.py").read_text(encoding="utf-8")
new_class = (HERE / "regression-class.py").read_text(encoding="utf-8")
marker = 'if __name__ == "__main__":\n'
assert test_source.count(marker) == 1
new_tests = test_source.replace(marker, new_class + "\n\n" + marker)
patch = "".join(difflib.unified_diff(test_source.splitlines(keepends=True), new_tests.splitlines(keepends=True),
          fromfile="a/tests/test_m2_recovery_successor.py", tofile="b/tests/test_m2_recovery_successor.py"))
(HERE / "regression-tests.patch").write_text(patch, encoding="utf-8", newline="\n")
print(json.dumps({"methods": result.testsRun, "errors": len(result.errors), "old_m0": old_error,
                  "new_m0_valid": current_m0["valid"], "old_gate": old_locks["states"], "new_gate": new_locks["states"]}))
