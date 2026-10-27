"""Read-only exact local successor relationships; never install or sign future bytes."""
import remainder_audit as a,json
pre='build/native-construction/m3-p-names-titles-20261013/final-v8-local-successor-20261013/'
def rows(p):return [json.loads(t) for t in a.path(p).read_text(encoding='utf-8').splitlines() if t]
lock=a.obj(pre+'output-locks.json');assert a.sha(pre+'output-locks.json')=='341614584B78D17A0CB3699DB11899FD4D93E7F91FB26959B09254869B8DDDDB'
locks=[{**x,'equal':a.sha(x['path'])==x['sha256']} for x in lock['files']];assert all(x['equal'] for x in locks)
inputs=a.obj(pre+'input-locks.json');checks=[{**x,'equal':a.sha(x['path'])==x['sha256']} for x in inputs['files']];assert all(x['equal'] for x in checks)
p=a.producer('PERSONS');pr={x['item_id']:x['exact_current_projection'] for x in p['item_records']}
hrows=rows(next(x['candidate_local_path'] for x in p['attachments'] if x['candidate_local_path'].endswith('/exact-P-scope-handoffs.jsonl')));hi={x['item_id']:x for x in hrows}
def current(r):
 q=pr[r['item_id']];nm=r['table'].split('/')[-1];field=r['field']
 if nm=='english-main-selections.tsv':return q['selection'].get(field,'')
 if nm=='entities.tsv':return hi[r['item_id']]['current_owner_row'].get(field,'')
 key={'rendering-candidates.tsv':'rendering_candidates','name-analysis.tsv':'name_analysis','english-precedents.tsv':'english_precedents'}[nm]
 row=next(x for x in q[key] if all(x.get(k)==v for k,v in r['row_key'].items()));return row.get(field,'')
fields=rows(pre+'qian-feng-exact-fields.jsonl')+rows(pre+'second-double-exact-condition-fields.jsonl');assert len(fields)==30
fieldchecks=[{'item_id':r['item_id'],'table':r['table'],'row_key':r['row_key'],'field':r['field'],'v8_before_equal':current(r)==r['before'],'already_after':current(r)==r['after'],'before':r['before'],'after':r['after']} for r in fields]
bv=a.obj('build/cli-construction/m3-qianfeng-english-producer-20261007-bv/job-01/old-new-payload.json');bz=a.obj('build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-02/old-new-payload.json')
uses=rows(pre+'qian-feng-effective-uses.jsonl');assert len(uses)==14
over={x['use_key']:x for x in bz['changes'] if 'use_key' in x};uchecks=[]
for i,r in enumerate(uses):
 b=bv['added_local_uses']['new'][i];expected=over[b['use_key']]['new'] if b['use_key'] in over else b
 uchecks.append({'use_key':b['use_key'],'source_index':i,'before_original_equal':r['before_original_BV_record']==b,'after_entire_record_equal':r['after_effective_record']==expected,'after_effective_record':expected})
assert all(x['before_original_equal'] and x['after_entire_record_equal'] for x in uchecks)
eff=[x['after_effective_record'] for x in uses]
construction=next(x['after'] for x in fields if x['item_id']=='NOM-000463' and x['field']=='conditional_constructions');der=next(x['after'] for x in fields if x['item_id']=='NOM-000463' and x['field']=='derivatives')
assert json.loads(construction)==eff and json.loads(der)['conditional_uses']==eff
ovs=rows(pre+'inherited-textual-overrides.jsonl');assert len(ovs)==11
oc=[]
for r in ovs:
 s=r['source'];assert a.sha(s['path'])==s['sha256'];change=r['exact_inherited_change'];cid=change.get('change_id')
 if cid and cid.startswith('D'):source=next(x for x in bv['changes'] if x['change_id']==cid)
 elif cid=='C02-MD':source=next(x for x in bz['changes'] if x['change_id']==cid)
 else:
  v=a.obj(s['path']);source=next(x for x in v['changes'] if x['item_id']==r['item_id'] and x['issue']==change['issue']) if change.get('issue') else v
  for token in s.get('json_pointer','').split('/')[1:]:source=source[int(token)] if isinstance(source,list) else source[token]
 oc.append({'item_id':r['item_id'],'source':s,'exact_inherited_change_equal':source==change,'source_change_id':cid})
result={'task_id':a.TASK,'boundary':'same original P successor is locked but not final PERSONS P; expected fields/14 whole uses/11 overlays were actually read; current v8 before values checked. No future bytes signed. No literary choice repeated.','output_lock':a.sha(pre+'output-locks.json'),'output_files':locks,'input_files':checks,'field_checks':fieldchecks,'use_checks':uchecks,'conditional_constructions_whole_14_equal':True,'derivatives_whole_14_equal':True,'textual_override_checks':oc}
a.save('persons-local-successor-read-checks.json',result)
print('30 v8 before',sum(x['v8_before_equal'] for x in fieldchecks),'14 full use equal',len(uchecks),'11 source overrides',sum(x['exact_inherited_change_equal'] for x in oc));print('false before',[{k:r[k] for k in ['item_id','table','row_key','field']} for r in fieldchecks if not r['v8_before_equal']]);print('false override',[x for x in oc if not x['exact_inherited_change_equal']])
