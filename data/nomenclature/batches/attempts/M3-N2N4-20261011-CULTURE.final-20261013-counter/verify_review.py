import sys
sys.dont_write_bytecode=True
import json,pathlib,hashlib,collections,csv
from audit_view import ROOT,JOB,P,d,sha,asset,att
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as p
TASK='01a13436-53bc-7642-baaf-c64f139652cc'
checks=[];errors=[];locked={}
def check(label,passed,detail=None):
 checks.append({'check':label,'passed':bool(passed),'detail':detail})
 if not passed:errors.append(label)
def lock(path,role,expected=None):
 path=pathlib.Path(path)
 if not path.is_absolute():path=ROOT/path
 if not path.exists():check('input exists '+str(path),False);return
 got=sha(path);rel=path.relative_to(ROOT).as_posix()
 if expected:check('input hash '+rel,got==expected,{'expected':expected,'actual':got})
 if rel not in locked:locked[rel]={'path':rel,'sha256':got,'bytes':path.stat().st_size,'access_scope':role}
 elif role not in locked[rel]['access_scope']:locked[rel]['access_scope']+='; '+role
 return got
pc=ROOT/'scripts/novel_pipeline.py';code_before=sha(pc)
lock(P,'exact signed producer and all206 governed projections','123F900C4AFB6DCA6D6B8DCD6C7C907D00C590BD8C64A37463A3452A6B2EB84C')
for name,a in att.items():
 lock(a['candidate_local_path'],'exact attached '+name,a.get('sha256',a.get('file_sha256')))
ap=d['complete_literary_evidence_archive'];lock(ap['candidate_local_path'],'archive routing; relevant actual P/C/A originals and exact copies checked only',ap['sha256'])
archive=json.loads((ROOT/ap['candidate_local_path']).read_text(encoding='utf-8-sig'))['files']
for a in d['actual_producer_confirmation']['confirmation_and_interpretation_artifacts']:
 lock(a['path'],'confirmation/lineage prose read; binding JSONL mechanically checked, not full separate literary claims',a['sha256'])
confirm=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-culture-20261013'
lock(confirm/'output-locks.json','producer output lock','3F66EAA9375AAC2E76775ED86CCA230C9FA37BA811E0B1685A8E8332C80D01A6')
for filename in ['output-locks.json','input-locks.json']:
 obj=json.loads((confirm/filename).read_text(encoding='utf-8-sig'))
 for x in obj['files']:lock(x['path'],'P declared exact '+filename,x['sha256'])
for name in ['AGENTS.md','data/cli-construction/m3-final-ready-counters-common-20261013.txt','data/governance/schema.md','docs/editorial/codex-governance.md','scripts/novel_pipeline.py','scripts/pipeline_governance.py']:
 lock(name,'rules/schema read; pipeline only applicable functions/constants inspected')
event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
check('real first event identity',event.get('type')=='thread.started' and event.get('thread_id')==TASK)
check('C distinct from signed actual P',d['producer_task_id']!=TASK)
review=json.loads((JOB/'counter-review.json').read_text(encoding='utf-8'))
schema_errors=p._required_object_keys(review,p.M3_N2N4_REVIEW_REQUIRED_KEYS,label='C')
records=p._records_by_declared_item_set(review.get('item_reviews'),[i['item_id'] for i in d['item_records']],label='C item_reviews',errors=schema_errors)
for k,v in {'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':d['batch_id'],'producer_receipt_id':'RCP-20261013-6019','producer_output_sha256':sha(ROOT/P),'subject_sha256':d['subject_sha256']}.items():
 check('C field '+k,review.get(k)==v)
