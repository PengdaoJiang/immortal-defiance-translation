from pathlib import Path
import json,re,hashlib,datetime
s=Path(__file__).resolve().parent;r=Path('.');base=Path('data/editorial/m5/local-20261101/v11-1700-1707')
h=lambda b:hashlib.sha256(b).hexdigest().upper()
locks=[('local-issues/producer/1702-three-interfaces-P.md',35334,'06CCA7338DEB7798B1214FFDF55D04A77CEEA9A8E5E4CAADF360D9D667604CCA'),('local-issues/counter-review/1702-three-interfaces-C.md',23941,'D2B5F3BE2C785671C001DACA7FE849375F9BAE196E10AF30BE3B90C30C9D017D'),('local-issues/adjudication/1702-three-interfaces-A.md',29221,'C97715F46B1C2E4B64FB618C472BF9ECC44AEC19A3F786D8F5CE397D27F50481')]
for p,size,sha in locks:
 b=(r/base/p).read_bytes();assert(len(b),h(b))==(size,sha)
p=(r/base/locks[0][0]).read_text();f=chr(96)*3;blocks=re.findall(f+'text\n(.*?)\n'+f,p,re.S);assert len(blocks)==10,len(blocks)
b=(s/'SU-001702.working.json').read_bytes();assert(len(b),h(b))==(19039,'6E8B6BE38ECA6A98016108491DB7C7AFDD7E00E881EFBF891473BDCD8CF96B66')
d=json.loads(b);src=json.loads((s/'SU-001702.source.json').read_text());j=0
for n in [29,36,38,39,40,42,43,51]:
 assert d['segments'][n-1]['en']==blocks[j],(n,j);j+=1
 if n in [36,42]:assert d['segments'][n-1]['notes']==blocks[j];j+=1
 else:assert'notes'not in d['segments'][n-1]
assert [i for i,x in enumerate(d['segments'],1)if'notes'in x]==[36,42]
assert len(d['segments'])==52 and d['source_critical_sha256']==src['unit']['critical_sha256']
assert not src['unit']['patch_ids']
assert [(i,x['patch_ids'])for i,x in enumerate(src['paragraphs'],1)if x['patch_ids']]==[(32,['PATCH-GLOBAL-0001'])]
assert d['chapter_title_en']=='The Three-Life Art!'
(s/'SU-001702.json').write_bytes(b)
print('FINAL',len(b),h(b));print('JOINT',[(len(x.encode()),h(x.encode()))for x in blocks]);print(datetime.datetime.now(datetime.timezone.utc).isoformat())
