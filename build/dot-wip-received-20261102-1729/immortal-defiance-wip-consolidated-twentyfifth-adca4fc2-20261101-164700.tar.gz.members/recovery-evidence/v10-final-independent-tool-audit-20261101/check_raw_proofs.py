from pathlib import Path
from copy import deepcopy
import ast,json,hashlib,re
R=Path('.');C=R.parent/'v10-package-current-layout-20261101';A=R.parent/'v10-final-independent-tool-audit-20261101'
def ident(b):return {'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)}
def lock(x):return {k:x[k] for k in ('sha256','bytes')}
tree=ast.parse((C/'preview_v10_m5_inputs_final.py').read_bytes());constants={}
for n in tree.body:
 if isinstance(n,ast.Assign):
  try:value=ast.literal_eval(n.value)
  except (ValueError,TypeError):continue
  for target in n.targets:
   if isinstance(target,ast.Name):constants[target.id]=value
recipes=constants['FINAL_REVISION_RECIPES'];results=[]
def field_from_anchor(a):return f'segments[{int(a.split("-P")[1])-1}].en'
def setfield(d,f,v):
 if f=='chapter_title_en':d[f]=v
 else:d['segments'][int(re.fullmatch(r'segments\[(\d+)\]\.en',f)[1])]['en']=v
for r in recipes:
 uid=r['source_unit_id'];proofpath=R/r['proof_path'];proof=json.loads(proofpath.read_text());fullproof=proof
 if 'units' in proof:proof=next(x for x in proof['units'] if x['source_unit_id']==uid)
 author=fullproof.get('producer_task_id',fullproof.get('actual_producer_task_id',fullproof.get('actual_producer')))
 fields=[];spans=[]
 if uid in ('SU-001505','SU-001506'):
  old,new=proof['old_lock'],proof['new_lock']
  for x in proof['changes']:
   fields.append({'field':field_from_anchor(x['paragraph_id']),'old':x['en_before'],'new':x['en_after']});spans.append({'old_offset':x['raw_offset_before_zero_based'],'old':x['raw_old'],'new':x['raw_new']})
 elif uid=='SU-001510':
  old={'bytes':proof['before_file_bytes'],'sha256':proof['before_file_sha256']};new={'bytes':proof['after_file_bytes'],'sha256':proof['after_file_sha256']}
  fields=[{'field':proof['changed_fields'][0],'old':proof['before_en'],'new':proof['after_en']}]
  current=(R/f'translation/en/units/{uid}.json').read_bytes();needle=proof['after_en'].encode();assert current.count(needle)==1
  spans=[{'old_offset':current.index(needle),'old':proof['before_en'],'new':proof['after_en']}]
  header=(R/r['explanation_path']).read_text().split('\n\n')[1];author=re.search(r'`(/root/[^`]+)`',header)[1]
 elif uid=='SU-001569':
  old,new=proof['old'],proof['new']
  for x in proof['spans']:
   parts=x['json_pointer'].split('/');fields.append({'field':f'segments[{int(parts[2])}].en','old':x['old_complete_en'],'new':x['new_complete_en']});spans.append({'old_offset':x['raw_offset_zero_based'],'old':x['old_span'],'new':x['new_span']})
 else:
  old,new=proof['old_full_candidate'],proof['new_full_candidate']
  if 'exact_changed_fields' in proof:fields=[{'field':x['field'],'old':x['old_complete_value'],'new':x['new_complete_value']} for x in proof['exact_changed_fields']]
  elif 'complete_carriers' in proof:fields=[{'field':field_from_anchor(x['source']['paragraph_id']),'old':x['old_complete_en'],'new':x['new_complete_en']} for x in proof['complete_carriers']]
  else:
   raw=proof.get('raw_single_span',proof.get('raw_span'));fields=[{'field':raw['field'],'old':proof.get('complete_old_en',proof.get('old_complete_en')),'new':proof.get('complete_new_en',proof.get('new_complete_en'))}]
  rawspans=proof.get('raw_spans',[proof.get('raw_single_span',proof.get('raw_span'))])
  for x in rawspans:
   if 'word_offset_zero_based_bytes' in x:spans.append({'old_offset':x['minimal_offset_zero_based_bytes'],'old':x['removed_utf8'],'new':x['inserted_utf8']})
   else:spans.append({'old_offset':x['old_offset_zero_based_bytes'],'old':x['old_utf8'],'new':x['new_utf8']})
 assert lock(old)==r['old'] and lock(new)==r['new'] and author==r['producer_task_id'],uid
 assert fields==r['changed_fields'] and spans==r['raw_spans'],uid
 newraw=(R/f'translation/en/units/{uid}.json').read_bytes();assert ident(newraw)==lock(new)
 # Independent forward and backward byte proof; only selected originals read.
 shift=0;loc=[]
 for s in spans:
  oldb,newb=s['old'].encode(),s['new'].encode();where=s['old_offset']+shift
  assert newraw[where:where+len(newb)]==newb;loc.append((where,oldb,newb));shift+=len(newb)-len(oldb)
 oldraw=newraw
 for where,oldb,newb in loc[::-1]:oldraw=oldraw[:where]+oldb+oldraw[where+len(newb):]
 assert ident(oldraw)==lock(old),uid
 reconstructed=oldraw
 for s in spans[::-1]:
  where=s['old_offset'];oldb,newb=s['old'].encode(),s['new'].encode();assert reconstructed[where:where+len(oldb)]==oldb;reconstructed=reconstructed[:where]+newb+reconstructed[where+len(oldb):]
 assert reconstructed==newraw
 olddoc,newdoc=json.loads(oldraw),json.loads(newraw);restored=deepcopy(newdoc)
 for f in fields:setfield(restored,f['field'],f['old'])
 assert restored==olddoc,uid
 assert newdoc['notes']==olddoc['notes']
 first=newdoc['notes'].splitlines()[0].removeprefix('M5 producer rationale: ');header=(R/first).read_text().split('\n\n')[1]
 assert re.search(r'`(/root/[^`]+)`',header)[1]==author
 results.append({'source_unit_id':uid,'author':author,'raw_spans':len(spans),'changed_fields':[f['field'] for f in fields],'all_unlisted_fields_and_annotations_equal':True,'first_notes_exact':True,'old':ident(oldraw),'new':ident(newraw)})
# Eleventh successor: independently use producer JSON, not embedded recipe.
path=R/'data/editorial/m5/local-20261031/v10-1468-1475/local-issues/producer/1471-glimpsing-successor.json';d=json.loads(path.read_text());raw=(R/'translation/en/units/SU-001471.json').read_bytes();s=d['raw_single_span'];offset=s['old_offset_zero_based_bytes'];assert raw[offset:offset+3]==b'ing';oldraw=raw[:offset]+b'e'+raw[offset+3:];assert ident(raw)==lock(d['new_complete_candidate']) and ident(oldraw)==lock(d['old_complete_candidate']);old,new=json.loads(oldraw),json.loads(raw);restored=deepcopy(new);restored['segments'][18]['en']=d['old_complete_en'];assert restored==old and new['notes']==old['notes'];assert new['segments'][18]['en']==d['new_complete_en'];assert d['producer_task_id']=='/root/resume_1323_1330_drafts';results.append({'source_unit_id':'SU-001471','author':d['producer_task_id'],'raw_spans':1,'changed_fields':['segments[18].en'],'all_unlisted_fields_and_annotations_equal':True,'first_notes_exact':True,'old':ident(oldraw),'new':ident(raw)})
# Prefixes selected in final locks; prior1471 prefix separate and exact.
L=json.loads((C/'FINAL-current-successor-locks.json').read_text())
for x in L['preserved_signed_prefixes']:assert ident((R/x['path']).read_bytes()[:x['bytes']])==lock(x)
p=R/'data/editorial/m5/local-20261031/v10-1468-1475/production-notes.md';assert ident(p.read_bytes()[:60271])=={'bytes':60271,'sha256':'8A2B4AFB41BE1AA68704D3EFFED78DC7E146F4E1E0EEC800D74BA1A93D9B6790'}
assert {x['source_unit_id'] for x in results}=={f'SU-{n:06d}' for n in [1471,1505,1506,1510,1516,1523,1548,1569,1572,1579,1598]}
assert [x['source_unit_id'] for x in results if 'chapter_title_en' in x['changed_fields']]==['SU-001523']
(A/'independent-raw-proof-results.json').write_text(json.dumps({'passed':True,'eleven':results,'seven_final_prefixes_plus_prior1471':True},indent=2)+'\n');print(json.dumps({'passed':True,'exact_original_proof_recipe_matches':10,'independent_full_raw_and_parsed_proofs':11,'protected_prefixes':8,'title_change_only':1523,'span_count_1569':12}))
