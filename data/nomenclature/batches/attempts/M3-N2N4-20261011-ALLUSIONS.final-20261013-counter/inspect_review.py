import json, pathlib, hashlib, sys, collections
if len(sys.argv)<2:sys.argv.append('import')
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
P_PATH='data/nomenclature/batches/attempts/M3-N2N4-20261011-ALLUSIONS.final-20261013.producer.json'
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def read(p):return (ROOT/p).read_text(encoding='utf-8-sig')
P=json.loads(read(P_PATH))
ARCH=json.loads(read(P['complete_literary_evidence_archive']['candidate_local_path']))
def attachment(name):return next(a['candidate_local_path'] for a in P['attachments'] if a['formal_target_path'].endswith('/'+name))
def lines(p):return [json.loads(l) for l in read(p).splitlines() if l.strip()]
def dump(x):return json.dumps(x,ensure_ascii=False,indent=2)
if sys.argv[1]=='catalog':
 print('ARCH KEYS',list(ARCH));print('FILES',len(ARCH['files']))
 for n,a in enumerate(ARCH['files']):
  path=a['original_path']
  if any(s in path.lower() for s in ['allusion','allusions','bp','cn','cq']):print(n,a['bytes'],path)
 print('ITEM N2',collections.Counter(str(i['n2_correspondence'])[:100] for i in P['item_records']))
elif sys.argv[1]=='file':
 p=sys.argv[2];s=read(p);start=int(sys.argv[3]) if len(sys.argv)>3 else 0;end=int(sys.argv[4]) if len(sys.argv)>4 else len(s)
 print(s[start:end]); print('\nCHARS',start,min(end,len(s)),len(s))
elif sys.argv[1]=='archive':
 for n in map(int,sys.argv[2:]):
  a=ARCH['files'][n];b=(ROOT/a['candidate_local_path']).read_bytes();assert sha(b)==a['sha256']
  print('\nFILE',n,a['original_path'],'\n'+b.decode('utf-8-sig'))
elif sys.argv[1]=='keys':
 for name in ['actual-use-current.jsonl','shared-package-bounded-records.jsonl','shared-additional-source-records.jsonl']:
  ll=lines(attachment(name));print(name,len(ll))
  for n,i in enumerate(ll):
   if n<2 or n==174:print(n,dump(i))
elif sys.argv[1]=='items':
 for i in P['item_records'][int(sys.argv[2]):int(sys.argv[3])]:
  print(dump(i))
elif sys.argv[1]=='arcpart':
 n=int(sys.argv[2]);a=ARCH['files'][n];b=(ROOT/a['candidate_local_path']).read_bytes();assert sha(b)==a['sha256'];ss=b.decode('utf-8-sig').splitlines()
 start=int(sys.argv[3]);end=int(sys.argv[4]);print('FILE',n,a['original_path'],'LINES',start,end,'TOTAL',len(ss))
 for k in range(start-1,min(end,len(ss))):print(str(k+1)+': '+ss[k])
