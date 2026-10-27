"""Read-only finite C checks. --write-report is allowed only before this C freezes."""
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict
import csv
import hashlib
import json
import sys

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-ji-upper-small-reworks-20261007-cf/job-01'
OLDP = ROOT / 'build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03'
OLDC = ROOT / 'build/cli-construction/m3-six-ready-counters-20261007-cc/job-01'
TASK = '01a11641-f824-7e92-a597-6fb0552e3418'

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def ptr(x, pointer):
    for k in pointer.lstrip('/').split('/'):
        k = k.replace('~1', '/').replace('~0', '~')
        x = x[int(k)] if isinstance(x, list) else x[k]
    return x

def changed(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(a.keys() | b.keys()):
            if k not in a or k not in b:
                out.append(path + '/' + k)
            else:
                out.extend(changed(a[k], b[k], path + '/' + k))
        return out
    return [] if a == b else [path]

def rows(rel):
    with (ROOT / rel).open(encoding='utf-8-sig', newline='') as f:
        return [r for r in csv.DictReader(f, delimiter='\t') if r['item_id'] == 'NOM-002314']

def main():
    assert set(sys.argv[1:]) <= {'--write-report'}
    writing = '--write-report' in sys.argv
    if writing:
        assert not (JOB / 'handoff-locks.json').exists(), 'Frozen C bytes'
    checks = []
    def check(name, ok):
        if not ok:
            raise AssertionError(name)
        checks.append(name)
    identity = read(JOB / 'identity-evidence.json')
    with (JOB / 'stdout.jsonl').open('rb') as f:
        raw = f.readline()
    check('own-thread.started-identity', json.loads(raw) == {'type': 'thread.started', 'thread_id': TASK} and identity['event_raw'] == raw.decode() and identity['event_line_sha256'] == sha(raw))
    review = read(JOB / 'review-decisions.json')
    check('C-role-and-distinct-task', review['counter_reviewer_task_id'] == TASK and review['role'] == 'counter-reviewer' and TASK not in {review['producer_task_id'], '01a115fc-be34-7d21-b611-cfbd58fbd875', '01a11617-311d-7501-8aa2-4312fef0fd1d', '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'})
    check('C-is-not-A-or-future-approval', review['accepted'] is False and review['future_bytes_approved'] is False and review['formal_ids_reserved'] is False and review['scope_id'] == 'NOM-002314' and review['stage'] == 'M3')
    manifest = read(JOB / 'input-locks.json')
    check('input-paths-unique', len({f['path'] for f in manifest['inputs']}) == len(manifest['inputs']))
    for entry in manifest['inputs']:
        b = (ROOT / entry['path']).read_bytes()
        check('input:' + entry['path'], sha(b) == entry['sha256'] and len(b) == entry['bytes'])
    for key, path, expected in [
        ('reviewed_handoff', P / 'handoff-locks.json', '67002BC9CE705300D8A553054ADE7C15B731FC849B417D6AB21133B558709E1E'),
        ('reviewed_production', P / 'production.md', '58EE724BCD6992370ADEB817C01E46B02885EE972EA9CC7649A71ED63278C77C'),
        ('reviewed_subject', P / 'production-subject.json', '0856F605EFB3083D1A30B7DBBE2DDC8803670A0DE208B3A3245DAA91F0DBA1C7')]:
        check(key, sha(path.read_bytes()) == review[key]['sha256'] == expected)
    check('direct-P-internal-28-inputs', len(read(P / 'input-locks.json')['inputs']) == 28 and all(any(e['path'] == q['path'] and e['sha256'] == q['sha256'] and e['bytes'] == q['bytes'] for e in manifest['inputs']) for q in read(P / 'input-locks.json')['inputs']))
    for base, wanted_count in [(P, 16), (OLDP, 17), (OLDC, 11)]:
        entries = read(base / 'handoff-locks.json')['outputs']
        check('handoff-lock-coverage:' + base.parent.name, len(entries) == wanted_count and all(any(e['path'] == q['path'] and e['sha256'] == q['sha256'] for e in manifest['inputs']) for q in entries))
    snapshot = read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    check('B571', sha((ROOT / 'build/zh-critical.txt').read_bytes()) == 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0')
    check('D82B', sha((ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json').read_bytes()) == 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA')
    check('F0CA-snapshot-declaration-only', snapshot['chinese_projection_sha256'] == manifest['snapshot_declared_chinese_projection_sha256'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C')
    scope = read(JOB / 'reading-scope.json')
    expected_ids = [f"{r['source_unit_id']}-P{n:04d}" for r in scope['independent_continuous_ranges'] for n in range(r['first_ordinal'], r['last_ordinal'] + 1)]
    target = set(expected_ids)
    rootrows = {}
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        for line in f:
            p = json.loads(line)
            if p['paragraph_id'] in target:
                rootrows[p['paragraph_id']] = p
    evidence = [json.loads(t) for t in (P / 'direct-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    check('62-continuous-paragraphs-no-extra', len(evidence) == len(target) == len(rootrows) == scope['actual_unique_paragraphs'] == 62 and expected_ids == [e['paragraph_id'] for e in evidence])
    lines = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8').splitlines()
    target_texts = {e['zh_critical'] for e in rootrows.values()}
    positions = defaultdict(list)
    for n, line in enumerate(lines, 1):
        if line in target_texts:
            positions[line].append(n)
    evidence_md = (P / 'direct-evidence.md').read_text(encoding='utf-8')
    source_checks = []
    for e in evidence:
        r = rootrows[e['paragraph_id']]
        check('source-paragraph:' + e['paragraph_id'], all(e[k] == v for k, v in r.items()) and positions[r['zh_critical']] == [e['critical_text_line']] and sha(r['zh_critical'].encode()) == r['critical_sha256'] and evidence_md.count(r['zh_critical']) == 1)
        source_checks.append({k: e[k] for k in ['paragraph_id', 'source_line', 'critical_text_line', 'critical_sha256']})
    for r in scope['independent_continuous_ranges']:
        seq = [e['critical_text_line'] for e in evidence if e['source_unit_id'] == r['source_unit_id']]
        check('range-continuity:' + r['source_unit_id'], len(seq) == r['count'] and seq == list(range(seq[0], seq[-1] + 1)))
    proposal = read(P / 'nomenclature-successors.proposed.json')
    s = proposal['successors'][0]
    oldproposal = read(OLDP / 'nomenclature-successors.proposed.json')
    olds = next(s for s in oldproposal['successors'] if s['item_id'] == 'NOM-002314')
    active = next(i for i in read(ROOT / s['active_dossier_path'])['item_records'] if i['item_id'] == 'NOM-002314')
    check('formal-current-item-old', rows('data/nomenclature/items.tsv') == [s['item_old']])
    check('formal-current-origin-old', rows('data/nomenclature/chinese-origins.tsv') == s['origin_rows_observed'] == [s['claim_successor']['old_record']])
    check('formal-current-dossier-pointer', rows('data/nomenclature/dossiers.tsv') == s['dossier_rows_observed'])
    check('active-dossier-old-and-query-unchanged', active == s['active_dossier_item_old'] == olds['active_dossier_item_old'])
    diff = read(P / 'exact-diff.json')
    prose = (JOB / 'counter-review.md').read_text(encoding='utf-8')
    counts = {'formal_record_differences': 8, 'rejected_proposal_differences': 7, 'active_repeat_dispositions': 9}
    check('24-differences-covered-once', len(review['dispositions']) == 24 and len({r['review_id'] for r in review['dispositions']}) == 24)
    for group, n in counts.items():
        got = [x for x in review['dispositions'] if x['producer_diff_group'] == group]
        check('group:' + group, len(got) == len(diff[group]) == n and {x['producer_diff_index'] for x in got} == set(range(n)))
    for d in review['dispositions']:
        original = diff[d['producer_diff_group']][d['producer_diff_index']]
        check('exact-reviewed-bytes:' + d['review_id'], all(d[k] == v for k, v in original.items()) and d['old_utf8_sha256'] == sha(d['old'].encode()) and d['new_utf8_sha256'] == sha(d['new'].encode()) and d['old'] != d['new'] and d['rationale'] in prose)
        if d['producer_diff_group'] == 'formal_record_differences':
            if d['path'] == 'data/nomenclature/items.tsv':
                old, new = s['item_old'][d['field']], s['item_changes'][d['field']]['new']
            elif d['path'] == s['active_dossier_path']:
                old, new = active[d['field']], s['dossier_passage_successor'][d['field']]['new']
            else:
                old, new = s['claim_successor']['old_record'][d['field']], s['claim_successor']['new_fields'][d['field']]
            check('formal-old-new:' + d['review_id'], old == d['old'] and new == d['new'])
        else:
            if 'json_pointer' in d:
                old = ptr(read(ROOT / d['path']), d['json_pointer'])
            else:
                txt = (ROOT / d['path']).read_text(encoding='utf-8')
                check('old-block-unique:' + d['review_id'], txt.count(d['old']) == 1)
                old = d['old']
            dest = d['destination']
            if '#/' in dest:
                file, pointer = dest.split('#', 1)
                new = ptr(read(P / file), pointer)
            else:
                file = 'production.md' if dest.startswith('production.md') else 'handoff.md'
                check('new-block-present:' + d['review_id'], d['new'] in (P / file).read_text(encoding='utf-8'))
                new = d['new']
            check('upstream-actual-difference:' + d['review_id'], old == d['old'] and new == d['new'])
    actual_successor_changes = changed(olds, s)
    declared_successor_changes = [d['json_pointer'].replace('/successors/1', '', 1) for d in diff['rejected_proposal_differences']] + ['/limits', '/effective_successor_check']
    check('all-nine-actual-successor-changes-covered', sorted(actual_successor_changes) == sorted(declared_successor_changes))
    decision = read(P / 'decisions.authored.json')
    d = decision['nomenclature_decisions'][0]
    oldd = next(d for d in read(OLDP / 'decisions.authored.json')['nomenclature_decisions'] if d['item_id'] == 'NOM-002314')
    actual_decision_changes = changed(oldd, d)
    check('all-six-actual-decision-changes-covered', sorted(actual_decision_changes) == sorted('/' + k for k in ['new_novel_sense', 'new_uncertainty', 'new_locator', 'new_claim_notes', 'reason', 'limits']))
    extra = review['additional_actual_differences']
    check('four-extra-dispositions-in-readable-C', [e['review_id'] for e in extra] == ['E01', 'E02', 'E03', 'E04'] and all(e['rationale'] in prose for e in extra))
    check('E01-actual-old-new', extra[0]['old'] == olds['effective_successor_check'] and extra[0]['new'] == s['effective_successor_check'])
    check('E02-actual-top-level-metadata', extra[1]['old'] == {k: v for k, v in oldproposal.items() if k != 'successors'} and extra[1]['new'] == {k: v for k, v in proposal.items() if k != 'successors'})
    check('E03-actual-top-level-repeats', extra[2]['new'] == {k: decision[k] for k in ['unresolved', 'new_external_conclusions', 'source_patches']})
    check('E04-scope-reduction', extra[3]['old_successor_ids'] == [v['item_id'] for v in oldproposal['successors']] and extra[3]['new_successor_ids'] == ['NOM-002314'] and extra[3]['new_source_decisions_present'] is False)
    nf = s['claim_successor']['new_fields']
    check('one-novel-sense-value', nf['claim_text'] == d['new_novel_sense'] == s['dossier_passage_successor']['novel_sense']['new'])
    check('one-uncertainty-value', decision['unresolved'] == review['unresolved'] == d['new_uncertainty'] == s['dossier_passage_successor']['uncertainty_confidence']['new'])
    check('one-limits-value', proposal['limits'] == s['limits'] == d['limits'])
    check('minimal-notes-replacement', s['item_changes']['notes']['new'] == s['item_old']['notes'].replace(active['novel_sense'], d['new_novel_sense']).replace(active['uncertainty_confidence'], d['new_uncertainty']).replace('证据锚：SU-001098-P0041。', '证据锚：' + d['new_locator'] + '。'))
    check('fifteen-anchored-claim-excerpts', len(nf['evidence_excerpt_or_fact'].splitlines()) == 15)
    for t in nf['evidence_excerpt_or_fact'].splitlines():
        pid, excerpt = t.split('：', 1)
        check('claim-excerpt:' + pid, rootrows[pid]['zh_critical'].strip() == excerpt)
    check('dates-retain-history', nf['accessed_at'] == review['accessed_at'] == '2026-10-07' and s['claim_successor']['old_record']['accessed_at'] == '2026-08-28')
    check('no-source-patches-or-external-claims', review['source_patches'] == decision['source_patches'] == [] and review['new_external_conclusions'] == decision['new_external_conclusions'] == [])
    check('no-formal-claim-or-receipt-reservation', s['claim_successor']['claim_id'] is None and s['claim_successor']['evidence_receipt_id'] is None and s['claim_successor']['status'] == 'proposed')
    check('six-history-dispositions', len(review['historical_reference_dispositions']) == 6 and all(all(r[k] == v for k, v in p.items()) for r, p in zip(review['historical_reference_dispositions'], diff['historical_references_preserved'])))
    if (JOB / 'handoff-locks.json').exists():
        for entry in read(JOB / 'handoff-locks.json')['outputs']:
            b = (ROOT / entry['path']).read_bytes()
            check('frozen-C-output:' + entry['path'], sha(b) == entry['sha256'] and len(b) == entry['bytes'])
    report = {
        'counter_reviewer_task_id': TASK, 'checked_at': datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z'),
        'status': 'passed', 'accepted': False, 'checks_count': len(checks), 'checks': checks,
        'source_checks': source_checks, 'actual_successor_changed_paths': actual_successor_changes,
        'actual_decision_changed_paths': actual_decision_changes,
        'direct_P_read_only_QA_observed': {'status': 'passed', 'checks_count': 227, 'report_written': False, 'frozen': True, 'accepted': False},
        'limits': '有限机械QA；不替代C文学判断，不是阶段validator或投影重算，不预签A及未来安装。'
    }
    if writing:
        (JOB / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'status': 'passed', 'checks_count': len(checks), 'source_paragraphs': len(source_checks), 'report_written': writing, 'accepted': False}))

if __name__ == '__main__':
    main()
