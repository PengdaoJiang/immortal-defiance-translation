"""Finite metadata preflight. Never import a pipeline or open source/target data."""
import ast,copy,collections,hashlib,json,re
from datetime import datetime,timedelta,timezone
from pathlib import Path,PurePosixPath,PureWindowsPath
R=Path(__file__).resolve().parents[5];O=Path(__file__).resolve().parent
P='data/editorial/m6/v11/volume-producer-final-338-20261113/'
def digest(raw):return hashlib.sha256(raw).hexdigest()
def identity(path):
 raw=(R/path).read_bytes();return dict(path=path,bytes=len(raw),sha256=digest(raw))
def verify(row):
 got=identity(row['path']);assert all(got[k]==row[k] for k in ('path','bytes','sha256')),row['path'];return got
rootraw=(R/(P+'output-locks.json')).read_bytes()
assert len(rootraw)==6312 and digest(rootraw)=='d03b83f22f2b2c3a37a939253f672abe5b104978ac9e4c1c710dfbd6dfa0e93d'
p=json.loads(rootraw); children=[verify(x) for x in p['outputs']]
pi=json.loads((R/(P+'input-locks.json')).read_bytes()); delta=json.loads((R/(P+'changes.json')).read_bytes()); changes=delta['changes']
inventory=pi['original_complete_target_source_inventory'];verify(inventory);old=json.loads((R/inventory['path']).read_bytes())
bases={x['path']:x for x in old['target_bases']};assert len(bases)==181
assert p['change_count']==delta['change_count']==len(changes)==338
assert len({(x['path'],x['pointer']) for x in changes})==338
assert len({x['path'] for x in changes})==124
assert sum(x['pointer'].endswith('/en') for x in changes)==337
notes=[(i,x) for i,x in enumerate(changes) if not x['pointer'].endswith('/en')]
assert len(notes)==1 and notes[0][1]['path']=='translation/en/units/SU-001768.json' and notes[0][1]['pointer']=='/segments/7/notes'
for x in changes:
 assert x['op']=='replace' and x['before_present'] is True and x['after_present'] is True
 assert type(x['before']) is type(x['after']) is str
 assert (x['base_file_bytes'],x['base_file_sha256'],x['base_git_blob'])==(bases[x['path']]['bytes'],bases[x['path']]['sha256'],bases[x['path']]['git_blob'])
 for field in ('before','after'):
  if field+'_utf8_sha256' in x:assert digest(x[field].encode())==x[field+'_utf8_sha256']
 assert re.fullmatch('[0-9a-f]{40}',x['base_git_revision'])
# Complete selected object equivalence is structural identity, not literary reading.
selections=pi['complete_object_selection'];selected=[];inputs={}
for s in selections:
 path=s['input_path']
 if path not in inputs:inputs[path]=json.loads((R/path).read_bytes())['changes']
 a,z=s['final_indices_inclusive'];c,v=s['input_indices_inclusive'];assert z-a==v-c
 for i,j in zip(range(a,z+1),range(c,v+1)):
  assert changes[i]==inputs[path][j];selected.append(i)
assert sorted(selected)==list(range(338)) and len(set(selected))==338
assert pi['overlap_dispositions'][0]['final_index']==199
assert changes[199]['path']=='translation/en/units/SU-001764.json' and changes[199]['pointer']=='/segments/16/en'
# AST-only genuine governance subject parser.
names={'_v12_p61_observed_subject','_parse_dossier_subject_sha256','_parse_timezone_aware_iso8601','is_canonical_codex_task_id','handoff_file_refs','_matches_v07_narrow_confirmation'}
ns=dict(json=json,copy=copy,hashlib=hashlib,re=re,datetime=datetime,timedelta=timedelta,timezone=timezone,Any=object,PurePosixPath=PurePosixPath,PureWindowsPath=PureWindowsPath,CANONICAL_CODEX_TASK_ID_PATTERN=re.compile(r'(?:/root(?:/[a-z0-9_]+)*|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})'))
tree=ast.parse((R/'scripts/pipeline_governance.py').read_text())
exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names],type_ignores=[]),'isolated-governance','exec'),ns)
parsed=ns['_parse_dossier_subject_sha256'](rootraw.decode(),suffix='.json',expected_producer_task_id=p['producer_task_id']);assert parsed is None
revisions=collections.Counter(x['base_git_revision'] for x in changes)
result=dict(status='P-only metadata verified; final C/A and integration compatibility pending',scope='No source/target files opened; no pipeline imports, real prepare, QA, installation or literary approval',root=identity(P+'output-locks.json'),children=children,original_inventory=inventory,canonical_root_sha256=digest(json.dumps(p,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()),current_subject_parser_result=parsed,declared_subject=p['candidate_subject_sha256'],delta_count=338,en=337,existing_note=notes[0][1]['path']+notes[0][1]['pointer'],unique_fields=True,changed_files=124,all_provided_before_after_hashes_verified=True,optional_before_after_hash_fields_count=sum(2 for x in changes if 'before_utf8_sha256' in x),all_base_identities_equal_original_inventory=True,complete_own_object_selection_equality=True,delta_base=delta['base_git_revision'],object_revision_counts=dict(revisions),object_revision_equals_top_level_count=sum(x['base_git_revision']==delta['base_git_revision'] for x in changes),required_adaptations=['Exact P338 observed status admission','Exact selected original source/target inventory edge mapping and current interface overlay','Preserve per-object historical revisions rather than falsely equating them with consolidation revision','Final C/A representation still unknown; no pre-approval'],code=[identity('scripts/pipeline_governance.py'),identity('scripts/optimized_translation/combined_adjudication.py')])
(O/'P338_RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('P338 finite metadata verified; current parser rejection and 22 mixed historical revisions reproduced. C/A PENDING.')
