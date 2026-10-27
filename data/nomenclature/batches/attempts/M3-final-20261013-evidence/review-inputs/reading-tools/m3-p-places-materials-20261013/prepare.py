"""Serialize explicitly authored local P choices and exact inherited successors only."""
import json,hashlib,copy
from pathlib import Path
R=Path(__file__).resolve().parents[4];O=Path(__file__).resolve().parent
IDENT='/root/m3_p_places_materials';B=R/'build/native-construction/m3-final-combination-astra-20261013'
def ref(p):return {'path':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'bytes':p.stat().st_size}
def read(p):return json.loads(p.read_text('utf-8'))
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
def jl(p,rs):p.write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rs),'utf-8')
if (O/'output-locks.json').exists():
 for x in read(O/'output-locks.json')['files']:assert ref(R/x['path'])==x
 print('Frozen local output verified; no write.');raise SystemExit
inputs={}
def take(path):
 p=R/path if isinstance(path,str) else path;inputs[p.relative_to(R).as_posix()]=ref(p);return p
h=read(take(B/'handoff-names-places-v8-20261013.json'));folders={};producers={};archives={}
for pkg in ['MEASURES','WANGLIN','MATERIALS']:
 b=next(x for x in h['stable_packages'] if x['batch_id'].endswith('-'+pkg));p=take(b.get('latest_producer_path',b['producer_path']));j=read(p);producers[pkg]=j;folders[pkg]=p.parent/p.name.removesuffix('.producer.json');archives[pkg]=read(take(j['complete_literary_evidence_archive']['candidate_local_path']))
def rows(pkg,file):return [json.loads(s) for s in take(folders[pkg]/file).read_text('utf-8').splitlines()]
def at(obj,pointer):
 for k in pointer.strip('/').split('/'):
  obj=obj[int(k)] if isinstance(obj,list) else obj[k]
 return obj
def setat(obj,pointer,value):
 ks=pointer.strip('/').split('/');z=obj
 for k in ks[:-1]:z=z[int(k)] if isinstance(z,list) else z[k]
 if isinstance(z,list):z[int(ks[-1])]=value
 else:z[ks[-1]]=value
ops=[]
def replace(pkg,file,line,pointer,before,after,basis,embedded=None):
 assert before!=after
 z={'producer_task_id':IDENT,'package':pkg,'carrier':ref(take(folders[pkg]/file)),'record_1_based':line,'pointer':pointer,'before':before,'after':after,'basis':basis,'preserve':'raw/history/source_record and original old assertions unchanged; current effective projection only'}
 if embedded:z['embedded_json_pointer']=embedded;z['application']='Parse stated embedded current content; assert before, set after; retain content_utf8_exact as historical witness and expose amended current_content_utf8 with priority. Do not overwrite the historical source.'
 ops.append(z)
