"""Bounded, read-only input checks. --write-draft creates local QA once.

No corpus generation, normalization, patching, or formal acceptance is performed.
Default execution prints a report and never writes. Literary findings are in C.
"""
import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-two-small-final-producers-20261011-dg/job-01'
DC = ROOT / 'build/cli-construction/m3-artifacts-east-sea-small-reworks-20261007-dc/job-02'
DD = ROOT / 'build/cli-construction/m3-resumed-four-counters-20261011-dd/job-04'
P_LOCK = '90D8A439AD47B359BF90CD1E70A2FD587FF86EA278EF43EFA16C6B28D6CD43B7'
C_ID = '01a1294f-134e-7051-a181-6f6eb809522c'
P_ID = '01a12941-763a-7ee1-8968-772039d9e7d6'


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def sha(path):
    return digest(path.read_bytes())


def rel(path):
    return path.resolve().relative_to(ROOT).as_posix()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def first_event(path):
    with path.open(encoding='utf-8-sig') as f:
        record = json.loads(f.readline())
    assert record['type'] == 'thread.started'
    return record


def row(path, key, value):
    with path.open(encoding='utf-8-sig', newline='') as f:
        found = [r for r in csv.DictReader(f, delimiter='\t') if r[key] == value]
    assert len(found) == 1, (str(path), value, len(found))
    return found[0]


