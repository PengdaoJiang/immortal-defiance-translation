"""Validate the exact portable test file proposed for adoption."""
import importlib.util
import json
import sys
import unittest
from candidate_loader import JOB, installed, install_write_guard

sys.dont_write_bytecode = True
install_write_guard()
with installed():
    spec = importlib.util.spec_from_file_location('portable_successor_tests',JOB/'candidate/test_m2_m1_source_successor.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    suite = unittest.defaultTestLoader.loadTestsFromModule(module)
    with (JOB/'portable-tests.log').open('w',encoding='utf-8') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    summary={'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'success':result.wasSuccessful()}
    (JOB/'portable-test-summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary),flush=True)
    sys.exit(0 if result.wasSuccessful() else 1)