bbp=take('build/cli-construction/m3-two-local-closures-20261007-bb/job-01/precise-delta.json');bb=read(bbp)
wgp=take('build/cli-construction/m3-bounded-closeout-20261007-bg/job-01/precise-delta.json');wg=read(wgp)
mgp=take('build/cli-construction/m3-bounded-closeout-20261007-bg/job-02/precise-delta.json');mg=read(mgp)
mr=rows('MEASURES','actual-use-current.jsonl');wr=rows('WANGLIN','actual-use-current.jsonl');mc=rows('MEASURES','complete-package-condition-carriers.jsonl');wc=rows('WANGLIN','complete-package-condition-carriers.jsonl')
old=mr[16]['current_projection']['payload'];assert old['operation_id']=='R6-986';new=copy.deepcopy(old)
new['actual_english']=bb['json_field_overrides'][0]['new'];new['field_changes'][0]['new']=bb['json_field_overrides'][1]['new'];new['field_changes'][1]['new']=bb['json_field_overrides'][2]['new'];new['A_reason']=bb['json_field_overrides'][3]['new'];new['after_row']['targets'][0]['projection']=new['actual_english'];new['after_row']['targets'][0]['note']=new['field_changes'][1]['new']
replace('MEASURES','actual-use-current.jsonl',17,'/current_projection/payload',old,new,{'kind':'inherit effective old A; no new English','delta':ref(bbp),'A':'data/nomenclature/batches/attempts/M3-measures-20261007-final-986/adjudication.md'})
embedded=[json.loads(s) for s in mc[0]['content_utf8_exact'].splitlines()];assert embedded[16]==old
replace('MEASURES','complete-package-condition-carriers.jsonl',1,'/content_utf8_exact',old,new,{'same_effective_use':'R6-986'},'/16')
oldw=wr[25]['current_projection']['payload']['effective_use_after']['referent'];assert oldw==wg['edits'][0]['old'];neww=wg['edits'][0]['new']
replace('WANGLIN','actual-use-current.jsonl',26,'/current_projection/payload/effective_use_after/referent',oldw,neww,{'kind':'inherit effective old A','delta':ref(wgp),'A':'data/nomenclature/batches/attempts/M3-wanglin-20261007-final-benefactor/adjudication.md'})
wu=[json.loads(s) for s in wc[1]['content_utf8_exact'].splitlines()];wi=next(i for i,x in enumerate(wu) if x.get('effective_use_after',{}).get('anchor')=='SU-001479-P0006');assert wu[wi]['effective_use_after']['referent']==oldw
replace('WANGLIN','complete-package-condition-carriers.jsonl',2,'/content_utf8_exact',oldw,neww,{'same_effective_use':'1479P6'},f'/{wi}/effective_use_after/referent')
choices=[
 {'anchor':'SU-000125-P0030','item':'NOM-000038','slot':0,'english':'half a shichen later','surface':'半个时辰后','reason':'Current installed 半 supplies a half-shichen duration before returning. Preserve retrospective order; no modern conversion or deadline arithmetic.','voice':'旁白时间状语'},
 {'anchor':'SU-001850-P0052','item':'NOM-000090','slot':2,'english':'the fighting was over in less than an incense-span','surface':'不到一炷香的时间，厮杀便结束','reason':'Current installed 到 supplies the reported upper bound. The obstructed witness reports sounds and estimates time; not omniscient timing. Preserve weaker conjectural Chinese emendation limits.','voice':'看不清交战的修士直接回述'},
 {'anchor':'SU-001567-P0029','item':'NOM-000034','slot':4,'english':'still a full ten thousand zhang long and several hundred zhang wide','surface':'仍然还足有万丈之长，数百丈之宽','reason':'Full length and approximate width are distinct axes. Preserve still after shrinking, do not infer diameter, area, cross-section or reduction ratio.','voice':'旁白描述同一支箭'},
 {'anchor':'SU-001859-P0007','item':'NOM-000026','slot':5,'english':'less than a thousand li outside the several-hundred-li battlefield','surface':'距离那厮杀的数百里战场外，不足千里之地','reason':'Several hundred li characterizes battlefield extent; less than a thousand li is outside distance. Do not add these quantities, assign a radius, or invent millions of combatants.','voice':'旁白定位王林再次出现处'},
 {'anchor':'SU-001969-P0003','item':'NOM-000034','slot':8,'english':None,'partial_english':'a hundred-zhang form','surface':'尽百丈一般','reason':'Unchanged 尽 remains unresolved. Only hundred and zhang are known; no roughly, nearly, exactly, merely, several hundred or axis.','voice':'旁白雪花四方形膨胀；量修饰未决'}
]
manifest=take('build/manifests/paragraphs.jsonl');sources={}
ranges={'SU-000125':(26,33),'SU-001567':(27,30),'SU-001850':(48,55),'SU-001859':(1,12),'SU-001969':(3,3)}
for s in manifest.read_text('utf-8').splitlines():
 z=json.loads(s);u=z['source_unit_id'];n=z['ordinal']
 if u in ranges and ranges[u][0]<=n<=ranges[u][1]:sources[z['paragraph_id']]=z
