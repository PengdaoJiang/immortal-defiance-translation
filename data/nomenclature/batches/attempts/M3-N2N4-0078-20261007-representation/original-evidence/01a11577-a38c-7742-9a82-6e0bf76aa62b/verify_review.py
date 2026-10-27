"""Independent finite C checks of locked bytes. No assembler or gate calls."""
import collections
import copy
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
BASE = ROOT/'build/cli-construction'
P = BASE/'m3-ready-literary-closures-20261007-bd/job-03'
ATJOB = BASE/'m3-0078-confirmed-delta-materialization-20261007-at/job-01'
AT = ATJOB/'packages/0078'
AO = BASE/'m3-projected-producer-confirmation-20261007-ao/job-01'
N = BASE/'m3-reviewed-representation-20261007-n/job-01'
V = BASE/'m3-reviewed-formal-projection-20261007-v/job-01'
def read(p): return json.loads(p.read_text('utf-8-sig'))
def jl(p): return [json.loads(s) for s in p.read_text('utf-8-sig').splitlines()]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def event(p):
    for line in p.read_text('utf-8-sig').splitlines():
        try: x=json.loads(line)
        except ValueError: continue
        if x.get('type')=='thread.started': return x,line
    raise ValueError('No thread.started identity evidence')
identity,identity_line=event(JOB/'stdout.jsonl')
producer_identity,_=event(P/'stdout.jsonl')
checks=[]
def check(name,condition,details=None):
    checks.append({'check':name,'ok':bool(condition),'details':details})

locks=[]
def lock(p,expected,scope):
    actual=sha(p)
    row={'path':p.relative_to(ROOT).as_posix(),'expected_sha256':expected,'actual_sha256':actual,'matches':actual==expected,'bytes':p.stat().st_size,'scope':scope}
    locks.append(row)
    return row
lock(P/'handoff-locks.json','93FDA71A6134776189B8E9A6C1742CDAFD4BA8AB6FBE60A411DDE2BA706230E1','dispatched immediate P handoff')
lock(P/'producer.md','6035F159596D2435E4D098EA8D00E894191294AE43A31926AD0EB096F5E7D0A0','dispatched immediate P dossier')
handoff=read(P/'handoff-locks.json')
for row in handoff['inputs']: lock(ROOT/row['path'],row['sha256'],'immediate P input reference; hash only unless reading-notes states read')
for row in handoff['outputs']: lock(P/row['path'],row['sha256'],'immediate P output reference')
check('all immediate P locks',all(x['matches'] for x in locks),len(locks))
check('distinct real P/C identities',identity['thread_id']!=producer_identity['thread_id'] and producer_identity['thread_id']==handoff['producer_task_id'],{'C':identity['thread_id'],'P':producer_identity['thread_id']})
candidate=read(AT/'producer-candidate.json')
check('subject is exact dispatched stored subject',candidate['subject_sha256']=='CE3B438A8A026714BA7939DECF68AD541F115BF5775FBD4B6C6D2998AF823EE5','No standard subject recomputation in this C')
check('no formal acceptance or receipt',candidate['formal_acceptance'] is False and candidate['formal_receipt'] is None)
uses=jl(AT/'effective-uses.jsonl')
olduses=jl(N/'effective-uses.jsonl')
newbytes=(AT/'effective-uses.jsonl').read_bytes().splitlines(keepends=True)
oldbytes=(N/'effective-uses.jsonl').read_bytes().splitlines(keepends=True)
changed=[i for i,(a,b) in enumerate(zip(oldbytes,newbytes),1) if a!=b]
check('exact use file change set',len(uses)==len(olduses)==2041 and changed==[118,137,140,187,215,1167],changed)
check('all current English strings retained',all(a['english_surface_proposal']==b['english_surface_proposal'] for a,b in zip(olduses,uses)))
delta=read(AO/'precise-delta.json')
for d in delta['use_field_updates']:
    sel=d['selector']; i=sel['line_1based']; old=olduses[i-1]; current=uses[i-1]
    check('use selector '+str(i),all(old.get(k)==v for k,v in sel.items() if k!='line_1based'))
    check('use before '+str(i),all(old.get(k)==v for k,v in d['assert_before'].items()))
    expected=copy.deepcopy(old); expected.update(d['set'])
    for k in d['remove_fields']: expected.pop(k,None)
    check('use exact full after '+str(i),expected==current and current['english_surface_proposal']==d['unchanged_english'])
