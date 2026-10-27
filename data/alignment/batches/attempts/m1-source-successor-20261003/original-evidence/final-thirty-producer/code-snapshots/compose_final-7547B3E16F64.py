"""Fixed final M1 composition from the frozen 29 package and two adjudicated questions.

Reuse the previous package's helpers and the unchanged standard pipeline. Write
only a fresh directory under this job. No C/A output, signatures or acceptance.
Run: python -B compose_final.py --output-dir package
"""
from __future__ import annotations
import argparse
import copy
import importlib.util
import itertools
import json
import sys
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
PRIOR = ROOT / 'build/cli-construction/resume-m1-dependency-two-counter-20261003-a/job-02'
TAG = 'r1-source-merge-30-20261003'
SUPPORT = f'data/alignment/carryover/{TAG}'
PIPELINE_SHA = 'E595B2597F182D6238DCBD3DA540C9103BD518CED93F0D488A37FCCCA046BAD3'
TWO = 'data/nomenclature/discovery/r1-20261003-two-source-questions.'
TWO_LOCKS = dict(zip(['producer.md', 'proposal.json', 'counter-review.md', 'adjudication.md'], [
    'A6ED8CA981E79D0E5AD65ACDC3AD24D3DFFD63FF268DF2F8A94DE77D80BE16F3',
    '1AA4DEDA0F7D507DB08F4B5C21D833630C8E4DC9DA70640AB6237EC19D5BBE76',
    '742403D92138C3800ABD5DD6C29C259BE0F4C3AFB2E6E30AB8197645C6E24A4D',
    'FAA830CEF25EA1E1FD28B3FD5BE5FDDFC1346C52F8F91EC2D33C93D6078C87BD']))
SHENGZU = '原“朱雀圣祖”保留；十大分身的连续行动支持与本章P0014的朱雀圣皇同指。皇为较强拟校方向，但祖性尊称的原字读法尚不能排除，不具唯一修法。不认证原字有意、始祖或非始祖身份及稳定别名，不无声规范为皇。“愧对先祖”不能单独证明此人不是开宗者。'
TIEJIAN = '仅L64748在握住这铁建的刹那→在握住这铁剑的刹那一次。此剑与朱雀墓剑不是同一物；不裁器物专名、来源或功能，不改相邻“那了”。源形铁建作为校勘历史保留，不作独立器名或稳定别名。'
spec = importlib.util.spec_from_file_location('prior_helpers', PRIOR / 'produce_carryover.py')
h = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = h
spec.loader.exec_module(h)
h.JOB = JOB


