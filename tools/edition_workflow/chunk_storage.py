"""Immutable plaintext-addressed objects, not an acceptance or transaction layer.
Caller holds cooperative writer lock and authenticates transport/manifest. Failed
imports can retain valid orphan objects; they count against budget. No GC.
"""
import hashlib
import json
import os
import re
import stat
from pathlib import Path
import uuid
import zlib
# Delay shared error/path imports: version_outlet imports this storage primitive.
def _conflict(message):
 from version_outlet import Conflict
 return Conflict(message)
def path(value):
 from version_outlet import path as safe_path
 return safe_path(value)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def hexhash(value):return isinstance(value,str) and re.fullmatch('[0-9a-f]{64}',value) is not None

_MOUNT_POINT=getattr(stat,'IO_REPARSE_TAG_MOUNT_POINT',None)
MAX_CHUNK=1024*1024
MIN_CHUNK=32*1024
TARGET_LINES=128

def chunks_for(name,raw):
 if not isinstance(raw,bytes):raise _conflict('byte payload required')
 if not raw:return []
 if len(raw)<=MIN_CHUNK:return [raw]
 result=[];pending=bytearray();last_unit=None
 for line in raw.splitlines(keepends=True):
  unit=None
  if name=='immortal-defiance.bilingual.jsonl':
   target=json.loads(line)['target_segment_id'];unit=target[:9] if target.startswith('SU-') else 'metadata'
   if pending and unit!=last_unit:result.append(bytes(pending));pending.clear()
   last_unit=unit
  # Anchor chosen only from content, not preceding byte positions.
  if pending and len(pending)>=MIN_CHUNK and int.from_bytes(hashlib.sha256(line).digest()[:2],'big')%TARGET_LINES==0:
   result.append(bytes(pending));pending.clear()
  view=memoryview(line)
  while view:
   take=min(MAX_CHUNK-len(pending),len(view));pending.extend(view[:take]);view=view[take:]
   if len(pending)==MAX_CHUNK:result.append(bytes(pending));pending.clear()
 if pending:result.append(bytes(pending))
 return result

def build_members(payload):
 return {n:{'bytes':len(raw),'sha256':digest(raw),'chunks':[{'bytes':len(c),'sha256':digest(c)} for c in chunks_for(n,raw)]} for n,raw in payload.items()}

def validate_spec(spec):
 if not isinstance(spec,dict) or set(spec)!={'bytes','sha256','chunks'} or type(spec['bytes']) is not int or spec['bytes']<0 or not hexhash(spec['sha256']) or not isinstance(spec['chunks'],list):raise _conflict('invalid chunk member')
 total=0
 for c in spec['chunks']:
  if not isinstance(c,dict) or set(c)!={'bytes','sha256'} or type(c['bytes']) is not int or not 0<c['bytes']<=MAX_CHUNK or not hexhash(c['sha256']):raise _conflict('invalid chunk reference')
  total+=c['bytes']
 if total!=spec['bytes'] or (total==0 and spec['sha256']!=digest(b'')):raise _conflict('chunk total mismatch')
 return spec

