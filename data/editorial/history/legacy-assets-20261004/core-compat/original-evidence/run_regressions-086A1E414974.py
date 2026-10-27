"""Read-only repository tests; redirect every generated fixture into this job."""
import importlib.util
import io
import json
import sys
import types
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tests'))
from scripts import novel_pipeline as p

spec = importlib.util.spec_from_file_location('reviewed_successor', HERE / 'm2_recovery_successor.py')
successor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(successor)
fixture_name = 'test_m2_external_route'
fixture_source = ROOT / 'tests' / (fixture_name + '.py')
module = types.ModuleType(fixture_name)
module.__file__ = str(fixture_source)
sys.modules[fixture_name] = module
source = fixture_source.read_text(encoding='utf-8')
old = "TEST_AREA = Path(__file__).resolve().parents[1] / 'build/test-m2-external-route'"
assert source.count(old) == 1
source = source.replace(old, 'TEST_AREA = Path(' + repr(str(HERE / 'regression-fixtures')) + ')')
exec(compile(source, str(fixture_source), 'exec'), module.__dict__)
module.successor = successor

names = sys.argv[1:] or ['test_m2_external_foundation', 'test_m2_bounded_review']
stream = io.StringIO()
suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
output = stream.getvalue()
print(output)
(HERE.parent / 'test-results' / ('regression-' + '-'.join(names) + '.txt')).write_text(output, encoding='utf-8')
sys.exit(not result.wasSuccessful())
