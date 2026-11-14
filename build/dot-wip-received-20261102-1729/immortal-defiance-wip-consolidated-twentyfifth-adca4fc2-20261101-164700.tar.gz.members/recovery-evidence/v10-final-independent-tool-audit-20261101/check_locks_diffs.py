from pathlib import Path
import json,hashlib,re,shutil
R=Path('.'); C=R.parent/'v10-package-current-layout-20261101'; A=R.parent/'v10-final-independent-tool-audit-20261101'
def ident(p):
 b=p.read_bytes();return {'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)}
meta=json.loads((C/'FINAL-code-artifact-identities.json').read_bytes());count=0
for group,rows in meta.items():
 if not isinstance(rows,list):continue
 for row in rows:
  got=ident(Path(row['path']));assert all(got[k]==row[k] for k in got),(group,row['path'],got);count+=1
snap={str(p):ident(p) for p in C.iterdir() if p.is_file()}
D=json.loads((C/'FINAL-required-direct-inputs.json').read_bytes())
for row in D['files']:
 got=ident(R/row['path']);assert all(got[k]==row[k] for k in got),row['path']
# independently apply unified diff rather than running git/patch against supplied paths.
def apply_diff(text):
 lines=text.splitlines(keepends=True);i=0;outputs=[]
 while i<len(lines):
  assert lines[i].startswith('--- ');old=Path(lines[i][4:].strip());i+=1
  assert lines[i].startswith('+++ ');new=Path(lines[i][4:].strip());i+=1
  src=old.read_text().splitlines(keepends=True);out=[];pos=0
  while i<len(lines) and not lines[i].startswith('--- '):
   m=re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@.*\n?',lines[i]);assert m,lines[i];i+=1
   start=int(m[1])-1;out+=src[pos:start];pos=start;oldn=newn=0
   while i<len(lines) and not lines[i].startswith(('@@ ','--- ')):
    x=lines[i];i+=1
    if x.startswith('\\ No newline'):continue
    assert x[0] in ' +-'; payload=x[1:]
    if x[0] in ' -':assert src[pos]==payload,(old,pos);pos+=1;oldn+=1
    if x[0] in ' +':out.append(payload);newn+=1
   assert oldn==int(m[2] or 1) and newn==int(m[4] or 1)
  out+=src[pos:];assert ''.join(out).encode()==new.read_bytes(),new;outputs.append(str(new))
 return outputs
result={'locked_code_and_artifacts':count,'direct_inputs':len(D['files']),'diffs':{name:apply_diff((C/name).read_text()) for name in ['FINAL-from-structure.diff','FINAL-full-candidate.diff']},'snapshot':snap}
(A/'initial-lock-diff-checks.json').write_text(json.dumps(result,indent=2)+'\n')
T=A/'candidate-copy';shutil.copytree(C,T,dirs_exist_ok=True)
print(json.dumps({k:v for k,v in result.items() if k!='snapshot'}))
