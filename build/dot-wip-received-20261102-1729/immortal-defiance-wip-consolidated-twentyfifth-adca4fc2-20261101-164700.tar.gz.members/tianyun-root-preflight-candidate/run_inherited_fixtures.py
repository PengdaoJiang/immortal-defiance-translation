"""Reuse prior three guards' unmodified behavior/hook fixtures against candidate.

Only predecessor-specific AST comparison methods are omitted; the new suite
compares the complete candidate-minus-two-new-guards with the exact 5853 B base.
No installer top-level code is executed.
"""
import importlib.util
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).parent
suite=unittest.TestSuite()
omitted=[]
for kind in ['storage_pouch','thunder_immortal_hall','thunder_immortal_realm']:
 path=HERE/f'inherited_{kind}_fixtures.py'
 spec=importlib.util.spec_from_file_location('inherited_'+kind,path)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 for cls in vars(module).values():
  if not isinstance(cls,type) or not issubclass(cls,unittest.TestCase):continue
  for name in unittest.defaultTestLoader.getTestCaseNames(cls):
   if name.startswith('test_prior_'):
    omitted.append(cls.__name__+'.'+name)
   else:suite.addTest(cls(name))
print('Replaced predecessor-specific AST checks:',', '.join(omitted),flush=True)
result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
