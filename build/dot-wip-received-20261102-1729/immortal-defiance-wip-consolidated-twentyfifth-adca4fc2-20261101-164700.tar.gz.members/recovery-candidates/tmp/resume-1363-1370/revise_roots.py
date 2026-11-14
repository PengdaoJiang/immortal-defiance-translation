from pathlib import Path
import json,hashlib
p=Path('[historical staging path omitted]');out=[]
repls={1363:{1:[("the Dragon Armor Clan's main planet","the Dragonarmor Clan's principal planet")],4:[('the dragon-armor ability of his clan mark','the Dragon-Armor Art of his clan mark')],6:[("the Dragon Armor Clan's main planet","the Dragonarmor Clan's principal planet")]},1364:{12:[('Some possessed great divine abilities that could conceal their marks entirely from outsiders.','Some cultivators with great supernatural powers could even conceal their marks entirely from outsiders.')],35:[('a divine ability','a supernatural art')],55:[('the proper divine ability','the proper supernatural power'),('Ordinary treasures','Ordinary magical treasures'),('some divine abilities','some supernatural powers')]}}
for no,rs in repls.items():
 src=(p/'r2' if no==1363 else p)/f'SU-00{no}.json';old=json.loads(src.read_text());new=json.loads(src.read_text());changes=[]
 for n,reps in rs.items():
  before=new['segments'][n-1]['en'];after=before
  for a,b in reps:assert after.count(a)==1,(no,n,a);after=after.replace(a,b)
  new['segments'][n-1]['en']=after;changes.append({'paragraph_id':f'SU-00{no}-P{n:04}','before':before,'after':after,'spans':reps})
 dr=p/('r3' if no==1363 else 'r2');dr.mkdir(exist_ok=True);f=dr/src.name;assert not f.exists();f.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n')
 # All JSON content except the enumerated full carriers is identical.
 test=json.loads(json.dumps(new))
 for n in rs:test['segments'][n-1]['en']=old['segments'][n-1]['en']
 assert test==old
 d={'unit':no,'old_bytes':len(src.read_bytes()),'old_sha256':hashlib.sha256(src.read_bytes()).hexdigest().upper(),'new_bytes':len(f.read_bytes()),'new_sha256':hashlib.sha256(f.read_bytes()).hexdigest().upper(),'path':str(f),'changes':changes};out.append(d);print(json.dumps(d,ensure_ascii=False,indent=2))
(p/'1363-1364-root-delta.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
