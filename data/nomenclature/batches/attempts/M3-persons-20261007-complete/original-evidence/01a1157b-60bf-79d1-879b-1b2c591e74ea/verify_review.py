"""Limited read-only-input QA and one-time local freeze. No literary acceptance."""
import argparse,hashlib,json,pathlib,re,datetime
J=pathlib.Path(__file__).resolve().parent
R=pathlib.Path('.')
P=R/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06'
O=R/'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01'
A=R/'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def js(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(name,value):
 assert '/' not in name and '\\' not in name
 (J/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--freeze',action='store_true');args=ap.parse_args()
assert not (J/'handoff-locks.json').exists(),'Already frozen; no output may be overwritten.'
h=js(P/'handoff-locks.json');d=js(O/'input-selection.json')
expected={'handoff-locks.json':'9107B054DA09D7BBCAC305B2EB636C5C3C45841BF1FD86612870B053FA67AF2A','producer.md':'0789D0B43D39B6E593D44E3824E5500D31B4EB338A6D3F3E7BF538DE85D48C3E','decisions.md':'82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478','sources.md':'BD3C8DA8CA05E934ABEAD3EC13761CC770543DEBF3310E0FF15523F6877594D3','handoff.md':'720477C60791F6414591ED205A0FF6C439A72B13A2FC477C3295952952013231'}
checks=[{'path':x['path'],'expected':x['sha256'],'actual':sha(R/x['path'])} for x in h['inputs']+h['outputs']]
assert all(x['expected']==x['actual'] for x in checks)
assert all(sha(P/f)==v for f,v in expected.items())
assert sha(A)=='F011570CA49C31B70A3C48F67B9738D6704ACCA7A8C534A963A7D90312BF0211'
first=(J/'stdout.jsonl').read_bytes().splitlines()[0]
identity=json.loads(first.decode('utf-8-sig'))
assert identity=={'type':'thread.started','thread_id':'01a1157b-60bf-79d1-879b-1b2c591e74ea'}
ids=[identity['thread_id'],h['task_id'],h['inherited_producer_task_id']]
assert len(set(ids))==3
assert json.loads((P/'stdout.jsonl').read_bytes().splitlines()[0])['thread_id']==h['task_id']
assert json.loads((O/'stdout.jsonl').read_bytes().splitlines()[0])['thread_id']==h['inherited_producer_task_id']
im=(J/'item-review.md').read_text(encoding='utf-8')
fm=(J/'form-review.md').read_text(encoding='utf-8')
item_ids=re.findall(r'^\| (NOM-\d+) \|',im,re.M)
form_ids=re.findall(r'^\| (FORM-\d+) \|',fm,re.M)
assert len(item_ids)==len(set(item_ids))==199
assert set(item_ids)=={i['item_id'] for i in d['items']}
assert len(form_ids)==len(set(form_ids))==25
assert set(form_ids)=={i['form_id'] for i in d['forms']}
paragraphs=[]
for stem in ('paragraphs','paratext'):
 paragraphs.extend(json.loads(l) for l in (R/f'build/manifests/{stem}.jsonl').read_text(encoding='utf-8').splitlines())
paragraphs.extend({'paragraph_id':q['source_unit_id']+'#heading','zh_critical':q['heading_critical']} for q in map(json.loads,(R/'build/manifests/source-units.jsonl').read_text(encoding='utf-8').splitlines()))
pm={q['paragraph_id']:q['zh_critical'] for q in paragraphs}
windows=js(J/'source-windows.json');win_results=[];displayed=set();total=0
for window in windows['context_windows']:
 want=set()
 for w in window.split(','):
  u,s,e=map(int,re.fullmatch(r'(\d+):(\d+)-(\d+)',w).groups())
  want.update(f'SU-{u:06d}-P{n:04d}' for n in range(s,e+1))
 actual=want&pm.keys();displayed.update(actual);total+=len(actual)
 win_results.append({'windows':window,'actual_paragraphs':len(actual),'requested_beyond_existing_paragraphs':sorted(want-pm.keys())})
search_results=[]
for q in windows['search_full_paragraphs']:
 actual=[i['paragraph_id'] for i in paragraphs if re.search(q['pattern'],i['zh_critical'])][q['start']:q['stop']]
 assert len(actual)==q['returned'];displayed.update(actual);total+=len(actual)
 search_results.append({'pattern':q['pattern'],'anchors':actual,'count':len(actual)})
review_files=['counter-review.md','item-review.md','form-review.md','use-review.md','sources-review.md','review-notes.md']
mentioned=set()
for f in review_files:mentioned.update(re.findall(r'SU-\d{6}-P\d{4}',(J/f).read_text(encoding='utf-8')))
assert not (mentioned-pm.keys())
snapshot=js(R/'data/editorial/m2-chinese-nomenclature-snapshot.json')
assert snapshot['source_critical_sha256']=='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
assert snapshot['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
qa={'counter_task_id':identity['thread_id'],'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'机械有限QA；不代表文学接受，不重建根pipeline、不安装源修订。','direct_prompt_locks':expected,'p_referenced_files':checks,'p_referenced_file_count':len(checks),'identity':{'source':'本job stdout.jsonl首条thread.started','record':identity,'first_line_sha256_without_line_ending':hashlib.sha256(first).hexdigest().upper(),'producer_task_id':h['task_id'],'inherited_producer_task_id':h['inherited_producer_task_id'],'all_distinct':True},'coverage':{'item_rows':len(item_ids),'form_rows':len(form_ids),'exact_item_form_sets':True,'input_supported_chinese_claims':len(d['supported_chinese_claims']),'c_explicit_source_anchors_exist':len(mentioned)},'actual_window_manifest':win_results,'full_paragraph_searches':search_results,'display_accounting':{'paragraph_displays_in_listed_calls_including_overlap':total,'distinct_paragraph_ids_in_listed_calls':len(displayed),'meaning':'展示范围去重仅为定位，不是净命名次数、全书穷尽阅读或文学判断数量。'},'version_binding':{'source_critical_sha256':snapshot['source_critical_sha256'],'snapshot_sha256':sha(R/'data/editorial/m2-chinese-nomenclature-snapshot.json'),'chinese_projection_sha256_recorded_in_locked_snapshot':snapshot['chinese_projection_sha256'],'projection_recomputed_here':False,'uninstalled_chinese_proposals_accepted_here':False},'0080_adjudication_sha256':sha(A),'literary_disposition':'bounded rework/coordination R1,R2 plus existing local-source and interface limitations; not accepted','checks_passed':True}
dump('limited-qa.json',qa)
if args.freeze:
 assert (J/'handoff.md').exists()
 all_names=review_files+['source-windows.json','review_reader.py','assemble_review.py','verify_review.py','limited-qa.json','handoff.md']
 inputs={x['path']:x['sha256'] for x in h['inputs']+h['outputs']}
 inputs[(P/'handoff-locks.json').relative_to(R).as_posix()]=sha(P/'handoff-locks.json')
 inputs[A.relative_to(R).as_posix()]=sha(A)
 inputs['data/governance/schema.md']=sha(R/'data/governance/schema.md')
 payload={'counter_task_id':identity['thread_id'],'producer_task_id':h['task_id'],'inherited_producer_task_id':h['inherited_producer_task_id'],'identity':qa['identity'],'status':'complete independent bilingual counter-review frozen; bounded rework/coordination recommendation; not accepted','input_path_base':str(R),'inputs':[{'path':k,'sha256':v} for k,v in inputs.items()],'outputs':[{'path':(J/f).relative_to(R).as_posix(),'sha256':sha(J/f)} for f in all_names],'mechanical_qa':'limited-qa.json','literary_review':'counter-review.md + item-review.md + form-review.md + use-review.md + sources-review.md','formal_subject_signed':False,'formal_receipt_written':False,'self_hash':'not embedded; printed after creation'}
 dump('handoff-locks.json',payload)
 print('FROZEN handoff-locks.json SHA256 '+sha(J/'handoff-locks.json'))
else:print(json.dumps({'checks_passed':True,'p_locks':len(checks),'items':len(item_ids),'forms':len(form_ids),'paragraph_displays':total,'distinct_displayed_paragraphs':len(displayed),'requested_past_chapter_ends':[v for v in win_results if v['requested_beyond_existing_paragraphs']]},ensure_ascii=False))
