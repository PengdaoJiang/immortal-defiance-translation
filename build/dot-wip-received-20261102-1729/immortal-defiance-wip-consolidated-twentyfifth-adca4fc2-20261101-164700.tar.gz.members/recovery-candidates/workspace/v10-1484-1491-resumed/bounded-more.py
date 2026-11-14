from pathlib import Path
import json,sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();out=[];C='340d9c4e502b9ae3a60f0f9593f50b4d82941674';base='data/nomenclature/batches/attempts/'
for fam,stem,need in [('PLACES','m5-three-existing-20261022',['罗天','雷之仙界','风之仙界','清灵','雨仙界','冉云']),('ARTIFACTS','m5-eight-source-20261023',['王族妖刀','葬土','天皇炉','道果','天逆']),('OTHER','cultural-20261022',['道古气息','本命之兽','三命']),('PERSONS','cultural-20261022',['古奴','灵动']),('SPECIES','cultural-20261022',['幽冥']),('TITLES','cultural-20261022',['仙君','仙王'])]:
 doc=json.loads((r/(base+f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json')).read_text())['document'];ats={a['formal_target_path']:a['sha256'] for a in doc['attachments'] if any(n in a.get('formal_target_path','') for n in ['current-original-P-priority','complete-package-condition','exact-P-scope-handoffs','shared-package-bounded','shared-additional-source'])}
 # Use attached successors in place of their named predecessor, never search hashes.
 for a in doc['attachments']:
  if a.get('predecessor_asset_path') in ats:ats.pop(a['predecessor_asset_path'])
 for path,h in ats.items():
  if f'-{fam}.' not in path:continue
  try:z=read_evidence_selection(r,path,h,**({} if (r/path).exists() else {'commit_oid':C}))
  except Exception as e:
   out.append({'source':{'path':path,'sha256':h},'unreadable':str(e)});print('UNREADABLE',path,str(e));continue
  c=z['content'];txt=c if isinstance(c,str) else json.dumps(c,ensure_ascii=False)
  hits=[]
  if path.endswith('.jsonl'):
   for i,l in enumerate(txt.splitlines(),1):
    if any(n in l for n in need):hits.append({'line':i,'object':json.loads(l)})
  else:
   if any(n in txt for n in need):hits.append({'object':c})
  out.append({'source':z['source'],'hits':hits});print(path,'hits',len(hits),[x.get('line') for x in hits])
Path('[historical staging path omitted]').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
