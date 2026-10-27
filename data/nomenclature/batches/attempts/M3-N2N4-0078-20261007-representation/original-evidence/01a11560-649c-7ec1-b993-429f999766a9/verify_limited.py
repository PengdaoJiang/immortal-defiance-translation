"""Finite read-only byte/selector/delta checks. No generator, gate, or assembly."""
import collections
import copy
import csv
import hashlib
import json
import pathlib
import sys
sys.dont_write_bytecode = True
from read_actual import ROOT, AT, N, jl, differences, use_groups

JOB = pathlib.Path(__file__).resolve().parent
AO = ROOT/'build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-01'
AZ = ROOT/'build/cli-construction/m3-resume-0078-handoff-20261007-az/job-01'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def js(p):
    return json.loads(p.read_text('utf-8-sig'))
locks = {}
def lock(p, expected=None, scope='read-only input'):
    p = p.resolve()
    actual = sha(p)
    if expected:
        assert actual == expected, (str(p),expected,actual)
    locks[str(p.relative_to(ROOT)).replace('\\','/')] = {'sha256':actual,'bytes':p.stat().st_size,'scope':scope}
    return actual

expected = {
    AT/'packages/0078/producer-candidate.json':'738DF06A912C091D7776A6FCD513954F4A2940F92050C812FB4324534D685F57',
    AT/'packages/0078/effective-uses.jsonl':'4A15326CE0C142B1F749CC2BCC08A20B3B27EC73E32E2BF6D77310846EFBFDEA',
    AT/'packages/0078/row-diff.jsonl':'E4F88F3F1F89576956E68CA6547C6F237651DB6992AF7F9F56837885F933777F',
    AT/'packages/0078/effective-use-line-diff.jsonl':'A9F4A618AB9C9EA4F791F38C7C820E825829C8BE3BECEC49DA4B3AFFF9063FD8',
    AO/'handoff-locks.json':'3B108B110981F711EFB07BAAB580D990FED991E5FA53DACAEA1DC6EE41FD411C',
    AO/'producer.md':'1C1EBC424A62A441F9A35C4ACCFA748ECED16DB43B2BA112FD7B98B26E76D49F',
    AO/'precise-delta.json':'48F5D60193BA58A1E8D9254A2E84AF2351C2AC0966845B414FA2C5EBE28F7300',
    AZ/'handoff-locks.json':'1D15C43EDFCA1E6130E5FA813FD5723FC2E5CFA9DFD4CC65DCE37AD9F849E5EC',
}
for p, h in expected.items(): lock(p,h,'exact dispatched input')
for p in [ROOT/'AGENTS.md',AZ/'recovery-handoff.md',AT/'materialization.md',AT/'handoff-locks.json',AT/'standard-function-checks.json',AT/'input-manifest-check.json']:
    lock(p,scope='read instructions, recovery or stored mechanical observation')
delta=js(AO/'precise-delta.json'); candidate=js(AT/'packages/0078/producer-candidate.json')
for k in ['base_candidate','base_row_diff','base_use_representation']:
    lock(ROOT/delta[k]['path'],delta[k]['sha256'],'locked base; structural/byte comparison')
base=js(ROOT/delta['base_candidate']['path'])
before_lines=(ROOT/delta['base_use_representation']['path']).read_bytes().splitlines(keepends=True)
after_lines=(AT/'packages/0078/effective-uses.jsonl').read_bytes().splitlines(keepends=True)
before=[json.loads(x) for x in before_lines]; after=[json.loads(x) for x in after_lines]
assert len(before)==len(after)==2041
use_updates={x['selector']['line_1based']:x for x in delta['use_field_updates']}
use_diffs={x['line_1based']:x for x in jl(AT/'packages/0078/effective-use-line-diff.jsonl')}
changed=[]
for i,(b,a) in enumerate(zip(before,after),1):
    if i not in use_updates:
        assert before_lines[i-1]==after_lines[i-1]
        continue
    d=use_updates[i]; s=d['selector']
    for k,v in s.items():
        if k!='line_1based': assert b.get(k)==v,(i,k)
    for k,v in d['assert_before'].items(): assert b.get(k)==v,(i,k)
    target=copy.deepcopy(b);target.update(d['set'])
    for k in d['remove_fields']: target.pop(k,None)
    assert a==target,i
    assert a['english_surface_proposal']==b['english_surface_proposal']==d['unchanged_english']
    assert use_diffs[i]['before']==b and use_diffs[i]['after']==a
    assert use_diffs[i]['selector']==s
    changed.append(i)
