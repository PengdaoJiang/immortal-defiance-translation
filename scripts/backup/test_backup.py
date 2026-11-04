"""Small synthetic compatibility/change/exit/restore tests; no canonical Git writes."""
from pathlib import Path
import hashlib, importlib.util, io, json, subprocess, tarfile, tempfile, os, sys

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m5_backup', ROOT / 'm5_backup.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
# Keep subprocess Git configuration independent of the invoking checkout.
ENV = {key: value for key, value in os.environ.items() if not key.upper().startswith('GIT_')}
ENV.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
checks = []
def check(name, ok):
    assert ok, name
    checks.append(name)
def run(*args):
    return subprocess.check_output([sys.executable, str(ROOT / 'm5_backup.py'), *map(str, args)], env=ENV).decode('utf-8')
def fixture_archive(path, files):
    rows = []
    with tarfile.open(path, 'w:gz') as t:
        for key, data in files.items():
            ti=tarfile.TarInfo(key);ti.size=len(data);t.addfile(ti,io.BytesIO(data))
            rows.append({'path':key,'bytes':len(data),'sha256':m.sha(data)})
        raw=json.dumps({'required_wip_base':None,'required_wip_deltas':[],'files':rows,'formal_base':'fixture'}).encode()
        ti=tarfile.TarInfo('RESTORE-WIP.json');ti.size=len(raw);t.addfile(ti,io.BytesIO(raw))
