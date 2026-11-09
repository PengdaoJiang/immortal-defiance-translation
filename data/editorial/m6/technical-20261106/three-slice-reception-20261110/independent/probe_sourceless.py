import importlib._bootstrap_external as be, importlib.util, json, os, pathlib, subprocess, sys, tempfile
R=pathlib.Path(__file__).resolve().parent
helper=R.parent/'receive_three_slices_20261110.py'
with tempfile.TemporaryDirectory(dir=R,prefix='synthetic-sourceless-') as td:
    home=pathlib.Path(td); (home/'H').mkdir(); opt=home/'latest-main/scripts/optimized_translation';opt.mkdir(parents=True)
    dst=home/'H'/helper.name;dst.write_bytes(helper.read_bytes())
    (opt/'mainline_bridge.py').write_text('ORIGIN="trusted source"\n')
    (opt/'combined_adjudication.py').write_text('# benign fixture\n')
    (opt/'entry.py').write_text('def verify_pipeline(s): return {}\n')
    (home/'latest-main/scripts/novel_pipeline.py').write_text('ORIGIN="trusted late source"\n')
    cache=home/'latest-main/scripts/__init__.pyc'
    cache.write_bytes(be._code_to_timestamp_pyc(compile('ORIGIN="legacy sourceless cache executed"\n',str(cache),'exec'),0,0))
    prefix=home/'never-created-cache-prefix'
    program='import importlib.util,json,sys; s=importlib.util.spec_from_file_location("helper",sys.argv[1]);h=importlib.util.module_from_spec(s);s.loader.exec_module(h);h.require_fresh_external_pycache();sys.path.insert(0,str(h.REPO));from scripts import novel_pipeline;import scripts;print(json.dumps({"initial":h.b.ORIGIN,"package":scripts.ORIGIN,"package_file":scripts.__file__,"late":novel_pipeline.ORIGIN,"prefix_exists":__import__("pathlib").Path(sys.pycache_prefix).exists()}))'
    env={k:v for k,v in os.environ.items() if not k.startswith(('PYTHON','GIT_'))}
    p=subprocess.run([sys.executable,'-B','-X','pycache_prefix='+str(prefix),'-c',program,str(dst)],env=env,text=True,capture_output=True)
    print(json.dumps({'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr},indent=2))
