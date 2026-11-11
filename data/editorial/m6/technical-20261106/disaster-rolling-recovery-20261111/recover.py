from pathlib import Path
import subprocess,hashlib,json
D=Path(__file__).resolve().parent;T=D.parent;R=T.parents[3];B=R.parent
sha=lambda x:hashlib.sha256(x).hexdigest()
p=D/'candidate.py'; raw=(B/'H/rolling-recovery-in-progress.py').read_bytes();rows=[l for l in raw.splitlines(keepends=True) if l.startswith((b"    'v07-740-755':",b"    'v09-1179-1194':"))];assert len(rows)==2
for row in rows:raw=raw.replace(row,b'')
p.write_bytes(raw)
for rel in ['configured-reception-20261110/author-v1/SCOPE.patch','configured-reception-20261110/author-v2/LABEL.patch']:
 z=subprocess.run(['patch','--batch','--fuzz=0','--no-backup-if-mismatch',str(p),str(T/rel)],capture_output=True);assert z.returncode==0,z.stdout
raw=p.read_bytes();assert sha(raw)=='d257ef7069c238aaa2955a146fd85f1083b69185aadcce80c6ee868d6fea6536',sha(raw)
raw=raw.replace(b'}\nCOUNT_KEYS',b''.join(rows)+b'}\nCOUNT_KEYS');assert sha(raw)=='83acb1d552bbfcd1c0a3f46a82bb48a6c09be4286f3a84f08a133f0d37ec6e43',sha(raw)
p.write_bytes(raw);print(len(raw),sha(raw))
log=[{'after':sha(raw),'method':'Remove two preserved rows before zero-context patch, verify reviewed v2, restore same rows; verify exact application hash.'}]
def apply(rel,expected):
 global raw
 p.write_bytes(raw);z=subprocess.run(['patch','--batch','--fuzz=0','--no-backup-if-mismatch',str(p),str(T/rel)],capture_output=True)
 if z.returncode!=0:return False
 result=p.read_bytes()
 if sha(result)!=expected:return False
 log.append({'before':sha(raw),'after':expected,'patch':rel});raw=result;return True
parts=(T/'unit-note-replacement-20261110/author/UNIT_NOTES.patch').read_text().split('--- ')
part=next('--- '+x for x in parts if x.split('\n')[0].endswith('/receive_rolling_slices.py'))
(D/'unit-receiver-only.patch').write_text(part)
for row in rows:raw=raw.replace(row,b'')
assert apply('disaster-rolling-recovery-20261111/unit-receiver-only.patch','ce89173a1b611a12a7c8a41ab13ae02bae16ee28ff585c303056e05e3df37e31')
raw=raw.replace(b'}\nCOUNT_KEYS',b''.join(rows)+b'}\nCOUNT_KEYS');assert sha(raw)=='d71ec5bd6744ad5750ea9088fa1a458e5936979a2b3412d5d9c15faebd99e5b4'
log.append({'after':sha(raw),'method':'restore same two scopes per PRESERVED_SCOPES.patch'})
edges=json.loads((B/'technical-digest-edges.json').read_text())
edges.append(['843f9d33c4e05fe498476d00bb2c912477ffd13b373b83c1625f3eea28ab0aa8','758c428d7a41208baac4f95e0da9109756a2e04f140365dca0264d0f83b96a29','v04-final-status-review-20261111/EVIDENCE.json'])
for folder in ['resumed-four-continuation-scope-selectors-20261111','resumed-next-three-and-v11-note-selectors-20261111','resumed-v11-1652-scope-selector-20261111']:
 j=json.loads((T/folder/'REGISTRATION.json').read_text());edges.append([j['base_sha256'],j['candidate_sha256'],folder+'/REGISTRATION.json'])
while True:
 choices=[e for e in edges if e[0]==sha(raw)];found=False
 for a,b,e in choices:
  for patch in sorted((T/e).parent.rglob('*.patch')):
   if patch.read_text().count('\n--- '):continue
   if apply(str(patch.relative_to(T)),b):found=True;break
  if found:break
 if not found:break
p.write_bytes(raw);(D/'chain.json').write_text(json.dumps(log,indent=2)+'\n');print('stop',len(raw),sha(raw),'choices',choices)
def transform(result,expected,method):
 global raw
 assert sha(result)==expected,(method,len(result),sha(result));log.append({'before':sha(raw),'after':expected,'method':method});raw=result
transform(raw.replace(b"OUTLET = '/root/resume_m6_and_backup'",b"OUTLET = '/root/continue_m6_correction'"),'840a8b350e3352a570dfbeaa35fcb89e4cf16c11f82191b253e8f3107ff9e29c','Current writer literal, checked against continued-writer-binding identity')
C=T/'continued-scope-bindings-20261111'
rows2=b"    'v10-1532-1555': {'volume': 'v10', 'first': 1532, 'last': 1555, 'previous': 1531},\n    'v12-1881-1904': {'volume': 'v12', 'first': 1881, 'last': 1904, 'previous': 1880},\n"
# Only the two documented literals; locate their historical insertion boundary by exact recorded digest.
def literal_insert(raw,row,expected):
 lines=raw.splitlines(keepends=True);start=next(i for i,l in enumerate(lines) if l.startswith(b'SLICES ='));end=next(i for i in range(start,len(lines)) if lines[i]==b'}\n')
 for i in range(start+1,end+1):
  candidate=b''.join(lines[:i])+row+b''.join(lines[i:])
  if sha(candidate)==expected:return candidate
 raise AssertionError('documented contiguous literal placement unavailable')
expected='73635ff061fdcd9c623ee9345cbd69280f12c354b2791dd0ab0d10d20bab2ad4'
try:result=literal_insert(raw,rows2,expected)
except AssertionError:result=literal_insert(raw,b''.join(reversed(rows2.splitlines(keepends=True))),expected)
transform(result,expected,'continued-scope-bindings identity two rows')
for name in ['v09-next-slice.json','v11-v12-v10-next-slices.json','v09-1419-next-slice.json','v11-v12-next-and-v09-title.json']:
 j=json.loads((C/name).read_text());assert sha(raw)==j['before']['sha256']
 row=j.get('only_inserted_literal',j.get('inserted_literal'))
 if not row.startswith('    '):row='    '+row+'\n'
 base=raw
 if 'replaced_literal' in j:base=base.replace(j['replaced_literal']['before'].encode(),j['replaced_literal']['after'].encode())
 result=literal_insert(base,row.encode(),j['after']['sha256'])
 transform(result,j['after']['sha256'],name)
compile(raw,'recovered rolling helper','exec');p.write_bytes(raw);(D/'chain.json').write_text(json.dumps(log,indent=2)+'\n');print('EXACT FINAL',len(raw),sha(raw))
