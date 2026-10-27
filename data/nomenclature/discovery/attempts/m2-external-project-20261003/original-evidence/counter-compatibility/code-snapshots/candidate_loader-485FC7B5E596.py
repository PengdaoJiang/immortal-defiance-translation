"""Load exact candidate diffs in memory. Formal paths remain read-only."""
import importlib.machinery
import os
import re
import sys
import tempfile
from contextlib import ExitStack
from pathlib import Path
from unittest import mock

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
EVIDENCE_NAME = 'M2-RECOVERY-M1-SOURCE-SUCCESSOR-20261003.json'
FORMAL_EVIDENCE = ROOT / 'data/governance/incidents' / EVIDENCE_NAME

def apply_patch(source, patch):
    original = source.splitlines(keepends=True)
    lines = patch.splitlines(keepends=True)
    output = []
    cursor = 0
    index = 2
    while index < len(lines):
        match = re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@.*\n', lines[index])
        if not match:
            raise ValueError('Malformed candidate patch hunk')
        start = int(match[1])-1
        assert start >= cursor
        output.extend(original[cursor:start])
        cursor = start
        removed = added = 0
        index += 1
        while index < len(lines) and not lines[index].startswith('@@'):
            line = lines[index]
            kind, content = line[0], line[1:]
            if kind in ' -':
                assert original[cursor] == content, ('Candidate input drift', cursor)
                cursor += 1
                removed += 1
            if kind in ' +':
                output.append(content)
                added += 1
            assert kind in ' -+'
            index += 1
        assert removed == int(match[2] or 1) and added == int(match[4] or 1)
    output.extend(original[cursor:])
    return ''.join(output)

def installed():
    """Redirect only new evidence and the three exact source patches."""
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT))
    real_data = importlib.machinery.SourceFileLoader.get_data
    real_open = Path.open
    real_read_bytes = Path.read_bytes
    real_is_file = Path.is_file
    real_exists = Path.exists
    real_temporary = tempfile.TemporaryDirectory
    mapping = {ROOT / relative: JOB / (Path(relative).name+'.patch') for relative in (
        'scripts/novel_pipeline.py', 'scripts/m2_recovery_successor.py', 'tests/test_milestones.py',
        'tests/test_m2_recovery_successor.py')}
    def data(loader, filename):
        path = Path(filename)
        if path.suffix == '.pyc' and any(path.name.startswith(x.stem+'.') for x in mapping):
            raise OSError('Candidate source must be compiled from exact input')
        raw = real_data(loader, filename)
        if path in mapping:
            text = raw.decode('utf-8').replace('\r\n', '\n')
            return apply_patch(text, mapping[path].read_text(encoding='utf-8')).encode('utf-8')
        return raw
    def open_file(path, *args, **kwargs):
        return real_open(JOB/EVIDENCE_NAME if path == FORMAL_EVIDENCE else path, *args, **kwargs)
    def is_file(path):
        return real_is_file(JOB/EVIDENCE_NAME if path == FORMAL_EVIDENCE else path)
    def exists(path):
        return real_exists(JOB/EVIDENCE_NAME if path == FORMAL_EVIDENCE else path)
    def read_bytes(path):
        raw = real_read_bytes(path)
        if path in mapping:
            return apply_patch(raw.decode('utf-8').replace('\r\n','\n'),mapping[path].read_text(encoding='utf-8')).encode('utf-8')
        return raw
    def temporary(*args, **kwargs):
        folder = kwargs.get('dir')
        if folder is not None and not Path(folder).resolve().is_relative_to(JOB):
            kwargs['dir'] = JOB/'temporary'
        return real_temporary(*args, **kwargs)
    (JOB/'temporary').mkdir(exist_ok=True)
    stack = ExitStack()
    stack.enter_context(mock.patch.object(importlib.machinery.SourceFileLoader, 'get_data', data))
    stack.enter_context(mock.patch.object(Path, 'open', open_file))
    stack.enter_context(mock.patch.object(Path, 'read_bytes', read_bytes))
    stack.enter_context(mock.patch.object(Path, 'is_file', is_file))
    stack.enter_context(mock.patch.object(Path, 'exists', exists))
    stack.enter_context(mock.patch.object(tempfile, 'TemporaryDirectory', temporary))
    return stack

def install_write_guard():
    """Reject even accidental writes, renames or deletions outside this job."""
    def allowed(path):
        if isinstance(path, (str, bytes)):
            path = Path(path.decode() if isinstance(path, bytes) else path).resolve()
            if not path.is_relative_to(JOB):
                raise PermissionError('Candidate attempted write outside job: '+str(path))
    def audit(event, args):
        if event == 'open':
            path, mode, flags = args
            if (isinstance(mode, str) and any(x in mode for x in 'wax+')) or flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):
                allowed(path)
        elif event in {'os.mkdir','os.remove','os.rmdir','os.chmod','os.utime'}:
            allowed(args[0])
        elif event in {'os.rename','os.link','os.symlink'}:
            allowed(args[0]); allowed(args[1])
    sys.addaudithook(audit)
