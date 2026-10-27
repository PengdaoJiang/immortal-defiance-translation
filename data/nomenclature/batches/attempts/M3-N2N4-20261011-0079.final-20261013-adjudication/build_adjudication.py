"""Serialize this A's written judgments; verify bindings without literary inference.

All writes are confined to this invocation's job. Never edits a P/C or registry.
Run before freezing only. Freeze separately after inspecting the outputs.
"""
import collections
import csv
import datetime
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
assert not (JOB/'FREEZE.json').exists(), 'Frozen output must not be rewritten'
BASE = 'data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013'
PP = BASE + '.producer.json'
CP = BASE + '.counter-review.json'
CD = ROOT/(BASE+'-counter')
P_SHA = 'DC8C89035D48C4DE1107E95B412A09E0D01758DA34336B263D5B91BA1EADB557'
C_SHA = '6FF36562887F7C384E401AEEFBE69A7AD74F5AD843DC908DF174E3FAF7DB2E9E'
A_ID = '01a13452-b981-7b53-bd74-7686caff5b54'
C_ID = '01a1341e-95e7-7d73-ab26-5e47f4e044dc'
P_ID = '/root/m3_p_species_artifacts'
NOW = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def readj(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def writej(name, value):
    (JOB/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def lock(p):
    p = Path(p)
    data = p.read_bytes()
    return {'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(data), 'bytes': len(data)}

P, C = readj(ROOT/PP), readj(ROOT/CP)
assert sha((ROOT/PP).read_bytes()) == P_SHA
assert sha((ROOT/CP).read_bytes()) == C_SHA
with (JOB/'stdout.jsonl').open('rb') as f:
    first_line = f.readline()
thread_event = json.loads(first_line)
assert thread_event == {'type': 'thread.started', 'thread_id': A_ID}
request = readj(JOB/'request.json')
assert request['requested_model'] == 'gpt-6-astra' and request['requested_effort'] == 'xhigh'
assert request['args'][request['args'].index('--model')+1] == 'gpt-6-astra'
assert 'model_reasoning_effort="xhigh"' in request['args']
assert P['producer_task_id'] == P_ID and C['counter_reviewer_task_id'] == C_ID
assert len({A_ID, P_ID, C_ID}) == 3
identity = {
    'adjudicator_task_id': A_ID, 'role': 'adjudicator', 'context_policy': 'full-context',
    'identity_source': {'path': (JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),
                        'event_1': thread_event,
                        'first_event_line_utf8_sha256': sha(first_line),
                        'limit': 'Host stdout is append-only and still running; no whole-file final hash asserted.'},
    'launch_evidence': {'path': (JOB/'request.json').relative_to(ROOT).as_posix(),
                        'requested_model': request['requested_model'],
                        'requested_effort': request['requested_effort'],
                        'model_argument': 'gpt-6-astra', 'reasoning_argument': 'model_reasoning_effort="xhigh"',
                        'limit': 'Actual launcher arguments inspected; no fallback observed, no unsupported backend attestation.'},
    'producer_task_id': P_ID, 'counter_reviewer_task_id': C_ID, 'three_distinct_tasks': True,
    'reserved_adjudication_receipt_id': 'RCP-20261013-6006',
    'producer_receipt_id': 'RCP-20261013-6004', 'review_receipt_id': 'RCP-20261013-6005',
    'registration_state': 'P/C completed pending formal registration; A local rework-required receipt candidate only.',
    'context_statement': '可见并综合项目约束、完整准确P/C及相关上游有效论证；未继承P聊天不改变full-context，也不改变独立身份。'
}
writej('identity.json', identity)

with (JOB/'item-decisions.tsv').open(encoding='utf-8', newline='') as f:
    decisions = list(csv.DictReader(f, delimiter='\t'))
assert len(decisions) == len(P['item_records']) == 94
assert len({x['item_id'] for x in decisions}) == 94
assert set(x['item_id'] for x in decisions) == set(x['item_id'] for x in P['item_records'])
dm = {x['item_id']: x for x in decisions}
items = []
for p in P['item_records']:
    d = dm[p['item_id']]
    assert d['disposition'] in {'accepted', 'rework-required', 'unresolved'} and d['reason']
    items.append({'item_id': p['item_id'], 'item_subject_sha256': p['item_subject_sha256'],
                  'disposition': d['disposition'], 'selected_rendering_id': p['selected_rendering_id'],
                  'reasoning': d['reason'],
                  'finding_ids': d['finding_ids'].split(';') if d['finding_ids'] else []})
counts = dict(collections.Counter(x['disposition'] for x in items))
assert counts == {'rework-required': 15, 'accepted': 79}

# Exact C locations are cited as evidence. A conclusions below are authored here,
# independently of C's recommendation field and count.
cf = readj(CD/'findings.json')
reasons = {
    'F01': '采用并限定为当前N2适用说明返修。DILA见证完整nirvana词头，不见证单字Nie的独立英语义；character-root-only把外证对象错划为单字。七项应承接BA的full-word比较/本地保音说明，1051应承接四成员及时间kalpa仅负控说明。归档长解释正确不能替代当前16字段。主选、来源ID/访问日及M2中文结论不重开。',
    'F02': '采用六条完整后继返修。两处aura characteristic of以气息特征而非额外物品认证表达当地叙述，必须同时消费一股和完整名词组；1354集合及四成员一次消费，保1981排除、早处空涅和自语未成就。三处M1已有正面current_source_binding须替换until_patch旧条件，旧条件从未许可照错字翻。只改英语不能修复record/span/targets/hash/声源与限制的漏接。',
    'F03': '采用并仅要求原P同步当前owner定义。Primordial Infant有可数婴形实体的动作能力，又可转喻修为；当前cultivated soul-form却重新引入有效N3已排除的generic soul本体。保主选、TERM-0008身份和中文范围，由同P以其已锁N3/use_policy同步definition_or_scope及真正当前镜像；本A不新造定义。'
}
limits = {
    'F01': '8记录16字段，准确承接既锁BA值及确有当前消费镜像；不改历史raw/before、不添加外源，不新选英语。',
    'F02': '6完整record及其consumption/precedence/explanation/source绑定后继。当前定本/段表用D9A4/EBE，旧B571留历史。其他1632路由按原有效范围继承；明确排除不变成正面缺漏。',
    'F03': '仅P当前TERM-0008 definition_or_scope及真正当前镜像；以已锁N3和use_policy为边界，不由本A预写替代定义。'
}
fd = []
for f in cf['findings']:
    fid = f['finding_id']
    fd.append({'finding_id': fid, 'disposition': 'rework-required',
               'counter_finding_disposition': 'adopted-with-explicit-minimal-boundary',
               'affected_item_ids': f['affected_item_ids'], 'adjudicator_reasoning': reasons[fid],
               'minimum_repair_boundary': limits[fid],
               'locked_C_evidence_citation': {
                   'path': (CD/'findings.json').relative_to(ROOT).as_posix(),
                   'sha256': sha((CD/'findings.json').read_bytes()),
                   'current_asset': f.get('current_asset'), 'locations': f['locations'],
                   'authority': f['authority'],
                   'note': 'Exact C evidentiary excerpts, verified and read by this A; not new replacement records or a new P signature.'}})
affected = set().union(*(set(f['affected_item_ids']) for f in fd))
assert affected == {x['item_id'] for x in items if x['disposition'] == 'rework-required'}
for i in items:
    assert set(i['finding_ids']) == {f['finding_id'] for f in fd if i['item_id'] in f['affected_item_ids']}
writej('finding-dispositions.json', {
    'batch_id': P['batch_id'], 'adjudicator_task_id': A_ID, 'producer_output_sha256': P_SHA,
    'review_output_sha256': C_SHA, 'disposition': 'rework-required', 'findings': fd,
    'closure': 'Closes these exact P/C bytes; unchanged judgments may be inherited with original identities, conditions and limits. New bytes require same-P confirmation and effective independent C/A; no prospective acceptance.'})

# Register only paragraphs actually read in this adjudication. This is not a
# program-generated assertion that all source files loaded were literarily read.
paragraphs = {q['paragraph_id']: q for q in map(json.loads, (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines())}
source_rows = {}
def source_entry(q, origin):
    current = paragraphs[q['paragraph_id']]
    assert q['zh_critical'] == current['zh_critical']
    entry = source_rows.setdefault(q['paragraph_id'], {
        'paragraph_id': q['paragraph_id'], 'current_critical_sha256': current['critical_sha256'],
        'source_line': current['source_line'], 'patch_ids': current['patch_ids'], 'read_from': []})
    if origin not in entry['read_from']:
        entry['read_from'].append(origin)
g1 = readj(CD/'reading-views/group-1.json')
nie_records = 0
for q in g1:
    r = q['payload']['source_context'].get('paragraph_record')
    if r:
        nie_records += 1
        source_entry(r, 'locked Nie source_context full paragraph, compared with current Chinese')
for q in readj(CD/'targeted-source-reading.json'):
    source_entry(q, 'C targeted-source-reading complete paragraph, compared with current Chinese')
for pid in ['SU-000017-P0011', 'SU-000383-P0076', 'SU-000383-P0077', 'SU-000383-P0078']:
    source_entry(paragraphs[pid], 'direct current Chinese complete paragraph')
writej('source-reading-register.json', {
    'scope': 'Only actually read full paragraphs; titles and aggregate records are not counted as independent paragraphs.',
    'current_critical': lock(ROOT/'build/zh-critical.txt'),
    'current_paragraph_manifest': lock(ROOT/'build/manifests/paragraphs.jsonl'),
    'nie_paragraph_records': nie_records, 'unique_complete_paragraphs': len(source_rows),
    'paragraphs': [source_rows[k] for k in sorted(source_rows)],
    'boundary': 'No claim of rereading 9666 inherited base paragraphs or whole book. Two title anchor texts were read in effective Nie chain, not counted here.'})

# Lock external input bytes, preserving the difference between byte observation
# and the literary reading scope declared in reading-scope.md.
observed = collections.defaultdict(set)
log_fragments = []
for line_number, line in enumerate((JOB/'observed-inputs.jsonl').read_text(encoding='utf-8').splitlines(), 1):
    try:
        q = json.loads(line)
    except json.JSONDecodeError:
        assert line_number == 69 and line == '427}', ('unexpected log damage', line_number, line)
        log_fragments.append({'line_1_based': line_number, 'raw': line,
                              'disposition': 'Not a valid observation; preserved in raw log and excluded from input locks. Direct final hashes and verified upstream locks supply input evidence.'})
        continue
    observed[q['path']].add(q['sha256'])
extras = ['AGENTS.md', 'data/governance/schema.md', 'docs/editorial/codex-governance.md',
          'scripts/novel_pipeline.py', CP, PP,
          (CD/'input-locks.json').relative_to(ROOT).as_posix(),
          (CD/'output-locks.json').relative_to(ROOT).as_posix(),
          (CD/'FREEZE.json').relative_to(ROOT).as_posix(),
          'build/native-construction/m3-p-species-artifacts-20261013/final-standard-0079-v7-20261013/confirmation.md',
          'build/native-construction/m3-p-species-artifacts-20261013/final-standard-0079-v7-20261013/output-locks.json']
for x in P['attachments'] + P['same_P_lifecycle_supplement'] + [P['complete_literary_evidence_archive']]:
    extras.append(x['candidate_local_path'])
for s in ['observed_input_files', 'authority_files']:
    extras += [x['path'] for x in readj(CD/'input-locks.json')[s]]
input_locks = []
for path in sorted(set(observed) | set(extras)):
    p = ROOT/path
    if p.is_relative_to(JOB):
        continue
    q = lock(p)
    assert not observed.get(path) or observed[path] == {q['sha256']}, ('changed observed input', path, observed[path], q)
    input_locks.append(q)
writej('input-locks.json', {
    'batch_id': P['batch_id'], 'adjudicator_task_id': A_ID,
    'policy': 'Byte locks only. Actual literary reading and unchanged inherited responsibilities are specified in reading-scope.md. Host runtime identity is separately locked by immutable thread.started event, not mutable whole stdout.',
    'producer': lock(ROOT/PP), 'counter_review': lock(ROOT/CP),
    'subject_sha256': P['subject_sha256'], 'canonical_M2_input_manifest_sha256': P['input_manifest_sha256'],
    'observation_log_fragments': log_fragments, 'files': input_locks})

report = ['# 0079 逐项独立终裁', '',
          'A：`'+A_ID+'`；准确P DC8C…／C 6FF365…。79 accepted、15 rework-required；总裁返修关闭本次尝试。', '',
          '每项哈希和选中REND取准确P，只把本A预先写好的item-decisions.tsv理由序列化。接受项仍携带adjudication.md与有效旧链的实际语气、条件、声源和局部未决；不批准未来修复字节。', '']
for x in items:
    report += ['## '+x['item_id']+' · '+x['selected_rendering_id'], '',
               '**'+x['disposition']+'**'+('；'+', '.join(x['finding_ids']) if x['finding_ids'] else ''), '',
               '`item_subject_sha256: '+x['item_subject_sha256']+'`', '', x['reasoning'], '']
(JOB/'item-adjudications.md').write_text('\n'.join(report), encoding='utf-8')

support = ['adjudication.md', 'item-adjudications.md', 'item-decisions.tsv', 'finding-dispositions.json',
           'reading-scope.md', 'input-locks.json', 'identity.json', 'source-reading-register.json']
A = {
    'schema_version': 1, 'dossier_type': 'm3-n2-n4-naming-adjudication', 'stage': 'M3',
    'batch_id': P['batch_id'], 'producer_receipt_id': 'RCP-20261013-6004',
    'review_receipt_id': 'RCP-20261013-6005', 'review_output_sha256': C_SHA,
    'subject_sha256': P['subject_sha256'], 'disposition': 'rework-required',
    'item_adjudications': items, 'adjudicator_task_id': A_ID, 'context_policy': 'full-context',
    'reserved_adjudication_receipt_id': 'RCP-20261013-6006', 'producer_output_sha256': P_SHA,
    'input_manifest_sha256': P['input_manifest_sha256'], 'disposition_counts': counts,
    'reasoning': '独立终裁94项的完整有效P/C与当前实际用法。79项在原有效限制内接受；15项需完成8记录16个N2字段、6条完整正面路由后继及029当前owner定义的最小同步。三组C发现逐项采用并限定边界，主选不重选。既有383P77未决和明确排除保持。准确DC8/6FF尝试关闭且不接受；不预签修复字节。',
    'readable_adjudication_path': 'adjudication.md', 'finding_dispositions_path': 'finding-dispositions.json',
    'reading_scope_path': 'reading-scope.md', 'qa_path': 'qa.json',
    'supporting_artifacts': [{'path': p, 'sha256': sha((JOB/p).read_bytes()), 'bytes': (JOB/p).stat().st_size} for p in support],
    'limits': ['This local artifact is not automatic project acceptance or formal registry installation.',
               'Only this exact 94-item package is adjudicated. Other packages, delivery checks and technical installation are not endorsed.',
               'Preserve original P/C/A bytes and real identities. Rework starts a new chain with same-P confirmation and independent C/A.',
               'Unchanged valid conclusions and actual-use conditions may be inherited; none are reopened solely for aggregate coverage.',
               'No new external visits, English-edition use, source correction, standard ID allocation, M4, pilot or full translation.']
}
writej('adjudication.json', A)

columns = 'receipt_id task_id role stage scope_id input_sha256 output_path output_sha256 review_of_receipt_id context_policy status created_at notes'.split()
receipt = ['RCP-20261013-6006', A_ID, 'adjudicator', 'M3', P['batch_id'], C_SHA,
           BASE+'.adjudication.json', sha((JOB/'adjudication.json').read_bytes()), 'RCP-20261013-6005',
           'full-context', 'rework-required', NOW,
           'Candidate only; sole writer must archive exact A and attachments before registering. Closes exact DC8/6FF attempt; 79 item acceptances and 15 bounded reworks do not accept package or future bytes. P6004/C6005 completed pending registration.']
with (JOB/'receipt-candidate.tsv').open('w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f, delimiter='\t', lineterminator='\n'); writer.writerow(columns); writer.writerow(receipt)

# Applicable existing pipeline checks, without invoking the accepted-only batch
# path or forging currently unregistered receipts.
sys.path.insert(0, str(ROOT/'scripts'))
import novel_pipeline as pipeline
errors = pipeline._required_object_keys(A, pipeline.M3_N2N4_ADJUDICATION_REQUIRED_KEYS, label='local exact A')
indexed = pipeline._records_by_declared_item_set(A['item_adjudications'], [x['item_id'] for x in P['item_records']], label='local exact A items', errors=errors)
checks = []
def ck(name, good):
    checks.append({'check': name, 'pass': bool(good)})
for p in P['item_records']:
    x = indexed[p['item_id']][1]
    errors.extend(pipeline._required_object_keys(x, pipeline.M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS, label=x['item_id']))
    ck('exact item subject and selected REND '+x['item_id'], all(x[k] == p[k] for k in ['item_subject_sha256', 'selected_rendering_id']))
    ck('A-written reason serialized unchanged '+x['item_id'], x['reasoning'] == dm[x['item_id']]['reason'])
ck('pipeline required keys and exact set', not errors)
ck('exact P/C subject', P['subject_sha256'] == C['subject_sha256'] == A['subject_sha256'] == '4107B6F7A73F7D197A729945C6D133CB2B7C9949C0D3199F64B8E39F4DE6747F')
ck('true three-role identity', len({A_ID, P_ID, C_ID}) == 3 and thread_event['thread_id'] == A_ID)
ck('full-context explicit', A['context_policy'] == identity['context_policy'] == receipt[9] == 'full-context')
ck('receipt role/status and exact C edge', receipt[2] == 'adjudicator' and receipt[10] == A['disposition'] and receipt[5] == C_SHA and receipt[8] == 'RCP-20261013-6005')
ck('receipt A output bytes', receipt[7] == sha((JOB/'adjudication.json').read_bytes()))
ck('94 exactly and count consistency', len(indexed) == 94 and counts == {'rework-required': 15, 'accepted': 79})
ck('bounded affected union agrees with authored decisions', affected == {x['item_id'] for x in items if x['disposition'] == 'rework-required'})
iq = readj(JOB/'input-qa.json')
ck('input QA no failures', not iq['failures'] and all(x['pass'] for x in iq['checks']))
for q in input_locks:
    ck('unchanged input at final construction '+q['path'], sha((ROOT/q['path']).read_bytes()) == q['sha256'])
for q in A['supporting_artifacts']:
    ck('A supporting bytes '+q['path'], sha((JOB/q['path']).read_bytes()) == q['sha256'])
qa = {'batch_id': P['batch_id'], 'adjudication_output_sha256': sha((JOB/'adjudication.json').read_bytes()),
      'scope': 'Applicable structure, identity, bytes, coverage, source anchors and exact bindings only; no computational literary judgment.',
      'input_verification': {'path': 'input-qa.json', 'sha256': sha((JOB/'input-qa.json').read_bytes()), 'checks': len(iq['checks']), 'failures': len(iq['failures'])},
      'pipeline': lock(ROOT/'scripts/novel_pipeline.py'),
      'pipeline_helpers_executed': ['_required_object_keys with M3_N2N4_ADJUDICATION_REQUIRED_KEYS', '_records_by_declared_item_set', '_required_object_keys with M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS'],
      'checks': checks, 'errors': errors, 'failures': [x for x in checks if not x['pass']],
      'not_run': ['validate_m3_n2n4_batch_artifacts accepted/formal-receipt path', 'M2 guard', 'technical 31-test suite', 'other package delivery checks', 'formal installation'],
      'reason_for_not_running_acceptance_path': 'A adjudicates rework-required and P/C are completed pending registration. Accepted-only expectations cannot convert this judgment into acceptance.'}
writej('qa.json', qa)
assert not errors and not qa['failures'], qa
print(json.dumps({'items': len(items), 'dispositions': counts, 'locked_external_inputs': len(input_locks),
                  'Nie_paragraph_records': nie_records, 'unique_read_paragraphs': len(source_rows),
                  'input_QA_checks': len(iq['checks']), 'final_QA_checks': len(checks),
                  'adjudication_sha256': sha((JOB/'adjudication.json').read_bytes()), 'failures': 0}, ensure_ascii=False))
