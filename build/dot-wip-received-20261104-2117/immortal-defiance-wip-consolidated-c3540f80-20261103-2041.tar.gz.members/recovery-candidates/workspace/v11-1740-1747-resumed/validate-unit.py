from pathlib import Path
import sys,json,csv
b=Path(__file__).parent; x=json.loads((b/'source-reading.json').read_text());unit=sys.argv[1]; fields=['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes']
with (b/f'technical/qa-{unit}-status.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=fields,delimiter='\t');w.writeheader()
 for p in sorted((b/f'working/qa-{unit}').glob('*.json')):
  d=json.loads(p.read_text());u=x['units'][d['source_unit_id']];w.writerow(dict(zip(fields,[d['source_unit_id'],'V11',str(u['declared_start'])+(f"#{u['declared_occurrence']}" if u['declared_occurrence']>1 else ''),'draft',d['source_critical_sha256'],'2026-11-02','Candidate validation only; M5 draft.'])))
sys.path.insert(0,'scripts');import novel_pipeline as n
*_,c,sha=n._current_corpus_for_assembly();r=n.validate_translation_units(c,translation_dir=b/f'working/qa-{unit}',status_path=b/f'technical/qa-{unit}-status.tsv',pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True);(b/f'technical/qa-{unit}-native.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps(r,ensure_ascii=False))
