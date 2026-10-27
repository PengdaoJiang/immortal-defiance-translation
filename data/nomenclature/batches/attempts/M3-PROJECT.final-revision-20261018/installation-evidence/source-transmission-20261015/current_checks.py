"""Exact-version delta checks only; no project guard or literary decisions."""
import resume as r
from pathlib import Path
import json, collections
a=r.a
def ptr(v,p):
 for s in p.split('/')[1:]:v=v[int(s)] if isinstance(v,list) else v[s.replace('~1','/').replace('~0','~')]
 return v
def att(n,name):
 return next(z['candidate_local_path'] for z in a.obj(r.current(n))['attachments'] if Path(z['candidate_local_path']).name==name)
def load(p):return r.v.load(p)
def field(op,p):
 if 'json_pointer' in op and op['json_pointer'].startswith('/item_records/'):
  return ptr(p,op['json_pointer'])
 if 'pointer' in op and op['pointer'].startswith('/item_records/'):
  return ptr(p,op['pointer'])
 item=next(z for z in p['item_records'] if z['item_id']==op['item_id'])
 proj=item['exact_current_projection']; table=Path(op['table']).name
 key={'rendering-candidates.tsv':'rendering_candidates','english-main-selections.tsv':'selection','name-analysis.tsv':'name_analysis','terms.tsv':'promotion','entities.tsv':'promotion','english-precedents.tsv':'english_precedents'}[table]
 rows=[z for _,z in a.walk(proj[key]) if isinstance(z,dict) and all(z.get(k)==v for k,v in op['row_key'].items()) and op['field'] in z]
 vals=[z[op['field']] for z in rows];assert vals,(op['table'],op['row_key'],op['field'])
 assert all(v==vals[0] for v in vals)
 return vals[0]
def check_fields(n,name):
 p=a.obj(r.current(n));rows=load(att(n,name));out=[]
 for i,z in enumerate(rows,1):
  try:
   val=field(z,p);expected=z['after'];sup=None
   if n=='FORMATIONS' and z.get('item_id')=='NOM-001515':
    priority=load(att(n,'current-original-P-priority.json'))['NOM-001515'];expected=priority['full_current_P']['constructions']['NOM-001515']['main'];sup=priority['original_P_source']
   out.append({'line':i,'item_id':z.get('item_id'),'equal':val==expected,'historical_after':z['after'],'explicit_later_P':sup,'expected_after':expected,'actual':val})
  except Exception as e:out.append({'line':i,'equal':False,'error':str(e)})
 return out
def streams():
 out=[]
 for n in r.SCOPES:
  if not r.current(n).exists():continue
  p=a.obj(r.current(n));old=a.producer(n);olds={Path(z['candidate_local_path']).name:z for z in old['attachments']};ds=[]
  for z in p['attachments']:
   nm=Path(z['candidate_local_path']).name
   if nm not in ['actual-use-current.jsonl','additional-current-use-projections.jsonl','conditional-forms-and-local-limits.jsonl','complete-package-condition-carriers.jsonl','exact-current-form-constructions.jsonl']:continue
   oz=olds.get(nm)
   if not oz or z['sha256']==oz['sha256']:continue
   before=load(oz['candidate_local_path']);after=load(z['candidate_local_path'])
   # Compare shared physical rows; all appended rows remain explicit.
   d=[{'line_1_based':i+1,'diffs':r.diffs(x,y)} for i,(x,y) in enumerate(zip(before,after)) if x!=y]
   if len(after)>len(before):d.append({'appended_from_line':len(before)+1,'records':after[len(before):]})
   if len(after)<len(before):d.append({'removed_from_line':len(after)+1,'records':before[len(after):]})
   ds.append({'name':nm,'old_path':oz['candidate_local_path'],'current_path':z['candidate_local_path'],'old_count':len(before),'current_count':len(after),'changed_rows':len([x for x in d if 'line_1_based' in x]),'differences':d})
   print(n,nm,len(before),'->',len(after),'changed',len([x for x in d if 'line_1_based' in x]))
  a.save('stream-deltas/'+n+'.json',ds);out.append({'scope':n,'delta_file':'stream-deltas/'+n+'.json','changed_attachments':len(ds)})
 a.save('stream-delta-index.json',{'task_id':a.TASK,'packages':out})
