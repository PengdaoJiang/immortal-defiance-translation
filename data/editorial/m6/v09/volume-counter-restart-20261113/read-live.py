import sys,pathlib,json,hashlib,subprocess,datetime
R=pathlib.Path(__file__).resolve().parents[5];sys.path.insert(0,str(R/'scripts/optimized_translation'))
from mainline_bridge import Snapshot
from scoped_source import read
D=pathlib.Path(__file__).parent; idx=R.parent/'pinned-source-index-v2.json'; sha='9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca';head=subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD']).decode().strip();snap=Snapshot(R,head,idx,sha)
mode=sys.argv[1]; ids=[f'SU-{n:06d}' for n in range(int(sys.argv[2]),int(sys.argv[3])+1)]; src=read(snap,idx,sha,ids); by={r['paragraph_id']:r for r in src['paragraphs']};su={r['source_unit_id']:r for r in src['units']}
changes=json.loads((R/'data/editorial/m6/v09/volume-producer-restart-20261112/changes.json').read_text())['changes']
narrow=R/'data/editorial/m6/v09/producer-followup-star-domains-20261113'
rootraw=(narrow/'output-locks.json').read_bytes();assert hashlib.sha256(rootraw).hexdigest()=='cb2bddb914d842f08694594343fe6f5ad2403b8ce344868bea27a7c3d72b9529'
for item in json.loads(rootraw)['outputs']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
changes+=json.loads((narrow/'changes.json').read_text())['changes']
scripture=R/'data/editorial/m6/v09/producer-followup-scripture-20261113'
rb=(scripture/'output-locks.json').read_bytes();assert hashlib.sha256(rb).hexdigest()=='ecc066ef0da0727b8dd70f6bc27ea6a6dc108fc2b66fba1ec118c6787a844f3a'
for item in json.loads(rb)['outputs']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
changes+=json.loads((scripture/'changes.json').read_text())['changes']

