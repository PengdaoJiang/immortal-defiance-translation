"""Run unchanged 88 regressions plus the actual-addition mapping contracts."""
import json
import importlib
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

REPOSITORY = Path(r".")
CANDIDATE = Path(__file__).resolve().parents[1]
PIPELINE_SOURCE = CANDIDATE / "scripts" / "novel_pipeline.py"
sys.path.insert(0, str(REPOSITORY))
sys.path.insert(0, str(REPOSITORY / "tests"))
sys.path.insert(0, str(CANDIDATE / "tests"))

import scripts

locks = json.loads((CANDIDATE.parent / 'baseline-locks.json').read_text(encoding='utf-8'))
import hashlib
for relative, digest in locks.items():
    assert hashlib.sha256((REPOSITORY / relative).read_bytes()).hexdigest().upper() == digest, relative

candidate_module = types.ModuleType("scripts.novel_pipeline")
candidate_module.__file__ = str(REPOSITORY / "scripts" / "novel_pipeline.py")
sys.modules["scripts.novel_pipeline"] = candidate_module
exec(compile(PIPELINE_SOURCE.read_text(encoding="utf-8"), str(PIPELINE_SOURCE), "exec"), candidate_module.__dict__)
scripts.novel_pipeline = candidate_module

# Existing tests stay byte-for-byte unchanged. Redirect only their scratch area;
# repository paths used for read-only compatibility evidence retain their meaning.
SCRATCH = CANDIDATE.parent / "tmp"
SCRATCH.mkdir(exist_ok=True)
original_mkdir = Path.mkdir
def fixture_mkdir(path, *args, **kwargs):
    if path == REPOSITORY / "build/test-m2-external-route":
        return None
    return original_mkdir(path, *args, **kwargs)
with mock.patch.object(Path, "mkdir", fixture_mkdir):
    fixtures = importlib.import_module("test_m2_external_route")
fixtures.TEST_AREA = SCRATCH

modules = (
    "test_m2_external_route",
    "test_m2_bounded_review",
    "test_m2_external_foundation",
    "test_m2_tp_anchor_compatibility",
    "test_m2_inherited_chain",
    "test_m2_inherited_counter",
    "test_m2_new_id_inheritance",
)
loader = unittest.defaultTestLoader
suite = unittest.TestSuite(loader.loadTestsFromModule(importlib.import_module(name)) for name in modules)
print(f"candidate_sha256={candidate_module.sha256_bytes(PIPELINE_SOURCE.read_bytes())}")
result = unittest.TextTestRunner(verbosity=2).run(suite)
print(f"candidate={PIPELINE_SOURCE}")
print(f"existing_targeted_tests={29 + 12 + 7 + 9}")
print(f"new_inheritance_tests={loader.loadTestsFromModule(importlib.import_module('test_m2_inherited_chain')).countTestCases()}")
print(f"independent_counter_tests={loader.loadTestsFromModule(importlib.import_module('test_m2_inherited_counter')).countTestCases()}")
print(f"new_id_tests={loader.loadTestsFromModule(importlib.import_module('test_m2_new_id_inheritance')).countTestCases()}")
raise SystemExit(0 if result.wasSuccessful() else 1)
