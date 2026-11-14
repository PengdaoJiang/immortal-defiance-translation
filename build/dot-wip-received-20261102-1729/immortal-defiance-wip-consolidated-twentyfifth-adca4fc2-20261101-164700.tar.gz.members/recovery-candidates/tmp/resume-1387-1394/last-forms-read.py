from pathlib import Path
import sys,json
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();out=[];C='340d9c4e502b9ae3a60f0f9593f50b4d82941674';bp='data/nomenclature/batches/attempts/'
for fam,stem,chosen in [('0080','next-locals-20261025','rework-01-20261015'),('WANGLIN','final-m2-promotion-20261018','final-20261013')]:
 f=r/(bp+f'M3-N2N4-20261011-{fam}.{stem}.producer'+('.reading.json' if fam=='0080' else '.json'));doc=json.loads(f.read_text());doc=doc.get('document',doc)
 for a in doc['attachments']:
  path=a.get('formal_target_path','')
  if f'{fam}.{chosen}/' not in path or not any(s in path for s in ['actual-use-current','exact-P-scope-handoffs']):continue
  d=read_evidence_selection(r,path,a['sha256'],**({} if (r/path).exists() else {'commit_oid':C}));hits=[]
  for i,l in enumerate(d['content'].splitlines(),1):
   o=json.loads(l)
   if ('scope-handoffs' in path and o.get('item_id')==('NOM-000969' if fam=='0080' else 'NOM-000834')) or ('actual-use' in path and ('SU-001394' in l or '月儿' in l or 'Yue' in l)):
    hits.append({'line':i,'object':o})
  out.append({'source':d['source'],'hits':hits});print(d['source'],'HITS',len(hits))
  def walk(o,p=''):
   if isinstance(o,dict):
    for k,v in o.items():walk(v,p+'/'+k)
   elif isinstance(o,list):
    for i,v in enumerate(o):walk(v,p+'/'+str(i))
   elif isinstance(o,str):
    for l in o.splitlines():
     if any(s in l for s in ['月儿','Yue','1394','旧任','Venerable of the Sealed Realm']) and len(l)<2500:print(p,l)
  for h in hits:walk(h['object'],'L'+str(h['line']))
Path('[historical staging path omitted]').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
