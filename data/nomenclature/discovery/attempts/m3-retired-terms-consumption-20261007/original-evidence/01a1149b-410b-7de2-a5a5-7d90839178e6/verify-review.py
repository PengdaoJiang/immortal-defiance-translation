"""Read-only bounded C verification. Run: python -B -X utf8 verify-review.py.
Writes only verification.json and enpr-standard-branch.py in this job.
Does not run full validate_nomenclature, permission/gate QA, or M3 assembly.
"""
import ast
import copy
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / 'build/cli-construction/m3-retired-terms-consumption-rework-20261007-ae/job-01'
T = ROOT / 'build/cli-construction/m3-retired-owner-closure-20261007-t/job-02'
C = ROOT / 'build/cli-construction/m3-retired-terms-closure-counter-20261007-y/job-01'
A = ROOT / 'build/cli-construction/m3-retired-terms-closure-adjudicator-20261007-ab/job-01'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as np

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

inputs = {}
def tracked(path, scope='hash/structured verification; not a literary reread'):
    path = Path(path)
    b = path.read_bytes()
    inputs[path.relative_to(ROOT).as_posix()] = dict(sha256=sha(b), bytes=len(b), scope=scope)
    return b

def doc(path):
    return json.loads(tracked(path).decode('utf-8-sig'))

def event(path):
    with path.open('rb') as f:
        b = f.readline().rstrip(b'\r\n')
    d = json.loads(b)
    assert d['type'] == 'thread.started'
    return dict(path=path.relative_to(ROOT).as_posix(), line=1, event=d,
                record_sha256=sha(b), hash_scope='first record bytes excluding line ending; not whole mutable log')

result = {'scope': '14 TERM + 3 ENPR finite rework; no new literary or external research',
          'identity': event(JOB / 'stdout.jsonl'), 'producer_identity': event(P / 'stdout.jsonl')}
assert result['identity']['event']['thread_id'] == '01a1149b-410b-7de2-a5a5-7d90839178e6'
assert result['producer_identity']['event']['thread_id'] == '01a11485-875b-7ab0-abcd-25ae58cf0b18'
expected = {
    P/'handoff-locks.json':'90BC96B4A7CDAE0E02A8E63ADA3135DE8EB41A9DE413995C06DB9D7C355A57AF',
    P/'producer.md':'1DB71555719AB5B0477FB66905851AB6A45738D936509C33F4F085D445D55BC7',
    P/'terms-status-candidate.tsv':'7CCA4E3D7BD2B484B726FD0A204C765C1D52E60B8962F108E8ED04AD83A6F9DB',
    P/'enpr-status-candidate.tsv':'FEA3236499F26FD4E855EE9762367D1D312B617A651658CF4B60AFD7CEC611BA',
    P/'targeted-qa.md':'C6027654FAB64EC636D4E52A4D9581B5C76C02EFC695BB32B92CE2674AFFC81A',
    ROOT/'scripts/novel_pipeline.py':'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A',
}
for path, expected_hash in expected.items():
    assert sha(tracked(path)) == expected_hash, str(path)
handoff = doc(P/'handoff-locks.json')
checks = []
for group in ('inputs','outputs'):
    for row in handoff[group]:
        path = ROOT/row['path']
        if path == P/'request.json':
            actual = sha(path.read_bytes())  # observed mutable file, excluded from frozen inputs
        else:
            actual = sha(tracked(path))
        checks.append(dict(group=group,path=row['path'],expected=row['sha256'],actual=actual,match=actual==row['sha256']))
drift = [r for r in checks if not r['match']]
assert len(drift)==1 and drift[0]['path'].endswith('/request.json')
assert drift[0]['expected']=='95C9115F6EB49246538549B5D2E5127A92C76DE9BA9664F212279FB155438D27'
assert drift[0]['actual']=='74C3A98E0910CBE107A47AB36CDFE703AC26775F85657AD7E6625CB8A3B079B8'
req = json.loads((P/'request.json').read_text(encoding='utf-8-sig'))
assert req['status']=='completed' and req['exit_code']==0
assert req['task_id']==result['producer_identity']['event']['thread_id']
result_hash = sha((P/'result.md').read_bytes())
assert result_hash.lower()==req['result_sha256'].lower()
result['producer_locks'] = dict(input_count=52,input_matches=51,output_count=4,output_matches=4,checks=checks)
result['host_lifecycle'] = dict(observed_request_sha256=drift[0]['actual'],locked_request_sha256=drift[0]['expected'],
    status=req['status'],exit_code=req['exit_code'],started_at=req['started_at'],finished_at=req['finished_at'],
    result_sha256=result_hash,result_hash_matches=True,
    interpretation='Host completion metadata changed after P freeze; request and result are observations, not frozen inputs or identity authority.')
