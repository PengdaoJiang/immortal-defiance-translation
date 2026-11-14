"""Real C/P direct metadata only. No source/target payload or final A."""
from pathlib import Path
import json,hashlib,subprocess,collections
R=Path(__file__).resolve().parents[5];O=Path(__file__).resolve().parent
C='data/editorial/m6/v09/volume-counter-restart-20261113/';P='data/editorial/m6/v09/volume-producer-final-20261114/'
pins={}
def ident(p):
 assert not p.startswith(('translation/','data/source/'))
 b=(R/p).read_bytes();return dict(path=p,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify(r):
 q=ident(r['path']);assert q['bytes']==r['bytes'] and q['sha256']==r['sha256'].lower(),r['path'];pins[r['path']]=q

def doc(p):return json.loads((R/p).read_bytes())
def collect(x):
 if isinstance(x,dict):
  if {'path','bytes','sha256'}<=x.keys():yield x
  for v in x.values():yield from collect(v)
 elif isinstance(x,list):
  for v in x:yield from collect(v)
verify(dict(path=C+'output-locks.json',bytes=2998,sha256='b8a12a2de41973810942c6f32d8bddd798cd0e80d9bb5fd45197c08c22cfe428'))
c=doc(C+'output-locks.json');ci=doc(C+'input-locks.json');p=doc(P+'output-locks.json');d=doc(P+'changes.json')['changes'];disp=doc(C+'dispositions.json')
for r in c['files']:verify(r)
for r in collect(ci):verify(r)
assert c['producer_root']==ci['producer_root']==ident(P+'output-locks.json')
assert ci['producer_children']==p['files'] and ci['note_attachments']==p['inherited_note_attachments']
assert c['reviewer_task_id']==ci['reviewer_task_id']==disp['task_id']=='/root/resume_translation_work/v09_whole_counter'
assert c['producer_task_id']==p['producer_task_id'] and c['reviewer_task_id']!=p['producer_task_id']
assert c['candidate_subject_sha256']==ci['candidate_subject_sha256']==p['candidate_subject_sha256']
assert c['base_subject_sha256']==ci['base_subject_sha256']==p['current_installed_subject_sha256']
assert c['counts']['changed_fields']==102 and c['counts']['boundary_paragraphs_each_pass']==24 and p['read_responsibility']['boundary_paragraphs_each_pass']==33
assert disp['must_fix']==disp['unresolved']==[] and all(x['decision']=='support' for x in disp['object_dispositions'])
actual={};selected=[]
for x in d:
 key=x['source_unit_id']+x['pointer'];assert key not in actual;actual[key]=x['inherited_object_provenance']['root']['path']
for group in disp['object_dispositions']:
 for field in group['fields']:
  assert field in actual and group['root']==actual[field],field;selected.append(field)
assert len(selected)==len(set(selected))==102 and set(selected)==set(actual)
untracked=[r for r in pins.values() if subprocess.run(['git','ls-files','--error-unmatch','--',r['path']],cwd=R,capture_output=True).returncode]
result={'status':'actual final C102 direct edges verified; A still pending','root':ident(C+'output-locks.json'),'verified_files':list(pins.values()),'complete_102_disposition_mapping':True,'selected_count':102,'actual_C_boundary_paragraphs':24,'actual_P_boundary_paragraphs':33,'C_files_count':4,'P_files_count':4,'untracked_selected_dependencies':untracked,'source_target_payload_reads':0,'representation_requirements':['Exact reviewer_task_id alias, no generic counter-role alias expansion','Exact producer_root and files/first_freeze_utc','Actual P4/C4 children, not fictional P3/C3 confirmation','Independent own24 boundary scope preserved; no attribution of P33','C own live/checkpoint/reader dependencies pinned; working tail excerpts are not A approval']}
(O/'C102_RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print('C metadata files',len(pins),'102 full dispositions; untracked',len(untracked))
