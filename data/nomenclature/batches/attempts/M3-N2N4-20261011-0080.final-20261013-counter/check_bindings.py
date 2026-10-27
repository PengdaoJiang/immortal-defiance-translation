from review_tools import *
import csv, re

items={x['item_id']:x for x in P['item_records']}
handoffs={x['item_id']:x for x in asset('exact-P-scope-handoffs.jsonl')}
uses=asset('actual-use-current.jsonl')
effective={x['current_projection']['payload']['delta_id']:x['current_projection']['payload'] for x in uses if 'effective_use_after' in x['current_projection']['payload']}
raw={x['current_projection']['payload']['delta_id']:x['current_projection']['payload'] for x in uses if 'english' in x['current_projection']['payload']}
coverage=[x['current_projection']['payload'] for x in uses if 'selected_delta_id' in x['current_projection']['payload']]
report={'purpose':'Scoped correspondence checks supporting literary C; not a formal M2 guard or M3 acceptance.','errors':[],'checks':{}}
locked={}
def lock(p,expected=None):
    p=Path(p);h=sha(p)
    if expected and h!=expected:report['errors'].append(['hash',str(p),h,expected])
    locked[str(p.relative_to(ROOT)).replace('\\','/')]={'sha256':h,'bytes':p.stat().st_size}
    return p
def read(path,h=None):
    p=lock(resolve(path,h),h)
    if p.suffix=='.jsonl':return [json.loads(l) for l in p.read_text('utf-8-sig').splitlines()]
    if p.suffix=='.tsv':return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter='\t'))
    return json.loads(p.read_text('utf-8-sig'))
lock(ROOT/PP,'8CE1A825687F30A12D67B23DB7477116E8903647340882B9642A72F960DEF0F4')
for a in P['attachments']+[P['complete_literary_evidence_archive']]:lock(resolve(a['candidate_local_path'],a['sha256']),a['sha256'])
origin=read('build/cli-construction/m3-reviewed-representation-20261007-n/job-03/item-decisions.jsonl','53F5ED65DA6BCFA8D7851CF03729618A5D5BA942E4C52A661AD78F7B0660B13A')
sources={x['item_id']:json.loads(x['effective_sources']['complete_selection_source_record']) for x in handoffs.values()}
for x in origin:
    if x!=sources[x['item_id']]:report['errors'].append(['source_item_copy',x['item_id']])
report['checks']['exact_source_items']=len(origin)
opcounts=collections.Counter()
for x in asset('current-original-P-operations.jsonl'):
    q=items[x['item_id']]['exact_current_projection']
    for op in x['operations']:
        key={'nomenclature/name-analysis.tsv':'name_analysis','nomenclature/rendering-candidates.tsv':'rendering_candidates','nomenclature/english-precedents.tsv':'english_precedents'}.get(op['table'])
        if key is None:report['errors'].append(['unmapped_table',op['table']]);continue
        rs=[r for r in q[key] if all(r[k]==v for k,v in op['row_key'].items())]
        if len(rs)!=1 or rs[0].get(op['field'])!=op['after']:report['errors'].append(['operation_after',x['item_id'],op['row_key'],op['field']])
        opcounts[key]+=1
report['checks']['current_operations']=dict(opcounts)
ds=read('build/cli-construction/m3-reviewed-representation-20261007-n/job-03/use-delta.jsonl','69C5918C451591B4592E964FD49FC8E03295A296DEED8F930B66EDB874FA0CB5')
cr=read('build/cli-construction/m3-resume-review-rework-20261007-ax/job-04/use-review.tsv','822072A4FA69CC92AF98B79694F3EB8CDAA5ED7A082E1651DA17773AFD6B69E4')
cby={r['delta_id']:r for r in cr}
for d in ds:
    k=d['delta_id']
    if effective[k]['effective_use_after']!=d:report['errors'].append(['effective_use',k])
    if raw[k]!=d:report['errors'].append(['raw_use',k])
    if effective[k]['C_use_review_row']!=cby[k]:report['errors'].append(['C_use',k])
report['checks']['effective_raw_and_C_use_exact']=len(ds)
covpath='build/cli-construction/m3-reviewed-representation-20261007-n/job-03/use-coverage.jsonl'
try:
    cov=read(covpath,'9B91AC79CF2A581E3FE5FD69C52B7121B7FDA27A5829FE7F4DB5CF00457E4014')
except FileNotFoundError:
    a=next(a for a in ARCH['files'] if a['sha256']=='9B91AC79CF2A581E3FE5FD69C52B7121B7FDA27A5829FE7F4DB5CF00457E4014')
    cov=read(a['original_path'],a['sha256'])
if sorted(map(dump,cov))!=sorted(map(dump,coverage)):report['errors'].append(['coverage_copy'])
for c in coverage:
    k=c['selected_delta_id']
    if k and k not in effective:report['errors'].append(['coverage_target',c])
report['checks']['coverage_records']=len(cov)
title_equal=[];title_other=[]
for x in uses:
    p=x['current_projection']['payload']
    if p.get('category')=='retained_interfaces' and isinstance(p.get('P_after_field_as_locked'),dict):
        d=p['P_after_field_as_locked'];k=d.get('delta_id')
        if k:
            eq=d==effective[k]['effective_use_after'];title_equal.append([p['index'],k,eq])
            if not eq:title_other.append(p)
report['checks']['retained_title_duplicate_uses']=title_equal
residual=[];override_total=0
for n,s in sources.items():
    for d in s.get('local_use_overrides',[]):
        override_total+=1
        k=d.get('delta_id') if isinstance(d,dict) else None
        if k and k in effective:
            if any(effective[k]['effective_use_after'].get(a)!=b for a,b in d.items()):residual.append({'item_id':n,'overridden_by_effective':k,'source_override':d,'effective':effective[k]['effective_use_after']})
        else:residual.append({'item_id':n,'source_override':d})
report['checks']['source_local_overrides']=override_total
report['checks']['source_override_residuals']=len(residual)
report['checks']['source_override_exact_subset_duplicates']=override_total-len(residual)
report['checks']['n2_source_disposition_count']=len(asset('N2-pinyin-source-dispositions.jsonl'))
write('binding-qa-draft.json',report)
write('binding-input-locks-draft.json',locked)
write('override-residuals-draft.json',residual)
write('title-residuals-draft.json',title_other)
print(dump(report))
