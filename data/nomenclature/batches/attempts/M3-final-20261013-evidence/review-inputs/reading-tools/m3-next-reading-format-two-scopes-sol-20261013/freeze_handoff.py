"""Reuse the existing local-only freeze, with this job as its output directory."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
p = Path('./build/cli-construction/m3-local-two-scopes-assembly-sol-20261013/job-02/freeze_handoff.py')
exec(compile(p.read_text('utf8'), str(p), 'exec'), {'__file__': __file__, '__name__': '__main__'})
