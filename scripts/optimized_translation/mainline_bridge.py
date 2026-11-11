"""Candidate thin Git authority bridge. No acceptance, publication or formal writes.

The native store remains a technical projection. Existing domain originals in an
explicit Git snapshot are the literary authority. A prepared delta is not an
approval and this module never resolves native pending as literary acceptance.
"""
import copy, hashlib, json, os, pathlib, re, subprocess, tempfile, time

OID=re.compile(r'[0-9a-f]{40}\Z')
UNIT=re.compile(r'SU-[0-9]{6}\Z')
FIELD=re.compile(r'/segments/(0|[1-9][0-9]*)/(en|notes)\Z')
AUTHORITY_PATHS={
 'M5_frozen_acceptance':'data/editorial/full-draft-approval.json',
 'M5_frozen_snapshot':'data/editorial/m5-full-draft-snapshot.json',
 'delivery_gate':'data/editorial/delivery-gate.json',
 'volume_packages':'data/editorial/translation-work-packages.json',
 'source_uncertainties':'data/editorial/m5/local-20261102/v13-2072-2079/recovery-SU2073-2074/local-source-issues.json',
 'continuation':'docs/workflow/continuation-20260919.md'}
class Rejected(ValueError):pass
def need(condition,message):
 if not condition:raise Rejected(message)
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def strict_json(raw):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,'duplicate JSON key');d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _: (_ for _ in ()).throw(Rejected('nonfinite JSON')))
def safe_path(path):
 need(type(path)is str and not path.startswith('/') and '\\'not in path and all(x not in ('','.','..') for x in path.split('/')),'project relative path')
 return path
def safe_git_env(index=None):
 env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
 env.update(GIT_NO_REPLACE_OBJECTS='1',GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,GIT_TERMINAL_PROMPT='0',GIT_OPTIONAL_LOCKS='0')
 if index is not None:env['GIT_INDEX_FILE']=str(index)
 return env
