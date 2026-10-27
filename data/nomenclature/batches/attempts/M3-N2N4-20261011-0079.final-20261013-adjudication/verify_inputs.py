import json, hashlib, collections, sys
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
CROOT=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013-counter'
V=CROOT/'reading-views'
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def read(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 b=p.read_bytes()
 with (JOB/'observed-inputs.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(b),'bytes':len(b)},ensure_ascii=False)+'\n')
 return b
def j(p):return json.loads(read(p))
P=j('data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013.producer.json')
C=j('data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013.counter-review.json')
cmd=sys.argv[1]
if cmd=='remaining':
 for i in P['item_records']:
  for e in i['exact_current_projection']['english_precedents']:
   if int(e.get('precedent_id',e.get('english_precedent_id','ENPR-000000')).split('-')[-1])>=2741:
    print(i['item_id'],json.dumps(e,ensure_ascii=False))
 for key in ['candidate_state','mechanical_preparation','reserved_receipts_only','limits','same_P_standard_repair','safe_representation_successor','producer_confirmation']:
  print(key,json.dumps(P.get(key),ensure_ascii=False))
elif cmd=='extras':
 g2=j(V/'group-2.json');g3=j(V/'group-3.json');print('root groups exact payload equal',all(a['payload']==b['payload'] for a,b in zip(g2,g3)))
 seen=set()
 def strs(x):
  if isinstance(x,dict):
   for k,v in x.items():yield from strs(v)
  elif isinstance(x,list):
   for v in x:yield from strs(v)
  elif isinstance(x,str):yield x
 for x in g2:
  base={k:v for k,v in x['payload'].items() if k not in ('A_record','job_local_P_source_copy')}
  seen.update(strs(base))
 for n,x in enumerate(g2,1):
  for s in strs(x['payload'].get('A_record')):
   if s not in seen:
    print('root A unique',n,s);seen.add(s)
 policies=j(V/'base-use-policies.json');items={x['payload']['current_literary_record']['item_id']:x['payload']['current_literary_record'] for x in j(V/'group-5.json')}
 for x in policies:
  q=x['policy'];z=items[q['item_id']]
  if q.get('use_policy')!=z.get('use_policy'):print('base policy difference',json.dumps(q,ensure_ascii=False))
 for x in j(V/'shared-full.json'):
  print('SHARED',x['line'],x['association'].get('linked_item_ids'),x['current'].get('record_type'),x['current'].get('stream'))
elif cmd=='verify':
 checks=[]
 def ck(n,v):checks.append({'check':n,'pass':bool(v)})
 ck('P exact',sha(read('data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013.producer.json'))=='DC8C89035D48C4DE1107E95B412A09E0D01758DA34336B263D5B91BA1EADB557')
 ck('C exact and archived copy',sha(read('data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013.counter-review.json'))==sha(read(CROOT/'counter-review.json'))=='6FF36562887F7C384E401AEEFBE69A7AD74F5AD843DC908DF174E3FAF7DB2E9E')
 ck('C output lock',sha(read(CROOT/'output-locks.json'))=='B08A159F6340BFB1CB510A0FC3CC4F820D7FFD78E0D9B6A187F93FDAC36BCEA3')
 locks=j(CROOT/'output-locks.json')
 for x in locks['files']:
  p=x.get('path',x.get('relative_path'));b=read(CROOT/p);ck('C locked output '+p,sha(b)==x['sha256'])
 for x in P['attachments']+P['same_P_lifecycle_supplement']:
  b=read(x['candidate_local_path']);ck('P attachment '+x['formal_target_path'],sha(b)==x['sha256'] and len(b)==x['bytes'])
 ck('archive-index',sha(read(P['complete_literary_evidence_archive']['candidate_local_path']))==P['complete_literary_evidence_archive']['sha256'])
 att=next(x for x in P['attachments'] if x['candidate_local_path'].endswith('/actual-use-current.jsonl'))
 rows=[json.loads(s) for s in read(att['candidate_local_path']).decode('utf-8').splitlines()]
 line_seen=[]
 for g in range(1,9):
  for v in j(V/f'group-{g}.json'):
   for n in v['attachment_lines']:
    line_seen.append(n);ck(f'lossless view group{g} line{n}',v['payload']==rows[n-1]['current_projection']['payload'])
 ck('views exhaustive exclusive attachment lines',sorted(line_seen)==list(range(1,len(rows)+1)))
 g6=j(V/'group-6.json');gseen=[]
 for q in j(V/'routes-unique.json'):
  for n in q['records']:
   z=g6[n-1]['payload'];z={k:v for k,v in z.items() if not ('src' in z and k in ('n','a','x'))}
   gseen.append(n);ck('route semantic preservation '+str(n),z==q['payload'])
 ck('routes exhaustive',sorted(gseen)==list(range(1,len(g6)+1)))
 g2=j(V/'group-2.json');g3=j(V/'group-3.json');ck('roots duplicate group2/group3', [x['payload'] for x in g2]==[x['payload'] for x in g3])
 g8=[x['payload']['exact_P_binding'] for x in j(V/'group-8.json')]
 for x in j(V/'group-7.json'):
  z=x['payload'];matches=[q for q in g8 if q['source_anchor']==z['source_anchor'] and q['upstream_span']==z['span']]
  ck('Nie mirror '+str(x['attachment_lines']),len(matches)==1 and matches[0]['new_effective_head']==z['new_head'] and matches[0]['new_consumption']==z['consumption'] and matches[0]['consumed_surface']=='天尊涅')
 ck('critical current',sha(read('build/zh-critical.txt'))=='D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A')
 pb=read('build/manifests/paragraphs.jsonl');ck('paragraphs current',sha(pb)=='EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204')
 pars={x['paragraph_id']:x for x in map(json.loads,pb.decode('utf-8-sig').splitlines())}
 for x in j(CROOT/'targeted-source-reading.json'):ck('targeted current source '+x['paragraph_id'],pars[x['paragraph_id']]==x)
 for x in j(V/'group-1.json'):
  q=x['payload']['source_context'].get('paragraph_record')
  if q:ck('Nie source unchanged '+q['paragraph_id'],q['zh_critical']==pars[q['paragraph_id']]['zh_critical'])
 table=read(CROOT/'item-opinions.md').decode('utf-8')
 for i,c in zip(P['item_records'],C['item_reviews']):
  ck('C exact item '+i['item_id'],all(i[k]==c[k] for k in ['item_id','item_subject_sha256','selected_rendering_id']) and c['reasoning'] in table)
 raw=j(CROOT/'findings.json')
 for section in ['observed_input_files','authority_files']:
  for x in j(CROOT/'input-locks.json')[section]:
   ck('upstream lock '+x['path'],sha(read(x['path']))==x.get('sha256',x.get('final_sha256')))
 ba=j('data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/P-BA-literary-delta.json')
 bj=j('build/cli-construction/m3-owner-and-0079-closeout-20261007-bj/job-02/precise-delta.json')
 for x in [q['replacement'] for q in ba['current_route_replacements']]+[q['new'] for q in bj['route_overrides']]:
  q=pars[x['source_anchor']];a,b=x['source_span']
  ck('successor current anchor '+x['overlay_id'],q['zh_critical'][a:b]==x['source_surface'] and q['critical_sha256']==x['source_paragraph_sha256'])
 for x in bj['route_overrides']:
  q=pars[x['new']['source_anchor']];a,b=x['consumption']['source_span']
  ck('whole consumption '+x['new']['overlay_id'],q['zh_critical'][a:b]==x['consumption']['source_unit'])
 manifest=j(next(x['candidate_local_path'] for x in P['attachments'] if x['candidate_local_path'].endswith('/input-manifest.json')))
 ck('canonical M2 input manifest',sha(json.dumps(manifest,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8'))==P['input_manifest_sha256'])
 ck('94 manifest inputs',set(x['item_id'] for x in manifest['item_inputs'])==set(x['item_id'] for x in P['item_records']))
 # Checks authenticate copies and bounds, not literary acceptance.
 out={'scope':P['batch_id'],'purpose':'read-only identity/bytes/coverage/reversibility/source verification; not literary judgment or formal M3 QA','checks':checks,'failures':[x for x in checks if not x['pass']]}
 (JOB/'input-qa.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('checks',len(checks),'failures',json.dumps(out['failures'],ensure_ascii=False))
