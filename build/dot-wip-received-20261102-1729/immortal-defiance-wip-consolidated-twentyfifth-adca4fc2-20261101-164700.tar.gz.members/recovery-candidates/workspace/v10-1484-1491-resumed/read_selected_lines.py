from pathlib import Path
import json,sys,re
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();p=r.parent/'v10-1484-1491-resumed';cache={};out=[]
for fam in sys.argv[1:]:
 for a in json.loads((p/f'names-{fam}.json').read_text()):
  s=a['selection'];loc=s['selection_locator'];m=re.match(r'(.+):(\d+)$',loc)
  if not m:continue
  path,line=m[1],int(m[2]);sha=s['selection_source_sha256'];key=(path,sha)
  if key not in cache:
   try:cache[key]=read_evidence_selection(r,path,sha,**({} if (r/path).exists() else {'commit_oid':'340d9c4e502b9ae3a60f0f9593f50b4d82941674'}))
   except Exception as e:print('BLOCKED',fam,path,repr(e));continue
  d=cache[key];txt=d['content'];txt=txt if isinstance(txt,str) else json.dumps(txt,ensure_ascii=False);lines=txt.splitlines();z={'family':fam,'index':a['index'],'source':d['source'],'line':line,'text':lines[line-1]};out.append(z);print(fam,a['index'],a['item']['zh_form'],line,z['text'])
(p/('selected-lines-'+sys.argv[1]+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
