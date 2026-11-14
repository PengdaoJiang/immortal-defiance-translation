from pathlib import Path
import sys,dataclasses,json,hashlib,datetime,re
sys.dont_write_bytecode=True
r=Path('.');b=r.parent;s=Path(__file__).resolve().parent;sys.path.insert(0,str(r))
from scripts.novel_pipeline import _current_corpus_for_assembly
old=[]
for n in range(1668,1676):
 uid=f'SU-{n:06}';assert not (r/f'translation/en/units/{uid}.json').exists();old.extend(str(p) for p in b.glob(f'*/{uid}*') if p.parent!=s)
assert not old
entry=(r/'docs/workflow/continuation-20260919.md').read_text();matches=[line for line in entry.splitlines() if re.search(r'(?:SU[- ]*0*(?:1668|1669|1670|1671|1672|1673|1674|1675)\b|1668[–—-]1675)',line)]
config,source,lines,records,corpus,crit=_current_corpus_for_assembly();out=[]
for n,count in zip(range(1668,1676),[66,57,61,60,51,54,62,47]):
 uid=f'SU-{n:06}';u=next(x for x in corpus.units if x.source_unit_id==uid);ps=[p for p in corpus.paragraphs if p.source_unit_id==uid];assert len(ps)==count
 doc={'unit':dataclasses.asdict(u),'paragraphs':[dataclasses.asdict(p) for p in ps]};raw=(json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode();(s/f'{uid}.source.json').write_bytes(raw);out.append({'source_unit_id':uid,'paragraphs':len(ps),'source_heading':u.heading_critical,'critical_sha256':u.critical_sha256,'source_file_sha256':hashlib.sha256(raw).hexdigest().upper(),'source_file_bytes':len(raw),'unit_patch_ids':u.patch_ids,'paragraph_patches':{p.paragraph_id:p.patch_ids for p in ps if p.patch_ids}})
meta={'task_id':'/root/resume_1307_1314_drafts','extracted_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'native_interface':'scripts.novel_pipeline._current_corpus_for_assembly','global_critical_sha256':crit,'global_critical_bytes':len(('\r\n'.join(q.text for q in records)+'\r\n').encode()),'total_units':8,'total_paragraphs':sum(x['paragraphs'] for x in out),'bounded_existing_candidates':old,'entry_actual_range_matches':matches,'units':out};(s/'source-extraction.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n');print(json.dumps(meta,ensure_ascii=False,indent=2));print('V11 CONTRACT',[line for line in (r/'data/editorial/translation-volume-plan.tsv').read_text().splitlines() if 'TR-V11' in line])
