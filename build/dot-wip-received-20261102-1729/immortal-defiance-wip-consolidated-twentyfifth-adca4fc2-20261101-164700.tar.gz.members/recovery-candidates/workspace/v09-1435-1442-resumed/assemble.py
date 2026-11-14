from pathlib import Path
import json,sys,hashlib
b=Path(__file__).parent
x=json.loads((b/'source-reading.json').read_text())
u=int(sys.argv[1]);uid=f'SU-{u:06d}';title=sys.argv[2]
es=(b/f'working/{u}-en.txt').read_text().strip().split('\n\n')
ps=[p for p in x['paragraphs'] if p['source_unit_id']==uid]
assert len(es)==len(ps)==x['units'][uid]['paragraph_count']
d={'schema_version':1,'source_unit_id':uid,'source_critical_sha256':x['units'][uid]['critical_sha256'],'status':'draft','chapter_title_en':title,'notes':f'data/editorial/m5/local-20261030/v09-1435-1442/production-{uid}.md','segments':[{'target_segment_id':f'{uid}-T{i:04d}','source_paragraph_ids':[p['paragraph_id']],'en':e} for i,(p,e) in enumerate(zip(ps,es),1)]}
cs={}
for path in list(b.glob('local-surfaces-*/producer/carrier*.jsonl'))+list(b.glob('local-names-*/producer/carrier*.jsonl')):
 for l in path.read_text().splitlines():
  c=json.loads(l)
  if c['source_paragraph_id'].startswith(uid+'-'):cs[c['source_paragraph_id']]=c
# Exact known successor only; producer calls assembly only after independent closure.
if u==1441:
 c=json.loads((b/'local-names-01/producer-successor/P42-P2-carrier.jsonl').read_text());assert c['source_paragraph_id']=='SU-001441-P0042';cs[c['source_paragraph_id']]=c
for pid,c in cs.items():
 z=next(s for s in d['segments'] if s['source_paragraph_ids']==[pid]);assert z['en']==c['en']
 if c.get('notes'):z['notes']=c['notes']
for pid,note in json.loads((b/'ordinary-notes.json').read_text()).items():
 if pid.startswith(uid+'-'):
  z=next(s for s in d['segments'] if s['source_paragraph_ids']==[pid]);assert 'notes' not in z;z['notes']=note
(b/'candidates').mkdir(exist_ok=True);p=b/'candidates'/f'{uid}.json';assert not p.exists(),p
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');a=p.read_bytes();print(p,len(a),hashlib.sha256(a).hexdigest().upper())
