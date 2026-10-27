from pathlib import Path
import os
import sys
import types

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
P_JOB = ROOT / 'build/cli-construction/resume-m2-m3-stage-view-diagnostic-20261004-r/job-01'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))

def install_write_guard():
    def inside(path):
        if isinstance(path, (str, bytes, os.PathLike)):
            path = Path(os.fsdecode(path)).resolve()
            if not path.is_relative_to(JOB):
                raise PermissionError('Review prohibits writes outside job: ' + str(path))
    def guard(event, args):
        if event == 'open':
            _, mode, flags = args
            if (mode and any(c in mode for c in 'wax+')) or (flags and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)):
                inside(args[0])
        elif event in {'os.remove', 'os.rmdir', 'os.mkdir', 'os.chmod', 'os.utime'}:
            inside(args[0])
        elif event in {'os.rename', 'os.link', 'os.symlink'}:
            inside(args[0]); inside(args[1])
    sys.addaudithook(guard)

def load_pipeline(path, name):
    module = types.ModuleType(name)
    # Resolve existing repository constants against the real source location.
    # This sets paths only; compile/exec consumes the declared candidate bytes.
    module.__file__ = str(ROOT / 'scripts/novel_pipeline.py')
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), 'exec'), module.__dict__)
    return module
