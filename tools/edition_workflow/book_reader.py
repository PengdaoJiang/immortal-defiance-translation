"""Book views pinned to one accepted version handle, with a trusted renderer.

The caller obtains version_reader from VersionOutlet.open_current and supplies
its application-pinned canonical renderer, never code extracted from an archive.
"""
import json
from version_outlet import Conflict,digest
class BookReader:
 def __init__(self,version_reader,renderer):
  self.version=version_reader;self.renderer=renderer;self.cache={}
  m=json.loads(version_reader.read('manifest.json'))
  if m.get('kind')!='bound-master-content-manifest-v1':
   # Initial frozen parent has no new index. One verified read keeps rollback
   # readable; no legacy acceptance pipeline is invoked on this fallback.
   from book_contract import index_for
   raw=version_reader.read('immortal-defiance.bilingual.jsonl');self.index=index_for(raw)
   for c in self.index['chunks']:
    part=raw[c['offset']:c['offset']+c['bytes']].decode('utf-8').splitlines(keepends=True)
    self.cache[c['unit']]=self.cache.get(c['unit'],())+tuple(part)
  else:self.index=m['bilingual_index']
  offset=0
  if self.index['member']!='immortal-defiance.bilingual.jsonl':raise Conflict('unexpected bilingual index member')
  for c in self.index['chunks']:
   if type(c['offset']) is not int or c['offset']!=offset or type(c['bytes']) is not int or c['bytes']<=0:raise Conflict('bad book chunk')
   offset+=c['bytes']
  if offset!=version_reader.manifest['members'][self.index['member']]['bytes']:raise Conflict('book index coverage differs')
 def read(self,name):return self.version.read(name)
 @staticmethod
 def unit(target):return target[:9] if target.startswith('SU-') else 'metadata'
 def lines_for(self,unit):
  if unit not in self.cache:
   chunks=[c for c in self.index['chunks'] if c['unit']==unit]
   if not chunks:raise Conflict('unit absent')
   lines=[]
   for c in chunks:
    data=self.version.read_range(self.index['member'],c['offset'],c['bytes'])
    if len(data)!=c['bytes'] or digest(data)!=c['sha256']:raise Conflict('chunk integrity differs')
    part=data.decode('utf-8').splitlines(keepends=True)
    if len(part)!=c['records'] or any(self.unit(json.loads(x)['target_segment_id'])!=unit for x in part):raise Conflict('chunk records differ')
    lines.extend(part)
   self.cache[unit]=tuple(lines)
  return self.cache[unit]
 def render(self,*,chapter=None,metadata=False,lookup_note=None,lookup_original=None,note_sha256=None):
  if sum((chapter is not None,bool(metadata),lookup_note is not None,lookup_original is not None))!=1:raise Conflict('choose one view')
  origin=lookup_note or lookup_original
  if note_sha256 and not origin:raise Conflict('note digest requires note lookup')
  units={chapter if chapter is not None else 'metadata' if metadata else self.unit(origin)}
  if origin:
   rows=[json.loads(x) for x in self.lines_for(self.unit(origin))];matches=[r for r in rows if r['target_segment_id']==origin]
   if len(matches)!=1:raise Conflict('origin missing/duplicate')
   for ref in matches[0].get('reader_note_refs',[]):
    if note_sha256 is None or ref['reader_sha256']==note_sha256:units.add(self.unit(ref['after_target_id']))
  for unit in units:self.lines_for(unit)
  lines=[];seen=set()
  for c in self.index['chunks']:
   if c['unit'] in units and c['unit'] not in seen:lines.extend(self.lines_for(c['unit']));seen.add(c['unit'])
  r=self.renderer
  if chapter is not None:return r.render_master_chapter(iter(lines),chapter)
  if metadata:return r.render_master_metadata(iter(lines))
  if lookup_note is not None:return r.lookup_master_note(iter(lines),lookup_note,note_sha256)
  return r.lookup_master_original(iter(lines),lookup_original,note_sha256)
