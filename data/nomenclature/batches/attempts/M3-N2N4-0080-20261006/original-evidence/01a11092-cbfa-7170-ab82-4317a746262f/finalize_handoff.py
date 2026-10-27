"""Freeze this independent C's already-authored review. Writes only its own job."""
import review_audit as a
import json,csv,datetime

handoff=a.JOB/'handoff-locks.json'
if handoff.exists():
    raise SystemExit('Already frozen; do not overwrite this handoff or its output artifacts.')
identity=json.loads((a.JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])
assert identity=={'type':'thread.started','thread_id':'01a11092-cbfa-7170-ab82-4317a746262f'}
v=a.readj(a.JOB/'input-verification.json')
inputs=[]
for r in v['checks']:
    actual=a.sha(a.ROOT/r['path'])
    assert actual==r['sha256'],r['path']
    inputs.append({'path':r['path'],'sha256':actual})
inputs.append({'path':'AGENTS.md','sha256':a.sha(a.ROOT/'AGENTS.md')})
items=list(csv.DictReader((a.JOB/'item-review.tsv').open(encoding='utf-8'),delimiter='\t'))
assert len(items)==280 and {r['item_id'] for r in items}==set(a.BY)
cases=a.rows(a.JOB/'review-cases.jsonl');assert len(cases)==24
ps=a.corpus();scope=a.readj(a.JOB/'reading-scope.json')
assert len(scope['body_paragraphs'])==scope['new_read_unique_body_paragraphs']==740
for r in scope['body_paragraphs']:assert ps[r['anchor']]['critical_sha256']==r['critical_sha256']
for r in cases:
    assert set(r['item_ids'])<=set(a.BY)
    for q in r['original_critical_paragraphs']:assert ps[q['anchor']]['zh_critical']==q['text']
projection=a.rows(a.JOB/'english-output-audit.jsonl')
assert len(projection)==20363 and all(r['exact_source_span'] for r in projection)
assert len({(r['input_path'],r['input_line']) for r in projection})==20363
checks={'counter_task_id':identity['thread_id'],'producer_task_id':'01a1104f-6785-7731-b60f-70ba601f1344',
 'P_declared_inputs_plus_outputs_and_lock_checked':39,'P_lock_drift':[],
 'C_items_exactly_match_frozen_P':True,'items':280,'basic_choices_supported_with_limits':280,
 'items_with_bounded_rework_or_interface':27,'unaffected_items_with_inherited_limits':253,
 'literary_case_records':24,'C_new_read_unique_body_paragraphs':740,'separately_read_heading_records':6,
 'audit_projection_rows':20363,'exact_source_span_mismatches':0,
 'meaning':'Artifact identity, linkage, reproducibility and source anchors only; literary findings are in counter-review.md. No formal pipeline/package QA or acceptance is claimed.'}
(a.JOB/'final-checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
host={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md','handoff-locks.json'}
outputs=[]
for f in sorted(a.JOB.rglob('*')):
    if not f.is_file() or f.name in host or '__pycache__' in f.parts or f.name.endswith('.tmp'):continue
    outputs.append({'path':str(f.relative_to(a.ROOT)).replace('\\','/'),'sha256':a.sha(f)})
out={'artifact_role':'independent bilingual literary counter-review; frozen',
 'counter_task_id':identity['thread_id'],'counter_model_as_assigned':'GPT-6 Astra/xhigh',
 'identity_evidence':{'path':str((a.JOB/'stdout.jsonl').relative_to(a.ROOT)).replace('\\','/'),'event':identity,
  'limit':'Only the thread.started identity event is cited; the host-owned growing stdout file is not frozen or hashed as an output.'},
 'producer_task_id':'01a1104f-6785-7731-b60f-70ba601f1344','package':'M3-N2N4-0080',
 'scope':'275 non-Wang-Lin Han surname-given items plus NOM-000224/000650/001032/001407/001452, exactly280',
 'recommendation':'bounded-rework-required; 280 basic choices supported within stated limits, 27 items have local-use rework or interfaces; not accepted',
 'frozen_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'input_artifacts':inputs,'outputs':outputs,
 'external_sources':'source-review.md records actual URLs, access date, inspected locations and limits; source-evidence holds obtained PDFs and page images. meulenbeld-p5.png is an incidental rendered page, not evidence of an additional full reading.',
 'reading_limit':'740 distinct body paragraphs newly read by C, six separately checked headings, and explicitly inherited g1/g2/i actual scope. Mechanical projection of20363 candidate rows is not a literary reread count.',
 'formal_status':'No subject, receipt, formal IDs, registry change, M3 acceptance or M4/pilot/full translation. Main task must read frozen P/C and explicitly adjudicate.',
 'freeze_rule':'All listed C outputs are frozen on this handoff. Later work must preserve these bytes; do not rerun mutating scripts over them.'}
handoff.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'handoff_sha256':a.sha(handoff),'counter_review_sha256':a.sha(a.JOB/'counter-review.md'),'source_review_sha256':a.sha(a.JOB/'source-review.md'),'outputs':len(outputs),'inputs':len(inputs),'status':'frozen; stop'},ensure_ascii=False))
