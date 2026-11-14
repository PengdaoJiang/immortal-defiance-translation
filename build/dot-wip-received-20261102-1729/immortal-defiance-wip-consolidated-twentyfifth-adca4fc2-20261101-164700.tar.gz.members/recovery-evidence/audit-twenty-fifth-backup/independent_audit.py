"""Independent bounded original25 candidate audit; writes only this new audit directory.
Never constructs/restores actual25 or reads full/LFS/old standalone WIP bodies.
"""
from pathlib import Path
from types import SimpleNamespace
import ast,copy,datetime,hashlib,importlib.util,json,os,re,subprocess,sys,tarfile
sys.dont_write_bytecode=True
A=Path(__file__).resolve().parent;W=A.parent;P=W/'twenty-fifth-backup-prep';OLD=W/'twenty-fourth-backup-prep'
C=[]
def sha(b):return hashlib.sha256(b).hexdigest()
def lock(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def record(name,**kw):C.append({'case':name,'passed':True,**kw})
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def exe(n,e):exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(n)],type_ignores=[])),'<exact-original25-AST>','exec'),e)
def reject(name,fn):
 try:fn()
 except (AssertionError,ValueError,FileNotFoundError,KeyError,TypeError):record(name,expected_rejection=True)
 else:raise AssertionError('Unexpected acceptance: '+name)
def tree(p):return ast.parse(p.read_bytes())
def check_rows(rows,base):
 for row in rows:
  p=Path(row['path']);p=p if p.is_absolute() else base/p;got=lock(p)
  assert got['bytes']==row['bytes'] and got['sha256']==row['sha256'],p
 return len(rows)
