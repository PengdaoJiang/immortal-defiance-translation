import ast,json,hashlib,subprocess,sys
from pathlib import Path
R=Path.cwd();sys.path.insert(0,str(R/'scripts'));import reuse_kernel as k,status_relations as sr
D=Path('data/editorial/m6/technical-20261106');O=D/'project-thirteen-metadata-20261114'
commits={1:'4bef54419e5fd24abdcfee8cbbc0308aeab08ba2',2:'558ffd9b77c4072d653728652a9b3a5c254c9db8',3:'692d5200d5d737e1a9ba1e8cc19ff4b4c0fb4b23',4:'f440a98299ef515a56a6cfe21cfce4a6fd92348c',5:'7ec64841a7f2072c4fd068b9f4aa0a420050c081',6:'371466a22dc9e4813b04de8ac2f2debf80a85602',7:'78b7479ae0b95cf8400ed164fd1be6772d66d7f1',8:'781910e3e307e6a2447fb4d431fcfdf371e12586',10:'e49338136d2ba8590cef7d94e90241d76161129a',11:'87796420ab375babafe569c610bc023a48e2bef2',12:'1370aef80d9197467cc2d9a64bf90735747455fe',13:'349a1e0b286a86d79be4efa291f7caa7128d953c'}
commits[9]='e5a497a4f33c640867083e2f1548edf8c0056410'
commits=dict(sorted(commits.items()))
# Execute actual installed prefix, stopping immediately before target payload loop.
t=ast.parse(Path(k.__file__).read_text());fn=next(n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='prepare_reuse');loop=next(n for n in fn.body if isinstance(n,ast.For) and ast.unparse(n.target)=='(pins, manifest_raw, qa_raw)');prefix=[]
for node in loop.body:
 if isinstance(node,ast.For):break
 prefix.append(node)
code=compile(ast.fix_missing_locations(ast.Module(body=prefix,type_ignores=[])),'installed-kernel-prefix-only','exec')
index='9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
rows=[];results=[]
def readpair(mp,qp):
 mb=mp.read_bytes();qb=qp.read_bytes();m=k.document(mb);q=k.document(qb);pins=k.SelectedPins(m['scope']['scope_id'],k.digest(mb),k.digest(qb),index,json.dumps(m['pipeline_code'],sort_keys=True,separators=(',',':')).encode(),tuple(m['scope']['source_unit_ids']),m['subject_sha256'],tuple(m['receipt_ids']));return mb,qb,m,q,pins
for v,commit in commits.items():
 folder=D/'v01-formal-reception-20261110' if v==1 else next(D.glob(f'v{v:02}-volume-reception-*'))
 mp=folder/('RECEPTION.json' if v==1 else 'manifest.json');qp=folder/'final-approved-qa.json';mb,qb,m,q,pins=readpair(mp,qp);succ=None;amend={}
 if v==7:
  sd=D/'v07-approved-clan-amendment-reception-20261111';sm=sd/'manifest.json';sq=sd/'affected-approved-qa.json';smb,sqb,_,_,sp=readpair(sm,sq);amend[pins.scope_id]=(sp,smb,sqb);succ=dict(manifest=str(sm),manifest_sha256=k.digest(smb),qa=str(sq),qa_sha256=k.digest(sqb))
 row=dict(manifest=str(mp),manifest_sha256=k.digest(mb),qa=str(qp),qa_sha256=k.digest(qb),status_commit=commit,successor=succ);rows.append(row)
 result={'scope':pins.scope_id,'metadata_prefix':'not-run','status_identity':'not-run','target_source_payload_reads':0}
 env=dict(vars(k),pins=pins,manifest_raw=mb,qa_raw=qb,scope_ids=set(),source_index_sha256=index,amendments=amend,used_amendments=set())
 try:
  exec(code,env);result['metadata_prefix']='PASS to target payload boundary'
  for r in env['rows']:
   assert r['status']=='approved' and r['complete_source_coverage'] is True and r['empty_english_segments']==0 and r['title_translated'] is True and r['source_paragraphs_total']==r['source_paragraphs_covered']
  result['qa_row_metadata']='PASS'
 except Exception as e:result['metadata_prefix']=str(e)
 try:
  raw=subprocess.check_output(['git','show',commit+':data/alignment/status.tsv']);got=sr.admitted_selected_rows(m,raw,pins.source_ids);assert all(x['translation_status']=='approved' for x in got.values());result['status_identity']='PASS actual recorded commit bytes'
 except Exception as e:result['status_identity']=str(e)
 results.append(result)
(O/'THIRTEEN_SELECTION.json').write_text(json.dumps({'status':'THIRTEEN METADATA SELECTION; final HEAD unset; NOT executable final input','missing':[],'whole_receptions':rows},indent=2)+'\n')
(O/'METADATA_RESULTS.json').write_text(json.dumps({'method':'Actual installed kernel loop prefix stopped before any target payload length/hash; actual status metadata bytes checked, no target/source/capture','results':results},indent=2)+'\n');print(json.dumps(results,indent=2))