class Snapshot:
 def __init__(self,repo,commit,admission_path=None,admission_sha=None):
  need(type(commit)is str and OID.fullmatch(commit),'exact commit required')
  self.repo=pathlib.Path(repo).resolve();self.commit=commit;self.cache={};self.refs={};self.read_bytes=0;self.admitted={};self.admission_guards={}
  if admission_path is not None:
   raw=pathlib.Path(admission_path).read_bytes();need(type(admission_sha)is str and sha(raw)==admission_sha,'external admission identity')
   admitted=strict_json(raw);need(admitted['format']=='pinned-source-ranges/v1','source admission format')
   self.admitted={v['path']:v for v in admitted['files'].values()}
   self.admission_guards=admitted['guards']
   for path,oid in self.admission_guards.items():need(self.ref(path)==oid,'source basis changed since admission')
  need(self.git('cat-file','-t',commit).strip()==b'commit','commit object')
 def git(self,*args):
  p=subprocess.run(['git','-C',str(self.repo),*args],env=safe_git_env(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  need(p.returncode==0,'Git read failed: '+p.stderr.decode(errors='replace')[:300]);return p.stdout
 def ref(self,path):
  safe_path(path)
  if path not in self.refs:
   raw=self.git('ls-tree','-z',self.commit,'--',path).rstrip(b'\0');need(raw,'missing selected domain original: '+path)
   meta,name=raw.split(b'\t',1);mode,kind,oid=meta.decode().split();need(name.decode()==path and kind=='blob' and mode=='100644','plain tracked file')
   self.refs[path]=oid
  return self.refs[path]
 def _is_source_container(self,path):
  # Reuse the existing source route's paths; identical ordinary blobs stay ordinary.
  from scoped_source import SOURCE_FILES
  safe_path(path);return path in self.admitted or path in SOURCE_FILES.values()
 def read(self,path,*,source_admission=False):
  source=self._is_source_container(path)
  need(not source or source_admission is True,'whole source read forbidden; use authenticated scoped_source.read')
  need(not source_admission or (source and not self.admitted and not self.admission_guards),'explicit first source admission only')
  oid=self.ref(path)
  if oid not in self.cache:
   raw=self.git('cat-file','blob',oid);need(hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==oid,'Git content identity');self.cache[oid]=raw;self.read_bytes+=len(raw)
  return self.cache[oid]
 def doc(self,path):return strict_json(self.read(path))
 def evidence(self,path):
  if self._is_source_container(path):
   need(path in self.admitted and self.admission_guards,'explicit authenticated source admission is required')
   row=self.admitted[path];need(self.ref(path)==row['git_blob'],'admitted source version changed');return {'commit':self.commit,'path':path,'git_blob':row['git_blob'],'bytes':row['bytes'],'sha256':row['sha256']}
  raw=self.read(path);return {'commit':self.commit,'path':path,'git_blob':self.ref(path),'bytes':len(raw),'sha256':sha(raw)}
 def identity_ref(self,path):return {'commit':self.commit,'path':path,'git_blob':self.ref(path)}
 def verify(self,row):
  if self._is_source_container(row['path']):
   known=self.evidence(row['path']);need(type(row.get('bytes'))is int and known['bytes']==row['bytes'] and type(row.get('sha256'))is str and known['sha256']==row['sha256'].lower() and ('git_blob' not in row or row['git_blob']==known['git_blob']),'selected admitted input changed');return None
  raw=self.read(row['path']);need(len(raw)==row['bytes'] and sha(raw)==row['sha256'].lower(),'selected direct input changed: '+row['path']);return raw
 def unchanged_head(self):need(self.git('rev-parse','HEAD').strip().decode()==self.commit,'checkout advanced; prepare from current exact Git commit')

def literature_read(snapshot,unit,selected_role_locks=()):
 """Expose original facts without conflating M5, M6, role freeze or installation."""
 need(UNIT.fullmatch(unit),'unit ID')
 path='translation/en/units/'+unit+'.json';value=snapshot.doc(path)
 facts={}
 for name,path in AUTHORITY_PATHS.items():
  if name=='M5_frozen_snapshot':
   facts[name]={'evidence':snapshot.identity_ref(path),'value':'Immutable inherited snapshot. Not reread or revalidated by this query.'};continue
  facts[name]={'evidence':snapshot.evidence(path)}
  if path.endswith('.json'):
   d=snapshot.doc(path)
   facts[name]['value']=d if name in ('M5_frozen_acceptance','delivery_gate','volume_packages','source_uncertainties') else {'schema_version':d.get('schema_version'),'status':d.get('status'),'milestone_id':d.get('milestone_id')}
 roles=[{'evidence':snapshot.evidence(p),'value':snapshot.doc(p)} for p in selected_role_locks]
 return {'format':'mainline-literary-view/v1','commit':snapshot.commit,'current_unit':value,'unit_evidence':snapshot.evidence('translation/en/units/'+unit+'.json'),'literary_authority':facts,'selected_role_outputs':roles,'native_authority':'TECHNICAL_ONLY_UNKNOWN_DOES_NOT_OVERRIDE_DOMAIN_FACTS','new_literary_approval':False}

def collect_rows(value):
 """Only explicit rows in the already selected direct manifest, never recursion to old files."""
 if isinstance(value,dict):
  if {'path','bytes','sha256'}<=value.keys():yield value
  for x in value.values():yield from collect_rows(x)
 elif isinstance(value,list):
  for x in value:yield from collect_rows(x)

def prepare_existing_adjudication(snapshot,adjudication_lock):
 """Consume an existing final A's exact direct outputs, P/C roots and target bases.

 This does not decide whether A is correct, grant new acceptance, or recursively
 revalidate inherited literary history. The caller must select the actual final
 A through the project's existing single formal outlet.
 """
 need(snapshot.admission_guards,'explicit authenticated source admission is required')
 start=time.monotonic();a=snapshot.doc(adjudication_lock)
 need(a.get('status') in {'final-A-accepted-exact-candidate-with-stated-limits-ready-for-root-formal-reception','completed-final-literary-adjudication; exact selected candidate accepted; not installed'},'unsupported or unfinished adjudication disposition')
 ids=[a.get(x) for x in ('producer_task_id','counter_reviewer_task_id','adjudicator_task_id')]
 need(all(type(x)is str and x for x in ids) and len(set(ids))==3,'three actual distinct P/C/A IDs required')
 need(a.get('author_confirmation',{}).get('confirmed_by')==ids[2],'A author confirmation')
 need('outputs'in a and len(a['outputs'])>=3,'A outputs')
 for row in a['outputs']:snapshot.verify(row)
 inputs=[r for r in a['outputs'] if r['path'].endswith('/input-locks.json')];need(len(inputs)==1,'one direct A input lock')
 ai=snapshot.doc(inputs[0]['path'])
 current_edges=list(collect_rows(ai.get('source_inputs',[])))+list(collect_rows(ai.get('interfaces',[])))
 if 'existing_exact_dependency_index' in ai:
  dep=ai['existing_exact_dependency_index'];snapshot.verify(dep['manifest']);manifest=snapshot.doc(dep['manifest']['path'])
  need(dep['files_pointer']=='/files','supported explicit dependency selector')
  # Exact current source and adjacent interfaces only, not inherited literary history.
  for index in (5,14,67,68):current_edges.append(manifest['files'][index])
 for row in current_edges:snapshot.verify(row)
 chain=ai.get('complete_locked_P_C_chain',ai.get('current_P_C_chain',ai.get('current_pc_chain',ai.get('files'))))
 if chain is None:
  candidates=[v for k,v in ai.items() if isinstance(v,list) and 'chain' in k.lower()]
  need(len(candidates)==1,'explicit direct P/C chain required');chain=candidates[0]
 rows=list(collect_rows(chain));need(len(rows)>=8,'complete direct P/C artifacts required')
 for row in rows:snapshot.verify(row)
 role_locks=[snapshot.doc(r['path']) for r in rows if r['path'].endswith('/output-locks.json')]
 present={v.get('task_id',v.get('producer_task_id') if v.get('role')=='producer' else v.get('counter_reviewer_task_id')) for v in role_locks}
 need(ids[0] in present and ids[1] in present,'P/C locked identity correspondence')
 cand=a['candidate']
 if 'producer_delta_path'in cand:
  delta_path=cand['producer_delta_path'];need(sha(snapshot.read(delta_path))==cand['producer_delta_sha256'].lower(),'A exact delta identity')
  need(cand['changed_en_count']==1 and a['disposition']['extra_English_edits']==0 and a['disposition']['new_dependent_holds']==0,'unsupported A disposition')
  accepted=[0];bases=ai['candidate_base']
 else:
  row=cand['change_file'];snapshot.verify(row);delta_path=row['path'];accepted=[]
  for pointer in cand['accepted_change_pointers']:
   m=re.fullmatch(r'/changes/(0|[1-9][0-9]*)',pointer);need(m,'A pointer');accepted.append(int(m[1]))
  need(cand['new_mandatory_revisions']==0 and cand['new_local_holds']==0,'pending A requirements')
  bases=ai.get('candidate_bases',ai.get('target_bases'))
 need(type(bases)is list and bases,'A base versions required')
 base_docs={}
 for row in bases:snapshot.verify(row);base_docs[row['path']]=snapshot.doc(row['path'])
 delta=snapshot.doc(delta_path);changes=delta['changes'];need(sorted(accepted)==list(range(len(changes))),'select complete accepted candidate only')
 output=copy.deepcopy(base_docs);normalized=[]
 for index in accepted:
  c=changes[index];path=c['path'];pointer=c.get('pointer',c.get('field'));m=FIELD.fullmatch(pointer or '')
  need(path in output and m,'only scoped existing en fields supported')
  n=int(m[1]);need(n<len(output[path]['segments']),'segment bounds');seg=output[path]['segments'][n]
  target=c.get('target_segment_id',c.get('target'));sourceids=c.get('source_paragraph_ids',c.get('sourceIDs'))
  need(seg['target_segment_id']==target and seg['source_paragraph_ids']==sourceids,'exact target and source binding')
  field=m[2]
  if field=='en':
   operation={'op':'replace','pointer':pointer,'before_present':True,'before':c['before'],'after_present':True,'after':c['after']}
   need(type(c['after'])is str and c['after']!=c['before'],'changed exact en delta')
  else:
   need(all(k in c for k in ('op','before_present','after_present','before','after')),'notes require explicit presence and operation')
   operation={k:c[k] for k in ('op','before_present','before','after_present','after')};operation['pointer']=pointer
  output[path]=apply_content_changes(output[path],[operation])
  normalized.append({'path':path,'pointer':pointer,'field_kind':field,'operation':operation['op'],'before_present':operation['before_present'],'after_present':operation['after_present'],'target':target,'source_ids':sourceids,'source_critical_sha256':c['source_critical_sha256'],'before_sha256':sha(c['before'].encode()) if type(c['before'])is str else None,'after_sha256':sha(c['after'].encode()) if type(c['after'])is str else None,'delta_pointer':'/changes/'+str(index),'native_mutation_supported':field=='en' and 'notes' not in seg and 'presentation' not in seg})
 patches={}
 for path,new in output.items():
  if new==base_docs[path]:continue
  # A new target file is one normal Git object, never a copy of its P/C/A history.
  old=snapshot.read(path);newline='\r\n' if b'\r\n'in old else '\n'
  raw=(json.dumps(new,ensure_ascii=False,indent=2)+'\n').replace('\n',newline).encode()
  patches[path]=raw
 evidence_paths={adjudication_lock,delta_path,*[r['path'] for r in a['outputs']],*[r['path'] for r in rows],*[r['path'] for r in current_edges],*base_docs}
 plan={'format':'exact-existing-adjudication-plan/v1','base_commit':snapshot.commit,'adjudicator':ids[2],'role_ids':ids,'existing_A_status':a.get('status'),'adjudication':snapshot.evidence(adjudication_lock),'delta':snapshot.evidence(delta_path),'direct_inputs':[snapshot.evidence(p) for p in sorted(evidence_paths)]+[snapshot.identity_ref(p) for p in sorted(snapshot.admission_guards)],'changes':normalized,'scope_units':list(base_docs),'target_outputs':{p:{'before_git_blob':snapshot.ref(p),'bytes':len(b),'sha256':sha(b),'git_blob':hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()} for p,b in patches.items()},'formal_installation':False,'new_approval':False,'native_pending_resolution':False,'recursive_history_revalidation':False,'read_bytes':snapshot.read_bytes,'prepare_seconds':time.monotonic()-start}
 snapshot.unchanged_head();return plan,patches

def recheck_plan(snapshot,plan,expected_plan_sha256):
 need(type(expected_plan_sha256)is str and sha(canonical(plan))==expected_plan_sha256,'external plan identity')
 need(snapshot.commit==plan['base_commit'],'plan snapshot mismatch');snapshot.unchanged_head()
 for row in plan['direct_inputs']:
  need(row['commit']==snapshot.commit and snapshot.ref(row['path'])==row['git_blob'],'prepared direct input changed')
 return {'read_bytes':snapshot.read_bytes,'checked_direct_paths':len(plan['direct_inputs']),'recursive_history_revalidation':False}

def candidate_tree(snapshot,plan,patches,expected_plan_sha256):
 """Construct unreachable immutable Git objects only. Never advances a ref/index/worktree."""
 recheck_plan(snapshot,plan,expected_plan_sha256);need(set(patches)==set(plan['target_outputs']),'exact planned write set')
 with tempfile.TemporaryDirectory(prefix='mainline-index-') as td:
  env=safe_git_env(pathlib.Path(td)/'index')
  def run(*args,input=None):
   p=subprocess.run(['git','-C',str(snapshot.repo),*args],input=input,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
   need(p.returncode==0,'candidate object construction failed: '+p.stderr.decode(errors='replace')[:200]);return p.stdout.strip().decode()
  run('read-tree',snapshot.commit)
  for path,raw in patches.items():
   need(re.fullmatch(r'translation/en/units/SU-[0-9]{6}\.json',path),'candidate target allowlist')
   row=plan['target_outputs'][path];need(sha(raw)==row['sha256'] and len(raw)==row['bytes'],'candidate output bytes changed')
   oid=run('hash-object','-w','--stdin',input=raw);need(oid==row['git_blob'],'candidate output Git identity')
   run('update-index','--add','--cacheinfo','100644',oid,path)
  tree=run('write-tree')
  changed=set(run('diff-tree','--no-commit-id','--name-only','-r',snapshot.commit,tree).splitlines())
  need(changed==set(patches),'unexpected candidate tree change');snapshot.unchanged_head()
  return {'candidate_tree':tree,'changed_paths':sorted(changed),'published':False,'formal_installation':False}

def apply_content_changes(document,changes):
 """Pure exact candidate construction. This function never grants approval.

 Supports en, chapter title, unit notes and segment notes. Missing, null and
 empty notes are distinct. A null stored value is preserved but a new nonstring
 value is rejected by the current domain schema. Binding/source/status edits
 belong to their existing responsible route, never to this content operation.
 """
 output=copy.deepcopy(document);seen=set()
 for change in changes:
  need(set(change)=={'op','pointer','before_present','before','after_present','after'},'exact content operation fields')
  pointer=change['pointer'];need(type(pointer)is str and pointer not in seen,'unique content pointer');seen.add(pointer)
  need(type(change['before_present'])is bool and type(change['after_present'])is bool,'explicit presence semantics')
  if pointer in ('/chapter_title_en','/notes'):container=output;key=pointer[1:]
  else:
   match=re.fullmatch(r'/segments/(0|[1-9][0-9]*)/(en|notes)',pointer);need(match,'unsupported content path; source/binding/status requires separate responsible route')
   index=int(match[1]);need(index<len(output['segments']),'content segment bounds');container=output['segments'][index];key=match[2]
  present=key in container;need(present==change['before_present'],'content presence changed')
  need((present and type(container[key])is type(change['before']) and container[key]==change['before']) or (not present and change['before']is None),'exact typed before content')
  op=change['op'];need(op in ('add','replace','remove'),'content operation')
  need((op=='add' and not present and change['after_present']) or (op=='replace' and present and change['after_present']) or (op=='remove' and present and not change['after_present']),'operation presence semantics')
  if change['after_present']:
   need(type(change['after'])is str,'current target schema requires string content')
   if key=='en':
    need('presentation' not in container,'en revision with presentation requires the separate responsible carrier route')
    need(change['after'].strip(),'nonempty en')
   container[key]=change['after']
  else:
   need(key=='notes' and change['after']is None,'only optional notes may be removed');del container[key]
 return output

def _native_projection_document(value):
 """Shape check only; byte identity below binds it to the selected Git unit."""
 required={'schema_version','source_unit_id','source_critical_sha256','status','segments'}
 optional={'chapter_title_en','notes'}
 if type(value)is not dict or not required<=set(value)<=required|optional:return False
 unit=value['source_unit_id'];segments=value['segments']
 if type(value['schema_version'])is not int or value['schema_version']!=1:return False
 if type(unit)is not str or not UNIT.fullmatch(unit):return False
 if type(value['source_critical_sha256'])is not str or not re.fullmatch(r'[A-F0-9]{64}',value['source_critical_sha256']):return False
 if type(value['status'])is not str or value['status']not in {'pilot-draft','draft','review','approved','stale'}:return False
 if any(type(value[key])is not str for key in optional if key in value):return False
 if type(segments)is not list or not segments:return False
 for index,segment in enumerate(segments,1):
  required_segment={'target_segment_id','source_paragraph_ids','en'}
  if type(segment)is not dict or not required_segment<=set(segment)<=required_segment|{'notes','presentation'}:return False
  if segment['target_segment_id']!=f'{unit}-T{index:04d}' or type(segment['en'])is not str:return False
  try:segment['en'].encode('utf-8')
  except UnicodeError:return False
  ids=segment['source_paragraph_ids']
  if type(ids)is not list or not ids or any(type(item)is not str or not re.fullmatch(re.escape(unit)+r'-P[0-9]{4}',item) for item in ids):return False
  if len(ids)!=len(set(ids)) or ('notes'in segment and type(segment['notes'])is not str):return False
 return True

def projection_policy(unit_git_blob,projection_unit_git_blob,operation_paths=(),*,unit_document=None,unit_bytes=None):
 """Fail closed unless exact selected Git bytes prove the carrier was checked.

 A nonempty no-carrier dict alone is not evidence: unrelated or partial domain
 documents cannot certify the selected unit. No native state is read/mutated.
 """
 valid=False;reason='missing_or_unbound_current_domain_document'
 if (type(unit_git_blob)is str and OID.fullmatch(unit_git_blob) and type(projection_unit_git_blob)is str and OID.fullmatch(projection_unit_git_blob)
     and type(unit_bytes)is bytes and hashlib.sha1(f'blob {len(unit_bytes)}\0'.encode()+unit_bytes).hexdigest()==unit_git_blob):
  try:
   selected=strict_json(unit_bytes)
   bound=_native_projection_document(selected) and type(unit_document)is dict and canonical(unit_document)==canonical(selected)
  except (ValueError,TypeError,UnicodeError):bound=False
  if bound:
   has_presentation=any('presentation'in segment for segment in selected['segments'])
   valid=unit_git_blob==projection_unit_git_blob and type(operation_paths)in (tuple,list) and not operation_paths and not has_presentation
   reason=None if valid else ('native_presentation_carrier_not_supported' if has_presentation else 'current_domain_version_not_represented')
 return {'literary_authority':'current_exact_Git_domain_original','native_projection_available':valid,'reason':reason,'native_is_literary_authority':False,'fallback':'read_current_exact_Git_domain_original' if not valid else None}
