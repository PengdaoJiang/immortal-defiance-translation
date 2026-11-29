"""Local test helper; bundled reader fallback, no corpus installation."""
import os,sys,runpy,unittest
from pathlib import Path
root=Path(__file__).resolve().parent
paths=[str(root/'reference_reader'),str(root/'reference_previous'),str(root)]
sys.path[:0]=paths
os.environ['PYTHONPATH']=os.pathsep.join(paths+([os.environ['PYTHONPATH']] if os.environ.get('PYTHONPATH') else []))
if '--benchmark' in sys.argv:
 sys.argv.remove('--benchmark')
 runpy.run_path(str(root/'benchmark_consolidation.py'),run_name='__main__')
else:
 os.chdir(root)
 result=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover(str(root)))
 raise SystemExit(not result.wasSuccessful())
