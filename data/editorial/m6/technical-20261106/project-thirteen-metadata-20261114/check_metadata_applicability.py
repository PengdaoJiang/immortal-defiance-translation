import ast,json,hashlib,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()));import reuse_kernel as k
O=Path(__file__).resolve().parent
get=lambda rev,p:subprocess.check_output(['git','show',rev+':'+p])
head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
t=ast.parse(Path('scripts/m6_final_reuse.py').read_text());names={'original_function','constant','validator_applicable','require_provenance_selection'}
ns={'ast':ast,'k':k};body=[x for x in t.body if isinstance(x,ast.FunctionDef) and x.name in names or isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id in ('HISTORICAL_PROVENANCE','INDEX') for y in x.targets)]
exec(compile(ast.Module(body=body,type_ignores=[]),'pure-applicability','exec'),ns)
selection=json.loads((O/'THIRTEEN_SELECTION.json').read_bytes())['whole_receptions'];packages={x['scope_id']:x['m6'] for x in json.loads(Path('data/editorial/translation-work-packages.json').read_bytes())['packages']};ids=[];paras=0;results=[];current=Path('scripts/novel_pipeline.py').read_bytes()
for row in selection:
 m=json.loads(Path(row['manifest']).read_bytes());q=json.loads(Path(row['qa']).read_bytes());scope=m['scope']['scope_id'];ids+=m['scope']['source_unit_ids'];paras+=sum(r['source_paragraphs_total'] for r in q['files']);final=m
 for selected in [row]+([row['successor']] if row['successor'] else []):
  a=json.loads(Path(selected['manifest']).read_bytes());code=get(a['pipeline_code']['scripts_tree'],'novel_pipeline.py');ns['validator_applicable'](code,current)
  if 'presentation' in ns['constant'](ast.parse(code),'TRANSLATION_SEGMENT_KEYS'):assert get(a['pipeline_code']['scripts_tree'],'translation_presentation.py')==Path('scripts/translation_presentation.py').read_bytes()
  assert get(head,selected['manifest'])==Path(selected['manifest']).read_bytes();assert get(head,selected['qa'])==Path(selected['qa']).read_bytes();final=a
 assert packages[scope]==final['final_stage'];results.append({'scope':scope,'validator_applicability':'PASS','current_final_stage':'PASS','committed_evidence_at_observed_head':'PASS'})
assert ids==['SU-%06d'%i for i in range(1,2080)] and paras==120697
index=Path('../pinned-source-index-v2.json');raw=index.read_bytes();assert len(raw)==539241 and hashlib.sha256(raw).hexdigest()==ns['INDEX']
for p in ns['HISTORICAL_PROVENANCE']:
 raw=get(p['commit'],p['path']);assert len(raw)==p['bytes'] and hashlib.sha256(raw).hexdigest()==p['sha256']
template={'format':'m6-final-reuse-input/v1','expected_head':None,'source_index':{'path':str(index.resolve()),'sha256':ns['INDEX']},'whole_receptions':selection,'historical_acceptance_evidence':ns['HISTORICAL_PROVENANCE'],'formal_writer_task_id':'/root/resume_translation_work'}
(O/'FINAL_INPUT_TEMPLATE_NOT_EXECUTABLE.json').write_text(json.dumps(template,indent=2)+'\n')
report={'status':'metadata only PASS; no capture/source/target payload read','observed_head_not_selected_final_head':head,'units':len(ids),'paragraphs_from_prior_qa':paras,'metadata_control_status':packages['TR-META']['status'],'index_exact_identity':'PASS','historical_provenance_exact_bytes':'PASS','results':results}
(O/'APPLICABILITY_RESULTS.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
