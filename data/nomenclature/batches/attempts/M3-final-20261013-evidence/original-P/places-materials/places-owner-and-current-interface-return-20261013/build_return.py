from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[4];D=Path(__file__).resolve().parent;ID='/root/m3_p_places_materials'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def ref(p):return {'path':p.relative_to(R).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def jl(p,x):p.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in x),encoding='utf-8')
if (D/'output-locks.json').exists():
 for x in json.loads((D/'output-locks.json').read_text('utf-8'))['files']:assert ref(R/x['path'])==x
 raise SystemExit('Frozen files verified; refusing overwrite.')
p=R/'build/native-construction/m3-final-combination-astra-20261013/standard-packages-names-places-v8/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-20261013.producer.json'
assert sha(p)=='3867451685A1104CBCA193A766DE54362C9F82EC002F067E96FB6A1D9B54401E'
o=json.loads(p.read_text('utf-8'));f=p.parent/p.name.removesuffix('.producer.json');plan=json.loads((D/'owner-decisions.json').read_text('utf-8'))
selected={int(k):v for k,v in plan['adopt_exact_existing_P_owner_English'].items()}; controls=set(plan['retained_index_only_differences']);bull=set(plan['already_returned_distinct_new_P_Bull_interface'])
inputs={};ops=[];kept=[];scope=[]
def add(q):inputs[q.relative_to(R).as_posix()]=ref(q)
for q in [p,D/'producer.md',D/'owner-decisions.json',Path(__file__)]:add(q)
for n,x in enumerate(o['item_records']):
 y=x['exact_current_projection']; row=y['promotion']['owner_rows'][0]; key='en_canonical' if 'en_canonical' in row else 'en_preferred'; current=row[key]; head=y['selection']['english_main'];num=int(x['item_id'][4:])
 if current==head:continue
 assert num in selected or num in controls or num in bull,(num,current,head)
 loc=y['selection']['selection_locator'];src,ln=loc.rsplit(':',1);q=R/src;add(q);ls=q.read_text('utf-8').splitlines();line=ls[int(ln)-1]
 if line.startswith('### '):
  stop=next((j for j in range(int(ln),len(ls)) if ls[j].startswith('### ')),len(ls));line='\n'.join(ls[int(ln)-1:stop])
 basis={'source':ref(q),'line_1_based':int(ln),'full_original_P_line_or_section':line,'effective_chain':x['effective_inherited_literary_chain'],'current_selection':y['selection'],'limits':'Full effective uses and later explicit successors take priority; index wording is not unrestricted sentence emission.'}
 pointer=f'/item_records/{n}/exact_current_projection/promotion/owner_rows/0/{key}'
 if num in selected:
  assert selected[num]==head,(num,selected[num],head)
  ops.append({'producer_task_id':ID,'item_id':x['item_id'],'candidate':ref(p),'json_pointer':pointer,'before':current,'after':selected[num],'table':'termbase/entities.tsv' if key=='en_canonical' else 'termbase/terms.tsv','row_key':{'entity_id' if key=='en_canonical' else 'term_id':y['promotion']['owner_id']},'field':key,'decision':'Explicit inheritance of effective old P/C/A; not a new name choice','basis':basis})
  disposition='adopt-exact-effective-P-owner-English'
 elif num in bull: disposition='separate-frozen-new-P-Celestial-Bull-return'
 else:
  disposition='retain-bounded-index-difference';kept.append({'item_id':x['item_id'],'owner_English_retained':current,'actual_selected_head':head,'pointer':pointer,'basis':basis,'condition':'Index articles/case/hyphens/normal head order do not replace the full P actual-use constructions or merge owners.'})
 scope.append({'item_id':x['item_id'],'before_owner':current,'selected_head':head,'disposition':disposition})
assert len(ops)==77 and len(kept)==40 and len(scope)==119
jl(D/'exact-owner-delta.jsonl',ops);jl(D/'retained-controls.jsonl',kept);jl(D/'scope-dispositions.jsonl',scope)
cf=f/'conditional-forms-and-local-limits.jsonl';add(cf);rows=[json.loads(l) for l in cf.read_text('utf-8').splitlines()];interfaces=[]
heads={'NOM-000175':'sea of blood','NOM-001327':'Flamevein Peak','NOM-003296':'the state of Wu','NOM-003297':'the state of Sun'}
limits={
 'NOM-003296':'The representative retrieval head is the state of Wu; use Wu only under the existing local short-form condition. Do not join alternatives into a main name or infer Kingdom/Empire from emperor alone.',
 'NOM-003297':'The representative retrieval head is the state of Sun; use Sun only under the existing local short-form condition, never Wu, sun, Grandson or Gongsun. Do not join alternatives into a main name or infer Kingdom/Empire from emperor alone.'
}
for i,z in enumerate(rows,1):
 if z['item_id'] not in heads:continue
 for key,val in [('english_main_lexeme',heads[z['item_id']])]+([('local_limit',limits[z['item_id']])] if z['item_id'] in limits else []):
  interfaces.append({'producer_task_id':ID,'item_id':z['item_id'],'candidate_asset':ref(cf),'line_1_based':i,'json_pointer':'/'+key,'before':z[key],'after':val,'reason':'Exact current carrier of the already frozen four-head P decision; retain every conditional form and historical raw expression.'})