with tempfile.TemporaryDirectory(prefix='bounded-') as temp:
    tmp=Path(temp); shared=tmp/'shared'; shared.mkdir(); w=tmp/'workspace';w.mkdir();repo=w/'repo';repo.mkdir()
    subprocess.run(['git','init','-q',str(repo)],check=True, env=ENV)
    subprocess.run(['git','-C',str(repo),'config','user.name','Synthetic test'],check=True, env=ENV)
    subprocess.run(['git','-C',str(repo),'config','user.email','test@example.invalid'],check=True, env=ENV)
    (repo/'.gitattributes').write_bytes(b'* -text\n')
    (repo/'formal').write_bytes(b'fixed')
    subprocess.run(['git','-C',str(repo),'add','.gitattributes','formal'],check=True, env=ENV)
    subprocess.run(['git','-C',str(repo),'commit','-qm','fixture'],check=True, env=ENV)
    head=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'], env=ENV).decode('utf-8').strip()
    prior_head=head
    (repo/'formal').write_bytes(b'next fixed')
    subprocess.run(['git','-C',str(repo),'add','formal'],check=True, env=ENV)
    subprocess.run(['git','-C',str(repo),'commit','-qm','fixture next'],check=True, env=ENV)
    head=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'], env=ENV).decode('utf-8').strip()
    active=w/'active';active.mkdir();(active/'a').write_bytes(b'old active')
    closed=w/'closed';closed.mkdir();(closed/'c').write_bytes(b'closed original')
    cfg=tmp/'scope.json'
    c={'schema':m.BASE_SCHEMA,'canonical_repo':'{workspace}/repo','shared_discovery':{'prefixes':[],'volume_candidate_pattern':'^never$','volume_role_pattern':'^never$','extra_names':[]},'recovery_dirs':{'recovery/active':'{workspace}/active','recovery/closed':'{workspace}/closed'},'recovery_files':{},'retired_roots':[]}
    c['git_original_baseline']=prior_head
    cfg.write_bytes(json.dumps(c).encode('utf-8'))
    base=tmp/'base.tar.gz';fixture_archive(base,{'recovery/active/a':b'old active','recovery/closed/c':b'closed original'})
    prefix=['--workspace',w,'--shared',shared,'--scope',cfg]
    common=['--base',base,'--base-drive-id','BASE','--base-sha256',m.sha(base.read_bytes())]
    bundle=tmp/'increment.bundle'
    gb=json.loads(run(*prefix,'git-bundle','--base',prior_head,'--target',head,'--output',bundle))
    check('generic Git bundle uses exact prerequisite and target',gb['prerequisite']==prior_head and gb['target']==head and gb['verified'])
    check('generic Git bundle is materialized',bundle.is_file() and bundle.stat().st_size>0)

    d1=tmp/'delta1.tar.gz'
    out=json.loads(run(*prefix,'increment',*common,'--formal-base',head,'--stamp','20261102-0001','--output',d1))
    check('legacy bootstrap + increment',out['formal_base']==head)
    check('delta member verification',json.loads(run(*prefix,'verify',d1))['verified_members']>=3)
    meta=m.read_manifest(d1);check('flat index created',meta['schema']==m.SCHEMA and 'active_index' in meta)
    (repo/'formal').write_bytes(b'staged exclusive')
    subprocess.run(['git','-C',str(repo),'add','formal'],check=True, env=ENV)
    (repo/'formal').write_bytes(b'next fixed')
    staged_out=tmp/'staged-blocked.tar.gz'
    blocked=subprocess.run([sys.executable,str(ROOT/'m5_backup.py'),*map(str,prefix),'increment',*map(str,common),'--parent-delta',str(d1),'D1','--formal-base',head,'--stamp','20261102-000130','--output',str(staged_out)],capture_output=True, env=ENV)
    check('staged-only bytes block WIP capture even if working tree matches HEAD',blocked.returncode!=0 and b'Git index has staged changes' in blocked.stderr and not staged_out.exists())
    subprocess.run(['git','-C',str(repo),'restore','--staged','formal'],check=True, env=ENV)
    clean_control=json.loads(run(*prefix,'increment',*common,'--parent-delta',d1,'D1','--formal-base',head,'--stamp','20261102-000130','--output',staged_out))
    check('same staged-only command succeeds after unstaging',staged_out.is_file() and clean_control['formal_base']==head)
    c['retired_roots']=[{'prefix':'recovery/closed','evidence':'Synthetic exact closure and dependency release','locked_files':{'c':m.sha(b'closed original')}}];cfg.write_bytes(json.dumps(c).encode('utf-8'))
    (active/'a').write_bytes(b'new active');(closed/'new').write_bytes(b'do not back up')
    old_restore=tmp/'restore-historical-base'
    historical_result=json.loads(run(*prefix,'restore',*common,'--output',old_restore))
    check('historical base restores its own retired-today file',(old_restore/'recovery/closed/c').read_bytes()==b'closed original')
    check('historical restore reports no current-retirement filtering',historical_result['retired_roots_excluded']==[] and historical_result['restore_scope']=='archive historical index; no filtering by current retired roots')
    d2=tmp/'delta2.tar.gz'
    blocked=subprocess.run([sys.executable,str(ROOT/'m5_backup.py'),*map(str,prefix),'increment',*map(str,common),'--parent-delta',str(d1),'D1','--formal-base',head,'--stamp','20261102-0002','--output',str(d2)],capture_output=True, env=ENV)
    check('unknown retired file fails before WIP output',blocked.returncode!=0 and not d2.exists())
    (closed/'new').unlink()
    run(*prefix,'increment',*common,'--parent-delta',d1,'D1','--formal-base',head,'--stamp','20261102-0002','--output',d2)
    meta=m.read_manifest(d2)
    check('precise closed root excluded from new WIP',not any('recovery/closed' in x['path'] for x in meta['files']))
    check('closed root excluded from active restore index',not any('recovery/closed' in k for k in meta['active_index']))
    check('changed previous bytes preserved',any(x['path'].endswith('recovery/active/a') and x['path'].startswith('prior-wip/') for x in meta['files']))
    d3=tmp/'delta3.tar.gz'
    run(*prefix,'increment',*common,'--parent-delta',d1,'D1','--parent-delta',d2,'D2','--formal-base',head,'--stamp','20261102-0003','--output',d3)
    meta3=m.read_manifest(d3)
    check('unchanged payloads inherited without repeated content hash',meta3['incremental_reuse']['unchanged_payloads_not_rehashed']>=3)
    check('unchanged content not re-emitted',not any(x['path']=='recovery/active/a' for x in meta3['files']))
    outdir=tmp/'restore';run(*prefix,'restore',*common,'--parent-delta',d1,'D1','--parent-delta',d2,'D2','--parent-delta',d3,'D3','--output',outdir)
    check('new separate scratch restores latest bytes',(outdir/'recovery/active/a').read_bytes()==b'new active')
    check('closed copies not restored in active WIP view',not (outdir/'recovery/closed').exists())
    merged=tmp/'consolidated.tar.gz';run(*prefix,'consolidate',*common,'--parent-delta',d1,'D1','--parent-delta',d2,'D2','--parent-delta',d3,'D3','--formal-base',head,'--stamp','20261102-0004','--output',merged)
    mergedmeta=m.read_manifest(merged);check('natural consolidation resets chain',mergedmeta['required_wip_base'] is None and mergedmeta['required_wip_deltas']==[])
    final=tmp/'restored-consolidated';run(*prefix,'restore','--base',merged,'--base-drive-id','MERGED','--base-sha256',m.sha(merged.read_bytes()),'--output',final)
    check('single consolidated restore works',(final/'recovery/active/a').read_bytes()==b'new active')
    check('prior actual byte version retained',any(p.read_bytes()==b'old active' for p in (final/'prior-wip').rglob('*') if p.is_file()))
    try:
        m.safe('../escape')
    except ValueError:check('unsafe archive path rejected',True)
    else:raise AssertionError('path escape allowed')
    bad=tmp/'bad.tar.gz';bad.write_bytes(base.read_bytes()+b'bad')
    fail=subprocess.run([sys.executable,str(ROOT/'m5_backup.py'),*map(str,prefix),'restore','--base',str(bad),'--base-drive-id','BAD','--base-sha256',m.sha(base.read_bytes()),'--output',str(tmp/'bad-restore')],capture_output=True, env=ENV)
    check('changed ancestor SHA rejected before restore',fail.returncode!=0 and not (tmp/'bad-restore').exists())
    require_head=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'], env=ENV).decode('utf-8').strip()
    check('synthetic canonical boundary unmodified',require_head==head)
print(json.dumps({'passed':checks,'count':len(checks),'scope':'Small synthetic byte transport only; all generated files stay in the disposable fixture.'},indent=2))
