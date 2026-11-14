"""Independent, bounded fixtures and read-only archive/source checks only."""
from pathlib import Path, PurePosixPath
import ast, copy, hashlib, importlib.util, io, json, os, subprocess, sys, tarfile

AUDIT=Path(__file__).resolve().parent
WORKSPACE=AUDIT.parent
PREP=WORKSPACE/'twenty-third-backup-prep'
ENV={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
ENV.update(PYTHONDONTWRITEBYTECODE='1',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_OPTIONAL_LOCKS='0')
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,obj):
 with p.open('x') as f:json.dump(obj,f,indent=2);f.write('\n')
def module(name):
 s=importlib.util.spec_from_file_location('independent_'+name,PREP/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def source_locks():
 data=json.loads((PREP/'SHA256SUMS.json').read_bytes());records=[]
 for row in data['files']:
  b=(PREP/row['path']).read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'];records.append(row)
 same=[]
 for base in ('build_m5_cumulative','consolidate_m5_wip','verify-cumulative','verify_consolidated_wip'):
  sep='-' if base=='verify-cumulative' else '_'
  old=WORKSPACE/'twentysecond-backup-prep'/(base+sep+'twentysecond'+sep+'20261101.py')
  new=PREP/(base+sep+'twentythird'+sep+'20261101.py')
  expected=old.read_text().replace('twentysecond','twentythird').replace('Twentysecond','Twentythird')
  if base=='consolidate_m5_wip':expected=expected.replace('five actual post21 deltas','eight actual post22 deltas').replace('len(input_rows)==6','len(input_rows)==9')
  assert expected==new.read_text(),new.name;same.append(new.name)
 for name in ('archive_transport.py','audit_wip_input_preservation.py'):
  assert (PREP/name).read_bytes()==(WORKSPACE/'twentysecond-backup-prep'/name).read_bytes()
 return {'candidate_SHA256SUMS_bytes':(PREP/'SHA256SUMS.json').stat().st_size,'candidate_SHA256SUMS_sha256':sha((PREP/'SHA256SUMS.json').read_bytes()),'all_locks_verified':records,'whole_source_exact_after_only_declared_round_count_labels':same,'byte_identical_transport_and_preservation_auditor':True}

def authoritative_inputs():
 preservation=module('audit_wip_input_preservation');config=json.loads((PREP/'inputs-twentysecond-plus-eight.json').read_bytes());hist={};latest={};refs={};instances=0;rows=[]
 for row in config['archives']:
  meta,members,_=preservation.verified_tar(Path(row['path']),row['sha256'],row['bytes'])
  instances+=len(members)
  for name,value in members.items():hist.setdefault(name,set()).add(value);latest[name]=value
  for ref in meta.get('necessary_git_inputs',[]):
   key=ref['commit_oid'],ref['path'];assert key not in refs or refs[key]==ref;refs[key]=ref
  rows.append({'path':row['path'],'whole_hash_and_all_member_hashes_verified':True,'members':len(members)})
 repo=WORKSPACE/'immortal-defiance-translation';head=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],env=ENV).decode().strip()
 for ref in refs.values():
  commit=ref['commit_oid'];path=ref['path'];assert not PurePosixPath(path).is_absolute() and '..' not in path.split('/')
  subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',commit,head],env=ENV,check=True)
  b=subprocess.check_output(['git','-C',str(repo),'show',commit+':'+path],env=ENV)
  oid=subprocess.check_output(['git','-C',str(repo),'rev-parse',commit+':'+path],env=ENV).decode().strip()
  assert len(b)==ref['bytes'] and sha(b)==ref['sha256'].lower() and oid==ref['git_blob_oid']
 return {'archives':rows,'all_old_member_instances_independently_rehashed':instances,'unique_old_paths':len(hist),'distinct_path_hash_byte_versions':sum(len(v) for v in hist.values()),'historical_git_ref_bodies_independently_verified':len(refs),'observed_HEAD_for_ancestry_only_not_execution_boundary':head,'no_extraction_or_large_copy':True}

