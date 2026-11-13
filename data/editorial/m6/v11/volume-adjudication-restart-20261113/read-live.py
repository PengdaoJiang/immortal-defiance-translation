from pathlib import Path
import json,sys,hashlib,os
r=Path(__file__).resolve().parents[5];sys.path.insert(0,str(r/'scripts/optimized_translation'))
from mainline_bridge import Snapshot
from scoped_source import read
p=r/'data/editorial/m6/v11/volume-producer-restart-20261113';d=json.loads((p/'input-locks.json').read_text());cs=json.loads((p/'changes.json').read_text())['changes'];s=Snapshot(r,d['base_git_revision']);mode=sys.argv[1]
whole283=r/'data/editorial/m6/v11/volume-producer-final-293-20261113/changes.json'
b283=whole283.read_bytes();assert len(b283)==639868 and hashlib.sha256(b283).hexdigest()=='e8a1373a7a4679aba02d406206ec52c94208d0ff42f28e412928eba015ae0a71'
combined=json.loads(b283)['changes']
p4=r/'data/editorial/m6/v11/whole-followup-1715-20261113/producer/changes.json'
b4=p4.read_bytes();assert len(b4)==11232 and hashlib.sha256(b4).hexdigest()=='05e1158f4853d15968f61a3f63fec2f603f3518bde16afab1f3405b0bb919659'
extra4=json.loads(b4)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra4}
combined+=extra4
p1=r/'data/editorial/m6/v11/whole-followup-1732-20261113/producer/changes.json'
b1=p1.read_bytes();assert len(b1)==2820 and hashlib.sha256(b1).hexdigest()=='bb8dcecc7df42ecd7f3db0975d569df5f832c2860bacd4d29a5be3eadad28a0a'
extra1=json.loads(b1)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra1}
combined+=extra1
p36=r/'data/editorial/m6/v11/whole-followup-1736-20261113/producer/changes.json'
b36=p36.read_bytes();assert len(b36)==2572 and hashlib.sha256(b36).hexdigest()=='e93fc02c2300aa600d7acc28897cc7c656ff36523656557d7e9853da7e0b9a47'
extra36=json.loads(b36)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra36}
combined+=extra36
p6=r/'data/editorial/m6/v11/whole-followup-1739-1741-20261113/producer/changes.json'
b6=p6.read_bytes();assert len(b6)==15594 and hashlib.sha256(b6).hexdigest()=='c20ab8eb950614d8d41acdc73c26a542410b9b7ad2255d75f24fff519d145e01'
extra6=json.loads(b6)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra6}
combined+=extra6
p3=r/'data/editorial/m6/v11/whole-followup-1742-1743-20261113/producer/changes.json'
b3=p3.read_bytes();assert len(b3)==7500 and hashlib.sha256(b3).hexdigest()=='a6c952de2d291b0d4ede8ebf3f2beba436418f3255a7e632b6e8f1cbe0aa7486'
extra3=json.loads(b3)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra3}
combined+=extra3
p8=r/'data/editorial/m6/v11/whole-followup-1744-1746-20261113/producer/changes.json'
b8=p8.read_bytes();assert len(b8)==22669 and hashlib.sha256(b8).hexdigest()=='8dafed7eebb3c50641025621173ebced7262a2ef448900733fcffee8fe328881'
extra8=json.loads(b8)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra8}
combined+=extra8
p5=r/'data/editorial/m6/v11/whole-followup-1756-1757-20261113/producer/changes.json'
b5=p5.read_bytes();assert len(b5)==14258 and hashlib.sha256(b5).hexdigest()=='76ed4e0a075d75f4fe640e4779d5fc71e64d77e852cdcaf208ea2139c098dfb2'
extra5=json.loads(b5)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra5}
combined+=extra5
p59=r/'data/editorial/m6/v11/whole-followup-1759-1760-20261113/producer/changes.json'
b59=p59.read_bytes();assert len(b59)==7502 and hashlib.sha256(b59).hexdigest()=='2c5aa4078caf0c521ed694937c97e7f22910ec632fe8fd44822f6dc5b13d392e'
extra59=json.loads(b59)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra59}
combined+=extra59
p63=r/'data/editorial/m6/v11/whole-followup-1763-20261113/producer/changes.json'
b63=p63.read_bytes();assert len(b63)==2304 and hashlib.sha256(b63).hexdigest()=='d9a8c29f321841ed4357ff7ad902fdfe4e1e2447ce13f122017f78964aafde23'
extra63=json.loads(b63)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra63}
combined+=extra63
p74=r/'data/editorial/m6/v11/whole-followup-1773-1774-20261113/producer/changes.json'
b74=p74.read_bytes();assert len(b74)==27768 and hashlib.sha256(b74).hexdigest()=='cf55a7c2c787b0d1db739d503f2913dca7b33626f19e3e1391916400fcdb97ed'
extra74=json.loads(b74)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra74}
combined+=extra74
p79=r/'data/editorial/m6/v11/whole-followup-consort-1779-20261113/producer/changes.json'
b79=p79.read_bytes();assert len(b79)==3007 and hashlib.sha256(b79).hexdigest()=='4cd70f72c16a0daf886cb44362048de55a4a70ae67b2ba00cef8f62ff2abe9d6'
extra79=json.loads(b79)['changes'];assert not {(c['path'],c['pointer']) for c in combined}&{(c['path'],c['pointer']) for c in extra79}
combined+=extra79
bg=(r/'data/editorial/m6/v11/whole-followup-graveyard-1764-1778-20261113/producer/changes.json').read_bytes()
assert len(bg)==6893 and hashlib.sha256(bg).hexdigest()=='f38fc6ae04a9f1e0761450cc71de6ee40b096f151832c4a6c07055fccbbdfa9d'
eg=json.loads(bg)['changes'];overlaps=[]
for c in eg:
 matches=[i for i,o in enumerate(combined) if (o['path'],o['pointer'])==(c['path'],c['pointer'])]
 if matches:
  assert len(matches)==1 and c['path'].endswith('001764.json') and c['pointer']=='/segments/16/en'
  old=combined[matches[0]];assert c['before']==old['before'] and c['after']==old['after'].replace('the ancient tomb','the Graveyard of the Ancients');combined[matches[0]]=c;overlaps.append(c['path'])
 else: combined.append(c)
