"""Finite validation of this review's exact inputs and coverage; not M3 acceptance."""
from review_support import *
from assemble_review import parse_notes
from collections import Counter

def check():
 prior=readj(JOB/'input-audit.json'); h=readj(P/'handoff-locks.json'); notes=parse_notes()
 ci=readj_first(JOB/'stdout.jsonl');pi=readj_first(P/'stdout.jsonl')
 assert ci==prior['counter_identity'] and pi==prior['producer_identity']
 assert ci['thread_id']!=pi['thread_id']
 checks=[]
 for r in prior['input_checks']+prior['m2_evidence_checks']:
  f=pathlib.Path(r['path']);f=f if f.is_absolute() else ROOT/f
  now=digest(f);checks.append({'path':r['path'],'expected_sha256':r['expected'],'actual_sha256':now,'match':now==r['expected']})
 assert all(r['match'] for r in checks)
 assert digest(P/'handoff-locks.json')==prior['p_handoff_sha256']
 corpus_now=corpus();journal=rows(JOB/'c-reading-journal.jsonl');sent={d['anchor']:d['text_sha256'] for r in journal for d in r['documents']}
 assert all(a in corpus_now and sha(corpus_now[a])==v for a,v in sent.items())
 psets={r['anchor'] for n in ['literal-occurrences','supplement-candidates','context-readings','additional-readings'] for r in rows(P/(n+'.jsonl'))}
 itemids=h['scope']['item_ids']; assert set(notes)==set(itemids)
 itemtext=(JOB/'item-review.md').read_text(encoding='utf-8')
 rowsids=re.findall(r'^\| (NOM-\d{6}) /',itemtext,re.M);assert rowsids==itemids
 units=readj(JOB/'usage-unit-map.json')['units']; plines=(P/'usage-decisions.md').read_text(encoding='utf-8').splitlines()
 assert {u['p_line'] for u in units}=={n for n,l in enumerate(plines,1) if l.startswith('- ')}
 assert all(plines[u['p_line']-1][2:]==u['producer_text'] for u in units)
 assert {i for u in units for i in u['item_ids']}==set(itemids)
 forms=h['scope']['registered_form_ids']; utext=(JOB/'usage-review.md').read_text(encoding='utf-8')
 assert set(re.findall(r'^\| (FORM-\d{6}) \|',utext,re.M))==set(forms)
 ext=readj(JOB/'external-bindings.json');assert [x['key'] for x in ext['sources']]==[f'E{n:02}' for n in range(1,25)]
 owntext='\n'.join((JOB/n).read_text(encoding='utf-8') for n in ['counter-review.md','item-review.md','external-review.md','usage-review.md'])
 anchors=set(re.findall(r'SU-\d{6}(?:-P\d{4}|#heading)',owntext));assert all(a in corpus_now for a in anchors)
 sea={k:v for k,v in corpus_now.items() if '海日' in v};assert len(sea)==10
 alt={k:v for k,v in corpus_now.items() if re.search(r'魂飞(?!魄散).{0,5}散',v)};assert set(alt)=={'SU-001344-P0008'}
 assert 'SU-001344-P0008' not in psets
 ph=h['scope']['kind_counts'];assert ph=={'allusion':64,'poetic-compound':85,'scripture-or-text':25}
 report={'role':'counter-reviewer','task_id':ci['thread_id'],'producer_task_id':pi['thread_id'],'status':'completed','recommendation':'rework-required','accepted':False,'checked_at':datetime.now(timezone.utc).isoformat(),'kind_counts':ph,'item_rows':len(rowsids),'registered_forms':forms,'p_usage_units_checked':len(units),'n4_item_coverage':len({i for u in units for i in u['item_ids']}),'external_groups':24,'all_rechecked_input_hashes_match':True,'hash_checks':checks,'p_handoff_sha256':digest(P/'handoff-locks.json'),'p_documents':{'counts':prior['row_counts'],'union':len(psets),'types':prior['document_types'],'literal_occurrences':prior['literal_occurrences']},'c_source_documents':{'sent_unique':len(sent),'sent_sessions':len(journal),'overlap_with_p_documents':len(set(sent)&psets),'outside_p_document_union':len(set(sent)-psets),'anchors_with_text_sha256':sent,'limits':'Actual source views, duplicates de-duplicated; truncated relevant portions subsequently reread. Counts alone are not literary-reading certification. Does not include P/M2 prose or external-language pages.'},'narrow_new_checks':{'hai_ri_anchors':list(sea),'hai_ri_owner_limit':'Nine 生 instances stay NOM-000875/FORM-000011; one 升 stays NOM-003283; interface review only.','hunfei_variant_anchors':list(alt),'new_variant_not_in_p_attachments':True},'literary_limits':['No A disposition or accepted receipt','No formal M3 pipeline validation: no governed payload installed or assembled','No whole-project or future subject/projection certification','No independent exhaustive negative-source survey','Original M2 identities preserved in inherited-m2-bindings.json']}
 writej('c-checks.json',report)
 print(json.dumps({k:v for k,v in report.items() if k in ['task_id','recommendation','accepted','item_rows','kind_counts','registered_forms','p_usage_units_checked','n4_item_coverage','external_groups','all_rechecked_input_hashes_match']},ensure_ascii=False,indent=2))

if __name__=='__main__':check()
