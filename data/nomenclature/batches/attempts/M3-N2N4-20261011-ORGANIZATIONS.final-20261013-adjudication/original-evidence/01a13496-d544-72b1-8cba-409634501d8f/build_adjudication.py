"""Serialize this adjudicator's authored judgments; never edit project inputs."""
from pathlib import Path
import json,csv,hashlib,sys
ROOT=Path('.');JOB=Path(__file__).resolve().parent
C=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013-counter'
PP=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json'
def read(p): return Path(p).read_text(encoding='utf-8-sig')
def obj(p): return json.loads(read(p))
def jl(p): return [json.loads(s) for s in read(p).splitlines() if s]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def put(n,x): (JOB/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert not (JOB/'output-locks.json').exists(),'Frozen output must never be rewritten.'
P=obj(PP);CR=obj(C/'counter-review.json');TASK=json.loads((JOB/'stdout.jsonl').open(encoding='utf8').readline())['thread_id']
rr=list(csv.DictReader((JOB/'authored-item-reasons.tsv').open(encoding='utf8',newline=''),delimiter='\t'))
reasons={x['item_id']:x['reason'] for x in rr}
assert len(rr)==len(reasons)==248 and set(reasons)=={x['item_id'] for x in P['item_records']}
rows=[]
for i,x in enumerate(P['item_records']):
    q=x['exact_current_projection'];s=q['selection']
    rows.append({'item_id':x['item_id'],'item_subject_sha256':x['item_subject_sha256'],'disposition':'accepted',
                 'selected_rendering_id':s['rendering_id'],'canonical_owner_id':q['promotion']['owner_id'],
                 'chinese_form':q['item']['zh_form'],'current_english_main':s['english_main'],'reason':reasons[x['item_id']],
                 'P_item_pointer':f'/item_records/{i}','C_item_pointer':f'/item_reviews/{i}',
                 'reason_reference':'adjudication.md; authored-item-reasons.tsv#'+x['item_id']})
A={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':P['batch_id'],
   'producer_receipt_id':'RCP-20261013-6031','review_receipt_id':'RCP-20261013-6032','review_output_sha256':sha(C/'counter-review.json'),
   'subject_sha256':P['subject_sha256'],'input_manifest_sha256':P['input_manifest_sha256'],'producer_output_sha256':sha(PP),
   'producer_task_id':P['producer_task_id'],'counter_reviewer_task_id':CR['counter_reviewer_task_id'],'adjudicator_task_id':TASK,
   'role':'adjudicator','context_policy':'full-context','status':'completed','disposition':'accepted',
   'disposition_counts':{'accepted':248,'rework-required':0,'unresolved':0},
   'reserved_adjudication_receipt_id':'RCP-20261013-6033','receipt_reservation_only':True,
   'adopted_scope':'Exact locked P 61FFC167… and reviewed C 70E3E2CC…, all 248 current items with full effective in-scope naming uses, conditions and bounded interfaces. Inherit unchanged valid earlier adjudications with their actual identities. The new Five Elements choice and current P strategy/field confirmations are adjudicated here as current P responsibility.',
   'review_conclusion_disposition':'Adopt the 248 current-P recommendations; reject/limit C explanatory errors for Ink/Drifting Cloud, absolute non-transmission, item 24 count, Shengtan spelling and overgeneralized unknown roots, as explicitly recorded in adjudication.md. No alteration or conditional future repair of the reviewed P is required.',
   'acceptance_limit':'No future integration signature, new IDs, registry/receipt entry, other-package literary acceptance, PROJECT/M3 completion or translation authorization. Historical P/C/A, raw and before records stay frozen. Shared carriers are not independent use counts or blanket per-item source assignments.',
   'report':'adjudication.md','reading_boundary':'reading-boundary.json','input_locks':'input-locks.json','qa':'qa.json','item_adjudications':rows}
put('adjudication.json',A)
req=obj(JOB/'request.json')
put('identity.json',{'schema_version':1,'task_id':TASK,'identity_source':'stdout.jsonl first thread.started (host-maintained)',
    'thread_started':json.loads((JOB/'stdout.jsonl').open(encoding='utf8').readline()),'role':'adjudicator','context_policy':'full-context',
    'producer_task_id':P['producer_task_id'],'counter_reviewer_task_id':CR['counter_reviewer_task_id'],
    'distinct_chain':len({TASK,P['producer_task_id'],CR['counter_reviewer_task_id']})==3,
    'model':'gpt-6-astra','reasoning_effort':'xhigh','model_evidence':{'requested_model':req['requested_model'],'requested_effort':req['requested_effort'],'explicit_model_arg':'gpt-6-astra','explicit_reasoning_arg':'model_reasoning_effort="xhigh"'},
    'model_evidence_limit':'Verified host invocation explicitly selects these values; no separate server runtime model attestation is available here. No fallback was requested or performed by this adjudicator.',
    'reserved_receipt_id':'RCP-20261013-6033','formal_receipt_created':False,'owner_or_environment_ID_used_as_signature':False})

# Add exact policy/code dependencies to the existing immutable input locks.
locks=obj(JOB/'input-locks.json');locked={x['path'] for x in locks['files']}
for name in ['AGENTS.md','data/cli-construction/m3-final-remaining-adjudicators-common-20261013.txt','data/governance/schema.md','docs/editorial/codex-governance.md','scripts/novel_pipeline.py']:
    if name not in locked:locks['files'].append({'path':name,'sha256':sha(ROOT/name),'purpose':'actually read rule or applicable schema/validator dependency'})
put('input-locks.json',locks)

docs=[]
events=jl(JOB/'reading-events.jsonl')
for d in obj(C/'reading-boundary.json')['full_text_documents']:
    p=ROOT/d['path'];assert sha(p)==d['sha256']
    own=[e for e in events if e.get('mode')=='doc' and e.get('path')==d['path']]
    docs.append({'path':d['path'],'sha256':sha(p),'total_lines':len(read(p).splitlines()),'A_read_extent':'full text, with separately displayed supplements where a tool response was truncated','own_display_ranges':[[e['start'],e['end']] for e in own],
                 'attribution_limit':'A has read this literary artifact; original source-reading and original literary authorship remain with the recorded P/C/A, not transferred to A.'})
(JOB/'five-elements-source-window.jsonl').write_bytes((C/'five-elements-source-window.jsonl').read_bytes())
chunks=obj(JOB/'reading-chunks.json')
boundary={'schema_version':1,'task_id':TASK,'context_policy':'full-context','completed':True,
  'exact_P_path':PP.relative_to(ROOT).as_posix(),'exact_P_sha256':sha(PP),'exact_C_path':(C/'counter-review.json').relative_to(ROOT).as_posix(),'exact_C_sha256':sha(C/'counter-review.json'),
  'full_text_documents':docs,
  'additional_full_texts':[{'path':(C/'review.md').relative_to(ROOT).as_posix(),'sha256':sha(C/'review.md')},{'path':(C/'reading-boundary.json').relative_to(ROOT).as_posix(),'sha256':sha(C/'reading-boundary.json')},{'path':(C/'work-notes.md').relative_to(ROOT).as_posix(),'sha256':sha(C/'work-notes.md')}, {'path':'build/native-construction/m3-p-names-titles-20261013/final-standard-organizations-v8-20261013/producer-confirmation.md','sha256':sha(ROOT/'build/native-construction/m3-p-names-titles-20261013/final-standard-organizations-v8-20261013/producer-confirmation.md')}],
  'P_and_C_items':{'count':248,'range_zero_based':[0,248],'method':'Actually displayed each item with exact main, all candidates/strategy/status, owner, all normalized substantive strings, variable bindings, reused-template IDs, and complete current C reason. Independently regenerated mapping and reverse-reconstructed all strings against P; see normalization-roundtrip.json. Chinese and short English fields subsequently supplemented. No literary judgment is inferred from hashes.'},
  'effective_current_and_remaining_chain_text':{'source_dictionary_entries':2982,'source_pointer_references':30633,'new_actually_read_texts':1530,'actually_read_chunks':list(range(len(chunks))),'own_display_file':'effective-texts-to-read.jsonl','own_chunk_map':'reading-chunks.json','exact_reuse_proof':'exact-reuse-verification.json','reuse_description':'245 exact strings already read in the full literary documents are reused only against those same strings; all remaining unique current/chain texts displayed in 37 chunks. The first 1575 dictionary entries are current P item text also consumed through the verified item view.'},
  'short_fields':{'carrier_unique_strings':465,'remaining_chain_short_fields':197,'P_unique_short_values':844,'actual_display_supplements':{'short_literary':[[200,290],[290,360]],'chain_short':[[40,52],[140,158]],'P_short':[[125,155],[300,420],[420,535],[687,709]]},'limit':'These are exact string/reference navigation counts, not source-use counts. Technical identifiers, hashes and repeated references are checked mechanically.'},
  'earlier_item_display_supplements':[[20,23],[57,62]],
  'earlier_document_display_supplements':'doc1 59–77; doc2 1–39; doc12 524–534; doc14 51–63; doc20 39–63. Other own event ranges record additional consecutive displays.',
  'new_generated_Chinese_reading':{'critical_sha256':'D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','paragraphs_sha256':'EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204','five_Elements_full_paragraphs':['SU-000298-P0065:P0067','SU-000303-P0005:P0015','SU-000352-P0051:P0053'],'five_Elements_count':17,'five_Elements_copy':'five-elements-source-window.jsonl','Ink_Drifting_Cloud_local_correction':['SU-000618-P0006:P0034','SU-000620-P0061:P0066','SU-000621-P0001:P0003'],'selected_search_hits_only':['SU-000621-P0007'],'reason':'Separate Murong Zhuo Ink Order from the two women; retain Wang Lin’s conditional Corpse Yin inference and later internal thought.'},
  'aggregate_carriers':{'actual_use_current':1247,'actual_use_components':'1239 source routes + 8 package carriers','additional_current':136,'additional_components':'93 CE + 6 current new-P Five Elements + 37 shared-root','exact_P_handoffs':248,'shared_root':37,'shared_additional':3,'shared_package_bounded':47,'interpretation':'Not independent source uses. Shared/context/excluded/cross-word records do not create new direct naming evidence for every associated ID.'},
  'explicit_inheritance':'Full reasoning and names of genuine old P/C/A chains recorded in adjudication.md. Former complete-novel and exclusion-pool reading is inherited at its original scope and authorship, not newly claimed. Old_C_mapping first 211 are old C; final 37 are DN new P records, and have their own C/A chain.',
  'N2_visit_limit':'Read the complete effective local P/C source accounts and their actual-use applicability; no new external browsing or access-date claims. Concept/components/romanization evidence is not an attested whole fictional English name.',
  'out_of_scope':'No whole-book reread, exhaustive exclusions, TP/N0 reopening, unrelated other-package adjudication, installation, future successor acceptance or translation. Complete archive index/hash navigation alone is not a claim to have read every historical raw file.',
  'remaining_required_literary_reading':[]}
put('reading-boundary.json',boundary)
print('Serialized 248 authored A judgments, identity, actual reading boundary and exact input locks; NOT FROZEN.')
