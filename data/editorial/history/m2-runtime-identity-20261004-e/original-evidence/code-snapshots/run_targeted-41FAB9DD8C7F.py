"""Run the unchanged 104 contracts and runtime identity regression tests."""
import hashlib
import importlib
import json
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path('.')
CANDIDATE = Path(__file__).resolve().parents[1]
JOB = CANDIDATE.parent
SOURCE = CANDIDATE/'scripts/novel_pipeline.py'
sys.path[:0] = [str(CANDIDATE/'tests'), str(ROOT/'tests'), str(ROOT)]
import scripts

for relative, digest in json.loads((JOB/'baseline-locks.json').read_text()).items():
    assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest().upper() == digest, relative
module = types.ModuleType('scripts.novel_pipeline')
module.__file__ = str(ROOT/'scripts/novel_pipeline.py')
sys.modules['scripts.novel_pipeline'] = module
exec(compile(SOURCE.read_text(encoding='utf-8'), str(SOURCE), 'exec'), module.__dict__)
scripts.novel_pipeline = module

scratch = JOB/'tmp'
scratch.mkdir(exist_ok=True)
original_mkdir = Path.mkdir
def fixture_mkdir(path, *args, **kwargs):
    if path == ROOT/'build/test-m2-external-route':
        return None
    return original_mkdir(path, *args, **kwargs)
with mock.patch.object(Path, 'mkdir', fixture_mkdir):
    fixtures = importlib.import_module('test_m2_external_route')
fixtures.TEST_AREA = scratch

names = ['external_route','bounded_review','external_foundation','tp_anchor_compatibility',
         'inherited_chain','inherited_counter','new_id_inheritance','runtime_identity']
suite = unittest.TestSuite()
for name in names:
    tests = unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_m2_'+name))
    print(name, tests.countTestCases(), flush=True)
    suite.addTests(tests)
print('candidate_sha256='+hashlib.sha256(SOURCE.read_bytes()).hexdigest().upper(), flush=True)
result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(0 if result.wasSuccessful() else 1)
