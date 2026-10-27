"""Run the locked 57-test M2 regression set and candidate inheritance tests."""
import importlib
import sys
import types
import unittest
from pathlib import Path

REPOSITORY = Path(r".")
CANDIDATE = Path(__file__).resolve().parents[1]
PIPELINE_SOURCE = CANDIDATE / "scripts" / "novel_pipeline.py"
sys.path.insert(0, str(REPOSITORY))
sys.path.insert(0, str(REPOSITORY / "tests"))
sys.path.insert(0, str(CANDIDATE / "tests"))

import scripts

candidate_module = types.ModuleType("scripts.novel_pipeline")
candidate_module.__file__ = str(REPOSITORY / "scripts" / "novel_pipeline.py")
sys.modules["scripts.novel_pipeline"] = candidate_module
exec(compile(PIPELINE_SOURCE.read_text(encoding="utf-8"), str(PIPELINE_SOURCE), "exec"), candidate_module.__dict__)
scripts.novel_pipeline = candidate_module

modules = (
    "test_m2_external_route",
    "test_m2_bounded_review",
    "test_m2_external_foundation",
    "test_m2_tp_anchor_compatibility",
    "test_m2_inherited_chain",
)
loader = unittest.defaultTestLoader
suite = unittest.TestSuite(loader.loadTestsFromModule(importlib.import_module(name)) for name in modules)
result = unittest.TextTestRunner(verbosity=1).run(suite)
print(f"candidate={PIPELINE_SOURCE}")
print(f"existing_targeted_tests={29 + 12 + 7 + 9}")
print(f"new_inheritance_tests={loader.loadTestsFromModule(importlib.import_module('test_m2_inherited_chain')).countTestCases()}")
raise SystemExit(0 if result.wasSuccessful() else 1)