dao=R/'data/editorial/m6/v09/producer-followup-dao-intent-20261113'
rb=(dao/'output-locks.json').read_bytes();assert hashlib.sha256(rb).hexdigest()=='c887d34b0e69ddfff469dc2c45d5e1aaad4d5ece390f55a0b6b5b4f34b886024'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((dao/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)
jade=R/'data/editorial/m6/v09/producer-followup-jade-slip-20261113'
rb=(jade/'output-locks.json').read_bytes();assert hashlib.sha256(rb).hexdigest()=='e059a86626c4d15e49706f168a500d03e016d5a664a28298b126320c371c7066'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((jade/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

dao1248=R/'data/editorial/m6/v09/producer-followup-dao-intent-1248-20261113'
rb=(dao1248/'output-locks.json').read_bytes();assert hashlib.sha256(rb).hexdigest()=='22e57514ae5823fd211421f90f19ff8c255cb5cbfba356a0220adcc63f139b75'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((dao1248/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

battle=R/'data/editorial/m6/v09/producer-followup-battle-call-20261113'
rb=(battle/'output-locks.json').read_bytes();assert hashlib.sha256(rb).hexdigest()=='77f3b359fde884c82ddefd620aee8ab4e7f095fe03face627d28917483945670'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((battle/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

star1265=R/'data/editorial/m6/v09/producer-followup-starfield-1265-20261113'
rb=(star1265/'output-locks.json').read_bytes();assert hashlib.sha256(rb).hexdigest()=='0801ed3b33923ce903c3d6e2aee19c1cfc8486ec3e261687a1b007cbe45bb45e'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((star1265/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

heaven=R/'data/editorial/m6/v09/producer-followup-heaven-dao-20261113'
rb=(heaven/'output-locks.json').read_bytes();assert hashlib.sha256(rb).hexdigest()=='132ad840e4dd1a5c3a7a3b0266b7bc3d571d5b8ae87d81875a901cf4f97dc85d'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((heaven/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

heavenflowers=R/'data/editorial/m6/v09/producer-followup-heaven-flowers-20261113'
rb=(heavenflowers/'output-locks.json').read_bytes();assert len(rb)==1632 and hashlib.sha256(rb).hexdigest()=='3ad81a6431eb162fc0e89b8d0f5f153b7fb1fc20a9b75268b36b1ba40844da5c'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((heavenflowers/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

liuyue=R/'data/editorial/m6/v09/producer-response-liuyue-1246-20261113'
rb=(liuyue/'output-locks.json').read_bytes();assert len(rb)==1621 and hashlib.sha256(rb).hexdigest()=='ca588a2d5622b4e73c8f4f49736059759d6cc35d7eaa1876081be5c68947e08e'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((liuyue/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)


sword=R/'data/editorial/m6/v09/producer-followup-sword-call-1259-20261113'
rb=(sword/'output-locks.json').read_bytes();assert len(rb)==1654 and hashlib.sha256(rb).hexdigest()=='6c9042dbf707e8364cfad791aeceab1f4b4917916d63a76da4fac414c816d65f'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((sword/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

dao1337=R/'data/editorial/m6/v09/producer-followup-dao-intent-1337-20261113'
rb=(dao1337/'output-locks.json').read_bytes();assert len(rb)==1571 and hashlib.sha256(rb).hexdigest()=='23594a6512b1e4e00e6ae7ff4320ed40b423adbb4210d0b082c51749f4a3f842'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((dao1337/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

dao1341=R/'data/editorial/m6/v09/producer-followup-dao-intent-1341-20261113'
rb=(dao1341/'output-locks.json').read_bytes();assert len(rb)==1590 and hashlib.sha256(rb).hexdigest()=='be3e51a968f12639d1c322fa318559eb14e6e026072db6d1df56532487b38c38'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((dao1341/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

innerouter=R/'data/editorial/m6/v09/producer-followup-inner-outer-20261113'
rb=(innerouter/'output-locks.json').read_bytes();assert len(rb)==1573 and hashlib.sha256(rb).hexdigest()=='45c41db1fbb7f4bdbc89c459d73c4cb0ace5a758dbdc194ffd6d73fe54f01a7f'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((innerouter/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

star1413=R/'data/editorial/m6/v09/producer-followup-starfield-1413-20261113'
rb=(star1413/'output-locks.json').read_bytes();assert len(rb)==1485 and hashlib.sha256(rb).hexdigest()=='706f236367cae7a4fa384d6af3362152f4edd48b2d8949ff17c8cc18f3d2f1b2'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((star1413/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

address=R/'data/editorial/m6/v09/producer-followup-address-seam-20261113'
rb=(address/'output-locks.json').read_bytes();assert len(rb)==1512 and hashlib.sha256(rb).hexdigest()=='f65db58e88a77b6e0610009c7ea4cbfa1b4d24ab69d37189ea21e2f99808247b'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((address/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

outer1447=R/'data/editorial/m6/v09/producer-followup-outer-1447-20261113'
rb=(outer1447/'output-locks.json').read_bytes();assert len(rb)==1502 and hashlib.sha256(rb).hexdigest()=='05b2ad16d1f79bab7cb03ae6d64f49f990cebbefdea81b4d605a9e8c57cfeeca'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((outer1447/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

kunxu1197=R/'data/editorial/m6/v09/producer-followup-kunxu-1197-20261113'
rb=(kunxu1197/'output-locks.json').read_bytes();assert len(rb)==1509 and hashlib.sha256(rb).hexdigest()=='3e0a74bc49a251b9068877c3e01fd3dae8cf1964fc4ed3e503e573db18f263d7'
for item in json.loads(rb)['files']:
 b=(R/item['path']).read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
for c in json.loads((kunxu1197/'changes.json').read_text())['changes']:
 c=dict(c);c['path']=c['base']['path'];c['pointer']='/segments/'+str(int(c['target_segment_id'].split('-T')[1])-1)+'/en';changes.append(c)

for uid in ids:
 p='translation/en/units/'+uid+'.json';raw=(R/p).read_bytes();t=json.loads(raw)
 for c in changes:
  if c['path']==p:
   ix=int(c['pointer'].split('/')[2]);assert t['segments'][ix]['en']==c['before'];t['segments'][ix]['en']=c['after']
 for c in json.loads((R/'data/editorial/m6/v09/producer-followup-unit-notes-successor-20261113/changes.json').read_text())['changes']+json.loads((R/'data/editorial/m6/v09/producer-followup-tail-notes-20261114/changes.json').read_text())['changes']:
  if c['path']==p:
   assert t['notes']==c['before'];t['notes']=c['after']
 print('\nUNIT',uid,'TITLE',su[uid]['title_zh'],'/',t['chapter_title_en'],'UNITNOTES',t.get('notes','<missing>'))
 for n,seg in enumerate(t['segments'],1):
  if len(sys.argv)>4 and not int(sys.argv[4])<=n<=int(sys.argv[5]):continue
  print(seg['source_paragraph_ids'][0], 'NOTE',seg.get('notes','<missing>'))
  if mode=='bi':print('ZH',by[seg['source_paragraph_ids'][0]]['zh_critical'])
  print('EN',seg['en'])
 with (D/'read-access-live.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'mode':mode,'unit':uid,'head':head,'target_sha256':hashlib.sha256(raw).hexdigest(),'paragraphs':len(t['segments']),'meaning':'display/access only, completed reading separately in checkpoint'})+'\n')
