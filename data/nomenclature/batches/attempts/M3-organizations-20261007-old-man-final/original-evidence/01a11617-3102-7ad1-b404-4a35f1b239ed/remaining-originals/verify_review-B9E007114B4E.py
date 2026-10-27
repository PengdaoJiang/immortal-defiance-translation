"""Bounded lock/anchor/delta QA. Writes only this C job before freezing.

No literary judgment, corpus transformation, formal receipt, or project gate.
The upstream producer is invoked only with --check-only.
"""
import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-01'
OLD_P = ROOT / 'build/cli-construction/m3-organizations-local-producer-20261007-bu/job-01'
OLD_C = ROOT / 'build/cli-construction/m3-three-local-counters-20261007-bw/job-02'
PARAS = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/paragraphs.jsonl'
A = ROOT / 'data/nomenclature/batches/attempts/M3-organizations-20261007-local-second/adjudication.md'
TASK = '01a11617-3102-7ad1-b404-4a35f1b239ed'
P_TASK = '01a11600-c1a2-7573-8069-b08c471507ae'
P_LOCK = '84A91E1AD29AA507CCFCF13754BF3CBBBF04ED5CE609511880D3486ECA2F225A'
OLD = 'an elder of the Devouring Moon Clan'
NEW = 'an elderly man of the Devouring Moon Clan'
ANCHOR = 'SU-001195-P0003'
FIELD = 'actual_english_name_or_construction'
ARTIFACTS = ['counter-review.md', 'handoff.md', 'input-locks.json',
             'source-context.md', 'source-evidence.jsonl', 'mechanical-qa.json', 'verify_review.py']


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def read_json(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def record(p, relative=False):
    b = p.read_bytes()
    return {'path': p.relative_to(JOB).as_posix() if relative else p.as_posix(),
            'sha256': sha(b), 'bytes': len(b)}


def write(name, text):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: no further writes'
    assert name in ARTIFACTS + ['handoff-locks.json']
    p = JOB / name
    assert p.resolve().parent == JOB.resolve()
    p.write_bytes(text.encode('utf-8'))


def write_json(name, obj):
    write(name, json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def identity(directory, expected):
    with (directory / 'stdout.jsonl').open('rb') as f:
        first = f.readline()
    event = json.loads(first)
    assert event == {'type': 'thread.started', 'thread_id': expected}
    return {'path': (directory / 'stdout.jsonl').as_posix(), 'range': 'first record only, including line ending',
            'event': event, 'first_record_bytes': len(first), 'first_record_bytes_sha256': sha(first)}


def audit():
    assert sha((P / 'handoff-locks.json').read_bytes()) == P_LOCK
    ph = read_json(P / 'handoff-locks.json')
    assert ph['task_id'] == P_TASK and ph['accepted'] is False
    pl = read_json(P / 'input-locks.json')
    expected = [(Path(r['path']), r) for r in pl['inputs']]
    expected += [(P / r['path'], r) for r in ph['artifacts']]
    records = []
    for p, r in expected:
        actual = record(p)
        assert (actual['sha256'], actual['bytes']) == (r['sha256'], r['bytes']), str(p)
        records.append(actual)
    records += [record(P / 'handoff-locks.json'), record(JOB / 'prompt.txt')]
    assert len({r['path'] for r in records}) == len(records)
    identities = [identity(JOB, TASK), identity(P, P_TASK),
                  identity(OLD_P, ph['prior_producer_task_id']), identity(OLD_C, ph['prior_counter_task_id'])]
    assert len({i['event']['thread_id'] for i in identities}) == 4
    assert identities[1]['first_record_bytes_sha256'] == ph['identity_evidence']['first_record_bytes_sha256']
    old_bytes = (OLD_P / 'use-coverage.tsv').read_bytes()
    new_bytes = (P / 'use-coverage.tsv').read_bytes()
    old_lines, new_lines = old_bytes.splitlines(keepends=True), new_bytes.splitlines(keepends=True)
    assert len(old_lines) == len(new_lines) == 41
    assert [i+1 for i, (x,y) in enumerate(zip(old_lines,new_lines)) if x != y] == [15]
    assert old_lines[14].count(OLD.encode()) == 1
    assert new_lines[14] == old_lines[14].replace(OLD.encode(), NEW.encode())
    rows = lambda b: list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')), delimiter='\t'))
    old_rows, new_rows = rows(old_bytes), rows(new_bytes)
    diff = [{'physical_line': i+2, 'anchor': y['anchor'], 'field': k, 'old': x[k], 'new': y[k]}
            for i,(x,y) in enumerate(zip(old_rows,new_rows)) for k in x if x[k] != y[k]]
    assert diff == [{'physical_line': 15, 'anchor': ANCHOR, 'field': FIELD, 'old': OLD, 'new': NEW}]
    delta = read_json(P / 'exact-delta.json')
    assert len(delta['changes']) == 1
    change = delta['changes'][0]
    assert all(change[k] == diff[0][k] for k in diff[0])
    assert change['old_row'] == old_lines[14].decode().rstrip('\r\n')
    assert change['new_row'] == new_lines[14].decode().rstrip('\r\n')
    assert delta['inherited_exact_delta'] == record(OLD_P / 'exact-delta.json')
    old_delta = read_json(OLD_P / 'exact-delta.json')
    assert [d['local_change'] for d in old_delta['changes']] == [f'd{i:02}' for i in range(1,18)]
    protected = ['SU-001307-P0055', 'SU-001309-P0027', 'SU-000874-P0015']
    for anchor in protected:
        assert next(r for r in old_rows if r['anchor'] == anchor) == next(r for r in new_rows if r['anchor'] == anchor)
    anchors = {r['anchor'] for r in new_rows}
    assert len(anchors) == 40
    wanted = [f'SU-001195-P{i:04}' for i in range(1,9)]
    found = {}
    for line in PARAS.open(encoding='utf-8-sig'):
        obj = json.loads(line)
        if obj['paragraph_id'] in anchors | set(wanted):
            assert obj['paragraph_id'] not in found
            assert sha(obj['zh_critical'].encode()) == obj['critical_sha256']
            found[obj['paragraph_id']] = obj
    assert anchors | set(wanted) == set(found)
    critical_lines = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8-sig').splitlines()
    source = []
    for i, anchor in enumerate(wanted):
        obj = found[anchor]
        n = 74372 + i
        assert obj['ordinal'] == i+1 and obj['source_line'] == n-1
        assert critical_lines[n-1] == obj['zh_critical']
        source.append({'paragraph_id': anchor, 'source_unit_id': obj['source_unit_id'],
                       'ordinal': obj['ordinal'], 'paragraphs_source_line': obj['source_line'],
                       'generated_critical_line': n, 'zh_critical': obj['zh_critical'],
                       'critical_sha256': obj['critical_sha256']})
    assert source == [json.loads(s) for s in (P / 'source-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    assert source[2] == change['direct_source_anchor']
    snap = read_json(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snap['chinese_projection_sha256'] == ph['fixed_versions']['chinese_projection_sha256']
    command = [sys.executable, '-B', str(P / 'verify_local.py'), '--check-only']
    proc = subprocess.run(command, cwd=P, capture_output=True, encoding='utf-8', check=True)
    assert not proc.stderr
    producer_check = json.loads(proc.stdout)
    assert producer_check['result'] == 'pass'
    manifest = {'task_id': TASK, 'role': 'counter-reviewer', 'stage': 'M3',
                'identity_evidence': identities[0], 'related_identity_events': identities[1:],
                'direct_producer_task_id': P_TASK, 'direct_producer_handoff_sha256': P_LOCK,
                'fixed_versions': ph['fixed_versions'], 'inputs': records,
                'reading_scope': {
                    'direct_P': 'complete producer/exact-delta/40-row-use-coverage/source-context/source-evidence/handoff; locks, verify_local.py and mechanical-qa also inspected',
                    'old_P': 'complete producer.md, all d01-d17 old/new, complete 40-row use-coverage.tsv',
                    'old_C': 'complete counter-review.md and inherited-context.md; ten SU-001195 use-opinions rows only',
                    'A': 'complete local-second adjudication.md',
                    'Chinese_source': '8 unique continuous paragraphs SU-001195-P0001 through P0008, directly read in root B571 and independently extracted from locked paragraph table',
                    'mechanical_not_reading': '40 table anchors exist; hashes of additional inherited P files verified without claiming their full literary content was reread',
                    'inherited': 'all prior broad readings, remaining 39 uses, d01-d17 judgments and external visits retain original identities, versions, dates and limits'},
                'projection': 'D82B/F0CA binding verified, no full projection recomputation',
                'host_files': 'prompt.txt locked as dispatch input; mutable logs locked only at their first thread.started record; no host file modified'}
    qa = {'result': 'pass', 'scope': 'locks, exact delta and anchor/range checks only; not literary judgment or M3 acceptance',
          'verified_whole_input_files': len(records), 'direct_P_artifacts': len(ph['artifacts']),
          'direct_P_inherited_input_files': len(pl['inputs']), 'identity_events_verified': 4,
          'table_rows': 40, 'changed_cells': diff, 'other_rows_byte_unchanged': 39,
          'header_and_target_other_fields_unchanged': True,
          'old_17_delta_record': record(OLD_P / 'exact-delta.json'),
          'old_17_delta_ids_preserved': [d['local_change'] for d in old_delta['changes']],
          'protected_title_rows_unchanged': protected, 'table_anchor_existence_only_count': 40,
          'literarily_read_source_paragraphs': wanted, 'generated_critical_lines': [74372,74379],
          'P3_paragraphs_source_line': 74373, 'P3_generated_critical_line': 74374,
          'projection': manifest['projection'], 'external_visits': 0,
          'producer_check_command': 'python -B '+(P/'verify_local.py').as_posix()+' --check-only',
          'producer_check_exit_code': proc.returncode, 'producer_check_result': producer_check}
    return manifest, source, qa


def source_files(source):
    jsonl = ''.join(json.dumps(s, ensure_ascii=False)+'\n' for s in source)
    md = '# 本 C 独立回读的八段连续中文\n\n'
    md += '从锁定 paragraphs.jsonl 独立提取，并逐字核根 B571 生成正文。仅1195P1—8计本次中文实读，重复显示不重复计数。\n\n'
    for s in source:
        md += (f"{s['paragraph_id']} · 段表 source_line {s['paragraphs_source_line']} · 生成正文实际行 {s['generated_critical_line']}\n\n"
               f"段SHA256：`{s['critical_sha256']}`\n\n{s['zh_critical']}\n\n")
    return jsonl, md


def check():
    manifest, source, qa = audit()
    assert read_json(JOB/'input-locks.json') == manifest
    assert read_json(JOB/'mechanical-qa.json') == qa
    jsonl, md = source_files(source)
    assert (JOB/'source-evidence.jsonl').read_bytes() == jsonl.encode()
    assert (JOB/'source-context.md').read_bytes() == md.encode()
    for name in ARTIFACTS:
        assert (JOB/name).is_file() and (JOB/name).stat().st_size
    if (JOB/'handoff-locks.json').exists():
        h = read_json(JOB/'handoff-locks.json')
        assert h['task_id'] == TASK and h['accepted'] is False
        assert h['artifacts'] == [record(JOB/name, True) for name in ARTIFACTS]
        assert h['input_manifest'] == record(JOB/'input-locks.json', True)
    return manifest, qa


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare', action='store_true')
    mode.add_argument('--check-only', action='store_true')
    mode.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    if args.prepare:
        manifest, source, qa = audit()
        write_json('input-locks.json', manifest)
        jsonl, md = source_files(source)
        write('source-evidence.jsonl', jsonl)
        write('source-context.md', md)
        write_json('mechanical-qa.json', qa)
        print(json.dumps({'prepared': True, 'inputs': len(manifest['inputs']), 'QA': qa['result'],
                          'changed_cells': qa['changed_cells'], 'source_paragraphs': len(source)}, ensure_ascii=False))
    elif args.check_only:
        _, qa = check()
        print(json.dumps(qa, ensure_ascii=False, indent=2))
    else:
        assert not (JOB/'handoff-locks.json').exists(), 'Already frozen'
        manifest, qa = check()
        write_json('handoff-locks.json', {
            'task_id': TASK, 'role': 'counter-reviewer', 'stage': 'M3', 'status': 'completed',
            'recommendation': 'recommend-adopt-locked-one-cell-revision', 'accepted': False,
            'lifecycle': 'frozen-for-distinct-eligible-adjudicator',
            'frozen_at': datetime.now().astimezone().isoformat(timespec='seconds'),
            'identity_evidence': manifest['identity_evidence'],
            'direct_producer_task_id': P_TASK, 'direct_producer_handoff': record(P/'handoff-locks.json'),
            'direct_adjudication_input': record(A), 'fixed_versions': manifest['fixed_versions'],
            'scope': qa['changed_cells'][0],
            'input_manifest': record(JOB/'input-locks.json', True),
            'reading_scope': manifest['reading_scope'],
            'artifacts': [record(JOB/name, True) for name in ARTIFACTS],
            'consumption_order': ['counter-review.md','source-context.md','input-locks.json','mechanical-qa.json','handoff.md'],
            'limits': ['Only the locked single English cell receives a new C recommendation.',
                       'Other 39 uses and d01-d17 inherit the prior chain, no fresh package acceptance.',
                       'No lifetime office conclusion about the nine men.',
                       'Eight source paragraphs read; forty anchor checks are not forty source-window readings.',
                       'No new external claim or visit; F0CA binding only, no full projection recomputation.',
                       'No A signature, accepted status, formal table/receipt/source/host/upstream write.',
                       'No helpers, M4/TP5, pilot/full translation, publishing or push. Freeze ends work.'],
            'manifest_rule': 'No self-hash or future-byte signature; outer hash emitted after final write.'})
        print(json.dumps({'task_id': TASK, 'recommendation': 'recommend-adopt', 'accepted': False,
                          'handoff_sha256': sha((JOB/'handoff-locks.json').read_bytes()),
                          'counter_review_sha256': sha((JOB/'counter-review.md').read_bytes()),
                          'artifacts': len(ARTIFACTS), 'qa': qa['result']}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