assert len(sources)==33
base=json.loads(mc[2]['content_utf8_exact']);byanchor={}
for c in choices:
 source=sources[c['anchor']];oldslot=base['overrides'][c['slot']];assert oldslot['anchors']==[c['anchor']]
 a=copy.deepcopy(oldslot);a.update({'english':c['english'],'reason':c['reason'],'status':'source-rebound-local-P-proposal' if c['english'] else 'local-source-component-unresolved','source_surface':c['surface'],'source_critical_sha256':source['critical_sha256'],'source_patch_ids':source['patch_ids'],'source_voice':c['voice'],'full_phrase_english':c['english'],'clean_sentence_use':bool(c['english']),'English_scope':'governed measure-bearing span only, not entire paragraph'})
 if c['english'] is None:a.update({'partial_english':c['partial_english'],'known_components':{'numeral_component':'hundred','unit':'zhang','modifier':None,'numeral_precision_unresolved':True}})
 byanchor[c['anchor']]=a
 for line in [22,1094]:
  oldslot2=mr[line-1]['current_projection']['payload']['overrides'][c['slot']];assert oldslot2==oldslot
  replace('MEASURES','actual-use-current.jsonl',line,f'/current_projection/payload/overrides/{c["slot"]}',oldslot,a,{'kind':'new P source rebinding' if c['english'] else 'inherit unresolved A restriction','anchor':c['anchor']})
 replace('MEASURES','complete-package-condition-carriers.jsonl',3,'/content_utf8_exact',oldslot,a,{'anchor':c['anchor']},f'/overrides/{c["slot"]}')
 wb=json.loads(wc[0]['content_utf8_exact']);assert wb['overrides'][c['slot']]==oldslot
 replace('WANGLIN','complete-package-condition-carriers.jsonl',1,'/content_utf8_exact',oldslot,a,{'anchor':c['anchor'],'qualification':'This is a mislabeled extra MEASURES base map, not Wang Lin body representation. Apply only if retained as a CURRENT measure interface, otherwise identify entire carrier as historical-only.'},f'/overrides/{c["slot"]}')
for line,anchor in [(84,'SU-001567-P0029'),(700,'SU-001859-P0007'),(948,'SU-001969-P0003')]:
 oldp=mr[line-1]['current_projection']['payload'];assert oldp['paragraph_id']==anchor;a=byanchor[anchor];newp=copy.deepcopy(oldp);newp.update({'projection':a['english'],'note':a['reason'],'surface':[a['source_surface']],'judgment':a['status'],'source_critical_sha256':a['source_critical_sha256'],'source_patch_ids':a['source_patch_ids'],'full_phrase_english':a['full_phrase_english'],'clean_sentence_use':a['clean_sentence_use'],'source_voice':a['source_voice']})
 if anchor=='SU-001969-P0003':newp.update({'partial_english':a['partial_english'],'known_components':a['known_components']})
 replace('MEASURES','actual-use-current.jsonl',line,'/current_projection/payload',oldp,newp,{'anchor':anchor,'scope':'exact current local measure projection'})
 cr=[json.loads(s) for s in mc[6]['content_utf8_exact'].splitlines()];ci=next(i for i,x in enumerate(cr) if x==oldp)
 replace('MEASURES','complete-package-condition-carriers.jsonl',7,'/content_utf8_exact',oldp,newp,{'anchor':anchor},f'/{ci}')
