"""Real final P metadata only. No target/source payloads, pipeline imports or QA."""
from pathlib import Path
import json,hashlib,collections
R=Path(__file__).resolve().parents[5];O=Path(__file__).resolve().parent;P='data/editorial/m6/v09/volume-producer-final-20261114/';S='data/editorial/m6/technical-20261106/v09-retained-selection-20261113/SELECTION.json'
cache={};pins={}
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(p):
 assert not p.startswith(('translation/','data/source/'))
 b=(R/p).read_bytes();return dict(path=p,bytes=len(b),sha256=sha(b))
def verify(r):
 q=identity(r['path']);assert q['bytes']==r['bytes'] and q['sha256']==r['sha256'].lower(),r['path'];pins[r['path']]=q;return q
def doc(p):
 if p not in cache:cache[p]=json.loads((R/p).read_bytes())
 return cache[p]
def ptr(v,p):
 for k in p.strip('/').split('/'):v=v[int(k)] if type(v) is list else v[k]
 return v
assert identity(P+'output-locks.json')==dict(path=P+'output-locks.json',bytes=5498,sha256='85d0d808705702e5e696b1dcc81980029236df110edb68219c476886ebcd9c20');pins[P+'output-locks.json']=identity(P+'output-locks.json')
p=doc(P+'output-locks.json');i=doc(P+'input-locks.json');d=doc(P+'changes.json');changes=d['changes']
for r in p['files']+p['independent_working_excerpts']+p['inherited_note_attachments']:verify(r)
assert len(changes)==d['change_count']==102 and len({(x['path'],x['pointer']) for x in changes})==102
assert len({x['path'] for x in changes})==67
assert sum(x['pointer'].endswith('/en') for x in changes)==95
assert [x['source_unit_id'] for x in changes if x['pointer']=='/notes']==['SU-001390','SU-001395','SU-001396','SU-001404','SU-001421','SU-001441','SU-001442']
verify(i['whole_baseline_binding']['input']);base=doc(i['whole_baseline_binding']['input']['path']);bases={r['path']:r for r in base['target_bases']};assert len(bases)==345
for component in i['inherited_component_roots']:
 verify(component['root'])
 for r in component['locked_children']:verify(r)
components={x['root']['path']:x for x in i['inherited_component_roots']};assert len(components)==22
revisions=collections.Counter();mapping=[]
for index,c in enumerate(changes):
 prov=c['inherited_object_provenance'];verify(prov['root']);verify(prov['changes']);assert prov['root']['path'] in components
 assert prov['changes'] in components[prov['root']['path']]['locked_children']
 old=ptr(doc(prov['changes']['path']),prov['pointer']);assert old==prov['original_object']
 assert all(k in c and c[k]==v for k,v in old.items()),index
 assert c['op']=='replace' and c['before_present'] is True and c['after_present'] is True
 assert type(c['before']) is type(c['after']) is str and c['before']!=c['after']
 b=c.get('base');ref=b if b else {'path':c['path'],'bytes':c['base_file_bytes'],'sha256':c['base_file_sha256']}
 assert all(ref[k]==bases[c['path']][k] for k in('path','bytes','sha256')),index
 if 'git_blob' in ref:assert ref['git_blob']==bases[c['path']]['git_blob']
 if 'base_git_blob' in c:assert c['base_git_blob']==bases[c['path']]['git_blob']
 revisions[(b['commit'] if b else c['base_git_revision'])]+=1
 mapping.append(dict(final_index=index,original_root=prov['root'],original_delta=prov['changes'],original_pointer=prov['pointer'],original_object_subset_unchanged=True))
attachments={r['path']:r for r in p['inherited_note_attachments']};notes=[]
for index,c in enumerate(changes):
 if c['pointer']!='/notes':continue
 assert c['attachment'] in attachments and c['after']==c['before']+'\nM6 factual correction: '+c['attachment']
 notes.append(dict(final_index=index,path=c['path'],pointer=c['pointer'],old_note_path=c['before'],attachment=attachments[c['attachment']],complete_original_value_preserved_as_prefix=True))
assert identity(S)['sha256']=='a70afb31473d20ac18438a19385b90952225d83022a2d90e9963ad0948545fc0'
old=doc(S);byaddress={(c['path'],c['pointer']):(n,c) for n,c in enumerate(changes)};overlap=[];remaining=[]
for item in old['fields']:
 address=(item['path'],item['pointer'])
 if address in byaddress:
  n,c=byaddress[address];assert c['before']==item['after'];overlap.append(dict(path=address[0],pointer=address[1],old_delta=item['delta'],old_delta_pointer=item['delta_pointer'],old_adjudication=item['adjudication'],new_index=n,before_equals_old_approved_after=True,before_sha256=sha(c['before'].encode()),after_sha256=sha(c['after'].encode())))
 else:remaining.append(dict(path=address[0],pointer=address[1],field_kind=item['field_kind'],old_after_sha256=item['after_sha256']))
result={'status':'P102 metadata and old-selection comparison verified; genuine final C/A pending','root':pins[P+'output-locks.json'],'counts':dict(new_fields=102,new_en=95,new_unit_notes=7,files=67,old_fields=389,overlap=len(overlap),old_not_selected_by_P102=len(remaining)),'old_selection':identity(S),'overlap':overlap,'old_not_selected':remaining,'new_unit_notes':notes,'object_inheritance':mapping,'revision_counts':dict(revisions),'verified_metadata':list(pins.values()),'source_or_target_payload_reads':0,'current_target_revalidation':'not repeated; uses previously verified389 after values and frozen345 base identities','literary_status':'P proposal only; no inferred A supersession or final acceptance'}
(O/'P102_RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['counts']);print('revisions',len(revisions));print('nonEN_old_not_selected',dict(collections.Counter(x['field_kind'] for x in remaining)))