def main():
    checks = {}
    input_locks = []

    def check(name, value):
        checks[name] = bool(value)
        assert value, name

    def lock(path, expected=None, scope='hash only; no literary reading implied'):
        entry = {'path': rel(path), 'sha256': sha(path), 'bytes': path.stat().st_size,
                 'reading_scope': scope}
        if expected is not None:
            entry['expected_sha256'] = expected
            entry['matched_expected'] = entry['sha256'] == expected
            assert entry['matched_expected'], rel(path)
        input_locks.append(entry)
        return entry

    p_manifest = read_json(P / 'handoff-locks.json')
    lock(P / 'handoff-locks.json', P_LOCK, 'full current producer handoff read')
    for entry in p_manifest['outputs']:
        p = P / entry['path']
        got = lock(p, entry['sha256'], 'full current producer artifact read')
        check('P-output-size:' + entry['path'], got['bytes'] == entry['bytes'])

    # Direct P's input locks are checked without recursively reopening old chains.
    fully_read = {
        'AGENTS.md',
        'data/nomenclature/batches/attempts/M3-east-sea-20261011-local-issues/adjudication.md',
        rel(DC / 'producer.md'), rel(DC / 'field-successors.json'),
        rel(DD / 'counter-review.md'), rel(DD / 'field-dispositions.json'),
        rel(DD / 'source-read-evidence.jsonl'), rel(DD / 'reading-scope.json'),
        rel(DD / 'qa.json'), rel(DD / 'preserved-metadata.json'),
    }
    for entry in p_manifest['inputs']:
        path = ROOT / entry['path']
        scope = 'full file read' if rel(path) in fully_read else 'hash only'
        if path.name == 'handoff-locks.json':
            scope = 'direct DC/DD manifest read and parsed; no recursive historical review'
        if path == ROOT / 'build/zh-critical.txt':
            scope = 'whole-file version hash; 18 locked paragraphs read through DD and matched to current generated text'
        if path == ROOT / 'data/nomenclature/items.tsv':
            scope = 'whole-file hash; NOM-000544 row read only'
        if path == ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json':
            scope = 'full version snapshot read; projection declaration only, not recomputed'
        got = lock(path, entry['sha256'], scope)
        check('P-input-size:' + rel(path), got['bytes'] == entry['bytes'])

    c_event = first_event(JOB / 'stdout.jsonl')
    p_event = first_event(P / 'stdout.jsonl')
    check('C-real-first-thread', c_event['thread_id'] == C_ID)
    check('P-real-first-thread', p_event['thread_id'] == P_ID)
    check('C-distinct-from-P-and-root-and-direct-old-PC', C_ID not in {
        P_ID, '01a0b8cd-4168-7bb2-a7fd-afa33b150d85',
        '01a116a5-e389-7fe3-bd14-7c27c873e6e2', '01a1292c-315d-79d0-985a-fcd6aadf9c4a'})
    payload = read_json(P / 'field-successors.json')
    old_payload = read_json(DC / 'field-successors.json')
    check('one-field', len(payload['field_successors']) == 1)
    target = payload['field_successors'][0]
    prior = old_payload['field_successors'][0]
    check('target-exact', target['row_key'] == {'item_id': 'NOM-000544'} and
          target['field'] == 'notes' and target['change_key'] == 'successor-05' and
          target['proposal_revision'] == 3 and target['path'] == 'data/nomenclature/items.tsv')
    before = '漂浮之海的具体边界、形成时间与方式未明。SU-000500-P0007记录'
    after = '漂浮之海的具体边界、形成时间与方式未明；本次证据窗未说明妖灵之门的精确位置。SU-000500-P0007记录'
    suffix = ('本次证据窗没有说明妖灵之门的精确位置：SU-000485-P0078只给出约期中的“门前”地标，'
              'SU-000500-P0011只给出漂浮之海的天运星外东部方位；海的方位不能补定门址。'
              '此限度仅及本次证据窗，不外推全书其他位置。')
    check('notes-exact-single-restoration', prior['new'].count(before) == 1 and
          target['new'] == prior['new'].replace(before, after, 1))
    check('rationale-exact-append-only', target['rationale_new'] == prior['rationale_new'] + suffix)
    check('rationale-duplicate-exact', target['rationale'] == target['rationale_new'])
    check('formal-old-preserved', target['old'] == prior['old'])
    check('historical-old-rationale-preserved', target['rationale_old'] == prior['rationale_old'])
    check('anchors-preserved', target['evidence_ids'] == prior['evidence_ids'])
    for key, hash_key in [('old', 'old_value_sha256_utf8'), ('new', 'new_value_sha256_utf8'),
                          ('rationale_old', 'rationale_old_sha256_utf8'),
                          ('rationale_new', 'rationale_new_sha256_utf8')]:
        check('payload-string-hash:' + key, digest(target[key].encode('utf-8')) == target[hash_key])
    check('prior-notes-hash', sha_text(prior['new']) == target['previous_proposal_new_sha256_utf8'])
    check('prior-rationale-hash', sha_text(prior['rationale_new']) == target['previous_proposal_rationale_sha256_utf8'])
    p_text = (P / 'producer.md').read_text(encoding='utf-8')
    for key in ['old', 'new', 'rationale_old', 'rationale_new']:
        check('readable-P-contains-full:' + key, target[key] in p_text)
    dd_target = read_json(DD / 'field-dispositions.json')['fields'][0]
    check('prior-C-binds-exact-DC-notes-and-reason',
          dd_target['reviewed_new'] == prior['new'] and dd_target['rationale_new'] == prior['rationale_new'])

    # Stable IDs and exact critical text; generated line numbers are not source_line.
    evidence = [json.loads(x) for x in (DD / 'source-read-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    expected_ids = [f'SU-000485-P{x:04d}' for x in range(74, 81)] + [f'SU-000500-P{x:04d}' for x in range(1, 12)]
    check('18-paragraphs-in-order', [x['paragraph_id'] for x in evidence] == expected_ids == target['evidence_ids'])
    lines = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8-sig').splitlines()
    counts = Counter(lines)
    manifest_path = ROOT / 'build/manifests/paragraphs.jsonl'
    dd_lock = read_json(DD / 'handoff-locks.json')
    expected_manifest = next(x['sha256'] for x in dd_lock['inputs'] if Path(x['path']).name == 'paragraphs.jsonl')
    lock(manifest_path, expected_manifest, 'whole-file hash and selected 18 stable-ID records mechanically matched; not whole manifest literary reading')
    selected = {}
    with manifest_path.open(encoding='utf-8-sig') as f:
        for line in f:
            # Select exact IDs after parsing; text matching alone does not establish identity.
            rec = json.loads(line)
            if rec['paragraph_id'] in expected_ids:
                selected[rec['paragraph_id']] = rec
    check('manifest-selection-count', len(selected) == 18)
    paragraph_checks = []
    for e in evidence:
        m = selected[e['paragraph_id']]
        text_hash = sha_text(e['zh_critical'])
        match = all(e[k] == m[k] for k in ['paragraph_id','source_unit_id','ordinal','source_line','zh_critical','critical_sha256','patch_ids'])
        check('paragraph:' + e['paragraph_id'], match and text_hash == e['critical_sha256'] and
              lines[e['generated_critical_line_1based'] - 1] == e['zh_critical'] and counts[e['zh_critical']] == 1)
        paragraph_checks.append({'paragraph_id': e['paragraph_id'], 'text_sha256': text_hash,
                                 'generated_line_1based': e['generated_critical_line_1based'],
                                 'source_line': e['source_line'], 'matched': True})
    check('continuous-windows', [e['generated_critical_line_1based'] for e in evidence[:7]] == list(range(31403,31410))
          and [e['generated_critical_line_1based'] for e in evidence[7:]] == list(range(32298,32309)))

    previous_metadata = read_json(DD / 'preserved-metadata.json')['rows']
    metadata = {}
    for label, path, key, value in [
        ('item', ROOT/'data/nomenclature/items.tsv', 'item_id', 'NOM-000544'),
        ('origin', ROOT/'data/nomenclature/chinese-origins.tsv', 'claim_id', 'ZHOR-006578'),
        ('dossier', ROOT/'data/nomenclature/dossiers.tsv', 'dossier_id', 'DOS-007135')]:
        metadata[label] = row(path, key, value)
        check('metadata-row-identical-to-DD:' + label, metadata[label] == previous_metadata[label])
        if label != 'item':
            expected = next(x['sha256'] for x in dd_lock['inputs'] if Path(x['path']).name == path.name)
            lock(path, expected, 'whole-table hash; only ' + value + ' row read')
    check('formal-notes-still-old', metadata['item']['notes'] == target['old'])
    check('historical-access-date', metadata['origin']['accessed_at'] == '2026-08-28')
    check('historical-dossier-status-and-links', metadata['dossier']['status'] == 'accepted' and
          [metadata['dossier'][k] for k in ['producer_receipt_id','review_receipt_id','adjudication_receipt_id']] ==
          ['RCP-20260828-0523','RCP-20260828-0524','RCP-20260828-0525'])
    snapshot = read_json(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    check('inherited-projection-declaration', snapshot['chinese_projection_sha256'] == payload['base_versions']['captured_chinese_projection_sha256'])
    lock(ROOT / 'data/governance/schema.md', scope='full receipt contract read; no receipt issued')
    receipt_path = ROOT / 'data/governance/task-receipts.tsv'
    lock(receipt_path, scope='whole-file hash and exact-ID query for 0523/0524/0525 only; zero matched rows; historical receipt chain not revalidated')
    with receipt_path.open(encoding='utf-8-sig', newline='') as f:
        queried_receipts = [r for r in csv.DictReader(f, delimiter='\t') if r['receipt_id'] in
                           ['RCP-20260828-0523','RCP-20260828-0524','RCP-20260828-0525']]

    report = {
        'artifact': '东海单字段末次返修独立C有限只读QA',
        'counter_reviewer_task_id': C_ID, 'producer_task_id': P_ID,
        'performed_at_utc': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'status': 'declared mechanical checks passed; literary recommendation is in counter-review.md',
        'identity': {'C_first_event': c_event, 'P_first_event': p_event,
                     'first_records_only': True, 'owner_or_environment_identity_used': False},
        'producer_handoff_sha256': P_LOCK, 'input_locks': input_locks,
        'checks': checks, 'paragraph_checks': paragraph_checks,
        'reviewed_field_hashes': {k:v for k,v in target.items() if 'sha256' in k},
        'exact_delta': {'notes_before_fragment': before, 'notes_after_fragment': after,
                        'rationale_append': suffix},
        'historical_metadata_rows': metadata,
        'historical_receipt_query': {'ids': ['RCP-20260828-0523','RCP-20260828-0524','RCP-20260828-0525'],
                                    'matched_rows': len(queried_receipts),
                                    'limit': 'Only the unchanged origin/dossier date, status, and pointers are confirmed. No claim that the historical receipt chain was revalidated; no new M2 issue or approval is created.'},
        'base_versions': payload['base_versions'], 'projection_recomputed': False,
        'limits': ['No full-book, full-use or other-seven-field review',
                   'No recursive CS/CY review or historical-approval revalidation',
                   'No formal source/table/receipt writes; no external research or English candidate',
                   'No whole-project validator invoked; code verifies bytes and anchors, not literary meaning'],
        'authority': {'role': 'counter-reviewer', 'adjudication_signed': False, 'accepted': False,
                      'M2_or_M3_acceptance': False, 'future_bytes_preapproved': False},
    }
    # Make sure inputs did not change during this check, including the formal tables.
    check('all-inputs-unchanged-during-QA', all(sha(ROOT/x['path']) == x['sha256'] for x in input_locks))
    if '--write-draft' in sys.argv:
        assert not (JOB / 'handoff-locks.json').exists(), 'Already frozen'
        with (JOB / 'qa.json').open('x', encoding='utf-8', newline='\n') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            f.write('\n')
        print(json.dumps({'checks_passed': len(checks), 'source_paragraphs': len(paragraph_checks),
                          'input_locks': len(input_locks), 'historical_receipt_query_matches': len(queried_receipts),
                          'output': str(JOB/'qa.json')}, ensure_ascii=False))
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))


def sha_text(text):
    return digest(text.encode('utf-8'))


if __name__ == '__main__':
    main()