assert changed==[118,137,140,187,215,1167] and set(use_diffs)==set(changed)

base_raw=(ROOT/delta['base_row_diff']['path']).read_bytes().splitlines(keepends=True)
new_raw=(AT/'packages/0078/row-diff.jsonl').read_bytes().splitlines(keepends=True)
assert len(base_raw)==84 and len(new_raw)==96 and new_raw[:84]==base_raw
extra=[json.loads(x) for x in new_raw[84:]]
table_cache={}
def table(spec):
    p=ROOT/spec['path'];lock(p,spec['sha256'],'read-only base table; exact named rows only')
    if spec['path'] not in table_cache:
        with p.open(encoding='utf-8-sig',newline='') as f: table_cache[spec['path']]=list(csv.DictReader(f,delimiter='\t'))
    return table_cache[spec['path']]
table_results=[]
for index,d in enumerate(delta['table_row_inserts']+delta['table_field_updates']):
    key,value=next(iter(d['key'].items()));rows=[x for x in table(d['table']) if x[key]==value]
    actual=extra[index]
    assert actual['id']==value and actual['id_field']==key and actual['table']==pathlib.Path(d['table']['path']).stem
    if 'row' in d:
        assert rows==[] and actual['operation']=='append' and actual['before'] is None
        assert actual['after']==d['row']
        for s in d['existing_use_selectors']:
            u=after[s['line_1based']-1]
            assert all(u[k]==s[k] for k in ['source_use_id','paragraph_id','item_id','source_span'])
            assert u['english_surface_proposal']==s['english']==d['row']['english_form']
    else:
        assert len(rows)==1 and actual['before']==rows[0]
        assert all(rows[0][k]==v for k,v in d['assert_before'].items())
        target=copy.deepcopy(rows[0]);target.update(d['set'])
        assert actual['operation']=='update' and actual['after']==target
    table_results.append({'id':value,'operation':actual['operation'],'exact_P_fields_match':True})

counts=collections.Counter(x['item_id'] for x in after)
for b,a in zip(base['item_records'],candidate['item_records']):
    assert a['locked_literary_record']==b['locked_literary_record']
    for k in ['item_id','selected_english','n3_rendering_design','canonical_owner_id','m2_item_subject_sha256']:
        assert a[k]==b[k]
    assert a['n4_system_review']['positive_use_rows']==counts[a['item_id']]
    assert a['n4_system_review']['effective_use_sha256']==sha(AT/'packages/0078/effective-uses.jsonl')
    assert (ROOT/a['n4_system_review']['effective_use_file']).resolve()==(AT/'packages/0078/effective-uses.jsonl').resolve()
assert counts.pop('NOM-001080')==1 and len(counts)==18 and sum(counts.values())==2040
assert candidate['subject_sha256']=='CE3B438A8A026714BA7939DECF68AD541F115BF5775FBD4B6C6D2998AF823EE5'
assert candidate['input_manifest_sha256']=='38862CCDF4D2BBC7B54C93585B6F911133D19D554A516F188E86107E7EC6B7F2'
assert candidate['formal_acceptance'] is False and candidate['formal_receipt'] is None
assert candidate['remaining_projection_gaps']==[]
candidate_changes=differences(base,candidate)
for path in candidate_changes:
    assert path in ['/subject_sha256','/remaining_projection_gaps','/whole_book_use_summary/full_use_file','/whole_book_use_summary/full_use_sha256'] or (path.startswith('/item_records/') and path.endswith(('/item_subject_sha256','/n4_system_review/effective_use_file','/n4_system_review/effective_use_sha256'))),path

