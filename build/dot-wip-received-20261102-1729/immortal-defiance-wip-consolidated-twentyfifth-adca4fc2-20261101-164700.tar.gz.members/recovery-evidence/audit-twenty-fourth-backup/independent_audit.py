"""Bounded independent24 review. Writes only this new audit directory.

No production backup, actual restore, large payload, remote operation or source
edit. Retained candidate tests are run with only their report-parent guard
redirected in memory; exact candidate source bytes remain untouched.
"""
from pathlib import Path
from types import SimpleNamespace
import ast, datetime, hashlib, importlib.util, json, os, re, subprocess, sys, tarfile

sys.dont_write_bytecode = True
A = Path(__file__).resolve().parent
W = A.parent
P = W / 'twenty-fourth-backup-prep'
OLD = W / 'twenty-third-backup-prep'
CASE = []

def sha(b): return hashlib.sha256(b).hexdigest()
def lock(p):
    b = p.read_bytes()
    return {'path': str(p), 'bytes': len(b), 'sha256': sha(b)}
def passed(name, **data): CASE.append({'case': name, 'passed': True, **data})
def rejects(name, node, env):
    try: execute(node, env)
    except (AssertionError, TypeError, KeyError, ValueError): passed(name, expected_rejection=True)
    else: raise AssertionError('Unexpected acceptance: ' + name)
def execute(node, env):
    exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])), '<exact24-AST>', 'exec'), env)
def load(p, name):
    s = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
def readtree(p): return ast.parse(p.read_bytes())
def checked_rows(rows, base):
    result=[]
    for row in rows:
        p = Path(row['path'])
        if not p.is_absolute(): p = base / p
        got=lock(p)
        assert got['bytes']==row['bytes'] and got['sha256']==row['sha256'], p
        result.append(got)
    return result

def redirected_test(name, report):
    p = P / name
    t = readtree(p)
    class ReportParent(ast.NodeTransformer):
        count = 0
        def visit_Compare(self, n):
            self.generic_visit(n)
            if ast.unparse(n)=='a.report.parent == HERE':
                self.count+=1
                n.comparators[0]=ast.Name(id='AUDIT_REPORT_PARENT', ctx=ast.Load())
            return n
    x=ReportParent();t=x.visit(t);assert x.count==1
    env={'__name__':'_independent24_retained_tests', '__file__':str(p), 'AUDIT_REPORT_PARENT':A}
    exec(compile(ast.fix_missing_locations(t), str(p), 'exec'), env)
    oldargv=sys.argv
    try:
        sys.argv=[str(p),'--report',str(A/report)]
        env['main']()
    finally: sys.argv=oldargv
    out=json.loads((A/report).read_bytes())
    passed('retained-'+name, case_count=out['case_count'], sole_in_memory_change='report-parent guard HERE -> auditor-owned directory', report=report)

