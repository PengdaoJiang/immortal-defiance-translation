from pathlib import Path
import os, sys, unittest
JOB=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(JOB/'candidate'))
sys.path.insert(1,'./scripts')
os.environ['TMP']=os.environ['TEMP']=str(JOB/'test-work')
(JOB/'test-work').mkdir(exist_ok=True)
suite=unittest.defaultTestLoader.discover(str(JOB/'candidate/tests'),pattern='test_m2_external*.py')
result=unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(not result.wasSuccessful())