recomputed=[]
for i in d['item_records']:
 key=i['item_id'];x=i['exact_current_projection'];prom=x['promotion']
 tables={'english-precedents':x['english_precedents'],'rendering-candidates':x['rendering_candidates'],'name-analysis':x['name_analysis']}
 tb={prom['owner_table']:prom['owner_rows'],'aliases':prom['matching_alias_rows'],'term-variants':prom['matching_variant_rows'],'relations':prom['entity_relation_rows']}
 actual=p.nomenclature_item_subject_sha256(key,'M3',item_owners={key:x['item']},tables=tables,research_source_metadata={s['source_id']:s for s in x['linked_sources']},termbase_tables=tb)
 check('governed subject '+key,actual==i['item_subject_sha256'])
 recomputed.append({'item_id':key,'item_subject_sha256':actual})
 if key in records:
  _,r=records[key];schema_errors+=p._required_object_keys(r,p.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS,label=key)
  check('C item binds '+key,r['item_subject_sha256']==actual and r['recommendation'] in {'accepted','rework-required','unresolved'} and bool(r.get('independent_reason')))
check('standard C required keys and unique complete set',not schema_errors,schema_errors)
check('batch subject from actual governed projections',p.canonical_payload_sha256(sorted(recomputed,key=lambda v:v['item_id']))==d['subject_sha256'])
manifest=json.loads((ROOT/att['input-manifest.json']['candidate_local_path']).read_text(encoding='utf-8-sig'))
check('real attached input manifest canonical hash',p.canonical_payload_sha256(manifest)==d['input_manifest_sha256'])
check('counts189/17',collections.Counter(r['recommendation'] for r in review['item_reviews'])=={'accepted':189,'rework-required':17})
for finding in json.loads((JOB/'findings.json').read_text(encoding='utf-8'))['findings']:
 for loc in finding['locations']:
  if loc.get('path')==P:
   cur=d
   for token in loc['json_pointer'].strip('/').split('/'):cur=cur[int(token)] if isinstance(cur,list) else cur[token]
   check('finding exact current '+finding['finding_id']+' '+loc['json_pointer'],cur==loc.get('current'))
uses=asset('actual-use-current.jsonl')
check('419 aggregate records',len(uses)==419)
dec=[json.loads(x) for x in (JOB/'actual-use-dispositions.jsonl').read_text(encoding='utf-8').splitlines()]
check('419 decisions bind exact containers',len(dec)==419 and all(r['record_1_based']==n and r['aggregate_container_canonical_sha256']==p.canonical_payload_sha256(u) for n,(r,u) in enumerate(zip(dec,uses),1)))
check('two current heads only require use repair',[r['record_1_based'] for r in dec if r['disposition'].startswith('rework')]==[54,260])
n4=json.loads((JOB/'n4-relationship-reviews.json').read_text(encoding='utf-8'))['relationship_reviews']
check('24 exact N4 reviewed',len(n4)==24 and all(x['item_id']==y['item_id'] and x['exact_relation_reviewed']==y['after'] for x,y in zip(n4,asset('exact-P-promotion-representations.jsonl'))))
parmap={}
for name in ['paragraphs.jsonl','paratext.jsonl']:
 path=ROOT/'build/manifests'/name;lock(path,'whole-file hash;206 attached anchors plus17 specific newly displayed source paragraphs')
 parmap.update({v['paragraph_id']:v for v in map(json.loads,path.read_text(encoding='utf-8-sig').splitlines())})
up=ROOT/'build/manifests/source-units.jsonl';lock(up,'source-unit headings matched to20 attached heading anchors')
for v in map(json.loads,up.read_text(encoding='utf-8-sig').splitlines()):
 t=v['heading_critical'];parmap[v['source_unit_id']+'#heading']={'zh_critical':t,'critical_sha256':hashlib.sha256(t.encode('utf-8')).hexdigest().upper()}
check('current paragraph manifest',sha(ROOT/'build/manifests/paragraphs.jsonl')=='EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204')
anchors=[]
for u in uses:
 q=u.get('current_projection',u).get('payload',{})
 if 'zh_critical' in q:
  a=q['context_anchor'];anchors.append(a)
  check('current source-anchor text '+a,a in parmap and q['zh_critical']==parmap[a]['zh_critical'] and q['critical_text_sha256']==parmap[a]['critical_sha256'])