line_diffs=jl(AT/'effective-use-line-diff.jsonl')
check('six stored use differences bind before and after',len(line_diffs)==6 and all(r['before']==olduses[r['line_1based']-1] and r['after']==uses[r['line_1based']-1] for r in line_diffs))
oldrows=(V/'packages/0078/row-diff.jsonl').read_bytes().splitlines(keepends=True)
rowsbytes=(AT/'row-diff.jsonl').read_bytes().splitlines(keepends=True)
rows=jl(AT/'row-diff.jsonl')
check('84 old row-diff byte lines retained plus 12',len(oldrows)==84 and len(rows)==96 and rowsbytes[:84]==oldrows)
tables={}
for d in delta['table_row_inserts']+delta['table_field_updates']:
    path=d['table']['path']
    if path not in tables:
        with (ROOT/path).open(encoding='utf-8-sig',newline='') as f: tables[path]=list(csv.DictReader(f,delimiter='\t'))
for d,r in zip(delta['table_row_inserts'],rows[84:89]):
    key=d['key']; prior=[x for x in tables[d['table']['path']] if all(x[k]==v for k,v in key.items())]
    check('insert '+next(iter(key.values())),not prior and r['operation']=='append' and r['after']==d['row'] and r['before'] is None)
    for sel in d['existing_use_selectors']:
        u=uses[sel['line_1based']-1]
        check('ENPR use '+str(sel['line_1based']),all(u.get(k)==v for k,v in sel.items() if k not in ['line_1based','english']) and u['english_surface_proposal']==sel['english'])
for d,r in zip(delta['table_field_updates'],rows[89:96]):
    key=d['key']; old=[x for x in tables[d['table']['path']] if all(x[k]==v for k,v in key.items())]
    expected=copy.deepcopy(old[0]); expected.update(d['set'])
    check('update '+next(iter(key.values())),len(old)==1 and r['operation']=='update' and r['before']==old[0] and all(old[0].get(k)==v for k,v in d['assert_before'].items()) and r['after']==expected)
