import remainder_audit as a, json,csv
def tsv(p):return list(csv.DictReader(a.path(p).read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'))
def js(p):return a.obj(p)
def locate(h):return next(x['candidate_local_path'] for x in a.arc('ORGANIZATIONS') if x['sha256'].startswith(h))
p=a.producer('ORGANIZATIONS');at=next(x for x in p['attachments'] if x['candidate_local_path'].endswith('/actual-use-current.jsonl'))
rs=[json.loads(s) for s in a.path(at['candidate_local_path']).read_text(encoding='utf-8').splitlines() if s.strip()]
P=tsv(locate('AB39A52')); C=tsv(locate('E58A125')); A=tsv(locate('4FA9')) if any(x['sha256'].startswith('4FA9') for x in a.arc('ORGANIZATIONS')) else None
exact=js(locate('FDD957'));delta=js(locate('4B7B067')); print('DELTA keys',list(delta),'A exact keys',list(exact));print('OP example',json.dumps(delta['operations'][0],ensure_ascii=False)[:1000])
checks=[]
for i,r in enumerate(rs[:1239],1):
 v=r['current_projection']['payload'];line=int(v['P_line_including_header']);old=P[line-2];expected=old
 ops=[o for o in delta['operations'] if o.get('target',{}).get('line_including_header')==line]
 checks.append({'line':i,'P_line':line,'source_key':r['association']['source_key_sha256'],'P_equal':v['P_use']==old,'C_equal':v['C_disposition']==C[line-2],'successor':v.get('five_span_successor'),'differences':{k:{'old':old.get(k),'current':vv} for k,vv in v['P_use'].items() if old.get(k)!=vv}})
target=rs[1243]['current_projection']['payload'];exact_matches=[pt for pt,v in a.walk(target) if v==exact]
a.save('organizations-1239-and-five-unit-checks.json',{'task_id':a.TASK,'attachment':at,'P_path':locate('AB39A52'),'C_path':locate('E58A125'),'P_sha256':a.sha(locate('AB39A52')),'C_sha256':a.sha(locate('E58A125')),'checks':checks,'adopted_four_units_and_operations_path':locate('FDD957'),'exact_A_payload_matches':exact_matches,'boundary':'exact full source and explicit successor transfer; no acceptance'})
print('ROWS',len(checks),'unchanged P',sum(x['P_equal'] for x in checks),'unchanged C',sum(x['C_equal'] for x in checks),'A whole exact matches',exact_matches)
for x in checks:
 if not x['P_equal'] or not x['C_equal']: print(json.dumps(x,ensure_ascii=False))
print('CURRENT adopted payload keys',list(target))
units={u['unit_id']:u for u in exact['units']};routes=tsv(locate('9123D80'))
unitchecks=[]
for i,r in enumerate(rs[:1239],1):
 v=r['current_projection']['payload'];su=v.get('five_span_successor')
 if not su:continue
 expected=next(x for x in routes if x['P_use_map_line']==v['P_line_including_header'])
 unitchecks.append({'current_line':i,'source_key':r['association']['source_key_sha256'],'unit_id':su['unit']['unit_id'],'unit_equal':su['unit']==units[su['unit']['unit_id']],'route_equal':su['route']==expected,'consume_group':su['route']['consume_group']})
a.save('organizations-five-span-current-checks.json',{'task_id':a.TASK,'checks':unitchecks,'exact_A_all_four_units_twelve_operations_equal':bool(exact_matches),'boundary':'raw P_use is preserved historical address carrier; five_span_successor and exact_adoptions carry adopted whole units and operations'})
print('four-unit/five-span',unitchecks)
at2=next(x for x in p['attachments'] if x['candidate_local_path'].endswith('/additional-current-use-projections.jsonl'))
add=[json.loads(s) for s in a.path(at2['candidate_local_path']).read_text(encoding='utf-8').splitlines()];groups={}
for i,r in enumerate(add[:93],1):groups.setdefault(r['full_locked_handoff_record']['raw_C_source_record']['C_reason'],[]).append(i)
a.save('organizations-CE93-C-reason-view.json',{'attachment':at2,'groups':[{ 'rows':v,'exact_C_reason':k} for k,v in groups.items()]})
print('CE93 exact C reasons')
for k,v in groups.items():print(v,k)