check('206 source-anchor records',len(anchors)==206)
for x in map(json.loads,(JOB/'local-source-windows.jsonl').read_text(encoding='utf-8').splitlines()):
 check('new source window '+x['paragraph_id'],x==parmap[x['paragraph_id']])
# No whole-history recursion: exact literary files actually read or uniquely interned.
paths={}
for line in (JOB/'reading-events.jsonl').read_text(encoding='utf-8').splitlines():
 r=json.loads(line)
 if pathlib.Path(r['path']).is_absolute():q=pathlib.Path(r['path'])
 else:q=ROOT/r['path']
 if q.is_relative_to(JOB):continue
 if q.exists():paths[q.relative_to(ROOT).as_posix()]=r['sha256']
for r in json.loads((JOB/'remaining-chain-sources.json').read_text(encoding='utf-8')):paths[r['path']]=r['sha256']
extra=[ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete'/f for f in ['P-CU-item-index.tsv','C-DD-item-decisions.tsv']]
extra+=[ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-local-final'/f for f in ['P-overlay.json','C-decisions.json']]
for q in extra:paths[q.relative_to(ROOT).as_posix()]=sha(q)
# Direct declared P/C locks from the actually read effective A, not inferred identities.
declared={
'build/cli-construction/m3-realm-counter-spirit-interfaces-20261011-du/job-02/producer.md':'56E921281C930EF600960450FCD71FA2E2C5597FBF5D27823054E8DFC70A1443',
'build/cli-construction/m3-realm-counter-spirit-interfaces-20261011-du/job-02/precise-deltas.json':'2575BC22A9DADA5E0867787AE029AA49F00964F754F25EF7F174D052285375B0',
'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-06/review.md':'8E20876B413221B538E2E1C6FA5762AAC4372F11AF9914F0DFF95E57B4E3637D',
'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-06/operation-dispositions.json':'395F86EA1508B63CAF140FE2BE4CC5968F38E77726AD8135424A008B7D091E7F',
'build/cli-construction/m3-two-consciousness-spirit-carriers-20261011-ef/job-01/producer.md':'5A38D41AE9BC30CD286992EC4C75915101EED35CCC1D67CB1573CCE1B7774C3A',
'build/cli-construction/m3-two-consciousness-spirit-carriers-20261011-ef/job-01/precise-deltas.json':'4B013086980C2D3E7368DE30471FE83CC0F1DAA9D620AF81FD30DFF5CB51E51B',
'build/cli-construction/m3-last-local-counter-adjudication-20261011-ei/job-01/review.md':'CA85ED0573CB607EDBE7A99E8829BBEA4CB5AD7FA295954C8EA92D72F5B30025',
'build/cli-construction/m3-last-local-counter-adjudication-20261011-ei/job-01/operation-reviews.json':'14854E8497F78503C2128E5E5613A8662359B367261936F5E6577FC765B9327E'}
for path,h in declared.items():lock(path,'actual effective A declared direct P/C lock',h)
manifest_locks={
'build/cli-construction/m3-realm-counter-spirit-interfaces-20261011-du/job-02/handoff-locks.json':'3CDCD27A3B8BEDC83252539A268270FF0BB9C96679EB3CBA198BEE997D12573B',
'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-06/handoff-locks.json':'53FA12C89AE8A7B7AE91900FB90924A45DBD52882945E3E2D633F017FBA8654F',
'build/cli-construction/m3-two-consciousness-spirit-carriers-20261011-ef/job-01/output-locks.json':'3A220CD8CAF5CE3400083DAE5F6E5E78D69EFEDA1E29BDB22498BD3FE43323EF',
'build/cli-construction/m3-last-local-counter-adjudication-20261011-ei/job-01/output-locks.json':'94330C72E0D3325220A7C3349F59F5862AB5333663A31AA69263F0CBBFE76022'}
for path,h in manifest_locks.items():
 lock(path,'effective A declared direct output manifest',h)
 obj=json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
 for a in obj.get('outputs',[]):
  if a['path'] in paths:lock(a['path'],'full direct literary output declared by frozen P/C manifest',a['sha256'])
seen_chain=set()
for i in d['item_records']:
 c=i['effective_inherited_literary_chain'];pairs=[(c['effective_package_A_path'],c['effective_package_A_sha256']),(c['selection_locator'].rsplit(':',1)[0],c['selection_source_sha256'])]
 for path,h in pairs:
  if (path,h) not in seen_chain:lock(path,'P item effective inherited chain binding',h);seen_chain.add((path,h))
bindings=[]
for path,h in sorted(paths.items()):
 lock(path,'actual read event/specific literary chain; exact view scope in reading-scope.md',h)
 if '/attempts/' not in path and '/cli-construction/' not in path:continue
 matches=[z for z in archive if z['sha256']==h]
 exact=[z for z in matches if z['original_path']==path]
 match=(exact or matches)
 if match:
  a=match[0];lock(a['candidate_local_path'],'byte-identical reachable evidence copy; literary reading on exact original',h)
  bindings.append({'original_path':path,'sha256':h,'candidate_local_path':a['candidate_local_path'],'archive_original_path':a['original_path'],'exact_original_path_match':bool(exact)})
 else:
  # Reading protocols / duplicate carrier tables need not all be independent chain roots.
  bindings.append({'original_path':path,'sha256':h,'archive_copy':None,'scope':'Direct original remains reachable; examine whether required chain artifact or ancillary read record.'})
for b in bindings:
 if b.get('archive_copy','x') is not None:continue
 source=ROOT/b['original_path']
 group='EF' if 'm3-two-consciousness-spirit-carriers-' in b['original_path'] else 'EI'
 target=JOB/'supplemental-evidence'/group/source.name
 assert target.resolve().is_relative_to(JOB.resolve())
 if '--write' in sys.argv:
  target.parent.mkdir(parents=True,exist_ok=True)
  target.write_bytes(source.read_bytes())
 b['supplemental_copy_in_this_C_bundle']=target.relative_to(JOB).as_posix()
 b['supplemental_copy_role']='Exact bytes supplied for downstream A and existing final delivery channel; not installed into signed P or final archive-index-v9'
 check('supplemental same-byte copy '+b['supplemental_copy_in_this_C_bundle'],target.exists() and sha(target)==b['sha256'])
check('pipeline code stable during check',sha(pc)==code_before)
output={'schema_version':1,'task_id':TASK,'scope':'C artifact schema/identity/exact P binding, current-use/source anchors and relevant evidence reachability only; no complete-receipt validator or M2 guard fabricated','pipeline_sha256':code_before,'checks':checks,'errors':errors,'check_count':len(checks),'passed_count':sum(x['passed'] for x in checks),'literary_rework_count':17,'limitations':['Mechanical checks do not decide literature','Formal registry P/C/A still controlled by main task','Unchanged historical source windows and all N2 site visits inherited, not claimed as new full reading','Input manifest hash verified from actual attached JSON, not a new formal M2 guard']}
if '--write' in sys.argv:
 (JOB/'qa.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (JOB/'input-locks.json').write_text(json.dumps({'task_id':TASK,'files':list(locked.values())},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (JOB/'evidence-bindings.json').write_text(json.dumps(bindings,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'checks':len(checks),'errors':errors,'inputs':len(locked),'chain_bindings':len(bindings),'no_archive_copy':[b['original_path'] for b in bindings if b.get('archive_copy','x') is None]},ensure_ascii=False))
sys.exit(bool(errors))
