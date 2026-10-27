"""Verify already-read complete P/C override units reach the specified current route; no changes or semantic approval."""
import remainder_audit as a,json,csv
def locate(h):return next(x for x in a.arc('ORGANIZATIONS') if x['sha256'].startswith(h))
def tab(x):return list(csv.DictReader(a.path(x['candidate_local_path']).read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'))
p=locate('06441C7A');c=locate('D2251478');ps=tab(p);cs=tab(c)
pr=a.producer('ORGANIZATIONS');at=next(x for x in pr['attachments'] if x['candidate_local_path'].endswith('/actual-use-current.jsonl'));rr=[json.loads(t) for t in a.path(at['candidate_local_path']).read_text(encoding='utf-8-sig').splitlines()]
checks=[]
for i,(pv,cv) in enumerate(zip(ps,cs),2):
 wanted=set(pv['local_key'].split(';'));matches=[]
 for j,r in enumerate(rr[:1239],1):
  u=r['current_projection']['payload'];q=u['P_use']
  if q['anchor']==pv['anchor'] and set(q['local_key'].split(';')) & wanted:
   matches.append({'current_line':j,'local_key':q['local_key'],'priority':q['anchor_specific_priority'],'priority_matches':q['anchor_specific_priority']=='use-overrides.tsv#'+pv['anchor'],'whole_unit_successor':u.get('five_span_successor'),'effective_fragment':u['effective_name_fragment_after']})
 mapping={'chinese_unit_or_context':'P_chinese_context','english_construction':'P_english_construction','limits':'P_limits'}
 present=set(k for x in matches for k in x['local_key'].split(';'))
 same_anchor=[{'current_line':j,'local_key':r['current_projection']['payload']['P_use']['local_key'],'priority':r['current_projection']['payload']['P_use']['anchor_specific_priority']} for j,r in enumerate(rr[:1239],1) if r['current_projection']['payload']['anchor']==pv['anchor']]
 checks.append({'P_line':i,'source_P':pv,'source_C':cv,'complete_C_P_fields_equal':all(cv.get(mapping.get(k,k))==v for k,v in pv.items()),'current_routes':matches,'missing_direct_keys':sorted(wanted-present),'same_anchor_whole_unit_routes':same_anchor,'boundary':'Exact P override and C record remain in archive under source path/hash; current named priority resolves to this complete unit. Five-span A successors override historical affected fields; other conditions remain inherited. A shared anchor unit is not a direct per-key ownership assignment.'})
inherited=[]
for j in [1244,1245]:
 v=rr[j]['current_projection']['payload'];src=v['source'];f=next(x for x in a.arc('ORGANIZATIONS') if x['sha256']==src['sha256']);raw=tab(f)
 inherited.append({'line':j+1,'source':src,'entire_payload_rows_equal':raw==v['payload_rows'],'rows':len(raw),'exact_differences':[{'row':i+1,'source':x,'current':y} for i,(x,y) in enumerate(zip(raw,v['payload_rows'])) if x!=y]})
a.save('organization-overrides-and-inherited-current.json',{'task_id':a.TASK,'current_attachment':at,'P_archive':p,'C_archive':c,'checks':checks,'inherited_complete_units':inherited,'boundary':'Scope-limited source/current transfer, not all unique uses and not acceptance; raw historical units preserved, explicit A successor priority.'})
print('P/C overrides',len(checks),'C fields unequal',sum(not x['complete_C_P_fields_equal'] for x in checks),'missing direct keys',[(x['P_line'],x['missing_direct_keys']) for x in checks if x['missing_direct_keys']],'no current anchor routes',[(x['P_line'],x['source_P']['anchor']) for x in checks if not x['same_anchor_whole_unit_routes']],'bad priorities',[(x['P_line'],v['current_line']) for x in checks for v in x['current_routes'] if not v['priority_matches']]);print('Inherited units',inherited)
