from pathlib import Path
import csv,datetime,hashlib,json,sys
sys.dont_write_bytecode=True;r=Path.cwd();o=Path('[historical staging path omitted]');sys.path.insert(0,str(r))
from scripts.novel_pipeline import Corpus,SourceUnit,Paragraph,validate_translation_units
units=[SourceUnit(**u) for u in json.loads((o/'source-units.json').read_text()) if (o/(u['source_unit_id']+'.json')).exists()];q=o/'qa-units';q.mkdir(exist_ok=True);paras=[]
for u in units:
 p=next(v for v in [o/'r3'/(u.source_unit_id+'.json'),o/'r2'/(u.source_unit_id+'.json'),o/(u.source_unit_id+'.json')] if v.exists());d=json.loads(p.read_text());assert len(d['segments'])==u.paragraph_count;assert [x['source_paragraph_ids'] for x in d['segments']]==[[f'{u.source_unit_id}-P{i:04}'] for i in range(1,u.paragraph_count+1)];(q/p.name).write_bytes(p.read_bytes());paras += [Paragraph(**p) for p in json.loads((o/(u.source_unit_id+'-source.json')).read_text())]
with (o/'qa-status.tsv').open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes'])
 for u in units:w.writerow([u.source_unit_id,u.volume_id,str(u.declared_start),'draft',u.critical_sha256,datetime.datetime.now(datetime.timezone.utc).isoformat(),'Temporary candidate-only projection; no formal installation.'])
rep=validate_translation_units(Corpus([],units,paras,[],{}),translation_dir=q,status_path=o/'qa-status.tsv',pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True);(o/'candidate-qa-report.json').write_text(json.dumps(rep,indent=2)+'\n');print(json.dumps(rep,indent=2));assert rep['valid'] and not rep['warnings']
for p in sorted(o.glob('production-notes-*.md')):
 b=p.read_bytes();print(p.name,len(b),hashlib.sha256(b).hexdigest().upper())
