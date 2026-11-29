"""Isolated cross-content transactions. Acceptance authority is injected, not invented.

Registry.resolve(binding_id) MUST return an immutable external accepted binding
with work_id/content_id/manifest_sha256/archive_sha256/acceptance_root_id.
The registry's authentication and literary judgement belong to the acceptance
layer. There is deliberately no default registry, accepted flag, or issuer here.

Local cooperative writers only. No symlink/junction traversal; not a defence
against a malicious account racing file replacement. No power-loss guarantee.
"""
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path,PurePosixPath
import re
import shutil
import uuid
import zipfile
from process_lock import locked

class Conflict(Exception):pass

def encode(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')
def digest(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
 h=hashlib.sha256()
 with path(p).open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
def path(p):
 p=Path(p).absolute()
 if '..' in p.parts:raise Conflict('ambiguous path')
 for q in (*reversed(p.parents),p):
  if q.is_symlink() or getattr(q,'is_junction',lambda:False)():raise Conflict('linked path')
 return p

def hexhash(v):return isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v) is not None

def name(n):
 if not isinstance(n,str) or not n or '\\' in n or ':' in n or PurePosixPath(n).is_absolute() or any(x in ('','.','..') for x in n.split('/')):
  raise Conflict('unsafe member name')
 return n

@dataclass(frozen=True)
class AcceptedBinding:
 work_id:str
 content_id:str
 manifest_sha256:str
 archive_sha256:str
 acceptance_root_id:str
 parent_content_id:str|None


def resolve(registry,binding_id):
 if not isinstance(binding_id,str) or not binding_id or len(binding_id)>512:raise Conflict('explicit binding identity required')
 b=registry.resolve(binding_id)
 try:b=AcceptedBinding(*(getattr(b,k) for k in AcceptedBinding.__dataclass_fields__))
 except (AttributeError,TypeError) as ex:raise Conflict('external binding contract differs') from ex
 if not isinstance(b.work_id,str) or not b.work_id or not isinstance(b.acceptance_root_id,str) or not b.acceptance_root_id or not all(hexhash(getattr(b,k)) for k in ('content_id','manifest_sha256','archive_sha256')):
  raise Conflict('invalid external binding')
 if b.parent_content_id is not None and not hexhash(b.parent_content_id):raise Conflict('invalid accepted parent identity')
 return b


def validate_manifest(raw,b):
 if digest(raw)!=b.manifest_sha256 or b.content_id!=b.manifest_sha256:raise Conflict('manifest not externally accepted')
 d=json.loads(raw)
 if set(d)!={'kind','work_id','source_basis','members'} or d['kind']!='complete-content-version-v1' or d['work_id']!=b.work_id or not isinstance(d['source_basis'],dict) or not d['source_basis']:
  raise Conflict('version identity differs')
 members=d['members']
 if not isinstance(members,dict) or not members:raise Conflict('empty version')
 for n,m in members.items():
  name(n)
  if n=='MANIFEST.json':raise Conflict('reserved member')
  from chunk_storage import validate_spec
  validate_spec(m)
 return d

def manifest(z,b):
 d=validate_manifest(z.read('MANIFEST.json'),b);members=d['members']
 names=z.namelist()
 if len(names)!=len(set(names)) or set(names)!=set(members)|{'MANIFEST.json'}:raise Conflict('archive inventory differs')
 if any(z.getinfo(n).file_size!=m['bytes'] for n,m in members.items()):raise Conflict('archive member length differs')
 return d

class VersionReader:
 def __init__(self,archive,binding,*,token=None,binding_id=None):
  self.binding=binding;self.token=token;self.binding_id=binding_id
  self.z=zipfile.ZipFile(path(archive))
  try:self.manifest=manifest(self.z,binding)
  except BaseException:self.z.close();raise
 def read(self,n):
  if n not in self.manifest['members']:raise Conflict('unknown member')
  m=self.manifest['members'][n];data=self.z.read(n)
  if len(data)!=m['bytes'] or digest(data)!=m['sha256']:raise Conflict('member integrity failed')
  return data
 def read_range(self,n,offset,length):
  if n not in self.manifest['members']:raise Conflict('unknown member')
  if type(offset) is not int or type(length) is not int or offset<0 or length<0 or offset+length>self.manifest['members'][n]['bytes']:raise Conflict('invalid range')
  with self.z.open(n) as f:f.seek(offset);return f.read(length)
 def close(self):self.z.close()
 def __enter__(self):return self
 def __exit__(self,*args):self.close()

class ObjectVersionReader:
 """Actual read path: one accepted manifest and shared bounded objects."""
 def __init__(self,manifest_path,binding,store,*,token=None,binding_id=None):
  self.binding=binding;self.token=token;self.binding_id=binding_id;self.store=store
  self.manifest=validate_manifest(path(manifest_path).read_bytes(),binding)
 def read(self,n):
  if n not in self.manifest['members']:raise Conflict('unknown member')
  return self.store.read(self.manifest['members'][n])
 def read_range(self,n,offset,length):
  if n not in self.manifest['members']:raise Conflict('unknown member')
  return self.store.read_range(self.manifest['members'][n],offset,length)
 def close(self):pass
 def __enter__(self):return self
 def __exit__(self,*args):self.close()

class VersionOutlet:
 def __init__(self,root,registry,*,expected_work_id):
  self.root=path(root);self.registry=registry;self.work_id=expected_work_id
  self._check()
 @classmethod
 def create(cls,root,registry,*,work_id,max_total_bytes=512*1024*1024):
  if not isinstance(work_id,str) or not work_id:raise Conflict('work identity required')
  if type(max_total_bytes) is not int or max_total_bytes<4096:raise Conflict('explicit viable byte budget required')
  config=encode({'kind':'isolated-version-outlet-chunks-v2','work_id':work_id,'max_total_bytes':max_total_bytes})
  if len(config)+1>max_total_bytes:raise Conflict('configuration exceeds total byte budget')
  root=path(root);root.mkdir(exist_ok=False);(root/'versions').mkdir();(root/'activations').mkdir();(root/'objects').mkdir()
  with (root/'OUTLET.json').open('xb') as f:f.write(config)
  return cls(root,registry,expected_work_id=work_id)
 def _check(self):
  path(self.root)
  for n in ('OUTLET.json','CURRENT.json','PREPARING.json','PREPARING.zip','PREPARING.manifest.json','WRITE.lock'):
   p=path(self.root/n)
   if p.exists() and not p.is_file():raise Conflict('non-regular control path')
  v=path(self.root/'versions')
  if not v.is_dir():raise Conflict('missing version directory')
  if not path(self.root/'activations').is_dir():raise Conflict('missing activation history')
  config=json.loads((self.root/'OUTLET.json').read_bytes())
  if set(config)!={'kind','work_id','max_total_bytes'} or config['kind']!='isolated-version-outlet-chunks-v2' or config['work_id']!=self.work_id or type(config['max_total_bytes']) is not int or config['max_total_bytes']<4096:raise Conflict('work lineage/budget differs')
  self.max_total_bytes=config['max_total_bytes']
  if not path(self.root/'objects').is_dir():raise Conflict('missing content objects')
  from chunk_storage import ChunkStore
  self.objects=ChunkStore(self.root/'objects',max_total_bytes=self.max_total_bytes,usage=self.payload_bytes)
 def payload_bytes(self):
  return sum(path(p).stat().st_size for p in self.root.rglob('*') if path(p).is_file())
 def _room(self,additional):
  if self.payload_bytes()+additional>self.max_total_bytes:raise Conflict('total retained/staging byte budget exceeded; no automatic deletion')
 def _activation(self,d):
  if not isinstance(d,dict) or set(d)!={'token','binding_id','archive_sha256','work_id','parent_token','operation','binding_sha256'}:
   raise Conflict('invalid activation fields')
  if (d['work_id']!=self.work_id or not isinstance(d['token'],str) or not re.fullmatch('[0-9a-f]{32}',d['token'])
      or not isinstance(d['binding_id'],str) or not d['binding_id'] or not hexhash(d['archive_sha256']) or not hexhash(d['binding_sha256'])):raise Conflict('invalid activation identity')
  if d['operation'] not in ('publish','rollback','restore') or (d['parent_token'] is not None and (not isinstance(d['parent_token'],str) or not re.fullmatch('[0-9a-f]{32}',d['parent_token']))):raise Conflict('invalid activation ancestry')
  return d
 def _current(self):
  self._check();p=self.root/'CURRENT.json'
  if not p.exists():return None
  raw=p.read_bytes();d=self._activation(json.loads(raw))
  if path(self.root/'activations'/(d['token']+'.json')).read_bytes()!=raw:raise Conflict('activation record differs')
  return d
 def _bound(self,d):
  b=resolve(self.registry,d['binding_id'])
  if b.work_id!=self.work_id or b.archive_sha256!=d['archive_sha256'] or digest(encode(vars(b)))!=d['binding_sha256']:raise Conflict('current external binding changed')
  return b
 def current_token(self):
  d=self._current();return d['token'] if d else None
 def open_current(self,*,expected_token=None):
  d=self._current()
  if d is None:raise Conflict('empty outlet')
  if expected_token is not None and expected_token!=d['token']:raise Conflict('current changed')
  b=self._bound(d)
  return ObjectVersionReader(self.root/'versions'/(b.content_id+'.json'),b,self.objects,token=d['token'],binding_id=d['binding_id'])
 def staging(self):
  self._check()
  return {n:filehash(self.root/n) for n in ('PREPARING.zip','PREPARING.json','PREPARING.manifest.json') if (self.root/n).exists()}
 def activate(self,archive,binding_id,*,expected_current,operation='publish',failpoint=None):
  """Publish OR roll back; both are a new activation token under identical CAS."""
  if operation not in ('publish','rollback','restore'):raise Conflict('choose publish, rollback or current restore')
  self._check();archive=path(archive)
  if archive.is_relative_to(self.root):raise Conflict('supply an external accepted archive, not an outlet alias')
  b=resolve(self.registry,binding_id)
  if b.work_id!=self.work_id:raise Conflict('different work lineage')
  with locked(self.root/'WRITE.lock'):
   self._check()
   if self.current_token()!=expected_current:raise Conflict('current changed; explicit refresh required')
   if self.staging():raise Conflict('unfinished stage; explicit recovery required')
   current=self._current();current_binding=self._bound(current) if current else None
   if operation=='publish':
    parent=current_binding.content_id if current_binding else None
    if b.parent_content_id!=parent:raise Conflict('accepted candidate parent is stale')
   elif operation=='restore':
    if not current or current['binding_id']!=binding_id or current['archive_sha256']!=b.archive_sha256:raise Conflict('restore only revalidates the current binding')
   else:
    if current_binding and current_binding.content_id==b.content_id:raise Conflict('rollback must select a different previously activated content version')
    cursor=current;seen=set();found=False
    while cursor:
     token=cursor['token']
     if token in seen:raise Conflict('cyclic activation history')
     seen.add(token)
     if cursor['binding_id']==binding_id and cursor['archive_sha256']==b.archive_sha256:
      if digest(encode(vars(b)))!=cursor['binding_sha256']:raise Conflict('historical external binding changed')
      found=True;break
     previous=cursor['parent_token']
     if previous is None:break
     if not isinstance(previous,str) or not re.fullmatch('[0-9a-f]{32}',previous):raise Conflict('invalid activation ancestor')
     cursor=self._activation(json.loads(path(self.root/'activations'/(previous+'.json')).read_bytes()))
     if cursor['token']!=previous or cursor['work_id']!=self.work_id:raise Conflict('invalid activation ancestry')
    if not found:raise Conflict('rollback requires a previously activated binding')
   d={'token':uuid.uuid4().hex,'binding_id':binding_id,'archive_sha256':b.archive_sha256,'work_id':self.work_id,'parent_token':expected_current,'operation':operation,'binding_sha256':digest(encode(vars(b)))}
   control_bytes=2*len(encode(d))
   stored=path(self.root/'versions'/(b.content_id+'.json'))
   stage=self.root/'PREPARING.zip'
   if stored.exists():
    self._room(control_bytes)
    with ObjectVersionReader(stored,b,self.objects) as r:
     for n in r.manifest['members']:r.read(n)
   else:
    self._room(archive.stat().st_size+control_bytes)
    starting_bytes=self.payload_bytes()
    with archive.open('rb') as src,stage.open('xb') as dst:
     copied=0
     while block:=src.read(1024*1024):
      if starting_bytes+copied+len(block)+control_bytes>self.max_total_bytes:raise Conflict('staging byte budget exceeded')
      dst.write(block);copied+=len(block)
     dst.flush();os.fsync(dst.fileno())
    if filehash(stage)!=b.archive_sha256:raise Conflict('archive not externally accepted')
    with VersionReader(stage,b) as r:
     raw=r.z.read('MANIFEST.json')
     self._room(len(raw)+control_bytes)
     self.objects.install_archive(r.z,r.manifest['members'])
    if resolve(self.registry,binding_id)!=b:raise Conflict('external binding changed during activation')
    if failpoint=='before_store':raise Conflict('injected before store')
    self._room(len(raw)+control_bytes)
    manifest_stage=self.root/'PREPARING.manifest.json'
    with manifest_stage.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    # Never expose a truncated immutable final name after process death.
    # The cooperative writer lock excludes a competing final-name publisher.
    if stored.exists():raise Conflict('unexpected concurrent manifest writer')
    os.rename(manifest_stage,stored)
    stage.unlink()
   if resolve(self.registry,binding_id)!=b:raise Conflict('external binding changed during activation')
   if failpoint=='after_store':raise Conflict('injected after store; current unchanged')
   self._room(control_bytes)
   with (self.root/'activations'/(d['token']+'.json')).open('xb') as f:f.write(encode(d));f.flush();os.fsync(f.fileno())
   pending=self.root/'PREPARING.json'
   with pending.open('xb') as f:f.write(encode(d));f.flush();os.fsync(f.fileno())
   if failpoint=='before_pointer':raise Conflict('injected before pointer replace')
   if resolve(self.registry,binding_id)!=b:raise Conflict('external binding changed before commit')
   os.replace(pending,self.root/'CURRENT.json')
   if failpoint=='after_pointer':raise Conflict('injected after pointer replace; inspect current')
   return d['token']
 def recover(self,*,expected_current,expected_staging):
  """Discard only exact observed temporary files; retain immutable versions."""
  self._check()
  with locked(self.root/'WRITE.lock'):
   if self.current_token()!=expected_current or self.staging()!=expected_staging:raise Conflict('recovery observations changed')
   for n in expected_staging:(self.root/n).unlink()
   return {'current_token':expected_current,'removed':sorted(expected_staging),'retained_versions':True}
