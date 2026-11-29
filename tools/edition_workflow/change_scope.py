"""Mechanical difference inventory, not semantic recall or literary judgment."""
import json,zipfile,csv,io
from version_outlet import Conflict,digest,encode

def derive(parent_archive,candidate_archive):
 with zipfile.ZipFile(parent_archive) as old,zipfile.ZipFile(candidate_archive) as new:
  before=json.loads(old.read('MANIFEST.json'));after=json.loads(new.read('MANIFEST.json'))
  changed=[];records={};opaque=[]
  for name in sorted(set(before['members'])|set(after['members'])):
   a=before['members'].get(name);b=after['members'].get(name)
   if a==b:continue
   changed.append({'member':name,'before':a,'after':b})
   def content(z,meta):
    if meta is None:return b''
    raw=z.read(name)
    if len(raw)!=meta['bytes'] or digest(raw)!=meta['sha256']:raise Conflict('scope source member differs')
    return raw
   left=content(old,a);right=content(new,b)
   if name.endswith('.bilingual.jsonl'):
    def rows(raw):
     result={}
     for line in raw.splitlines():
      r=json.loads(line);key=r['target_segment_id']
      if key in result:raise Conflict('duplicate target identity')
      result[key]=digest(encode(r))
     return result
    x,y=rows(left),rows(right)
    records[name]=[{'id':k,'before':x.get(k),'after':y.get(k)} for k in sorted(set(x)|set(y)) if x.get(k)!=y.get(k)]
   elif name.startswith('dictionary/') and name.endswith('.tsv'):
    def rows(raw):
     if not raw:return {}
     reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t');column=reader.fieldnames[0];result={}
     for row in reader:
      key=row[column]
      if not key or key in result:raise Conflict('ambiguous dictionary owner')
      result[key]=digest(encode(row))
     return result
    x,y=rows(left),rows(right)
    records[name]=[{'id':k,'before':x.get(k),'after':y.get(k)} for k in sorted(set(x)|set(y)) if x.get(k)!=y.get(k)]
   else:opaque.append(name)
  return {'kind':'mechanical-change-scope-v1','before_source_basis':before['source_basis'],'after_source_basis':after['source_basis'],
          'changed_members':changed,'changed_records':records,'opaque_member_changes':opaque,
          'semantic_recall':'not mechanically established; independent reviewers must judge affected uses and dependencies'}
