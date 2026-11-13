"""Only the 19 selected real installations, exact deltas, and their target files."""
from pathlib import Path
import json,hashlib,collections,subprocess
R=Path(__file__).resolve().parents[5];O=Path(__file__).resolve().parent
RP='data/editorial/m6/technical-20261106/v09-reception-readiness-20261113/READINESS.json'
cache={};identities={}
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(path):
 b=(R/path).read_bytes();return dict(path=path,bytes=len(b),sha256=sha(b))
def verify(row):
 got=identity(row['path']);assert got['bytes']==row['bytes'] and got['sha256']==row['sha256'].lower(),row['path'];identities[row['path']]=got;return got
def doc(path):
 if path not in cache:cache[path]=json.loads((R/path).read_bytes())
 return cache[path]
def pointer(d,p):
 for k in p.lstrip('/').split('/'):d=d[int(k)] if type(d) is list else d[k.replace('~1','/').replace('~0','~')]
 return d
assert identity(RP)['sha256']=='2898d827ba670b053cfb6358ecd97900b738c5f06395e1ec2db985d7282b24b1'
rd=doc(RP);items=[];groups={};evidence=[]
for row in rd['installed_inheritance']:
 verify(row['installation']);verify(row['selected_current_adjudication_root'])
for entry in rd['selected_plans']:
 verify(entry['plan']);plan=doc(entry['plan']['path']);assert plan['components']==entry['components'];verify(plan['adjudication'])
 comp={r['component_id']:r for r in plan['components']}
 for c in comp.values():
  verify(c['producer_output_lock']);verify(c['counter_output_lock']);verify(c['change_file'])
  if 'title_change_file' in c:verify(c['title_change_file'])
 for change in plan['changes']:
  component=comp[change['component_id']];title=change['field_kind']=='chapter_title_en'
  dr=component['title_change_file' if title else 'change_file'];accepted=component['accepted_title_change_pointers' if title else 'accepted_change_pointers']
  assert change['delta_path']==dr['path'] and change['delta_pointer'] in accepted
  old=pointer(doc(dr['path']),change['delta_pointer']);assert type(old['after']) is str
  assert sha(old['after'].encode())==change['after_sha256']
  items.append(dict(path=change['path'],pointer=change['pointer'],field_kind=change['field_kind'],after=old['after'],after_sha256=change['after_sha256'],delta=identities[dr['path']],delta_pointer=change['delta_pointer'],plan=entry['plan'],adjudication=plan['adjudication'],producer_root=component['producer_output_lock'],counter_root=component['counter_output_lock']))
 evidence.append(entry)
early=rd['early_selected_delta'];verify(early);first=rd['installed_inheritance'][0];a=doc(first['selected_current_adjudication_root']['path']);prior=a['adjudicated_candidate'];pr=dict(path=prior['producer_manifest_path'],bytes=prior['producer_manifest_bytes'],sha256=prior['producer_manifest_sha256']);verify(pr);verify(a['locked_counter_manifest'])
for i in early['selected_array_indices']:
 old=doc(early['path'])['changes'][i];items.append(dict(path=old['path'],pointer=old['pointer'],field_kind='en',after=old['after'],after_sha256=sha(old['after'].encode()),delta=identities[early['path']],delta_pointer='/changes/'+str(i),installation=first['installation'],adjudication=first['selected_current_adjudication_root'],producer_root=pr,counter_root_reference=a['locked_counter_manifest']))
assert len(items)==389 and len({(x['path'],x['pointer']) for x in items})==389
counts=collections.Counter(x['field_kind'] for x in items);assert dict(counts)=={'en':381,'notes':7,'chapter_title_en':1}
# Read current JSON only for exact selected addresses; not all V09 or library files.
targets={};mismatches=[]
for x in items:
 path=x['path']
 if path not in targets:
  raw=(R/path).read_bytes();targets[path]={'identity':dict(path=path,bytes=len(raw),sha256=sha(raw)),'doc':json.loads(raw)}
 try:actual=pointer(targets[path]['doc'],x['pointer'])
 except (KeyError,IndexError):actual=None
 x['current_present']=actual is not None;x['current_exact_after_match']=(type(actual) is str and actual==x['after'])
 if not x['current_exact_after_match']:mismatches.append({'path':path,'pointer':x['pointer']})
 groups.setdefault((x['delta']['path'],x['field_kind']),[]).append(x['delta_pointer'])
selection=[dict(delta=identities[p],field_kind=k,accepted_pointers=sorted(v,key=lambda x:int(x.rsplit('/',1)[-1]))) for (p,k),v in sorted(groups.items())]
result={'kind':'mechanical-current-installed-after-selection-not-literary-approval','observed_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),'readiness':identity(RP),'counts':dict(total=389,en=381,segment_notes=7,title=1,selected_target_files=len(targets),current_exact_matches=389-len(mismatches)),'selected_deltas_by_kind':selection,'fields':items,'current_target_identities':[targets[p]['identity'] for p in sorted(targets)],'verified_selected_metadata':list(identities.values()),'mismatches':mismatches,'final_candidate_comparison':{'status':'not performed; genuine final P/C/A not yet supplied','overlap':None,'retained_or_superseded_decision':None},'boundary':'Only selected19 installed fragments/18 plans and exact delta/P/C/A metadata plus current files containing389 addressed fields. No source payload, whole-library validation, new whole candidate, prepare, QA or literary judgment.'}
(O/'SELECTION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['counts']);print('mismatches',mismatches)
assert not mismatches
