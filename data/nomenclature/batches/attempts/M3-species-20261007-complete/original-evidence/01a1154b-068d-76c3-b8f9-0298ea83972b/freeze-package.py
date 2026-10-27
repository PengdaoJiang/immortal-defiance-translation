"""One-time local P package lock. No root/old/host writes; not an acceptance tool."""
import hashlib,json,pathlib
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
OLD=ROOT/'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02'
TASK='01a1154b-068d-76c3-b8f9-0298ea83972b'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def ref(p):return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}
def write(p,obj):
    with p.open('x',encoding='utf-8') as f:f.write(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
subject_path=JOB/'production-subject.json';locks_path=JOB/'handoff-locks.json'
if subject_path.exists() or locks_path.exists():raise SystemExit('already frozen: refuse overwrite')
report=json.loads((JOB/'verification.json').read_text(encoding='utf-8'))
assert report['all_mechanical_checks_pass']
first=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])
assert first=={'type':'thread.started','thread_id':TASK}
inputs=json.loads((OLD/'inputs/input-locks.json').read_text(encoding='utf-8'))
for r in inputs:assert sha(ROOT/r['path'])==r['sha256'],r['path']
items=json.loads((OLD/'inputs/items.json').read_text(encoding='utf-8'))
forms=json.loads((OLD/'inputs/forms.json').read_text(encoding='utf-8'))
old_names=['species-production.md','naming-decisions.md','english-evidence.md','use-map.jsonl']
current_names=['species-production.md','naming-decisions-final.md','use-map.jsonl','supplement-use-map.jsonl','context-use-map.jsonl','supplement-beasts.jsonl','supplement-plants-spirits.jsonl','supplement-headings-paratext.jsonl']
subject={'producer_task_id':TASK,'inherited_producer_task_id':'01a11480-8300-72c0-8663-34fd066c3cb8','status':'complete_producer_package_frozen_for_independent_bilingual_counter_review','accepted':False,'scope_item_ids':[r['item_id'] for r in items],'scope_form_ids':[r['form_id'] for r in forms],'consumption_order':['inherited naming-decisions table plus inherited species-production and english-evidence','current species-production scene additions override inherited process choices','current naming-decisions-final explicit choices override any conflicting prior choice'],'fixed_root_inputs':inputs,'inherited_artifacts':[ref(OLD/n) for n in old_names],'inherited_fixed_navigation_inputs':[ref(p) for p in sorted((OLD/'inputs').iterdir()) if p.is_file()],'current_artifacts':[ref(JOB/n) for n in current_names],'counts':report['counts'],'limitations':'Chinese ambiguities and preferred readings are explicit P proposals, not authorized source changes. No C/A, formal receipt, installation or acceptance is asserted. Prior reading credit remains with the prior P.'}
write(subject_path,subject)
tools=['read-local.py','record-local.py','supplement-reader.py','navigation-final.py','record-contexts.py','verify-package.py','freeze-package.py']
locks={'producer_task_id':TASK,'status':'frozen','accepted':False,'review_subject':ref(subject_path),'handoff':ref(JOB/'handoff.md'),'verification':ref(JOB/'verification.json'),'local_read_and_verification_tools':[ref(JOB/n) for n in tools],'authority_documents':[ref(ROOT/'AGENTS.md'),ref(ROOT/'data/cli-construction/m3-species-complete-producer-20261007.txt')],'excluded_host_files':['prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'],'note':'Lock applies to the exact inherited dependencies and current effective P package. Do not edit frozen files; a future rework must use new artifacts and a new review chain.'}
write(locks_path,locks)
print(json.dumps({'subject_sha256':sha(subject_path),'handoff_sha256':sha(JOB/'handoff.md'),'locks_sha256':sha(locks_path),'status':'frozen P; not accepted'},ensure_ascii=False,indent=2))
