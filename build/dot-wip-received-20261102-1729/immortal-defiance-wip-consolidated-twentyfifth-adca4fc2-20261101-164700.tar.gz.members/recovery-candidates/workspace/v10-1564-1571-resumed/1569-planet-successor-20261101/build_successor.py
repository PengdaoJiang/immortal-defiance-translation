from pathlib import Path
import json,hashlib,sys,csv,datetime
sys.dont_write_bytecode=True
r=Path('.');o=r.parent/'v10-1564-1571-resumed/1569-planet-successor-20261101';base=o.parent;sys.path.insert(0,str(r));from scripts.novel_pipeline import Corpus,SourceUnit,Paragraph,validate_translation_units
sha=lambda b:hashlib.sha256(b).hexdigest().upper()
lock=lambda b:{'bytes':len(b),'sha256':sha(b)}
p=r/'translation/en/units/SU-001569.json';old=p.read_bytes();j=json.loads(old);src=json.loads((base/'SU-001569-source.json').read_bytes());actual=[]
for line in (r/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open():
 x=json.loads(line)
 if x['source_unit_id']=='SU-001569':actual.append(x)
assert actual==src
nums=[1,3,4,6,7,8,9,10,12,15,16,17];spans=[];new=old
for n in nums:
 en=j['segments'][n-1]['en'];assert en.count('Suzaku')==1
 eb=json.dumps(en,ensure_ascii=False).encode();assert old.count(eb)==1
 pos=old.index(eb)+eb.index(b'Suzaku');after=en.replace('Suzaku','Vermilion Bird Planet')
 spans.append({'source_anchor':src[n-1]['paragraph_id'],'source_line':src[n-1]['source_line'],'critical_sha256':src[n-1]['critical_sha256'],'patch_ids':src[n-1]['patch_ids'],'zh_critical':src[n-1]['zh_critical'],'json_pointer':f'/segments/{n-1}/en','old_complete_en':en,'new_complete_en':after,'old_utf8':lock(en.encode()),'new_utf8':lock(after.encode()),'note_state':'absent/unchanged','raw_offset_zero_based':pos,'old_span':'Suzaku','new_span':'Vermilion Bird Planet'})
for x in reversed(spans):
 a=x['raw_offset_zero_based'];assert new[a:a+6]==b'Suzaku';new=new[:a]+b'Vermilion Bird Planet'+new[a+6:]
nj=json.loads(new);exp=json.loads(old)
for n in nums:exp['segments'][n-1]['en']=exp['segments'][n-1]['en'].replace('Suzaku','Vermilion Bird Planet')
assert nj==exp and new.count(b'Suzaku')==0 and len(new)-len(old)==180
assert nj['notes']==j['notes'] and len(nj['segments'])==66 and all('notes' not in x for x in nj['segments'])
(o/'SU-001569-before.json').write_bytes(old);(o/'SU-001569-r2.json').write_bytes(new)
proof={'actual_producer':'/root/resume_1331_1338_drafts','scope':'SU1569 only: twelve explicitly assigned planet-name spans; replacement only, no new paragraph coverage','formal_target':'translation/en/units/SU-001569.json','old':lock(old),'new':lock(new),'spans':spans,'raw_reconstruction_exact':True,'all_other_bytes_fields_and_first_notes_unchanged':True,'source_registry_exact_match':True,'source_unit_critical_sha256':j['source_critical_sha256'],'net_new_coverage':0}
(o/'1569-planet-exact-spans.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
u=next(x for x in json.loads((base/'source-units.json').read_text()) if x['source_unit_id']=='SU-001569');q=o/'qa-units';q.mkdir(exist_ok=True);(q/'SU-001569.json').write_bytes(new)
with (o/'qa-status.tsv').open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes']);w.writerow([u['source_unit_id'],u['volume_id'],u['declared_start'],'draft',u['critical_sha256'],datetime.datetime.now(datetime.timezone.utc).isoformat(),'Candidate replacement only; root alone installs.'])
rep=validate_translation_units(Corpus([],[SourceUnit(**u)],[Paragraph(**x) for x in src],[],{}),translation_dir=q,status_path=o/'qa-status.tsv',pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True);assert rep['valid'] and not rep['warnings'];(o/'1569-planet-candidate-qa.json').write_text(json.dumps(rep,indent=2)+'\n');print(json.dumps(rep,indent=2));print('OLD',lock(old),'NEW',lock(new));print('LOCALLY READ RESULT')
for n in range(1,18):print(n,nj['segments'][n-1]['en'])
