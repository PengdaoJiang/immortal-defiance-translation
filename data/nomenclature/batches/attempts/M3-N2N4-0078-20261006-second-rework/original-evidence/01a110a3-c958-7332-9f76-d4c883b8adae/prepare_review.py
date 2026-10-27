"""Bounded C evidence/lock checks only; no project assembly or literary auto-acceptance.

The dispositions below are this task's explicit editorial judgments. Code only
copies their locked anchors, compares bytes, and enumerates the actual read set.
Run before handoff-locks.json exists; a frozen delivery is never overwritten.
"""
import hashlib
import json
import re
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path(r'.')
assert JOB == ROOT / 'build/cli-construction/m3-0078-second-rework-counter-20261006-af/job-01'
if (JOB / 'handoff-locks.json').exists():
    raise SystemExit('Already frozen; do not overwrite.')
B = ROOT / 'build/cli-construction'
X = B / 'm3-0078-second-bounded-rework-20261006-x/job-01'
O = B / 'm3-literary-rework-and-persons-20261006-o/job-01'
U = B / 'm3-0078-rework-literary-counter-20261006-u/job-01'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def rows(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines()]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def rel(path):
    return path.relative_to(ROOT).as_posix()

def write(name, data):
    (JOB / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def identity(path):
    with path.open(encoding='utf-8') as f:
        first = json.loads(next(f))
    assert first['type'] == 'thread.started'
    return first['thread_id']

CID = identity(JOB / 'stdout.jsonl')
PID = identity(X / 'stdout.jsonl')
UCID = identity(U / 'stdout.jsonl')
assert CID == '01a110a3-c958-7332-9f76-d4c883b8adae'
assert PID == '01a1107f-7614-70b2-95b9-6831ceec1e61'
assert UCID == '01a1106d-e30c-7331-80fe-14655e9fe03b'
assert len({CID, PID, UCID, '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'}) == 4
hx, ho, hu = [read(p / 'handoff-locks.json') for p in [X, O, U]]
checks = []
for label, h in [('reviewed-P', hx), ('previous-C-direct-locks', hu)]:
    for section in ['inputs', 'outputs']:
        for r in h[section]:
            actual = sha(ROOT / r['path'])
            checks.append(dict(chain=label, section=section, path=r['path'], expected=r['sha256'], actual=actual, matches=actual == r['sha256']))
assert all(r['matches'] for r in checks)

delta = rows(X / 'M3-N2N4-0078-second-rework-use-delta.jsonl')
choices = read(X / 'M3-N2N4-0078-second-rework-choices.json')
old_choices = read(O / 'M3-N2N4-0078-literary-choices.json')
overlay = rows(O / 'M3-N2N4-0078-use-adaptation.jsonl')
prev_evidence = read(U / 'review-evidence.json')
prev_scope = read(U / 'reading-scope.json')
paragraphs = {r['paragraph_id']: r for r in rows(ROOT / 'build/manifests/paragraphs.jsonl')}
assert sha(ROOT / 'build/zh-critical.txt') == 'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00'
anchored = [r for r in delta if 'paragraph_id' in r]
for r in anchored:
    p = paragraphs[r['paragraph_id']]
    s = r['source_span']
    assert p['critical_sha256'] == r['source_critical_sha256']
    assert p['zh_critical'][s['start']:s['end']] == s['surface']
for r in prev_evidence['exact_xiang_phrase_bounded_read_set']:
    p = paragraphs[r['paragraph_id']]
    assert p['critical_sha256'] == r['source_critical_sha256']
    assert p['zh_critical'] == r['zh_critical']
assert all(paragraphs[r['paragraph_id']]['critical_sha256'] == r['critical_sha256'] for r in prev_scope['all_direct_read_paragraphs'])
key = lambda r: (r['paragraph_id'], r['source_span']['start'], r['source_span']['end'])
title_rows = [r for r in delta if r['finding_id'] == 'R3']
assert len(title_rows) == 41
assert {key(r) for r in title_rows} == {key(r) for r in prev_evidence['exact_xiang_phrase_bounded_read_set']}

base_files = [r for r in ho['inputs'] if 'usage-adaptation-part-' in r['path']]
base_rows = []
for f in base_files:
    assert sha(ROOT / f['path']) == f['sha256']
    base_rows.extend(rows(ROOT / f['path']))
seven = [r for r in delta if r['record_type'] == 'R3-inherited-same-event-title-route']
seven_checks = []
for r in seven:
    pid = r['paragraph_id']
    seven_checks.append(dict(paragraph_id=pid, old_1990_rows_at_paragraph=sum(z.get('paragraph_id') == pid for z in base_rows), old_393_rows_at_paragraph=sum(z.get('paragraph_id') == pid for z in overlay)))
assert len(base_rows) == 1990 and len(seven) == 7
assert all(r['old_1990_rows_at_paragraph'] == r['old_393_rows_at_paragraph'] == 0 for r in seven_checks)

# These are the exact numbered overlay records actually displayed and read.
overlay_read = [7,17,53,54,56,57,58,71,79,80,81,84,88,116,140,177,180,183,216,230,265,282,309,334,341,342,
                358,367,368,369,370,371,372,373,374,375,376,377,378,379]
context_ranges = [(136,31,38),(783,1,3),(1413,41,47),(1476,17,20),(1414,72,74),(1418,13,15),
                  (1410,27,31),(1412,61,65),(2061,38,42),
                  (1476,1,8),(1477,1,17),(1757,45,51),(1472,52,58),(1473,4,17),(1476,28,62)]
actual_read = {r['paragraph_id'] for r in anchored}
actual_read |= {overlay[n-1]['paragraph_id'] for n in overlay_read}
for su, start, end in context_ranges:
    actual_read |= {f'SU-{su:06d}-P{n:04d}' for n in range(start, end+1)}

short_cjk = [i+1 for i,r in enumerate(overlay) if r['record_type'] == 'F1-short-form-replacement' and re.search('[\u3400-\u9fff]', r['producer_english_phrase'])]
delta_cjk = [(i+1,k) for i,r in enumerate(delta) for k,v in r.items() if k in ['english_phrase','english_composition'] and isinstance(v,str) and re.search('[\u3400-\u9fff]',v)]
assert not short_cjk and not delta_cjk
assert [r['producer_english_choice'] for r in choices['items']] == [r['producer_english_choice'] for r in old_choices['items']]
assert all(a['six_literary_tests'] == z['six_literary_tests'] for a,z in zip(choices['items'], old_choices['items']))

write('verification.json', {
    'counter_reviewer_task_id': CID, 'producer_task_id': PID,
    'mechanical_only_not_literary_acceptance': True,
    'P_direct_input_count': len(hx['inputs']), 'P_output_count': len(hx['outputs']),
    'previous_C_direct_input_count': len(hu['inputs']), 'previous_C_output_count': len(hu['outputs']),
    'file_checks': checks, 'delta_records': len(delta), 'delta_anchored_records': len(anchored),
    'delta_anchor_hash_and_surface_errors': [], 'exact_title_span_count': 41,
    'exact_title_unique_paragraph_count': len({r['paragraph_id'] for r in title_rows}),
    'exact_title_key_set_equals_previous_C': True, 'previous_C_412_paragraph_hashes_unchanged': True,
    'previous_C_412_hash_check_is_not_a_new_412_paragraph_read': True,
    'old_positive_usage_files': base_files, 'old_positive_row_count': len(base_rows),
    'seven_inheritance_checks': seven_checks,
    'all_18_names_and_six_tests_unchanged': True,
    'current_english_delta_CJK_hits': delta_cjk, 'old_147_short_english_CJK_hits': short_cjk,
    'not_run': ['standard m3-assemble', 'M0/M1/M2 full gate', 'formal subject or receipt generation', 'exhaustive exclusion or Donglin-string scan']
})

write('reading-scope.json', {
    'counter_reviewer_task_id': CID, 'review_date': '2026-10-06',
    'full_documents_read': [rel(ROOT/'AGENTS.md'), rel(ROOT/'data/nomenclature/batches/attempts/M3-N2N4-0078-20261006-rework/adjudication.md'),
        rel(X/'handoff-locks.json'),rel(X/'M3-N2N4-0078-second-rework-producer.md'),rel(X/'M3-N2N4-0078-second-rework-choices.json'),rel(X/'M3-N2N4-0078-second-rework-use-delta.jsonl'),
        rel(O/'handoff-locks.json'),rel(O/'M3-N2N4-0078-rework-producer.md'),rel(U/'counter-review.md'),rel(U/'review-evidence.json'),rel(U/'reading-scope.json'),rel(U/'source-scope.json')],
    'current_P_all_18_choices_read': True, 'current_P_all_62_delta_records_read': True,
    'current_P_56_anchored_records_unique_paragraphs': len({r['paragraph_id'] for r in anchored}),
    'previous_overlay_individually_read_lines': overlay_read,
    'previous_overlay_headings_read_lines': list(range(380,388)),
    'extra_context_ranges_actually_displayed': context_ranges,
    'all_actual_read_unique_paragraph_count': len(actual_read),
    'all_actual_read_paragraphs': [{'paragraph_id': pid, 'critical_sha256': paragraphs[pid]['critical_sha256']} for pid in sorted(actual_read)],
    'title_read_method': 'All 41 exact hits / 38 full paragraphs read in the previous C locked evidence; every saved Chinese string and paragraph hash compared equal to current D758 paragraph manifest. Necessary adjoining contexts displayed directly. This is new bounded reading, not a claim that the whole novel or all 1990 uses were reread.',
    'targeted_other_input_rows': ['m3-active-index: NOM-000744, NOM-000969, NOM-001646; identity locators only', 'o/job-02 item-decisions: NOM-000969 only, Li Qianmei remains a proposal'],
    'inherited': {
        'previous_counter_task_id': UCID,
        'original_counter_task_id': '01a1102e-451e-7c93-913c-1a38b30da45f',
        'original_name_producer_task_id': '01a10fb7-ab26-78a3-9cf1-2f65c61c3970',
        'original_use_reader_task_id': '01a10fb7-ab3a-7971-adf1-be9f64f3fffa',
        'all_18_pinyin_directions': True, 'unchanged_13_item_decisions': True,
        'three_separable_items_not_reread_in_full': ['NOM-002686','NOM-001893','NOM-001343'],
        'old_1990_body_contexts': 'not reread in full; four attachment files searched mechanically only for the seven disputed inheritance anchors',
        '192_conditional_genitives': 'prior C actual scope and conditions retained; no new 192-micro-dossier review',
        '11_existing_rewrites': 'actual English and current full source paragraphs reread only to verify R5 composition; choices retained',
        'old_115_exclusions': 'prior limited review retained, one previously reclassified positive interface remains; no fresh exhaustive negative review',
        'headings': 'eight existing English/Chinese title records read; prior C title-context judgments inherited, no new title acceptance'
    },
    'nonclaims': ['No all-500 Donglin reread', 'No zero-omission certification', 'No new external access', 'No formal M1/M2/M3 acceptance', 'No M4/TP5/pilot translation', 'No current dispatch history reread']
})

source = read(U / 'source-scope.json')
write('source-scope.json', {
    'counter_reviewer_task_id': CID, 'review_date': '2026-10-06', 'new_external_accesses': 0,
    'inherited_from_path': rel(U/'source-scope.json'), 'inherited_from_sha256': sha(U/'source-scope.json'),
    'access_attribution': 'The visit descriptions below belong to the original source researchers / C 01a1102e-451e-7c93-913c-1a38b30da45f, carried by prior C 01a1106d-e30c-7331-80fe-14655e9fe03b. This C read their locked claims/limits; it did not reopen the URLs or PDF.',
    'inherited_counter_access_date': source['inherited_access_date'],
    'original_LOC_registration_access_date': '2026-08-26',
    'original_LOC_date_evidence': rel(O/'M3-N2N4-0078-rework-producer.md'),
    'inherited_records': source['inherited_records'],
    'Bender_current_P_verified_destinations': {
        'entry_id':'ENPR-001724', 'source_id':'SRC-M3-BENDER-EIGHT-EXTREMES',
        'locator':'printed p.50; PDF zero-based page index49',
        'current_artifact_fields':['choices.enpr_projection_corrections','choices.external_source_locator_corrections','use-delta line62.required_downstream_edits'],
        'disposition':'Both actual-entry locator and source notes are explicitly prescribed; formal table/source installation has not happened in this job.',
        'limit':'Eight Extremes constituent only; no direct borrowing, territory, religious doctrine or gloss of Ji.'
    },
    'other_limits': source['interfaces'], 'prohibited_English_editions_or_platform_catalogs_used': False
})

findings = [
    {'id':'C-R3-1','disposition':'necessary-bounded-route-correction','item_ids':['NOM-001646'],
     'delta_lines':list(range(37,44)), 'paragraph_ids':[r['paragraph_id'] for r in seven],
     'current_instruction':'inherit full-book positive route; no duplicate row',
     'reason':'All seven exact paragraphs are absent from both the four locked 1990-row English attachments and the 393-row rework overlay. The new P provides usable title English and local identity evidence, but its instruction to inherit an existing route and not add rows has no actual old mapping to consume.',
     'minimal_correction':'Keep the seven supplied title expressions and their local meanings. Explicitly make these seven newly bound uses in the current overlay (or supply a real exact locked old English mapping if one exists). Update the inherited/new count and lineage so mechanical projection cannot omit them. No seven new naming studies or whole-book reread.',
     'evidence':seven_checks},
    {'id':'C-R3-2','disposition':'necessary-bounded-literary-route-and-English-completion','item_ids':['NOM-001646'],
     'delta_lines':[46], 'paragraph_ids':['SU-001757-P0049'], 'current_english':None,
     'current_instruction':'Later Donglin Xiang Family Ancestor may refer back, but bounded evidence does not settle identity; do not map to NOM-001646.',
     'reason':'This is an explicit narrated memory of killing the Donglin Xiang Family Ancestor in Luotian, not a matching title string alone. SU-001476-P0018 names the captive Donglin Tai, P0031 kills him, P0056-P0060 shows the frozen world/woman and ancient-god aura; SU-001477-P0005-P0017 continues that revelation. SU-001757-P0045-P0050 repeats the woman, Donglin fissure/world and Wang Lin’s remembered aura. The local backward reference is supported without a biography search.',
     'minimal_correction':'Route this one retrospective title use to the local Donglin Tai chain and have P supply the actual contextual title English, retaining the Donglin qualifier and Wang Lin’s memory frame. Do not replace the source title with the full personal name or identify all other Donglin people. No new M2 acceptance is performed by this C.',
     'supporting_anchors':['SU-001476-P0018','SU-001476-P0031','SU-001476-P0056','SU-001476-P0060','SU-001477-P0011','SU-001477-P0012','SU-001757-P0045','SU-001757-P0046','SU-001757-P0049','SU-001757-P0050']},
    {'id':'C-R3-note','disposition':'limited-description-correction-without-new-English','item_ids':['NOM-001646'],
     'delta_lines':[25], 'paragraph_ids':['SU-001476-P0031'],
     'current_english':'that Xiang Family Ancestor’s head',
     'reason':'The title/head phrase occurs after Wang Lin’s closing quotation mark and belongs to narration. The English is usable; “quoted speaker’s stance” is an inaccurate scope label.',
     'minimal_correction':'Retain that and the English head phrase; label the local voice as narration following Wang Lin’s threat. Also describe the seven preceding uses as one event chain rather than all seven being flashbacks (1472-P0058 is the current coffin scene). No new literary alternative is required.'}
]

title_assessments = []
for i,r in enumerate(delta,1):
    if r['finding_id'] != 'R3':
        continue
    if r['record_type'] == 'R3-inherited-same-event-title-route':
        opinion = 'retain-local-title-English-and-referent; correct-unsubstantiated-inheritance C-R3-1'
    elif r['paragraph_id'] == 'SU-001757-P0049':
        opinion = 'do-not-inherit-unresolved-classification; complete-one-local-retrospective-title-use C-R3-2'
    elif r['record_type'] == 'R3-unresolved-cross-package-hit':
        opinion = 'retain-bounded-cross-package-unresolved; title/coffin/pairing alone does not establish the later local identity'
    else:
        opinion = 'retain-current-title-English-with-phrase-scope; no-personal-name-backfill'
    title_assessments.append(dict(delta_line=i, paragraph_id=r['paragraph_id'], source_span=r['source_span'],
        source_critical_sha256=r['source_critical_sha256'], producer_record_type=r['record_type'], producer_english=r['english_phrase'],
        counter_disposition=opinion, zh_critical=paragraphs[r['paragraph_id']]['zh_critical']))

item_reviews = []
for item in choices['items']:
    iid = item['item_id']
    if iid == 'NOM-001646':
        disposition, detail = 'necessary-bounded-rework', 'C-R3-1/C-R3-2 only; retain Donglin Tai and usable title English.'
    elif iid == 'NOM-000101':
        disposition, detail = 'retain-repaired-R1-and-confirmed-R5-with-inheritance', 'Two full lists preserve order/members/one remainder; first comparison reads with singular aura as subject and those referring to other auras.'
    elif iid == 'NOM-000706':
        disposition, detail = 'retain-repaired-R2-with-inheritance', 'with relation retains both feud parties; out of consideration keeps Zhan Konglie the subject. No adjudication of blame.'
    elif iid == 'NOM-000970':
        disposition, detail = 'retain-repaired-R2-and-confirmed-R5-with-inheritance', 'I, Sima Mo and will never retain self-naming/negation; shared list and reply/voice scopes preserved.'
    elif iid == 'NOM-001836':
        disposition, detail = 'retain-repaired-R4-with-inheritance', 'unaffiliated status, title and name describe one man; no itinerancy; local Old Demon Shangguan only; controlled Chinese dependencies remain.'
    else:
        disposition, detail = 'inherit-unchanged-previous-C-with-actual-limits', 'No fresh complete name-use review; retain prior attribution, source limits and Chinese/version conditions.'
    item_reviews.append(dict(item_id=iid, english_name=item['producer_english_choice'], disposition=disposition, detail=detail, formal_acceptance=False))

write('review-evidence.json', {
    'counter_reviewer_task_id':CID, 'producer_task_id':PID, 'batch_id':'M3-N2N4-0078',
    'recommendation':'rework-required; bounded to Donglin title routing/completion', 'formal_acceptance':False,
    'findings':findings, 'item_recommendations':item_reviews,
    'R1_R2_R4_actual_English_recommendations':[dict(delta_line=i+1,record=r,disposition='retain-with-local-clause-scope') for i,r in enumerate(delta) if r['record_type']=='second_pass_exact_english_change'],
    'R3_all_41_exact_title_assessments':title_assessments,
    'R3_count_interpretation':{'current_P':{'new':27,'retained':2,'claimed_inherited':7,'unresolved':5},
        'C_recommended_after_P_correction':{'newly_bound_title_uses':35,'previously_mapped_title_uses':2,'bounded_unresolved':4},
        'limit':'35 = 27 + seven currently unmapped + one retrospective use. These are title spans, not paragraph count or 18-name net total. Personal name at P0018 is separate. Counts are not acceptance.'},
    'R5_confirmed':{
        'local_title_kinship_scope_overlay_lines':[17,53,54,56,57,58,71,79,80,81,84,88,116],
        'eleven_rewrite_lines':[177,180,183,216,230,265,282,309,334,341,342],
        'list_delta_lines':list(range(49,55)),
        'shared_lists':'Qingshui then Situ in both 1625-P0052 uses; Qinglin/Qingshui/Sima Mo in 1418-P0014. Each member and each 等人 consumed once.',
        'time_quantifier_negation':'Retain back then + one of at 1353-P0008 and will never at 1413-P0046; preserve comparison/negation conditions of inherited 192 genitives.',
        'scene_dedup':'367/378; 140/379; 7/374; title/name apposition373; explanatory scene frames372/375/376/377 do not create additional uses.',
        'priority':'Current delta47 overrides old overlay372. Delta61 is an instruction to use the applicable scene frames, never an English output literal or restoration of wandering.',
        'voice':'Brother Shengong at old overlay358 is a third-person reference within a speech to a senior; no added vocative. Who is Situ? retains surrounding hesitation. Simozi denial remains the speaker’s claim.',
        'mechanical_limit':'Long phrases and old name-only locator spans are not interchangeable. Map covered words/overlaps once, retaining existing P-selected constructions; where a literary selection is missing (1757), the mechanical helper must not choose it.'
    },
    'minor_explanatory_slips_not_new_literary_rework':['P prose 展空烈 should refer to current 战空烈/Zhan Konglie; no Chinese baseline edit.', 'Delta3 aggrieved party must not become a narrator verdict on fault; the actual English personal feud is usable.', 'Delta47 Unrelated status is a note typo for unaffiliated status; the actual unaffiliated English is usable.'],
    'no_stable_FORM_for_Old_Demon_Shangguan':True,
    'Chinese_dependencies':'FORM-000201 first anchor and 黑衣魔君 remain uninstalled. Three M1 character candidates are not installed. Current review binds D758 only; no M1/M2 acceptance here.',
    'cross_package_limits':'Qingshui, Li Qianmei, Simozi, Sect Master and Vermilion Bird are contextual proposals/interfaces only; other packages are not accepted.'
})

# Inputs actually used directly, plus the four exact inherited usage attachments
# needed to test the seven disputed routes. No recursive literary history read.
inputs = {r['path']: dict(path=r['path'],sha256=r['sha256'],role=r.get('role','')) for r in hx['inputs'] + hx['outputs']}
for path, role in [(X/'handoff-locks.json','reviewed P final lock'),(ROOT/'build/zh-critical.txt','current D758 version hash; paragraph-level reading uses manifest')]:
    inputs[rel(path)] = dict(path=rel(path),sha256=sha(path),role=role)
for r in base_files:
    inputs[r['path']] = dict(path=r['path'],sha256=r['sha256'],role='targeted mechanical search for seven claimed inherited English mappings only')
write('review-inputs.json', {'path_base':'.','inputs':list(inputs.values())})
print(json.dumps({'identity':CID,'P_inputs':len(hx['inputs']),'P_outputs':len(hx['outputs']),'delta':len(delta),'read_paragraphs':len(actual_read),'seven_absent_old_routes':len(seven),'recommendation':'bounded rework required'},ensure_ascii=False))
