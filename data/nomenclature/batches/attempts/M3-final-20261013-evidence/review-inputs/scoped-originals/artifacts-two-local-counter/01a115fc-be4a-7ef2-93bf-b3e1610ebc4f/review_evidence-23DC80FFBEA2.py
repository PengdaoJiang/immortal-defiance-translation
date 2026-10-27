"""Bounded C evidence and QA; writes only this job before handoff freeze.

This does not run an upstream writer, assemble a project payload, or issue receipts.
The literary judgments are authored in review.md, not inferred by these checks.
"""
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
BX = 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-01/'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03/'
BR = 'build/cli-construction/m3-three-local-and-artifacts-counters-20261007-br/job-04/'
W = 'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03/'
TASK = '01a115fc-be4a-7ef2-93bf-b3e1610ebc4f'
P_TASK = '01a115ea-4433-7bd2-bcae-6aa360ae4624'
TOP = {
    BX: '3F0060E0DB261495E82E0592918C529552DC8C27121105529BD46CC4DEA2CA56',
    AY: '27D8E4BC6373151667F887FEF7E374591346F46E5B741AD9905682FA975F9950',
    BR: 'E98D895B0F970ABA04F647CDC78AD6AF30BF840E2D18F674A56FBA752D76A626',
}
PROJECTION = 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))


def lock(path):
    b = (ROOT / path).read_bytes()
    return {'path': path, 'sha256': sha(b), 'bytes': len(b)}


def records(value):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            yield value
        for v in value.values():
            yield from records(v)
    elif isinstance(value, list):
        for v in value:
            yield from records(v)


def write_local(name, text):
    p = (JOB / name).resolve()
    assert p.parent == JOB.resolve()
    assert name not in {'prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md'}
    assert not (JOB / 'handoff-locks.json').exists()
    with p.open('x', encoding='utf-8', newline='\n') as f:
        f.write(text)


