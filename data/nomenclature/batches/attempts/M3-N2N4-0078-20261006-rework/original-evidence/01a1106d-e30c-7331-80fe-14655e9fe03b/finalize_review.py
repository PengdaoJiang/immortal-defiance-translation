"""Materialize this C's already-written judgments and read scope; no literary inference.

Run only while this job is an unfrozen draft. Hash checks are mechanical; the
findings were decided by task 01a1106d-e30c-7331-80fe-14655e9fe03b after reading.
"""
import collections, hashlib, json, pathlib, re

ROOT=pathlib.Path(r'.')
JOB=pathlib.Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-01'
C0=ROOT/'build/cli-construction/m3-0078-complete-counter-20261006-l/job-01'
C='01a1106d-e30c-7331-80fe-14655e9fe03b'
def j(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p): return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines()]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def write(name,value): (JOB/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
ov=jl(P/'M3-N2N4-0078-use-adaptation.jsonl')
pars={x['paragraph_id']:x for x in jl(ROOT/'build/manifests/paragraphs.jsonl')}
def evidence(n):
    x=ov[n-1]
    return dict(overlay_line=n,record=x,zh_critical=pars.get(x.get('paragraph_id'),{}).get('zh_critical'))
def anchors_for_term(term):
    out=[]
    for pid,p in pars.items():
        for m in re.finditer(re.escape(term),p['zh_critical']):
            out.append(dict(paragraph_id=pid,source_critical_sha256=p['critical_sha256'],source_span=dict(start=m.start(),end=m.end(),surface=term),zh_critical=p['zh_critical']))
    return out
xiang=anchors_for_term('向家老祖')
local_missing=[x for x in xiang if x['paragraph_id'].startswith('SU-001476-') and x['paragraph_id'] not in ('SU-001476-P0002','SU-001476-P0019')]
findings=[
 dict(id='R1',disposition='necessary-literary-rework',item_ids=['NOM-000101'],summary='Two explicit lists are reduced to Situ and the others; determine a minimal phrase retaining all explicitly named participants and their order.',overlay_lines=[106,130],evidence=[evidence(106),evidence(130)],other_list_rows_retain_with_scope=[76,77,97,98,100,101]),
 dict(id='R2',disposition='necessary-literary-rework',item_ids=['NOM-000706','NOM-000970'],summary='Three of the 195 retained genitive records still need explicit participant or first-person framing; the other 192 may retain genitive/attributive adaptation subject to sentence scope.',overlay_lines=[269,272,337],evidence=[evidence(n) for n in (269,272,337)],relations={'269':'Tang Yanfeng sets aside his feud WITH Shengong Hu; do not make the grievance simply Shengong Hu\'s.','272':'Zhan Konglie refrains out of consideration for Shengong Hu, not because the source states Shengong Hu\'s own reasons.','337':'Sima Mo himself addresses his sister; retain first-person self-naming emphasis.'}),
 dict(id='R3',disposition='necessary-literary-rework',item_ids=['NOM-001646'],summary='Two supplied title uses are valid; fourteen further occurrences in the very same capture/self-naming scene lack exact routing.',overlay_lines=[368,369,370],local_missing_anchors=local_missing,adjacent_scene_anchors=[x for x in xiang if x['paragraph_id'].startswith(('SU-001475-','SU-001477-'))],limit='41 exact phrase hits in 38 paragraphs read, not all assigned to Donglin Tai. No search/review of the 500 Donglin residual strings.'),
 dict(id='R4',disposition='necessary-literary-rework',item_ids=['NOM-001836'],summary='wandering cultivator adds itinerancy to the source status 散修; preserve the status sense in this short phrase.',overlay_lines=[372],evidence=[evidence(372)],retained='Demon Lord, Shangguan Mo and the corrected P0032/P0034/P0037 disclosure sequence.'),
 dict(id='R5',disposition='representation-follow-through-for-retained-choices',item_ids=['NOM-000101','NOM-000970','NOM-001836','NOM-000561','NOM-000706','NOM-000981'],summary='The following choices can be retained but their English phrases consume more than the name-only source span or repeat a scene-level explanation. Do not perform blind inline name-span substitution.',expanded_title_or_kin_phrase_lines=[17,53,54,56,57,58,71,79,80,81,84,88,116],f2_rewrite_lines=[177,180,183,216,230,265,282,309,334,341,342],scene_compositions=[{'lines':[367,378],'relation':'same plea; one positive interface, one voice explanation; not two uses'},{'lines':[140,379],'relation':'name-only output and encompassing question; retain source hesitation and lack of recognition'},{'lines':[7,374],'relation':'same Brother Shangguan address'},{'lines':[373],'relation':'title-plus-name scene contains two predecessor rows; compose once'},{'lines':[372,375,376,377],'relation':'larger source phrase or speaker frame encompasses predecessor name(s); not independent additional uses'}]),
 dict(id='C1',disposition='recommend-no-new-stable-title-form',item_ids=['NOM-001836'],summary='Old Demon Shangguan is suitable locally; the surname plus evaluative 老魔 does not establish an independently governed stable title in the supplied evidence. Keep this use in N4; do not infer FORM approval from phrase approval.',overlay_lines=[364],evidence=[evidence(364)],schema_read='data/nomenclature/schema.md:49; governed surface relationships are registered, but not every compositional address thereby becomes a stable title.',existing_chinese_dependencies='FORM-000201 first anchor and 黑衣魔君 title surface retain the prior substantive P/C/A decisions; both remain uninstalled in reviewed inputs.'),
]
rework_by_item={'NOM-000101':['R1'],'NOM-000706':['R2'],'NOM-000970':['R2'],'NOM-001646':['R3'],'NOM-001836':['R4','C1']}
unchanged={'NOM-002686','NOM-001893','NOM-001343'}
items=[]
for x in j(P/'M3-N2N4-0078-literary-choices.json')['items']:
    ident=x['item_id']
    items.append(dict(item_id=ident,english_name=x['producer_english_choice'],name_recommendation='retain',use_recommendation=('necessary-rework' if ident in rework_by_item else 'inherit-separable-conclusion-no-new-full-name-review' if ident in unchanged else 'adopt-with-stated-limits'),finding_ids=rework_by_item.get(ident,[]),formal_acceptance=False))
write('review-evidence.json',dict(counter_reviewer_task_id=C,producer_task_id='01a1104f-6785-7e80-a515-e16f4ef672c5',batch_id='M3-N2N4-0078',recommendation='rework-required',formal_acceptance=False,findings=findings,item_recommendations=items,exact_xiang_phrase_bounded_read_set=xiang,coordinate_rule='Python Unicode code-point offsets into unchanged generated zh_critical; end exclusive. No new P English has been generated.'))

extra_ids='''SU-000783-P0001 SU-000783-P0002 SU-000783-P0003 SU-001413-P0041 SU-001413-P0042 SU-001413-P0043 SU-001413-P0044 SU-001413-P0045 SU-001413-P0046 SU-001413-P0047 SU-001418-P0013 SU-001418-P0014 SU-001418-P0015 SU-000136-P0031 SU-000136-P0032 SU-000136-P0033 SU-000136-P0034 SU-000136-P0035 SU-000136-P0036 SU-000136-P0037 SU-000138-P0003 SU-000138-P0004 SU-000138-P0005 SU-000145-P0047 SU-000151-P0004 SU-000151-P0006 SU-001412-P0061 SU-001412-P0062 SU-001412-P0063 SU-001412-P0064 SU-001412-P0065 SU-001414-P0073 SU-001414-P0074 SU-001263-P0012 SU-000807-P0013 SU-000807-P0021 SU-001410-P0029'''.split()
body_ids=sorted({x['paragraph_id'] for x in ov if 'paragraph_id' in x})
direct_ids=sorted(set(body_ids)|set(extra_ids)|{x['paragraph_id'] for x in xiang})
write('reading-scope.json',dict(counter_reviewer_task_id=C,method='All 393 overlay records and actual English read by C. Full generated Chinese paragraphs for the 379 body/scene records were displayed and read in numbered batches; counts below enumerate that actual read set, not automated acceptance.',overlay_record_count=393,record_types=dict(collections.Counter(x['record_type'] for x in ov)),body_scene_records=379,body_overlay_unique_paragraphs=348,body_overlay_paragraph_ids=body_ids,additional_context_paragraph_ids=sorted(set(extra_ids)-set(body_ids)),exact_xiang_title_paragraphs=sorted({x['paragraph_id'] for x in xiang}),all_direct_read_unique_paragraph_count=len(direct_ids),all_direct_read_paragraphs=[dict(paragraph_id=pid,critical_sha256=pars[pid]['critical_sha256']) for pid in direct_ids],headings=[x['source_unit_id'] for x in ov if x['record_type'].startswith('chapter-title')],genitive_judgment=dict(total=206,producer_rewrites=11,producer_retained=195,retained_requiring_specific_followup=[269,272,337],other_retained_genitives_usable_with_sentence_scope=192),exclusions=dict(mechanical_anchor_checks=115,rationale_groups_read=12,direct_context_spot_checks=['SU-001263-P0012','SU-001410-P0028','SU-001410-P0030','SU-001412-P0063'],spot_check_rows=7,exclusion_reclassified_as_positive_interface=1,remaining_rows=114,scope_limit='Other exclusions inherit prior locked reading and decisions; no exhaustive new context review or proof of zero omissions.'),inheritance=dict(three_separable_items=sorted(unchanged),unchanged_full_name_contexts='Not independently reread in full. Inherit P/C/A chain under stated scope.',old_counter_review_task_id='01a1102e-451e-7c93-913c-1a38b30da45f',original_name_analysis_task_id='01a10fb7-ab26-78a3-9cf1-2f65c61c3970',original_use_reading_task_id='01a10fb7-ab3a-7971-adf1-be9f64f3fffa'),nonclaims=['No final subject or manifest computed.','No standard m3-assemble, full baseline validation or final acceptance performed.','No new live web/PDF/source access; source review inherits locked prior accesses.','No 500-Donglin-string reread, no complete new exclusion review, no three unchanged items reread.','No code-generated literary acceptance.']))

src=j(C0/'source-checks.json')
write('source-scope.json',dict(counter_reviewer_task_id=C,current_review_date='2026-10-06',new_network_access=False,access_attribution='All visit descriptions, access dates and PDF digest below belong to predecessor C 01a1102e-451e-7c93-913c-1a38b30da45f (2026-10-06), or original P/auxiliary as specifically stated. Current C read the locked source-checks and challenged support/applicability against current P; no new full-paper reading is asserted.',inherited_source_check_sha256=sha(C0/'source-checks.json'),inherited_access_date=src['access_date'],inherited_records=src['records'],current_disposition='Retain limited professional English support and corrected Bender printed p.50 / zero-based PDF index49. Apply correction to both ENPR-001724 locator and Bender source notes. The composite fictional titles are literary constructions, not attested complete source translations.',interfaces=['Fellow Daoist is local fictional social address, not religious membership.','Senior Brother needs local speaker/seniority evidence.','Vermilion Bird in a questioned chapter title leaves owner unresolved.','Sect Master remains the NOM-002005 interface.'],prohibited_sources_used=False))

# Freeze only after the report and generated supporting records have been checked.
# This script deliberately does not create the final handoff lock.
print(json.dumps(dict(findings=len(findings),item_recommendations=len(items),direct_unique_paragraphs=len(direct_ids),same_scene_missing_xiang_uses=len(local_missing),source_records=len(src['records'])),ensure_ascii=False))