def current_lock(path):
    return h.lock(path, path.relative_to(ROOT).as_posix())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=JOB / 'package')
    args = parser.parse_args()
    out = args.output_dir.resolve()
    out.relative_to(JOB)
    assert not out.exists(), 'fresh job output required; frozen files may never be overwritten'
    iso = out / 'isolated'
    upstream = PRIOR / 'package'
    assert h.sha((PRIOR / 'producer.md').read_bytes()) == '0EA9871A61089167F1DB8314C29188F0C804EF2570B54554911640DB6B6B3102'
    assert h.sha((upstream / 'batch-index.json').read_bytes()) == '5E5ACEFC55DDFB722A81792E65202604C9AB53A4575E154A5DC1E697FBD7F294'
    request = h.load(PRIOR / 'request.json')
    assert request['status'] == 'completed' and request['task_id'] == '01a101be-2d5a-7551-8a6d-35d71ad08425'
    frozen = h.load(PRIOR / 'frozen-files.json')
    for row in frozen['files']:
        data = (PRIOR / row['path']).read_bytes()
        assert len(data) == row['bytes'] and h.sha(data) == row['sha256'], row['path']
    upstream_locks = h.load(upstream / 'input-locks.json')
    for label, root in [('formal', ROOT), ('shared', h.STAGE)]:
        for rel, expected in upstream_locks[label].items():
            assert h.lock(root / rel, rel) == expected, rel
    chain_locks = [current_lock(ROOT / (TWO + s)) for s, digest in TWO_LOCKS.items()
                   if h.sha((ROOT / (TWO + s)).read_bytes()) == digest]
    assert len(chain_locks) == 4
    proposal = h.load(ROOT / (TWO + 'proposal.json'))
    assert h.sha(json.dumps(proposal['payload'], ensure_ascii=False, sort_keys=True,
                          separators=(',', ':')).encode('utf-8')) == proposal['subject_sha256']
    registry = (upstream / 'prestate/registry.tsv').read_bytes()
    assert registry == (ROOT / 'data/governance/task-receipts.tsv').read_bytes()
    assert h.sha(registry) == h.REGISTRY_SHA
    header, receipts = h.table(upstream / 'prestate/registry.tsv')
    # Direct standard-pipeline inputs plus every actual old registry output.
    selected = {'仙逆.txt', 'project.json', 'AGENTS.md', 'source-cleaning-log.md',
                'scripts/novel_pipeline.py', 'scripts/pipeline_governance.py', 'scripts/m2_recall_projection.py'}
    for directory in ['data/editorial', 'data/alignment', 'data/source', 'data/governance',
                      'data/nomenclature', 'data/termbase', 'data/research', 'data/governance/incidents']:
        selected.update(p.relative_to(upstream / 'isolated').as_posix()
                        for p in (upstream / 'isolated' / directory).glob('*') if p.is_file())
    selected.update(r['output_path'] for r in receipts)
    for rel in sorted(selected):
        h.put(iso / rel, (upstream / 'isolated' / rel).read_bytes())
    for row in chain_locks:
        h.put(iso / row['path'], (ROOT / row['path']).read_bytes())
    h.put(out / 'prestate/registry.tsv', registry)
    for rel in ['current-manifest-guard.patch', 'guard-tests.patch', 'guard-program-locks.json']:
        h.put(out / rel, (upstream / rel).read_bytes())
    for rel in ['tests/test_chinese_alignment.py', 'tests/receipt_helpers.py', 'tests/test_m1_current_manifest_guard.py']:
        h.put(iso / rel, (upstream / 'isolated' / rel).read_bytes())
    assert h.sha((iso / 'scripts/novel_pipeline.py').read_bytes()) == PIPELINE_SHA
    print('verified frozen inputs; isolated root prepared', flush=True)
    # The only editable ledgers are our own unpublished isolated copies.
    patchpath = iso / 'data/editorial/patches.json'
    patches29 = h.load(patchpath)
    patches = copy.deepcopy(patches29)
    patch = copy.deepcopy(proposal['payload']['patch_document']['patches'][0])
    patch['status'] = 'approved'
    assert patch['source_line'] == 64748 and patch['expected_occurrences'] == 1
    assert patch['expected'] == '在握住这铁建的刹那' and patch['replacement'] == '在握住这铁剑的刹那'
    assert patch['patch_id'] not in {r['patch_id'] for r in patches['patches']}
    patches['patches'].append(patch)
    patchpath.write_bytes(h.jb(patches))
    ih, issues29 = h.table(iso / 'data/editorial/issues.tsv')
    lh, links29 = h.table(iso / 'data/editorial/issue-scopes.tsv')
    issues, links = copy.deepcopy(issues29), copy.deepcopy(links29)
    edits = []
    prior_tail = '仅隔离候选，现行正式表与范围接受状态未改。'
    history = '该提案形成时尚未实施；现行处置以本次锁定补丁、生成文本及收据为准。'
    for row in links:
        if row['issue_id'].startswith('ISSUE-M1-R1-SIX-'):
            assert row['notes'].endswith(prior_tail)
            old = row['notes']
            row['notes'] = old[:-len(prior_tail)] + history
            edits.append({'issue_id': row['issue_id'], 'scope_id': row['scope_id'],
                          'field': 'notes', 'before': old, 'after': row['notes'], 'semantic_change': False})
    assert len(edits) == 6
    for iid, sid, line, observed, status, relation, wording, category in [
        ('ISSUE-CONT-20261003-1024-SHENGZU', 'SU-001024', 64441, '朱雀圣祖', 'accepted', 'unresolved-source-condition', SHENGZU, 'unresolved-name-form'),
        ('ISSUE-CONT-20261003-1029-TIEJIAN', 'SU-001029', 64748, '铁建', 'approved', 'repair-applied', TIEJIAN, 'lexical-form')]:
        assert iid not in {r['issue_id'] for r in issues}
        issues.append(dict(zip(ih, [iid, 'high', category, status, str(line), observed, wording,
                                   'medium' if status == 'accepted' else 'high',
                                   TWO + 'adjudication.md；完整P/C/A见本组合authority-inheritance.json，采用A优先边界。',
                                   f'仅本锚{sid}；正式接受须最终组合独立C/A及QA，原两问链不回写。'])))
        links.append(dict(zip(lh, [iid, sid, relation, wording + ' 原两问锁稿保留；本最终组合另立。'])))
    (iso / 'data/editorial/issues.tsv').write_bytes(h.tsv(ih, issues))
    (iso / 'data/editorial/issue-scopes.tsv').write_bytes(h.tsv(lh, links))
    p = h.import_pipeline(iso)
    config, _, lines, records, corpus, critical = p._current_corpus_for_assembly()
    _, log = p.apply_patches(lines, config)
    with mock.patch.object(p, 'ROOT', upstream / 'isolated'), mock.patch.object(p, 'CONFIG_PATH', upstream / 'isolated/project.json'):
        config29, _, lines29, records29, corpus29, critical29 = p._current_corpus_for_assembly()
        _, log29 = p.apply_patches(lines29, config29)
    assert critical29 == h.EXPECTED['build/zh-critical.txt']
    assert lines == lines29
    delta29 = []
    beforepara, finalpara = {}, {}
    for a, b in itertools.zip_longest(corpus29.paragraphs, corpus.paragraphs):
        assert a is not None and b is not None
        beforepara[a.paragraph_id], finalpara[b.paragraph_id] = a, b
        fields = {k for k in asdict(a) if asdict(a)[k] != asdict(b)[k]}
        assert fields <= {'zh_critical', 'critical_sha256', 'patch_ids'}
        if fields:
            delta29.append({'paragraph_id': a.paragraph_id, 'before': asdict(a), 'after': asdict(b)})
    assert len(delta29) == 1 and delta29[0]['paragraph_id'] == 'SU-001029-P0026'
    q1, q2 = proposal['payload']['questions']
    assert finalpara[q1['paragraph_id']].zh_critical == q1['anchor']['original_paragraph']
    assert finalpara[q1['paragraph_id']].critical_sha256 == q1['anchor']['critical_sha256']
    assert finalpara[q1['paragraph_id']].patch_ids == []
    assert finalpara[q2['paragraph_id']].zh_critical == q2['proposal']['proposed_paragraph']
    assert finalpara[q2['paragraph_id']].critical_sha256 == q2['proposal']['proposed_paragraph_sha256']
    assert finalpara['SU-001029-P0025'] == beforepara['SU-001029-P0025'] and '那了' in finalpara['SU-001029-P0025'].zh_critical
    assert finalpara['SU-001029-P0004'] == beforepara['SU-001029-P0004'] and '不是同一物' in finalpara['SU-001029-P0004'].zh_critical
    assert corpus.volumes == corpus29.volumes and corpus.paratext_paragraphs == corpus29.paratext_paragraphs
    for a, b in zip(corpus29.units, corpus.units, strict=True):
        assert {k for k in asdict(a) if asdict(a)[k] != asdict(b)[k]} <= {'critical_sha256', 'character_count'}
    logbyid = {r['patch_id']: r for r in log}
    assert all(logbyid[r['patch_id']] == r for r in log29)
    assert len(log) - len(log29) == 1
    h.put(out / 'build/zh-critical.txt', ('\r\n'.join(r.text for r in records) + '\r\n').encode('utf-8'))
    assert h.sha((out / 'build/zh-critical.txt').read_bytes()) == critical
    previous = h.load(upstream / 'source-verification.json')
    changes = copy.deepcopy(previous['paragraph_changes']) + [
        {'paragraph_id': q2['paragraph_id'], 'source_line': 64748, 'before': delta29[0]['before'], 'after': delta29[0]['after']}]
    for row in previous['paragraph_changes']:
        assert asdict(finalpara[row['paragraph_id']]) == row['after']
    assert len({r['paragraph_id'] for r in changes}) == 30
    formalpatch = h.load(ROOT / 'data/editorial/patches.json')
    assert patches['patches'][:len(formalpatch['patches'])] == formalpatch['patches']
    assert patches['patches'][:-1] == patches29['patches']
    for rel, candidate in [('issues.tsv', issues), ('issue-scopes.tsv', links)]:
        _, old = h.table(ROOT / 'data/editorial' / rel)
        assert candidate[:len(old)] == old
    scopes, scopes29 = p.chinese_alignment_scopes(corpus), p.chinese_alignment_scopes(corpus29)
    ev = p.chinese_alignment_scope_evidence(corpus)
    batches = p.chinese_alignment_batches(corpus)
    assert batches == p.chinese_alignment_batches(corpus29)
    assert [s['scope_id'] for s in scopes] == [s['scope_id'] for s in scopes29]
    _, formalrows = h.table(ROOT / 'data/alignment/zh-review.tsv')
    formalrows = {r['scope_id']: p.governed_subject_payload(r, exclude_status=False) for r in formalrows}
    rows29 = {r['scope_id']: r for r in h.load(upstream / 'scope-payload-projection.json')}
    rows = copy.deepcopy(rows29)
    for s in scopes:
        rows[s['scope_id']]['source_critical_sha256'] = s['source_critical_sha256']
    for sid, iid, wording in [('SU-001024', issues[-2]['issue_id'], SHENGZU), ('SU-001029', issues[-1]['issue_id'], TIEJIAN)]:
        row = rows[sid]
        assert row['review_status'] == 'approved'
        if sid == 'SU-001024':
            row['review_status'] = 'unresolvable'
        row['issue_ids'] = ';'.join(filter(None, [row['issue_ids'], iid]))
        row['notes'] = '原scope札记（历史）：' + rows29[sid]['notes'] + ' 本次两问承接：' + iid + '：' + wording
    assert {sid for sid in rows if rows[sid] != rows29[sid]} == {'SU-001024', 'SU-001029'}
    inheritance = h.load(upstream / 'delivery/data/alignment/carryover/r1-source-merge-29-20261003/authority-inheritance.json')
    authority = {'frozen_29_authority_inheritance': inheritance,
        'frozen_29_package_producer_task_id': request['task_id'],
        'frozen_29_is_not_final_30_producer': True, 'frozen_29_has_no_issued_P_receipts': True,
        'two_questions': {'artifacts': chain_locks, 'task_ids_P_C_A': [
            '01a101ae-1c07-7e92-90f5-b3a3d9a915e2', '01a101be-2d6e-7eb0-917d-28f833f60fa2', '01a101cd-67fc-7220-b458-deab3c219b11'],
            'subject_sha256': proposal['subject_sha256'], 'adjudication_overrides_P': SHENGZU,
            'patch_pointer': '/payload/patch_document/patches/0', 'repair_limits': TIEJIAN,
            'prior_exclusion_from_29': '只约束冻结29历史；本30组合新立、不回写两链'},
        'final_producer_task_id': None, 'identity_binding': 'host uses this invocation thread.started only',
        'formal_acceptance': False, 'new_literary_discovery': False}
    h.put(out / 'delivery' / SUPPORT / 'authority-inheritance.json', h.jb(authority))
    index29 = h.load(upstream / 'batch-index.json')
    index, newreceipts = [], []
    timestamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    nav = ['# 最终30段组合：182批旧／29／最终映射', '',
           '旧全文判断及29包限制版本继承；本组合不冒称文学重读，等待真实C/A。每批JSON保存三版本完整manifest、旧P/C/A收据锁及29P锁。', '',
           '| 批次 | 正式旧→最终治理实变scope | 29→最终治理实变scope | 29→最终scope输入变化 |',
           '| --- | --- | --- | --- |']
    for batch, oldentry in zip(batches, index29, strict=True):
        bid, sids = batch['batch_id'], batch['scope_ids']
        assert bid == oldentry['batch_id'] and sids == oldentry['scope_ids']
        oldmap = h.load(upstream / 'delivery' / oldentry['mapping_path'])
        oldP = h.load(upstream / 'delivery' / oldentry['producer_path'])
        assert h.sha((upstream / 'delivery' / oldentry['producer_path']).read_bytes()) == oldentry['producer_sha256']
        with mock.patch.object(p, 'chinese_alignment_scopes', return_value=scopes), mock.patch.object(p, 'chinese_alignment_scope_evidence', return_value=ev):
            manifest = p.chinese_alignment_batch_input_manifest(corpus, batch)
        form_manifest = h.load(upstream / 'delivery' / oldmap['actual_formal_prestate_manifest'])
        man29 = h.load(upstream / 'delivery' / oldmap['candidate_29_manifest'])
        assert p.canonical_payload_sha256(man29) == oldP['input_manifest_sha256']
        manifestpaths = {}
        for label, man in [('actual-formal-prestate', form_manifest), ('candidate-29', man29), ('final-30', manifest)]:
            rel = f'{SUPPORT}/manifests/{bid}.{label}.json'
            h.put(out / 'delivery' / rel, h.jb(man))
            manifestpaths[label] = {'path': rel, 'canonical_sha256': p.canonical_payload_sha256(man)}
        changes_payload = lambda old: [{'scope_id': sid, 'fields': {k: {'before': old[sid][k], 'after': rows[sid][k]}
            for k in rows[sid] if old[sid][k] != rows[sid][k]}} for sid in sids if old[sid] != rows[sid]]
        inputdiff = [{'scope_id': a['scope_id'], 'changed_fields': [k for k in a if a[k] != b[k]],
                      'changed_paragraph_ids': [y['paragraph_id'] for x, y in zip(a['paragraphs'], b['paragraphs'], strict=True) if x != y]}
                     for a, b in zip(man29['scope_inputs'], manifest['scope_inputs'], strict=True) if a != b]
        rel = f'data/alignment/batches/{bid}.{TAG}.production.json'
        maprel = f'{SUPPORT}/batches/{bid}.json'
        rid = f'RCP-20261003-{4000 + len(index):04d}'
        assert rid not in {r['receipt_id'] for r in receipts}
        mapping = {k: oldmap[k] for k in ['original_chain_receipts_P_C_A', 'original_output_locks_P_C_A', 'original_subject_sha256', 'original_manifest']}
        mapping.update({'batch_id': bid, 'scope_ids': sids, 'manifests': manifestpaths,
            'frozen_29_mapping_lock': current_lock(upstream / 'delivery' / oldentry['mapping_path']),
            'frozen_29_producer_lock': current_lock(upstream / 'delivery' / oldentry['producer_path']),
            'frozen_29_producer_task_id': request['task_id'], 'frozen_29_producer_has_issued_receipt': False,
            'frozen_29_subject_sha256': oldP['subject_sha256'],
            'final_subject_sha256': p.chinese_alignment_batch_subject_sha256(sids, rows),
            'formal_to_final_scope_payload_changes': changes_payload(formalrows),
            'candidate29_to_final_scope_payload_changes': changes_payload(rows29),
            'candidate29_to_final_scope_input_differences': inputdiff,
            'new_two_question_issue_scope_links': [r for r in links[-2:] if r['scope_id'] in sids],
            'six_question_historical_note_edits': [r for r in edits if r['scope_id'] in sids],
            'bounded_authority_groups_inherited': oldmap['bounded_authority_groups'],
            'authority_path': f'{SUPPORT}/authority-inheritance.json',
            'inherited_scope_ids_identical_to_29': [sid for sid in sids if rows[sid] == rows29[sid]],
            'successor_producer_path': rel, 'producer_receipt_id_reserved': rid,
            'supersedes_unissued_29_proposal_only': oldentry['producer_path'],
            'final_producer_task_id': None, 'no_new_full_scope_reading': True, 'formal_acceptance': False})
        doc = {'schema_version': 1, 'dossier_type': 'm1-alignment-batch', 'stage': 'M1', 'batch_id': bid,
               'input_manifest_sha256': p.canonical_payload_sha256(manifest), 'subject_sha256': mapping['final_subject_sha256'],
               'scope_records': [{'scope_id': sid, 'scope_subject_sha256': p.governed_subject_sha256(rows[sid], exclude_status=False),
                   'source_critical_sha256': rows[sid]['source_critical_sha256'], 'review_status': rows[sid]['review_status'],
                   'issue_ids': list(filter(None, rows[sid]['issue_ids'].split(';'))), 'notes': rows[sid]['notes']} for sid in sids],
               'inheritance': {'mapping_path': maprel, 'mapping_sha256': h.sha(h.jb(mapping)),
                   'original_responsibility_unchanged': True, 'review_chain_pending': True,
                   'new_work': '冻结29包另立最终30组合；仅加两问已裁处置与机械锁，旧全文判断按原链继承。'}}
        h.put(out / 'delivery' / maprel, h.jb(mapping))
        h.put(out / 'delivery' / rel, h.jb(doc))
        h.put(iso / rel, h.jb(doc))
        newreceipts.append({'receipt_id': rid, 'task_id': '', 'role': 'producer', 'stage': 'M1', 'scope_id': bid,
            'input_sha256': doc['input_manifest_sha256'], 'output_path': rel, 'output_sha256': h.sha(h.jb(doc)),
            'review_of_receipt_id': '', 'context_policy': 'full-context', 'status': 'completed', 'created_at': timestamp,
            'notes': '最终30组合生产；替代未发行29P提案；宿主仅以本次真实thread.started绑定后发行；不替代原文学责任。'})
        index.append({'batch_id': bid, 'scope_ids': sids, 'mapping_path': maprel, 'mapping_sha256': h.sha(h.jb(mapping)),
                      'producer_path': rel, 'producer_sha256': h.sha(h.jb(doc)),
                      'candidate_manifest_sha256': doc['input_manifest_sha256'], 'candidate_subject_sha256': doc['subject_sha256'],
                      'original_receipt_ids': oldentry['original_receipt_ids']})
        names = lambda xs: '、'.join(x['scope_id'] for x in xs) or '无'
        nav.append(f'| [{bid}](delivery/{maprel}) | {names(mapping["formal_to_final_scope_payload_changes"])} | {names(mapping["candidate29_to_final_scope_payload_changes"])} | {names(inputdiff)} |')
    assert len(index) == 182 and len({sid for e in index for sid in e['scope_ids']}) == sum(len(e['scope_ids']) for e in index) == 2093
    h.put(out / 'batch-index.json', h.jb(index))
    h.put(out / 'batch-map.md', ('\n'.join(nav) + '\n').encode('utf-8'))
    h.put(out / 'candidate-producer-receipts.unbound.tsv', h.tsv(header, newreceipts))
    h.put(out / 'scope-payload-projection.json', h.jb([rows[s['scope_id']] for s in scopes]))
    h.put(out / 'table-note-diff.json', h.jb(edits))
    # Reuse the already-reviewed exact reversible lifecycle mechanism, replacing
    # the unissued P tail with this final package's actual P byte locks only.
    transition = h.load(upstream / 'registry-transition-P-only.json')
    transition['appended_raw_lines'] = h.tsv(header, newreceipts).decode('utf-8').splitlines(keepends=True)[1:]
    lifelines = {r['line_index']: r['after_raw_line'] for r in transition['lifecycle_changes']}
    registry_candidate = ''.join([lifelines.get(i, line) for i, line in enumerate(transition['before_raw_lines'])]
                                 + transition['appended_raw_lines']).encode('utf-8')
    transition['after_sha256'] = h.sha(registry_candidate)
    transition['unissued_29_proposal_replaced_without_registry_lifecycle'] = True
    assert h.restore_p_candidate(registry_candidate, transition) == registry
    h.put(out / 'registry-with-P.unbound.tsv', registry_candidate)
    h.put(out / 'registry-transition-P-only.json', h.jb(transition))
    h.put(out / 'lifecycle-proposal.json', (upstream / 'lifecycle-proposal.json').read_bytes())
    verification = {**previous, 'candidate_critical_sha256': critical, 'frozen_29_critical_sha256': critical29,
        'changed_paragraph_count': len(changes), 'unchanged_paragraph_count': len(corpus.paragraphs) - len(changes),
        'new_patch_application_logs': len(log), 'candidate_log_sha256': p.canonical_payload_sha256(log),
        'new_patch_log': log, 'paragraph_changes': changes, 'candidate29_to_final_changes': delta29,
        'new_unresolvable_scopes': previous['new_unresolvable_scopes'] + ['SU-001024'],
        'patch_record_count': len(patches['patches']), 'new_issue_count_vs_formal': len(issues) - len(h.table(ROOT / 'data/editorial/issues.tsv')[1]),
        'all_29_paragraph_results_exactly_preserved': True, 'six_historical_notes_only': edits,
        'two_question_boundaries_verified': {'shengzu': SHENGZU, 'tiejian': TIEJIAN}}
    h.put(out / 'source-verification.json', h.jb(verification))
    with mock.patch.object(p, 'chinese_alignment_scopes', return_value=scopes), mock.patch.object(p, 'chinese_alignment_scope_evidence', return_value=ev):
        report = p.validate_chinese_alignment(corpus)
    h.put(out / 'm1-before-successor-chain-qa.json', h.jb(report))
    # Staleness is a diagnostic, never M2 promotion or a recovery compatibility layer.
    m2 = p.validate_nomenclature(corpus, critical)
    h.put(out / 'm2-stale-diagnostic.json', h.jb(m2))
    oldm2 = h.load(ROOT / 'build/reports/nomenclature-qa.json')
    m229 = h.load(h.STAGE / 'build/reports/nomenclature-qa.json')
    h.put(out / 'm2-source-impact.json', h.jb({'formal_acceptance': False, 'M2_passed': False,
        'old_snapshot_and_incident_inputs_unchanged': True, 'no_new_compatibility_layer': True,
        'old_report_lock': current_lock(ROOT / 'build/reports/nomenclature-qa.json'),
        'frozen29_report_lock': current_lock(h.STAGE / 'build/reports/nomenclature-qa.json'),
        'old_error_count': len(oldm2['errors']), 'candidate29_error_count': len(m229['errors']), 'final_error_count': len(m2['errors']),
        'old_projection_sha256': oldm2['chinese_projection_sha256'], 'candidate29_projection_sha256': m229['chinese_projection_sha256'],
        'final_projection_sha256': m2['chinese_projection_sha256'],
        'added_vs29': sorted(set(m2['errors']) - set(m229['errors'])), 'removed_vs29': sorted(set(m229['errors']) - set(m2['errors']))}))
    summary = {'new_P_payload_count': 182, 'scope_total': 2093, 'C_A_artifacts_generated': 0, 'signed_receipts_generated': 0,
        'projected_status_counts': dict(Counter(r['review_status'] for r in rows.values())),
        'final_critical_sha256': critical, 'changed_paragraph_count': len(changes), 'unchanged_paragraph_count': len(corpus.paragraphs) - len(changes),
        'patch_records': len(patches['patches']), 'patch_application_logs': len(log), 'new_issues': verification['new_issue_count_vs_formal'],
        'formal_to_final_payload_changed_batches': sum(bool(h.load(out / 'delivery' / e['mapping_path'])['formal_to_final_scope_payload_changes']) for e in index),
        'candidate29_to_final_payload_changed_batches': sum(bool(h.load(out / 'delivery' / e['mapping_path'])['candidate29_to_final_scope_payload_changes']) for e in index),
        'M1_QA_valid_before_new_chain': report['valid'], 'M1_QA_error_count_before_new_chain': len(report['errors']),
        'M2_valid': m2['valid'], 'M2_QA_error_count': len(m2['errors']), 'formal_M1_acceptance': False}
    h.put(out / 'verification.json', h.jb(summary))
    merge = [{'path': f'data/editorial/{name}', 'before': current_lock(ROOT / 'data/editorial' / name),
              'after': h.lock(iso / 'data/editorial' / name, f'data/editorial/{name}'), 'source': f'isolated/data/editorial/{name}'}
             for name in ['patches.json', 'issues.tsv', 'issue-scopes.tsv']]
    for file in sorted((out / 'delivery').rglob('*')):
        if file.is_file():
            rel = file.relative_to(out / 'delivery').as_posix()
            assert not (ROOT / rel).exists(), rel
            merge.append({'path': rel, 'before': None, 'after': h.lock(file, rel), 'source': 'delivery/' + rel})
    h.put(out / 'merge-file-set.json', h.jb({'formal_acceptance': False, 'ready_bytes': merge,
        'unchanged_M0_and_guard_inherited': h.load(out / 'guard-program-locks.json'),
        'after_actual_CA_required': ['364 real C/A payloads and receipts', 'host binding of this execution for 182P',
            'exact signed registry tail plus declared lifecycle changes', 'standard m1-assemble, build, and actual M1 five gate locks'],
        'M2_recovery_or_stage_promotion_not_part_of_this_delivery': True}))
    h.put(out / 'input-locks.json', h.jb({'upstream_frozen_list': current_lock(PRIOR / 'frozen-files.json'),
        'upstream_frozen_file_count_verified': len(frozen['files']), 'two_chain': chain_locks,
        'formal': upstream_locks['formal'], 'shared': upstream_locks['shared'],
        'copied_isolation_inputs_before_local_changes': [h.lock(upstream / 'isolated' / rel, rel) for rel in sorted(selected)],
        'completion_recheck': 'pending independent final mechanical check; no final acceptance'}))
    print(json.dumps(summary, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