class ChunkStore:
 def __init__(self,root,*,max_total_bytes,usage=None):
  self.root=path(root)
  if not self.root.is_dir():raise _conflict('existing object root required')
  if type(max_total_bytes) is not int or max_total_bytes<1:raise _conflict('positive object budget required')
  self.max_total_bytes=max_total_bytes;self.usage=usage or self.logical_bytes
 def logical_bytes(self):
  return sum(path(p).stat().st_size for p in self.root.rglob('*') if path(p).is_file())
 def object_path(self,sha):
  if not hexhash(sha):raise _conflict('invalid object identity')
  return path(self.root/sha[:2]/(sha+'.z'))
 def _checked_object(self,sha):
  if not hexhash(sha):raise _conflict('invalid object identity')
  p=self.root/sha[:2]/(sha+'.z')
  # One non-following stat per component; keep validating every object open.
  # As with path(), cooperative writers only: this is not race hardening.
  try:
   for q in (*reversed(p.parents),p):
    info=q.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info,'st_reparse_tag',0)==_MOUNT_POINT:
     raise _conflict('linked path')
  except (FileNotFoundError,NotADirectoryError) as e:raise _conflict('missing/oversize object') from e
  if not stat.S_ISREG(info.st_mode) or info.st_size>MAX_CHUNK+4096:raise _conflict('missing/oversize object')
  return p
 def _load(self,c):
  p=self._checked_object(c['sha256'])
  packed=p.read_bytes();d=zlib.decompressobj()
  try:raw=d.decompress(packed,c['bytes']+1)
  except zlib.error as e:raise _conflict('corrupt object') from e
  if len(raw)!=c['bytes'] or not d.eof or d.unused_data or d.unconsumed_tail or digest(raw)!=c['sha256']:raise _conflict('object integrity differs')
  return raw
 def _put(self,c,raw,*,_budget=None):
  if len(raw)!=c['bytes'] or digest(raw)!=c['sha256']:raise _conflict('incoming chunk differs')
  p=self.object_path(c['sha256'])
  if p.exists():self._load(c);return False
  packed=zlib.compress(raw,6)
  used=self.usage() if _budget is None else _budget[0]
  if used+len(packed)>self.max_total_bytes:raise _conflict('shared/staged object budget exceeded')
  p.parent.mkdir(exist_ok=True);path(p.parent)
  temporary=p.parent/(c['sha256']+'.'+uuid.uuid4().hex+'.tmp')
  try:
   with temporary.open('xb') as f:f.write(packed);f.flush();os.fsync(f.fileno())
   if p.exists():raise _conflict('concurrent object writer; external lock required')
   os.rename(temporary,p)
   if _budget is not None:_budget[0]+=len(packed)
  finally:
   if temporary.exists():temporary.unlink()
  return True
 def install_archive(self,z,members):
  """z is the caller's authenticated, held ZipFile; no archive path reopen.
  Caller validates exact outer inventory. No object removal on partial failure.
  """
  # Local to this call, under the caller's existing writer lock. Count all
  # retained/staged/orphan bytes once, then account actual compressed writes.
  # No cross-call cache can conceal bytes left by a failed earlier import.
  budget=[self.usage()];added=0;reused=0
  try:
   if budget[0]>self.max_total_bytes:raise _conflict('existing usage exceeds budget')
   for n,spec in members.items():
    validate_spec(spec);h=hashlib.sha256()
    if z.getinfo(n).file_size!=spec['bytes']:raise _conflict('transport member length differs')
    with z.open(n) as f:
     for c in spec['chunks']:
      raw=f.read(c['bytes']);h.update(raw)
      if self._put(c,raw,_budget=budget):added+=1
      else:reused+=1
     if f.read(1) or h.hexdigest()!=spec['sha256']:raise _conflict('transport member digest differs')
  finally:
   # This also runs on failures. Valid objects remain, temporary writes are
   # cleaned by _put; any unaccounted net drift fails closed. This is not a
   # substitute for locking against other writers or hostile same-user races.
   actual=self.usage()
   if actual!=budget[0] or actual>self.max_total_bytes:raise _conflict('object import usage drift/budget exceeded')
  return {'added_chunk_references':added,'reused_chunk_references':reused,'logical_bytes':actual}
 def read_range(self,spec,offset,length):
  validate_spec(spec)
  if type(offset) is not int or type(length) is not int or offset<0 or length<0 or offset+length>spec['bytes']:raise _conflict('invalid member range')
  if length==0:return b''
  out=[];start=0;end=offset+length
  for c in spec['chunks']:
   stop=start+c['bytes']
   if stop>offset and start<end:out.append(self._load(c)[max(0,offset-start):min(c['bytes'],end-start)])
   start=stop
   if start>=end:break
  return b''.join(out)
 def read(self,spec):
  raw=self.read_range(spec,0,spec['bytes'])
  if digest(raw)!=spec['sha256']:raise _conflict('member integrity differs')
  return raw
