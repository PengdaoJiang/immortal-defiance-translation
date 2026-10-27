"""One-time local C freeze. No writes outside this job and no formal receipt issuance."""
import sys
sys.dont_write_bytecode=True
import json,hashlib,datetime,collections
from review_tools import ROOT,JOB,P,CB,read,sha

TASK='01a11632-d627-70c3-ad2e-8ec63762c807'

def digest(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()

def dump(name,v):
    (JOB/name).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    if (JOB/'handoff-locks.json').exists():raise SystemExit('Already frozen; no edits permitted')
    checks=[]
    def check(label,condition,detail=None):checks.append({'check':label,'pass':bool(condition),'detail':detail})
    manifest=read(JOB/'input-locks.json')
    for x in manifest['inputs']:check('input unchanged at freeze',sha(ROOT/x['path'])==x['sha256'],x['path'])
    identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    check('C first thread.started identity',identity=={'type':'thread.started','thread_id':TASK})
    pr=read(P/'use-bindings.json'); cr=read(JOB/'use-review.json')['uses']
    check('212 C records',len(cr)==len(pr)==212)
    for i,(a,b) in enumerate(zip(pr,cr)):
        check('per-use C references exact P',b['producer_array_index']==i and b['producer_record_sha256']==digest(a) and b['anchor']==a['anchor'] and b['span_0_based']==a['span_0_based'] and b['producer_new']==a['new'] and b['inherited_limit_to_retain']==a['limit'] and bool(b['C_reason']),i)
    pd=read(P/'precise-delta.json')['operations'];cd=read(JOB/'delta-review.json')['operations']
    check('8 C operation records',len(cd)==len(pd)==8)
    for i,(a,b) in enumerate(zip(pd,cd)):check('per-delta C references exact P',b['producer_operation_sha256']==digest(a) and b['change_spans']==a['change_spans'] and b['new']==a['new'] and bool(b['C_reason']),i)
    qa=read(JOB/'qa-report.json')
    check('finite QA completed',qa['counts']['checks']==2266 and qa['counts']['failures']==0)
    register=read(JOB/'reading-register.json')
    check('C reading distinct accounting',register['matching_paragraphs']==186 and register['window_paragraphs']==167 and register['additional_to_matching']==111 and register['unique_paragraphs']==297 and len(register['paragraphs'])==297)
    check('209 positive two unresolved one exclusion',dict(collections.Counter(x['C_recommendation'] for x in cr))=={'support-local-rendering':209,'retain-unresolved-interface-only':2,'support-cross-word-exclusion':1})
    finding=read(JOB/'findings.json')
    check('no A signature / no required P rework',finding['role']=='counter-reviewer' and finding['mandatory_rework']==[] and finding['adjudication_status'].startswith('not-issued'))
    failures=[x for x in checks if not x['pass']]
    if failures:
        print(json.dumps(failures,ensure_ascii=False));raise SystemExit('Freeze refused due to failed finite final check')
    dump('final-verification.json',{'reviewer_task_id':TASK,'checks':len(checks),'failures':0,'details':checks,'scope':'Final identity/input/own-index checks only; no future bytes, source modification, literary acceptance or project QA certified.'})
    files=['counter-review.md','sources-review.md','reading-scope.md','handoff.md','identity-evidence.json','input-locks.json','delta-review.json','use-review.json','reading-register.json','qa-report.json','findings.json','review_tools.py','prepare_review.py','freeze_review.py','final-verification.json']
    outputs=[{'path':(JOB/f).relative_to(ROOT).as_posix(),'sha256':sha(JOB/f),'bytes':(JOB/f).stat().st_size} for f in files]
    lock={
      'reviewer_task_id':TASK,'identity_source':'own host stdout.jsonl first thread.started, not owner/environment ID','identity_event':identity,
      'role':'counter-reviewer','stage':'M3','context_policy':'isolated-context','status':'completed and frozen independent bilingual C; not accepted; no A signature',
      'frozen_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds'),
      'reviewed_producer':{'task_id':'01a1161c-b448-7dc0-a222-1cd94c6b4898','handoff_path':(P/'handoff-locks.json').relative_to(ROOT).as_posix(),'handoff_sha256':manifest['direct_P_handoff_sha256'],'producer_sha256':sha(P/'producer.md'),'precise_delta_sha256':sha(P/'precise-delta.json'),'use_bindings_sha256':sha(P/'use-bindings.json')},
      'supplemental_frozen_C':{'task_id':'01a11607-50b7-7f92-8895-d5b36e00b858','handoff_path':(CB/'handoff-locks.json').relative_to(ROOT).as_posix(),'handoff_sha256':manifest['supplemental_CB_handoff_sha256'],'consumed_scope':'Grand Diviner direct opinions/source limits only; no Nine Suns/Jigu adjudication'},
      'current_binding':manifest['fixed_versions'],
      'input_manifest':{'path':(JOB/'input-locks.json').relative_to(ROOT).as_posix(),'sha256':sha(JOB/'input-locks.json'),'files':len(manifest['inputs'])},
      'outputs':outputs,
      'literary_recommendation':'Adopt Changzun Council and the Grand Diviner dependent combinations, all eight CE limited-substring overlays and the source-specific use policies. No required P rework. Two 掌尊会 uses remain unresolved literal interfaces; cross-word 云落 excluded.',
      'counts':{'CE_operations':8,'carrier_records':28,'use_records':212,'positive_naming_or_grammar_routes':209,'unresolved_palm_surfaces':2,'cross_word_exclusions':1,'institution_full_occurrences':92,'complete_institution_office_spans':9,'other_dasi_spans':97,'bare_Yunluo':19,'interrupted_Changzun':1,'AY_anchor_routes':87,'BX_span_routes':106,'BX_operations_retained':54},
      'finite_QA':{'checks':2266,'failures':0,'final_freeze_checks':len(checks),'final_freeze_failures':0,'scope':'Read-only input, source/span, coverage, substring and protection verification; not literary proof, full-project validation or future candidate certification.'},
      'actual_new_Chinese_reading':{'matching_paragraphs':186,'continuous_windows':22,'window_paragraphs':167,'additional_paragraphs':111,'unique_paragraphs':297},
      'reading_limit':'reading-scope.md separates actual new reading, inherited full-package work and hash-only dependencies; no new external visits.',
      'formal_subject':'No formal subject, candidate projection or receipt allocated/certified. Lock binds only the actual local C artifacts.',
      'authority_limit':'Only this job written. No source/root formal tables/receipts/old locks/host files modified. No helper spawning, A/accepted/M3 gate signature, M4/TP5/pilot/full translation, publication or push.',
      'freeze_rule':'Stop after this lock; no output edits. Host-maintained prompt/request/stdout/stderr/result and temporary host files are excluded.',
      'next':'A qualified real third task reads the locked P/C and explicitly adjudicates; substring assembly must preserve unrelated already-adjudicated changes.'}
    dump('handoff-locks.json',lock)
    # Read-only self-verification after writing the final lock; no subsequent authored writes.
    frozen=read(JOB/'handoff-locks.json')
    assert all(sha(ROOT/a['path'])==a['sha256'] for a in frozen['outputs'])
    print(json.dumps({'frozen':True,'task_id':TASK,'handoff_sha256':sha(JOB/'handoff-locks.json'),'outputs':len(outputs),'final_checks':len(checks),'failures':0},ensure_ascii=False))

if __name__=='__main__':main()
