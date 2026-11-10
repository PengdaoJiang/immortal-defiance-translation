import sys,pathlib,json,subprocess
sys.path.insert(0,str(pathlib.Path('scripts/optimized_translation').resolve()))
from mainline_bridge import Snapshot,sha
from scoped_source import read
BASE='73b468c49935d34c5fa9284f6c922270134b7390'
INDEX='../pinned-source-index-v2.json'; INDEX_SHA='9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
s=Snapshot('.',BASE,INDEX,INDEX_SHA)
a,b=map(int,sys.argv[1:3]);mode=sys.argv[3] if len(sys.argv)>3 else 'bi'
ids=[f'SU-{n:06d}' for n in range(a,b+1)]; src=read(s,INDEX,INDEX_SHA,ids)
print('SOURCE_BYTES',src['read_bytes'])
for uid in ids:
 u=next(r for r in src['units'] if r['source_unit_id']==uid);d=s.doc(f'translation/en/units/{uid}.json'); ps={r['paragraph_id']:r for r in src['paragraphs'] if r['source_unit_id']==uid}
 print('\nUNIT',uid,'SOURCE',json.dumps(u,ensure_ascii=False)); print('TARGET METADATA',json.dumps({k:v for k,v in d.items() if k!='segments'},ensure_ascii=False))
 if mode=='meta':
  print('NOTE_COUNTS',len([x for x in d['segments'] if 'notes'in x]),len([x for x in d['segments'] if 'notes'not in x]));continue
 changes=[]
 if mode=='en':
  p=pathlib.Path('data/editorial/m6/v08/read-939-954-continuation-20261110/changes.json')
  if p.exists(): changes=json.loads(p.read_text())['changes']
 for i,t in enumerate(d['segments']):
  if mode=='interface' and ((int(uid[-6:])==938 and i<len(d['segments'])-10) or (int(uid[-6:])==955 and i>=10)):continue
  p=ps[t['source_paragraph_ids'][0]]
  print(p['paragraph_id'], 'T',t['target_segment_id'])
  if mode!='en': print('ZH',p['zh_critical'])
  en=next((c['after'] for c in changes if c['target_segment_id']==t['target_segment_id'] and c['pointer'].endswith('/en')),t['en'])
  print('EN',en)
  if mode=='en' and 'notes' in t: print('NOTE',json.dumps(t['notes'],ensure_ascii=False))
  if mode!='en': print('NOTE',json.dumps(t['notes'],ensure_ascii=False) if 'notes'in t else '<MISSING>');print('OTHER',json.dumps({k:v for k,v in t.items() if k not in ['en','notes','target_segment_id','source_paragraph_ids']},ensure_ascii=False))
