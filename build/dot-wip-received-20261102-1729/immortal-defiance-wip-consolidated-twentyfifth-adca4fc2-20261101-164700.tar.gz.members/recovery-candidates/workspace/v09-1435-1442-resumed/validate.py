from pathlib import Path
import sys,json,csv
b=Path(__file__).parent; x=json.loads((b/'source-reading.json').read_text());fields=['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes']
with (b/'candidate-status.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=fields,delimiter='\t');w.writeheader()
 for p in sorted((b/'candidates').glob('*.json')):
  d=json.loads(p.read_text());u=x['units'][d['source_unit_id']];w.writerow(dict(zip(fields,[d['source_unit_id'],'V09',u['declared_start'],'draft',d['source_critical_sha256'],'2026-10-30','Candidate validation only; M5 draft.'])))
sys.path.insert(0,'scripts');import novel_pipeline as n
*_,c,sha=n._current_corpus_for_assembly();r=n.validate_translation_units(c,translation_dir=b/'candidates',status_path=b/'candidate-status.tsv',pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True);(b/'candidate-qa.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps(r,ensure_ascii=False))
