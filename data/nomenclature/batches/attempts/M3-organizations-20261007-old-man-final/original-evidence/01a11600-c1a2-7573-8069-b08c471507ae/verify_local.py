"""Build the authorized one-cell overlay; check inputs read-only; freeze this job.

No corpus, formal table, registry, or upstream artifact is written. This is
limited handoff QA, not a replacement for novel_pipeline or literary C/A.
"""
import argparse
import csv
import hashlib
import io
import json
from datetime import datetime
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-organizations-local-producer-20261007-bu/job-01'
C = ROOT / 'build/cli-construction/m3-three-local-counters-20261007-bw/job-02'
OLD_INPUTS = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs'
A = ROOT / 'data/nomenclature/batches/attempts/M3-organizations-20261007-local-second/adjudication.md'
P_LOCK = '018FCE85C20A84A0289116DA01F5C2B6397CA20E4E92724A16D8632FF2FFFAD6'
C_LOCK = '74A6C16B3D693B43E05C5C61BD4A5A3552C7332402C673FD46D6A92ED54CC101'
TASK = '01a11600-c1a2-7573-8069-b08c471507ae'
OLD = 'an elder of the Devouring Moon Clan'
NEW = 'an elderly man of the Devouring Moon Clan'
ANCHOR = 'SU-001195-P0003'
FIELD = 'actual_english_name_or_construction'
VERSIONS = {
    'critical_sha256': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
    'paragraphs_sha256': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
    'm2_snapshot_sha256': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
    'chinese_projection_sha256': 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C',
}


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def record(path, relative=False):
    data = path.read_bytes()
    return {'path': path.relative_to(JOB).as_posix() if relative else path.as_posix(),
            'sha256': sha(data), 'bytes': len(data)}


def write(name, text):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: writes prohibited'
    target = JOB / name
    assert target.parent == JOB and name not in {
        'prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'}
    target.write_bytes(text.encode('utf-8'))


