from pathlib import Path
import csv, hashlib, json

R=Path(__file__).resolve().parents[4]
D=Path(__file__).resolve().parent
BASE=R/'build/native-construction/m3-final-combination-astra-20261013/standard-packages-names-places-v8/installation-root/data/nomenclature/batches/attempts'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def dump(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def rows(p,x): p.write_text(''.join(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n' for v in x),encoding='utf-8')
def lock(p): return {'path':p.relative_to(R).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}
f=R/'build/cli-construction/m3-formations-local-closures-20261007-bc/job-01/local-use-decisions.tsv'
cr=R/'build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-02/use-bindings.json'
current=BASE/'M3-N2N4-20261011-PLACES.final-20261013/actual-use-current.jsonl'
assert sha(f)=='37901FDF8B2490830AB5E81AD1DB691239EDC10B1659E8ED9BB7CEADCB663A32'
fr=list(csv.DictReader(f.open(encoding='utf-8-sig'),delimiter='\t'))
assert len(fr)==15
out=[]
for i,v in enumerate(fr,2):
    out.append({'producer_task_id':'/root/m3_p_places_materials','disposition':'inherited-exact-approved-rule-current-entry','source':lock(f),'source_line_1_based':i,'effective_rule':v,'priority':'BC local span rule and full binding_context precede bare head or generic application; D1-command consumes D1-noun exactly once','original_producer_task_id':'01a1155d-5458-7db1-9081-d65bcd34e85f','original_counter_task_id':'01a11577-a35d-7682-80c2-743a7ba12f5a','original_adjudicator_task_id':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85'})
rows(D/'formation-local-current-rules.jsonl',out)
data=json.loads(cr.read_text(encoding='utf-8-sig'))['records']
cur=[json.loads(s) for s in current.read_text(encoding='utf-8-sig').splitlines()]
index={}
for i,v in enumerate(cur,1):
    p=v['current_projection']['payload']
    if all(k in p for k in ['source_file','line_1_based','source_anchor','span','surface']):
        k=(p['source_file'],p['line_1_based'],p['source_anchor'],tuple(p['span']),p['surface'])
        assert k not in index
        index[k]=(i,v)
out=[]
for n,b in enumerate(data):
    k=(b['upstream_source_file'],b['upstream_line_1_based'],b['source_anchor'],tuple(b['upstream_span']),b['upstream_surface'])
    i,v=index[k]; p=v['current_projection']['payload']
    assert p['new_head']==b['new_effective_head'] and p['consumption']==b['new_consumption']
    out.append({'producer_task_id':'/root/m3_p_places_materials','disposition':'inherited-CR-binding-current-consumption-priority','source':lock(cr),'source_pointer':f'/records/{n}','current_candidate':lock(current),'current_candidate_line_1_based':i,'current_source_key_sha256':v['association']['source_key_sha256'],'current_payload_pointer':'/current_projection/payload','upstream_span_and_surface_role':'navigation-only; not the final consumed boundary','effective_binding':b,'consumption_priority':'consume effective_binding.consumed_span once using full_noun_construction or conditionally contextual_short_form; do not independently emit upstream short head or internal title'})
assert len(out)==175 and sum(x['effective_binding']['upstream_span']!=x['effective_binding']['consumed_span'] for x in out)==77
rows(D/'places-nie-current-bindings.jsonl',out)
inputs=[f,cr,current]
for s in [
'build/cli-construction/m3-formations-local-closures-20261007-bc/job-01/producer.md',
'build/cli-construction/m3-formations-local-closures-20261007-bc/job-01/precise-delta.json',
'build/cli-construction/m3-bounded-closeout-20261007-bg/job-03/counter-review.md',
'data/nomenclature/batches/attempts/M3-formations-20261007-local-final/adjudication.md',
'build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-02/producer.md',
'build/cli-construction/m3-four-ready-downstream-counters-20261007-cv/job-03/counter-review.md',
'data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md',
'build/cli-construction/m3-final-delivery-two-scopes-sol-recovery-20261013/job-01/segment-04/REPORT.md',
'build/cli-construction/m3-final-delivery-two-scopes-sol-recovery-20261013/job-01/segment-07/REPORT.md',
'build/native-construction/m3-p-places-materials-20261013/formation-owner-return-20261013/output-locks.json',
'build/native-construction/m3-p-places-materials-20261013/local-bull-and-1518-rebinding-20261013/output-locks.json']:
    inputs.append(R/s)
dump(D/'input-locks.json',{'producer_task_id':'/root/m3_p_places_materials','files':[lock(p) for p in inputs]})
dump(D/'checks.json',{'formation_complete_rules':15,'places_complete_bindings':175,'upstream_span_different_from_consumed_span':77,'exact_five_field_join':175,'heads_and_consumption_equal':175,'literary_acceptance':False})
dump(D/'output-locks.json',{'producer_task_id':'/root/m3_p_places_materials','files':[lock(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='output-locks.json']})
print(json.dumps({'output_lock':lock(D/'output-locks.json'),'input_lock':lock(D/'input-locks.json')},ensure_ascii=False))
