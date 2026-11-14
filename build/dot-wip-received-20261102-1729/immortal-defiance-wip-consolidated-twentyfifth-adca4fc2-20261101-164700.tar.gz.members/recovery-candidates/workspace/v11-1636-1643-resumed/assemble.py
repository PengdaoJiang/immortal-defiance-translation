from pathlib import Path
import json,sys,hashlib
b=Path(__file__).parent
x=json.loads((b/'source-reading.json').read_text())
u=int(sys.argv[1]);uid=f'SU-{u:06d}';title=sys.argv[2]
es=[v for v in (b/f'working/{u}-en.txt').read_text().strip().splitlines() if v.strip()]
ps=[p for p in x['paragraphs'] if p['source_unit_id']==uid]
assert len(es)==len(ps)==x['units'][uid]['paragraph_count']
d={'schema_version':1,'source_unit_id':uid,'source_critical_sha256':x['units'][uid]['critical_sha256'],'status':'draft','chapter_title_en':title,'notes':f'data/editorial/m5/local-20261101/v11-1636-1643/production-{uid}.md','segments':[{'target_segment_id':f'{uid}-T{i:04d}','source_paragraph_ids':[p['paragraph_id']],'en':e} for i,(p,e) in enumerate(zip(ps,es),1)]}
cs={}
for path in list(b.glob('local-issues-*/producer/carrier*.jsonl'))+list(b.glob('local-surfaces-*/producer/carrier*.jsonl'))+list(b.glob('local-names-*/producer/carrier*.jsonl'))+list(b.glob('local-culture-*/producer/*carrier*.jsonl')):
 for l in path.read_text().splitlines():
  c=json.loads(l)
  if c.get('source_paragraph_id',c.get('paragraph_id')).startswith(uid+'-'):cs[c.get('source_paragraph_id',c.get('paragraph_id'))]=c
for pid,c in cs.items():
 z=next(s for s in d['segments'] if s['source_paragraph_ids']==[pid]);assert z['en']==c['en']
 if c.get('notes'):z['notes']=' '.join(c['notes']) if isinstance(c['notes'],list) else c['notes']
for pid,note in json.loads((b/'ordinary-notes.json').read_text()).items():
 if pid.startswith(uid+'-'):
  z=next(s for s in d['segments'] if s['source_paragraph_ids']==[pid]);assert 'notes' not in z;z['notes']=note
(b/'candidates').mkdir(exist_ok=True);p=b/'candidates'/f'{uid}.json';assert not p.exists(),p
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');a=p.read_bytes();print(p,len(a),hashlib.sha256(a).hexdigest().upper())
