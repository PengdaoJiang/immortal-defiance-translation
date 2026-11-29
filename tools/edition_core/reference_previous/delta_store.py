"""Portable bounded-delta research store. No production literary acceptance implied."""
import json,os,uuid,copy,time,hashlib
from pathlib import Path
from contextlib import contextmanager

def enc(x): return json.dumps(x,ensure_ascii=False,separators=(',',':'))
class Conflict(Exception): pass
class Pending(Exception): pass
class DeltaStore:
 def __init__(self,path): self.root=Path(path)
 @contextmanager
 def lock(self):
  # All supplied readers/writers honor this process-independent lock. A stale
  # lock fails closed: recovery is explicit after checking no owner is alive.
  p=self.root/'LOCK'
  try: fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
  except FileExistsError: raise Conflict('busy or stale lock; never auto-break')
  try:
   os.write(fd,str(os.getpid()).encode());os.fsync(fd); yield
  finally: os.close(fd);p.unlink()
 def _write(self,name,data):
  p=self.root/name
  with p.open('xb') as f: f.write(data);f.flush();os.fsync(f.fileno())
 def create(self,records):
  self.root.mkdir(parents=True,exist_ok=True)
  with self.lock():
   if (self.root/'CURRENT').exists(): raise Conflict('already exists')
   rs=list(records); ids=[r['target_segment_id'] for r in rs]
   if len(set(ids))!=len(ids):raise ValueError('duplicate id')
   self._write('base-0.jsonl',b''.join((enc(r)+'\n').encode() for r in rs))
   state={'edits':{},'corrections':{},'pending':[],'terms':{},'bindings':{},'dependencies':{}}
   self._write('state-0.json',enc(state).encode())
   self._write('CURRENT',enc({'revision':0,'base':'base-0.jsonl','state':'state-0.json'}).encode())
 def _load(self):
  head=json.loads((self.root/'CURRENT').read_text(encoding='utf-8'))
  base=[json.loads(x) for x in (self.root/head['base']).read_bytes().splitlines()]
  state=json.loads((self.root/head['state']).read_text(encoding='utf-8'))
  rows={r['target_segment_id']:r for r in base};rows.update(state['edits'])
  return head,base,state,rows
 def _project(self,r,s):
  r=copy.deepcopy(r)
  r['zh_critical']=[s['corrections'].get(i,z) for i,z in zip(r.get('source_ids',[]),r.get('zh_critical',[]))]
  return r
 def snapshot(self,allow_pending=False):
  with self.lock():
   h,b,s,r=self._load()
   if s['pending'] and not allow_pending:raise Pending('snapshot pending literary review; use explicit draft mode')
   return h['revision'],[self._project(x,s) for x in r.values()],copy.deepcopy(s)
 def commit(self,expected_revision,patches=(),corrections=(),term_change=None,bind=None,dependencies=(),decision=None,failpoint=None,resolutions=()):
  if not decision:raise ValueError('decision reference required; not proof of literary acceptance')
  t=time.perf_counter()
  with self.lock():
   h,base,s,rows=self._load();load=time.perf_counter()-t
   if h['revision']!=expected_revision:raise Conflict('revision changed')
   pending=set(s['pending']);reasons=s.setdefault('pending_reasons',{}); changed=set(); invalid=set()
   for origin,target in dependencies:
    if origin not in rows or target not in rows:raise ValueError('unknown dependency')
    s['dependencies'].setdefault(origin,[])
    if target not in s['dependencies'][origin]:s['dependencies'][origin].append(target)
   if bind:
    key=bind['term']+'\0'+bind['sense'];bs=bind['occurrences']
    for b in bs:
     text=rows[b['id']]['en'];a,z=b['start'],b['end']
     if not 0<=a<z<=len(text) or text[a:z]!=b['expected']:raise Conflict('bad occurrence anchor')
    if not bs:raise Conflict('empty bindings do not prove zero coverage')
    s['bindings'][key]=copy.deepcopy(bs)
    s.setdefault('invalid_bindings',{}).pop(key,None)
   patches=list(patches)
   if term_change:
    key=term_change['term']+'\0'+term_change['sense'];groups={}
    if key not in s['bindings'] or key in s.get('invalid_bindings',{}):raise Conflict('unknown or stale binding coverage; explicit rebind required')
    for b in s['bindings'][key]:groups.setdefault(b['id'],[]).append(b)
    for i,bs in groups.items():
     old=self._project(rows[i],s);new=copy.deepcopy(old);text=old['en'];last=len(text)+1
     for b in sorted(bs,key=lambda b:b['start'],reverse=True):
      a,z=b['start'],b['end']
      if text[a:z]!=b['expected'] or z>last:raise Conflict('occurrence drift/overlap')
      text=text[:a]+term_change['rendering']+text[z:];last=a
     new['en']=text;patches.append({'id':i,'before':old,'after':new})
    s['terms'][key]={'rendering':term_change['rendering'],'decision':decision,'coverage':'explicit supplied bindings only'}
   seen=set()
   for p in patches:
    i=p['id']
    if i in seen:raise ValueError('duplicate patch')
    seen.add(i)
    if i not in rows or self._project(rows[i],s)!=p['before']:raise Conflict('exact before mismatch')
    new=copy.deepcopy(p['after']);old=self._project(rows[i],s)
    for k in ('target_segment_id','source_ids','zh_critical','kind'):
     if new.get(k)!=old.get(k):raise ValueError('immutable source/identity')
    if not isinstance(new.get('en'),str):raise ValueError('en text required')
    for field in ('notes','style'):
     if field in new and not isinstance(new[field],list):raise ValueError('invalid '+field)
    if new!=old:changed.add(i)
    if new['en']!=old['en']:invalid.add(i)
    new['zh_critical']=copy.deepcopy(rows[i].get('zh_critical',[]))
    rows[i]=copy.deepcopy(new);s['edits'][i]=copy.deepcopy(new)
   # Caller-supplied cross-segment annotation dependencies are traversed only
   # from changed rows. Incomplete imported graphs remain a stated limitation.
   queue=list(changed);visited=set(changed)
   while queue:
    i=queue.pop()
    for dep in s['dependencies'].get(i,[]):
     pending.add(dep);reasons.setdefault(dep,[])
     reason='dependency:'+i+':'+str(expected_revision+1)
     if reason not in reasons[dep]:reasons[dep].append(reason)
     if dep not in visited:visited.add(dep);queue.append(dep)
   # Anchor offsets after text changes are unknown; invalidate, never guess.
   for key,bs in s['bindings'].items():
    if any(b['id'] in invalid for b in bs):s.setdefault('invalid_bindings',{})[key]='text changed; coverage needs rebind'
   source_affected=set()
   for c in corrections:
    source=c['source'];matches=[]
    for i,r in rows.items():
     if source in r.get('source_ids',[]):
      z=r['source_ids'].index(source);current=s['corrections'].get(source,r['zh_critical'][z]);matches.append(i)
      if current!=c['before']:raise Conflict('source before drift')
    if not matches:raise ValueError('unknown source')
    s['corrections'][source]=c['after'];pending.update(matches);source_affected.update(matches)
    reason='source:'+source+':'+hashlib.sha256(c['after'].encode()).hexdigest()
    for i in matches:
     reasons.setdefault(i,[])
     if reason not in reasons[i]:reasons[i].append(reason)
   queue=list(source_affected);visited=set(source_affected)
   while queue:
    i=queue.pop()
    for dep in s['dependencies'].get(i,[]):
     pending.add(dep);reasons.setdefault(dep,[])
     reason='dependency:'+i+':'+str(expected_revision+1)
     if reason not in reasons[dep]:reasons[dep].append(reason)
     if dep not in visited:visited.add(dep);queue.append(dep)
   for resolution in resolutions:
    i=resolution['id']
    if i not in pending or sorted(resolution['expected_reasons'])!=sorted(reasons.get(i,[])):raise Conflict('resolution stale or wrong scope')
    if resolution.get('reviewed_row')!=self._project(rows[i],s):raise Conflict('resolution not bound to current source and translation')
    if resolution.get('disposition')!='accepted':raise ValueError('explicit literary disposition required')
    pending.remove(i);reasons.pop(i,None)
   s['pending']=sorted(pending)
   # One current overlay, not a new historical layer per edit. Compact only
   # changed payload when above experimental 25% threshold.
   delta_bytes=len(enc(s['edits']).encode());base_bytes=(self.root/h['base']).stat().st_size
   compact=delta_bytes>base_bytes*.25; tag=uuid.uuid4().hex
   newbase=h['base'];created=[];bytes_written=0
   if compact:
    newbase='base-'+tag+'.jsonl';data=b''.join((enc(rows[r['target_segment_id']])+'\n').encode() for r in base)
    self._write(newbase,data);created.append(newbase);bytes_written+=len(data);s['edits']={}
   newstate='state-'+tag+'.json';data=enc(s).encode();self._write(newstate,data);created.append(newstate);bytes_written+=len(data)
   newhead={'revision':expected_revision+1,'base':newbase,'state':newstate}
   temp='head-'+tag;data=enc(newhead).encode();self._write(temp,data);created.append(temp);bytes_written+=len(data)
   if failpoint=='before_publish':raise RuntimeError('injected crash before publication; old CURRENT remains authoritative')
   os.replace(self.root/temp,self.root/'CURRENT')
   if failpoint=='after_publish':raise RuntimeError('injected crash after publication; new CURRENT authoritative; re-read before retry')
   # Lock excludes supported readers. Old files may be reclaimed now. Failed
   # commits leave exact-named orphans for explicit cleanup, not implicit replay.
   for old in [h['state']]+([h['base']] if compact else []):(self.root/old).unlink()
   return {'revision':newhead['revision'],'changed_rows':len(changed),'pending':len(pending),'mode':'compact' if compact else 'delta','load_seconds':load,'commit_total_seconds':time.perf_counter()-t,'bytes_written':bytes_written,'state_bytes':(self.root/newstate).stat().st_size,'current_bytes':(self.root/newstate).stat().st_size+(self.root/newbase).stat().st_size}
 def export(self,path):
  path=Path(path);tmp=path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
  with self.lock():
   h,b,s,rows=self._load()
   if s['pending']:raise Pending('literary review pending')
   try:
    with tmp.open('xb') as f:
     for row in rows.values():
      r=copy.deepcopy(row)
      if s['corrections']:r['zh_critical']=[s['corrections'].get(i,z) for i,z in zip(r.get('source_ids',[]),r.get('zh_critical',[]))]
      f.write((enc(r)+'\n').encode())
     f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
   finally:
    if tmp.exists():tmp.unlink()
   return h['revision']
 def reclaim_orphans(self):
  with self.lock():
   h=json.loads((self.root/'CURRENT').read_text());keep={h['base'],h['state']}
   removed=[]
   for p in self.root.iterdir():
    if p.name not in keep and (p.name.startswith('base-') or p.name.startswith('state-') or p.name.startswith('head-')):
     if p.is_file():p.unlink();removed.append(p.name)
   return removed
