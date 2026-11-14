from pathlib import Path
import sys,json,csv,datetime,hashlib
sys.dont_write_bytecode=True
root=Path('.');s=Path(__file__).resolve().parent
sys.path.insert(0,str(root));from scripts.novel_pipeline import Corpus,SourceUnit,Paragraph,validate_translation_units
n=int(sys.argv[1]);uid=f'SU-{n:06}';source=json.loads((s/f'{uid}.source.json').read_text());doc=s/(sys.argv[2] if len(sys.argv)>2 else f'{uid}.json')
q=s/'qa'/uid;q.mkdir(parents=True,exist_ok=True);(q/f'{uid}.json').write_bytes(doc.read_bytes());status=s/'qa'/f'{uid}-status.tsv'
with status.open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes']);u=source['unit'];w.writerow([uid,u['volume_id'],str(u['declared_start']),'draft',u['critical_sha256'],datetime.datetime.now(datetime.timezone.utc).isoformat(),'candidate validation only; not formal installation'])
report=validate_translation_units(Corpus([],[SourceUnit(**source['unit'])],[Paragraph(**p) for p in source['paragraphs']],[],{}),translation_dir=q,status_path=status,pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True)
p=s/f'qa-SU{n}.json';p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False));assert report['valid'] and not report['errors'] and not report['warnings'];print('REPORT',len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest().upper());print('UNIT',len(doc.read_bytes()),hashlib.sha256(doc.read_bytes()).hexdigest().upper())
