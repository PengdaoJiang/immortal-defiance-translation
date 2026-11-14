from pathlib import Path
import sys,json
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();f='data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.cultural-20261022.producer.reading.json';d=json.loads((r/f).read_text())['document'];out=[]
for a in d['attachments']:
 p=a.get('formal_target_path','')
 if '-0079.' not in p or not any(t in p for t in ['complete-package-condition','exact-P-scope-handoffs']):continue
 try:s=read_evidence_selection(r,p,a['sha256'],**({} if (r/p).exists() else {'commit_oid':'340d9c4e502b9ae3a60f0f9593f50b4d82941674'}))
 except Exception as e:print('UNREADABLE',p,e);continue
 hits=[]
 for i,l in enumerate(s['content'].splitlines(),1):
  if any(t in l for t in ['NOM-002810','1412','1413','道境','Dao state','Dao-state']):
   x=json.loads(l);hits.append({'line':i,'object':x})
   if 'exact-P-scope' in p and 'NOM-002810' in l:print('SCOPE',p,a['sha256'],i,json.dumps(x,ensure_ascii=False))
   elif 'complete-package' in p:
    for k,v in x.items():
     if isinstance(v,str):
      for ln in v.splitlines():
       if any(t in ln for t in ['道境','Dao state','Dao-state','1412','1413']):print('CONDITION',p,a['sha256'],i,k,ln)
 out.append({'source':s['source'],'hits':hits})
Path('[historical staging path omitted]').write_text(json.dumps(out,ensure_ascii=False,indent=2))
