from pathlib import Path
import sys,json,hashlib,subprocess,datetime
R=Path(__file__).resolve().parents[5]; D=Path(__file__).parent
sys.path.insert(0,str(R/'scripts/optimized_translation'))
from mainline_bridge import Snapshot
from scoped_source import read
head=subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD']).decode().strip();idx=R.parent/'pinned-source-index-v2.json';pin='9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
snap=Snapshot(R,head,idx,pin)
for arg in sys.argv[1:]:
 n,lo,hi=map(int,arg.split(':'));uid=f'SU-{n:06d}';p='translation/en/units/'+uid+'.json';b=(R/p).read_bytes();t=json.loads(b); z=read(snap,idx,pin,[uid]);by={x['paragraph_id']:x for x in z['paragraphs']}
 print('\nUNIT',uid,'TITLE',z['units'][0]['title_zh'],'/',t['chapter_title_en']);print('UNITNOTES',t.get('notes','<ABSENT>'))
 selected=[]
 for i in range(lo-1,hi):
  e=t['segments'][i];sid=e['source_paragraph_ids'][0];q=by[sid];print(sid,'\nZH',q['zh_critical'],'\nEN',e['en'],'\nNOTE',e.get('notes','<ABSENT>'));selected.append({'paragraph_id':sid,'target_segment_id':e['target_segment_id'],'complete_segment_sha256':hashlib.sha256(json.dumps(e,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()})
 with (D/'access-live.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':head,'path':p,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'range':[lo,hi],'selected':selected,'meaning':'access/display only; actual completed reading separately recorded'})+'\n')
