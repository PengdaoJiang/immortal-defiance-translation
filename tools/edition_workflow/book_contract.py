"""Deterministic book metadata checks at export/acceptance, not read hot path."""
import json,zipfile
from version_outlet import Conflict,digest,encode

def index_for(raw):
 chunks=[];offset=0;current=None
 for line in raw.splitlines(keepends=True):
  row=json.loads(line);target=row['target_segment_id'];unit=target[:9] if target.startswith('SU-') else 'metadata'
  if current is None or current['unit']!=unit:
   current={'unit':unit,'offset':offset,'bytes':0,'records':0};chunks.append(current)
  current['bytes']+=len(line);current['records']+=1;offset+=len(line)
 for c in chunks:c['sha256']=digest(raw[c['offset']:c['offset']+c['bytes']])
 return {'member':'immortal-defiance.bilingual.jsonl','chunks':chunks}

def validate(candidate,parent):
 with zipfile.ZipFile(candidate) as z,zipfile.ZipFile(parent) as p:
  outer=json.loads(z.read('MANIFEST.json'));m=json.loads(z.read('manifest.json'))
  if m.get('kind')!='bound-master-content-manifest-v1' or encode(m['source_basis'])!=encode(outer['source_basis']):raise Conflict('book source metadata differs')
  if 'source_overlay_sha256' in outer['source_basis']:
   if outer['source_basis']['source_overlay_sha256']!=digest(z.read('source-corrections.json')):raise Conflict('source correction overlay differs')
  if m['english_sha256']!=digest(z.read('immortal-defiance.en.txt')) or m['bilingual_sha256']!=digest(z.read('immortal-defiance.bilingual.jsonl')):raise Conflict('master metadata differs')
  if m['inherited_frozen_manifest_sha256']!=digest(p.read('manifest.json')):raise Conflict('parent native manifest differs')
  for field,prefix in [('reader_contract','reader/'),('auxiliary_dictionary_snapshot','dictionary/')]:
   expected={n:digest(z.read(n)) for n in outer['members'] if n.startswith(prefix)}
   if m[field]!=expected:raise Conflict('auxiliary metadata differs')
  if encode(m['bilingual_index'])!=encode(index_for(z.read('immortal-defiance.bilingual.jsonl'))):raise Conflict('derived book index differs')