assert len(overlaps)==1 and len(combined)==338
# A personally checked 1785 base/current JSON: status alone draft -> approved; no text/notes changes.
for interface in d['interfaces']:
 if interface['path']=='translation/en/units/SU-001785.json':
  interface.update(bytes=18596,sha256='6c9105616e6227ea3862f3f50700d2ac99755d0523a32cb078b51a86ae155bef')
for n in map(int,sys.argv[2:]):
 u=f'SU-{n:06}';path=f'translation/en/units/{u}.json';b=(r/path).read_bytes();lk=next(x for x in d['target_bases']+d['interfaces'] if x['path']==path);assert len(b)==lk['bytes'] and hashlib.sha256(b).hexdigest()==lk['sha256'].lower();t=json.loads(b)
 for c in combined:
  if c['path']==path:
   _,_,i,f=c['pointer'].split('/');assert t['segments'][int(i)][f]==c['before'],(u,c['pointer']);t['segments'][int(i)][f]=c['after']
 z=read(s,r.parent/'pinned-source-index-v2.json',d['source_access']['index_sha256'],[u]);lo,hi=lk.get('read_range',[1,len(t['segments'])]);print('\n',u,z['units'][0]['title_zh'],t['chapter_title_en']);print('UNIT NOTES:',t.get('notes','<ABSENT>'))
 for i,(a,e) in enumerate(zip(z['paragraphs'],t['segments']),1):
  if lo<=i<=hi and (not os.environ.get('A_READ_RANGE') or i in set(map(int,os.environ['A_READ_RANGE'].split(',')))):print(f'[{i}] '+(a['zh_critical']+'\n' if mode=='bi' else '')+e['en']+'\nNOTE: '+str(e.get('notes','<ABSENT>')))