assert result['producer_identity']['record_sha256']==handoff['task_id_source']['record_sha256']
# Read the already-emitted initial request observation, locking only that event record.
initial_observation=None
with (P/'stdout.jsonl').open('rb') as log:
    for number,raw in enumerate(log,1):
        record=json.loads(raw)
        out=record.get('item',{}).get('aggregated_output','').replace('\r','')
        marker='{\n  "status": "running"'
        if marker in out:
            initial,used=json.JSONDecoder().raw_decode(out[out.index(marker):])
            initial_observation=dict(path=(P/'stdout.jsonl').relative_to(ROOT).as_posix(),line=number,
                record_sha256=sha(raw.rstrip(b'\r\n')),hash_scope='one emitted JSON record; not whole mutable stdout')
            break
assert initial_observation and initial['task_id'] is None
changed={k:{'before':initial.get(k),'after':req.get(k)} for k in sorted(set(initial)|set(req)) if initial.get(k)!=req.get(k)}
assert set(changed)=={'status','task_id','usage','exit_code','result_sha256','finished_at','elapsed_seconds'}
initial_serialized=(json.dumps(initial,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode('utf-8')
assert sha(initial_serialized)==drift[0]['expected']
result['host_lifecycle'].update(initial_stdout_observation=initial_observation,changed_fields=changed,
    initial_request_reconstructed_sha256=sha(initial_serialized),
    initial_request_reconstructed_matches_locked=sha(initial_serialized)==drift[0]['expected'])

# Lock direct read evidence and the existing permission evidence; do not revalidate the unchanged M2 corpus.
for path in [ROOT/'AGENTS.md', ROOT/'data/cli-construction/m3-retired-terms-consumption-rework-20261007.txt',
             JOB/'prompt.txt',
             ROOT/'data/nomenclature/discovery/m3-retired-entities-consumption-20261007.adjudication.md',
             ROOT/'scripts/pipeline_governance.py',ROOT/'scripts/m2_recall_projection.py',ROOT/'scripts/m3_m2_validation_reuse.py']:
    tracked(path)
old_c_locks=doc(C/'handoff-locks.json')
permission=doc(C/'consumption-details.json')
assert permission['standard_english_permission'] is True
entry=next(x for x in old_c_locks['outputs'] if x['path'].endswith('/consumption-details.json'))
assert sha(tracked(C/'consumption-details.json'))==entry['sha256']
for rel,h in permission['direct_input_sha256'].items():
    assert sha(tracked(ROOT/rel))==h,rel
registry=np._read_exact_tsv_rows(ROOT/'data/governance/task-receipts.tsv',np.TASK_RECEIPT_HEADER,label='official registry')
for r in permission['current_project_receipts']:
    assert next(x for x in registry if x['receipt_id']==r['receipt_id'])==r
assert np.ROOT==ROOT and np.M2_NOMENCLATURE_SNAPSHOT_PATH==ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json'
assert np.TASK_RECEIPTS_PATH==ROOT/'data/governance/task-receipts.tsv'
result['english_permission'] = dict(value=True,mode='inherited actual standard-function evidence, not rerun',
    evidence=entry,bindings_unchanged=True,receipt_ids=[r['receipt_id'] for r in permission['current_project_receipts']],
    module_root=str(np.ROOT),full_english_qa=False)

errors=[]
table_names=('items','forms','chinese-origins','english-precedents','rendering-candidates','name-analysis','dossiers')
tables={name:np._load_nomenclature_table(name,errors,nomenclature_dir=ROOT/'data/nomenclature') for name in table_names}
assert not errors,errors
items=np._unique_nomenclature_ids(tables['items'],table_name='items',id_field='item_id',pattern=r'NOM-[0-9]{6}',errors=errors)
tb={name:np._read_exact_tsv_rows(ROOT/f'data/termbase/{name}.tsv',header,label=name)
    for name,header in np.TERMBASE_TABLE_SCHEMAS.items()}
sources={r['source_id']:r for r in np._read_exact_tsv_rows(ROOT/'data/research/sources.tsv',np.RESEARCH_SOURCE_HEADER,label='sources')}
term_candidate=np._read_exact_tsv_rows(P/'terms-status-candidate.tsv',np.TERMBASE_TABLE_SCHEMAS['terms'],label='14 TERM candidates')
enpr_candidate=np._read_exact_tsv_rows(P/'enpr-status-candidate.tsv',np.NOMENCLATURE_TABLE_SCHEMAS['english-precedents'],label='3 ENPR candidates')
assert (P/'terms-status-candidate.tsv').read_bytes()==(T/'terms-status-candidate.tsv').read_bytes()
assert len(term_candidate)==14 and len(enpr_candidate)==3
assert not (P/'forms-candidate.tsv').exists()
clean=lambda r:{k:v for k,v in r.items() if k!='_line_number'}
diffs=[]
for name,key,candidates,before_rows,old_status in (
    ('terms','term_id',term_candidate,tb['terms'],'approved'),
    ('english-precedents','precedent_id',enpr_candidate,tables['english-precedents'],'verified')):
    lookup={r[key]:r for r in before_rows}
    assert len({r[key] for r in candidates})==len(candidates)
    for row in candidates:
        before=clean(lookup[row[key]])
        changed={k:{'before':before[k],'after':row[k]} for k in before if before[k]!=row[k]}
        assert changed=={'status':{'before':old_status,'after':'deprecated'}},changed
        diffs.append(dict(table=name,id=row[key],changes=changed,preserved_fields=[k for k in row if k!='status']))
result['precise_differences']=diffs
assert {r['precedent_id'] for r in enpr_candidate}=={'ENPR-000358','ENPR-000359','ENPR-000360'}
assert all(r['item_id']=='NOM-000289' for r in enpr_candidate)
assert all(r['status'] in np.TERMBASE_STATUSES for r in term_candidate)

# Execute exactly the original complete ENPR loop and its domain assignment.
source=(ROOT/'scripts/novel_pipeline.py').read_text(encoding='utf-8')
tree=ast.parse(source)
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate_nomenclature')
loop=next(n for n in fn.body if isinstance(n,ast.For) and ast.unparse(n.iter)=="tables['english-precedents']")
domains=next(n for n in fn.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='precedent_domains' for t in n.targets))
branch_source='\n'.join(source.splitlines()[domains.lineno-1:loop.end_lineno])+'\n'
# The verbatim source is saved for inspection; AST location semantics are unchanged.
(JOB/'enpr-standard-branch.py').write_text(branch_source,encoding='utf-8',newline='\n')
branch_code=compile(ast.Module(body=[domains,loop],type_ignores=[]),str(ROOT/'scripts/novel_pipeline.py'),'exec')
def consume(rows):
    env=dict(vars(np))
    env.update(tables={'english-precedents':rows},item_owners=items,errors=[],
               research_source_metadata=sources,known_research_sources=set(sources),
               qualified_professional_research=Counter(),attested_professional_precedents=Counter())
    np._unique_nomenclature_ids(rows,table_name='english-precedents',id_field='precedent_id',pattern=r'ENPR-[0-9]{6}',errors=env['errors'])
    exec(branch_code,env)
    return dict(errors=env['errors'],qualified=dict(env['qualified_professional_research']),attested=dict(env['attested_professional_precedents']))
before_enpr=[r for r in tables['english-precedents'] if r['precedent_id'] in {x['precedent_id'] for x in enpr_candidate}]
after_enpr=[{**r,'_line_number':next(x['_line_number'] for x in before_enpr if x['precedent_id']==r['precedent_id'])} for r in enpr_candidate]
before_branch,after_branch=consume(before_enpr),consume(after_enpr)
assert len(before_branch['errors'])==3 and all('requires completed Chinese research' in e for e in before_branch['errors'])
assert not after_branch['errors'] and not after_branch['qualified'] and not after_branch['attested']
result['standard_enpr_branch']=dict(source_lines=[domains.lineno,loop.end_lineno],source_sha256=sha(branch_source.encode()),
    method='compiled original AST complete ENPR loop + exact domain assignment; original schema loader and unique-ID validator',
    before=before_branch,after=after_branch,full_validate_nomenclature_run=False)

retired_nums=[147,222,223,227,277,289,560,746,968,1004,1084,1189,1199,1240]
target_nums=[1758,235,215,233,2868,188,1062,952,1005,1051,1289]
retired=[f'NOM-{n:06}' for n in retired_nums]
targets=[f'NOM-{n:06}' for n in target_nums]
assert all(items[x]['research_status']=='deprecated' and not items[x]['canonical_owner_id'] for x in retired)
assert all(items[x]['research_status']!='deprecated' for x in targets)
after_tables={**tables,'english-precedents':[{**r,'status':'deprecated'} if r['precedent_id'] in {x['precedent_id'] for x in enpr_candidate} else r for r in tables['english-precedents']]}
after_tb={**tb,'terms':[{**r,'status':'deprecated'} if r['term_id'] in {x['term_id'] for x in term_candidate} else r for r in tb['terms']]}
projections=[]
for x in retired+targets+['NOM-000231','NOM-000232']:
    before=np.m3_item_promotion_projection(x,item_owners=items,termbase_tables=tb)
    after=np.m3_item_promotion_projection(x,item_owners=items,termbase_tables=after_tb)
    assert before==after
    if x in retired:
        assert all(not v for v in before.values())
    subjects={}
    for stage in ('M2','M3'):
        subjects[stage]={side:np.nomenclature_item_subject_sha256(x,stage,item_owners=items,tables=ts,
            research_source_metadata=sources,termbase_tables=tbs) for side,ts,tbs in [('before',tables,tb),('after',after_tables,after_tb)]}
        assert (subjects[stage]['before']!=subjects[stage]['after'])==(stage=='M3' and x=='NOM-000289')
    projections.append(dict(item_id=x,research_status=items[x]['research_status'],promotion=before,promotion_unchanged=True,subjects=subjects))
nom289=next(x for x in projections if x['item_id']=='NOM-000289')
assert nom289['subjects']['M2']['before']=='B38938E7678CD9EEBB0ACE1DD847B6D8DFBB55E34623389DFBD5EFF29C6D855D'
assert nom289['subjects']['M3']['before']=='030649344B021D599F0FC15FAFE63D207D6A7A12310A70746D4C48D3417BCC23'
assert nom289['subjects']['M3']['after']=='1AE6B5871A43BCF28CD15A9F4C22DE7E23649E73D2D0745CCCAA77F61ED78264'
result['scoped_projections']=projections
scoped={n:[clean(r) for r in tables[n] if r['item_id'] in retired] for n in ('english-precedents','rendering-candidates','dossiers','name-analysis')}
counts={n:dict(Counter(r['status'] for r in rows)) for n,rows in scoped.items()}
assert counts=={'english-precedents':{'excluded':13,'verified':3},'rendering-candidates':{'shortlisted':14,'rejected':15},'dossiers':{'superseded':47},'name-analysis':{}}
source_ids=[r['source_id'] for r in enpr_candidate]
shared={s:sum(r['source_id']==s and r['item_id']!='NOM-000289' and r['status']=='verified' for r in tables['english-precedents']) for s in source_ids}
assert list(shared.values())==[11,11,2]
form_nums=[178,164,62,63,60,61,144,145,416,245,246,64,522,523,534,190,28,29]
related_forms=[clean(r) for r in tables['forms'] if r['form_id'] in {f'FORM-{n:06}' for n in form_nums}]
assert len(related_forms)==18
lookup={r['form_id']:r for r in related_forms}
assert lookup['FORM-000064']['item_id']=='NOM-001240'
assert all(lookup[f'FORM-{n:06}']['item_id']=='NOM-001062' for n in (245,246,416))
result['unchanged_history']=dict(counts=counts,records=scoped,shared_verified_counts=shared,
    source_records=[sources[s] for s in source_ids],related_forms=related_forms,no_form_candidate=True,
    forms_sha256=sha(tracked(ROOT/'data/nomenclature/forms.tsv')))
snapshot=doc(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
assert sha(tracked(ROOT/'build/zh-critical.txt'))==snapshot['source_critical_sha256']
result['m2_projection']=dict(value=snapshot['chinese_projection_sha256'],mode='inherited accepted global projection; not recomputed',
    evidence='Candidate changes only terms.status and english-precedents.status; all Chinese projection inputs and algorithm unchanged.',
    scoped_m2_subjects_independently_computed=27)
result['limits']=dict(full_english_qa_run=False,full_m3_assembly_run=False,m2_full_research_rerun=False,
    formal_files_written=False,subject_or_receipt_issued=False,external_research=False)
# Ensure read inputs stayed fixed while verification ran. Mutable request/stdout/result are deliberately excluded.
for rel,entry in inputs.items():
    assert sha((ROOT/rel).read_bytes())==entry['sha256'],rel
result['inputs']=[dict(path=rel,**entry) for rel,entry in sorted(inputs.items())]
result['status']='all scoped assertions passed; independent C judgment remains in counter-review.md'
(JOB/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(dict(status=result['status'],input_locks=len(inputs),term_rows=14,enpr_rows=3,
    original_branch_errors=len(before_branch['errors']),candidate_branch_errors=len(after_branch['errors']),
    nom289_subjects=nom289['subjects'],permission='true inherited; direct current bindings checked'),ensure_ascii=False,indent=2))
