import json,collections
import review_tools as t
import inspect_current as c
def write(name,data):
 (t.JOB/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
events=[json.loads(s) for s in (t.JOB/'reading-events.jsonl').read_text(encoding='utf8').splitlines()]
full={}
for e in events:
 if e['mode']=='full-text-lines':
  x=full.setdefault(e['resolved_path'],{'path':e['resolved_path'],'sha256':e['sha256'],'total_lines':e['detail']['total'],'ranges':[]})
  x['ranges'].append([e['detail']['start'],e['detail']['end']])
for x in full.values():
 covered={n for a,b in x['ranges'] for n in range(a,b+1)}
 x['undisplayed_line_numbers']=sorted(set(range(1,x['total_lines']+1))-covered)
 x['reading_limit']='Full literary text read; originally truncated console spans separately supplemented, not deemed read from a truncated call alone.'
out={
 'task_id':'01a1344d-3570-7331-891b-3550333ecef8','context_policy':'isolated-context',
 'exact_P_sha256':t.sha(t.resolve(t.PP)),
 'status':'complete counter-review reading for this exact 248-item package; not full-book rereading or A acceptance',
 'full_text_documents':list(full.values()),
 'other_previously_read_same_version':['AGENTS.md','data/governance/schema.md','docs/editorial/codex-governance.md','build/native-construction/m3-p-names-titles-20261013/final-standard-organizations-v8-20261013/producer-confirmation.md'],
 'governance_reading_limit':'novel_pipeline.py only applicable required-key and M3 review validation/canonical-hash functions, not the entire script.',
 'item_record_reading':{
  'count':248,'indices_inclusive':[0,247],'view':'normalized-items.jsonl',
  'method':'All item main/candidate/strategy headers and all new normalized long literary strings read. Identical text after the recorded literal substitutions is reused with explicit per-item mappings; this is not paraphrase or similarity matching. Owner/naming/source/conditions paths remain linked to exact P.',
  'normalization_caveat':'A short root substitution can occur within a longer Chinese word; the recorded original variable and exact source path control interpretation, not the display token.',
  'truncation_supplements':[[25,29],[50,51],[69,71],[89,92]],
  'short_metadata':'Names, candidate statuses and enums shown in item headers; reference IDs/hashes/empty fields mechanically checked. 465 short carrier strings and 197 chain short fields separately displayed; these counts include metadata/history, not unique naming uses.',
  'authored_judgments':'authored-item-reasons.tsv contains 248 individually authored reasons; assemble_review.py formats them and never decides literary recommendations from names or counts.'
 },
 'current_carriers':[
  {'name':n,'rows':len(c.rows(n)),'sha256':c.assets[n]['sha256'],'mode':('shared boundary and bounded cross-package interface only; no independent adoption of other packages' if n=='shared-package-bounded-records.jsonl' else 'exact substantive text, conditions and retained parent paths; identical repeated text read once')}
  for n in c.assets if n.endswith('.jsonl')
 ],
 'exact_leaf_reading':{
  'corpus':'exact-text-units.jsonl','all_parent_references':'exact-text-references.jsonl',
  'P_units':'0:1575 via full normalized current item reading; no need to redisplay the same full strings',
  'current_units':'1575:2391 all, including supplement 1714:1721 for a truncated call',
  'handoff_units':'2391:2880:191 exact substrings in already fully read documents; remaining248 exact selection source rows (211 C +37 P) with shared reason dictionary;50 remaining full texts. Mapping gap139:165 separately shown.',
  'shared_units':'2880:2982 all read for routing/history and bounded interface; not literary authorship for the other packages',
  'handoff_reuse':'handoff-exact-reuse.json and handoff-read-remainder.json; matched means exact substring, not semantic similarity',
  'additional_C_attachments':'remaining-chain-texts.json retains1706 field references, with368 newly displayed exact texts; other fields are byte-identical to previously read current texts/narratives. chain-short-fields.json supplements short forms/statuses.',
  'warning':'The variable old_C_mapping inside the handoff helper names a mixed navigation view: first211 rows are old C, final37 are new P choices. It is not a claim that all248 rows were authored by the old C.'
 },
 'effective_literary_chains':[
  {'scope':'old211 main choices, N2, full actual-use reasoning','producer':['01a1146c-1b1a-7370-b96d-711e435754fe','01a1154b-0619-7b21-9068-17975ec2f440'],'counter':'01a11594-d8fa-7712-8fcf-db32db5b1009','adjudicator':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','A':'data/nomenclature/batches/attempts/M3-organizations-20261007-complete/adjudication.md','disposition':'inherit unchanged valid parts, with the following actual local successors; W unavailable original runtime is not recreated, AY inherited same-byte literary copies are used'},
  {'scope':'BU R1/R2 shared names and40 uses; River/Rendaoxian','producer':['01a115cd-de0c-7452-a7ac-7ee26fbe544e'],'counter':'01a115e5-73f1-78a1-a863-8cfd7e819df7','adjudicator':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','A':'data/nomenclature/batches/attempts/M3-organizations-20261007-local-second/adjudication.md','disposition':'inherit exact named scope; old U15 elder is not current'},
  {'scope':'1195P3 elderly-man successor','producer':['01a11600-c1a2-7573-8069-b08c471507ae'],'counter':'01a11617-3102-7ad1-b404-4a35f1b239ed','adjudicator':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','A':'data/nomenclature/batches/attempts/M3-organizations-20261007-old-man-final/adjudication.md','disposition':'overrides BU/BW U15 locally; other valid39 inherited, no age-to-office inference'},
  {'scope':'Changzun CE/CG complete use chain and bounded title interfaces','producer':['01a1161c-b448-7dc0-a222-1cd94c6b4898'],'counter':'01a11632-d627-70c3-ad2e-8ec63762c807','adjudicator':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','A':'data/nomenclature/batches/attempts/M3-changzun-20261007-local-final/adjudication.md','disposition':'adopted current Council root and larger spans, no revival of older Assembly choice or rollback of unrelated substrings'},
  {'scope':'37 added objects,7 bounded interfaces,2 White Tiger actual uses','producer':['01a1297d-1162-70e3-b7ba-21fb1825e04c'],'counter':'01a129a2-1bd1-7552-8c99-f378d1f3aec5','adjudicator':'01a129b9-00ce-76c1-a92b-a0c0e08cc2da','A':'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/adjudication.md','disposition':'retain exact choices/uses with five-span English holds locally superseded by the next chain; F03 already adopted'},
  {'scope':'five source spans/four complete English units, F01/F02/F04','producer':['01a129cd-cb95-7520-9c80-fdb5029140d2'],'counter':'01a129d9-b433-7283-905f-1a4ddb7b93f0','adjudicator':'01a129e3-2cf5-7fe3-8672-f39ea09afbe3','A':'data/nomenclature/batches/attempts/M3-organizations-five-spans-20261011-final/adjudication.md','disposition':'retain exact successor complete units and all local limits; no main-name re-selection'},
 ],
 'Chinese_interface_limit':'Read the three relevant Chinese final adjudications to preserve minimum sense, source spelling and identity boundaries; do not claim new full rereading/re-adjudication of upstream Chinese/M2 research or its exclusion pool.',
 'new_P_independent_review':'225 strategy representations,8 typed confirmations,27 exact organization fields,72 owner fields and new1897 Five Elements reviewed as current P responsibility, with unchanged literary choices inherited. They are not separate item/use counts or old A enum decisions.',
 'specific_new_Chinese_reading':{'paragraphs':17,'windows':['SU-000298-P0065:SU-000298-P0067','SU-000303-P0005:SU-000303-P0015','SU-000352-P0051:SU-000352-P0053'],'reason':'School/art lexical connection and subject/quantity/negative membership boundaries for the new Five Elements P','artifact':'five-elements-source-window.jsonl'},
 'N2_reading':'Full old and additions source explanations and source counter-reviews; current correspondence/precedent and linked-source purposes. No new external browsing, date replacement or whole-fictional-name attestation; only248 actual members are reviewed.',
 'not_claimed':['rereading the entire Chinese novel or all10243 historical candidate paragraphs','new independent checks of every old exclusion','literary reading of every file in the global evidence archive','re-adjudication of other packages or M1/M2/TP/N0','Sol end-to-end delivery work','M2 guard or M3 PROJECT acceptance','new registry entries or A authority'],
 'events':'reading-events.jsonl','input_locks':'input-locks.json','applicable_QA':['format-qa.json','scope-qa.json']
}
write('reading-boundary.json',out)
print(json.dumps({'full_text_documents':len(full),'range_gaps':sum(len(x['undisplayed_line_numbers']) for x in full.values()),'item_count':248},ensure_ascii=False))
