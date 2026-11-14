from pathlib import Path
import json,re,hashlib,datetime
s=Path(__file__).resolve().parent;r=Path('.');base=Path('data/editorial/m5/local-20261101/v11-1700-1707')
h=lambda b:hashlib.sha256(b).hexdigest().upper()
locks=[('local-issues/producer/1701-twenty-four-surface-P.md',15602,'F86E82E33E901E1A8D0F864747E4673F97AE14E1AEDF4E421501DD9F6291C995'),('local-issues/counter-review/1701-twenty-four-surface-C.md',19986,'52F3CB3F57A709FB183ECEDA75B04A471ED261BDA87806533061F0ACD5AF419F'),('local-issues/adjudication/1701-twenty-four-surface-A.md',23049,'6BA7C0097A71AED7B4C57F96A60E1F7930D510CB8D5BF51423B1D0EF8A51B81D')]
for p,size,sha in locks:
 b=(r/base/p).read_bytes();assert(len(b),h(b))==(size,sha)
p=(r/base/locks[0][0]).read_text();f=chr(96)*3;blocks=re.findall(f+'text\n(.*?)\n'+f,p,re.S);assert len(blocks)==2
b=(s/'SU-001701.working.json').read_bytes();assert(len(b),h(b))==(19326,'63FE7085BA257620FCDCBAC97C853C24F392BAC04016E41CF3BE3C9F21B5C27F')
d=json.loads(b);src=json.loads((s/'SU-001701.source.json').read_text())
assert d['segments'][45]['en']==blocks[0] and d['segments'][45]['notes']==blocks[1]
assert [i for i,x in enumerate(d['segments'],1)if'notes'in x]==[46]
assert len(d['segments'])==55 and d['source_critical_sha256']==src['unit']['critical_sha256']
assert not src['unit']['patch_ids'] and not any(x['patch_ids'] for x in src['paragraphs'])
assert d['chapter_title_en']=='Defiance of the Ancient Dao'
(s/'SU-001701.json').write_bytes(b)
print('FINAL',len(b),h(b));print('JOINT',[(len(x.encode()),h(x.encode()))for x in blocks]);print(datetime.datetime.now(datetime.timezone.utc).isoformat())
