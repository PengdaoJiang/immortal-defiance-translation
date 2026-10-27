"""Run byte-identical frozen tests; redirect only their hard-coded scratch area."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest import mock

JOB = Path(__file__).resolve().parent
ISO = JOB / 'isolated'
sys.dont_write_bytecode = True
sys.path[:0] = [str(ISO), str(ISO / 'tests')]
original_area = Path('./build/test-m2-external-route')
real_mkdir = Path.mkdir

def scratch_mkdir(path, *args, **kwargs):
    if path == original_area:
        return None
    return real_mkdir(path, *args, **kwargs)

with mock.patch.object(Path, 'mkdir', scratch_mkdir):
    import test_m2_external_route as route
import test_m2_external_foundation as foundation
route.TEST_AREA = JOB / 'test-scratch'
route.TEST_AREA.mkdir(exist_ok=True)

suite = unittest.TestSuite([
    unittest.defaultTestLoader.loadTestsFromModule(route),
    unittest.defaultTestLoader.loadTestsFromModule(foundation),
])
with (JOB / '36-tests.log').open('w', encoding='utf-8') as output:
    result = unittest.TextTestRunner(stream=output, verbosity=2).run(suite)
summary = dict(tests=result.testsRun, failures=len(result.failures), errors=len(result.errors),
               skipped=len(result.skipped), successful=result.wasSuccessful(),
               source_tests_modified=False, scratch_directory=str(route.TEST_AREA))
(JOB / '36-tests-summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
print(json.dumps(summary))
sys.exit(0 if result.wasSuccessful() else 1)
