"""Read-only upstream audit; all generated outputs stay beside this script.

Run with python -B reproduce_review.py snapshot, then verify, then seal.
This is evidence for C, not a replacement validator or an assembly command.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / 'build/cli-construction/resume-m2-fullpool-finite-repairs-20261004-j/job-01'
L = ROOT / 'build/cli-construction/root-m2-combined-20261004-l'
M = ROOT / 'build/cli-construction/root-m2-combined-20261004-m'
PRODUCER_ID = '01a10560-0714-7593-9b54-2d55bbd23c96'
REVIEWER_ID = '01a10586-4a0e-7623-a4b7-2aa97b56a726'
EXPECTED = {
    'source-fields-projection.producer.md': '799244A583E868A42451B7AB020C3B3ECA6F451A8FF105E72F856FBACAC14DE0',
    'source-fields.patch.json': '097826E9ECADDC92135BF32B84F27016D1B93C5F517B8681A0F0EBD3B22268F2',
    'sources.candidate.tsv': '386AFD366DF6FDB747A9A1C35EEFDB29ED8EAAA0E598E9AA839F0CAD3292DF19',
    'materialize_source_fields_patch.py': 'F61D0CB5712D6F33062D76FB2B58C21F400729D230374D3F9FE20555089F92B0',
}
PIPELINE_HASH = '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294'
SOURCE_HASH = '6943478E313B4CEC86BE935A4B80342D28CDB595FFDC8145233D805F6C8EAFA0'
FIELDS = ('tier', 'source_kind', 'authority_level')


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def lock(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(path.read_bytes())}


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def emit(name, value):
    path = JOB / name
    assert path.parent == JOB and name not in {'request.json', 'prompt.txt', 'stdout.jsonl', 'stderr.log', 'result.md'}
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def rows(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8-sig'), newline=''), delimiter='\t'))


def protected_paths():
    paths = [ROOT / n for n in (
        'AGENTS.md', 'scripts/novel_pipeline.py', '仙逆.txt',
        'data/editorial/patches.json', 'data/editorial/gate.json',
        'data/editorial/milestones.json', 'data/governance/task-receipts.tsv',
        'data/research/sources.tsv', 'data/nomenclature/schema.md',
    )]
    paths += sorted((ROOT / 'data/alignment').rglob('*'))
    paths += [p for p in P.iterdir() if p.name in EXPECTED or p.name in {'request.json', 'result.md', 'stdout.jsonl'}]
    for candidate in (L, M):
        paths += sorted(candidate.rglob('*'))
    return sorted({p for p in paths if p.is_file()})


def check_inputs():
    for name, expected in EXPECTED.items():
        assert digest((P / name).read_bytes()) == expected, name
    assert digest((ROOT / 'scripts/novel_pipeline.py').read_bytes()) == PIPELINE_HASH
    for root in (L, M):
        assert digest((root / 'research/sources.tsv').read_bytes()) == SOURCE_HASH
    request = load(P / 'request.json')
    with (P / 'stdout.jsonl').open(encoding='utf-8') as f:
        event = json.loads(next(f))
    assert request['status'] == 'completed' and request['exit_code'] == 0
    assert request['task_id'] == event['thread_id'] == PRODUCER_ID
    assert event['type'] == 'thread.started'
    with (JOB / 'stdout.jsonl').open(encoding='utf-8') as f:
        current = json.loads(next(f))
    assert current == {'type': 'thread.started', 'thread_id': REVIEWER_ID}
    own = load(JOB / 'request.json')
    assert (own['requested_model'], own['requested_effort']) == ('gpt-6-astra', 'xhigh')
    return {'producer': PRODUCER_ID, 'counter_reviewer': REVIEWER_ID,
            'producer_request': lock(P / 'request.json'),
            'producer_thread_started': event, 'reviewer_thread_started': current,
            'producer_artifacts': [lock(P / n) for n in EXPECTED]}


def compare_protected():
    start = load(JOB / 'protected-inputs.start.json')
    changed = [entry['path'] for entry in start if digest((ROOT / entry['path']).read_bytes()) != entry['sha256']]
    assert not changed, changed
    return {'verified_unchanged_file_count': len(start), 'changed_paths': changed}


def materialize_counter_sources():
    before = (L / 'research/sources.tsv').read_bytes().splitlines(keepends=True)
    proposed = (P / 'sources.candidate.tsv').read_bytes().splitlines(keepends=True)
    patch = load(P / 'source-fields.patch.json')
    header = before[0].decode('utf-8-sig').rstrip('\r\n').split('\t')
    assert len(before) == len(proposed) == 841 and before[0] == proposed[0]
    by_line = {c['line']: c for c in patch['changes']}
    counts = Counter()
    current = list(proposed)
    for n, (raw, new) in enumerate(zip(before[1:], proposed[1:]), 2):
        a, b = raw.rstrip(b'\r\n'), new.rstrip(b'\r\n')
        assert raw[len(a):] == new[len(b):]
        af, bf = a.decode('utf-8').split('\t'), b.decode('utf-8').split('\t')
        assert len(af) == len(bf) == len(header)
        changed = [f for f, x, y in zip(header, af, bf) if x != y]
        if n not in by_line:
            assert raw == new
            continue
        c = by_line[n]
        assert af[0] == bf[0] == c['source_id']
        assert digest(a) == c['before_row_sha256'] and digest(b) == c['after_row_sha256']
        assert changed and set(changed) <= {'tier', 'source_kind'}
        assert sorted(changed) == sorted(c['changed_fields'])
        assert {f: af[header.index(f)] for f in FIELDS} == c['before_fields']
        assert {f: bf[header.index(f)] for f in FIELDS} == c['after_fields']
        counts.update(changed)
        if af[0] == 'SRC-M2-L499B-028':
            bf[header.index('source_kind')] = 'scripture-edition'
            current[n - 1] = '\t'.join(bf).encode('utf-8') + new[len(b):]
        elif af[0] == 'SRC-M2-L499B-029':
            current[n - 1] = raw
    assert len(by_line) == 91 and counts == {'tier': 74, 'source_kind': 18}
    formal = (ROOT / 'data/research/sources.tsv').read_bytes()
    assert len(rows(ROOT / 'data/research/sources.tsv')) == 74
    assert b''.join(before[:75]) == b''.join(proposed[:75]) == b''.join(current[:75]) == formal
    (JOB / 'sources.counter-proposed.tsv').write_bytes(b''.join(current))
    return {'rows_in_full_table': 840, 'p_changed_rows': 91, 'p_changed_fields': dict(counts),
            'c_adopts_p_rows': 89, 'c_corrects_rows': 1, 'c_unresolved_rows': 1,
            'formal_74_prefix': lock(ROOT / 'data/research/sources.tsv'),
            'counter_table': lock(JOB / 'sources.counter-proposed.tsv')}


def selected_links(root, target_ids):
    document = load(root / 'nomenclature/input-dispositions.json')
    required = {}
    external = {}
    member_claims = set()
    member_names = set()
    for g in document['dispositions']:
        for cid in g['required_claim_ids']:
            required.setdefault(cid, []).append(g['group_id'])
        for mi, member in enumerate(g.get('inherited_chain', {}).get('members', [])):
            member_claims.update(member['claim_ids'])
            member_names.update(member['name_analysis_ids'])
            for ei, claim in enumerate(member['external_claims']):
                if claim['source_id'] in target_ids:
                    external.setdefault(claim['source_id'], []).append({
                        'group_id': g['group_id'], 'member_index': mi, 'external_claim_index': ei})
    selected = {}
    origins = []
    # Only selected claim prose reaches the in-memory projection operation;
    # historical rows are mechanically scanned for their identity columns.
    with (root / 'nomenclature/chinese-origins.tsv').open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, delimiter='\t')
        header = next(reader)
        ci, si, ii = (header.index(k) for k in ('claim_id', 'source_id', 'item_id'))
        for values in reader:
            if values[ci] in member_claims:
                origins.append(dict(zip(header, values)))
            if values[ci] in required and values[si] in target_ids:
                selected.setdefault(values[si], []).append({'claim_id': values[ci], 'item_id': values[ii],
                                                           'group_ids': sorted(required[values[ci]])})
    names = []
    with (root / 'nomenclature/name-analysis.tsv').open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, delimiter='\t')
        header = next(reader)
        index = header.index('name_analysis_id')
        for values in reader:
            if values[index] in member_names:
                names.append(dict(zip(header, values)))
    links = {sid: {'required_claims': selected.get(sid, []), 'member_external_claims': external.get(sid, [])}
             for sid in sorted(target_ids)}
    return document, links, {'chinese-origins': origins, 'name-analysis': names}


def projection_changes(pipeline, document, tables, before, after):
    changes = []
    changed_sources = {sid for sid in before if before[sid] != after[sid]}
    claims = {r['claim_id']: r for r in tables['chinese-origins']}
    for g in document['dispositions']:
        for mi, member in enumerate(g.get('inherited_chain', {}).get('members', [])):
            sources = {claims[cid]['source_id'] for cid in member['claim_ids']}
            sources.update(c['source_id'] for c in member['external_claims'])
            affected = sorted(sources & changed_sources)
            if not affected:
                continue
            a = pipeline._m2_external_inherited_member_projection(g, member, tables=tables, source_metadata=before)
            b = pipeline._m2_external_inherited_member_projection(g, member, tables=tables, source_metadata=after)
            assert {k: v for k, v in a.items() if k != 'sources'} == {k: v for k, v in b.items() if k != 'sources'}
            old_hash, new_hash = (pipeline.canonical_payload_sha256(x) for x in (a, b))
            assert old_hash == member['projection_sha256'] and new_hash != old_hash
            changes.append({'group_id': g['group_id'], 'member_index': mi, 'item_id': member['item_id'],
                            'input_ids': member['input_ids'], 'changed_source_ids': affected,
                            'before_projection_sha256': old_hash, 'after_projection_sha256': new_hash})
    return changes


def verify():
    identity = check_inputs()
    initial = compare_protected()
    boundaries = materialize_counter_sources()
    patch = load(P / 'source-fields.patch.json')
    target_ids = {c['source_id'] for c in patch['changes']}
    docs, links, tables = {}, {}, {}
    for tag, root in [('l', L), ('m', M)]:
        docs[tag], links[tag], tables[tag] = selected_links(root, target_ids)
    assert links['l'] == links['m']
    for c in patch['changes']:
        sid = c['source_id']
        inherited = [{'claim_id': v['claim_id'], 'item_id': v['item_id'], 'group_ids': v['disposition_group_ids']}
                     for v in c['selected_required_claims']]
        assert sorted(inherited, key=lambda v:v['claim_id']) == sorted(links['l'][sid]['required_claims'], key=lambda v:v['claim_id'])
        expected_external = [{k: v[k] for k in ('group_id', 'member_index', 'external_claim_index')}
                             for v in c['member_external_claims']]
        assert expected_external == links['l'][sid]['member_external_claims']
    unused = [sid for sid, v in links['m'].items() if not any(v.values())]
    assert unused == ['SRC-M2-L499B-008', 'SRC-M2-L499B-009']
    evidence = {}
    for c in patch['changes']:
        for ref in c['source_qualification_evidence']:
            assert digest((ROOT / ref['path']).read_bytes()) == ref['sha256']
            evidence[ref['path']] = ref['sha256']
    emit('selected-source-links.json', {'l_and_m_links_identical': True, 'unused_ids': unused,
                                      'sources': links['m'], 'evidence_hash_verification': evidence})
    sys.path.insert(0, str(ROOT))
    import scripts.novel_pipeline as pipeline
    _, _, _, _, corpus, critical = pipeline._current_corpus_for_assembly()
    assert critical == 'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00'
    before = {z['source_id']: z for z in rows(L / 'research/sources.tsv')}
    proposed = {z['source_id']: z for z in rows(P / 'sources.candidate.tsv')}
    counter = {z['source_id']: z for z in rows(JOB / 'sources.counter-proposed.tsv')}
    projection = {}
    for tag in ('l', 'm'):
        projection[tag + '_p'] = projection_changes(pipeline, docs[tag], tables[tag], before, proposed)
    projection['m_c'] = projection_changes(pipeline, docs['m'], tables['m'], before, counter)
    emit('affected-projections.json', {
        'status': 'mechanical_expected_hashes_only_not_installed_not_old_review_signatures',
        'input_disposition_locks': [lock(root / 'nomenclature/input-dispositions.json') for root in (L, M)],
        'counts': {k: len(v) for k, v in projection.items()}, 'variants': projection})
    reports = {}
    for name, root, source_path in [('l_before', L, L / 'research/sources.tsv'),
                                    ('l_p_direct', L, P / 'sources.candidate.tsv'),
                                    ('m_c_direct', M, JOB / 'sources.counter-proposed.tsv')]:
        print('validate_nomenclature ' + name, flush=True)
        report = pipeline.validate_nomenclature(
            corpus, critical, nomenclature_dir=root / 'nomenclature',
            manifest_path=root / 'nomenclature/manifest.json', research_sources_path=source_path,
            receipt_path=root / 'governance/task-receipts.tsv',
            coverage_path=ROOT / 'data/nomenclature/0-inventory-coverage.tsv', _chinese_only=True)
        errors = report['errors']
        reports[name] = {'valid': report['valid'], 'total_errors': len(errors),
                         'source_errors': [e for e in errors if 'data/research/sources.tsv:' in e],
                         'projection_drift_errors': [e for e in errors if 'inherited claim/source/limit projection has drifted' in e]}
        emit('validation.' + name + '.errors.json', {'errors': errors, **reports[name]})
        print(json.dumps({k:v for k,v in reports[name].items() if not isinstance(v,list)}), flush=True)
    finish(pipeline, corpus, critical, docs, projection)


def finish(pipeline=None, corpus=None, critical=None, docs=None, projection=None):
    identity = check_inputs()
    compare_protected()
    if pipeline is None:
        sys.path.insert(0, str(ROOT))
        import scripts.novel_pipeline as pipeline
        _, _, _, _, corpus, critical = pipeline._current_corpus_for_assembly()
        docs = {tag:load(root / 'nomenclature/input-dispositions.json') for tag,root in [('l',L),('m',M)]}
        projection = load(JOB / 'affected-projections.json')['variants']
    old = load(JOB / 'validation.l_before.errors.json')['errors']
    new = load(JOB / 'validation.l_p_direct.errors.json')['errors']
    added = list((Counter(new) - Counter(old)).elements())
    removed = list((Counter(old) - Counter(new)).elements())
    assert set(old) == set(load(L / 'validation.json')['errors'])
    expected = {f"{x['group_id']}/{x['item_id']}: inherited claim/source/limit projection has drifted"
                for x in projection['l_p']}
    direct_drift = [e for e in added if 'inherited claim/source/limit projection has drifted' in e]
    assert set(direct_drift) == expected and len(direct_drift) == 141
    added_fallback = [e for e in added if e not in direct_drift]
    lost_name_checks = [e for e in removed if 'name review receipt is not the inherited counter-review output' in e]
    removed_source = [e for e in removed if 'data/research/sources.tsv:' in e]
    assert len(added_fallback) == 247 and len(lost_name_checks) == 61 and len(removed_source) == 106
    assert len(removed) == len(lost_name_checks) + len(removed_source)
    assert sum('one or more task receipt IDs are unknown' in e for e in added_fallback) == 76
    assert sum('supported claim requires evidence_receipt_id' in e for e in added_fallback) == 171
    # Controlled A/B proof: change only the exact source-affected hashes.
    # No receipts, prior role artifacts, claims, names or other group fields change.
    for tag, root, source_path, key in [('l', L, P / 'sources.candidate.tsv', 'l_p'),
                                        ('m', M, JOB / 'sources.counter-proposed.tsv', 'm_c')]:
        derived = copy.deepcopy(docs[tag])
        by_id = {g['group_id']:g for g in derived['dispositions']}
        for x in projection[key]:
            member = by_id[x['group_id']]['inherited_chain']['members'][x['member_index']]
            assert member['projection_sha256'] == x['before_projection_sha256']
            member['projection_sha256'] = x['after_projection_sha256']
        # Removing only those replacements must recover the exact original object.
        restored = copy.deepcopy(derived)
        groups = {g['group_id']:g for g in restored['dispositions']}
        for x in projection[key]:
            groups[x['group_id']]['inherited_chain']['members'][x['member_index']]['projection_sha256'] = x['before_projection_sha256']
        assert restored == docs[tag]
        screening_name = f'screening.{key}.mechanical.json'
        manifest_name = f'manifest.{key}.mechanical.json'
        emit(screening_name, derived)
        manifest = load(root / 'nomenclature/manifest.json')
        manifest['screening_evidence'] = lock(JOB / screening_name)
        emit(manifest_name, manifest)
        print('validate_nomenclature ' + key + '_reprojected', flush=True)
        report = pipeline.validate_nomenclature(
            corpus, critical, nomenclature_dir=root / 'nomenclature',
            manifest_path=JOB / manifest_name, research_sources_path=source_path,
            receipt_path=root / 'governance/task-receipts.tsv',
            coverage_path=ROOT / 'data/nomenclature/0-inventory-coverage.tsv', _chinese_only=True)
        errors = report['errors']
        emit('validation.' + key + '_reprojected.errors.json', {
            'valid': report['valid'], 'total_errors': len(errors), 'errors': errors,
            'source_errors': [e for e in errors if 'data/research/sources.tsv:' in e],
            'projection_drift_errors': [e for e in errors if 'inherited claim/source/limit projection has drifted' in e]})
        before_errors = load(root / 'validation.json')['errors']
        assert Counter(e for e in before_errors if 'data/research/sources.tsv:' not in e) == Counter(e for e in errors if 'data/research/sources.tsv:' not in e)
        print(json.dumps({'valid':report['valid'], 'total_errors':len(errors)}),flush=True)
    emit('error-delta.json', {
        'removed': removed, 'added': added,
        'counts': {'source_contract_removed':106, 'direct_projection_drift_added':141,
                   'fallback_package_receipt_errors_added':76, 'fallback_claim_receipt_errors_added':171,
                   'name_inherited_checks_no_longer_triggered':61},
        'direct_drift_exactly_matches_changed_source_projections': True,
        'only_rehashing_exact_141_projections_restores_all_non_source_baseline_errors': True,
        'arithmetic': '388 - 106 + 141 + 76 + 171 - 61 = 609',
        'warning': '61姓名检查消失不等于被修复；重算后原有非来源错误原样恢复。旧P/C/A没有签读新projection字节。'})
    reports = {name:load(JOB / ('validation.' + name + '.errors.json')) for name in
               ('l_before','l_p_direct','m_c_direct','l_p_reprojected','m_c_reprojected')}
    final = compare_protected()
    summary = {'status': 'counter_review_evidence_not_acceptance', 'identity': identity,
               'boundary_checks': {'p_changed_rows':91, 'p_tier_changes':74, 'p_kind_changes':18,
                                   'authority_changes':0, 'counter_table':lock(JOB/'sources.counter-proposed.tsv'),
                                   'formal_74_prefix':lock(ROOT/'data/research/sources.tsv')},
               'critical_sha256': critical,
               'source_l_equals_m': True, 'selected_links_l_equals_m': True,
               'unused_dictionary_ids': load(JOB/'selected-source-links.json')['unused_ids'],
               'affected_projection_counts': {k:len(v) for k,v in projection.items()},
               'validation': {k:{'total_errors':v['total_errors'], 'source_error_count':len(v['source_errors']),
                                 'projection_drift_count':len(v['projection_drift_errors']), 'valid':v['valid']}
                              for k,v in reports.items()}, 'protected_after':final}
    emit('verification.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    action = sys.argv[1]
    if action == 'snapshot':
        assert not (JOB / 'protected-inputs.start.json').exists()
        check_inputs()
        emit('protected-inputs.start.json', [lock(p) for p in protected_paths()])
        print('protected input snapshot recorded')
    elif action == 'verify':
        verify()
    elif action == 'finish':
        finish()
    elif action == 'seal':
        print(json.dumps(compare_protected()))
        names = [p for p in sorted(JOB.iterdir()) if p.is_file() and p.name not in
                 {'request.json', 'prompt.txt', 'stdout.jsonl', 'stderr.log', 'result.md', 'artifact-locks.json'}
                 and not p.name.endswith('.tmp')]
        emit('artifact-locks.json', {'status': 'submitted_counter_review_not_accepted', 'task_id':REVIEWER_ID,
                                    'artifacts':[lock(p) for p in names]})
        print(json.dumps(lock(JOB / 'artifact-locks.json')))
    else:
        raise SystemExit('choose snapshot, verify, finish, or seal')
