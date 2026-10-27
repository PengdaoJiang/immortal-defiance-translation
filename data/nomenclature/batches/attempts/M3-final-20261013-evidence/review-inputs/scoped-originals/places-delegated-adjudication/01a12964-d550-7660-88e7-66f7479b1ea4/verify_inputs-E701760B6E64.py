from read_locked import *
EXPECTED={'BS':'8ECE5BE217CAE42653CDE1D40714BFE1252FFD7F2B72BC86ED6EB2D65475FBDD','CC':'A551B00E733A2741804C91F51090831A5646013CED6EE88FA668358038C53C4A','CR':'4FA66BADF9CF4283B42ECF680EECFFBF8ABE8D2649E3F3C8CE49A1356886358D','CV':'E4C936DA0DD7C234CECBC3135637B854F0384EB6F1D723887E106C102E558869'}
rows=[]
def check(raw,sha,via):
 p=Path(raw)
 if not p.is_absolute():p=ROOT/p
 actual=digest(p) if p.is_file() else None
 rows.append({'path':p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p),'expected_sha256':sha,'sha256':actual,'matches':actual==sha,'via':via})
def walk(obj,via):
 if isinstance(obj,dict):
  raw=obj.get('fixed_path') or obj.get('path');sha=obj.get('sha256')
  if raw and sha and re.fullmatch('[A-Fa-f0-9]{64}',str(sha)):check(raw,sha.upper(),via)
  for v in obj.values():walk(v,via)
 elif isinstance(obj,list):
  for v in obj:walk(v,via)
for k,sha in EXPECTED.items():
 p=path(k,'handoff-locks.json');check(str(p),sha,k);walk(json.loads(p.read_text(encoding='utf-8-sig')),k)
ident=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])
assert ident['type']=='thread.started'
pcs=['01a115c3-0f75-7fb3-a57e-05db8cc4f29f','01a11617-3144-7942-ac64-85f15ffa55a8','01a1166a-4659-7120-8321-cb54a2c61412','01a11680-b490-7ff2-9863-daed76149243']
assert ident['thread_id'] not in pcs
for k in EXPECTED:
 first=json.loads(path(k,'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0]);assert first['type']=='thread.started';print(k,first)
out={'adjudicator_task_id':ident['thread_id'],'identity_event':ident,'identity_source':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'checks':rows,'scope':'Exact declared byte dependencies only; no literary verdict, no formal merge, no projection recomputation.'}
(JOB/'input-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
unique={x['path']:x for x in rows}
print('CHECKS',len(rows),'UNIQUE',len(unique),'FAILURES',[(x['path'],x['expected_sha256'],x['sha256'],x['via']) for x in rows if not x['matches']])
