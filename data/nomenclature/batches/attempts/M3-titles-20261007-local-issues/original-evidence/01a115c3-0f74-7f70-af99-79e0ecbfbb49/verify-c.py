"""Finite C QA: exact bytes, declared item sets, forms and anchors. No literary acceptance."""
from audit import *
from collections import Counter

def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def tsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))

locks=readj(JOB/'input-locks.json')
scope=readj(AH/'scope-inputs.json')
ps=[json.loads(x) for x in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
ss=[json.loads(x) for x in (ROOT/'build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines()]
anchors={x['paragraph_id']:x['zh_critical'] for x in ps}
anchors.update({x['source_unit_id']+'#heading':x['heading_critical'] for x in ss})
items=tsv(ROOT/'data/nomenclature/items.tsv'); by_id={x['item_id']:x for x in items}
forms=tsv(ROOT/'data/nomenclature/forms.tsv'); by_form={x['form_id']:x for x in forms}
inv=readj(JOB/'producer-row-inventory.json')
irs=tsv(JOB/'item-review.tsv');frs=tsv(JOB/'form-review.tsv')
si={x['item_id'] for x in scope['items']}; ii=[x['item_id'] for x in inv]
formchecks=[]
for f in scope['forms']:
    a=f['context_anchor'];formchecks.append({'form_id':f['form_id'],'anchor':a,'anchor_exists':a in anchors,'surface_present':f['zh_form'] in anchors.get(a,''),'current_record_same':by_form.get(f['form_id'])==f})
itemchecks=[]
for i in scope['items']:
    a=i['context_anchor'];itemchecks.append({'item_id':i['item_id'],'anchor':a,'anchor_exists':a in anchors,'surface_present':i['zh_form'] in anchors.get(a,''),'current_record_same':by_id.get(i['item_id'])==i})
longs=[];compact=[]
for tag,p in [('AH',AH/'producer.md'),('AY',AY/'producer.md')]:
    body=p.read_text(encoding='utf-8-sig')
    for a in sorted(set(re.findall(r'SU-\d+-P\d+|SU-\d+#heading',body))):
        longs.append({'producer':tag,'literal_anchor':a,'exists':a in anchors})
    for m in re.finditer(r'(?<![\d-])(\d{1,4})P(\d{1,4})',body):
        a=f'SU-{int(m[1]):06d}-P{int(m[2]):04d}'
        compact.append({'producer':tag,'anchor':a,'exists':a in anchors})
newlog=readj(JOB/'source-read-log.json')
newids=sorted({a for x in newlog for a in x['paragraph_ids_displayed']})
snapshot=readj(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
projection=[m.group() for m in re.finditer('F0CA8E51[A-F0-9]{56}',json.dumps(snapshot))]
pinchecks=[{'path':x['path'],'matches_C_observed_hash':sha(ROOT/x['path'])==x['sha256'],'matches_dispatch_or_original_lock':None if not x.get('expected_sha256') else sha(ROOT/x['path'])==x['expected_sha256']} for x in locks['inputs']]
report={
 'counter_reviewer_task_id':locks['counter_reviewer_task_id'],
 'scope':'343 titles/institutions; 49 registered forms; exact dispatched AH+AY existing bytes',
 'producer_handoff_limit':'AY has no original handoff-locks; C observation cannot establish it ever existed',
 'byte_checks':pinchecks,
 'scope_counts':dict(Counter(x['kind'] for x in scope['items'])),
 'effective_P_rows':len(inv),'P_unique_items':len(set(ii)),
 'P_missing':sorted(si-set(ii)),'P_extra':sorted(set(ii)-si),'P_duplicates':[x for x,n in Counter(ii).items() if n>1],
 'C_items':len(irs),'C_missing':sorted(si-{x['item_id'] for x in irs}),
 'C_forms':len(frs),'C_forms_missing':sorted({x['form_id'] for x in scope['forms']}-{x['form_id'] for x in frs}),
 'current_items_records_match':all(x['current_record_same'] for x in itemchecks),
 'current_forms_records_match':all(x['current_record_same'] for x in formchecks),
 'item_anchor_missing':[x for x in itemchecks if not x['anchor_exists']],
 'item_surface_not_literal_at_anchor':[x for x in itemchecks if not x['surface_present']],
 'form_checks':formchecks,
 'P_literal_anchor_unique_count':len(longs),'P_literal_anchor_missing':[x for x in longs if not x['exists']],
 'P_compact_start_anchors_count':len(compact),'P_compact_start_missing':[x for x in compact if not x['exists']],
 'projection_binding_in_D82B':sorted(set(projection)),
 'C_new_continuous_source_paragraphs_displayed_unique':len(newids),
 'C_new_continuous_source_anchors_missing':[a for a in newids if a not in anchors],
 'literary_opinion':'C completed; C01/C02 need local coordination. No adjudication or acceptance.',
 'limits':'Counts/existence are not truth or literary completeness. No global M3 subject, assembly, full pipeline acceptance, exhaustive new raw-source rereading, source correction or receipt performed. New-display count excludes manual query fragments and does not by itself prove reading.'
}
(JOB/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['form_checks','byte_checks']},ensure_ascii=False,indent=2))
print('form_failures',json.dumps([x for x in formchecks if not(x['anchor_exists'] and x['surface_present'] and x['current_record_same'])],ensure_ascii=False))