def extraction_cases():
 d=AUDIT/'adversarial-fixtures';d.mkdir();seed=AUDIT/'small-fixtures/git-and-wip';base=json.loads((seed/'pure-summary.json').read_bytes());meta0=json.loads((seed/'pure-expanded/RESTORE-WIP.json').read_bytes());git=seed/'synthetic.git';results=[]
 for label,name,kind,extra in [
  ('parent-traversal','../escape','file',{}),('absolute-path',str(d/'escape'),'file',{}),
  ('empty-component','a//b','file',{}),('dot-component','a/./b','file',{}),('parent-component','a/../b','file',{}),
  ('symlink','bad','symlink',{}),('hardlink','bad','hardlink',{}),('directory','bad','directory',{}),
  ('duplicate-member','bad','duplicate',{}),('unlisted-member','bad','unlisted',{}),
  ('member-size-mismatch','bad','file',{'bytes':99}),('member-hash-mismatch','bad','file',{'sha256':'0'*64}),
  ('old-archive-dependency','bad','file',{'old_dependency':True}),('wrong-manifest-lock','bad','file',{'manifest_lock':True}),
 ]:
  case=d/label;case.mkdir();meta=copy.deepcopy(meta0);meta['files']=[{'path':name,'bytes':1,'sha256':sha(b'x'),'provenance':{'kind':'synthetic-audit'}}];meta['necessary_git_inputs']=[]
  meta['files'][0].update({k:v for k,v in extra.items() if k in ('bytes','sha256')})
  if extra.get('old_dependency'):meta['required_wip_base']='old-forbidden-restore-input'
  archive=case/'bad.tar.gz';raw=json.dumps(meta).encode()
  with tarfile.open(archive,'x:gz') as t:
   ti=tarfile.TarInfo(name);ti.size=1
   if kind=='symlink':ti.type=tarfile.SYMTYPE;ti.linkname='../escape';ti.size=0
   elif kind=='hardlink':ti.type=tarfile.LNKTYPE;ti.linkname='RESTORE-WIP.json';ti.size=0
   elif kind=='directory':ti.type=tarfile.DIRTYPE;ti.size=0
   t.addfile(ti,io.BytesIO(b'x') if ti.isfile() else None)
   if kind=='duplicate':t.addfile(ti,io.BytesIO(b'x'))
   if kind=='unlisted':
    ti=tarfile.TarInfo('unlisted');ti.size=1;t.addfile(ti,io.BytesIO(b'x'))
   ti=tarfile.TarInfo('RESTORE-WIP.json');ti.size=len(raw);t.addfile(ti,io.BytesIO(raw))
  summary={**base,'path':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive.read_bytes()),'manifest_sha256':'0'*64 if extra.get('manifest_lock') else sha(raw)};save(case/'summary.json',summary)
  run=subprocess.run([sys.executable,str(PREP/'verify_consolidated_wip_twentythird_20261101.py'),'--summary',str(case/'summary.json'),'--dest',str(case/'expanded'),'--git-dir',str(git),'--report',str(case/'should-not-exist.json')],env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  assert run.returncode!=0 and not (case/'should-not-exist.json').exists(),label
  assert not (d/'escape').exists() and not (case/'escape').exists(),label
  results.append({'case':label,'rejected':True,'exit_code':run.returncode,'no_success_report':True,'last_error':run.stderr.decode().splitlines()[-1][:200]})
 return results

if __name__=='__main__':
 result={'source_locks':source_locks(),'authoritative_inputs':authoritative_inputs(),'adversarial_extraction':extraction_cases(),'scope':'Independent technical audit only, no actual standalone23 build/upload/large restore/deletion/default change.'};save(AUDIT/'ADVERSARIAL.json',result);print(json.dumps({'passed':True,'member_instances':result['authoritative_inputs']['all_old_member_instances_independently_rehashed'],'refs':result['authoritative_inputs']['historical_git_ref_bodies_independently_verified'],'extraction_cases':len(result['adversarial_extraction'])}))
