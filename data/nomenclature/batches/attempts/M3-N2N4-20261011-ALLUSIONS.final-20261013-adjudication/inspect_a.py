import json,pathlib,hashlib,sys
R=pathlib.Path('.');J=pathlib.Path.cwd();C=R/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ALLUSIONS.final-20261013-counter'
def js(p): return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
P=js(R/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ALLUSIONS.final-20261013.producer.json'); locks=js(C/'input-locks.json')['files']
A=js(next(R/x['path'] for x in locks if x['path'].endswith('archive-index-v9.json')))
def resolve(s):
 if s.isdigit(): return R/A['files'][int(s)]['candidate_local_path']
 if s.startswith('c:'): return C/s[2:]
 if s.startswith('l:'): return R/locks[int(s[2:])]['path']
 return R/s
if sys.argv[1]=='map':
 print('P TOP',[(k,len(v) if isinstance(v,(dict,list,str)) else v) for k,v in P.items()]);print('record',json.dumps(P['item_records'][0],ensure_ascii=False)[:22000]);print('ARCHIVE')
 for n,x in enumerate(A['files']):
  if any(x['candidate_local_path']==t['path'] for t in locks):print(n,x.get('source_path'),x['candidate_local_path'].split('original-files')[-1])
elif sys.argv[1]=='read':
 for arg in sys.argv[2:]:
  spec,sep,span=arg.partition('@');p=resolve(spec);t=p.read_text(encoding='utf-8-sig');lines=t.splitlines();a,b=map(int,span.split(':')) if sep else (1,len(lines));print('\nFILE',spec,'LINES',a,b,'OF',len(lines));print('\n'.join(f'{i+1}: {lines[i]}' for i in range(a-1,min(b,len(lines)))))
  with (J/'read-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'lines':[a,min(b,len(lines))]},ensure_ascii=False)+'\n')
elif sys.argv[1]=='check':
 errors=[]
 for x in locks:
  p=R/x['path'];h=hashlib.sha256(p.read_bytes()).hexdigest().upper()
  if h!=x['sha256']:errors.append([x['path'],h,x['sha256']])
 for name,exp in [('counter-review.json','0C1AFCE72FD806A6BE809CD05F98EFA3D7E0E4204302B98CCF35C8D7B87393EF'),('output-locks.json','9EC897988F2A872F54583BABC7E2ED5061C59D94C3EEDF944DB75D117E1B0E66')]:
  h=hashlib.sha256((C/name).read_bytes()).hexdigest().upper()
  if h!=exp:errors.append([name,h,exp])
 print('locked inputs',len(locks),'errors',errors)
 (J/'initial-lock-check.json').write_text(json.dumps({'checked':len(locks)+2,'errors':errors},indent=2),encoding='utf-8')
