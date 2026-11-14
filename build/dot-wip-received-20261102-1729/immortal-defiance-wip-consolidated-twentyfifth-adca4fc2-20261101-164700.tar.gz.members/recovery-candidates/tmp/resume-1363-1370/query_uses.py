from pathlib import Path
import sys,json
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();b='data/nomenclature/batches/attempts/';C='340d9c4e502b9ae3a60f0f9593f50b4d82941674';terms=['SU-001365-P0050','SU-001366-P0022','SU-001367-P0011','SU-001368-P0053','龙甲鳞','白骨龙','毒命丹','万古蝎尸','极劫之雷','FORM-000534','炎火之晶','朱雀第四变'];out=[]
for fam in ['0079','ABILITIES','ARTIFACTS','MATERIALS','OTHER','PLACES','SPECIES','TECHNIQUES','ORGANIZATIONS']:
 stem={'ARTIFACTS':'m5-eight-source-20261023','TECHNIQUES':'m5-eight-source-20261023','PLACES':'m5-three-existing-20261022'}.get(fam,'cultural-20261022');view=b+'M3-N2N4-20261011-'+fam+'.'+stem+'.producer.reading.json';doc=json.loads((r/view).read_text())['document'];assets={}
 for a in doc.get('attachments',[]):
  if a.get('formal_target_path','').endswith('/actual-use-current.jsonl'):assets[a['formal_target_path']]=a['sha256']
 for a in doc.get('current_cultural_transfer_scope',doc.get('inherited_predecessor_current_cultural_transfer_scope',{})).get('current_asset_rebindings',[]):
  if a.get('after','').endswith('/actual-use-current.jsonl'):assets.pop(a.get('before',''),None);assets[a['after']]=a['sha256']
 assets={p:h for p,h in assets.items() if f'-{fam}.' in p}
 if any('current-assets' in p for p in assets):assets={p:h for p,h in assets.items() if 'current-assets' in p}
 for path,h in assets.items():
  d=read_evidence_selection(r,path,h,**({} if (r/path).exists() else {'commit_oid':C}));hits=[]
  def walk(x,p=''):
   if isinstance(x,dict):
    direct=[v for v in x.values() if isinstance(v,str)];matched=[t for t in terms if any(t in v for v in direct)]
    if matched:hits.append({'pointer':p,'matches':matched,'object':x})
    for k,v in x.items():
     if isinstance(v,(dict,list)):walk(v,p+'/'+str(k))
   elif isinstance(x,list):
    for i,v in enumerate(x):walk(v,p+'/'+str(i))
  for i,line in enumerate(d['content'].splitlines(),1):
   if any(t in line for t in terms):walk(json.loads(line),'L'+str(i))
  row={'source':d['source'],'hits':hits};out.append(row);print(fam,len(hits),[(x['pointer'],x['matches'],len(json.dumps(x['object'],ensure_ascii=False))) for x in hits],flush=True)
Path('[historical staging path omitted]').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
