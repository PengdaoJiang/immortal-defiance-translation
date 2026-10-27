"""Narrow unsigned v14 transmission audit; no candidate edits or guard."""
import remainder_audit as a, json,hashlib
V=a.BASE/'standard-packages-places-local-v14';PBASE=V/'installation-root/data/nomenclature/batches/attempts'
def lines(p):return [json.loads(s) for s in a.path(p).read_text(encoding='utf-8-sig').splitlines() if s.strip()]
def pointer(v,p):
 for x in p.split('/')[1:]:v=v[int(x)] if isinstance(v,list) else v[x.replace('~1','/').replace('~0','~')]
 return v
def check_lock(p):
 return [{**x,'actual':a.sha(x['path']),'equal':a.sha(x['path'])==x['sha256']} for x in a.obj(p)['files']]
assert a.sha(V/'output-locks.json')=='E972519C631FBA053B9D95A8C92DAFD4A1C351848DFD0432AC586DA287F21474'
out={'task_id':a.TASK,'version':'unsigned standard-packages-places-local-v14 only0078/MEASURES; MATERIALS intermediate excluded','packages':{},'checks':[]}
for n,h,lh in [('0078','E3428CBBA002F9F574BE6C96F6E5F82343BE0B1348E9C6401C4A6508E88B37C8','BC4601D7049ACE6918EAA7C7A269DC83D748B9775E139F6626EAAC1B5419519F'),('MEASURES','693E0DA2E72A9BF31FBAC92F29E45D6AEEC1ABD32A939E68DAF82AB878D1A422','BBDE21DBAF15030BFBADED7CEC59353C6EAA489840D72249734FA0F80C665582')]:
 f=PBASE/f'M3-N2N4-20261011-{n}.final-20261013.producer.json';p=a.obj(f);old=a.producer(n);lock=V/f'M3-N2N4-20261011-{n}.output-locks.json'
 assert a.sha(f)==h and a.sha(lock)==lh
 checks=check_lock(lock);assert all(x['equal'] for x in checks)
 out['packages'][n]={'producer_sha256':h,'package_lock':lh,'files':checks,'item_records_equal_old_v8':p['item_records']==old['item_records'],'all_item_subjects_equal_old_v8':[(x['item_id'],x['item_subject_sha256']) for x in p['item_records']]==[(x['item_id'],x['item_subject_sha256']) for x in old['item_records']],'item_records_except_actual_use_navigation_equal_old_v8':[{k:v for k,v in x.items() if k!='actual_uses'} for x in p['item_records']]==[{k:v for k,v in x.items() if k!='actual_uses'} for x in old['item_records']],'subject_equal_old_v8':p['subject_sha256']==old['subject_sha256'],'input_manifest_equal_old_v8':p['input_manifest_sha256']==old['input_manifest_sha256']}
 if n=='0078':
  archive=a.obj(p['complete_literary_evidence_archive']['candidate_local_path']);prev=a.obj(a.PREV/'0078-ten-owner-and-23-archive-checks-v2.json');print('GAP schema',list(prev['known_gap_checks'][0]))
  out['0078_owner_archive_checks']=[]
  for x in prev['known_gap_checks']:
   source=x.get('path',x.get('source_path'));h0=x.get('expected_sha256',x.get('expected',x.get('sha256')))
   if not source or not h0:print(x);continue
   matches=[z for z in archive['files'] if z['original_path']==source and z['sha256']==h0]
   out['0078_owner_archive_checks'].append({'source':source,'sha256':h0,'exact_archive_paths':[z['candidate_local_path'] for z in matches],'archive_bytes_equal':bool(matches) and all(a.sha(z['candidate_local_path'])==h0 for z in matches)})
  out['0078_actual_use_equal_prior_v8']=next(z for z in p['attachments'] if z['candidate_local_path'].endswith('/actual-use-current.jsonl'))['sha256']==next(z for z in old['attachments'] if z['candidate_local_path'].endswith('/actual-use-current.jsonl'))['sha256']
ops=lines('build/native-construction/m3-p-places-materials-20261013/local-effective-successor-repairs-20261013/exact-current-delta.jsonl');cache={}
for i,op in enumerate(ops,1):
 if op['package']!='MEASURES':continue
 src=op['carrier']['path'];dest=src.replace('standard-packages-names-places-v8','standard-packages-places-local-v14')
 if dest not in cache:cache[dest]=lines(dest)
 container=cache[dest][op['record_1_based']-1];actual=pointer(container,op['pointer']);historical=None
 if 'embedded_json_pointer' in op:
  oldcontainer=lines(src)[op['record_1_based']-1];historical=container['content_utf8_exact']==oldcontainer['content_utf8_exact'];text=container['current_content_utf8']
  try:embedded=json.loads(text)
  except json.JSONDecodeError:embedded=[json.loads(s) for s in text.splitlines() if s.strip()]
  actual=pointer(embedded,op['embedded_json_pointer'])
 out['checks'].append({'P_operation_line':i,'carrier':dest,'record_1_based':op['record_1_based'],'pointer':op['pointer'],'embedded_json_pointer':op.get('embedded_json_pointer'),'historical_text_preserved':historical,'after_equal':actual==op['after'],'expected_after':op['after'],'actual':actual})
bindings=a.obj(PBASE/'M3-N2N4-20261011-MEASURES.final-20261013/current-source-bindings-and-limits.json');source=lines('build/native-construction/m3-p-places-materials-20261013/local-effective-successor-repairs-20261013/source-rebinding.jsonl')
out['five_bindings_equal_exact_original_P']=bindings['full_P_binding_records']==source
ids={s['decision']['anchor'] for s in source};found={}
with (a.ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
 for i,s in enumerate(f,1):
  v=json.loads(s)
  if v['paragraph_id'] in ids:found[v['paragraph_id']]={'manifest_line':i,'source':v}
out['five_current_source_records']=[{'anchor':s['decision']['anchor'],'source_equal':found[s['decision']['anchor']]['source']==s['current_source'],'manifest_line':found[s['decision']['anchor']]['manifest_line']} for s in source]
a.save('v14-0078-measures-checks.json',out)
print('SUMMARY',{'packages':{k:{f:v for f,v in r.items() if f!='files'} for k,r in out['packages'].items()},'measure_P_operations':len(out['checks']),'measure_differences':sum(not x['after_equal'] for x in out['checks']),'archive23':len(out['0078_owner_archive_checks']),'missing_owner_archive':sum(not x['archive_bytes_equal'] for x in out['0078_owner_archive_checks']),'2046current_unchanged':out['0078_actual_use_equal_prior_v8'],'full5bindings_equal':out['five_bindings_equal_exact_original_P'],'current_source5':out['five_current_source_records']})