counts=collections.Counter(u['item_id'] for u in uses)
items=candidate['item_records']
check('18 items + single interface',len(items)==18 and sum(counts[r['item_id']] for r in items)==2040 and counts['NOM-001080']==1 and len(counts)==19,dict(counts))
check('per-item selectors and English agree',all(r['n4_system_review']['positive_use_rows']==counts[r['item_id']] and r['selected_english']==r['n3_rendering_design']['selected_candidate_english']==r['locked_literary_record']['producer_english_choice'] for r in items))
check('all N item literary records equal by declared item selector',{r['item_id']:r for r in read(N/'items.json')['items']}=={r['item_id']:r['locked_literary_record'] for r in items},'Physical list order differs; item_id is the declared selector, not row position.')
oldcandidate=read(V/'packages/0078/producer-candidate.json')
check('unchanged original owner projections',all(a['canonical_owner_id']==b['canonical_owner_id'] and a['owner_projection']==b['owner_projection'] for a,b in zip(oldcandidate['item_records'],items)),'No certification of the separate ten-owner P/C chain')
spec=importlib.util.spec_from_file_location('locked_P_read_actual',P/'read_actual.py')
reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
groups=reader.use_groups(); covered=[i for _,nums in groups for i in nums]
check('311 reader groups cover every row once',len(groups)==311 and sorted(covered)==list(range(1,2042)),{'groups':len(groups),'rows':len(covered)})
group_map=[{'group':i,'lines_1based':nums,'item_id':json.loads(sig)['item_id']} for i,(sig,nums) in enumerate(groups,1)]
(JOB/'read-group-map.json').write_text(json.dumps(group_map,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
unresolved=jl(N/'unresolved-title-references.jsonl')
keys=lambda r:(r['paragraph_id'],r['source_span']['start'],r['source_span']['end'])
positivekeys={keys(u) for u in uses}
check('four titles remain unassigned and absent from positive same spans',len(unresolved)==4 and all(not r.get('item_id') and not r.get('english_surface_proposal') and keys(r) not in positivekeys for r in unresolved))
dispositions=jl(N/'effective-exclusion-dispositions.jsonl')
check('115 disposition records 114 excluded 1 reclassified',len(dispositions)==115 and sum(r['current_status']=='retained-screened-exclusion' for r in dispositions)==114 and sum(r['current_status']=='reclassified-positive-use' for r in dispositions)==1)
headings=jl(N/'chapter-title-adaptations.jsonl')
check('eight headings and fourteen context notes retained',len(headings)==8 and len(jl(N/'context-notes.jsonl'))==14)
manifest_path=ROOT/'build/manifests/paragraphs.jsonl'
paragraph=next(r for r in jl(manifest_path) if r['paragraph_id']=='SU-000848-P0022')
generated_lines=(ROOT/'build/zh-critical.txt').read_text('utf-8-sig').splitlines()
exact_lines=[i for i,s in enumerate(generated_lines,1) if s==paragraph['zh_critical']]
local_sha=hashlib.sha256(paragraph['zh_critical'].encode('utf-8')).hexdigest().upper()
local_use=uses[1267]
check('one targeted Nangong source paragraph',len(exact_lines)==1 and local_sha==paragraph['critical_sha256']==local_use['source_critical_sha256'] and paragraph['zh_critical'][local_use['source_span']['start']:local_use['source_span']['end']]=='南宫',{'paragraph_id':paragraph['paragraph_id'],'generated_line_numbers':exact_lines})
source_check={'paragraph_id':paragraph['paragraph_id'],'critical_sha256':paragraph['critical_sha256'],'manifest_path':manifest_path.relative_to(ROOT).as_posix(),'manifest_sha256':sha(manifest_path),'generated_text_path':'build/zh-critical.txt','generated_text_sha256':sha(ROOT/'build/zh-critical.txt'),'generated_line_numbers':exact_lines,'source_line_in_manifest':paragraph['source_line'],'source_line_limit':'Manifest source_line is not the generated-text line index. Exact generated text equality and paragraph digest are used.','zh_critical':paragraph['zh_critical'],'use_line_1based':1268,'current_use':local_use,'reason_for_targeted_read':'Old vocative classification versus current P/locked six tests identifying a self-reference.','C_judgment':'南宫 is the speaker naming himself while praising/challenging Wang Lin. Keep surname-only Nangong at this location; no Han and no vocative to Wang Lin. This confirms the existing P input_basis and six-test rule; old vocative labels have no authority to reverse it.','new_source_paragraphs_read':1,'new_external_accesses':0}
(JOB/'source-check.json').write_text(json.dumps(source_check,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
legacy=read(ATJOB/'handoff-locks.json')
legacy_locks=[]
for section in ['inputs','outputs']:
    for row in legacy[section]:
        path=ROOT/row['path']
        actual=sha(path)
        legacy_locks.append({'section':section,'path':row['path'],'expected':row['sha256'],'actual':actual,'matches':actual==row['sha256']})
legacy_bad=[x for x in legacy_locks if not x['matches']]
check('known legacy mismatches remain explicit',len(legacy_locks)==49 and len(legacy_bad)==2 and all(x['path'].endswith('/materialize_0078.py') for x in legacy_bad),legacy_bad)
report={'counter_reviewer_task_id':identity['thread_id'],'producer_task_id':producer_identity['thread_id'],'identity_event':identity,'exact_identity_event_line':identity_line,'subject_sha256':candidate['subject_sha256'],'result':'finite checks passed' if all(c['ok'] for c in checks) else 'finite checks have failures','checks':checks,'input_locks':locks,'legacy_references_checked':len(legacy_locks),'legacy_mismatches':legacy_bad,'limits':['Mechanical comparisons only; literary reasoning in counter-review.md.','No gate, subject recomputation, generator execution, reconstruction, table installation or new receipt.','No new source paragraph or external-source reading inferred from these checks.','Two legacy generator locks fail; generating source bytes and reproducibility remain unresolved.','No approval of ten-owner parallel work or future output bytes.'],'formal_acceptance':False,'formal_receipt':None}
(JOB/'limited-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':report['result'],'checks':len(checks),'failures':[c for c in checks if not c['ok']],'P_reference_locks':len(locks),'legacy_reference_matches':len(legacy_locks)-len(legacy_bad),'legacy_reference_total':len(legacy_locks)},ensure_ascii=False))
