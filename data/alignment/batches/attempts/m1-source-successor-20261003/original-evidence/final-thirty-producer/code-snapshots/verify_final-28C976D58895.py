"""Verify the actual final bytes, relevant negative cases and inherited guard tests.

Only this job's fresh check outputs and temporary test fixtures are writable.
Run after compose_final.py; never run after final freezing.
"""
import copy
import json
import os
import subprocess
import sys
from collections import Counter
from unittest import mock
import compose_final as c

h, JOB, ROOT, PRIOR = c.h, c.JOB, c.ROOT, c.PRIOR
OUT = JOB / 'package'
ISO = OUT / 'isolated'


def main():
    assert not (JOB / 'frozen-files.json').exists()
    p = h.import_pipeline(ISO)
    config, _, lines, _, corpus, critical = p._current_corpus_for_assembly()
    scopes = p.chinese_alignment_scopes(corpus)
    evidence = p.chinese_alignment_scope_evidence(corpus)
    batches = p.chinese_alignment_batches(corpus)
    index = h.load(OUT / 'batch-index.json')
    rows = {r['scope_id']: r for r in h.load(OUT / 'scope-payload-projection.json')}
    _, receipts = h.table(OUT / 'candidate-producer-receipts.unbound.tsv')
    oldindex = h.load(PRIOR / 'package/batch-index.json')
    assert len(index) == len(receipts) == len(batches) == 182
    assert h.sha((ISO / 'scripts/novel_pipeline.py').read_bytes()) == c.PIPELINE_SHA
    assert h.sha((OUT / 'build/zh-critical.txt').read_bytes()) == critical
    _, formal = h.table(ROOT / 'data/alignment/zh-review.tsv')
    formal = {r['scope_id']: p.governed_subject_payload(r, exclude_status=False) for r in formal}
    priorrows = {r['scope_id']: r for r in h.load(PRIOR / 'package/scope-payload-projection.json')}
    changed_scopes, changed_batches, input_changed_batches = [], [], []
    seen = []
    for batch, entry, receipt, priorentry in zip(batches, index, receipts, oldindex, strict=True):
        assert batch['batch_id'] == entry['batch_id'] == receipt['scope_id'] == priorentry['batch_id']
        assert batch['scope_ids'] == entry['scope_ids'] == priorentry['scope_ids']
        mp, pp = OUT / 'delivery' / entry['mapping_path'], OUT / 'delivery' / entry['producer_path']
        m, doc = h.load(mp), h.load(pp)
        assert h.sha(mp.read_bytes()) == entry['mapping_sha256'] == doc['inheritance']['mapping_sha256']
        assert h.sha(pp.read_bytes()) == entry['producer_sha256'] == receipt['output_sha256']
        assert (ISO / entry['producer_path']).read_bytes() == pp.read_bytes()
        assert receipt['task_id'] == '' and receipt['role'] == 'producer' and receipt['status'] == 'completed'
        assert doc['subject_sha256'] == entry['candidate_subject_sha256'] == p.chinese_alignment_batch_subject_sha256(batch['scope_ids'], rows)
        with mock.patch.object(p, 'chinese_alignment_scopes', return_value=scopes), mock.patch.object(p, 'chinese_alignment_scope_evidence', return_value=evidence):
            manifest = p.chinese_alignment_batch_input_manifest(corpus, batch)
        assert manifest == h.load(OUT / 'delivery' / m['manifests']['final-30']['path'])
        assert p.canonical_payload_sha256(manifest) == doc['input_manifest_sha256'] == receipt['input_sha256'] == entry['candidate_manifest_sha256']
        for info in m['manifests'].values():
            assert p.canonical_payload_sha256(h.load(OUT / 'delivery' / info['path'])) == info['canonical_sha256']
        for lock in m['original_output_locks_P_C_A']:
            assert h.lock(ROOT / lock['path'], lock['path']) == lock
        original = m['original_chain_receipts_P_C_A']
        assert len({r['task_id'] for r in original}) == 3
        assert all(a['output_sha256'] == b['input_sha256'] and b['review_of_receipt_id'] == a['receipt_id'] for a, b in zip(original, original[1:]))
        assert [r['scope_id'] for r in doc['scope_records']] == batch['scope_ids']
        for r in doc['scope_records']:
            row = rows[r['scope_id']]
            assert r['scope_subject_sha256'] == p.governed_subject_sha256(row, exclude_status=False)
            assert r['source_critical_sha256'] == row['source_critical_sha256']
            assert r['review_status'] == row['review_status'] and r['notes'] == row['notes']
            assert r['issue_ids'] == list(filter(None, row['issue_ids'].split(';')))
        expected_changed = [sid for sid in batch['scope_ids'] if rows[sid] != formal[sid]]
        assert [r['scope_id'] for r in m['formal_to_final_scope_payload_changes']] == expected_changed
        assert all(r['fields'] for r in m['formal_to_final_scope_payload_changes'])
        assert [r['scope_id'] for r in m['candidate29_to_final_scope_payload_changes']] == [sid for sid in batch['scope_ids'] if rows[sid] != priorrows[sid]]
        changed_scopes.extend(expected_changed)
        if expected_changed:
            changed_batches.append(batch['batch_id'])
        if m['candidate29_to_final_scope_input_differences']:
            input_changed_batches.append(batch['batch_id'])
        seen.extend(batch['scope_ids'])
    assert len(seen) == len(set(seen)) == 2093
    assert seen == [s['scope_id'] for s in scopes]
    assert len(changed_scopes) == 27 and len(changed_batches) == 13
    assert input_changed_batches == ['M1-V08-13']
    print('all final P/manifest/subject/mapping bytes verified', flush=True)
    ih, issues = h.table(ISO / 'data/editorial/issues.tsv')
    lh, links = h.table(ISO / 'data/editorial/issue-scopes.tsv')
    issues = {r['issue_id']: r for r in issues}
    routing = []
    for sid in h.load(OUT / 'source-verification.json')['new_unresolvable_scopes']:
        assert rows[sid]['review_status'] == 'unresolvable'
        for iid in rows[sid]['issue_ids'].split(';'):
            assert issues[iid]['status'] == 'accepted'
            assert any(r['issue_id'] == iid and r['scope_id'] == sid and r['relation'] == 'unresolved-source-condition' for r in links)
        routing.append({'scope_id': sid, 'issue_ids': rows[sid]['issue_ids']})
    assert len(routing) == 7
    assert issues['ISSUE-CONT-20261003-1024-SHENGZU']['proposal'] == c.SHENGZU
    assert issues['ISSUE-CONT-20261003-1029-TIEJIAN']['proposal'] == c.TIEJIAN
    assert not any('仅隔离候选，现行正式表与范围接受状态未改' in r['notes'] for r in links)
    # Related new-patch failures are run through the actual standard validator
    # and apply_patches, in memory. No cloned literary conclusions or fake C/A.
    document = h.load(ISO / 'data/editorial/patches.json')
    negative_patch_cases = []
    load_json = p.load_json
    for name, field, value in [
        ('baseline mismatch', 'baseline_sha256', 'F' * 64),
        ('wrong line', 'source_line', 64747),
        ('wrong expected', 'expected', '在握住这铁键的刹那'),
        ('wrong count', 'expected_occurrences', 2),
        ('unknown issue', 'issue_id', 'ISSUE-UNIT-TEST-NONEXISTENT')]:
        mutated = copy.deepcopy(document)
        if field == 'baseline_sha256':
            mutated[field] = value
        else:
            mutated['patches'][-1][field] = value
        def fake_load(path):
            return mutated if path == ISO / 'data/editorial/patches.json' else load_json(path)
        try:
            with mock.patch.object(p, 'load_json', side_effect=fake_load):
                p.apply_patches(lines, config)
        except p.PipelineError as error:
            negative_patch_cases.append({'case': name, 'rejected': str(error)})
        else:
            raise AssertionError('new patch negative accepted: ' + name)
    # The true old registry must fail before any ledger write under this guard.
    ledger = ISO / 'data/alignment/zh-review.tsv'
    beforeledger = ledger.read_bytes()
    try:
        with mock.patch.object(p, 'chinese_alignment_scopes', return_value=scopes), mock.patch.object(p, 'chinese_alignment_scope_evidence', return_value=evidence):
            p.assemble_m1_alignment_ledger(corpus, output_path=ledger)
    except p.PipelineError as error:
        assembler_error = str(error)
        assert 'current M1 manifest' in assembler_error
    else:
        raise AssertionError('old ledger unexpectedly assembled')
    assert ledger.read_bytes() == beforeledger
    transition = h.load(OUT / 'registry-transition-P-only.json')
    raw = (OUT / 'registry-with-P.unbound.tsv').read_bytes()
    assert h.restore_p_candidate(raw, transition) == (OUT / 'prestate/registry.tsv').read_bytes()
    reversal_cases = []
    def reject(name, changed):
        data = b''.join(changed)
        t = copy.deepcopy(transition)
        t['after_sha256'] = h.sha(data)
        try:
            h.restore_p_candidate(data, t)
        except AssertionError:
            reversal_cases.append(name)
        else:
            raise AssertionError('registry negative accepted: ' + name)
    rawlines = raw.splitlines(keepends=True)
    swapped = list(rawlines)
    swapped[-1], swapped[-2] = swapped[-2], swapped[-1]
    reject('tail reorder', swapped)
    for column in range(13):
        for label, pos in [('append', -1), ('lifecycle', transition['lifecycle_changes'][0]['line_index'])]:
            changed = list(rawlines)
            oldline = changed[pos].decode('utf-8')
            ending = oldline[len(oldline.rstrip('\r\n')):]
            fields = oldline.rstrip('\r\n').split('\t')
            fields[column] += 'X'
            changed[pos] = ('\t'.join(fields) + ending).encode('utf-8')
            reject(f'{label} column {column}', changed)
    changed = list(rawlines)
    changed.insert(1738, changed[-1])
    reject('extra undeclared append', changed)
    lifeindexes = {r['line_index'] for r in transition['lifecycle_changes']}
    oldstale = [i for i, line in enumerate(rawlines[1:1738], 1) if i not in lifeindexes
                and line.decode('utf-8').split('\t')[3] == 'M1' and line.decode('utf-8').split('\t')[10] == 'stale']
    assert len(oldstale) == 42
    changed = list(rawlines)
    fields = changed[oldstale[0]].decode('utf-8').rstrip('\r\n').split('\t')
    fields[10] = 'completed'
    changed[oldstale[0]] = ('\t'.join(fields) + '\n').encode('utf-8')
    reject('historical stale resurrection', changed)
    # Tests already belong to the unchanged guard; run once against final input.
    temporary = OUT / 'test-temporary'
    temporary.mkdir(exist_ok=False)
    env = dict(os.environ, TMP=str(temporary), TEMP=str(temporary), PYTHONDONTWRITEBYTECODE='1')
    run = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
                         cwd=ISO, env=env, capture_output=True)
    h.put(OUT / 'test.stdout.log', run.stdout)
    h.put(OUT / 'test.stderr.log', run.stderr)
    assert run.returncode == 0, run.stderr.decode('utf-8', errors='replace')
    assert b'Ran 27 tests' in run.stderr
    locks = h.load(OUT / 'input-locks.json')
    for label, root in [('formal', ROOT), ('shared', h.STAGE)]:
        for rel, expected in locks[label].items():
            assert h.lock(root / rel, rel) == expected, rel
    for row in locks['two_chain']:
        assert h.lock(ROOT / row['path'], row['path']) == row
    for row in h.load(PRIOR / 'frozen-files.json')['files']:
        data = (PRIOR / row['path']).read_bytes()
        assert len(data) == row['bytes'] and h.sha(data) == row['sha256']
    for row in h.load(OUT / 'merge-file-set.json')['ready_bytes']:
        assert h.lock(OUT / row['source'], row['path']) == row['after']
    locks['completion_recheck'] = 'all formal/shared/two-chain/frozen29 inputs equal; final byte checks passed'
    (OUT / 'input-locks.json').write_bytes(h.jb(locks))
    h.put(OUT / 'checks.json', h.jb({'verified_P_payloads': 182, 'scope_ids_exactly_once': 2093,
        'actual_formal_to_final_governed_scopes_changed': changed_scopes, 'actual_changed_batches': changed_batches,
        'candidate29_to_final_scope_input_changed_batches': input_changed_batches,
        'new_patch_negative_cases': negative_patch_cases, 'new_unresolvable_issue_routing': routing,
        'old_chain_assembler_rejected': assembler_error, 'failure_preserved_old_ledger_bytes': True,
        'registry_reversal_negative_cases': reversal_cases, 'registry_exact_reversal_sha256': h.REGISTRY_SHA,
        'unit_tests_exit_code': run.returncode, 'unit_tests_passed': 27,
        'unit_test_fixture_identity': 'synthetic temporary fixture only, never issued C/A or acceptance',
        'formal_shared_two_chain_and_frozen29_inputs_rechecked_unchanged': True,
        'formal_acceptance': False, 'final_C_A_artifacts_generated': 0}))
    print(run.stderr.decode('utf-8', errors='replace')[-1700:], flush=True)
    print('all final output locks, negative cases and protected inputs passed', flush=True)


if __name__ == '__main__':
    main()
