"""Bounded independent external precheck test; no real helper invocation."""
import json, pathlib, subprocess, tempfile
HERE=pathlib.Path(__file__).resolve().parent
PRECHECK=HERE/'reject_legacy_pyc.sh'
results=[]
def probe(root,name,expected):
    p=subprocess.run(['sh',str(PRECHECK),str(root)],capture_output=True,text=True)
    results.append({'case':name,'expected_exit':expected,'actual_exit':p.returncode,'stderr':p.stderr.strip()})
    assert p.returncode==expected,(name,p.returncode,p.stderr)
with tempfile.TemporaryDirectory(dir=HERE,prefix='synthetic-precheck-') as td:
    root=pathlib.Path(td);scripts=root/'scripts';scripts.mkdir()
    probe(root,'empty scripts allowed',0)
    cache=scripts/'__pycache__';cache.mkdir();(cache/'module.cpython-311.pyc').write_bytes(b'SYNTHETIC harmless nonexecuted cache fixture')
    probe(root,'existing __pycache__ retained and allowed',0)
    legacy=scripts/'__init__.pyc';legacy.write_bytes(b'SYNTHETIC harmless nonexecuted legacy fixture')
    probe(root,'legacy package cache blocks',1);legacy.unlink()
    opt=scripts/'optimized_translation';opt.mkdir();legacy=opt/'module.pyc';legacy.symlink_to(root/'missing-pyc-target')
    probe(root,'dangling legacy module symlink blocks',1);legacy.unlink()
    probe(root/'missing-root','failed scan blocks',2)
actual=HERE.parent.parent/'latest-main'
p=subprocess.run(['sh',str(PRECHECK),str(actual)],capture_output=True,text=True)
assert p.returncode==0,p.stderr
results.append({'case':'actual scripts read-only observation','expected_exit':0,'actual_exit':p.returncode,'legacy_pyc_found':False})
print(json.dumps({'status':'PASS_EXTERNAL_PRECHECK_5_SYNTHETIC_CASES_AND_ACTUAL_READ_ONLY_ABSENCE',
                  'no_real_helper_check_or_install':True,'cases':results},indent=2))
