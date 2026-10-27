"""Finite read-only checks for the reviewed 0080 base + delta. No installation."""
import sys
sys.dont_write_bytecode = True
import pathlib, json, csv, hashlib, copy, collections
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from scripts import novel_pipeline as pipeline
N=ROOT/'build/cli-construction/m3-reviewed-representation-20261007-n/job-03'
V=ROOT/'build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01'
AO=ROOT/'build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-02'
def j(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p):return [json.loads(l) for l in p.read_text(encoding='utf-8-sig').splitlines()]
def tsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def canonical(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()
fail=[];checks={}
def check(name,value):
    checks[name]=value
    if value is not True:fail.append(name)
h=j(AO/'handoff-locks.json');inp=[]
for x in h['inputs']+[dict(x,path=str(AO/x['path'])) for x in h['outputs']]:
    p=ROOT/x['path'];act=sha(p)
    inp.append({'path':p.relative_to(ROOT).as_posix(),'expected':x['sha256'],'actual':act})
check('ao_71_inputs_2_outputs_match',all(x['expected']==x['actual'] for x in inp))
check('ao_handoff_match',sha(AO/'handoff-locks.json')=='3018ACD2EEFE9DADB16E49586C0A57C91221052630D2C901BB8105580787DD11')
base=j(V/'packages/0080/producer-candidate.json');delta=j(AO/'precise-delta.json')
items=jl(N/'item-decisions.jsonl');byitem={x['item_id']:x for x in items};uses=jl(N/'use-delta.jsonl');byuse={x['delta_id']:x for x in uses};coverage=jl(N/'coverage-map.jsonl')
tables={p.stem:tsv(p) for p in (V/'candidate/nomenclature').glob('*.tsv')}
sources={x['source_id']:x for x in tsv(V/'candidate/research/sources.tsv')}
terms={p.stem:tsv(p) for p in (V/'candidate/termbase').glob('*.tsv')}
owners={x['item_id']:x for x in tables['items']}
kwargs=dict(item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=terms)
old=pipeline.m3_n2n4_batch_subject_sha256(list(byitem),**kwargs)
check('base_subject_reproduced',old==base['subject_sha256'])
before_ok=[]
for u in delta['row_field_updates']:
    rows=[x for x in tables[u['table']] if x[u['id_field']]==u['id']]
    assert len(rows)==1
    before_ok.append(canonical(rows[0])==u['before_row_sha256'])
    rows[0].update(u['after_fields'])
check('118_before_row_hashes_match',len(before_ok)==118 and all(before_ok))
for u in delta['row_appends']:
    row=u['row'];assert not any(x['rendering_id']==row['rendering_id'] for x in tables[u['table']]);tables[u['table']].append(row)
effective=copy.deepcopy(base);byrec={x['item_id']:x for x in effective['item_records']}
for u in delta['candidate_item_field_updates']:
    for key,value in u['fields'].items():
        obj=byrec[u['item_id']];parts=key.split('.')
        for part in parts[:-1]:obj=obj[part]
        obj[parts[-1]]=value
effective.update(delta['candidate_root_field_updates'])
new=pipeline.m3_n2n4_batch_subject_sha256(list(byitem),**kwargs)
check('effective_subject_reproduced',new==effective['subject_sha256']=='388BE984E11C03BEA777D296FA5791F8673E02EC6782FB0071629484C65147A2')
check('280_M3_item_subjects_match',all(pipeline.nomenclature_item_subject_sha256(k,'M3',**kwargs)==x['item_subject_sha256'] for k,x in byrec.items()))
check('280_M2_item_subjects_unchanged',all(pipeline.nomenclature_item_subject_sha256(k,'M2',**kwargs)==x['m2_item_subject_sha256'] for k,x in byrec.items()))
check('280_locked_literary_records_equal_n',all(x['locked_literary_record']==byitem[k] for k,x in byrec.items()))
check('280_owner_projections_unchanged',all(x['owner_projection']==y['owner_projection'] for x,y in zip(base['item_records'],effective['item_records'])))
check('161_owner_fields_still_empty',sum(not x['owner_projection']['canonical_owner_id'] for x in effective['item_records'])==161)
renders={x['rendering_id']:x for x in tables['rendering-candidates']}
mapping={'semantic_review':'semantic_coverage','ecological_review':'ecological_niche','phonology_review':'sound','morphology_review':'morphology','register':'register','false_association_review':'false_association'}
selected=[];six=[];render_summary=[]
for k,rec in byrec.items():
    design=rec['n3_rendering_design'];row=renders[design['selected_rendering_id']];x=byitem[k]
    selected.append(row['item_id']==k and row['english_form']==x['producer_selected_english']==rec['selected_english']==design['selected_candidate_english'] and row['strategy']==design['selected_candidate_strategy'])
    if k!='NOM-001452':six.append(all(row[f]==x['six_tests'][src] for f,src in mapping.items()))
    render_summary.append({'item_id':k,'selected_rendering_id':row['rendering_id'],'english':row['english_form'],'strategy':row['strategy'],'six_tests':'new full row independently read' if k=='NOM-001452' else 'equals reviewed n item'})
check('280_selected_renderings_match',all(selected) and len(selected)==280)
check('279_six_tests_match_n',len(six)==279 and all(six))
renewed=[x for x in delta['row_field_updates'] if x['table']=='rendering-candidates']
check('116_old_review_refs_cleared',len(renewed)==116 and all(x['after_fields']['review_receipt_id']=='' for x in renewed))
rd=jl(V/'packages/0080/row-diff.jsonl');newrend=[x['after'] for x in rd if x['table']=='rendering-candidates']
check('163_derivatives_equal_reviewed_item',len(newrend)==163 and all(jj=={k:byitem[x['item_id']][k] for k in jj} for x in newrend for jj in [json.loads(x['derivatives'])]))
name_rows=[x for x in rd if x['table']=='name-analysis']
check('252_NAME_only_english_strategy_status',len(name_rows)==252 and all(set(k for k in x['after'] if x['after'][k]!=x['before'].get(k))<={'pinyin_form','recommended_strategy','status'} and x['after']['pinyin_form']==byitem[x['after']['item_id']]['producer_selected_english'] and x['after']['recommended_strategy']=='pinyin' for x in name_rows))
en=[x['after'] for x in rd if x['table']=='english-precedents'];unmatched=[]
for x in en:
    item=byitem[x['item_id']]
    if x['item_id'] not in ['NOM-000224','NOM-000650','NOM-001407','NOM-001452']:
        if item['six_tests']['semantic_coverage'] not in x['strengths'] and item['six_tests']['sound'] not in x['strengths']:unmatched.append(x)
check('436_regular_ENPR_strengths_bind_read_six_tests',not unmatched)
check('two_special_ENPR_domains',all(x['domain']=='daoist-studies' for x in tables['english-precedents'] if x['precedent_id'] in ['ENPR-002739','ENPR-002740']))
paras={p['paragraph_id']:p for p in jl(ROOT/'build/manifests/paragraphs.jsonl')}
check('487_use_spans_hashes_B571',len(uses)==487 and all(paras[u['anchor']]['critical_sha256']==u['paragraph_sha256'] and paras[u['anchor']]['zh_critical'][slice(*u['span_0_based'])]==u['surface'] for u in uses))
overlaps=[]
for a in {x['anchor'] for x in uses}:
    group=sorted([u for u in uses if u['anchor']==a],key=lambda x:x['span_0_based'])
    for x,y in zip(group,group[1:]):
        if x['span_0_based'][1]>y['span_0_based'][0]:overlaps.append((x['delta_id'],y['delta_id']))
check('487_selected_spans_do_not_overlap',not overlaps)
nested=0;covok=[]
for c in coverage:
    u=byuse[c['selected_delta_id']];a,b=c['span_0_based'];s,e=u['span_0_based']
    covok.append(c['anchor']==u['anchor'] and s<=a<b<=e and paras[c['anchor']]['zh_critical'][a:b]==c['surface'])
    nested+=c['span_0_based']!=u['span_0_based']
check('553_observations_link_to_selected_span',len(coverage)==553 and all(covok))
check('nested_observation_count_67',nested==67)
r06=[c for c in coverage if c.get('inherited_candidate_id') and c['family'].startswith('R06')]
check('52_distinct_original_R06_ids',len(r06)==len(set(c['inherited_candidate_id'] for c in r06))==52)
matched=[];extras=[]
for x in items:
    for u in x.get('local_use_overrides',[]):
        if u.get('delta_id') in byuse:matched.append(all(byuse[u['delta_id']].get(k)==v for k,v in u.items()))
        else:extras.append(dict(u,item_id=x['item_id']))
check('543_projected_override_fields_match',len(matched)==543 and all(matched))
check('8_independent_overrides',len(extras)==8)
oldrows={x['rendering_id']:x for x in tsv(V/'candidate/nomenclature/rendering-candidates.tsv')}
check('old_Song_rows_preserved',all(renders[k]==oldrows[k] for k in ['REND-003252','REND-003253']))
scopes=[(389,54,56),(390,45,50),(1078,14,17),(266,36,42),(1915,52,57),(1160,2,6),(1248,1,16),(1132,27,28),(1132,38,38),(1144,27,30),(1251,1,5),(1998,8,9),(2010,15,15),(2034,36,37),(2035,37,38),(2036,11,13),(2043,44,44),(2044,1,1),(2045,49,49)]
read_ids=sorted({f'SU-{ch:06}-P{i:04}' for ch,a,b in scopes for i in range(a,b+1)})
report={'task_id':'01a11549-734e-78f2-b6d3-c4c7f6e86746','scope':'0080 locked base plus exact delta only','checks':checks,'failed_checks':fail,'base_subject':old,'effective_subject':new,'locked_inputs':inp,'counts':{'items':280,'uses':487,'observations':553,'nested':nested,'override_bindings':len(matched),'independent_overrides':len(extras),'new_source_paragraphs':len(read_ids),'technical_first_paragraph_additional':1},'actual_source_reading':[{'anchor':k,'sha256':paras[k]['critical_sha256']} for k in read_ids],'rendering_bindings':render_summary,'unmatched_ENPR_for_inspection':unmatched,'not_run':['full M2 QA','full M3 QA','assembly','promotion','receipt write']}
if '--save' in sys.argv:
    if (JOB/'handoff-locks.json').exists():raise SystemExit('Frozen review: --save is disabled; use read-only verification.')
    (JOB/'local-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:report[k] for k in ['checks','failed_checks','base_subject','effective_subject','counts','unmatched_ENPR_for_inspection']},ensure_ascii=False,indent=2))
