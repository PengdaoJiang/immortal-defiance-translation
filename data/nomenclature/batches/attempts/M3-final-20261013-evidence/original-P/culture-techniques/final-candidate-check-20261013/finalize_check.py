"""Serialize this P's explicit carrier repairs and freeze the read-only check package."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
C=ROOT/'build/native-construction/m3-final-single-combination-20261013/candidate-v2-culture-species/composed-output-final'
CR=C/'candidate-root'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rel(p):return p.relative_to(ROOT).as_posix()
def tsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def jl(p):return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]
def save(n,data):
    p=OUT/n
    if p.exists():assert p.read_bytes()==data,str(p)
    else:p.write_bytes(data)
def jb(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
def lb(x):return ''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in x).encode('utf-8')
def ids(s):return [f'NOM-{int(x):06d}' for x in s.split()]
assert sha(C/'output-locks.json')=='E56B1D733DE9950AB2EE10BA929390CF499A7577C26AB60CCE30737CF9AD1125'
sel={r['item_id']:r for r in tsv(CR/'nomenclature/english-main-selections.tsv')}
rend={r['rendering_id']:r for r in tsv(CR/'nomenclature/rendering-candidates.tsv')}
terms={r['term_id']:r for r in tsv(CR/'termbase/terms.tsv')}
choices=json.loads((OUT/'owner-carrier-decisions.json').read_text(encoding='utf-8'))
findings=json.loads((OUT/'allusion-truncation-findings.json').read_text(encoding='utf-8'))['findings']
obs={r['item_id']:r for r in jl(OUT/'owner-head-observations.jsonl')}
inherit=ids(choices['current_selected_head_inheritance_items'])
cases=ids(choices['case_only_keep_items'])
lemmas={r['item_id']:r for r in choices['shared_lemma_keep']}
trunc=ids(choices['truncated_full_expression_items'])
assert len(set(inherit))==len(inherit)==239
assert len(cases)==34 and len(lemmas)==7 and len(trunc)==9
assert len(set(inherit+cases+list(lemmas)+trunc))==289
assert set(obs)==set(inherit+cases+list(lemmas)+(list(set(trunc)&set(obs))))
repairs=[]; keeps=[]
def add(iid,table,key,field,before,after,nature,reason,limits):
    assert before!=after,(iid,field)
    s=sel[iid]
    repairs.append({'producer_task_id':'/root/m3_p_culture_techniques','item_id':iid,'table':table,'row_key':key,'field':field,'before':before,'after':after,'decision_nature':nature,'reason':reason,'limits':limits,'effective_old_P_or_selection_locator':s['selection_locator'],'effective_old_selection_sha256':s['selection_source_sha256'],'effective_old_A_path':s['effective_A_path'],'effective_old_A_sha256':s['effective_A_sha256'],'status':'exact current P successor field proposal; not applied; final same-P freeze and independent C/A still required'})
for f in findings:
    iid=f['item_id']; s=sel[iid]; r=rend[s['rendering_id']]; owner=s['standard_owner_id']
    assert s['english_main']==r['english_form']==f['before']
    after=f['required_inherited_expression']
    nature='restore full exact previously adjudicated expression, not a new translation'
    reason=f['A_locator']+'; '+f['P_locator']
    if iid=='NOM-000669':
        after='Gold in Yunxia; One of the Five Elements Still Missing'
        nature='restore complete old expression plus explicit current P local Five Elements proposal; old A had Five Phases'
        reason+='; '+rel(OUT/'669-current-producer-disposition.md')
    for field in ['english_main','raw_selected_expression']:
        add(iid,'nomenclature/english-main-selections.tsv',{'item_id':iid},field,s[field],after,nature,reason,f['limits'])
    add(iid,'nomenclature/rendering-candidates.tsv',{'rendering_id':s['rendering_id'],'item_id':iid},'english_form',r['english_form'],after,nature,reason,f['limits'])
    add(iid,'termbase/terms.tsv',{'term_id':owner},'en_preferred',terms[owner]['en_preferred'],after,nature,reason,f['limits'])
    if iid=='NOM-000671':
        assert r['strategy']=='semantic-calque'
        add(iid,'nomenclature/rendering-candidates.tsv',{'rendering_id':s['rendering_id'],'item_id':iid},'strategy',r['strategy'],'hybrid','same real P correction after restoring the full adjudicated name-bearing clause',f['strategy_delta_required'],f['limits'])
for iid in inherit:
    s=sel[iid]; owner=s['standard_owner_id']; after=s['english_main']; reason=choices['inheritance_reason']
    if iid in choices['preferred_head_overrides']:
        override=choices['preferred_head_overrides'][iid];after=override['after'];reason=override['reason']
    assert terms[owner]['en_preferred']==obs[iid]['owner_english']
    add(iid,'termbase/terms.tsv',{'term_id':owner},'en_preferred',terms[owner]['en_preferred'],after,'carry effective selected literary choice into English preferred; owner identity unchanged',reason,'Complete locked P/A use, voice, number, qualification, disclosure and exclusions remain mandatory; no source/Chinese or alias expansion.')
for iid in cases:
    s=sel[iid];before=terms[s['standard_owner_id']]['en_preferred']
    assert before.lower()==s['english_main'].lower()
    keeps.append({'item_id':iid,'term_id':s['standard_owner_id'],'en_preferred_kept':before,'selected_expression_kept':s['english_main'],'reason':choices['case_only_reason']})
for iid,c in lemmas.items():
    s=sel[iid];before=terms[s['standard_owner_id']]['en_preferred'];assert before==c['keep']
    keeps.append({'item_id':iid,'term_id':s['standard_owner_id'],'en_preferred_kept':before,'selected_expression_kept':s['english_main'],'reason':c['reason']})
assert len(repairs)==276 and len(keeps)==41
assert len({(r['table'],tuple(r['row_key'].items()),r['field']) for r in repairs})==len(repairs)
save('exact-required-carrier-repairs.jsonl',lb(repairs))
save('owner-preferred-retained-exceptions.jsonl',lb(keeps))

# New 669 reading only; stable current paragraph records are retained with their hashes.
anchors={f'SU-000658-P{n:04d}' for n in [18,19,22,23,25,29,30,58,59]}
source=ROOT/'build/manifests/paragraphs.jsonl'; excerpts=[]
with source.open(encoding='utf-8') as f:
    for lineno,line in enumerate(f,1):
        row=json.loads(line)
        if row['paragraph_id'] in anchors:excerpts.append({'paragraph_id':row['paragraph_id'],'zh_critical':row['zh_critical'],'critical_sha256':row['critical_sha256'],'source_path':rel(source),'source_line_1_based':lineno})
assert len(excerpts)==9
save('669-source-evidence.jsonl',lb(excerpts))
sources=[source,ROOT/'data/nomenclature/items.tsv',ROOT/'data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/item-adjudication.md',ROOT/'data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/group-adjudication.md',ROOT/'data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/usage-adjudication.md',ROOT/'build/cli-construction/m3-allusions-local-rework-20261007-cn/job-01/effective/literary-production.md',ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md',ROOT/'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-04/producer.md',ROOT/'build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-02/producer.md',BASE if False else C/'output-locks.json']
save('finding-source-locks.json',jb({'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sources]}))
counts={'producer_task_id':'/root/m3_p_culture_techniques','candidate_output_lock_sha256':sha(C/'output-locks.json'),'scoped_items_checked':954,'previous_strategy_delta_values_matched':898,'existing_strategies_preserved':56,'head_and_condition_field_deltas_matched':86,'representation_rows_substantive_fields_matched':606,'M2_chinese_mismatches':0,'allusion_full_expression_repairs':9,'new_same_P_strategy_corrections':1,'new_local_Five_Elements_proposal_items':['NOM-000669'],'owner_preferred_changes':248,'owner_preferred_retained_exceptions':41,'exact_current_field_repairs':276,'current_use_head_projection_deltas_still_missing_from_partial':106,'candidate_status_normalization_not_literary_error':1560,'final_candidate_confirmed':False,'formal_tables_changed':False,'new_ids_allocated':False,'new_receipts':False}
save('classified-results.json',jb(counts))
files=[p for p in OUT.iterdir() if p.is_file() and p.name!='output-locks.json']
lock={'producer_task_id':'/root/m3_p_culture_techniques','status':'same-P partial-candidate check and exact local successor proposals; not final producer freeze or acceptance','candidate_output_lock_sha256':sha(C/'output-locks.json'),'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(files)]}
save('output-locks.json',jb(lock))
print(json.dumps(counts,ensure_ascii=False));print('CHECK_OUTPUT_LOCK_SHA256',sha(OUT/'output-locks.json'))
