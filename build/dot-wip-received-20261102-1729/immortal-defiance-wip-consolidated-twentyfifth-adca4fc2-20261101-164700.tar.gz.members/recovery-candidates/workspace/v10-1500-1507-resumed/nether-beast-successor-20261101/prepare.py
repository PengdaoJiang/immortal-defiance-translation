from pathlib import Path
import json,hashlib,datetime,sys,csv,copy
sys.dont_write_bytecode=True
r=Path('.'); c=r.parent/'v10-1500-1507-resumed'; o=c/'nether-beast-successor-20261101'
sys.path.insert(0,str(r))
from scripts.novel_pipeline import Corpus,SourceUnit,Paragraph,validate_translation_units
h=lambda b:hashlib.sha256(b).hexdigest().upper()
lock=lambda b:{'bytes':len(b),'sha256':h(b)}
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
base='data/editorial/m5/local-20261031/v10-1500-1507/'
prod=base+'local-issues/producer/1505-1506-nether-beast-spelling-successor.md'
proofpath=base+'technical/1505-1506-nether-beast-exact-spans.json'
qapath=base+'technical/1505-1506-nether-beast-qa.json'
for name in ['old','units']: (o/name).mkdir(exist_ok=True)
scope={1505:[1,54],1506:[16,20]}
source_path=r/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl';sb=source_path.read_bytes()
assert h(sb)=='BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD'
want={f'SU-{u:06}-P{n:04}' for u,ns in scope.items() for n in ns}; official={}
for line in sb.splitlines():
 if any(x.encode() in line for x in want):
  z=json.loads(line)
  if z.get('paragraph_id') in want:official[z['paragraph_id']]=z
assert set(official)==want
allunits=json.loads((c/'source-units.json').read_text()); units=[];paras=[];unitsproof=[]
for u,ns in scope.items():
 uid=f'SU-{u:06}';path=r/f'translation/en/units/{uid}.json';old=path.read_bytes();d=json.loads(old);dd=copy.deepcopy(d)
 expected={1505:'B5A36BA91F97958AA93FA15462E28A0485071C6B2E07DD083D28A02980D97EFA',1506:'83A5E5A1411C47B4C8B62158D94FE9060BB861062A31F43F251ECE138D821D9F'}
 assert h(old)==expected[u]
 zh=json.loads((c/f'{uid}-source.json').read_text());changes=[]
 for n in ns:
  s=d['segments'][n-1];src=zh[n-1];assert src==official[src['paragraph_id']];assert s['source_paragraph_ids']==[src['paragraph_id']]
  olden=s['en'];assert olden.count('netherbeast')==1;newen=olden.replace('netherbeast','nether beast',1)
  quoted=json.dumps(olden,ensure_ascii=False).encode();assert old.count(quoted)==1
  offset=old.index(quoted)+quoted.index(b'netherbeast')
  assert old[offset:offset+11]==b'netherbeast'
  dd['segments'][n-1]['en']=newen
  changes.append({'paragraph_id':src['paragraph_id'],'source_line':src['source_line'],'source_critical_sha256':src['critical_sha256'],'patch_ids':src['patch_ids'],'zh_critical':src['zh_critical'],'en_before':olden,'en_after':newen,'en_before_lock':lock(olden.encode()),'en_after_lock':lock(newen.encode()),'segment_notes_state_before':'absent' if 'notes' not in s else s['notes'],'segment_notes_state_after':'absent' if 'notes' not in s else s['notes'],'raw_offset_before_zero_based':offset,'raw_old':'netherbeast','raw_new':'nether beast','delta_bytes':1})
 new=old
 for x in reversed(changes):
  off=x['raw_offset_before_zero_based'];new=new[:off]+b'nether beast'+new[off+11:]
 assert json.loads(new)==dd and len(new)==len(old)+2
 assert sum(s['en'].count('netherbeast') for s in dd['segments'])==0
 for i,(a,b) in enumerate(zip(d['segments'],dd['segments']),1):
  if i not in ns:assert a==b
  else:assert {k:v for k,v in a.items() if k!='en'}=={k:v for k,v in b.items() if k!='en'}
 assert {k:v for k,v in d.items() if k!='segments'}=={k:v for k,v in dd.items() if k!='segments'}
 for dest,bb in [(o/'old'/f'{uid}.json',old),(o/'units'/f'{uid}.json',new)]:
  assert not dest.exists();dest.write_bytes(bb)
 unitsproof.append({'source_unit_id':uid,'formal_path':str(path.relative_to(r)),'old_lock':lock(old),'new_lock':lock(new),'paragraph_count':len(d['segments']),'changes':changes,'all_other_bytes_identical_by_raw_reconstruction':True,'all_other_json_fields_identical':True,'unit_notes_before_after':d['notes'],'all_segment_notes_identical':True})
 units.append(SourceUnit(**next(x for x in allunits if x['source_unit_id']==uid)));paras += [Paragraph(**p) for p in zh]
status=o/'qa-status.tsv'
with status.open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes'])
 for u in units:w.writerow([u.source_unit_id,u.volume_id,str(u.declared_start),'draft',u.critical_sha256,now,'Candidate-only spelling successor; no new paragraph coverage.'])
qa=validate_translation_units(Corpus([],units,paras,[],{}),translation_dir=o/'units',status_path=status,pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True)
assert qa['valid'] and not qa['errors'] and not qa['warnings']
qb=(json.dumps(qa,ensure_ascii=False,indent=2)+'\n').encode();(o/'1505-1506-nether-beast-qa.json').write_bytes(qb)
proof={'schema_version':1,'actual_producer_task_id':'/root/resume_1331_1338_drafts','created_at_utc':now,'scope':'Only SU1505 P1/P54 and SU1506 P16/P20: netherbeast -> nether beast; four inserted ASCII spaces. No semantic revision, no new naming decision, no new paragraph coverage.','formal_explanation':prod,'source_registry':{'path':str(source_path.relative_to(r)),**lock(sb)},'units':unitsproof,'native_qa':{'path':qapath,**lock(qb)},'original_full_bilingual_and_continuous_english_reads':'Inherited unchanged from original cumulative production notes; not rerun. Four carriers and necessary local contexts read anew 2026-11-01 05:05-05:06 UTC.'}
pb=(json.dumps(proof,ensure_ascii=False,indent=2)+'\n').encode();(o/'1505-1506-nether-beast-exact-spans.json').write_bytes(pb)
print('TIME',now);print('QA',json.dumps(qa));print('PROOF',lock(pb));print('QALOCK',lock(qb))
for row in unitsproof:
 print(row['source_unit_id'],'OLD',row['old_lock'],'NEW',row['new_lock'])
 for x in row['changes']:print(x['paragraph_id'],x['en_after'])
