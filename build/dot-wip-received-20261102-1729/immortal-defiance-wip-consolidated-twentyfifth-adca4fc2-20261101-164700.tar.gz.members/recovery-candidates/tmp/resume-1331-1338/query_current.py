from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();base='data/nomenclature/batches/attempts/';C='340d9c4e502b9ae3a60f0f9593f50b4d82941674'
for stem in ['ABILITIES.cultural-20261022','0079.cultural-20261022','OTHER.cultural-20261022']:
 p=base+'M3-N2N4-20261011-'+stem+'.producer.reading.json';d=json.loads((r/p).read_text())['document'];assets={}
 for a in d.get('attachments',[]):
  if a.get('formal_target_path','').endswith('/actual-use-current.jsonl'):assets[a['formal_target_path']]=a['sha256']
 for a in d.get('current_cultural_transfer_scope',d.get('inherited_predecessor_current_cultural_transfer_scope',{})).get('current_asset_rebindings',[]):
  if a.get('after','').endswith('/actual-use-current.jsonl'):assets.pop(a.get('before',''),None);assets[a['after']]=a['sha256']
 fam=stem.split('.')[0];assets={p:h for p,h in assets.items() if f'-{fam}.' in p}
 if any('current-assets' in p for p in assets):assets={p:h for p,h in assets.items() if 'current-assets' in p}
 for path,h in assets.items():
  kw={} if (r/path).is_file() else {'commit_oid':C}
  d=read_evidence_selection(r,path,h,**kw); print('ASSET',d['source'])
  for i,line in enumerate(d['content'].splitlines(),1):
   row=json.loads(line)
   def walk(x,ptr=''):
    if isinstance(x,dict):
     direct=[v for v in x.values() if isinstance(v,str)]
     if any(any(k in v for k in ['SU-001334-P0022','SU-001337-P0004','SU-001336-P0044','劫境之雷','天际之力','SU-001335-P0034']) for v in direct): print('HIT',i,ptr,json.dumps(x,ensure_ascii=False))
     for k,v in x.items():
      if isinstance(v,(dict,list)):walk(v,ptr+'/'+str(k))
    elif isinstance(x,list):
     for j,v in enumerate(x):walk(v,ptr+'/'+str(j))
   walk(row)
