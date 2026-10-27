"""Serialize the producer's explicit local choices, never infer English choices."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[4];O=Path(__file__).resolve().parent;I='/root/m3_p_places_materials'
def ref(p):return {'path':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'bytes':p.stat().st_size}
def read(p):return json.loads(p.read_text('utf-8'))
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
def jl(p,x):p.write_text(''.join(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n' for v in x),'utf-8')
if (O/'output-locks.json').exists():
 for x in read(O/'output-locks.json')['files']:assert ref(R/x['path'])==x
 print('Frozen verified; no write.');raise SystemExit
inputs={}
def take(p):
 p=R/p if isinstance(p,str) else p;inputs[p.relative_to(R).as_posix()]=ref(p);return p
B=R/'build/native-construction/m3-final-combination-astra-20261013';h=read(take(B/'handoff-names-places-v8-20261013.json'));pk={};ops=[]
choice={'NOM-001313':('Heavenly Ox Province','Celestial Bull Province'),'NOM-001514':('the Seven Caverns of the Heavenly Ox','the Seven Caverns of the Celestial Bull'),'NOM-001515':("Great Formation of the Heavenly Bull's Seven Acupoints","Great Formation of the Celestial Bull's Seven Acupoints")}
def add(p,ptr,before,after,item,line=None):
 assert before!=after
 x={'producer_task_id':I,'item_id':item,'carrier':ref(take(p)),'pointer':ptr,'before':before,'after':after,'disposition':'new local P shared-beast-root choice; pending final independent C/A','preserve':'Chinese, NAME, source_record, raw selected expression, old P/C/A and nonselected REND unchanged'}
 if line:x['record_1_based']=line
 ops.append(x)
for pkg in ['PLACES','FORMATIONS']:
 b=next(x for x in h['stable_packages'] if x['batch_id'].endswith('-'+pkg));p=take(b['producer_path']);obj=read(p);d=p.parent/p.name.removesuffix('.producer.json');pk[pkg]=(p,obj,d)
 for n,x in enumerate(obj['item_records']):
  if x['item_id'] not in choice:continue
  item=x['item_id'];old,new=choice[item];q=x['exact_current_projection'];assert q['selection']['english_main']==old
  pre=f'/item_records/{n}/exact_current_projection'
  add(p,pre+'/selection/english_main',old,new,item)
  ri=next(i for i,r in enumerate(q['rendering_candidates']) if r['rendering_id']==x['selected_rendering_id']);assert q['rendering_candidates'][ri]['english_form']==old
  add(p,pre+f'/rendering_candidates/{ri}/english_form',old,new,item)
  add(p,pre+'/promotion/owner_rows/0/en_preferred',q['promotion']['owner_rows'][0]['en_preferred'],new,item)
 f=take(d/'actual-use-current.jsonl')
 for n,s in enumerate(f.read_text('utf-8').splitlines(),1):
  z=json.loads(s);c=z['current_projection']
  if pkg=='FORMATIONS' and n in [3008,3009,3155]:
   old,new=choice['NOM-001515'];assert c['selected_english_main']==old
   add(f,'/current_projection/selected_english_main',old,new,'NOM-001515',n)
   for j,t in enumerate(c['associated_english_mains']):
    if t==old:add(f,f'/current_projection/associated_english_mains/{j}',old,new,'NOM-001515',n)
   olduse=c['payload']['english'];newuse=new if n!=3155 else 'the Celestial Bull acupoint formation'
   assert olduse==(old if n!=3155 else 'the Heavenly Bull acupoint formation')
   add(f,'/current_projection/payload/english',olduse,newuse,'NOM-001515',n)
 for a in obj['attachments']:take(a['candidate_local_path'])
jl(O/'exact-current-field-delta.jsonl',ops)
constructions={
 'NOM-001313':{'main':'Celestial Bull Province','local_short':'Celestial Bull','ordinary_anaphor':'the province','located_mountain':'Sky Mountain in Celestial Bull Province','limit':'Only original province-qualified mountain context; political/geographic shorthand remains province, never a beast battle; origin legend and observation retain their original epistemic limits.'},
 'NOM-001514':{'main':'the Seven Caverns of the Celestial Bull','member':'a/the Celestial Bull Cavern','third':'the third Celestial Bull Cavern','ordinary_anaphor':'the cavern','explanation_1845P61':"seven vital points in the bull's body",'limit':'Other ordinals follow exact member; 天牛三穴 is third, not three; 72 subsidiary cavities not seven members or 72 provinces; body explanation only at its source.'},
 'NOM-001515':{'main':"Great Formation of the Celestial Bull's Seven Acupoints",'FORM-000056':'the Celestial Bull acupoint formation','天牛阵法':'the Celestial Bull formation','functional_third':"the Celestial Bull's third acupoint / the third acupoint",'limit':'Actual whole formation, local component and body-functional point are distinct; do not rename physical Caverns Acupoints or every ordinary 地穴 an acupoint.'}}
write(O/'current-constructions.json',{'producer_task_id':I,'disposition':'new local P pending final C/A','strategy':'semantic-calque','constructions':constructions,'priority':'These constructions override only the same Celestial Bull referent in current AY/BS/AF carriers, item actual uses, conditional forms and current condition prose; add explicit current layer, preserve content_utf8_exact and source history. No unrestricted search-replace.','supersedes_exact_local_point':'formation-owner-return-20261013 NOM-001515 restores old Heavenly Bull correctly; this later local P changes that same current owner to Celestial Bull.','outside_scope_dependencies':[{'package':'TITLES','item':'NOM-001360','current':'attendant of the Heavenly Bull','request':'actual title P confirm common beast root; no mutation authorized here'},{'package':'TITLES','item':'NOM-003127','current':'Heavenly Bull emissary','request':'actual title P confirm common beast root; no mutation authorized here'}]})
mp=take('build/manifests/paragraphs.jsonl');sources=[];ranges={'SU-001518':(7,13),'SU-001787':(7,14),'SU-001845':(58,63),'SU-001847':(40,47)}
for s in mp.read_text('utf-8').splitlines():
 x=json.loads(s)
 if x['source_unit_id'] in ranges and ranges[x['source_unit_id']][0]<=x['ordinal']<=ranges[x['source_unit_id']][1]:sources.append(x)
assert len(sources)==29
source=next(x for x in sources if x['paragraph_id']=='SU-001518-P0010');assert source['critical_sha256']=='442155676EE0A5C640C2AB8E4E851DC8A83C2ED08BF86E7D7D41D8DACF7CD0DD'
assert source['patch_ids']==['PATCH-M3-1518P10-BOUNDARY-0001']
surface='他们只有一个名字，那就是界内之修！';start=source['zh_critical'].index(surface)
jl(O/'source-rebinding.jsonl',[{'producer_task_id':I,'scope':'PLACES local camp-naming actual use, not new object','anchor':source['paragraph_id'],'current_source':source,'before':{'english_conditional':'they bore one name alone: cultivators of the Inner Realm!','old_critical_sha256':'CBE16FF577A4F2F60A570282EC5BCCD725579285639C033ECE73247BC39B803F','current_B571_consumable_proposal':False,'condition':'independent Chinese patch installation then exact English rebinding'},'after':{'english':'they bore one name alone: cultivators of the Inner Realm!','source_surface':surface,'span_zero_based':[start,start+len(surface)],'critical_sha256':source['critical_sha256'],'status':'new actual-source-bound P proposal; final independent C/A pending','voice':'旁白此刻对召河及罗天援军的共同称名，非集体发声','condition':'At this moment and the two preceding not-Zhaohe/not-Luotian clauses remain outside this governed span; no permanent organization or all-population claim.'},'priority':'Expose as current actual-use binding and current condition addendum. Old CR operation5 / B571 false flags / AY historical waiting statements remain immutable historical source; never edit them to simulate prior approval.'}])
jl(O/'read-current-source-paragraphs.jsonl',sources)
for s in ['build/cli-construction/m3-final-natural-producers-20261007-bp/job-02/literary.md','build/cli-construction/m3-final-natural-producers-20261007-bp/job-02/usage.md','build/cli-construction/m3-ready-counters-species-local-20261007-by/job-01/counter-review.md','build/cli-construction/m3-ready-counters-species-local-20261007-by/job-01/item-review.md','data/nomenclature/batches/attempts/M3-other-20261007-complete/adjudication.md','build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-02/producer.md','build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-02/precise-delta.json','build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-02/handoff-locks.json','build/cli-construction/m3-four-ready-downstream-counters-20261007-cv/job-03/counter-review.md','build/cli-construction/m3-four-ready-downstream-counters-20261007-cv/job-03/handoff-locks.json','data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md','data/nomenclature/batches/attempts/M3-1518-camp-20261011-chinese-final/adjudication.md','build/cli-construction/m3-1518-camp-source-20261007-db/job-01/producer.md','build/cli-construction/m3-resumed-four-counters-20261011-dd/job-03/counter-review.md','build/native-construction/m3-p-places-materials-20261013/formation-owner-return-20261013/output-locks.json','build/native-construction/m3-p-places-materials-20261013/strategy-supplement-20261013/output-locks.json']:take(s)
write(O/'input-locks.json',{'producer_task_id':I,'files':list(inputs.values()),'reading_boundary':'producer.md distinguishes exact local literary reading from hash-only carrier bindings.'})
write(O/'output-locks.json',{'producer_task_id':I,'status':'frozen local new P choices and actual source rebinding; no final P/acceptance','files':[ref(p) for p in sorted(O.iterdir()) if p.is_file() and p.name!='output-locks.json']})
print(json.dumps({'output':ref(O/'output-locks.json'),'input':ref(O/'input-locks.json'),'field_ops':len(ops),'source_paragraphs_read':len(sources)},ensure_ascii=False))