def run():
 out={'task_id':a.TASK,'boundary':'source-to-exact-current checks; no fresh literary adjudication, C/A or future installation'}
 for n,name in [('FORMATIONS','formations-owner-field-deltas.jsonl'),('PLACES','places-final-exact-owner-delta.jsonl'),('TITLES','titles-exact-current-field-deltas.jsonl'),('TITLES','titles-bull-exact-field-deltas.jsonl')]:
  ck=check_fields(n,name);out[n+'_'+name]=ck;print(n,name,len(ck),'mismatch',sum(not x['equal'] for x in ck))
 # The predecessor read and checked the complete 30/14/11 original-P package.
 old=a.obj(r.OLD/'persons-local-successor-read-checks.json');p=a.obj(r.current('PERSONS'))
 ck=[]
 for z in old['field_checks']:
  val=field(z,p);ck.append({'item_id':z['item_id'],'table':z['table'],'row_key':z['row_key'],'field':z['field'],'equal':val==z['after'],'expected_after':z['after'],'actual':val})
 out['PERSONS_30_fields']=ck;print('PERSONS fields',len(ck),'mismatch',sum(not x['equal'] for x in ck))
 uses=load(att('PERSONS','persons-local-complete-current-use-wrappers.jsonl'));vals=[x for _,x in a.walk(uses)]
 out['PERSONS_14_complete_use']=[{'use_key':z['use_key'],'equal':z['after_effective_record'] in vals} for z in old['use_checks']]
 print('PERSONS use',len(out['PERSONS_14_complete_use']),'mismatch',sum(not z['equal'] for z in out['PERSONS_14_complete_use']))
 # Precise MEASURES operations inherited from v14; nested current prose uses current_content_utf8.
 ck=[]
 for z in a.obj(r.OLD/'v14-0078-measures-checks.json')['checks']:
  nm=Path(z['carrier']).name;rows=load(att('MEASURES',nm));row=rows[z['record_1_based']-1]
  if z['embedded_json_pointer']:
   text=row['current_content_utf8']
   try:val=json.loads(text)
   except json.JSONDecodeError:val=[json.loads(t) for t in text.splitlines() if t.strip()]
   val=ptr(val,z['embedded_json_pointer'])
  else:val=ptr(row,z['pointer'])
  ck.append({'name':nm,'line':z['record_1_based'],'pointer':z['pointer'],'embedded_pointer':z['embedded_json_pointer'],'equal':val==z['expected_after']})
 out['MEASURES_v14_23']=ck;print('MEASURES v14',len(ck),'mismatch',sum(not x['equal'] for x in ck))
 rows=load(att('MEASURES','actual-use-current.jsonl'));ops=load(att('MEASURES','1931-current-return-exact-current-delta.jsonl'))
 ck=[]
 for z in ops:
  row=load(att('MEASURES',Path(z['carrier']['path']).name))[z['record_1_based']-1]
  if z.get('embedded_json_pointer'):
   text=ptr(row,z['pointer'])
   try:val=json.loads(text)
   except json.JSONDecodeError:val=[json.loads(t) for t in text.splitlines() if t.strip()]
   val=ptr(val,z['embedded_json_pointer'])
  else:val=ptr(row,z['pointer'])
  ck.append({'line':z['record_1_based'],'pointer':z['pointer'],'embedded_pointer':z.get('embedded_json_pointer'),'after':z['after'],'equal':val==z['after']})
 out['MEASURES_1931']=ck;print('MEASURES1931',len(ck),'mismatch',sum(not x['equal'] for x in ck))
 binds=load(att('MEASURES','1931-current-return-inherited-explicit-current-bindings.jsonl'));ck=[]
 for z in binds:
  src=z['authoritative_source'];sp=src.get('path') if isinstance(src,dict) else src
  val=ptr(load(sp),z['authoritative_pointer'])
  cp=rows[z['current_line_1_based']-1]
  ck.append({'line':z['current_line_1_based'],'source':src,'source_equal':val==z['full_effective_override'],'current_binding_present':z in [v for _,v in a.walk(cp)]})
 out['MEASURES_26_AA_bindings']=ck;print('MEASURES AA',len(ck),'source mismatch',sum(not x['source_equal'] for x in ck),'binding not directly in row',sum(not x['current_binding_present'] for x in ck))
 # Explicit Nie consumption is required in both attachment and actual payload.
 p=a.obj(r.current('PLACES'));bs=load(att('PLACES','places-nie-current-bindings.jsonl'));rows=load(att('PLACES','actual-use-current.jsonl'));ck=[]
 for z in bs:
  src=z.get('source',z.get('source_file'));sp=src.get('path') if isinstance(src,dict) else src
  raw=ptr(load(sp),z['source_pointer'])
  row=rows[z['current_candidate_line_1_based']-1]; vals=[v for _,v in a.walk(row)]
  # Original CR record has the complete new consumption; P wrapper adds boundary explanation.
  eff=z['effective_binding'];crmatches={k:eff.get(k)==v for k,v in raw.items() if k in eff}
  ck.append({'line':z['current_candidate_line_1_based'],'source':src,'whole_CR_record_equal':raw==eff,'shared_CR_fields_equal':all(crmatches.values()),'source_fields':crmatches,'binding_in_current_payload':z in vals,'effective_binding_in_current_payload':eff in vals})
 out['PLACES_175_Nie']=ck;print('PLACES Nie',len(ck),'source mismatch',sum(not x['shared_CR_fields_equal'] for x in ck),'binding absent',sum(not x['binding_in_current_payload'] and not x['effective_binding_in_current_payload'] for x in ck))
 rules=load(att('FORMATIONS','formation-local-current-rules.jsonl'));ck=[]
 for z in rules:
  raw=a.resolve({'path':z['source']['path'],'sha256':z['source']['sha256'],'line_1_based':z['source_line_1_based']})
  ck.append({'source':z['source'],'line':z['source_line_1_based'],'whole_rule_equal':raw==z['effective_rule'],'decision_id':z['effective_rule']['decision_id']})
 out['FORMATIONS_15_complete_BC_rules']=ck;print('FORMATIONS BC15',len(ck),'mismatch',sum(not x['whole_rule_equal'] for x in ck))
 a.save('current-transmission-checks.json',out)
if __name__=='__main__':
 if len(__import__('sys').argv)>1 and __import__('sys').argv[1]=='streams':streams()
 else:run()
