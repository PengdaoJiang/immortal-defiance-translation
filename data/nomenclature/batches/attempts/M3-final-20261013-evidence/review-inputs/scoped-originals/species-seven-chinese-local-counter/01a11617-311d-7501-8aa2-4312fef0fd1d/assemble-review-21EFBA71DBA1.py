"""Assemble this C's evidence and locks only. --freeze is the final write; default is draft.

No editorial decision is made here. All prose and recommendations are authored in
counter-review.md and review-decisions.json. No root or upstream file is written.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone

sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03'
TASK = '01a11617-311d-7501-8aa2-4312fef0fd1d'
PRODUCER = '01a115fc-be34-7d21-b611-cfbd58fbd875'
P_HANDOFF = '05E548561868DEEACE3CF66853CDCB5385A5179426175D8D85A18D7CE944FD2F'
HOST = {'prompt.txt', 'prompt.txt.tmp', 'request.json', 'request.json.tmp',
        'stdout.jsonl', 'stderr.log', 'result.md'}


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def lock(path):
    data = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(data), 'bytes': len(data)}


def write(name, value):
    assert '/' not in name and '\\' not in name and name not in HOST
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: no writing allowed'
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    (JOB / name).write_text(text, encoding='utf-8', newline='\n')


def main():
    args = argparse.ArgumentParser()
    args.add_argument('--freeze', action='store_true')
    options = args.parse_args()
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: do not rerun assembly'
    assert JOB == ROOT / 'build/cli-construction/m3-six-ready-counters-20261007-cc/job-01'
    checks = []

    def check(label, condition):
        assert condition, label
        checks.append(label)

    check('direct P handoff matches assigned digest', sha((P / 'handoff-locks.json').read_bytes()) == P_HANDOFF)
    handoff = read(P / 'handoff-locks.json')
    check('direct P is frozen producer, not accepted', handoff['producer_task_id'] == PRODUCER and handoff['status'] == 'frozen' and handoff['accepted'] is False)
    inputs = {}
    for x in [lock(P / 'handoff-locks.json')] + handoff['outputs']:
        current = lock(ROOT / x['path'])
        check('P output lock: ' + x['path'], current == x)
        inputs[x['path']] = {**x, 'dependency': 'direct-reviewed-P-package'}
    for x in read(P / 'input-locks.json')['inputs']:
        check('inherited P input lock: ' + x['path'], lock(ROOT / x['path']) == x)
        inputs[x['path']] = {**x, 'dependency': 'P-declared-input-verified; actual reading limited by reading-scope.json'}
    nav = {
        'data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-inherited.md': [13, 98],
        'data/nomenclature/batches/attempts/M3-species-20261007-complete/item-review.md': [11, 86],
        'data/nomenclature/batches/attempts/M3-species-20261007-complete/producer-inherited.md': [21, 83],
    }
    for path in nav:
        inputs[path] = {**lock(ROOT / path), 'dependency': 'navigation hits only; no full reading or new English adoption'}
    inputs[lock(JOB / 'prompt.txt')['path']] = {**lock(JOB / 'prompt.txt'), 'dependency': 'host dispatch input; read-only'}

    with (JOB / 'stdout.jsonl').open(encoding='utf-8') as f:
        first = f.readline().rstrip('\r\n')
    event = json.loads(first)
    check('own identity from first thread.started, distinct from P', event == {'type': 'thread.started', 'thread_id': TASK} and TASK != PRODUCER)
    write('identity-evidence.json', {'counter_reviewer_task_id': TASK, 'source': 'this job stdout.jsonl first event',
          'event': event, 'event_line_utf8_without_newline_sha256': sha(first.encode('utf-8')),
          'limits': 'Only this fixed first event is copied. Dynamic stdout is not locked or modified.'})

    p_evidence = [json.loads(s) for s in (P / 'direct-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    wanted = {x['paragraph_id'] for x in p_evidence}
    source = {}
    supplement = []
    literal_hits = []
    for line in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        row = json.loads(line)
        if row['paragraph_id'] in wanted:
            source[row['paragraph_id']] = row
        if row['source_unit_id'] == 'SU-001114' and 1 <= row['ordinal'] <= 32:
            supplement.append(row)
        if any(t in row['zh_critical'] for t in ['墨晶兽', '太古有灵，名为吉', '从其尸身内诞生一兽']):
            literal_hits.append(row['paragraph_id'])
    check('255 supplied evidence rows equal current root manifest', len(p_evidence) == 255 and all(x == source[x['paragraph_id']] for x in p_evidence))
    check('supplement is complete continuous 1114P1-32', [x['ordinal'] for x in supplement] == list(range(1, 33)))
    check('287 unique paragraphs, duplicates not recounted', len(wanted | {x['paragraph_id'] for x in supplement}) == 287)
    check('critical paragraph hashes match text', all(sha(x['zh_critical'].encode('utf-8')) == x['critical_sha256'] for x in p_evidence + supplement))
    check('supplement preserves real Ji quotation', '太古有灵，名为吉，吞天地一次，可长一头！' in supplement[17]['zh_critical'])
    write('supplemental-evidence.jsonl', ''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in supplement))
    evidence_md = '# C 补读：1114 连续中文证据\n\n来源 SRC-LOCAL-CRITICAL；访问2026-10-07；B571现行段落表逐字提取。未改源字。\n\n'
    for x in supplement:
        evidence_md += '## ' + x['paragraph_id'] + '\n\n' + x['zh_critical'] + '\n\n'
    write('supplemental-evidence.md', evidence_md)

    decisions = read(JOB / 'review-decisions.json')
    check('C status completed, not accepted or A', decisions['counter_reviewer_task_id'] == TASK and decisions['role'] == 'counter-reviewer' and decisions['status'] == 'completed' and decisions['accepted'] is False)
    check('seven reviewed scopes with one precise rework', len(decisions['decisions']) == 7 and [x['scope_id'] for x in decisions['decisions'] if x['recommendation'] == 'rework-requested'] == ['NOM-002314'])
    check('four proposed patches remain unchanged in P', len(read(P / 'source-patches.proposed.json')['patches']) == 4 and all(x['status'] == 'proposed' for x in read(P / 'source-patches.proposed.json')['patches']))
    anchors = read(P / 'source-anchors.json')['anchors']
    check('five source anchors, including bounded retention without patch', len(anchors) == 5 and anchors[3]['patch_id'] is None and anchors[3]['new'] is None)
    for x in anchors:
        check('source anchor text: ' + x['anchor'], x['critical_before'] == source[x['anchor']]['zh_critical'])
    with (ROOT / 'data/nomenclature/chinese-origins.tsv').open(encoding='utf-8-sig', newline='') as f:
        claims = {x['claim_id']: x for x in csv.DictReader(f, delimiter='\t')}
    check('117 actual supported claim remains correctly linked', claims['ZHOR-006200']['item_id'] == 'NOM-000117' and claims['ZHOR-006200']['status'] == 'supported')
    check('2314 actual old claim identified for rework', claims['ZHOR-004197']['item_id'] == 'NOM-002314' and claims['ZHOR-004197']['status'] == 'supported')
    check('authored review includes R1 and new direct anchor', '1114P18' in (JOB / 'counter-review.md').read_text(encoding='utf-8') and 'NOM-002314' in (JOB / 'counter-review.md').read_text(encoding='utf-8'))

    scope = {
        'counter_reviewer_task_id': TASK, 'source_id': 'SRC-LOCAL-CRITICAL', 'accessed_at': '2026-10-07',
        'P_continuous_ranges_fully_read_this_C': read(P / 'reading-scope.json')['continuous_ranges'],
        'P_evidence_unique_paragraphs_read_this_C': 255,
        'additional_continuous_ranges': [{'source_unit_id': 'SU-001114', 'first_ordinal': 1, 'last_ordinal': 32,
                                          'reason': 'Concrete omitted actual Ji naming and memory quotation conflicts with complete closure of NOM-002314.'}],
        'additional_unique_paragraphs_read_this_C': 32, 'total_unique_paragraphs_read_this_C': 287,
        'root_reread_already_counted_ranges': [
            {'source_unit_id': 'SU-000056', 'first_ordinal': 14, 'last_ordinal': 24},
            {'source_unit_id': 'SU-000798', 'first_ordinal': 27, 'last_ordinal': 45},
            {'source_unit_id': 'SU-001098', 'first_ordinal': 36, 'last_ordinal': 45}],
        'literal_navigation': {'terms': ['墨晶兽', '太古有灵，名为吉', '从其尸身内诞生一兽'],
                               'hit_paragraph_ids': literal_hits,
                               'limits': 'Navigation is not a full-book read or proof of exhaustive semantic uses; all hits here were subsequently read within declared continuous ranges.'},
        'old_literary_artifacts_read': [
            {'path': 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/naming-decisions-final.md', 'line_ranges': [[1, 8], [25, 38]]},
            {'path': 'build/cli-construction/m3-species-persons-counters-20261007-bh/job-01/counter-review.md', 'line_ranges': [[1, 13], [35, 56]]},
            {'path': 'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02/species-production.md', 'line_ranges': [[18, 22], [75, 75], [81, 84], [135, 138], [167, 170], [187, 190], [227, 227]]},
            {'path': 'data/nomenclature/batches/attempts/M3-species-20261007-complete/adjudication.md', 'extent': 'full text; judgments inherited only as scoped dispatch/history, not new C approval outside seven points'}],
        'navigation_only_files_and_lines': nav,
        'current_rows_read': {'item_ids': ['NOM-000117', 'NOM-002314'], 'tables': ['items.tsv', 'chinese-origins.tsv', 'dossiers.tsv'],
                              'dossier_item_payloads': 'Both exact effective item records read in locked P JSON; mechanically matched to original root dossiers.'},
        'direct_P_full_literary_read': ['local-chinese-production.md', 'decisions.authored.json', 'source-patches.proposed.json', 'source-issues.proposed.tsv', 'source-anchors.json', 'nomenclature-successors.proposed.json'],
        'inherited_not_newly_read': ['Upstream full-book reading and unrelated 106-item English judgments', 'M2 external research conclusions and acceptance outside local changes', 'Other P input files may be hashed without full reading'],
        'not_reopened': ['506P2', '841P39', '343P11', 'TP/N0', 'whole-book species history'],
        'unresolved': decisions['unresolved'], 'new_external_conclusions': [],
        'limits': 'Paragraph text in P JSONL was fully displayed in three nontruncated subsets. Its MD encoding was mechanically compared; later repeated truncated MD output adds no claimed reading.'
    }
    write('reading-scope.json', scope)
    input_manifest = {'counter_reviewer_task_id': TASK, 'producer_task_id': PRODUCER, 'inputs': list(inputs.values()),
                      'direct_P_handoff_sha256': P_HANDOFF, 'source_version': read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json'),
                      'limits': 'Full-file byte locks do not assert full-file reading. Scope is in reading-scope.json. F0CA is the locked snapshot declaration, not a newly recomputed or future projection.'}
    write('input-locks.json', input_manifest)
    write('verification.json', {'counter_reviewer_task_id': TASK, 'accepted': False, 'all_checks_passed': True,
                               'checks': checks, 'check_count': len(checks),
                               'P_read_only_verifier_observed': {'command': 'python -B ' + str(P / 'verify-package.py'),
                                                               'exit_code': 0, 'checks': 103, 'write_report': False,
                                                               'proposals_promoted': False},
                               'limits': 'Identity/locks/anchors/range/linkage only. R1 is authored literary reasoning, not a machine pass/fail.'})
    subject_files = ['identity-evidence.json', 'input-locks.json', 'counter-review.md', 'review-decisions.json',
                     'reading-scope.json', 'supplemental-evidence.jsonl', 'supplemental-evidence.md', 'verification.json']
    write('review-subject.json', {'counter_reviewer_task_id': TASK, 'producer_task_id': PRODUCER,
                                 'role': 'counter-reviewer', 'status': 'completed', 'accepted': False,
                                 'reviewed_P_handoff': lock(P / 'handoff-locks.json'),
                                 'reviewed_P_readable': lock(P / 'local-chinese-production.md'),
                                 'reviewed_P_subject': lock(P / 'production-subject.json'),
                                 'review_payload': [lock(JOB / name) for name in subject_files],
                                 'recommendation': decisions['overall_recommendation'],
                                 'limits': 'Exact current local review package only, not a formal stage subject or future bytes.'})
    write('handoff.md', '# 七点中文 C 交接\n\n'
          + '真实 C：`' + TASK + '`；P：`' + PRODUCER + '`。仅完成反审，无 A/accepted/正式收据。\n\n'
          + '先读 counter-review.md。四源补丁、798保字及117说明后继建议采用；2314须按R1精确返修。遗漏证据为1114P18的“名为吉”记忆引句，连续补读1—32段，旧P第227行已记录该用法。1098最近承吉穷及传说限度仍成立，但不能静默消除1114实际称名。\n\n'
          + '受审P handoff SHA256：`' + P_HANDOFF + '`。本C review-subject SHA256：`' + lock(JOB / 'review-subject.json')['sha256'] + '`。\n\n'
          + '输入锁、阅读范围、补充证据及QA随包。总计287个不重复实读段锚，导航及重复展示不另计。P只读核查103项通过不替代R1文学判断。\n\n'
          + 'B571/D82B现行输入未改；F0CA为锁定快照声明。返修须另交新锁稿，不预签；正式A、受控安装和收据由适格任务及主任务完成。止于M3，冻结即停。\n')
    output_names = subject_files + ['assemble-review.py', 'review-subject.json', 'handoff.md']
    output_locks = [lock(JOB / name) for name in output_names]
    for x in inputs.values():
        current = lock(ROOT / x['path'])
        assert all(current[k] == x[k] for k in ['path', 'sha256', 'bytes']), x['path']
    if options.freeze:
        write('handoff-locks.json', {'counter_reviewer_task_id': TASK, 'producer_task_id': PRODUCER,
                                   'role': 'counter-reviewer', 'status': 'frozen', 'review_status': 'completed',
                                   'accepted': False, 'frozen_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                                   'input_manifest': lock(JOB / 'input-locks.json'),
                                   'outputs': output_locks, 'excluded_host_files': sorted(HOST),
                                   'recommendation': decisions['overall_recommendation'],
                                   'limits': 'No self-hash; no formal receipt; no future bytes signed. R1 needs a new locked P and review chain. Freeze ends this task.'})
        print(json.dumps({'frozen': True, 'task_id': TASK, 'handoff_sha256': lock(JOB / 'handoff-locks.json')['sha256'],
                          'outputs': len(output_locks), 'checks': len(checks), 'accepted': False}, ensure_ascii=False))
    else:
        print(json.dumps({'draft': True, 'outputs_ready': len(output_locks), 'checks': len(checks), 'accepted': False}))


if __name__ == '__main__':
    main()