def write_json(name, data):
    write_local(name, json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def main():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen; no further writing'
    identity = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8-sig').readline())
    assert identity == {'type': 'thread.started', 'thread_id': TASK}
    upstream_tasks = [P_TASK, '01a1154b-0640-72b3-b212-bcfdd2a063ce',
                      '01a115c1-c299-7bc0-b1a0-d63764bdba0c',
                      '01a1146c-1b29-79a3-9173-53f6d0323b1d',
                      '01a0b8cd-4168-7bb2-a7fd-afa33b150d85']
    assert TASK not in upstream_tasks and len(set(upstream_tasks)) == 5
    checked = {}
    handoff_checks = []
    for prefix, expected in TOP.items():
        top_lock = lock(prefix + 'handoff-locks.json')
        assert top_lock['sha256'] == expected
        doc = read_json(top_lock['path'])
        event = json.loads((ROOT / prefix / 'stdout.jsonl').open(encoding='utf-8-sig').readline())
        assert event['type'] == 'thread.started' and event['thread_id'] == doc['task_id']
        refs = list(records(doc))
        for rec in refs:
            got = lock(rec['path'])
            assert got['sha256'] == rec['sha256'], rec['path']
            if 'bytes' in rec:
                assert got['bytes'] == rec['bytes']
            if got['path'] in checked:
                assert checked[got['path']] == got
            checked[got['path']] = got
        handoff_checks.append({'handoff': top_lock, 'references': len(refs),
                               'unique_paths': len({x['path'] for x in refs}),
                               'all_match': True, 'observed_identity_event': event})
    assert [(x['references'], x['unique_paths']) for x in handoff_checks] == [(18, 15), (84, 82), (106, 103)]
    pin = read_json(BX + 'input-locks.json')
    p_input_checks = []
    for rec in records(pin):
        got = lock(rec['path'])
        assert got['sha256'] == rec['sha256'] and got['bytes'] == rec['bytes']
        p_input_checks.append(got)
    assert len(p_input_checks) == 19

    delta = read_json(BX + 'local-delta.json')
    assert delta['producer_task_id'] == P_TASK
    assert delta['scope'] == ['NOM-001107', 'NOM-002309']
    ops = delta['operations']
    assert [o['operation_id'] for o in ops] == ['R1-backlink', 'R1-final-row', 'R2-final-row']
    before = {o['source_path']: (ROOT / o['source_path']).read_bytes() for o in ops}
    after = before.copy()
    op_checks = []
    for op in ops:
        raw = before[op['source_path']]
        old, new = op['old'].encode('utf-8'), op['new'].encode('utf-8')
        assert sha(raw) == op['source_sha256']
        assert old in raw.splitlines()[op['source_line'] - 1]
        assert raw.count(old) == 1 and raw.count(new) == 0
        assert sha(old) == op['old_utf8_sha256'] and sha(new) == op['new_utf8_sha256']
        after[op['source_path']] = after[op['source_path']].replace(old, new, 1)
        op_checks.append({'operation_id': op['operation_id'], 'old_count': 1,
                          'old_new_hashes_match': True, 'source_line': op['source_line']})
    changed = {}
    for path in before:
        a, b = before[path].splitlines(keepends=True), after[path].splitlines(keepends=True)
        assert len(a) == len(b)
        changed[path] = [i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y]
    assert changed == {W + 'artifact-naming.md': [374, 397], AY + 'artifact-naming.md': [184]}
    reversed_after = after.copy()
    for op in reversed(ops):
        path = op['source_path']
        reversed_after[path] = reversed_after[path].replace(op['new'].encode('utf-8'), op['old'].encode('utf-8'), 1)
    assert reversed_after == before
    assert b'Thunder-Slaying Mirror' not in after[W + 'artifact-naming.md']
    for gone in ['朱雀圣甲', '圣甲名的尊崇由神兽名/传承上下文承，不另堆Holy', '圣字未逐词另译属本P明确文学取舍，C须核']:
        assert gone.encode('utf-8') not in after[AY + 'artifact-naming.md']

    source_rows = [json.loads(s) for s in (ROOT / BX / 'source-rereads.jsonl').read_text(encoding='utf-8').splitlines()]
    pmap = {r['anchor']: r for r in source_rows}
    assert len(pmap) == len(source_rows) == 186
    p_reading = read_json(BX + 'reading-scope.json')
    windows = p_reading['source_windows_actually_read']
    p_window_anchors = set()
    for w in windows:
        unit, first = w['first_anchor'].split('-P')
        last = int(w['last_anchor'].split('-P')[1])
        assert last - int(first) + 1 == w['paragraph_count']
        p_window_anchors.update(f'{unit}-P{n:04d}' for n in range(int(first), last + 1))
    assert p_window_anchors == set(pmap)
    additional_windows = [
        {'first_anchor': 'SU-000865-P0025', 'last_anchor': 'SU-000865-P0037', 'paragraph_count': 13,
         'purpose': 'Red armor of a different wearer supplies no transfer or same-object evidence.'},
        {'first_anchor': 'SU-001417-P0025', 'last_anchor': 'SU-001417-P0038', 'paragraph_count': 14,
         'purpose': 'Preserve apparent armor and the separate wearer with a seven-colored Vermilion Bird; no invented transfer.'},
    ]
    extra_ids = {f'SU-000865-P{n:04d}' for n in range(25, 38)} | {f'SU-001417-P{n:04d}' for n in range(25, 39)}
    all_ids = set(pmap) | extra_ids
    assert len(extra_ids) == 27 and len(all_ids) == 213
    armor = read_json(AY + 'armor-focused-all.json')
    nav = {}
    for x in armor:
        t, anchor = x['text'], x['anchor']
        a = '铠甲' in t and any(s in t for s in ['历代', '朱雀圣皇', '老圣皇', '青龙圣皇', '一模一样'])
        b = 'SU-001060' <= anchor < 'SU-001079' and '铠' in t and anchor not in pmap
        c = '铠' in t and ('朱雀' in t or '赤红' in t) and not ('SU-001060' <= anchor < 'SU-001200')
        if a or b or c:
            nav[anchor] = x
    assert len(nav) == 19 and len(set(nav) - all_ids) == 16
    nav_p = read_json(BX + 'surface-navigation.json')
    actual_hits, extra_rows, matched, nav_matched = [], [], set(), set()
    for line in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        r = json.loads(line)
        anchor, t = r['paragraph_id'], r['zh_critical']
        if anchor in all_ids:
            assert sha(t.encode('utf-8')) == r['critical_sha256']
            matched.add(anchor)
            if anchor in pmap:
                assert t == pmap[anchor]['text'] and r['critical_sha256'] == pmap[anchor]['critical_sha256']
            else:
                extra_rows.append({'anchor': anchor, 'text': t, 'critical_sha256': r['critical_sha256'],
                                   'reader_task_id': TASK, 'source': 'build/manifests/paragraphs.jsonl, zh_critical'})
        if anchor in nav:
            assert t == nav[anchor]['text']
            nav_matched.add(anchor)
        found = [form for form in nav_p['forms'] if form in t]
        if found:
            actual_hits.append({'anchor': anchor, 'forms': found, 'text': t, 'critical_sha256': r['critical_sha256']})
    assert matched == all_ids and nav_matched == set(nav)
    assert actual_hits == nav_p['hits'] and len(actual_hits) == 15
    assert {x['anchor'] for x in actual_hits} <= set(pmap)
    assert nav_p['no_hit_surface'] == ['朱雀圣甲']
    local = read_json(BX + 'local-input-extract.json')
    canonical = read_json(W + 'artifact-inputs.json')
    for key in ['items', 'forms', 'selected_claims']:
        selected = [x for x in canonical[key] if x.get('item_id') in delta['scope']]
        assert selected == local[key]
    assert {x['item_id']: x['zh_form'] for x in local['items']} == {'NOM-001107': '雷杀镜', 'NOM-002309': '朱雀铠甲'}
    assert {x['form_id']: x['zh_form'] for x in local['forms']} == {'FORM-000402': '朱雀之甲', 'FORM-000407': '朱雀铠', 'FORM-000502': '朱雀火铠'}
    snapshot = read_json('data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['chinese_projection_sha256'] == pin['chinese_projection_sha256'] == PROJECTION

    input_paths = list(TOP.keys())
    input_paths = [x + 'handoff-locks.json' for x in input_paths]
    input_paths += [BX + x for x in ['revision.md', 'local-delta.json', 'handoff.md', 'input-locks.json',
                    'local-input-extract.json', 'source-rereads.jsonl', 'reading-scope.json', 'surface-navigation.json',
                    'validate_freeze.py', 'prepare_evidence.py']]
    input_paths += [W + 'artifact-naming.md', W + 'artifact-inputs.json', AY + 'artifact-naming.md',
                    AY + 'armor-focused-all.json', BR + 'review.md', BR + 'forms-review.md',
                    BR + 'literary-tradeoffs.md', BR + 'n2-review.md', 'AGENTS.md', 'data/governance/schema.md',
                    'docs/editorial/codex-governance.md', 'build/zh-critical.txt', 'build/manifests/paragraphs.jsonl',
                    'data/editorial/m2-chinese-nomenclature-snapshot.json',
                    'data/nomenclature/batches/attempts/M3-artifacts-20261007-local-issues/adjudication.md']
    input_locks = [lock(x) for x in input_paths]
    write_json('input-locks.json', {
        'task_id': TASK, 'role': 'counter-reviewer', 'stage': 'M3', 'context_policy': 'isolated-context',
        'observed_identity_event': identity, 'producer_task_id': P_TASK,
        'reviewed_producer_handoff': lock(BX + 'handoff-locks.json'),
        'reviewed_readable_producer': lock(BX + 'revision.md'),
        'reviewed_exact_delta': lock(BX + 'local-delta.json'), 'inputs': input_locks,
        'chinese_projection_sha256': PROJECTION,
        'limits': 'Read scope is separate; hashing a dependency is not literary reading. No future subject binding.'})
    write_local('additional-source-rereads.jsonl', ''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in extra_rows))
    write_json('navigation-contact.json', {
        'source': lock(AY + 'armor-focused-all.json'), 'displayed_unique_paragraphs': 19,
        'outside_continuous_windows': 16, 'records': [nav[x] for x in sorted(nav)],
        'limits': 'Isolated navigation contact only; no continuous or complete-use reading inferred.'})
    write_json('reading-scope.json', {
        'task_id': TASK, 'role': 'counter-reviewer',
        'direct_producer_reading_ownership': {'task_id': P_TASK, 'source_record': lock(BX + 'reading-scope.json'),
                                             'continuous_paragraphs': 186, 'ownership_preserved': True},
        'c_actual_reading_of_same_locked_text': {'reader_task_id': TASK, 'text_source': lock(BX + 'source-rereads.jsonl'),
                                                'windows': windows, 'unique_paragraphs': 186,
                                                'all_text_verified_against_current_manifest': True},
        'c_additional_continuous_windows': additional_windows,
        'c_continuous_windows_total': 15, 'c_unique_continuous_paragraphs_total': 213,
        'incidental_navigation': {'displayed_unique_paragraphs': 19, 'outside_continuous_windows': 16,
                                  'record': 'navigation-contact.json'},
        'full_documents_read': ['AGENTS.md', 'data/governance/schema.md', 'docs/editorial/codex-governance.md',
                               'data/nomenclature/batches/attempts/M3-artifacts-20261007-local-issues/adjudication.md'] +
                              [BX + x for x in ['revision.md', 'local-delta.json', 'reading-scope.json',
                              'source-rereads.jsonl', 'handoff.md', 'handoff-locks.json', 'input-locks.json', 'local-input-extract.json']],
        'selected_upstream_passages_read': [
            {'path': W + 'artifact-naming.md', 'line_ranges': [[358,380],[390,398]]},
            {'path': AY + 'artifact-naming.md', 'line_ranges': [[100,106],[144,173],[180,185],[193,195],[203,205],[289,290],[328,328]]},
            {'path': BR + 'review.md', 'line_ranges': [[1,9],[33,37],[68,72],[108,122]],
             'additional_contact': 'rg issue/headings navigation; not the complete 316-item C main text'},
            {'path': BR + 'forms-review.md', 'line_ranges': [[68,69],[84,84]]},
            {'path': BR + 'n2-review.md', 'line_ranges': [[1,7],[19,19],[31,31]]},
            {'path': BR + 'literary-tradeoffs.md', 'line_ranges': [[1,4],[12,12],[19,19],[30,30]]}],
        'handoff_access': 'AY and BR identity, version order, consumption and limits read; reference graphs mechanically checked. No 316-item reread.',
        'code_read': [BX + 'validate_freeze.py', BX + 'prepare_evidence.py'],
        'new_external_access': [
            {'source_id': 'ART-EN-MIRROR', 'url': 'https://www.metmuseum.org/art/collection/search/61415',
             'access_date': '2026-10-07', 'scope': 'title and Object Information lines 35-44; no image examination'},
            {'source_id': 'ART-AY-EN-ZHUQUE', 'url': 'https://www.metmuseum.org/art/collection/search/63905',
             'access_date': '2026-10-07', 'scope': 'title and Object Information lines 32-43; no image examination'}],
        'inherited_external_no_new_access': ['ZHOR-011325 / SRC-M2-L499A-010, 2026-10-04', 'ZHOR-011326 / SRC-M2-L499A-011, 2026-10-04'],
        'inherited_literary_limits': [
            'W first ten batches and AY final effective outputs retain original producer responsibility.',
            'BR complete C and its 320 paragraph reread remain attributable to 01a115c1-c299-7bc0-b1a0-d63764bdba0c.',
            'Other mirrors at 1318, 1814, 1867-1869 not reread; no new identity claim.',
            'No complete lineage biography, whole book, 316-object or exclusion-pool reread.',
            'U1 root selection and project installation outside this C.'],
        'dispatch': 'Host supplied current entry used; historical continuation page not reread.'})
    reasons = {
        'R1-backlink': 'Aligns the effective earlier backlink with the new full name without changing other items in the paragraph.',
        'R1-final-row': 'Deadly modifies thunder, preserving killing force without a thunder-as-victim reading; voice, naming forms, bounded copying and destruction remain supported.',
        'R2-final-row': 'Restores attested label and removes invented omission claims; faceplate dispersal and local recognition preserve the source action and disclosure.'}
    write_json('delta-review.json', {
        'task_id': TASK, 'role': 'counter-reviewer', 'stage': 'M3', 'status': 'completed',
        'producer_task_id': P_TASK, 'reviewed_delta': lock(BX + 'local-delta.json'),
        'reviewed_reasoning': lock(BX + 'revision.md'), 'scope': delta['scope'],
        'operations': [{k: op[k] for k in ['operation_id','item_id','source_path','source_line','source_sha256',
                                         'old_utf8_sha256','new_utf8_sha256']} |
                       {'recommendation': 'retain-as-submitted', 'reason': reasons[op['operation_id']],
                        'required_revision': None, 'conditions': 'Consume with BX revision.md and this C review.md; A disposition still required.'} for op in ops],
        'required_revisions': [], 'adjudication_performed': False, 'formal_acceptance': False,
        'future_subject_binding': False, 'outside_scope': ['U1 元神 root', '316-object package acceptance', 'M3 acceptance']})
    write_json('qa-report.json', {
        'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'task_id': TASK,
        'status': 'passed-finite-mechanical-checks-not-literary-acceptance',
        'identity_observed': identity, 'distinct_from_relevant_upstream_tasks': True,
        'handoff_reference_checks': handoff_checks, 'producer_input_manifest_references_checked': len(p_input_checks),
        'operations': op_checks, 'changed_lines_in_memory_only': changed, 'reversible_overlay': True,
        'all_other_upstream_bytes_preserved': True, 'source_paragraphs_verified': 213,
        'producer_evidence_paragraphs_verified': 186, 'additional_paragraphs_verified': 27,
        'isolated_navigation_paragraphs_matched': 19, 'exact_surface_hit_paragraphs': 15,
        'all_exact_surface_hits_inside_producer_windows': True,
        'item_ids': ['NOM-001107','NOM-002309'], 'form_ids': ['FORM-000402','FORM-000407','FORM-000502'],
        'local_input_extract_matches_locked_canonical_input': True,
        'projection_check': {'value': PROJECTION, 'snapshot_and_handoff_value_checked': True, 'project_wide_recomputation': False},
        'upstream_read_only_validator_already_run': {
            'command': 'python -B ' + BX + 'validate_freeze.py',
            'observed_result': {'frozen_outputs_verified': 13, 'input_and_scope_qa': 'passed-finite-mechanical-checks-not-literary-acceptance',
                                'handoff_sha256': TOP[BX]},
            'freeze_option_used': False, 'upstream_writer_run': False},
        'formal_pipeline_run': False, 'source_or_formal_table_write': False,
        'receipt_write': False, 'subject_write': False, 'automated_literary_acceptance': False,
        'limitations': 'Hashes, source fidelity and difference scope only; literary reasoning is in review.md. Handoff counts are not reading claims.'})
    print(json.dumps({'status': 'local-evidence-written-before-freeze', 'task_id': TASK,
                      'continuous_paragraphs': 213, 'operations': 3, 'required_revisions': 0,
                      'outside_job_writes': False}, ensure_ascii=False))


if __name__ == '__main__':
    main()
