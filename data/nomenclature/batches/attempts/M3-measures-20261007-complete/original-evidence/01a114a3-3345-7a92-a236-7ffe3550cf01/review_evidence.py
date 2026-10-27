"""Limited read-only input audit; writes only this C job's evidence and handoff."""
import sys, json, pathlib, hashlib, datetime
sys.argv.append('noop')
import review_read as rr
ROOT,P,JOB=rr.ROOT,rr.P,rr.JOB
def write(name,obj):
 (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if sys.argv[1]=='evidence':
 local=rr.read(P/'inputs/local-context.json'); ke=rr.read(P/'inputs/ke-followup.json')
 scopes={'P_local': [x['paragraph_id'] for x in local['paragraphs']], 'P_ke':[x['paragraph_id'] for x in ke['paragraphs']]}
 small=set()
 for x in rr.D['inherited_h_small_families']['entries'].values(): small.update(x.get('adopt',[]))
 for x in rr.D['h_length_predecessors']: small.update(x['anchors'])
 scopes['h_small_adopt_and_length']=sorted(small)
 ranges={522:[41,42,43],538:[51,52,53],550:[52,53,54],1930:[11],1953:[62],1220:[29],1265:[1,2,3,15,16,20,21,22,51],1643:[21,27],1628:[42],1629:[26],1258:[42],1260:[55],1264:[24,25,26,27,28,29],1266:[5],1464:[7],377:[30],380:[57],387:[33],986:[26],839:[22],844:[10],2:[29],109:[9],806:[3],1877:[41],1321:[7],1324:[7],1293:[1],2031:[20],220:[20,39],1726:list(range(50,56)),1728:list(range(2,12))}
 extra={f'SU-{u:06}-P{p:04}' for u,ps in ranges.items() for p in ps}
 nested={x['anchor'] for x in rr.maps('c1') if x['anchor'] and any(s in x['anchor'] for s in ['SU-001726','SU-001727','SU-001728'])}
 scopes['C_targeted']=sorted(extra|nested)
 scopes['version_comparison']=[x['current']['paragraph_id'] for x in local['version_comparison']]
 ids=set().union(*[set(v) for v in scopes.values()])
 manifest=ROOT/'build/manifests/paragraphs.jsonl'
 assert rr.sha(manifest)=='4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD'
 rs=[json.loads(s) for s in manifest.read_text(encoding='utf-8-sig').splitlines()]
 selected=[x for x in rs if x['paragraph_id'] in ids]
 assert len(selected)==len(ids)
 # Locked D758 local paragraphs read above agree with current B571 for these two sets.
 lookup={x['paragraph_id']:x for x in selected}
 assert all(lookup[x['paragraph_id']]['zh_critical']==x['zh_critical'] for x in local['paragraphs']+ke['paragraphs'])
 (JOB/'reviewed-context.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in selected),encoding='utf-8')
 mappings=[]
 for lab in ['c1','c2','k1','k2','k3','k4']:
  rows=rr.maps(lab)
  mappings.append({'label':lab,'target_rows':len(rows),'literal_groups_read':len({(x['item'],x['english']) for x in rows}),'selectors':'all original lines, grouped by item_id and English literal; effective P override/shared precedence applied by C'})
 headings=set(x['anchor'].split('#')[0] for x in rr.D['heading_routes'])
 headings.update(a.split('#')[0] for v in rr.D['heading_exclusions'].values() if isinstance(v,list) for a in v)
 unitpath=ROOT/'build/manifests/source-units.jsonl'
 units=[json.loads(s) for s in unitpath.read_text(encoding='utf-8-sig').splitlines()]
 write('review-scope.json',{'reviewer_task_id':'01a114a3-3345-7a92-a236-7ffe3550cf01','new_full_chinese_unique_paragraphs':len(ids),'scopes_overlapping_do_not_sum':scopes,'counts_by_overlapping_scope':{k:len(v) for k,v in scopes.items()},'mappings':mappings,'headings_newly_checked':[{'anchor':x['source_unit_id']+'#heading','text':x['heading_critical'],'critical_sha256':x['critical_sha256']} for x in units if x['source_unit_id'] in headings],'current_units_sha256':rr.sha(unitpath),'not_claimed':['new reading of inherited 4776 length paragraphs','new reading of all 1256 c1 body paragraphs','2025 raw 一刻 locator candidates exhaustively read','all small-family exclusions freshly read','6236 located anchors all semantically reread','formal M3 projection or acceptance']})
 print(json.dumps({'unique_new_chinese':len(ids),'counts':{k:len(v) for k,v in scopes.items()},'mapping_counts':mappings,'headings':len(headings)},ensure_ascii=False))
elif sys.argv[1]=='lock':
 inputs=rr.read(JOB/'input-verification.json')
 assert all(rr.sha(pathlib.Path(x['path']))==x['expected'] for x in inputs['checks'])
 plock=rr.sha(P/'handoff-locks.json')
 assert plock=='E404DEAE7FFA16824537685D9840EB3C440A004E770F7F8E1C9F52DF3F93E463'
 with (JOB/'stdout.jsonl').open(encoding='utf-8-sig') as f: identity=json.loads(f.readline())
 assert identity['thread_id']=='01a114a3-3345-7a92-a236-7ffe3550cf01'
 own=['counter-review.md','source-checks.md','review-scope.json','reviewed-context.jsonl','input-verification.json','review_read.py','review_evidence.py']
 extra=['data/cli-construction/m3-measures-complete-producer-20261007.txt','build/manifests/source-units.jsonl']
 write('handoff-locks.json',{'status':'frozen-independent-counter-review; rework-required; not-accepted','reviewer_task_id':identity['thread_id'],'identity_evidence':{'path':str(JOB/'stdout.jsonl'),'selector':'first thread.started record only','record':identity,'mutable_full_file_not_locked':True},'producer_task_id':'01a1147c-70bc-73a2-8f5c-a96def4f3ae1','locked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'producer_handoff':{'path':str(P/'handoff-locks.json'),'sha256':plock},'actual_inputs_inherited_lock':inputs['checks'],'additional_actual_inputs':[{'path':str(ROOT/x),'sha256':rr.sha(ROOT/x)} for x in extra],'execution_entry':'Current entry supplied verbatim by host in this task; historical continuation page not reopened','outputs':[{'path':x,'sha256':rr.sha(JOB/x)} for x in own],'disposition':'Eight substantive local rework requests in counter-review.md; five P partial/unresolved uses remain; no A, formal receipt, or future projection signed','stop':'M3 internal C only; freeze and hand off to main or eligible independent A'})
 print('Frozen outputs:',len(own),'handoff sha256:',rr.sha(JOB/'handoff-locks.json'))