def main():
 expected={'bytes':8893,'sha256':'c5d0a1901a0e616a827f4863ac22623f6b01cc40be2d578b6a44d540de9d7206'}
 original=lock(P/'SHA256SUMS.json');assert all(original[k]==v for k,v in expected.items())
 rows=json.loads((P/'SHA256SUMS.json').read_bytes())['files'];assert check_rows(rows,P)==50
 inherited=json.loads((P/'INHERITED24-EVIDENCE-LOCKS.json').read_bytes())['files'];check_rows(inherited,W)
 oldexec=json.loads((OLD/'EXECUTION-SHA256SUMS.json').read_bytes())['files'];check_rows(oldexec,OLD)
 transitive=json.loads((OLD/'INHERITED23-EVIDENCE-LOCKS.json').read_bytes())['files'];check_rows(transitive,W)
 record('all-original50-and-inherited24-execution-and-transitive23-locks',candidate_entries=len(rows),inherited24=len(inherited),old_execution=len(oldexec),transitive23=len(transitive),candidate_sha256sums=original)
 for n in ['build_m5_cumulative_twentyfourth_20261101.py','consolidate_m5_wip_twentyfourth_20261101.py','verify-cumulative-twentyfourth-20261101.py','verify_consolidated_wip_twentyfourth_20261101.py']:
  assert (P/n.replace('twentyfourth','twentyfifth')).read_bytes()==(OLD/n).read_bytes().replace(b'twentyfourth',b'twentyfifth').replace(b'Twentyfourth',b'Twentyfifth').replace(b'post23',b'post24');record('exact-whole-source-label-only-'+n)
 for n in ['archive_transport.py','audit_wip_input_preservation.py','test_preflight_gates.py']:
  assert (P/n).read_bytes()==(OLD/n).read_bytes();record('byte-identical-'+n)
 for p in P.glob('*.py'):compile(p.read_bytes(),str(p),'exec')
 record('all-P-python-compiles-no-production-execution')
 for file,count in [('RETAINED-SMALL-DELTA-TESTS.json',39),('RETAINED-PREFLIGHT-GATES.json',5),('RETAINED-TINY-TRANSPORT-TESTS.json',12)]:
  obj=json.loads((A/file).read_bytes());assert obj['case_count']==count and all(x['passed'] for x in obj['cases']);record('independently-replayed-'+file,retained_case_count=count,report=lock(A/file))
 tiny=P/'tiny-fixture-20261101-1546';tinyfiles=[p for p in tiny.rglob('*') if p.is_file()];assert len(tinyfiles)==20 and sum(p.stat().st_size for p in tinyfiles)==9463
 record('independent-retained-original20-tiny-files-total9463',bytes=9463,original_tiny_not_deployed=True)
 ref=P/'snapshot_m5_wip_workspace_twentyfifth_candidate.py';live=Path('[historical staging path omitted]');raw=live.read_bytes();refraw=ref.read_bytes();checker=load(P/'check_bindings_and_scope.py','independent_checker25');m,r=checker.verify_scope_subset(live,ref)
 refs=[W/'twentyfirst-backup-prep/snapshot_m5_wip_workspace_twentyfirst_candidate.py',W/'twentysecond-backup-prep/snapshot_m5_wip_workspace_twentysecond_candidate.py',W/'twenty-third-backup-prep/snapshot_m5_wip_workspace_twentythird_candidate.py',OLD/'snapshot_m5_wip_workspace_twentyfourth_candidate.py',ref]
 for rr in refs:checker.verify_scope_subset(live,rr)
 def policy(t):
  return [ast.dump(n,include_attributes=False) for n in t.body if not (isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id in ('RECOVERY_DIRS','RECOVERY_FILES','NEW_BASE','NEW_BASE_ID','NEW_BASE_SHA') for x in n.targets))]
 for rr in refs:assert policy(tree(rr))==policy(ast.parse(raw)),rr
 record('inherited21-22-23-24-25-scope-function-and-nonmap-security-policy',exact1619_disposition=checker.SCOPE_CORRECTIONS)
 for pp in [*refs,live]:
  for n in tree(pp).body:
   if isinstance(n,ast.Assign) and isinstance(n.value,ast.Dict) and any(isinstance(x,ast.Name) and x.id in ('RECOVERY_DIRS','RECOVERY_FILES') for x in n.targets):
    keys=[ast.literal_eval(k) for k in n.value.keys];assert len(keys)==len(set(keys))
 record('all-inherited-and-live-literal-maps-no-duplicates')
 for key,p in m.RECOVERY_DIRS.items():
  assert p.is_absolute() and p not in [W,P,A,W/'backups',Path('[historical staging path omitted]'),W/'immortal-defiance-translation'] and not p.is_symlink() and p.resolve()==p.absolute()
  assert not p.is_relative_to(P) and not p.is_relative_to(A) and 'fixture' not in str(p)
 selection=m.selected_files();assert all(m.allowed_source(p) for p in selection.values());assert not any(p.is_relative_to(P) or p.is_relative_to(A) for p in m.RECOVERY_DIRS.values());live_changed_during_enumeration=(live.read_bytes()!=raw)
 for bad in [Path('[historical staging path omitted]'),Path('[historical staging path omitted]'),W/'.codex/config',W/'.git/config']:
  assert not m.allowed_source(bad)
 missing_roots=[{'key':k,'path':str(p)} for k,p in m.RECOVERY_DIRS.items() if not p.is_dir()]
 record('observed-finite-live-selection-security',selected_files=len(selection),roots=len(m.RECOVERY_DIRS),exact_files=len(m.RECOVERY_FILES),missing_roots_observation_not_invented_restored=missing_roots,live={'bytes':len(raw),'sha256':sha(raw)},not_future_runtime_lock=True,live_changed_during_enumeration=live_changed_during_enumeration)
 allow=json.loads((P/'ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions'];oldallow=json.loads((OLD/'ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions'];auditallow=json.loads((W/'audit-twenty-fourth-backup/ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions']
 assert len(allow)==89 and len(oldallow)==45 and len(auditallow)==7 and all(allow[k]==v for k,v in oldallow.items()) and all(allow[k]==v for k,v in auditallow.items())
 for k,v in allow.items():assert not any(c in k+v for c in '*?[]') and Path(v).is_absolute() and Path(v)!=Path(v).parent
 assert (P/'INHERITED24-ROOT-ALLOWLIST.json').read_bytes()==(OLD/'ROOT-ALLOWLIST.json').read_bytes()
 final24keys=['recovery-evidence/audit-twenty-fourth-backup/ROOT-FINAL-BINDINGS-AUDIT.'+s for s in ['md','json']];assert all(k in allow for k in final24keys)
 src=tree(P/'consolidate_m5_wip_twentyfifth_20261101.py');names=ast.literal_eval(next(n.value for n in src.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BACKUP_SOURCE_NAMES' for t in n.targets)))
 assert len(names)==7 and all(allow['tools/backup/'+n]==str(P/n) and (P/n).is_file() for n in names)
 missing_allow=[{'key':k,'path':v} for k,v in allow.items() if not Path(v).exists()];assert len(missing_allow)==4
 record('89-exact-pairs-45old-plus9audit-plus35new-and7runtime',missing_future_files=missing_allow,seven_runtime_names=list(names))
 mainnode=next(n for n in tree(P/'check_bindings_and_scope.py').body if isinstance(n,ast.FunctionDef) and n.name=='main')
 find=lambda substr:next(n for n in mainnode.body if substr in ast.unparse(n))
 allfive=next(n for n in mainnode.body if isinstance(n,ast.Assert) and n.msg and 'Supply all five' in ast.unparse(n.msg))
 for name,val in [('none',[None]*5),('all',['1'*40,'2'*40,3,4,5])]:exe(allfive,{'formal':val});record('all-five-'+name)
 reject('partial-five-arguments-rejected',lambda:exe(allfive,{'formal':['1'*40,None,3,4,5]}))
 args=SimpleNamespace(target='1'*40,tree='2'*40,drafts=3,paragraphs=4,produced=5);b={k:getattr(args,k) for k in ['target','tree','drafts','paragraphs','produced']};b['state']='ROOT_CONFIRMED_FIXED_EXECUTION_BOUNDARY'
 bgate=next(n for n in mainnode.body if isinstance(n,ast.If) and any(isinstance(x,ast.Assert) and 'Root must create exact fixed-boundary file' in ast.unparse(x) for x in n.body))
 exe(bgate,{'args':args,'boundary':b});record('all-five-fixed-boundary-exact-AST-acceptance')
 for k in ['target','tree','drafts','paragraphs','produced']:reject('mismatch-boundary-'+k,lambda k=k:exe(bgate,{'args':args,'boundary':{**b,k:'different'}}))
 pending=json.loads((P/'ROOT-EXECUTION-BOUNDARY.pending.json').read_bytes());reject('actual-pending25-cannot-pass-formal',lambda:exe(bgate,{'args':args,'boundary':pending}))
 formal=next(n for n in mainnode.body if isinstance(n,ast.If) and 're.fullmatch' in ast.unparse(n));hashgate=next(n for n in formal.body if isinstance(n,ast.Assert) and 'input_config_sha256' in ast.unparse(n))
 good={'input_config_sha256':'a'*64,'runtime_snapshot_sha256':'b'*64};exe(hashgate,{'re':re,'boundary':good});record('exact64hex-config-runtime-hash-formats')
 for k in good:
  for label,v in [('null',None),('short','a'*63),('nonhex','g'*64)]:reject('malformed-'+k+'-'+label,lambda k=k,v=v:exe(hashgate,{'re':re,'boundary':{**good,k:v}}))
 equal=next(n for n in formal.body if isinstance(n,ast.Assert) and n.msg and 'Last backed-up HEAD' in ast.unparse(n.msg));reject('same-last-backed-up-head-reject',lambda:exe(equal,{'args':args,'boundary':{'last_backed_up_head':args.target}}))
 agate=next(n for n in mainnode.body if isinstance(n,ast.Assert) and n.msg and 'Only reviewed exact prep additions' in ast.unparse(n.msg))
 for f in ['CHECK-root-UNAPPROVED.json','CAPACITY-root-UNAPPROVED.json','third.json']:
  key='recovery-evidence/twentyfifth-backup-prep/'+f;reject('unapproved-exact-'+f,lambda key=key,f=f:exe(agate,{'approved':allow,'prep_keys':{key:str(P/f)}}))
 reject('whole-prep-not-allowlisted',lambda:exe(agate,{'approved':allow,'prep_keys':{'recovery-evidence/twentyfifth-backup-prep':str(P)}}))
 cap=next(n for n in tree(P/'check_capacity.py').body if isinstance(n,ast.FunctionDef) and n.name=='observe');capcount=next(n for n in cap.body if isinstance(n,ast.Assert) and 'Final actual' in ast.unparse(n))
 for count in [6,8,10]:reject('capacity-count-'+str(count),lambda count=count:exe(capcount,{'config':{'archives':[None]*count}}))
 exe(capcount,{'config':{'archives':[None]*9}});record('capacity-count-nine-only')
 # Whole/member/receipt audit from independent direct tar reads; base body never opened.
 inputs=json.loads((P/'inputs-twentyfourth-known-five.pending.json').read_bytes())['archives'];whole=members=payloads=0;inputproof=[]
 transport=load(P/'archive_transport.py','independent25_transport');cm=Path(inputs[0]['path']+'.complete.transport.json');cmb=cm.read_bytes();assert len(cmb)==2500 and sha(cmb)==checker.COMPLETED_SHA256;meta=transport.validate_manifest(json.loads(cmb));assert meta['logical_archive']=={'name':Path(inputs[0]['path']).name,'bytes':inputs[0]['bytes'],'sha256':inputs[0]['sha256']};assert all(x['drive_id'] for x in meta['transport_files']) and inputs[0]['drive_id'] not in [x['drive_id'] for x in meta['transport_files']]
 for ix,row in enumerate(inputs[1:],1):
  p=Path(row['path']);blob=p.read_bytes();assert len(blob)==row['bytes'] and sha(blob)==row['sha256'];whole+=len(blob)
  with tarfile.open(p,'r:gz') as t:
   ms=t.getmembers();assert len(ms)==len({m.name for m in ms});md=json.load(t.extractfile('RESTORE-WIP.json'));records={x['path']:x for x in md['files']};assert len(records)==len(md['files']) and {m.name for m in ms}==set(records)|{'RESTORE-WIP.json'}
   assert md['required_wip_base']==inputs[0]['drive_id'] and md['required_wip_deltas']==[z['drive_id'] for z in inputs[1:ix]] and md['required_wip_base_locator_kind']=='archive-transport-manifest-v1'
   bt=md['base_transport_manifest'];assert bt['drive_id']==inputs[0]['drive_id'] and bt['manifest_bytes']==len(cmb) and bt['manifest_sha256']==sha(cmb) and bt['logical_archive']==meta['logical_archive']
   assert len(md['parent_archives'])==ix
   for parent,prior in zip(md['parent_archives'],inputs[:ix]):
    assert all(parent[k]==prior[k] for k in ['drive_id','drive_locator_kind','bytes','sha256']) and parent['path'] in [prior['path'],os.path.relpath(prior['path'],W/'immortal-defiance-translation')]
   for mm in ms:
    assert mm.isfile() and not mm.issym() and not mm.islnk() and not mm.name.startswith('/') and all(z not in ['','.','..'] for z in mm.name.split('/')) and '\\' not in mm.name
    if mm.name=='RESTORE-WIP.json':continue
    data=t.extractfile(mm).read();rr=records[mm.name];assert len(data)==rr['bytes'] and sha(data)==rr['sha256'].lower();members+=1;payloads+=len(data)
  receipt=Path(pending['actual_receipt_locks'][ix]['path']).read_text();assert all(x in receipt for x in [row['drive_id'],row['sha256'],str(row['bytes']),p.name,md['formal_base']])
  inputproof.append({'archive':p.name,'bytes':len(blob),'sha256':sha(blob),'members':len(records),'formal_base':md['formal_base'],'receipt_identity_matches':True})
 assert (whole,members,payloads)==(2065516,456,7291428);check_rows(pending['actual_receipt_locks'],W)
 record('five-actual-small-wholes-all456-members-and6-receipts-independent',compressed_bytes=whole,member_instances=members,member_bytes=payloads,per_input=inputproof,base_body_not_opened=True,remote_statements_inherited_only=True)
 # Independent additional tiny transport rejection layers; no production constants or files changed.
 root=A/'transport-adversarial';root.mkdir();transport.LIMIT,transport.PART_BYTES=64,32
 source=root/'archive.bundle';source.write_bytes(bytes(range(95)));manifest=root/'archive.bundle.transport.json';transport.prepare(source,manifest);goodmeta=json.loads(manifest.read_bytes())
 def save(name,obj):
  q=root/name;q.write_text(json.dumps(obj,indent=2)+'\n');return q
 badwhole=copy.deepcopy(goodmeta);badwhole['logical_archive']['sha256']='0'*64;q=save('whole-hash-mismatch.json',badwhole);reject('transport-individual-parts-good-whole-hash-bad',lambda:transport.verify(q,sha(q.read_bytes())))
 badpart=copy.deepcopy(goodmeta);badpart['transport_files'][0]['sha256']='0'*64;q2=save('part-hash-mismatch.json',badpart);reject('transport-part-hash-bad-even-whole-lock-present',lambda:transport.verify(q2,sha(q2.read_bytes())))
 length=copy.deepcopy(goodmeta);length['transport_files'][0]['bytes']-=1;reject('transport-part-length-noncanonical',lambda:transport.validate_manifest(length))
 duplicate=copy.deepcopy(goodmeta)
 for row in duplicate['transport_files']:row['drive_id']='same-id'
 reject('transport-duplicate-remote-IDs',lambda:transport.validate_manifest(duplicate))
 traversal=copy.deepcopy(goodmeta);traversal['logical_archive']['name']='../archive.bundle';reject('transport-name-traversal',lambda:transport.validate_manifest(traversal))
 transport.LIMIT,transport.PART_BYTES=33554432,16777216;assert (transport.LIMIT,transport.PART_BYTES)==(33554432,16777216)
 record('adversarial-constants-restored-source-unchanged',tiny_new_payload_bytes=95)
 # Explicitly reproduce the real original hole without creating future production files.
 key='recovery-evidence/twentyfifth-backup-prep/EXECUTION-SHA256SUMS.json';m.RECOVERY_FILES[key]=P/'EXECUTION-SHA256SUMS.json';assert not (P/'EXECUTION-SHA256SUMS.json').exists();assert key not in m.selected_files();exe(agate,{'approved':allow,'prep_keys':{}})
 record('CONFIRMED_ORIGINAL_DEFECT_missing-approved-execution-file-not-required',defect_reproduced=True,acceptance_not_a_safety_pass=True,evidence=lock(A/'MISSING-SCOPE-PROBE.json'))
 # README help and shell syntax only, no production recipes.
 env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
 for name in ['test_delta_scope.py','test_preflight_gates.py','test_tiny_transport.py','check_bindings_and_scope.py','check_capacity.py',*names]:
  if name=='archive_transport.py':continue
  subprocess.run([sys.executable,str(P/name),'--help'],env=env,capture_output=True,check=True)
 for sub in ['prepare','verify','assemble']:subprocess.run([sys.executable,str(P/'archive_transport.py'),sub,'--help'],env=env,capture_output=True,check=True)
 blocks=re.findall(r'```sh\n(.*?)```',(P/'README.md').read_text(),re.S)
 for block in blocks:subprocess.run(['bash','-n'],input=block,text=True,capture_output=True,check=True)
 record('all-readme-shell-syntax-and-actual-program-help',shell_blocks=len(blocks),production_not_run=True)
 # No pending gate may be called a genuine PASS: isolated imports, no fake final config.
 capmod=load(P/'check_capacity.py','independent25_capacity');reject('capacity-actual-pending-missing-final-config-rejects',capmod.observe)
 assert lock(P/'SHA256SUMS.json')==original;check_rows(rows,P)
 record('all50-original-files-rehashed-at-end-no-mutation')
 report={'status':'HOLD_ORIGINAL_CANDIDATE_MISSING_REQUIRED_EXECUTION_SCOPE_FAIL_OPEN','independent_task_id':'/root/audit_twenty_fifth_backup','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'case_count':len(C),'cases':C,'retained_cases_total':56,'original_candidate':original,'inherited24_lock_count':len(inherited),'all_original_files_unchanged':True,'live_observation':{'bytes':len(raw),'sha256':sha(raw),'future_runtime_not_fixed':True},'limits':'Original pending-only candidate. No actual25 backup, recovery, final config/formal boundary, final capacity/runtime, remote raw proof, deletion or formal repo/live mutation. Missing required file defect is reproduced, not passed as safe. Successor requires distinct retest.'}
 (A/'INDEPENDENT-RESULTS-original.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'report':str(A/'INDEPENDENT-RESULTS-original.json'),'cases':len(C),'retained_cases':56,'verdict':report['status']},indent=2))
if __name__=='__main__':main()
