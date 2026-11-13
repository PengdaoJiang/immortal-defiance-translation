import ast,copy,hashlib,json,re
from datetime import datetime,timedelta,timezone
from pathlib import Path,PurePosixPath,PureWindowsPath
R=Path(__file__).resolve().parents[5];O=Path(__file__).resolve().parent
source=R/'scripts/pipeline_governance.py';tree=ast.parse(source.read_text())
names={'_v12_p61_observed_subject','_parse_dossier_subject_sha256','_parse_timezone_aware_iso8601','is_canonical_codex_task_id','handoff_file_refs','_matches_v07_narrow_confirmation'}
ns=dict(json=json,copy=copy,hashlib=hashlib,re=re,datetime=datetime,timedelta=timedelta,timezone=timezone,Any=object,PurePosixPath=PurePosixPath,PureWindowsPath=PureWindowsPath,CANONICAL_CODEX_TASK_ID_PATTERN=re.compile(r'(?:/root(?:/[a-z0-9_]+)*|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})'))
exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names],type_ignores=[]),'isolated-actual-governance','exec'),ns)
paths=['v09/volume-producer-restart-20261112','v09/producer-followup-star-domains-20261113','v09/producer-followup-scripture-20261113','v09/producer-response-scripture-1190-20261113','v11/volume-producer-final-269-20261113','v11/volume-counter-final-267-20261113','v11/whole-followup-1684-1685-naming-20261113/producer/local-proposal','v11/whole-followup-1684-1685-naming-20261113/counter']
records=[]
for rel in paths:
 p=R/'data/editorial/m6'/rel/'output-locks.json';raw=p.read_bytes();d=json.loads(raw);refs=ns['handoff_file_refs'](d,kind='outputs');children=[]
 for row in refs:
  data=(R/row['path']).read_bytes();ok=len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'].lower();assert ok;children.append(dict(path=row['path'],bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),identity_match=ok))
 producer=d.get('producer_task_id');subject=ns['_parse_dossier_subject_sha256'](raw.decode(),suffix='.json',expected_producer_task_id=producer)
 rec=dict(path=str(p.relative_to(R)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),role=d.get('role'),subject_parser_result=subject,declared_candidate=d.get('candidate_subject_sha256'),output_refs_parse=True,children=children)
 if 'producer_output_lock' in d:rec['selected_producer']=d['producer_output_lock']
 records.append(rec)
assert records[0]['subject_parser_result']==records[0]['declared_candidate']
assert records[4]['subject_parser_result'] is None
out={'scope':'metadata only; no pipeline import, prepare, QA or real source/target read','reader':{'path':str(source.relative_to(R)),'bytes':source.stat().st_size,'sha256':hashlib.sha256(source.read_bytes()).hexdigest()},'records':records}
(O/'RESULTS.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print([(x['path'],x['subject_parser_result']) for x in records])
# Actual current C identity parser, no role execution or source/target access.
import types
cs=R/'scripts/optimized_translation/combined_adjudication.py';ct=ast.parse(cs.read_text())
def need(ok,message):
 if not ok:raise ValueError(message)
cn={'b':types.SimpleNamespace(need=need),'COUNTER_TASK_ID':ns['CANONICAL_CODEX_TASK_ID_PATTERN']}
exec(compile(ast.Module(body=[x for x in ct.body if isinstance(x,ast.FunctionDef) and x.name in {'_id','_counter_lock_id'}],type_ignores=[]),'isolated-C-identities','exec'),cn)
checks=[]
for index in [5,7]:
 d=json.loads((R/records[index]['path']).read_text())
 cn['_counter_lock_id'](d,'counter_reviewer_task_id',d['counter_reviewer_task_id'])
 cn['_counter_lock_id'](d,'producer_task_id',d['producer_task_id'])
 checks.append({'path':records[index]['path'],'actual_C_identity_fields_parse':True})
p269=records[4];c267=records[5]['selected_producer']
assert c267['path']!=p269['path'] and c267['sha256']!=p269['sha256']
out['counter_identity_checks']=checks
out['V11_C267_does_not_select_P269']=True
out['warning']='Counter roots returning None from the producer dossier parser is NOT a counter-format rejection; C uses its own identity/ownership reader, tested separately.'
(O/'RESULTS.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
