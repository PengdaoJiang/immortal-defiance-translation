from pathlib import Path
import csv,datetime,hashlib,json,sys
sys.dont_write_bytecode=True
r=Path('.');o=Path('[historical staging path omitted]');sys.path.insert(0,str(r))
from scripts.novel_pipeline import Corpus,SourceUnit,Paragraph,validate_translation_units
ids={f'SU-{i:06}' for i in range(1331,1339)}
units=[SourceUnit(**x) for l in (r/'data/source/history/source-units-8E0A7047DCB2.jsonl').open() if (x:=json.loads(l))['source_unit_id'] in ids]
paras=[Paragraph(**x) for l in (r/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open() if (x:=json.loads(l))['source_unit_id'] in ids]
assert len(units)==8 and len(paras)==446
q=o/'qa-units';q.mkdir(exist_ok=True)
assert not (set(p.name for p in q.glob('*.json'))-{u+'.json' for u in ids})
manifest=[]
for u in units:
 uid=u.source_unit_id;src=(r/'translation/en/units' if u.ordinal<=1332 else o)/(uid+'.json');raw=src.read_bytes();d=json.loads(raw)
 assert len(d['segments'])==u.paragraph_count
 assert [s['source_paragraph_ids'] for s in d['segments']]==[[f'{uid}-P{i:04}'] for i in range(1,u.paragraph_count+1)]
 (q/(uid+'.json')).write_bytes(raw)
 manifest.append({'source_unit_id':uid,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest().upper(),'paragraphs':u.paragraph_count,'critical_sha256':u.critical_sha256,'source_anchor_sha256':u.source_anchor_sha256})
with (o/'qa-status.tsv').open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes'])
 for u in units:
  declared=str(u.declared_start) if u.declared_start==u.declared_end else f'{u.declared_start}-{u.declared_end}'
  if u.declared_occurrence>1:declared+=f'#{u.declared_occurrence}'
  w.writerow([u.source_unit_id,u.volume_id,declared,'draft',u.critical_sha256,datetime.datetime.now(datetime.timezone.utc).isoformat(),'Temporary eight-unit candidate projection; not a formal installation.'])
report=validate_translation_units(Corpus([],units,paras,[],{}),translation_dir=q,status_path=o/'qa-status.tsv',pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True)
(o/'candidate-qa-report.json').write_text(json.dumps(report,indent=2)+'\n')
(o/'candidate-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
# Exact joint objects; parse the frozen P's explicit section delimiters.
base=r/'data/editorial/m5/local-20261030/v09-1331-1338/local-issues'
s=(base/'producer/three-source-surfaces.md').read_text()
for n,p,section in [(1334,22,1),(1336,44,2),(1337,4,3)]:
 chunk=s.split(f'## {section}. ',1)[1].split('\n## ',1)[0]
 en=chunk.split('Complete proposed English:\n\n',1)[1].split('\n\nComplete mandatory segment note:',1)[0]
 note=chunk.split('Complete mandatory segment note:\n\n',1)[1].split('\n\nReasoning:',1)[0]
 item=json.loads((o/f'SU-{n:06}.json').read_text())['segments'][p-1]
 assert item['en']==en and item['notes']==note
 print('Exact joint object',n,p,len(en),len(note))
s=(base/'producer/1334-mouth-control.md').read_text()
en=s.split('## Complete proposed English\n\n',1)[1].split('\n\n## ',1)[0]
note=s.split('## Complete mandatory segment note\n\n',1)[1].split('\n\n## ',1)[0]
item=json.loads((o/'SU-001334.json').read_text())['segments'][29]
assert item['en']==en and item['notes']==note
print('Exact joint object',1334,30,len(en),len(note))
print(json.dumps(report,indent=2));print(json.dumps(manifest,indent=2))
assert report['valid'] and not report['warnings']
