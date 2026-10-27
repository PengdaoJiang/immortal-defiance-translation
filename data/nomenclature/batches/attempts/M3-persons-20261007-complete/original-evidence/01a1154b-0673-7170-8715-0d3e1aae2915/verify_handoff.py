"""Local handoff checks only. No registry assembly, literary verdict or installation.

Without a lock, no arguments runs a read-only preflight. --freeze writes the two
local QA/lock artifacts once; with a lock, no arguments verifies frozen bytes.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
EXPECTED_JOB = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06'
OLD = ROOT / 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01'
TASK = '01a1154b-0673-7170-8715-0d3e1aae2915'
OLD_TASK = '01a1148f-9ada-70f2-a555-f2ba34d7971e'
LOCK = JOB / 'handoff-locks.json'
REPORT = JOB / 'verification.json'
EXTRA1 = '天运,灰衣,凌天,凌天侯,云雀,大头,蝶儿,水道,清风,烈空子,塔基,天运色,托森,虎跑,蓝梦,蓝芒道尊,蓝某,姗梦,珊梦,矾姗梦,玄尊,小狼,上玄道,艺婷,鲁某,乾某,前锋,请霖'
EXTRA2 = '塔珈,灵动,妙音,七彩,木灵'


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def record(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(path)}


def thread_started(path):
    with path.open('rb') as stream:
        for line in stream:
            try:
                value = json.loads(line)
            except (ValueError, UnicodeDecodeError):
                continue
            if value.get('type') == 'thread.started':
                return {'record': value, 'line_sha256': hashlib.sha256(line).hexdigest().upper()}
    raise AssertionError('thread.started not found')


def check_locked_files(rows):
    for row in rows:
        assert digest(ROOT / row['path']) == row['sha256'], row['path']


def recall_count(*args):
    result = subprocess.run([sys.executable, str(JOB / 'read_resume.py'), *args],
                            capture_output=True, text=True, encoding='utf-8', check=True)
    match = re.fullmatch(r'RECALL (\d+) WINDOW 0 0\s*', result.stdout)
    assert match, result.stdout[:200]
    return int(match[1])


def preflight():
    assert JOB == EXPECTED_JOB.resolve()
    selected = read_json(OLD / 'input-selection.json')
    check_locked_files(selected['input_locks'])
    identity = thread_started(JOB / 'stdout.jsonl')
    old_identity = thread_started(OLD / 'stdout.jsonl')
    assert identity['record']['thread_id'] == TASK
    assert old_identity['record']['thread_id'] == OLD_TASK
    old_text = (OLD / 'decisions.md').read_text(encoding='utf-8-sig')
    new_text = (JOB / 'decisions.md').read_text(encoding='utf-8-sig')
    old_items = re.findall(r'^\| (NOM-\d{6}) ', old_text, re.M)
    new_items = re.findall(r'^\| (NOM-\d{6}) ', new_text, re.M)
    expected = {i['item_id'] for i in selected['items']}
    assert len(old_items) == 151 and len(new_items) == 48
    assert len(old_items + new_items) == len(set(old_items + new_items)) == 199
    assert set(old_items + new_items) == expected
    forms = re.findall(r'^\| (FORM-\d{6}) ', new_text, re.M)
    assert len(forms) == len(set(forms)) == 25
    assert set(forms) == {f['form_id'] for f in selected['forms']}
    kinds = dict(collections.Counter(i['kind'] for i in selected['items']))
    assert kinds == {'person-name': 140, 'alias': 11, 'nickname': 15, 'epithet': 33}
    snapshot = read_json(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['chinese_projection_sha256'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    anchors = {}
    for filename in ['paragraphs.jsonl', 'paratext.jsonl']:
        with (ROOT / 'build/manifests' / filename).open(encoding='utf-8') as stream:
            for line in stream:
                p = json.loads(line)
                anchors[p['paragraph_id']] = p['zh_critical']
    with (ROOT / 'build/manifests/source-units.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            unit = json.loads(line)
            anchors[unit['source_unit_id'] + '#heading'] = unit['heading_critical']
    for row in selected['items'] + selected['forms']:
        assert row['context_anchor'] in anchors, row
        assert row['zh_form'] in anchors[row['context_anchor']], row
    explicit = set(re.findall(r'(?:SU|PT)-\d{6}(?:-P\d{4}|#heading)', new_text))
    assert explicit <= anchors.keys(), sorted(explicit - anchors.keys())
    all_surfaces = {r['zh_form'] for r in selected['items'] + selected['forms']}
    canonical_recall = sum(any(s in p for s in all_surfaces) for p in anchors.values())
    assert canonical_recall == 17055, canonical_recall
    counts = {
        'high_residual_locator': recall_count('high', '0', '0'),
        'extra1_locator': recall_count('extra', '0', '0', '--extra', EXTRA1),
        'extra2_locator': recall_count('extra', '0', '0', '--extra', EXTRA2, '--exclude-extra', EXTRA1),
    }
    assert counts == {'high_residual_locator': 12393, 'extra1_locator': 1038, 'extra2_locator': 1345}, counts
    inputs = list(selected['input_locks'])
    extras = [ROOT / 'data/cli-construction/m3-remaining-persons-complete-producer-20261007.txt',
              ROOT / 'build/manifests/paratext.jsonl', ROOT / 'build/manifests/source-units.jsonl',
              ROOT / 'build/cli-construction/m3-reviewed-representation-20261007-n/job-03/source-notes.md',
              JOB / 'prompt.txt']
    extras += [OLD / name for name in ['input-selection.json', 'producer.md', 'decisions.md',
                                      'sources.md', 'reading.py', 'stdout.jsonl']]
    inputs += [record(p) for p in extras]
    report = {
        'task_id': TASK, 'inherited_producer_task_id': OLD_TASK,
        'purpose': 'mechanical local handoff verification only; no literary acceptance',
        'original_input_locks_matching': len(selected['input_locks']),
        'inherited_item_rows': 151, 'new_item_rows': 48, 'combined_distinct_items': 199,
        'kind_counts': kinds, 'registered_forms_with_english': 25,
        'input_item_and_form_anchors_exist_and_contain_surface': 224,
        'explicit_standard_anchors_in_new_decisions_exist': len(explicit),
        'canonical_and_registered_surface_paragraph_recall': canonical_recall,
        'reproduced_locator_counts': counts,
        'reading_attribution': 'producer.md is the human-readable Codex reading record; counts do not certify reading',
        'accepted': False,
    }
    return report, inputs, identity, old_identity


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    if LOCK.exists():
        assert not args.freeze, 'Existing frozen lock: refuse rewrite'
        lock = read_json(LOCK)
        check_locked_files(lock['inputs'] + lock['outputs'])
        assert thread_started(JOB / 'stdout.jsonl') == lock['identity']
        print(json.dumps({'frozen_bytes_verified': True, 'task_id': TASK,
                          'handoff_locks_sha256': digest(LOCK)}, ensure_ascii=False))
        return
    report, inputs, identity, old_identity = preflight()
    if args.freeze:
        assert not REPORT.exists(), 'Refuse overwriting existing verification artifact'
        REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        outputs = [record(JOB / name) for name in ['producer.md', 'decisions.md', 'sources.md',
                    'handoff.md', 'read_resume.py', 'verify_handoff.py', 'verification.json']]
        lock = {'task_id': TASK, 'inherited_producer_task_id': OLD_TASK,
                'status': 'complete producer proposal frozen for independent counter-review; not accepted',
                'identity': identity, 'inherited_identity': old_identity,
                'inputs': inputs, 'outputs': outputs,
                'consumption': 'handoff.md and decisions.md; inherited 151 plus new 48 with explicit overrides',
                'self_hash': 'not embedded; printed on successful creation to avoid circular hash'}
        LOCK.write_text(json.dumps(lock, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        check_locked_files(lock['inputs'] + lock['outputs'])
        assert read_json(LOCK) == lock
        print(json.dumps({'frozen': True, 'task_id': TASK, 'items': 199, 'forms': 25,
                          'handoff_sha256': digest(JOB / 'handoff.md'),
                          'handoff_locks_sha256': digest(LOCK)}, ensure_ascii=False))
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
