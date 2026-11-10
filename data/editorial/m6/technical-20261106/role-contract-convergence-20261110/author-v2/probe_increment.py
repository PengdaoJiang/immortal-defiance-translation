"""Affected ordering only: no v1 suite, real reader, QA or literary files."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('role_draft_v2', Path(__file__).parent / 'scripts/optimized_translation/check_role_draft.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
TASK = '/root/test_p'
ROOT = 'data/editorial/m6/test/p/output-locks.json'
row = {'path': 'data/editorial/m6/test/p/report.md', 'bytes': 1, 'sha256': 'a' * 64}
results = []

with tempfile.TemporaryDirectory(prefix='role-contract-v2-increment-') as directory:
    repo = Path(directory)
    root = repo / ROOT
    root.parent.mkdir(parents=True)
    for label, outputs, outside in (
        ('four_rows_one_bool_bytes', [dict(row, bytes=True), row, row, row], True),
        ('nonlist_four_keys', {str(n): row for n in range(4)}, False),
        ('three_rows_one_bool_bytes', [dict(row, bytes=True), row, row], False),
    ):
        raw = json.dumps({'schema_version': 1, 'role': 'producer', 'task_id': TASK, 'producer_task_id': TASK,
            'status': 'unfinished synthetic draft', 'author_confirmation': {'actual_author': TASK}, 'outputs': outputs}).encode()
        root.write_bytes(raw)
        modes = [False, True] if outside else [False]
        for cli in modes:
            opened = []
            original = Path.open
            def audit(path, mode='r', *args, **kwargs):
                assert mode == 'rb', mode
                assert path == root, path
                opened.append(path)
                return original(path, mode, *args, **kwargs)
            started = time.perf_counter()
            with patch.object(Path, 'open', audit):
                if cli:
                    stream = io.StringIO()
                    with patch.object(sys, 'argv', ['check_role_draft.py', '--repository', directory, '--root', ROOT,
                            '--role', 'producer', '--task-id', TASK]), contextlib.redirect_stdout(stream):
                        exit_code = m.main()
                    result = json.loads(stream.getvalue())
                    assert exit_code == 2, exit_code
                else:
                    result = m.check(repo, ROOT, 'producer', TASK, [])
                    exit_code = None
            wall = time.perf_counter() - started
            assert root.read_bytes() == raw
            assert len(opened) == result['read_files'] == 1
            assert result['read_bytes'] == len(raw)
            assert not result['acceptance_checked'] and not result['author_statements_verified']
            assert result['applicable'] is not outside, result
            if outside:
                assert result['issues'] == [] and 'bound' in result['reason'], result
            else:
                expected = 'identity row list' if type(outputs) is not list else 'identity row types'
                assert result['issues'] == [expected], result
            results.append({'case': label, 'entry': 'main' if cli else 'check', 'exit_code': exit_code,
                'read_files': result['read_files'], 'read_bytes': result['read_bytes'], 'function_seconds': result['seconds'],
                'call_wall_seconds': wall, 'applicable': result['applicable'], 'issues': result['issues']})
    assert list(root.parent.iterdir()) == [root]

print(json.dumps({'passed_calls': len(results), 'cases': results,
    'scope': 'one ordering fix only; micro synthetic root files only; v1 27-test suite and real reader/QA/native/cold not run'}, indent=2))
