import json,hashlib
from pathlib import Path
ROOT=Path('.');JOB=Path(__file__).resolve().parent
identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())['thread_id']
assert identity=='01a1344b-4629-7b92-9cc5-2f7a80b59fc5'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def get(p):return json.loads(p.read_text(encoding='utf-8-sig'))
out=JOB/'output-locks.json'
assert not out.exists(),'Frozen delivery already exists; do not rewrite.'
inputs=get(JOB/'audit/recovery-read-locks.json')['files'];baseline={}
for r in inputs:
    p=ROOT/r['path']
    if not p.is_relative_to(JOB):baseline[r['path']]=r
for line in (JOB/'reading-log.jsonl').read_text(encoding='utf-8').splitlines():
    r=json.loads(line);p=ROOT/r['path']
    if not p.is_relative_to(JOB):baseline[r['path']]={'path':r['path'],'sha256':r['sha256'],'bytes':p.stat().st_size}
extra={
'AGENTS.md':None,
'build/cli-construction/m3-final-delivery-two-scopes-sol-20261013/job-02/REPORT.md':None,
'build/native-construction/m3-final-delivery-verification-sol-20261013/end-to-end-delivery-20261013/abilities-v1/REPORT.md':'D9301F14EED4E8F17FAC61A6B210B19E38ED91111F3CF2FDEF35553146FF772B',
'build/native-construction/m3-final-delivery-verification-sol-20261013/end-to-end-delivery-20261013/abilities-v1/output-locks.json':'B08666770FFF0A86F0AD4673110C64FE9B272D7A56937BBBC079F4516A9D6B17',
'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013-adjudication/adjudication.json':'206E33F43C09DE18CE66B43D6195C94DF006B3B51CAB538E12483F8819F2DF9D'}
for name,expected in extra.items():
    p=ROOT/name;s=sha(p);assert expected is None or s==expected,(name,'source drift')
    baseline[name]={'path':name,'sha256':s,'bytes':p.stat().st_size}
errors=[]
for r in baseline.values():
    if sha(ROOT/r['path'])!=r['sha256']:errors.append(r['path'])
assert not errors,errors
old=get(JOB/'audit/old-evidence-inheritance.json');actual=get(JOB/'audit/actual-P-differences.json');cc=get(JOB/'audit/all-current-change-authorities.json');archive=get(JOB/'audit/complete-direct-archive-checks.json');cult=get(JOB/'audit/culture-bounded-168-archive-checks.json');n4=get(JOB/'audit/exact-47-N4-representation-checks.json');retired=get(JOB/'audit/retired-actual-destinations.json')
assert not old['input_changes']
assert len(actual)==8 and all(r['item_records_equal'] for r in actual)
assert len(cc['covered'])==3986 and not cc['unexplained']
assert len(archive)==73 and all(r['all_copies_exact'] for r in archive)
assert len(cult)==168 and all(r['all_exact'] for r in cult)
assert len(n4)==47 and all(r['n4_after_exact'] for r in n4)
assert len(retired)==12 and all(r['no_selected_retired_row'] for r in retired)
assert len(get(JOB/'audit/item-transfer-coverage.json'))==1641
local=get(JOB/'handoff-abilities-open-v1/output-locks.json')
for r in local['files']:assert sha(JOB/r['path'])==r['sha256']
(JOB/'input-locks.json').write_text(json.dumps({'task_id':identity,'files':sorted(baseline.values(),key=lambda r:r['path']),'note':'Exact external inputs. Local navigation/work-view read records are not input dependencies; source reasoning read scopes remain in reading-log and final report.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
summary={'task_id':identity,'scope':'B 8 packages/1641 active/12 retired','old_input_hash_changes':0,'actual_P_item_records_equal':8,'raw_to_current_changes_source_traced':3986,'unexplained_current_changes':0,'0079_inner_field_operations':542,'0079_changed_records':365,'direct_archive_references':73,'culture_bounded_components':168,'exact_N4_representations':47,'retired_current_destinations':12,'formal_installation_checked':False,'literary_acceptance_claimed':False,'remaining':'Actual ABILITIES original-P repair and true successor C/A; remaining real final C/A and actual installation delta when accurately handed over.','not_newly_read':'All original P/C whole-book material, AF851, 9666 assignments, all716 historical files. Untouched effective judgments and specifically inherited independent transfer reports retain their original ownership.'}
(JOB/'verification-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
excluded={'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md','output-locks.json'}
files=[]
for p in sorted(JOB.rglob('*')):
    if p.is_file() and p.name not in excluded and not p.name.endswith('.tmp') and '__pycache__' not in p.parts:
        files.append({'path':p.relative_to(JOB).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size})
out.write_text(json.dumps({'task_id':identity,'state':'frozen bounded verification delivery; no acceptance or installation','files':files},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'task_id':identity,'input_files':len(baseline),'output_files':len(files),'output_lock_sha256':sha(out),'state':'frozen','ABILITIES':'3 A-ordered repairs remain open'},ensure_ascii=False))
