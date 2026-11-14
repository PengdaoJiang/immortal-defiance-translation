from pathlib import Path
import json,sys,csv,datetime,hashlib
sys.dont_write_bytecode=True;r=Path.cwd();o=Path(__file__).resolve().parent;sys.path.insert(0,str(r));from scripts.novel_pipeline import Corpus,SourceUnit,Paragraph,validate_translation_units
no=int(sys.argv[1]);uid=f'SU-{no:06}';u=next(SourceUnit(**x) for x in json.loads((o/'source-units.json').read_text()) if x['source_unit_id']==uid);q=o/f'qa-{no}-r2-final';q.mkdir(exist_ok=True);(q/f'{uid}.json').write_bytes((o/f'{uid}-r2.json').read_bytes());st=o/f'qa-{no}-r2-final-status.tsv'
with st.open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes']);w.writerow([uid,u.volume_id,str(u.declared_start),'draft',u.critical_sha256,datetime.datetime.now(datetime.timezone.utc).isoformat(),'candidate only'])
rep=validate_translation_units(Corpus([],[u],[Paragraph(**x) for x in json.loads((o/f'{uid}-source.json').read_text())],[],{}),translation_dir=q,status_path=st,pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True);assert rep['valid'] and not rep['errors'] and not rep['warnings'];f=o/f'{no}-r2-candidate-qa-report.json';f.write_text(json.dumps(rep,indent=2)+'\n');print(f.name,len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