def main():
    assert not (A/'INDEPENDENT-RESULTS.json').exists()
    candidate_lock_before=lock(P/'SHA256SUMS.json')
    assert candidate_lock_before['bytes']==4223 and candidate_lock_before['sha256']=='5623ba559754125cdd76507b9a60a2f894c33a0a0f5855a14cda740f2bc91de1'
    candidate_locks=checked_rows(json.loads((P/'SHA256SUMS.json').read_bytes())['files'],P)
    inherited_locks=checked_rows(json.loads((P/'INHERITED23-EVIDENCE-LOCKS.json').read_bytes())['files'],W)
    prior=json.loads((W/'audit-twenty-third-backup/APPROVED-CANDIDATE-LOCKS-execution.json').read_bytes())
    checked_rows(prior['runtime_and_gate_locks'],OLD)
    passed('exact-candidate-and-inherited23-locks', candidate_entries=len(candidate_locks), inherited_compact_evidence=len(inherited_locks), prior_runtime_locks=len(prior['runtime_and_gate_locks']))
    for oldname in ('build_m5_cumulative_twentythird_20261101.py', 'consolidate_m5_wip_twentythird_20261101.py', 'verify-cumulative-twentythird-20261101.py', 'verify_consolidated_wip_twentythird_20261101.py'):
        newname=oldname.replace('twentythird','twentyfourth')
        assert (P/newname).read_bytes()==(OLD/oldname).read_bytes().replace(b'twentythird',b'twentyfourth').replace(b'Twentythird',b'Twentyfourth').replace(b'post22',b'post23')
        passed('independent-exact-whole-source-label-only-'+newname)
    for name in ('archive_transport.py','audit_wip_input_preservation.py','test_preflight_gates.py'):
        assert (P/name).read_bytes()==(OLD/name).read_bytes()
        passed('independent-byte-identical-'+name)
    for p in sorted(P.glob('*.py')): compile(p.read_bytes(),str(p),'exec')
    passed('compile-all24-source-without-execution')

    redirected_test('test_delta_scope.py','RETAINED-SMALL-DELTA-TESTS.json')
    redirected_test('test_preflight_gates.py','RETAINED-PREFLIGHT-GATES.json')
    checker=load(P/'check_bindings_and_scope.py','independent24_checker')
    live=Path('[historical staging path omitted]')
    live_before=live.read_bytes()
    reference=P/'snapshot_m5_wip_workspace_twentyfourth_candidate.py'
    m,r=checker.verify_scope_subset(live,reference)
    # Function equality does not by itself check mutable global selection policy.
    # Independently inspect all non-map/non-default top-level AST statements.
    def policy(t):
        out=[]
        excluded={'RECOVERY_DIRS','RECOVERY_FILES','NEW_BASE','NEW_BASE_ID','NEW_BASE_SHA'}
        for n in t.body:
            if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id in excluded for x in n.targets): continue
            if isinstance(n,ast.FunctionDef) or isinstance(n,ast.If): continue
            out.append(ast.dump(n,include_attributes=False))
        return out
    refs=[W/'twentyfirst-backup-prep/snapshot_m5_wip_workspace_twentyfirst_candidate.py',W/'twentysecond-backup-prep/snapshot_m5_wip_workspace_twentysecond_candidate.py',OLD/'snapshot_m5_wip_workspace_twentythird_candidate.py',reference]
    for p in refs:
        checker.verify_scope_subset(live,p)
        assert policy(readtree(p))==policy(ast.parse(live_before)),p
    passed('all21-22-23-captured24-scope-function-and-global-policy-subsets', exact_1619_correction=checker.SCOPE_CORRECTIONS)
    maps={}
    for p in [*refs,live]:
        t=readtree(p)
        for n in t.body:
            if isinstance(n,ast.Assign) and isinstance(n.value,ast.Dict) and any(isinstance(x,ast.Name) and x.id in ('RECOVERY_DIRS','RECOVERY_FILES') for x in n.targets):
                names=[ast.literal_eval(k) for k in n.value.keys];assert len(names)==len(set(names)),(p,'duplicate literal keys')
    for key,path in m.RECOVERY_DIRS.items():
        assert path.is_absolute() and path not in [W,P,A,W/'backups',Path('[historical staging path omitted]'),W/'immortal-defiance-translation']
        assert not path.is_symlink() and path.resolve()==path.absolute()
        assert not path.absolute().is_relative_to(P) and not path.absolute().is_relative_to(A)
    selection=m.selected_files()
    bad=[(k,str(p)) for k,p in selection.items() if not m.allowed_source(p)]
    assert not bad,bad
    assert live.read_bytes()==live_before
    passed('observed-live-selection-secure-and-no-prep-or-audit-tree-scan', selected_file_count=len(selection), recovery_root_count=len(m.RECOVERY_DIRS), exact_file_count=len(m.RECOVERY_FILES), observed_live_sha256=sha(live_before), observed_live_bytes=len(live_before), observation_not_root_future_runtime_freeze=True)
    oldallow=json.loads((OLD/'ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions']
    allow=json.loads((P/'ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions']
    assert len(oldallow)==21 and len(allow)==41 and all(allow.get(k)==v for k,v in oldallow.items())
    for k,v in allow.items():
        assert not any(c in k+v for c in '*?[]') and Path(v).is_absolute()
    firstaudit=json.loads((W/'twentyfirst-backup-audit/ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions']
    assert all(m.RECOVERY_FILES.get(k)==Path(v) for k,v in firstaudit.items())
    passed('all21-original23-exact-pairs-plus-original21-audit-six-inherited', original23=len(oldallow), new24=len(allow)-len(oldallow), original21_audit=len(firstaudit))

    mainnode=next(n for n in readtree(P/'check_bindings_and_scope.py').body if isinstance(n,ast.FunctionDef) and n.name=='main')
    allfive=next(n for n in mainnode.body if isinstance(n,ast.Assert) and n.msg and 'Supply all five' in ast.unparse(n.msg))
    for n,vals in [('none',[None]*5),('all',['1'*40,'2'*40,3,4,5])]:
        execute(allfive,{'formal':vals});passed('all-five-boundary-arguments-'+n)
    rejects('partial-formal-boundary-rejected',allfive,{'formal':['1'*40,None,3,4,5]})
    boundarygate=next(n for n in mainnode.body if isinstance(n,ast.If) and 'Root must create exact fixed-boundary file' in ast.unparse(n))
    args=SimpleNamespace(target='1'*40,tree='2'*40,drafts=3,paragraphs=4,produced=5)
    b={k:getattr(args,k) for k in ('target','tree','drafts','paragraphs','produced')};b['state']='ROOT_CONFIRMED_FIXED_EXECUTION_BOUNDARY'
    for k in ('target','tree','drafts','paragraphs','produced'):
        rejects('fixed-boundary-mismatch-'+k,boundarygate,{'args':args,'boundary':{**b,k:'different'}})
    nulls=json.loads((P/'ROOT-EXECUTION-BOUNDARY.pending.json').read_bytes())
    rejects('actual24-pending-boundary-cannot-pass-formal',boundarygate,{'args':args,'boundary':nulls})
    formalnode=next(n for n in mainnode.body if isinstance(n,ast.If) and 're.fullmatch' in ast.unparse(n))
    formats=[n for n in formalnode.body if isinstance(n,ast.Assert)]
    hashgate=next(n for n in formats if 'input_config_sha256' in ast.unparse(n))
    goodhash={'input_config_sha256':'a'*64,'runtime_snapshot_sha256':'b'*64}
    execute(hashgate,{'re':re,'boundary':goodhash});passed('both-root-fixed64hex-hashes-valid')
    for field in goodhash:
        for label,val in [('null',None),('short','a'*63),('nonhex','g'*64)]:
            rejects('root-fixed-'+field+'-'+label,hashgate,{'re':re,'boundary':{**goodhash,field:val}})
    samehead=next(n for n in formats if n.msg and 'Last backed-up HEAD' in ast.unparse(n.msg))
    rejects('last-backed-up-head-not-new-delivery-target',samehead,{'args':args,'boundary':{'last_backed_up_head':args.target}})
    allowgate=next(n for n in mainnode.body if isinstance(n,ast.Assert) and n.msg and 'Only reviewed exact prep additions' in ast.unparse(n.msg))
    for filename in ('CHECK-root-FUTURE.json','CAPACITY-root-FUTURE.json','fourth-unapproved.json'):
        key='recovery-evidence/twentyfourth-backup-prep/'+filename
        rejects('unauthorized-literal-'+filename,allowgate,{'approved':allow,'prep_keys':{key:str(P/filename)}})
    # Only a synthetic map is extended: proves exact two literals, never deploys it.
    pair={ 'recovery-evidence/twentyfourth-backup-prep/'+n:str(P/n) for n in ('CHECK-root-20990101-010101.json','CAPACITY-root-20990101-010101.json') }
    execute(allowgate,{'approved':{**allow,**pair},'prep_keys':pair});passed('only-two-reviewed-future-literals-accept-in-synthetic-map')
    rejects('third-report-still-rejects-after-two-literals',allowgate,{'approved':{**allow,**pair},'prep_keys':{'recovery-evidence/twentyfourth-backup-prep/third.json':str(P/'third.json')}})
    cap=next(n for n in readtree(P/'check_capacity.py').body if isinstance(n,ast.FunctionDef) and n.name=='observe')
    capcount=next(n for n in cap.body if isinstance(n,ast.Assert) and 'Final actual' in ast.unparse(n))
    for count in (7,8,10): rejects('capacity-archive-count-'+str(count),capcount,{'config':{'archives':[None]*count}})
    execute(capcount,{'config':{'archives':[None]*9}});passed('capacity-exact-nine-count')

    # Read actual small delta bodies as well as whole locks. Do not reopen base64MiB.
    pending=json.loads((P/'inputs-twentythird-known-six.pending.json').read_bytes())
    input_rows=pending['archives'];instances=0;payload_bytes=0
    for ix,row in enumerate(input_rows[1:],1):
        p=Path(row['path']);raw=p.read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
        with tarfile.open(p,'r:gz') as t:
            ms=t.getmembers();assert len(ms)==len({x.name for x in ms})
            meta=json.load(t.extractfile('RESTORE-WIP.json'))
            assert meta['required_wip_base']==input_rows[0]['drive_id'] and meta['required_wip_deltas']==[x['drive_id'] for x in input_rows[1:ix]]
            records={r['path']:r for r in meta['files']};assert len(records)==len(meta['files'])
            assert {x.name for x in ms}==set(records)|{'RESTORE-WIP.json'}
            for name,r in records.items():
                member=t.getmember(name);assert member.isfile() and not member.issym() and not member.islnk()
                raw=t.extractfile(member).read();assert len(raw)==r['bytes'] and sha(raw)==r['sha256'].lower();instances+=1;payload_bytes+=len(raw)
        receipt=Path(nulls['actual_receipt_locks'][ix]['path']).read_text()
        assert row['drive_id'] in receipt and row['sha256'] in receipt and str(row['bytes']) in receipt and p.name in receipt and meta['formal_base'] in receipt
    passed('six-actual-small-deltas-every-member-rehashed-and-root-receipt-bound', member_instances=instances, payload_bytes=payload_bytes, whole_delta_bytes=sum(r['bytes'] for r in input_rows[1:]), base_payload_not_read=True, remote_claims_inherited_from_receipts_not_newly_verified=True)

    # README CLI flags checked through actual argparse --help (exits before IO).
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    recipes={
      'check_bindings_and_scope.py':['--report','--target','--tree','--drafts','--paragraphs','--produced'],
      'check_capacity.py':['--report','--require-pass'],
      'build_m5_cumulative_twentyfourth_20261101.py':['--output-dir','--stamp','--target','--tree'],
      'consolidate_m5_wip_twentyfourth_20261101.py':['--inputs-json','--output-dir','--stamp','--target','--tree','--snapshot-sha256'],
      'verify-cumulative-twentyfourth-20261101.py':['--increment','--dest','--report','--target','--tree','--drafts','--paragraphs','--produced'],
      'verify_consolidated_wip_twentyfourth_20261101.py':['--summary','--dest','--git-dir','--report'],
      'audit_wip_input_preservation.py':['--summary','--inputs-json','--report'],
    }
    for name,flags in recipes.items():
        r=subprocess.run([sys.executable,str(P/name),'--help'],env=env,check=True,capture_output=True,text=True)
        assert all(f in r.stdout for f in flags)
    for sub,flags in {'prepare':['--archive','--manifest'],'verify':['--manifest','--manifest-sha256'],'assemble':['--manifest','--manifest-sha256','--output']}.items():
        r=subprocess.run([sys.executable,str(P/'archive_transport.py'),sub,'--help'],env=env,check=True,capture_output=True,text=True)
        assert all(f in r.stdout for f in flags)
    readme=(P/'README.md').read_text()
    blocks=re.findall(r'```sh\n(.*?)```',readme,re.S)
    for block in blocks:subprocess.run(['bash','-n'],input=block,text=True,check=True,capture_output=True)
    passed('README-all-shell-blocks-syntax-and-actual-CLI-options', shell_blocks=len(blocks), production_recipe_not_executed=True)
    assert lock(P/'SHA256SUMS.json')==candidate_lock_before
    checked_rows(json.loads((P/'SHA256SUMS.json').read_bytes())['files'],P)
    report={'status':'PASS_CANDIDATE_ONLY_PENDING_ROOT_FINAL_BINDINGS_AND_REAL_PROOF','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'independent_task_id':'/root/audit_twenty_fourth_backup','candidate_sha256sums':candidate_lock_before,'cases':CASE,'case_count':len(CASE),'retained_case_count':32,'candidate_locks':candidate_locks,'inherited_compact_evidence_locks':inherited_locks,'live_observation':{'bytes':len(live_before),'sha256':sha(live_before),'not_root_runtime_freeze':True},'all_candidate_files_reverified_at_end':True,'no_actual_backup_restore_remote_upload_delete_default_or_project_mutation':True,'limits':'Pending only base23+six; no invented seventh/eighth. No real24 preflight/capacity gate, full/base payload rehash, restore or remote verification. Original23 valid engineering proof inherited by exact source equivalence and evidence locks.'}
    with (A/'INDEPENDENT-RESULTS.json').open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({'cases':len(CASE),'retained_cases':32,'passed':True,'report':str(A/'INDEPENDENT-RESULTS.json')},indent=2))

if __name__=='__main__':main()
