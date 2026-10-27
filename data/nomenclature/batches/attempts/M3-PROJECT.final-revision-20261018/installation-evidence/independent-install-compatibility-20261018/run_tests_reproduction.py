"""Run actual isolated unit tests and preserve their real result, not author QA."""
import hashlib
import json
import sys
import time
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT / 'candidate/tests'))
sys.path.insert(0, str(OUT / 'candidate'))
suite = unittest.defaultTestLoader.discover(str(OUT / 'candidate/tests'), pattern='test_*.py')
started = time.monotonic()
with (OUT / 'unit-tests.log').open('w', encoding='utf-8') as stream:
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
from test_promotion_representation import p
record = {'tests_run': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors),
    'skipped': len(result.skipped), 'elapsed_seconds': round(time.monotonic() - started, 3),
    'candidate_module_actual_path': str(Path(p.__file__).resolve()),
    'candidate_module_sha256': hashlib.sha256(Path(p.__file__).read_bytes()).hexdigest().upper(),
    'synthetic_receipts_are_not_project_evidence': True, 'no_real_project_M2_guard_or_proof': True}
(OUT / 'unit-tests.json').write_text(json.dumps(record, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
print(json.dumps(record, ensure_ascii=False), flush=True)
sys.exit(0 if result.wasSuccessful() else 1)
