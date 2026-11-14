from pathlib import Path
import json,csv,sys
b=Path(__file__).resolve().parents[1];out=b/'final-candidates';ds=[json.loads(p.read_text()) for p in sorted(out.glob('*.json'))];src=json.loads((b/'source-reading.json').read_text());fields=['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes'];st=b/f'final-{sys.argv[1]}-status.tsv'
with st.open('w') as f:
 w=csv.DictWriter(f,fieldnames=fields,delimiter='\t');w.writeheader()
 for j in ds:
  u=src['units'][j['source_unit_id']];w.writerow(dict(zip(fields,[j['source_unit_id'],'V10',u['declared_start'],'draft',j['source_critical_sha256'],'2026-10-31','Candidate validation only.'])))
sys.path.insert(0,'scripts');import novel_pipeline as n
print('QA load',flush=True);*_,c,sha=n._current_corpus_for_assembly();r=n.validate_translation_units(c,translation_dir=out,status_path=st,pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True);(b/f'final-{sys.argv[1]}-qa.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps(r,ensure_ascii=False),flush=True)
