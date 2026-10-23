"""Independent rerun of only the three previously demonstrated gaps."""
from pathlib import Path
import ast
import copy
import hashlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-unaffected-m4-inheritance-fix-20261023"
sys.path[:0] = [str(AUTHOR), str(ROOT)]
spec = importlib.util.spec_from_file_location("frozen_three_fix_tests", AUTHOR / "tests.py")
fixed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixed)
p = fixed.p
# Only temporary/log destinations change; the frozen functions/source do not.
fixed.HERE = HERE
fixed.namespace["HERE"] = HERE
tempfile.tempdir = str(HERE)


def suites():
    spec = importlib.util.spec_from_file_location("existing_successor", ROOT / "tests/test_m3_successor.py")
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    original.p = p
    import scripts.editorial_delta as editorial
    tree = ast.parse((ROOT / "tests/test_m3_reference_inputs.py").read_text(encoding="utf-8"))
    nodes = [next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "logical_paths"),
             next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "BindingTests")]
    ns = {"p": p, "Path": Path, "copy": copy, "unittest": unittest, "tempfile": tempfile,
          "mock": mock, "editorial": editorial, "EditorialDeltaError": editorial.EditorialDeltaError,
          "digest": p.sha256_bytes, "HERE": HERE}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "existing-binding-fixtures", "exec"), ns)
    return unittest.TestSuite([
        unittest.defaultTestLoader.loadTestsFromModule(original),
        unittest.defaultTestLoader.loadTestsFromTestCase(ns["BindingTests"]),
        unittest.defaultTestLoader.loadTestsFromTestCase(fixed.author.BoundedInheritanceTests),
        unittest.defaultTestLoader.loadTestsFromTestCase(fixed.namespace["IndependentBoundaries"]),
        unittest.defaultTestLoader.loadTestsFromTestCase(fixed.ThreeFixTests),
    ])


if __name__ == "__main__":
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suites())
    (HERE / "73-tests.log").write_text(stream.getvalue(), encoding="utf-8")
    old_functions = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(fixed.frozen).body
                     if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    new_functions = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(fixed.source).body
                     if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    differences = sorted(k for k in old_functions if old_functions[k] != new_functions[k])
    assert old_functions.keys() == new_functions.keys()
    assert differences == ["_m3_unaffected_m4_inputs", "assemble_m3_naming_system"]
    summary = {"tests_run": result.testsRun, "successful": result.wasSuccessful(),
               "failures": [(str(t), details) for t, details in result.failures],
               "errors": [(str(t), details) for t, details in result.errors],
               "candidate_LF_sha256": hashlib.sha256(fixed.source.encode()).hexdigest().upper(),
               "only_two_existing_functions_changed_from_old_candidate": differences,
               "scope": "Offline fixtures, original three helper counterexamples, exact callback closure and rollback; no real assembly or new-chain acceptance"}
    (HERE / "test-results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    raise SystemExit(0 if result.wasSuccessful() else 1)
