from pathlib import Path
import json,re,hashlib,datetime
s=Path(__file__).resolve().parent;r=Path('.');base=Path('data/editorial/m5/local-20261101/v11-1700-1707')
h=lambda b:hashlib.sha256(b).hexdigest().upper()
locks=[('local-issues/producer/1700-three-interfaces-P.md',20222,'7EAD44FF0A923C17F4AF02964AFEAFCA01FDFDB2619312CBFB6C0C5348DB2C5E'),('local-issues/counter-review/1700-three-interfaces-C.md',24886,'558E3371D29ADC4A1DF9E04F716AE61A90F1333F3D2F6228D3C376A8302F9AD1'),('local-issues/adjudication/1700-three-interfaces-A.md',26115,'4DF678DBE2DE70667902CF42B39567B300937EED17731172A7E0C218CB7C45A3')]
for q,size,sha in locks:
 b=(r/base/q).read_bytes();assert(len(b),h(b))==(size,sha),(q,len(b),h(b))
src=json.loads((s/'SU-001700.source.json').read_text());p=(r/base/locks[0][0]).read_text();f=chr(96)*3;blocks=re.findall(f+'text\n(.*?)\n'+f,p,re.S);assert len(blocks)==5
d=json.loads((s/'SU-001700.working.json').read_text())
for n,j in [(10,0),(38,2),(48,3)]:assert d['segments'][n-1]['en']==blocks[j]
for n,j in [(10,1),(48,4)]:assert d['segments'][n-1]['notes']==blocks[j]
assert'notes'not in d['segments'][37]
assert [i for i,x in enumerate(d['segments'],1)if'notes'in x]==[10,48]
assert len(d['segments'])==58 and d['source_critical_sha256']==src['unit']['critical_sha256']
assert not src['unit']['patch_ids'] and not any(x['patch_ids'] for x in src['paragraphs'])
assert 'Abode World' in d['segments'][56]['en']
assert d['chapter_title_en']=='A Wisp of Soul'
final=s/'SU-001700.json';final.write_bytes((s/'SU-001700.working.json').read_bytes())
print('FINAL',len(final.read_bytes()),h(final.read_bytes()))
print('JOINT',[(i,len(b.encode()),h(b.encode())) for i,b in enumerate(blocks)])
print(datetime.datetime.now(datetime.timezone.utc).isoformat())
