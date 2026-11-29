"""System publication experiment: immutable facts, bounded delta, one publish point.
No production authority or automatic literary decision is implied.
"""
import json,os,uuid,time,copy,csv,io,hashlib,sys
from pathlib import Path
from process_lock import Handle,Busy,locked
from contextlib import contextmanager
from delta_store import DeltaStore,Conflict,Pending,enc

def sha(b):return hashlib.sha256(b).hexdigest()
def rowsha(r):return sha(enc(r).encode())
def tsv_rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
def tsv_bytes(rs):
 out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=list(rs[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rs);return out.getvalue().encode()
def same_json_value(a,b):
 # Compare changed-row field values only. Python bool is an int subclass, but
 # JSON true and 1 (including nested values) must never collapse to one value.
 if type(a) is not type(b):return False
 if isinstance(a,dict):return a.keys()==b.keys() and all(same_json_value(a[k],b[k]) for k in a)
 if isinstance(a,list):return len(a)==len(b) and all(same_json_value(x,y) for x,y in zip(a,b))
 if isinstance(a,float):return a.hex()==b.hex()
 return a==b

def view_identity(h):
 return sha(enc({k:h[k] for k in ('revision','base','state','glossaries','plain','volumes','dependencies')}).encode())

def checked_status(h,state):
 status=h.get('status')
 if not isinstance(status,dict) or status.get('kind') not in ('imported-frozen-baseline','candidate','experiment'):
  raise Pending('missing or invalid view status')
 if not isinstance(status.get('unknowns'),list) or status.get('view_identity')!=view_identity(h):
  raise Pending('status does not bind this exact view')
 if status['kind']=='imported-frozen-baseline':
  if h['revision']!=0 or state.get('edits') or state.get('corrections') or state.get('field_edits') or status['unknowns'] or status.get('literarily_accepted')!='inherited-not-newly-adjudicated':
   raise Pending('invalid frozen baseline state')
 elif status.get('literarily_accepted') is not False:
  raise Pending('candidate cannot assert literary acceptance')
 return copy.deepcopy(status)

class SystemStore(DeltaStore):
 def __init__(self,path,repo):
  super().__init__(path);self.repo=Path(repo)
  sys.path.insert(0,str(self.repo/'scripts'))
  import read_master_chapter as reader
  from master_note_text import note_parts
  from translation_presentation import validate_presentation
  self.reader=reader;self.parts=note_parts;self.validate_presentation=validate_presentation
 @contextmanager
 def lock(self):
  # Never unlink this file. Kernel releases ownership after process termination.
  if (self.root/'LOCK').exists():raise Conflict('legacy lock protocol present; isolated reimport required')
  try:
   with locked(self.root/'LOCK.v2'):yield
  except Busy as ex:raise Conflict('active process lock') from ex
 def _put(self,kind,data):
  name=kind+'-'+sha(data)
  if not (self.root/name).exists():
   temp='object-'+uuid.uuid4().hex;self._write(temp,data);os.replace(self.root/temp,self.root/name)
  return name
 def object_bytes(self,name):
  data=(self.root/name).read_bytes()
  if name.startswith(('basez-','englishz-','statez-')):
   import zlib
   data=zlib.decompress(data)
  return data
 def _read(self):
  h=json.loads((self.root/'CURRENT').read_text(encoding='utf-8'));s=json.loads(self.object_bytes(h['state']))
  base=[json.loads(x) for x in self.object_bytes(h['base']).splitlines()];rows={r['target_segment_id']:r for r in base}
  if 'field_edits' in s:
   if s.get('edits'):raise Conflict('mixed full-row and field edits')
   edits={}
   for i,delta in s.pop('field_edits').items():
    if i not in rows:raise Conflict('field delta references missing baseline row')
    r=copy.deepcopy(rows[i])
    for key in delta.get('remove',[]):r.pop(key,None)
    r.update(delta.get('set',{}));edits[i]=r
   s['edits']=edits
  rows.update(s['edits'])
  terms={k:(self.root/v).read_bytes() for k,v in h['glossaries'].items()};volume=json.loads((self.root/h['volumes']).read_text(encoding='utf-8'))
  return h,s,base,rows,terms,volume
 def snapshot(self):
  with self.lock():return self._read()
 def graph(self,rows,validate_ids=None):
  edges={};by={r['target_segment_id']:r for r in rows}
  for r in rows:
   i=r['target_segment_id']
   if validate_ids is None or i in validate_ids:
    if 'presentation' in r:self.validate_presentation(r['en'],r['presentation'])
    self.reader._deferred(r)
   for ref in r.get('reader_note_refs',[]):
    j=ref['after_target_id']
    if j not in by or by[j]['source_ids']!=ref['after_source_ids']:raise Conflict('note release missing or source drift')
    candidates=[v for v in by[j].get('released_reader_notes',[]) if v['reader_sha256']==ref['reader_sha256']]
    if len(candidates)!=1 or not any(o['target_id']==i and o['source_ids']==r['source_ids'] for o in candidates[0]['origins']):raise Conflict('nonreciprocal note reference')
    edges.setdefault(i,[]).append(j);edges.setdefault(j,[]).append(i)
  # Reverse direction is required too: a release may not invent an origin.
  for release_row in rows:
   j=release_row['target_segment_id']
   for release in release_row.get('released_reader_notes',[]):
    for origin in release['origins']:
     i=origin['target_id']
     if i not in by or by[i]['source_ids']!=origin['source_ids']:raise Conflict('released note origin absent or source drift')
     refs=[r for r in by[i].get('reader_note_refs',[]) if r['reader_sha256']==release['reader_sha256'] and r['after_target_id']==j and r['after_source_ids']==release_row['source_ids']]
     if len(refs)!=1 or refs[0].get('original_sha256')!=origin.get('original_sha256'):raise Conflict('released note missing reciprocal origin reference')
     edges.setdefault(i,[]).append(j);edges.setdefault(j,[]).append(i)
  return {k:sorted(set(v)) for k,v in edges.items()}
 def plain(self,rows,volumes):
  meta=[r for r in rows if r['kind']=='metadata'];body=[r for r in rows if r['kind']!='metadata'];byid={r['target_segment_id']:r for r in rows}
  blocks=[];end=[];lastvol=None;used_original=False
  def adjacent(r):
   nonlocal used_original
   for release in r.get('released_reader_notes',[]):
    block='Reader note ('+', '.join(o['target_id'] for o in release['origins'])+'): '+'\n\n'.join(self.parts(release['text']))
    for o in release['origins']:
     if 'original_sha256' in o:
      used_original=True;i=o['target_id'];many=sum('original_sha256' in x for x in byid[i].get('reader_note_refs',[]))>1
      block+='\n[Original: '+i+(' --note-sha256 '+release['reader_sha256'] if many else '')+']'
    blocks.append(block)
   for n in r.get('reader_notes',[r['reader_note']] if 'reader_note'in r else []):blocks.append('Reader note: '+'\n\n'.join(self.parts(n)))
   for ref in r.get('reader_note_refs',[]):
    if ref.get('origin_marker',True):blocks.append('[Reader note after '+ref['after_target_id']+'.]')
  def emit(r):blocks.append(r['en'].strip());adjacent(r)
  for r in meta:
   if not any(x.startswith('V') and x.endswith('-H') for x in r['source_ids']):emit(r)
  for r in body:
   if r['kind']=='chapter-heading':
    blocks.extend(end);end=[];vol=volumes[r['target_segment_id'][:9]]
    if vol!=lastvol:
     m=next(m for m in meta if vol+'-H'in m['source_ids']);emit(m);lastvol=vol
   emit(r)
   for n in r.get('chapter_end_reader_notes',[]):end.append('Chapter-end note ('+r['target_segment_id']+'): '+'\n\n'.join(self.parts(n)))
  blocks.extend(end)
  if used_original:blocks.append('Original notes (optional): From the project folder, run python scripts/read_master_chapter.py build/master/immortal-defiance.bilingual.jsonl --lookup-original TARGET_ID. Replace TARGET_ID with the reference after Original:, including --note-sha256 if shown.')
  return ('\n\n'.join(blocks)+'\n').encode()
 def import_project(self):
  self.root.mkdir(parents=True,exist_ok=True)
  raw=(self.repo/'translation/en/master/immortal-defiance.bilingual.jsonl').read_bytes();rs=[json.loads(x) for x in raw.splitlines()]
  terms={name:(self.repo/'data/termbase'/name).read_bytes() for name in ('entities.tsv','terms.tsv','aliases.tsv')}
  vols={r['source_unit_id']:r['volume_id'] for r in tsv_rows((self.repo/'data/alignment/status.tsv').read_bytes())}
  graph=self.graph(rs);plain=self.plain(rs,vols)
  assert plain==(self.repo/'translation/en/master/immortal-defiance.en.txt').read_bytes(),'plain rendering differs from frozen baseline'
  with self.lock():
   if (self.root/'CURRENT').exists():raise Conflict('already imported')
   h=dict(revision=0,base=self._put('base',raw),state=self._put('state',enc({'edits':{},'corrections':{}}).encode()),glossaries={k:self._put('terms',b) for k,b in terms.items()},plain=self._put('english',plain),volumes=self._put('volumes',enc(vols).encode()),dependencies=self._put('deps',enc(graph).encode()))
   h['status']={'kind':'imported-frozen-baseline','literarily_accepted':'inherited-not-newly-adjudicated','unknowns':[],'view_identity':view_identity(h)}
   self._write('CURRENT',enc(h).encode())
  return dict(records=len(rs),dependencies=len(graph),plain_bytes=len(plain),current_bytes=sum((self.root/f).stat().st_size for f in set([h['base'],h['state'],h['plain'],h['volumes'],h['dependencies'],*h['glossaries'].values()])))
 def prepare(self,plan):
  # Registration and GC are mutually exclusive; a prepared candidate owns a lease
  # until publish/discard, or process exit. It is never inferred stale by age/PID.
  with locked(self.root/'MAINTENANCE.lock'):
   if (self.root/'BUDGET.json').exists() and not getattr(self,'_honors_budget',False):raise Conflict('budgeted store requires budget-aware writer')
   if len(list(self.root.glob('lease-*')))>=64:raise Conflict('prepare lease slots exhausted; discard and collect explicitly')
   name='lease-'+uuid.uuid4().hex;lease=Handle(self.root/name)
  try:
   result=self._prepare(plan);result['_lease']=(name,lease);return result
  except BaseException:
   lease.close();raise
 def discard(self,prepared):
  token=prepared.pop('_lease',None)
  if token:token[1].close()
 def collect_abandoned(self):
  held=[]
  try:
   with locked(self.root/'MAINTENANCE.lock'):
    for p in self.root.glob('lease-*'):held.append((p,Handle(p)))
    with self.lock():
     h=json.loads((self.root/'CURRENT').read_text(encoding='utf-8'));state=json.loads(self.object_bytes(h['state']));checked_status(h,state)
     refs={h[k] for k in ('base','state','plain','volumes','dependencies')}|set(h['glossaries'].values())
     removed=0;count=0
     for p in self.root.iterdir():
      if p.name not in refs and p.name.startswith(('base-','basez-','state-','statez-','deps-','terms-','english-','englishz-','volumes-','object-','publish-')) and p.is_file():
       removed+=p.stat().st_size;p.unlink();count+=1
    for p,handle in held:handle.close();p.unlink()
    return dict(removed_file_payload_bytes=removed,removed_files=count)
  except Busy as ex:raise Conflict('active prepare or maintenance; no reclamation') from ex
  finally:
   for p,handle in held:handle.close()
 def dependencies_changed(self,oldrows,rows,changed):
  fields=('reader_note_refs','released_reader_notes')
  return any(any((k in rows[i])!=(k in oldrows[i]) or not same_json_value(rows[i].get(k),oldrows[i].get(k)) for k in fields) for i in changed)
 def validate_affected_views(self,rows,closure):
  units={i[:9] for i in closure if i.startswith('SU-')};chapters={u:[] for u in units}
  for r in rows.values():
   u=r['target_segment_id'][:9]
   if u in chapters:chapters[u].append(r)
  for unit,chapter in chapters.items():self.reader.render_master_chapter((enc(r) for r in chapter),unit)
  if any(i.startswith('META-') for i in closure):self.reader.render_master_metadata(enc(r) for r in rows.values())
 def compact_payload(self,state,head,rows):
  return b''.join((enc(r)+'\n').encode() for r in rows.values()) if len(enc(state['edits']).encode())>(self.root/head['base']).stat().st_size*.25 else None
 def state_bytes(self,state,base):return enc(state).encode()
 def _prepare(self,plan):
  t=time.perf_counter()
  with self.lock():
   h,s,base,rows,terms,volumes=self._read();checked_status(h,s);graph0=json.loads((self.root/h['dependencies']).read_text(encoding='utf-8'))
  read_time=time.perf_counter()-t
  if plan['expected_revision']!=h['revision']:raise Conflict('stale plan')
  if not plan.get('decision'):raise Pending('no literary decision reference')
  if plan.get('unknowns') and not plan.get('experiment'):raise Pending('unresolved active-view coverage')
  oldrows=copy.deepcopy(rows);changed=set();patches=plan.get('patches',[]);seen=set();corrections=plan.get('source_corrections',{})
  for p in patches:
   i=p['id']
   if i in seen or i not in rows or rowsha(rows[i])!=p['before_sha256']:raise Conflict('duplicate, missing or stale row')
   seen.add(i);new=copy.deepcopy(p['after']);old=rows[i]
   for field in ('target_segment_id','source_ids','kind'):
    if not same_json_value(new.get(field),old.get(field)):raise Conflict('identity drift')
   if not same_json_value(new.get('zh_critical'),old.get('zh_critical')):
    for source,z0,z1 in zip(old['source_ids'],old['zh_critical'],new['zh_critical']):
     if z0!=z1 and corrections.get(source)!={'before':z0,'after':z1}:raise Conflict('source correction lacks exact short-forward record')
   if len(new.get('zh_critical',[]))!=len(old['zh_critical']):raise Conflict('source segmentation unsupported')
   if not same_json_value(new,old):changed.add(i)
   rows[i]=new;s['edits'][i]=new
  # Named source corrections must cover all actual aligned uses, never a partial source update.
  for source,c in corrections.items():
   affected=[i for i,r in oldrows.items() if source in r['source_ids']]
   if not affected:raise Conflict('unknown source correction')
   for i in affected:
    j=oldrows[i]['source_ids'].index(source)
    if oldrows[i]['zh_critical'][j]!=c['before'] or rows[i]['zh_critical'][j]!=c['after']:raise Conflict('source correction coverage incomplete')
   prior=s['corrections'].get(source,{})
   s['corrections'][source]={**c,'baseline':prior.get('baseline',prior.get('before',c['before']))}
  closure=set(changed);queue=list(changed)
  while queue:
   i=queue.pop()
   for j in graph0.get(i,[]):
    if j not in closure:closure.add(j);queue.append(j)
  dispositions=plan.get('reviewed',{})
  for i in closure:
   if dispositions.get(i)!=rowsha(rows[i]):raise Pending('changed or dependent current row not explicitly reviewed: '+i)
  for change in plan.get('glossary_changes',[]):
   name=change['file'];rs=tsv_rows(terms[name]);key=next(iter(rs[0]));found=[r for r in rs if r[key]==change['key']]
   if len(found)!=1 or not same_json_value(found[0],change['before']):raise Conflict('glossary basis drift')
   if change['after'][key]!=change['key'] or set(change['after'])!=set(found[0]):raise Conflict('glossary identity/columns changed')
   coverage=change.get('coverage',{})
   if coverage.get('status')!='complete' or not coverage.get('basis'):raise Pending('unknown actual-use coverage; cannot publish all-project claim')
   for i in coverage.get('ids',[]):
    if i not in dispositions or dispositions[i]!=rowsha(rows[i]):raise Pending('actual-use decision missing')
   rs=[change['after'] if r[key]==change['key'] else r for r in rs];terms[name]=tsv_bytes(rs)
  # Production note/style adapters validate selected changed/dependent chapters;
  # graph recalculation is small annotation traversal (not historical replay).
  graph_changed=self.dependencies_changed(oldrows,rows,changed)
  graph=self.graph(list(rows.values()),closure) if graph_changed else graph0
  # Newly introduced edges expand review closure too.
  queue=list(closure)
  while queue:
   i=queue.pop()
   for j in graph.get(i,[]):
    if j not in closure:closure.add(j);queue.append(j)
  for i in closure:
   if dispositions.get(i)!=rowsha(rows[i]):raise Pending('new annotation dependency not reviewed: '+i)
   if 'presentation' in rows[i]:self.validate_presentation(rows[i]['en'],rows[i]['presentation'])
  self.validate_affected_views(rows,closure)
  payload=self.compact_payload(s,h,rows)
  newh=dict(h);newh['revision']=h['revision']+1
  newh['status']={'kind':'experiment' if plan.get('experiment') else 'candidate','literarily_accepted':False,'unknowns':plan.get('unknowns',[])}
  if payload is not None:newh['base']=self._put('base',payload);s['edits']={}
  newh['state']=self._put('state',self.state_bytes(s,base));newh['dependencies']=self._put('deps',enc(graph).encode())
  newh['glossaries']={k:self._put('terms',b) for k,b in terms.items()};newh['plain']=self._put('english',self.plain(list(rows.values()),volumes))
  newh['status']['view_identity']=view_identity(newh)
  def refs(x):return {x[k] for k in ('base','state','plain','volumes','dependencies')}|set(x['glossaries'].values())
  # Logical size of new manifest references, even if objects already exist.
  # Excludes manifest/lock/temp writes, repeated writes and filesystem/network traffic.
  referenced_bytes=sum((self.root/name).stat().st_size for name in refs(newh)-refs(h))
  return dict(newly_referenced_object_logical_bytes=referenced_bytes,previous=h,head=newh,seconds=time.perf_counter()-t,snapshot_read_seconds=read_time,changed_rows=len(changed),closure=len(closure),mode='compact' if payload else 'delta')
 def publish(self,prepared,failpoint=None):
  if (self.root/'BUDGET.json').exists() and not getattr(self,'_honors_budget',False):raise Conflict('budgeted store requires budget-aware writer')
  if '_lease' not in prepared:raise Conflict('prepared candidate lease missing; reprepare')
  try:return self._publish(prepared,failpoint)
  finally:self.discard(prepared)
 def _publish(self,prepared,failpoint=None):
  t=time.perf_counter();h=prepared['head'];name='publish-'+uuid.uuid4().hex;self._write(name,enc(h).encode())
  with self.lock():
   old=json.loads((self.root/'CURRENT').read_text(encoding='utf-8'))
   if not same_json_value(old,prepared['previous']):(self.root/name).unlink();raise Conflict('concurrent writer won; replan')
   if failpoint=='before':raise RuntimeError('injected before publication')
   os.replace(self.root/name,self.root/'CURRENT')
   if failpoint=='after':raise RuntimeError('injected after publication; inspect revision before retry')
   def refs(x):return {x[k] for k in ('base','state','plain','volumes','dependencies')}|set(x['glossaries'].values())
   for name in refs(old)-refs(h):
    p=self.root/name
    if p.exists():p.unlink()
  return dict(revision=h['revision'],publish_seconds=time.perf_counter()-t)
 def current_views(self,inspect_candidate=False):
  with self.lock():
   h,s,b,rows,terms,vols=self._read();status=checked_status(h,s)
   if status['kind'] in ('candidate','experiment') and not inspect_candidate:raise Pending('candidate/experiment is not an accepted reading view')
   plain=self.object_bytes(h['plain'])
  return h['revision'],rows,terms,plain,copy.deepcopy(status)
