from pathlib import Path
import json,hashlib,csv,sys
b=Path(__file__).resolve().parents[1];r=b.parent/'immortal-defiance-translation';formal=r/'data/editorial/m5/local-20261031/v10-1476-1483';out=b/'final-candidates';out.mkdir(exist_ok=True)
carriers=[json.loads(l) for l in (formal/'local-names-01/producer-successor/A-directed-P2-carriers.jsonl').read_text().splitlines()]
def lock(p):
 a=p.read_bytes();return len(a),hashlib.sha256(a).hexdigest().upper()
for n in [1478,1479]:
 p=b/f'candidates/SU-{n:06d}.json';old=json.loads(p.read_text());new=json.loads(p.read_text());count=0
 for s in new['segments']:
  c=next((x for x in carriers if s['source_paragraph_ids']==[x['source_paragraph_id']]),None)
  if c:
   assert s['en'].replace('Fellow Daoist','Fellow Cultivator')==c['en'];assert not c['notes'];assert not s.get('notes');s['en']=c['en'];count+=1
 assert count==(3 if n==1478 else 2)
 dest=out/p.name;assert not dest.exists();dest.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n');print(dest,lock(dest))
 # all other paragraph fields and all metadata equal
 for a,z in zip(old['segments'],new['segments']):
  if a['en']!=z['en']:assert a['en'].replace('Fellow Daoist','Fellow Cultivator')==z['en']
  assert {k:v for k,v in a.items() if k!='en'}=={k:v for k,v in z.items() if k!='en'}
 assert {k:v for k,v in old.items() if k!='segments'}=={k:v for k,v in new.items() if k!='segments'}
 if n==1478:
  c=json.loads((formal/'local-surfaces-02/producer/carrier.jsonl').read_text());s=next(x for x in new['segments'] if x['source_paragraph_ids']==[c['source_paragraph_id']]);assert s['en']==c['en'] and s['notes']==c['notes']
# narrow standard QA only, no formal outputs
fields=['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes'];src=json.loads((b/'source-reading.json').read_text());st=b/'final-1478-1479-status.tsv'
with st.open('w') as f:
 w=csv.DictWriter(f,fieldnames=fields,delimiter='\t');w.writeheader()
 for p in sorted(out.glob('*.json')):
  j=json.loads(p.read_text());u=src['units'][j['source_unit_id']];w.writerow(dict(zip(fields,[j['source_unit_id'],'V10',u['declared_start'],'draft',j['source_critical_sha256'],'2026-10-31','Final candidate validation only; not formal installation.'])))
sys.path.insert(0,'scripts');import novel_pipeline as p
*_,corpus,sha=p._current_corpus_for_assembly();qa=p.validate_translation_units(corpus,translation_dir=out,status_path=st,pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True);(b/'final-1478-1479-qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n');print(json.dumps(qa,ensure_ascii=False))