jl(O/'exact-current-delta.jsonl',ops);jl(O/'source-rebinding.jsonl',[{'producer_task_id':IDENT,'decision':c,'current_slot_after':byanchor[c['anchor']],'current_source':sources[c['anchor']]} for c in choices]);jl(O/'read-source-paragraphs.jsonl',sources.values())
write(O/'current-representation-requirements.json',{'producer_task_id':IDENT,'MEASURES':{'apply_BB_complete_delta':ref(bbp),'retain_original_old_assertions':True,'current_source_rebindings':'source-rebinding.jsonl; current overrides replace corresponding old unresolved slot; do not erase old frozen files','complete_current_prose':'BB two exact AQ prose-line overrides have priority. Complete producer/usage current prose about the four patched sources must reference the present four local P English choices, not say future installation or still unresolved; 1969 remains unresolved.'},'WANGLIN':{'apply_BG_both_edits':ref(wgp),'mislabeled_extra_condition':'AA MEASURES base map remains an extra cross-package carrier, never the Wang Lin representation. Its historical identity must be explicit.'},'MATERIALS':{'apply_BG_unique_edit':ref(mgp),'scope':'AX37 complete relations, last BG R3-09 replacement, R3-10 and limits unchanged. Actual-current content must include full effective relation payload or a direct exact effective interpretation attachment; archive-only intermediate AX cannot serve as final actual-English projection.'},'not_final_P':True})
missing=[]
for pkg,stem,job in [('MEASURES','m3-two-local-closures-20261007-bb','01'),('MEASURES','m3-ready-independent-counters-20261007-bf','01'),('MATERIALS','m3-bounded-closeout-20261007-bg','02'),('MATERIALS','m3-final-clause-counters-20261007-bi','02')]:
 hp=take(f'build/cli-construction/{stem}/job-{job}/handoff-locks.json');hj=read(hp);lst=[ref(hp)]+hj['outputs'];have={x['sha256'] for x in archives[pkg]['files']}
 for x in lst:
  candidate=R/x['path']
  if not candidate.exists():candidate=hp.parent/x['path']
  p=take(candidate);r=ref(p);assert r['sha256']==x['sha256'];r.update({'package':pkg,'missing_by_exact_hash':r['sha256'] not in have});missing.append(r)
write(O/'archive-missing.json',{'producer_task_id':IDENT,'files':missing,'boundary':'Specific final successors only. Original formal/source-version input hashes retain historical limits; do not rewrite them or demand re-review of unchanged literature.'})
for path in ['AGENTS.md','data/governance/schema.md','data/nomenclature/batches/attempts/M3-measures-20261007-final-986/adjudication.md','data/nomenclature/batches/attempts/M3-measures-20261007-local-rework/adjudication.md','data/nomenclature/batches/attempts/M3-measures-20261007-complete/adjudication.md','data/nomenclature/batches/attempts/M3-measures-20261007-chinese-local/adjudication.md','data/nomenclature/batches/attempts/M3-materials-20261007-final-will/adjudication.md','data/nomenclature/batches/attempts/M3-materials-20261007-local-rework/adjudication.md','data/nomenclature/batches/attempts/M3-wanglin-20261007-final-benefactor/adjudication.md','build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-02/producer.md','build/cli-construction/m3-resume-review-rework-20261007-ax/job-03/counter-review.md','build/cli-construction/m3-bounded-closeout-20261007-bg/job-01/producer.md','build/cli-construction/m3-final-clause-counters-20261007-bi/job-01/counter-review.md','build/cli-construction/m3-final-delivery-two-scopes-sol-20261013/job-01/segment-02/REPORT.md','build/cli-construction/m3-final-delivery-two-scopes-sol-20261013/job-01/segment-02/evidence.json','build/cli-construction/m3-final-delivery-two-scopes-sol-20261013/job-01/segment-02-evidence-label-erratum.md']:take(path)
take(Path(__file__));take(O/'producer.md')
write(O/'input-locks.json',{'producer_task_id':IDENT,'files':sorted(inputs.values(),key=lambda x:x['path']),'read_boundary':'Full exact reading described in producer.md; file hashing is not literary rereading.'})
write(O/'checks.json',{'producer_task_id':IDENT,'current_carrier_operations':len(ops),'new_English_source_rebindings':4,'retained_unresolved_source_slots':1,'current_source_paragraphs_read':33,'specific_old_successors':['BB/BF/final-986','BG/BI/final-benefactor','BG/BI/final-will'],'missing_files':sum(r['missing_by_exact_hash'] for r in missing),'not_final_package_signature':True,'no_formal_or_old_file_writes':True})
write(O/'output-locks.json',{'producer_task_id':IDENT,'status':'frozen exact local P delta, source rebinding proposals and missing-chain handoff; not final package P or acceptance','files':[ref(p) for p in sorted(O.iterdir()) if p.is_file() and p.name!='output-locks.json']})
print(json.dumps({'output':ref(O/'output-locks.json'),'inputs':ref(O/'input-locks.json'),'checks':read(O/'checks.json')},ensure_ascii=False))