def write_json(name, obj):
    write(name, json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def identity():
    with (JOB / 'stdout.jsonl').open('rb') as f:
        first = f.readline()
    event = json.loads(first)
    assert event == {'type': 'thread.started', 'thread_id': TASK}
    return {'source': 'own host-maintained stdout.jsonl first thread.started',
            'event': event, 'first_record_bytes_sha256': sha(first)}


def expected_inputs():
    assert sha((P / 'handoff-locks.json').read_bytes()) == P_LOCK
    assert sha((C / 'handoff-locks.json').read_bytes()) == C_LOCK
    ph, ch = read_json(P / 'handoff-locks.json'), read_json(C / 'handoff-locks.json')
    assert ph['task_id'] == '01a115cd-de0c-7452-a7ac-7ee26fbe544e'
    assert ch['task_id'] == '01a115e5-73f1-78a1-a863-8cfd7e819df7'
    assert ph['fixed_versions'] == ch['fixed_versions'] == VERSIONS
    paths = [ROOT / 'AGENTS.md', ROOT / 'data/governance/schema.md', A,
             P / 'handoff-locks.json', C / 'handoff-locks.json']
    for directory, entries in [(P, ph['artifacts']), (C, [a for a in ch['artifacts']
                                if a['path'] in ('counter-review.md', 'use-opinions.tsv', 'inherited-context.md')])]:
        for entry in entries:
            path = directory / entry['path']
            assert sha(path.read_bytes()) == entry['sha256'], str(path)
            paths.append(path)
    for path, key in [
        (ROOT / 'build/zh-critical.txt', 'critical_sha256'),
        (ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json', 'm2_snapshot_sha256'),
        (OLD_INPUTS / 'paragraphs.jsonl', 'paragraphs_sha256'),
        (OLD_INPUTS / 'zh-critical.txt', 'critical_sha256'),
        (OLD_INPUTS / 'm2-chinese-nomenclature-snapshot.json', 'm2_snapshot_sha256'),
    ]:
        assert sha(path.read_bytes()) == VERSIONS[key], str(path)
        paths.append(path)
    snap = read_json(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snap['chinese_projection_sha256'] == VERSIONS['chinese_projection_sha256']
    return [record(p) for p in paths]


def evidence():
    wanted = [f'SU-001195-P{i:04d}' for i in range(1, 9)]
    selected = []
    with (OLD_INPUTS / 'paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            if 'SU-001195-' in line:
                obj = json.loads(line)
                if obj['paragraph_id'] in wanted:
                    selected.append(obj)
    assert [o['paragraph_id'] for o in selected] == wanted
    texts = {o['zh_critical'] for o in selected}
    locations = {t: [] for t in texts}
    with (ROOT / 'build/zh-critical.txt').open(encoding='utf-8-sig') as f:
        for number, line in enumerate(f, 1):
            text = line.rstrip('\r\n')
            if text in locations:
                locations[text].append(number)
    result = []
    for obj in selected:
        assert sha(obj['zh_critical'].encode('utf-8')) == obj['critical_sha256']
        assert len(locations[obj['zh_critical']]) == 1
        result.append({'paragraph_id': obj['paragraph_id'], 'source_unit_id': obj['source_unit_id'],
                       'ordinal': obj['ordinal'], 'paragraphs_source_line': obj['source_line'],
                       'generated_critical_line': locations[obj['zh_critical']][0],
                       'zh_critical': obj['zh_critical'], 'critical_sha256': obj['critical_sha256']})
    return result


def revised_bytes():
    original = (P / 'use-coverage.tsv').read_bytes()
    lines = original.splitlines(keepends=True)
    assert len(lines) == 41
    fields = lines[14].rstrip(b'\r\n').decode('utf-8').split('\t')
    assert fields[0] == ANCHOR and fields[2] == OLD
    assert lines[0].decode('utf-8').split('\t')[2] == FIELD
    assert original.count(OLD.encode('utf-8')) == 1
    lines[14] = lines[14].replace(OLD.encode('utf-8'), NEW.encode('utf-8'))
    return b''.join(lines)


def prepare():
    inputs, own_identity, source = expected_inputs(), identity(), evidence()
    write_json('input-locks.json', {'producer_task_id': TASK, 'identity_evidence': own_identity,
               'fixed_versions': VERSIONS, 'inputs': inputs,
               'projection_verification': 'F0CA inherited and checked in locked D82B snapshot; no all-project recomputation'})
    # This file is a byte-preserving derivative of the locked table, not an upstream write.
    write('use-coverage.tsv', revised_bytes().decode('utf-8'))
    write('source-evidence.jsonl', ''.join(json.dumps(o, ensure_ascii=False) + '\n' for o in source))
    intro = '# 本次直接回读：SU-001195-P0001—P0008\n\n仅录 B571 生成中文正文；8个连续完整段。paragraphs_source_line 为输入段表原字段，generated_critical_line 才是当前生成正文物理行。\n\n'
    write('source-context.md', intro + '\n\n'.join(
        f"{o['paragraph_id']} · generated critical line {o['generated_critical_line']} · 段哈希 {o['critical_sha256']}\n\n{o['zh_critical']}" for o in source) + '\n')
    base_lines = (P / 'use-coverage.tsv').read_text(encoding='utf-8-sig').splitlines()
    new_lines = revised_bytes().decode('utf-8-sig').splitlines()
    write_json('exact-delta.json', {
        'producer_task_id': TASK, 'role': 'producer', 'stage': 'M3', 'accepted': False,
        'base_directory': P.as_posix(), 'base_handoff_sha256': P_LOCK,
        'base_file_sha256': sha((P / 'use-coverage.tsv').read_bytes()),
        'semantics': 'Only one field in physical line 15 is replaced. This job use-coverage.tsv is the exact resulting table. All other bytes are inherited, not newly authored or accepted. Old d01-d17 stay at their locked path. No upstream write or future-byte acceptance.',
        'changes': [{'local_change': 'u15', 'finding_id': 'C-R1-U15', 'file': 'use-coverage.tsv',
                     'physical_line': 15, 'data_row': 14, 'anchor': ANCHOR, 'field': FIELD,
                     'old': OLD, 'new': NEW, 'old_row': base_lines[14], 'new_row': new_lines[14],
                     'direct_source_anchor': source[2],
                     'supporting_context': [o['paragraph_id'] for o in source]}],
        'inherited_exact_delta': record(P / 'exact-delta.json'),
        'necessity_of_other_replacements': 'Exact old phrase occurs only in use-coverage.tsv:15 among the 13 locked P artifacts; no other active repetition to replace. Historical C/A quotations remain evidence.'})


def check():
    locks = read_json(JOB / 'input-locks.json')
    assert locks['inputs'] == expected_inputs(), 'Input changed after preparation'
    assert locks['identity_evidence'] == identity()
    current = (JOB / 'use-coverage.tsv').read_bytes()
    assert current == revised_bytes()
    old_rows = list(csv.DictReader(io.StringIO((P / 'use-coverage.tsv').read_text(encoding='utf-8-sig')), delimiter='\t'))
    new_rows = list(csv.DictReader(io.StringIO(current.decode('utf-8-sig')), delimiter='\t'))
    changes = [(i + 2, k) for i, (old, new) in enumerate(zip(old_rows, new_rows)) for k in old if old[k] != new[k]]
    assert changes == [(15, FIELD)]
    source = evidence()
    assert [json.loads(s) for s in (JOB / 'source-evidence.jsonl').read_text(encoding='utf-8').splitlines()] == source
    delta = read_json(JOB / 'exact-delta.json')
    assert len(delta['changes']) == 1
    change = delta['changes'][0]
    assert (change['old'], change['new'], change['anchor'], change['field']) == (OLD, NEW, ANCHOR, FIELD)
    assert change['old_row'] == (P / 'use-coverage.tsv').read_text(encoding='utf-8-sig').splitlines()[14]
    assert change['new_row'] == current.decode('utf-8-sig').splitlines()[14]
    assert change['direct_source_anchor'] == source[2]
    old_delta = read_json(P / 'exact-delta.json')
    assert len(old_delta['changes']) == 17
    ph = read_json(P / 'handoff-locks.json')
    repeats = [{'path': a['path'], 'physical_line': i} for a in ph['artifacts']
               for i, line in enumerate((P / a['path']).read_text(encoding='utf-8-sig').splitlines(), 1)
               if OLD in line]
    assert repeats == [{'path': 'use-coverage.tsv', 'physical_line': 15}]
    protected = ['SU-001307-P0055', 'SU-001309-P0027', 'SU-000874-P0015']
    for anchor in protected:
        assert next(r for r in old_rows if r['anchor'] == anchor) == next(r for r in new_rows if r['anchor'] == anchor)
    for name in ('producer.md', 'handoff.md'):
        assert (JOB / name).is_file() and (JOB / name).stat().st_size > 0
    report = {'result': 'pass', 'scope': 'limited local read-only verification; not literary C/A or project acceptance',
              'inputs_verified': len(locks['inputs']), 'identity_event_verified': True,
              'fixed_versions': VERSIONS, 'changed_cells': [{'physical_line': 15, 'field': FIELD}],
              'table_rows': len(new_rows), 'other_rows_byte_unchanged': 39,
              'target_other_fields_unchanged': True, 'old_delta_spans_hash_preserved': 17,
              'protected_title_anchors_unchanged': protected,
              'exact_old_phrase_scan': {'locked_P_artifacts': len(ph['artifacts']), 'hits': repeats},
              'source_paragraphs': len(source), 'source_range': 'SU-001195-P0001—P0008',
              'critical_lines': [source[0]['generated_critical_line'], source[-1]['generated_critical_line']],
              'projection': 'D82B embedded F0CA binding checked; full projection not recomputed',
              'external_visits': 0, 'formal_pipeline_or_acceptance_not_run': True}
    if (JOB / 'handoff-locks.json').exists():
        frozen = read_json(JOB / 'handoff-locks.json')
        for a in frozen['artifacts']:
            assert record(JOB / a['path'], relative=True) == a
    return report


def freeze():
    report = check()
    write_json('mechanical-qa.json', report)
    names = ['producer.md', 'exact-delta.json', 'use-coverage.tsv', 'source-context.md',
             'source-evidence.jsonl', 'input-locks.json', 'mechanical-qa.json', 'handoff.md', 'verify_local.py']
    write_json('handoff-locks.json', {
        'task_id': TASK, 'role': 'producer', 'stage': 'M3', 'status': 'completed',
        'lifecycle': 'frozen-for-distinct-independent-bilingual-counter-review-and-eligible-adjudication',
        'accepted': False, 'frozen_at': datetime.now().astimezone().isoformat(timespec='seconds'),
        'identity_evidence': identity(), 'fixed_versions': VERSIONS,
        'scope': {'file': 'use-coverage.tsv', 'physical_line': 15, 'anchor': ANCHOR,
                  'field': FIELD, 'old': OLD, 'new': NEW, 'changed_cells': 1},
        'prior_producer_task_id': '01a115cd-de0c-7452-a7ac-7ee26fbe544e',
        'prior_producer_handoff_sha256': P_LOCK,
        'prior_counter_task_id': '01a115e5-73f1-78a1-a863-8cfd7e819df7',
        'prior_counter_handoff_sha256': C_LOCK,
        'direct_adjudication': record(A),
        'input_manifest': record(JOB / 'input-locks.json', relative=True),
        'reading_scope': {'A': 'complete direct local-second adjudication',
                          'P': 'complete direct producer.md; target row and related title/1195 rows; no 211-item rereview',
                          'C': 'complete direct counter-review.md and inherited-context.md; target use-opinion row',
                          'source': '8 continuous paragraphs SU-001195-P0001—P0008',
                          'old_reading_and_external_access': 'retained under original identities, dates, URLs and limits; not newly performed'},
        'artifacts': [record(JOB / name, relative=True) for name in names],
        'consumption_order': ['producer.md', 'exact-delta.json', 'use-coverage.tsv', 'source-context.md', 'input-locks.json', 'mechanical-qa.json'],
        'limits': ['Only the stated English field is new; other 39 uses and old 17 differences remain inherited.',
                   'B571/D82B preserved; F0CA binding inherited, no full projection recomputation.',
                   'No new external visits or claims; no lifetime research on nine men.',
                   'No C/A signature, accepted status, formal subject/receipt, source/table/upstream/host-file writes.',
                   'No helpers, M4/TP5, pilot/full translation, publishing or pushing. Freeze ends work.'],
        'manifest_rule': 'Does not hash itself; outer SHA256 emitted after final write.'})
    print(json.dumps({'handoff_sha256': sha((JOB / 'handoff-locks.json').read_bytes()),
                      'task_id': TASK, 'qa': report}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare', action='store_true')
    mode.add_argument('--check-only', action='store_true')
    mode.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    if args.prepare:
        prepare()
        print('Prepared one-cell overlay and eight-paragraph evidence; not frozen.')
    elif args.check_only:
        print(json.dumps(check(), ensure_ascii=False, indent=2))
    else:
        freeze()
