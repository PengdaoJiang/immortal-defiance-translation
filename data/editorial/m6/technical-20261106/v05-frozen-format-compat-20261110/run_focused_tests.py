"""Explicit-path candidate tests; no dependency on H or artifact nesting."""
import argparse
import importlib.util
from pathlib import Path
import sys
import unittest

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--repo', required=True, type=Path)
parser.add_argument('--governance', required=True, type=Path)
parser.add_argument('--selector-tests', required=True, type=Path)
parser.add_argument('--v05-tests', type=Path)
parser.add_argument('--receiver', type=Path)
args = parser.parse_args()
repo = args.repo.resolve(strict=True)
assert repo.is_dir()
prefix = sys._xoptions.get('pycache_prefix')
assert '-B' in sys.orig_argv and sys.dont_write_bytecode
assert prefix and sys.pycache_prefix == prefix
assert Path(prefix).is_absolute() and not Path(prefix).exists()
assert not Path(prefix).is_relative_to(repo)
assert bool(args.v05_tests) == bool(args.receiver)
sys.path.insert(0, str(repo))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path.resolve(strict=True))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


import scripts
candidate = load('scripts.pipeline_governance', args.governance)
scripts.pipeline_governance = candidate
candidate.ROOT = candidate.Path(repo)
modules = [load('candidate_selector_tests', args.selector_tests)]
if args.receiver:
    load('v05_successor_receiver', args.receiver)
    modules.append(load('candidate_v05_tests', args.v05_tests))
for module in modules:
    module.ROOT = repo
suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(module) for module in modules)
result = unittest.TextTestRunner(verbosity=2).run(suite)
assert not Path(prefix).exists()
raise SystemExit(0 if result.wasSuccessful() else 1)
