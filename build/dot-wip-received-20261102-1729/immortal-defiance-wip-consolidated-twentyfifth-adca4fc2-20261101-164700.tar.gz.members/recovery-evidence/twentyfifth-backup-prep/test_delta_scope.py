"""Narrow candidate-only static/exact-AST tests; no real backup or restore."""
from pathlib import Path
from types import SimpleNamespace
import argparse,ast,hashlib,importlib.util,json,re,sys,tarfile
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;W=HERE.parent;OLD=W/'twenty-fourth-backup-prep'
def sha(b):return hashlib.sha256(b).hexdigest()
def tree(p):return ast.parse(p.read_bytes())
def dump(n):return ast.dump(n,include_attributes=False)
def execute(node,values):exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'<exact25-gate>','exec'),values)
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
 for name in ['build_m5_cumulative_twentyfourth_20261101.py','consolidate_m5_wip_twentyfourth_20261101.py','verify-cumulative-twentyfourth-20261101.py','verify_consolidated_wip_twentyfourth_20261101.py']:
  new=name.replace('twentyfourth','twentyfifth');old=(OLD/name).read_bytes();candidate=(HERE/new).read_bytes();assert candidate==old.replace(b'twentyfourth',b'twentyfifth').replace(b'Twentyfourth',b'Twentyfifth').replace(b'post23',b'post24')
  passed('whole-source-label-only-'+new,restore_verification_semantics_unchanged=True)
 for name in ['archive_transport.py','audit_wip_input_preservation.py','test_preflight_gates.py']:
  assert (HERE/name).read_bytes()==(OLD/name).read_bytes();passed('byte-identical-'+name)
 for p in sorted(HERE.glob('*.py')):compile(p.read_bytes(),str(p),'exec')
 passed('all-candidate-python-compile-without-execution')
 capture=json.loads((HERE/'SOURCE-CAPTURE.json').read_bytes());reference=HERE/'snapshot_m5_wip_workspace_twentyfifth_candidate.py';ref=reference.read_bytes();assert len(ref)==capture['source']['bytes'] and sha(ref)==capture['source']['sha256']==capture['candidate_reference']['sha256'];assert capture['copy_time_exact_equality']
 passed('exact-live-copy-time-source-lock',bytes=len(ref),sha256=sha(ref),never_claimed_future_runtime_hash=True)
 checker=load(HERE/'check_bindings_and_scope.py','candidate25_checker')
 live=Path('[historical staging path omitted]');live_raw=live.read_bytes()
 for predecessor in [W/'twentyfirst-backup-prep/snapshot_m5_wip_workspace_twentyfirst_candidate.py',W/'twentysecond-backup-prep/snapshot_m5_wip_workspace_twentysecond_candidate.py',W/'twenty-third-backup-prep/snapshot_m5_wip_workspace_twentythird_candidate.py',OLD/'snapshot_m5_wip_workspace_twentyfourth_candidate.py',reference]:
  checker.verify_scope_subset(live,predecessor)
 assert live.read_bytes()==live_raw
 passed('live-functions-and-inherited21-22-23-24-25-exact-scope-subsets',observed_live_sha256=sha(live_raw),copy_reference_may_be_older_than_this_observation=True)
 oldallow=json.loads((OLD/'ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions'];allow=json.loads((HERE/'ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions'];assert len(oldallow)==45 and all(allow.get(k)==v for k,v in oldallow.items());assert (HERE/'INHERITED24-ROOT-ALLOWLIST.json').read_bytes()==(OLD/'ROOT-ALLOWLIST.json').read_bytes()
 passed('all-effective45-allowlist-key-values-retained-no-omission')
 checktree=tree(HERE/'check_bindings_and_scope.py');mainnode=next(n for n in checktree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
 allowgate=next(n for n in mainnode.body if isinstance(n,ast.Assert) and n.msg and 'Only reviewed exact prep additions' in ast.unparse(n.msg))
 boundarykey='recovery-evidence/twentyfifth-backup-prep/ROOT-EXECUTION-BOUNDARY.json';execute(allowgate,{'approved':allow,'prep_keys':{boundarykey:allow[boundarykey]}});passed('exact-future-fixed-boundary-already-allowlisted')
 fourth='recovery-evidence/twentyfifth-backup-prep/CHECK-root-UNAPPROVED.json';rejects('future-literal-check-report-not-silently-allowed',lambda:execute(allowgate,{'approved':allow,'prep_keys':{fourth:str(HERE/'CHECK-root-UNAPPROVED.json')}}))
 rejects('whole-prep-tree-not-allowed',lambda:execute(allowgate,{'approved':allow,'prep_keys':{'recovery-evidence/twentyfifth-backup-prep':str(HERE)}}))
 pending=json.loads((HERE/'inputs-twentyfourth-known-five.pending.json').read_bytes());rows=pending['archives'];assert len(rows)==6 and not (HERE/'inputs-twentyfourth-plus-eight.json').exists()
 countgate=next(n for n in tree(HERE/'consolidate_m5_wip_twentyfifth_20261101.py').body if isinstance(n,ast.Assert) and ast.unparse(n.test)=='len(input_rows) == 9')
 rejects('known-five-not-executable',lambda:execute(countgate,{'input_rows':rows}));execute(countgate,{'input_rows':[None]*9});passed('exact-base-plus-eight-count-accepts-nine-only')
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
 manifest=Path(rows[0]['path']+'.complete.transport.json').read_bytes();assert len(manifest)==2500 and sha(manifest)==checker.COMPLETED_SHA256
 transport=load(HERE/'archive_transport.py','candidate25_transport');logical=transport.validate_manifest(json.loads(manifest))['logical_archive'];assert logical['sha256']==rows[0]['sha256'] and logical['bytes']==rows[0]['bytes']
 member_instances=member_bytes=0
 for ix,row in enumerate(rows[1:],1):
  p=Path(row['path']);raw=p.read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
  with tarfile.open(p,'r:gz') as t:meta=json.load(t.extractfile('RESTORE-WIP.json'))
  assert meta['required_wip_base']==rows[0]['drive_id'] and meta['required_wip_deltas']==[r['drive_id'] for r in rows[1:ix]];assert meta['base_transport_manifest']['manifest_sha256']==sha(manifest)
  assert len(meta['parent_archives'])==ix
  for parent,expected in zip(meta['parent_archives'],rows[:ix]):
   assert all(parent[k]==expected[k] for k in ('drive_id','drive_locator_kind','bytes','sha256'))
   assert parent['path'] in (expected['path'],__import__('os').path.relpath(expected['path'],W/'immortal-defiance-translation'))
  with tarfile.open(p,'r:gz') as t:
   ms=t.getmembers();expected={r['path']:r for r in meta['files']};assert len(ms)==len({m.name for m in ms}) and len(expected)==len(meta['files']) and {m.name for m in ms}==set(expected)|{'RESTORE-WIP.json'}
   for m in ms:
    assert m.isfile() and not m.issym() and not m.islnk()
    assert not m.name.startswith('/') and all(z not in ('','.','..') for z in m.name.split('/')) and '\\' not in m.name
    if m.name=='RESTORE-WIP.json':continue
    payload=t.extractfile(m).read();r=expected[m.name];assert len(payload)==r['bytes'] and sha(payload)==r['sha256'].lower();member_instances+=1;member_bytes+=len(payload)
 passed('known-five-actual-small-delta-whole-hashes-and-lineage',whole_delta_bytes=sum(r['bytes'] for r in rows[1:]),data_member_instances=member_instances,data_member_bytes=member_bytes,base_payload_not_rehashed_or_extracted=True,remote_statements_inherited_not_newly_verified=True)
 for r in b['actual_receipt_locks']:
  raw=Path(r['path']).read_bytes();assert len(raw)==r['bytes'] and sha(raw)==r['sha256']
 passed('six-exact-root-receipt-locks')
 # Non-map security/selection policy must remain exact; live root/file maps may grow.
 def nonmap(raw):
  return [ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if not (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('RECOVERY_DIRS','RECOVERY_FILES') for t in n.targets))]
 assert nonmap(live_raw)==nonmap(ref)
 passed('live-nonmap-global-security-and-selection-policy-unchanged')
 for field in ('RECOVERY_DIRS','RECOVERY_FILES'):
  d=next(n.value for n in ast.parse(ref).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==field for t in n.targets))
  ks=[ast.literal_eval(k) for k in d.keys];assert len(ks)==len(set(ks))
 passed('captured-root-file-literal-maps-no-duplicate-keys')
 for row in json.loads((HERE/'INHERITED24-EVIDENCE-LOCKS.json').read_bytes())['files']:
  z=Path(row['path']).read_bytes();assert len(z)==row['bytes'] and sha(z)==row['sha256']
 passed('all-exact-inherited24-engineering-independent-and-actual-proof-locks')
 amap=json.loads((W/'audit-twenty-fourth-backup/ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions']
 assert all(allow.get(k)==v for k,v in amap.items())
 passed('all-seven-compact24-audit-allowlist-pairs-retained')
 src=tree(HERE/'consolidate_m5_wip_twentyfifth_20261101.py')
 names=ast.literal_eval(next(n.value for n in src.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BACKUP_SOURCE_NAMES' for t in n.targets)))
 assert len(names)==7 and len(set(names))==7 and all((HERE/n).is_file() for n in names)
 keys={'tools/backup/'+n:str(HERE/n) for n in names}
 assert all(allow.get(k)==v for k,v in keys.items())
 execute(allowgate,{'approved':allow,'prep_keys':keys})
 passed('all-seven-finite-consolidator-sources-explicit-not-tree-scan',exact_names=list(names))
 rejects('unapproved-capacity-report-rejects',lambda:execute(allowgate,{'approved':allow,'prep_keys':{'recovery-evidence/twentyfifth-backup-prep/CAPACITY-root-UNAPPROVED.json':str(HERE/'CAPACITY-root-UNAPPROVED.json')}}))
 # Exact preservation loop: two differing historical versions remain, current stays,
 # and archive-date/name collision remains a hard failure rather than overwriting.
 prior_loop=next(n for n in src.body if isinstance(n,ast.For) and ast.unparse(n.iter)=='history.items()')
 def preserve(history,latest):
  values={'history':history,'latest':latest,'prior':{},'safe':lambda s:s,'re':re};execute(prior_loop,values);return values['prior']
 versions={'old1':{'origin':{'archive':'delta-20261101-1403.tar.gz'}},'old2':{'origin':{'archive':'delta-20261101-1429.tar.gz'}},'new':{'origin':{'kind':'live'}}}
 older=preserve({'candidate/P.md':versions},{'candidate/P.md':{'sha256':'new'}})
 assert set(older)=={'prior-wip/20261101-1403/candidate/P.md','prior-wip/20261101-1429/candidate/P.md'}
 passed('exact-history-loop-retains-every-distinct-same-path-old-byte-version')
 rejects('same-stamp-history-destination-collision-rejects-not-overwrite',lambda:preserve({'candidate/P.md':{**versions,'old3':{'origin':{'archive':'other-20261101-1403.tar.gz'}}}},{'candidate/P.md':{'sha256':'new'}}))
 refs_loop=next(n for n in src.body if isinstance(n,ast.For) and ast.unparse(n.iter)=='inherited_gitrefs.values()')
 historical=b'exact historical bytes';row={'commit_oid':'a'*40,'path':'data/pinned.json','bytes':len(historical),'sha256':sha(historical),'git_blob_oid':'b'*40}
 def verify_ref(row):
  out=[]
  def git(*args):
   if args[0]=='merge-base':return b''
   if args[0]=='show':return historical
   if args[0]=='rev-parse':return b'b'*40+b'\n'
   raise AssertionError(args)
  values={'inherited_gitrefs':{('a'*40,'data/pinned.json'):row},'re':re,'safe':lambda s:s,'git':git,'TARGET':'c'*40,'sha':sha,'gitrefs':out};execute(refs_loop,values);return out
 assert verify_ref(row)==[row];passed('exact-inherited-commit-path-blob-size-hash-read-loop-accepts')
 for key,val in [('bytes',999),('sha256','0'*64),('git_blob_oid','0'*40)]:rejects('historical-ref-'+key+'-mismatch-rejects',lambda key=key,val=val:verify_ref({**row,key:val}))
 # Capacity remains bound to final nine inputs; original formula and fallback loop.
 oldobs=next(n for n in tree(OLD/'check_capacity.py').body if isinstance(n,ast.FunctionDef) and n.name=='observe');newobs=next(n for n in tree(HERE/'check_capacity.py').body if isinstance(n,ast.FunctionDef) and n.name=='observe')
 getloop=lambda n:next(x for x in n.body if isinstance(x,ast.For) and ast.unparse(x.iter)=='paths');assert dump(getloop(oldobs))==dump(getloop(newobs));passed('capacity-existing-historical-budget-loop-unchanged-no-delete')
 assert (transport.LIMIT,transport.PART_BYTES)==(33554432,16777216);passed('production32MiB-threshold16MiB-parts-unchanged')
 report={'candidate_only':True,'case_count':len(cases),'cases':cases,'passed':True,'scope':'Narrow25 parameter/source/allowlist/hash-boundary tests only. Prior24 and inherited23 complete suites retained by exact evidence locks, not rerun or claimed as new25 actual restoration.','no_real_backup_restore_upload_delete_default_switch_or_formal_boundary':True}
 with a.report.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps({'report':str(a.report),'cases':len(cases),'passed':True}))
if __name__=='__main__':main()
