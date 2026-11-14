import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()));from scripts.editorial_delta import read_evidence_selection
b=Path('data/nomenclature/batches/attempts');v=b/'M3-N2N4-20261011-0080.next-locals-20261025.producer.reading.json';w=json.load(open(v))['document'];seen=set();out=[]
for a in w['attachments']:
 p=a.get('formal_target_path',a.get('path',''))
 if p in seen or not any(k in p for k in ['/actual-use-current.jsonl','/complete-package-condition-carriers.jsonl','/shared-package-bounded-records.jsonl']):continue
 seen.add(p)
 try:d=read_evidence_selection(Path.cwd(),p,a['sha256'],**({} if Path(p).exists() else {'commit_oid':'340d9c4e502b9ae3a60f0f9593f50b4d82941674'}))
 except Exception as e:print('UNREADABLE',p,str(e));continue
 for i,l in enumerate(d['content'].splitlines(),1):
  if not any(t in l for t in ['道孙','孙灵','孙凌','SU-001490']):continue
  x=json.loads(l);out.append({'source':d['source'],'line':i,'object':x})
  print(p,i)
  def walk(x):
   if isinstance(x,dict):
    for k,v in x.items():
     if isinstance(v,str):
      for j,ll in enumerate(v.splitlines(),1):
       if any(t in ll for t in ['道孙','孙灵','孙凌','SU-001490']):print(k,j,ll)
     elif isinstance(v,(list,dict)):walk(v)
   elif isinstance(x,list):
    for v in x:walk(v)
  walk(x)
Path('[historical staging path omitted]').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
