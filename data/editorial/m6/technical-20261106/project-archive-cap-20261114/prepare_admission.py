"""Bind actual committed pending cuts; never build/upload or approve PROJECT."""
import importlib.util,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('archivecap_candidate',D/'next.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def prepare(repo,head):
 m.require(m.git(repo,'rev-parse',head+'^{commit}').decode().strip()==head,'actual full commit required')
 m.git(repo,'merge-base','--is-ancestor',m.BASE,head)
 cuts={head}
 for c in m.git(repo,'rev-list',m.BASE+'..'+head).decode().splitlines():
  parents=m.git(repo,'show','-s','--format=%P',c).decode().split();m.require(len(parents)==1,'single parent required')
  if any(path in m.PROJECT_PATHS for status,path in m.changes(repo,parents[0],c)):cuts.add(c)
 result={'format':'reviewed-project-backup-admission/v1','base':m.BASE,'previous_drive_id':m.PREV,'previous_zip_sha256':m.PREVSHA,'head':head,'cuts':{}}
 observations={}
 for c in sorted(cuts):
  payloads={p:m.project_read(repo,c,p) for p in sorted(m.PROJECT_PATHS)}
  snap=json.loads(payloads[m.PROJECT_SNAPSHOT]);phase='not-started' if snap['status']=='not-started' else 'frozen-reviewing'
  cut={'phase':phase,'files':{p:None if raw is None else {'path':p,'bytes':len(raw),'sha256':m.sha(raw)} for p,raw in payloads.items()},'accepted_run':None}
  observations[c]=m.project_state(payloads.get,cut,m.committed_json(repo,c,'data/editorial/translation-work-packages.json')['packages'],m.committed_json(repo,m.BASE,m.PROJECT_GATE))
  result['cuts'][c]=cut
 return result,observations
if __name__=='__main__':
 repo,head=sys.argv[1:];doc,observations=prepare(repo,head)
 (D/'ADMISSION.json').write_bytes(m.js(doc));(D/'CUT_VALIDATION.json').write_bytes(m.js(observations))
 print(head,m.sha(m.js(doc)),observations)
