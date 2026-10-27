from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[4];D=Path(__file__).resolve().parent
B=R/'build/native-construction/m3-final-combination-astra-20261013/standard-packages-places-local-v14/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.final-20261013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def ref(p):return {'path':p.relative_to(R).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}
def dump(n,x): (D/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def rows(n,x):(D/n).write_text(''.join(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n' for v in x),encoding='utf-8')
if (D/'output-locks.json').exists():raise SystemExit('frozen; no rewrite')
p=B/'actual-use-current.jsonl';c=B/'complete-package-condition-carriers.jsonl';a=[json.loads(s) for s in p.read_text(encoding='utf-8').splitlines()];cs=[json.loads(s) for s in c.read_text(encoding='utf-8').splitlines()];embedded=[json.loads(s) for s in cs[6]['current_content_utf8'].splitlines()]
ops=[]
for line,anchor,old,new in [(910,'SU-001931-P0009','a thousand li away','ten thousand li away'),(911,'SU-001931-P0010','a thousand-li journey','a ten-thousand-li journey')]:
 r=a[line-1];v=r['current_projection']['payload'];assert v['paragraph_id']==anchor and v['projection']==old and v['target']=='NOM-000026'
 ops.append({'producer_task_id':'/root/m3_p_places_materials','package':'MEASURES','disposition':'new-local-P-numeral-correction-pending-final-C/A','carrier':ref(p),'record_1_based':line,'source_key_sha256':r['association']['source_key_sha256'],'pointer':'/current_projection/payload/projection','before':old,'after':new,'anchor':anchor,'preserve':'all other payload fields, source surface, voice, conditions and historical source bytes'})
 matches=[i for i,x in enumerate(embedded) if x==v];assert len(matches)==1
 ops.append({'producer_task_id':'/root/m3_p_places_materials','package':'MEASURES','disposition':'same-local-P-exact-embedded-copy','carrier':ref(c),'record_1_based':7,'pointer':'/current_content_utf8','embedded_jsonl_line_1_based':matches[0]+1,'embedded_json_pointer':f'/{matches[0]}/projection','before':old,'after':new,'anchor':anchor,'preserve':'content_utf8_exact and all raw/source/history unchanged; edit only current embedded projection'})
rows('exact-current-delta.jsonl',ops)
aa=R/'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/use-map.json';original=json.loads(aa.read_text(encoding='utf-8'));bindings=[]
for n,o in enumerate(original['overrides']):
 for line,r in enumerate(a,1):
  z=r['current_projection']['payload']
  if z.get('paragraph_id') not in o['anchors']:continue
  if z.get('target') not in [o['item_id'],o.get('replaces_inherited_item')]:continue
  if 'projection' not in z:continue
  # Four repaired source slots and 1969 are governed by the newer exact P, not restored from AA.
  if n in [0,2,4,5,8]:continue
  if o.get('inherited_map') and o['inherited_map']!='k4':continue
  bindings.append({'producer_task_id':'/root/m3_p_places_materials','status':'exact-inherited-AA-rule-current-entry; not new English selection','current_carrier':ref(p),'current_line_1_based':line,'current_source_key_sha256':r['association']['source_key_sha256'],'current_payload_pointer':'/current_projection/payload','current_lower_priority_payload':z,'authoritative_source':ref(aa),'authoritative_pointer':f'/overrides/{n}','full_effective_override':o,'priority':'This exact AA governed span/target precedes raw lower-priority projection; remaining fields preserved. AQ/BB and the locked new source bindings retain their own higher exact priority.'})
rows('inherited-explicit-current-bindings.jsonl',bindings)
source=R/'build/manifests/paragraphs.jsonl';want={f'SU-001931-P{i:04d}' for i in range(7,12)};paras=[]
for l in source.open(encoding='utf-8'):
 x=json.loads(l)
 if x['paragraph_id'] in want:paras.append(x)
assert len(paras)==5
rows('read-current-source-paragraphs.jsonl',paras)
files=[p,c,aa,source]
for s in ['build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/producer.md','build/cli-construction/m3-measures-complete-counter-20261007-aj/job-01/counter-review.md','data/nomenclature/batches/attempts/M3-measures-20261007-complete/adjudication.md','build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-01/producer.md','build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-01/precise-delta.json','build/cli-construction/m3-resume-review-rework-20261007-ax/job-02/counter-review.md','data/nomenclature/batches/attempts/M3-measures-20261007-local-rework/adjudication.md','build/cli-construction/m3-two-local-closures-20261007-bb/job-01/precise-delta.json','build/cli-construction/m3-ready-independent-counters-20261007-bf/job-01/counter-review.md','data/nomenclature/batches/attempts/M3-measures-20261007-final-986/adjudication.md','build/native-construction/m3-p-places-materials-20261013/local-effective-successor-repairs-20261013/output-locks.json']:
 files.append(R/s)
dump('input-locks.json',{'producer_task_id':'/root/m3_p_places_materials','files':[ref(v) for v in files]})
dump('checks.json',{'new_numeral_choices':2,'exact_current_field_changes':4,'inherited_explicit_bindings':len(bindings),'new_full_source_paragraphs':5,'existing_source_rebindings_preserved':True,'counter_review_or_acceptance':False})
dump('output-locks.json',{'producer_task_id':'/root/m3_p_places_materials','files':[ref(v) for v in sorted(D.iterdir()) if v.is_file() and v.name!='output-locks.json']})
print(json.dumps({'output':ref(D/'output-locks.json'),'bindings':len(bindings)},ensure_ascii=False))
