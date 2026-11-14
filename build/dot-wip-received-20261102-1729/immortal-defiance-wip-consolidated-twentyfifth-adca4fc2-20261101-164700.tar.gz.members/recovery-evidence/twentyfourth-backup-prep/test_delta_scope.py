"""Narrow candidate-only static/exact-AST tests; no real backup or restore."""
from pathlib import Path
from types import SimpleNamespace
import argparse,ast,hashlib,importlib.util,json,re,sys,tarfile
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;W=HERE.parent;OLD=W/'twenty-third-backup-prep'
def sha(b):return hashlib.sha256(b).hexdigest()
def tree(p):return ast.parse(p.read_bytes())
def dump(n):return ast.dump(n,include_attributes=False)
def execute(node,values):exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'<exact24-gate>','exec'),values)
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--report',type=Path,required=True);a=parser.parse_args();assert a.report.is_absolute() and a.report.parent==HERE and not a.report.exists()
 cases=[]
 def passed(name,**fields):cases.append({'case':name,'passed':True,**fields})
 def rejects(name,fn):
  try:fn()
  except (AssertionError,FileNotFoundError):passed(name,expected_rejection=True)
  else:raise AssertionError('Unexpected acceptance: '+name)
 for name in ['build_m5_cumulative_twentythird_20261101.py','consolidate_m5_wip_twentythird_20261101.py','verify-cumulative-twentythird-20261101.py','verify_consolidated_wip_twentythird_20261101.py']:
  new=name.replace('twentythird','twentyfourth');old=(OLD/name).read_bytes();candidate=(HERE/new).read_bytes();assert candidate==old.replace(b'twentythird',b'twentyfourth').replace(b'Twentythird',b'Twentyfourth').replace(b'post22',b'post23')
  passed('whole-source-label-only-'+new,restore_verification_semantics_unchanged=True)
 for name in ['archive_transport.py','audit_wip_input_preservation.py','test_preflight_gates.py']:
  assert (HERE/name).read_bytes()==(OLD/name).read_bytes();passed('byte-identical-'+name)
 for p in sorted(HERE.glob('*.py')):compile(p.read_bytes(),str(p),'exec')
 passed('all-candidate-python-compile-without-execution')
 capture=json.loads((HERE/'SOURCE-CAPTURE.json').read_bytes());reference=HERE/'snapshot_m5_wip_workspace_twentyfourth_candidate.py';ref=reference.read_bytes();assert len(ref)==capture['source']['bytes'] and sha(ref)==capture['source']['sha256']==capture['candidate_reference']['sha256'];assert capture['copy_time_exact_equality']
 passed('exact-live-copy-time-source-lock',bytes=len(ref),sha256=sha(ref),never_claimed_future_runtime_hash=True)
 checker=load(HERE/'check_bindings_and_scope.py','candidate24_checker')
 live=Path('[historical staging path omitted]');live_raw=live.read_bytes()
 for predecessor in [W/'twentyfirst-backup-prep/snapshot_m5_wip_workspace_twentyfirst_candidate.py',W/'twentysecond-backup-prep/snapshot_m5_wip_workspace_twentysecond_candidate.py',OLD/'snapshot_m5_wip_workspace_twentythird_candidate.py',reference]:
  checker.verify_scope_subset(live,predecessor)
 assert live.read_bytes()==live_raw
 passed('live-functions-and-inherited21-22-23-24-exact-scope-subsets',observed_live_sha256=sha(live_raw),copy_reference_may_be_older_than_this_observation=True)
 oldallow=json.loads((OLD/'ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions'];allow=json.loads((HERE/'ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions'];assert len(oldallow)==21 and all(allow.get(k)==v for k,v in oldallow.items());assert (HERE/'INHERITED23-ROOT-ALLOWLIST.json').read_bytes()==(OLD/'ROOT-ALLOWLIST.json').read_bytes()
 passed('all-original21-allowlist-key-values-retained-no-omission')
 checktree=tree(HERE/'check_bindings_and_scope.py');mainnode=next(n for n in checktree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
 allowgate=next(n for n in mainnode.body if isinstance(n,ast.Assert) and n.msg and 'Only reviewed exact prep additions' in ast.unparse(n.msg))
 boundarykey='recovery-evidence/twentyfourth-backup-prep/ROOT-EXECUTION-BOUNDARY.json';execute(allowgate,{'approved':allow,'prep_keys':{boundarykey:allow[boundarykey]}});passed('exact-future-fixed-boundary-already-allowlisted')
 fourth='recovery-evidence/twentyfourth-backup-prep/CHECK-root-UNAPPROVED.json';rejects('future-literal-check-report-not-silently-allowed',lambda:execute(allowgate,{'approved':allow,'prep_keys':{fourth:str(HERE/'CHECK-root-UNAPPROVED.json')}}))
 rejects('whole-prep-tree-not-allowed',lambda:execute(allowgate,{'approved':allow,'prep_keys':{'recovery-evidence/twentyfourth-backup-prep':str(HERE)}}))
 pending=json.loads((HERE/'inputs-twentythird-known-six.pending.json').read_bytes());rows=pending['archives'];assert len(rows)==7 and not (HERE/'inputs-twentythird-plus-eight.json').exists()
 countgate=next(n for n in tree(HERE/'consolidate_m5_wip_twentyfourth_20261101.py').body if isinstance(n,ast.Assert) and ast.unparse(n.test)=='len(input_rows) == 9')
 rejects('known-six-not-executable',lambda:execute(countgate,{'input_rows':rows}));execute(countgate,{'input_rows':[None]*9});passed('exact-base-plus-eight-count-accepts-nine-only')
 for count in (8,10):rejects('reject-input-count-'+str(count),lambda count=count:execute(countgate,{'input_rows':[None]*count}))
 b=json.loads((HERE/'ROOT-EXECUTION-BOUNDARY.pending.json').read_bytes());assert all(b[k] is None for k in ('target','tree','drafts','paragraphs','produced','input_config_sha256','runtime_snapshot_sha256','last_backed_up_head'));assert not (HERE/'ROOT-EXECUTION-BOUNDARY.json').exists();passed('root-future-boundary-not-invented')
 # Exact hash assertions accept only root-bound bytes; no Git or payload needed.
 rawgate=next(n for n in mainnode.body if isinstance(n,ast.Assert) and ast.unparse(n.test).startswith('sha(raw) =='))
 fake=b'final-nine-actual-inputs-json';fixed={'input_config_sha256':sha(fake)};args=SimpleNamespace(target='1'*40)
 execute(rawgate,{'sha':sha,'raw':fake,'boundary':fixed,'args':args});passed('exact-future-input-config-hash-accepts')
 rejects('stale-future-input-config-hash-rejects',lambda:execute(rawgate,{'sha':sha,'raw':fake+b'changed','boundary':fixed,'args':args}))
 runtimegate=next(n for n in mainnode.body if isinstance(n,ast.If) and 'Live collector differs from root-fixed exact execution hash' in ast.unparse(n))
 execute(runtimegate,{'args':args,'sha':sha,'snapshot_raw':fake,'boundary':{'runtime_snapshot_sha256':sha(fake)}});passed('exact-future-runtime-collector-hash-accepts')
 rejects('later-live-mutation-requires-refreeze-not-old-reference',lambda:execute(runtimegate,{'args':args,'sha':sha,'snapshot_raw':fake+b'changed','boundary':{'runtime_snapshot_sha256':sha(fake)}}))
 # Tiny actual known-delta metadata/whole bytes only; no base payload/full bodies.
 manifest=Path(rows[0]['path']+'.complete.transport.json').read_bytes();assert len(manifest)==2241 and sha(manifest)==checker.COMPLETED_SHA256
 transport=load(HERE/'archive_transport.py','candidate24_transport');logical=transport.validate_manifest(json.loads(manifest))['logical_archive'];assert logical['sha256']==rows[0]['sha256'] and logical['bytes']==rows[0]['bytes']
 for ix,row in enumerate(rows[1:],1):
  p=Path(row['path']);raw=p.read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
  with tarfile.open(p,'r:gz') as t:meta=json.load(t.extractfile('RESTORE-WIP.json'))
  assert meta['required_wip_base']==rows[0]['drive_id'] and meta['required_wip_deltas']==[r['drive_id'] for r in rows[1:ix]];assert meta['base_transport_manifest']['manifest_sha256']==sha(manifest)
 passed('known-six-actual-small-delta-whole-hashes-and-lineage',whole_delta_bytes=sum(r['bytes'] for r in rows[1:]),base_payload_not_rehashed_or_extracted=True,remote_statements_inherited_not_newly_verified=True)
 for r in b['actual_receipt_locks']:
  raw=Path(r['path']).read_bytes();assert len(raw)==r['bytes'] and sha(raw)==r['sha256']
 passed('seven-exact-root-receipt-locks')
 # Capacity remains bound to final nine inputs; original formula and fallback loop.
 oldobs=next(n for n in tree(OLD/'check_capacity.py').body if isinstance(n,ast.FunctionDef) and n.name=='observe');newobs=next(n for n in tree(HERE/'check_capacity.py').body if isinstance(n,ast.FunctionDef) and n.name=='observe')
 getloop=lambda n:next(x for x in n.body if isinstance(x,ast.For) and ast.unparse(x.iter)=='paths');assert dump(getloop(oldobs))==dump(getloop(newobs));passed('capacity-existing-historical-budget-loop-unchanged-no-delete')
 assert (transport.LIMIT,transport.PART_BYTES)==(33554432,16777216);passed('production32MiB-threshold16MiB-parts-unchanged')
 report={'candidate_only':True,'case_count':len(cases),'cases':cases,'passed':True,'scope':'Narrow24 parameter/source/allowlist/hash-boundary tests only. Prior23 complete suites retained by exact evidence locks, not rerun or claimed as new24 actual restoration.','no_real_backup_restore_upload_delete_default_switch_or_formal_boundary':True}
 with a.report.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps({'report':str(a.report),'cases':len(cases),'passed':True}))
if __name__=='__main__':main()