cp=f/'complete-package-condition-carriers.jsonl';add(cp);rs=[json.loads(l) for l in cp.read_text('utf-8').splitlines()]
edits=[(4,473,'树接口`the Shanhai Tree`。E-LC同一专根2音节、Province/Sea清楚','树接口承已裁`the Mountain-and-Sea Tree`。Province/Sea保Shanhai拼音专根；树名另接既裁意象根，不反改省海名称'),(5,11,'山海树、山海阵依附海域之名：Shanhai Tree / Shanhai Formation，树的魂死而巨干仍支撑海底，不把死亡译成空间消失。','山海树、山海阵与海域的相关所指仍分开：树名承已裁Mountain-and-Sea Tree，Shanhai Formation只保阵包接口而不在此改词；树的魂死而巨干仍支撑海底，不把死亡译成空间消失。')]
for rowno,ln,old,new in edits:
 z=rs[rowno-1];text=z.get('current_content_utf8',z.get('content_utf8_exact',''));lines=text.splitlines();before=lines[ln-1];assert before.count(old)==1
 after=before.replace(old,new)
 if rowno==5:
  a='可用the tree / its spirit等回指，保部分、封印、可能不影响海面的条件。'
  b="可用the tree回指本体；仅实际同指可取树灵资源时用the Tree Essence / the essence，已死之魂仍the tree's soul，不与资源合物；保部分、封印、可能不影响海面的条件。"
  assert after.count(a)==1;after=after.replace(a,b)
 interfaces.append({'producer_task_id':ID,'item_id':'NOM-001399','interface_item_ids':['NOM-001523','NOM-001524','NOM-001525'],'candidate_asset':ref(cp),'aggregate_line_1_based':rowno,'current_content_line_1_based':ln,'historical_source':z['source'],'before_current_full_line':before,'after_current_full_line':after,'application':'Materialize in current_content_utf8 only; preserve historical content/source/before. No Province/Sea or formation root renaming.','reason':'Same P explicitly binds this local current prose to the adopted CL/CT/other-local-final tree/body/dead-soul/resource distinction; not a claim that CL original operations targeted this AY/BS line.'})
assert len(interfaces)==8;jl(D/'exact-current-interface-delta.jsonl',interfaces)
for rel in [
 'data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md',
 'data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/input-locks.json',
 'build/cli-construction/m3-six-ready-counters-20261007-cc/job-06/counter-review.md',
 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-02/producer.md',
 'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-01/use-review.md',
 'build/cli-construction/m3-other-local-rework-20261007-cl/job-01/producer.md',
 'build/cli-construction/m3-other-local-rework-20261007-cl/job-01/precise-delta.json',
 'build/cli-construction/m3-other-allusions-chinese-counters-20261007-ct/job-01/counter-review.md',
 'data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md',
 'build/native-construction/m3-p-places-materials-20261013/producer-preparation.md',
 'build/native-construction/m3-p-places-materials-20261013/supplement-rendering-fields-20261013/output-locks.json',
 'build/native-construction/m3-p-places-materials-20261013/local-bull-and-1518-rebinding-20261013/output-locks.json',
 'build/native-construction/m3-p-places-materials-20261013/current-consumption-priority-return-20261013/output-locks.json'
]:add(R/rel)
write(D/'input-locks.json',{'producer_task_id':ID,'files':list(inputs.values()),'boundary':'Actual reading and inherited limits in producer.md; hashes alone do not confer literary reading or acceptance.'})
write(D/'checks.json',{'owner_changes':len(ops),'retained_index_differences':len(kept),'already_frozen_Bull':len(bull),'total_navigation_differences':len(scope),'conditional_head_field_operations':6,'tree_current_full_line_operations':2,'formal_write':False,'future_final_signature':False})
write(D/'output-locks.json',{'producer_task_id':ID,'files':[ref(q) for q in sorted(D.iterdir()) if q.is_file() and q.name!='output-locks.json']})
print(json.dumps({'input':ref(D/'input-locks.json'),'output':ref(D/'output-locks.json'),'checks':json.loads((D/'checks.json').read_text('utf-8'))},ensure_ascii=False))