ao_handoff=js(AO/'handoff-locks.json')
inherited_inputs={x['path']:x['sha256'] for x in ao_handoff['inputs']}
names=['items.json','effective-exclusion-dispositions.jsonl','chapter-title-adaptations.jsonl','unresolved-title-references.jsonl','context-notes.jsonl','source-note-correction.json','counter-source-scope.json']
for name in names:
    p=N/name;rel=p.relative_to(ROOT).as_posix();lock(p,inherited_inputs[rel],'current representation fields read; ancestor source reads inherited')
for rel in [
    'build/cli-construction/m3-0078-final-bounded-rework-producer-20261006-ai/job-01/producer.md',
    'build/cli-construction/m3-0078-final-bounded-counter-20261006-am/job-01/counter-review.md',
    'data/nomenclature/batches/attempts/M3-N2N4-0078-20261006-final-rework/adjudication.md']:
    lock(ROOT/rel,inherited_inputs[rel],'entire judgment/responsibility/limits read; source reads not reassigned')
for p,h in [(ROOT/'build/zh-critical.txt','B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'),(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json','D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA')]: lock(p,h,'version hash only; no full source reread or gate')
assert candidate['current_m2_binding']['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
unresolved=jl(N/'unresolved-title-references.jsonl'); exclusions=jl(N/'effective-exclusion-dispositions.jsonl')
assert len(unresolved)==4 and all(x.get('item_id') is None and x.get('english_surface_proposal') is None for x in unresolved)
assert not any(a['paragraph_id']==x['paragraph_id'] and a['source_span']==x['source_span'] for a in after for x in unresolved)
assert len(exclusions)==115 and collections.Counter(x['current_status'] for x in exclusions)=={'retained-screened-exclusion':114,'reclassified-positive-use':1}
legacy=js(AT/'handoff-locks.json'); legacy_mismatches=[];legacy_count=0
for section in ['inputs','outputs']:
    for ref in legacy[section]:
        p=ROOT/ref['path']
        if not p.exists(): p=AT/ref['path']
        actual=sha(p); legacy_count+=1
        if actual!=ref['sha256']: legacy_mismatches.append({'section':section,'path':str(p.relative_to(ROOT)).replace('\\','/'),'expected':ref['sha256'],'actual':actual})
assert legacy_count==49 and len(legacy_mismatches)==2
assert all(x['path'].endswith('/materialize_0078.py') for x in legacy_mismatches)
first=next(json.loads(s) for s in (JOB/'stdout.jsonl').read_text('utf-8-sig').splitlines() if s.strip())
assert first=={'type':'thread.started','thread_id':'01a11560-649c-7ec1-b993-429f999766a9'}
report={'scope':'finite checks of existing locked bytes; no literary judgment by code; no generator/standard-subject recomputation/M2 gate/full QA',
    'producer_task_id':first['thread_id'],'identity_event':first,'input_locks':locks,
    'candidate_sha256':sha(AT/'packages/0078/producer-candidate.json'),'subject_sha256':candidate['subject_sha256'],
    'input_manifest_sha256':candidate['input_manifest_sha256'],'subject_and_manifest_derivation':'stored standard-function-checks inherited; not recomputed here',
    'table_delta_checks':table_results,'base_diff_rows_byte_preserved':84,'use_lines':2041,'use_changed_lines':changed,
    'unchanged_use_lines_byte_preserved':2035,'all_2041_current_English_strings_unchanged':all(a['english_surface_proposal']==b['english_surface_proposal'] for a,b in zip(after,before)),
    'item_counts':dict(counts),'interface_rows':1,'canonical_choices_and_literary_records_unchanged':18,
    'candidate_changed_paths':sorted(candidate_changes),'unresolved_unassigned':4,'disposition_rows':115,'retained_exclusions':114,'reclassified_positive':1,
    'reader_semantic_groups':len(use_groups()),'legacy_lock_reference_count':legacy_count,'legacy_matching_references':47,
    'legacy_generator_mismatches':legacy_mismatches,'generator_reproducibility_proven':False,
    'formal_acceptance':False,'formal_receipt':None}
(JOB/'limited-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['input_locks','candidate_changed_paths']},ensure_ascii=False,indent=2))
