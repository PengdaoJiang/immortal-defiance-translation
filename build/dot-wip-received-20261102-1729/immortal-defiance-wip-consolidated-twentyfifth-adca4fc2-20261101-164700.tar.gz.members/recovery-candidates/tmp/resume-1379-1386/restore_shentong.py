import json,hashlib,copy
from pathlib import Path
root=Path('[historical staging path omitted]');repo=Path('.');domain='data/editorial/m5/local-20261030/v09-1379-1386'
changes={1380:{2:[('used an art to open up','used a supernatural power to open up')]},1381:{3:[('divine abilities','supernatural powers')],24:[('divine abilities','supernatural powers')],34:[('divine abilities','supernatural powers')]},1383:{33:[('the Ancient God divine ability hidden within','the supernatural power of an Ancient God hidden within')],37:[('an Ancient God divine ability','a supernatural power of an Ancient God'),('a life-preserving art could not preserve','a life-preserving power could not preserve')]},1385:{12:[('without any visible divine ability','without any visible use of a supernatural power')],36:[('divine abilities','supernatural powers')]},1386:{4:[('divine abilities','supernatural powers')],50:[('divine abilities','supernatural powers')]}}
outputs={}; details=[]
for u,ps in changes.items():
 old=root/(f'SU{u}.json' if u in (1380,1381) else f'SU{u}-working.json');d=json.loads(old.read_text());n=copy.deepcopy(d)
 for p,repls in ps.items():
  seg=n['segments'][p-1];assert seg['source_paragraph_ids']==[f'SU-{u:06}-P{p:04}']; before=seg['en']
  for a,b in repls:assert seg['en'].count(a)==1;seg['en']=seg['en'].replace(a,b)
  details.append({'unit':u,'p':p,'old':before,'new':seg['en'],'notes':seg.get('notes')})
 # P19/P38 are deliberately NOT changed here: their pending local P2 is separate.
 if u in (1380,1381):n['notes']=f'{domain}/production-SU{u}-R2.md'
 new=root/(f'SU{u}-R2.json' if u in (1380,1381) else f'SU{u}-root-restored-working.json');new.write_text(json.dumps(n,ensure_ascii=False,indent=2)+'\n')
 h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest().upper()
 outputs[u]={'old':old.name,'old_bytes':old.stat().st_size,'old_sha':h(old),'new':new.name,'new_bytes':new.stat().st_size,'new_sha':h(new)}
(root/'shentong-restoration-manifest.json').write_text(json.dumps({'outputs':outputs,'changes':details},ensure_ascii=False,indent=2)+'\n')
print(json.dumps(outputs,indent=2))
