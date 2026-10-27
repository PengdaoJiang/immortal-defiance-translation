"""Produce this fixed 29-paragraph M1 carryover, writing only a fresh job subdir.

No C/A artifacts or signatures are emitted. Identity is bound by the host later.
The standard pipeline owns corpus, manifest, subject and M1 validation functions.
"""
from __future__ import annotations

import argparse
import copy
import csv
import difflib
import hashlib
import importlib.util
import io
import itertools
import json
import re
import sys
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
STAGE = ROOT / 'build/staging/m1-source-merge-20261003-a'
P25 = 'build/cli-construction/resume-sol-20261003-a/job-04/merge-proposal.json'
P6 = 'build/cli-construction/resume-m0-six-technical-20261003-a/job-02/merge-proposal.json'
TAG = 'r1-source-merge-29-20261003'
SUPPORT = f'data/alignment/carryover/{TAG}'
EXPECTED = {
    'build/zh-critical.txt': '35F024FBF4BE06768A0AB8982E62BD2B9B78265DDE7B99D95F74680E78EB4B99',
    'scripts/novel_pipeline.py': 'A1739282AB944BF41B952A364F7825D32D758F4E5F83B318055E503670E512D4',
    'data/editorial/patches.json': '6F5A9CF3A831212BEE590684309E9520D91F63397A1C73B7B7A58A03A329A197',
    'data/editorial/issues.tsv': '1EF643D44DB29D2C8A85AEDA15424F3983C367CA5664D2BF31EBB2FA578549E9',
    'data/editorial/issue-scopes.tsv': '524F13D318EFDB588BCAB0AE10D151E8F9585A3DE544D00B7CCE075159CC0A4F',
}
REGISTRY_SHA = '6F45242A8EF62D30E163EB40056C0359103D5650511616FD9F3E69E371858CEB'
OLD_CRITICAL = 'AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46'
REFRESH = None


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def lock(path, relative):
    data = path.read_bytes()
    return {'path': relative, 'length': len(data), 'sha256': sha(data)}


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def jb(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def put(path, data):
    path.resolve().relative_to(JOB)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and REFRESH is not None:
        rel = path.resolve().relative_to(REFRESH).as_posix()
        if path.read_bytes() == data:
            return
        assert (rel.startswith('delivery/') or rel.startswith('isolated/data/alignment/batches/')
                or rel == 'isolated/scripts/novel_pipeline.py' or '/' not in rel), rel
        path.write_bytes(data)
        return
    with path.open('xb') as f:
        f.write(data)


def table(path):
    with path.open(encoding='utf-8', newline='') as f:
        r = csv.DictReader(f, delimiter='\t')
        return list(r.fieldnames), list(r)


def tsv(header, rows):
    f = io.StringIO(newline='')
    w = csv.DictWriter(f, fieldnames=header, delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode('utf-8')


def pointer(value, path):
    for key in path.strip('/').split('/'):
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def patch_pipeline(data):
    text = data.decode('utf-8')
    before = '''    """Validate the three M1 artifacts against their own governed scope evidence.

    Older dossiers locked whole editorial files into ``input_manifest_sha256``.
    A change concerning another batch therefore changed that opaque manifest even
    when every scope, adjacent hand-off, issue link, patch result, and disposition
    in this batch remained byte-identical.  The scope records below are the
    authoritative staleness boundary: a legacy manifest may remain historical,
    but it must still equal its producer receipt and every governed scope field
    must match the current corpus and ledger rows.
    """'''
    after = '''    """Validate M1 artifacts against the current governed scopes and input manifest.

    The existing contract locks global editorial ledgers, ordered scopes,
    neighboring source hashes, paragraph hashes, and patch IDs. Historical
    manifests remain evidence; a current chain must bind the recomputed manifest.
    """'''
    old = '''        # A current manifest match is the ordinary case.  A legacy mismatch is
        # accepted only through the exhaustive per-scope comparisons below;
        # any relevant critical text, status, issue link, or scope subject drift
        # still fails those comparisons and therefore invalidates the chain.
'''
    new = '''        if producer_input != input_manifest_sha256:
            errors.append(
                "M1 producer dossier input_manifest_sha256 must equal the current M1 manifest"
            )
        if producer_receipt.get("input_sha256") != input_manifest_sha256:
            errors.append(
                "M1 producer receipt input_sha256 must equal the current M1 manifest"
            )
'''
    nl = '\r\n' if b'\r\n' in data else '\n'
    normalized = text.replace('\r\n', '\n')
    assert normalized.count(before) == normalized.count(old) == 1
    normalized = normalized.replace(before, after).replace(old, new)
    return normalized.replace('\n', nl).encode('utf-8')


def import_pipeline(root):
    sys.path.insert(0, str(root / 'scripts'))
    spec = importlib.util.spec_from_file_location('carry_pipeline', root / 'scripts/novel_pipeline.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def restore_p_candidate(data, transition):
    """Reverse only the declared P-only candidate, with exact raw byte locks."""
    assert sha(data) == transition['after_sha256']
    lines = data.splitlines(keepends=True)
    old = transition['before_raw_lines']
    appended = transition['appended_raw_lines']
    assert lines[len(old):] == [s.encode('utf-8') for s in appended]
    changes = {x['line_index']: x for x in transition['lifecycle_changes']}
    restored = []
    for i, current in enumerate(lines[:len(old)]):
        if i in changes:
            c = changes[i]
            assert current.decode('utf-8') == c['after_raw_line']
            a = current.decode('utf-8').rstrip('\r\n').split('\t')
            b = c['before_raw_line'].rstrip('\r\n').split('\t')
            assert all(a[j] == b[j] for j in range(13) if j not in (10, 12))
            restored.append(c['before_raw_line'].encode('utf-8'))
        else:
            assert current.decode('utf-8') == old[i]
            restored.append(current)
    result = b''.join(restored)
    assert len(result) == transition['before_length'] and sha(result) == REGISTRY_SHA
    return result


def main():
    global REFRESH
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=JOB / 'package')
    parser.add_argument('--refresh-unfrozen', action='store_true', help='update only this job unsubmitted drafts; refuse freeze marker')
    args = parser.parse_args()
    out = args.output_dir.resolve()
    out.relative_to(JOB)
    if args.refresh_unfrozen:
        assert out == JOB/'package' and not (JOB/'frozen-files.json').exists()
        REFRESH=out
    else:
        assert not out.exists(), 'fresh output directory required'
    iso = out / 'isolated'
    proposal, six = load(ROOT / P25), load(ROOT / P6)
    for rel, expected in EXPECTED.items():
        assert sha((STAGE / rel).read_bytes()) == expected, rel
    assert sha((ROOT / 'build/zh-critical.txt').read_bytes()) == OLD_CRITICAL
    registry = (ROOT / 'data/governance/task-receipts.tsv').read_bytes()
    assert sha(registry) == REGISTRY_SHA
    assert (STAGE / 'data/governance/task-receipts.tsv').read_bytes() == registry
    header, receipts = table(ROOT / 'data/governance/task-receipts.tsv')
    assert len(receipts) == 1737
    byid = {r['receipt_id']: r for r in receipts}
    inventory = proposal['active_m1_batch_dependency_inventory']
    assert len(inventory) == 182
    protected = {P25, P6, 'AGENTS.md', 'scripts/novel_pipeline.py', 'project.json',
                 'data/governance/task-receipts.tsv', 'data/alignment/zh-review.tsv',
                 'data/editorial/gate.json'}
    protected.update(x['path'] for x in proposal['prestate_files'] if (ROOT / x['path']).is_file())
    # Minimal M1 replica: direct tables/contracts and actual receipt outputs.
    selected = {'仙逆.txt', 'project.json', 'source-cleaning-log.md', 'AGENTS.md',
                'scripts/novel_pipeline.py', 'scripts/pipeline_governance.py', 'scripts/m2_recall_projection.py'}
    for directory in ['data/editorial', 'data/alignment', 'data/source', 'data/governance',
                      'data/nomenclature', 'data/termbase', 'data/research']:
        selected.update(p.relative_to(STAGE).as_posix() for p in (STAGE / directory).glob('*') if p.is_file())
    selected.update(p.relative_to(STAGE).as_posix() for p in (STAGE / 'data/governance/incidents').glob('*') if p.is_file())
    selected.update(r['output_path'] for r in receipts)
    authorities = []
    for a in proposal['authorities']:
        for artifact in a['artifacts']:
            assert lock(ROOT / artifact['path'], artifact['path']) == artifact
            protected.add(artifact['path'])
            selected.add(artifact['path'])
        d = load(ROOT / a['artifacts'][1]['path'])
        payload = {k: d[k] for k in ['proposals', 'evidence']} if a['payload_pointer'].startswith('/{') else pointer(d, a['payload_pointer'])
        canonical = sha(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))
        assert canonical == a['payload_canonical_sha256'], a['group']
        authorities.append({'group': a['group'], 'artifacts': a['artifacts'],
                            'original_task_ids_P_C_A': a['legacy_task_ids_locked_P_C_A'],
                            'accepted_component_pointer': a['payload_pointer'],
                            'accepted_component_sha256': canonical,
                            'adjudication_limits': {'path': a['artifacts'][3]['path'], 'sha256': a['artifacts'][3]['sha256']},
                            'new_literary_reading': False})
    prefix = 'data/nomenclature/discovery/r1-20261003-six-source-questions.'
    a6 = load(ROOT / (prefix + 'adjudication-diff.json'))
    assert sha((ROOT / (prefix + 'adjudication.md')).read_bytes()) == 'D0EB43D861C9E4CFBACAF6C8B37DB9BA9913AB9B646427E656A1649A2AACB74E'
    assert sha((ROOT / (prefix + 'adjudication-diff.json')).read_bytes()) == 'C8D5B887422FEAE5C1B591C9A62BD77759F10CC82F7F65CBBDF8F8B3986B678B'
    a6locks = []
    for suffix, digest in a6['input_locks'].items():
        rel = prefix + suffix
        assert sha((ROOT / rel).read_bytes()) == digest
        a6locks.append(lock(ROOT / rel, rel))
        protected.add(rel)
        selected.add(rel)
    for suffix in ['adjudication.md', 'adjudication-diff.json']:
        rel = prefix + suffix
        a6locks.append(lock(ROOT / rel, rel)); protected.add(rel); selected.add(rel)
    authorities.append({'group': 'r1-20261003-six-source-questions', 'artifacts': a6locks,
                        'original_task_ids_P_C_A': list(six['literary_authority'].values())[:3],
                        'accepted_component_pointer': '/decisions',
                        'accepted_component_sha256': sha(json.dumps(a6['decisions'], ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')),
                        'new_literary_reading': False, 'decisions': six['decisions']})
    protected.update(r['output_path'] for r in receipts)
    protected_locks = {rel: lock(ROOT / rel, rel) for rel in sorted(protected)}
    selected_paths = {rel: (STAGE / rel if (STAGE / rel).is_file() else ROOT / rel) for rel in selected}
    stage_locks = {rel: lock(STAGE / rel, rel) for rel in sorted(selected) if (STAGE / rel).is_file()}
    for rel, path in selected_paths.items():
        if path.parent != STAGE and path.is_relative_to(ROOT) and not path.is_relative_to(STAGE):
            assert rel in protected_locks, f'undeclared fallback input: {rel}'
    for rel in sorted(selected):
        put(iso / rel, selected_paths[rel].read_bytes())
    put(out / 'prestate/registry.tsv', registry)
    for rel in ['tests/test_chinese_alignment.py', 'tests/receipt_helpers.py']:
        put(iso / rel, (ROOT / rel).read_bytes())
    code = (STAGE / 'scripts/novel_pipeline.py').read_bytes()
    patched = patch_pipeline(code)
    # This is our private, unsubmitted draft; only the isolated copy is modified.
    (iso / 'scripts/novel_pipeline.py').write_bytes(patched)
    diff = ''.join(difflib.unified_diff(code.decode('utf-8').replace('\r\n','\n').splitlines(True),
                                     patched.decode('utf-8').replace('\r\n','\n').splitlines(True),
                                     fromfile='a/scripts/novel_pipeline.py', tofile='b/scripts/novel_pipeline.py'))
    put(out / 'current-manifest-guard.patch', diff.encode('utf-8'))
    put(out / 'guard-program-locks.json', jb({'base': EXPECTED['scripts/novel_pipeline.py'],
        'result': sha(patched), 'M0_fixed_four_files_unchanged_except_this_separate_pipeline_guard': True}))
    p = import_pipeline(iso)
    print('isolation copied; loading formal and candidate corpus', flush=True)
    with mock.patch.object(p, 'ROOT', ROOT), mock.patch.object(p, 'CONFIG_PATH', ROOT / 'project.json'):
        old_config, _, old_lines, old_records, old_corpus, old_sha = p._current_corpus_for_assembly()
        _, old_log = p.apply_patches(old_lines, old_config)
    config, _, lines, records, corpus, critical_sha = p._current_corpus_for_assembly()
    _, new_log = p.apply_patches(lines, config)
    assert old_sha == OLD_CRITICAL and critical_sha == EXPECTED['build/zh-critical.txt']
    assert lines == old_lines
    old_patch = load(ROOT / 'data/editorial/patches.json')
    new_patch = load(iso / 'data/editorial/patches.json')
    assert len(old_patch['patches']) == 370 and len(new_patch['patches']) == 399
    assert new_patch['patches'][:370] == old_patch['patches']
    assert {x['patch_id']: x for x in old_log} == {x['patch_id']: x for x in new_log if x['patch_id'] in {v['patch_id'] for v in old_log}}
    old_scopes, scopes = p.chinese_alignment_scopes(old_corpus), p.chinese_alignment_scopes(corpus)
    old_ev, ev = p.chinese_alignment_scope_evidence(old_corpus), p.chinese_alignment_scope_evidence(corpus)
    old_batches, batches = p.chinese_alignment_batches(old_corpus), p.chinese_alignment_batches(corpus)
    assert batches == old_batches
    assert [b['batch_id'] for b in batches] == [b['batch_id'] for b in inventory]
    assert len(scopes) == 2093
    assert [s['scope_id'] for s in scopes] == [s['scope_id'] for s in old_scopes]
    assert len({s for b in batches for s in b['scope_ids']}) == sum(len(b['scope_ids']) for b in batches) == 2093
    assert old_corpus.volumes == corpus.volumes and old_corpus.paratext_paragraphs == corpus.paratext_paragraphs
    para_changes = []
    paragraph_fields = set(asdict(corpus.paragraphs[0]))
    old_patch_ids = {v['patch_id'] for v in old_patch['patches']}
    for old, new in itertools.zip_longest(old_corpus.paragraphs, corpus.paragraphs):
        assert old is not None and new is not None
        a, b = asdict(old), asdict(new)
        fields = {k for k in paragraph_fields if a[k] != b[k]}
        assert fields <= {'zh_critical','critical_sha256','patch_ids'}, (old.paragraph_id, fields)
        assert old.patch_ids == [x for x in new.patch_ids if x in old_patch_ids]
        if fields:
            para_changes.append({'paragraph_id': old.paragraph_id, 'source_line': old.source_line,
                                 'before': a, 'after': b})
    for old, new in zip(old_corpus.units, corpus.units, strict=True):
        a,b=asdict(old),asdict(new)
        assert {k for k in a if a[k]!=b[k]} <= {'critical_sha256','character_count'}
    expected_changes = {x['paragraph_id']: (x['before_sha256'], x['after_sha256']) for x in proposal['exact_line_operations']}
    expected_changes.update({d['anchor']: (d['baseline_line_sha256'], d['replacement_line_sha256']) for d in six['decisions'] if d['patch_id']})
    assert {x['paragraph_id']: (x['before']['critical_sha256'],x['after']['critical_sha256']) for x in para_changes} == expected_changes
    assert len(para_changes) == 29
    oldpara = {x.paragraph_id: x for x in old_corpus.paragraphs}
    newpara = {x.paragraph_id: x for x in corpus.paragraphs}
    for anchor, patch_ids in {'SU-000988-P0013':['PATCH-GLOBAL-0001'], 'SU-000988-P0016':['PATCH-GLOBAL-0111'],
                             'SU-000988-P0037':['PATCH-GLOBAL-0001'], 'SU-001056-P0031':['PATCH-GLOBAL-0186'],
                             'SU-000974-P0036':['PATCH-GLOBAL-0100']}.items():
        assert oldpara[anchor] == newpara[anchor] and newpara[anchor].patch_ids == patch_ids
    assert next(x for x in corpus.units if x.source_unit_id == 'SU-000962').patch_ids == ['PATCH-NUM-0005']
    ah, old_rows_list = table(ROOT / 'data/alignment/zh-review.tsv')
    old_rows = {r['scope_id']: r for r in old_rows_list}
    rows = copy.deepcopy(old_rows)
    _, issues_list = table(iso / 'data/editorial/issues.tsv')
    issues = {r['issue_id']: r for r in issues_list}
    _, links = table(iso / 'data/editorial/issue-scopes.tsv')
    new_links = [r for r in links if r['issue_id'].startswith('ISSUE-M1-R1-')]
    _, before_links = table(ROOT / 'data/editorial/issue-scopes.tsv')
    assert links[:len(before_links)] == before_links and len(new_links) == len(links)-len(before_links)
    _, old_issues = table(ROOT / 'data/editorial/issues.tsv')
    assert issues_list[:len(old_issues)] == old_issues and len(issues_list)-len(old_issues)==19
    byscope = {s['scope_id']: s for s in scopes}
    groups_by_issue = {x['suggested_issue_id_not_assigned']: x['authority_group'] for x in proposal['issue_registration_proposals']}
    groups_by_issue.update({d['issue_id']: 'r1-20261003-six-source-questions' for d in six['decisions']})
    for sid, row in rows.items():
        row['source_critical_sha256'] = byscope[sid]['source_critical_sha256']
        local = [l for l in new_links if l['scope_id']==sid and l['relation']!='review-context']
        if not local:
            continue
        unresolved = [l['issue_id'] for l in local if l['relation']=='unresolved-source-condition']
        repaired = [l['issue_id'] for l in local if l['relation']=='repair-applied']
        old_ids = [x for x in row['issue_ids'].split(';') if x]
        if unresolved:
            assert all(issues[x]['status']=='accepted' for x in unresolved)
            row['review_status']='unresolvable'
            old_ids=[x for x in old_ids if (x,sid,'unresolved-source-condition') in {(l['issue_id'],l['scope_id'],l['relation']) for l in links}]
            row['issue_ids']=';'.join(dict.fromkeys(old_ids+unresolved))
        else:
            # Existing full-scope judgment inherited; repair implementation is
            # subject to the new mechanical C/A, not a claim of new full reading.
            row['issue_ids']=';'.join(dict.fromkeys(old_ids+repaired))
        row['notes']='原scope札记（历史）：' + old_rows[sid]['notes'] + ' 本次承接：' + '；'.join(
            f"{x}：{issues[x]['proposal']}" for x in repaired+unresolved)
    new_unresolved = sorted(sid for sid,r in rows.items() if r['review_status']=='unresolvable' and old_rows[sid]['review_status']!='unresolvable')
    assert new_unresolved==['SU-000949','SU-000951','SU-001006','SU-001008','SU-001056','SU-001086']
    put(out / 'delivery' / SUPPORT / 'authority-inheritance.json', jb({'authorities':authorities,
        'new_discoveries_1024_1029': 'outside this package; no resolution claimed', 'formal_acceptance':False}))
    # Preserve all declared paragraph dependencies without rediscovering meaning.
    anchor_ids=set()
    for a in proposal['authorities']:
        d=load(ROOT/a['artifacts'][1]['path'])
        for hit in re.findall(r'SU-\d{6}-P\d{4}', json.dumps(d,ensure_ascii=False)):
            anchor_ids.add(hit)
    for hit in re.findall(r'SU-\d{6}-P\d{4}', json.dumps(a6,ensure_ascii=False)):
        anchor_ids.add(hit)
    anchor_map=[]
    for pid in sorted(anchor_ids):
        assert pid in oldpara and pid in newpara, pid
        a,b=oldpara[pid],newpara[pid]
        anchor_map.append({'paragraph_id':pid,'source_line':a.source_line,'old_critical_sha256':a.critical_sha256,
                           'new_critical_sha256':b.critical_sha256,'old_patch_ids':a.patch_ids,'new_patch_ids':b.patch_ids,
                           'migration': 'changed-in-declared-29' if a!=b else 'unchanged-inherited',
                           'no_new_literary_reading':True})
    put(out/'delivery'/SUPPORT/'declared-anchor-migration.json', jb(anchor_map))
    put(out/'source-verification.json',jb({'baseline_sha256':sha((iso/'仙逆.txt').read_bytes()),
        'old_critical_sha256':old_sha,'candidate_critical_sha256':critical_sha,'changed_paragraph_count':29,
        'unchanged_paragraph_count':len(corpus.paragraphs)-29,'paragraph_ids_order_boundaries_diplomatic_preserved':True,
        'all_source_unit_heading_boundary_ownership_preserved':True,'old_patch_records_preserved':370,
        'old_patch_application_logs_preserved':len(old_log),'new_patch_application_logs':len(new_log),
        'old_log_sha256':p.canonical_payload_sha256(old_log),'candidate_log_sha256':p.canonical_payload_sha256(new_log),
        'old_patch_log':old_log,'new_patch_log':new_log,'paragraph_changes':para_changes,'new_unresolvable_scopes':new_unresolved}))
    mappings=[]; p_receipts=[]; lifecycle=[]; newpaths=[]
    timestamp=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    for index,(batch,prior) in enumerate(zip(batches,inventory,strict=True)):
        bid=batch['batch_id']; sids=batch['scope_ids']
        assert sids==prior['scope_ids']
        ids=prior['active_receipt_ids_P_C_A']
        chain=[byid[x] for x in ids]
        assert chain[1]['review_of_receipt_id']==ids[0] and chain[2]['review_of_receipt_id']==ids[1]
        assert len({r['task_id'] for r in chain})==3
        oldP=load(ROOT/chain[0]['output_path'])
        assert oldP['subject_sha256']==prior['legacy_subject_sha256']==p.chinese_alignment_batch_subject_sha256(sids,old_rows)
        assert oldP['input_manifest_sha256']==prior['legacy_locked_input_sha256']==chain[0]['input_sha256']
        original_locks=[lock(ROOT/r['output_path'],r['output_path']) for r in chain]
        assert all(l['sha256']==r['output_sha256'] for l,r in zip(original_locks,chain,strict=True))
        with mock.patch.object(p,'ROOT',ROOT), mock.patch.object(p,'chinese_alignment_scopes',return_value=old_scopes), mock.patch.object(p,'chinese_alignment_scope_evidence',return_value=old_ev):
            old_manifest=p.chinese_alignment_batch_input_manifest(old_corpus,batch)
        with mock.patch.object(p,'chinese_alignment_scopes',return_value=scopes), mock.patch.object(p,'chinese_alignment_scope_evidence',return_value=ev):
            manifest=p.chinese_alignment_batch_input_manifest(corpus,batch)
        assert p.canonical_payload_sha256(old_manifest)==prior['actual_premerge_input_manifest_sha256']
        for label,obj in [('actual-formal-prestate',old_manifest),('candidate-29',manifest)]:
            put(out/'delivery'/SUPPORT/f'manifests/{bid}.{label}.json',jb(obj))
        history=oldP.get('input_manifest')
        historical_manifest={'availability':'missing-body-in-locked-producer','sha256':chain[0]['input_sha256'],
                             'not_reconstructed_from_today':True}
        if history is not None:
            assert p.canonical_payload_sha256(history)==chain[0]['input_sha256']
            historical_manifest={'availability':'present-in-locked-producer','sha256':chain[0]['input_sha256'],'body':history}
        changes=[]
        for sid in sids:
            fields={k:{'before':old_rows[sid][k],'after':rows[sid][k]} for k in ah if k not in p.SUBJECT_EXCLUDED_KEYS and old_rows[sid][k]!=rows[sid][k]}
            if fields:changes.append({'scope_id':sid,'fields':fields})
        input_diffs=[]
        for a,b in zip(old_manifest['scope_inputs'],manifest['scope_inputs'],strict=True):
            fields=[k for k in a if a[k]!=b[k]]
            if fields:input_diffs.append({'scope_id':a['scope_id'],'changed_fields':fields,
                'changed_paragraph_ids':[y['paragraph_id'] for x,y in zip(a['paragraphs'],b['paragraphs'],strict=True) if x!=y]})
        rid=f'RCP-20261003-{4000+index:04d}'
        assert rid not in byid
        path=f'data/alignment/batches/{bid}.{TAG}.production.json'
        mapped=f'{SUPPORT}/batches/{bid}.json'
        relevant_links=[l for l in new_links if l['scope_id'] in sids]
        mapping={'batch_id':bid,'scope_ids':sids,'original_chain_receipts_P_C_A':chain,'original_output_locks_P_C_A':original_locks,
                 'original_subject_sha256':oldP['subject_sha256'],'original_manifest':historical_manifest,
                 'actual_formal_prestate_manifest':f'{SUPPORT}/manifests/{bid}.actual-formal-prestate.json',
                 'actual_formal_prestate_manifest_sha256':p.canonical_payload_sha256(old_manifest),
                 'candidate_29_manifest':f'{SUPPORT}/manifests/{bid}.candidate-29.json',
                 'candidate_29_manifest_sha256':p.canonical_payload_sha256(manifest),
                 'candidate_subject_sha256':p.chinese_alignment_batch_subject_sha256(sids,rows),
                 'global_ledger_changes':[{'path':a['path'],'before_sha256':a['sha256'],'after_sha256':b['sha256']} for a,b in zip(old_manifest['locked_inputs'],manifest['locked_inputs'],strict=True) if a!=b],
                 'scope_payload_changes':changes,'scope_input_differences':input_diffs,'new_issue_scope_links':relevant_links,
                 'bounded_authority_groups':sorted({groups_by_issue[l['issue_id']] for l in relevant_links}),
                 'inherited_scope_ids_with_identical_governed_payload':[sid for sid in sids if p.governed_subject_payload(rows[sid],exclude_status=False)==p.governed_subject_payload(old_rows[sid],exclude_status=False)],
                 'no_new_full_scope_reading':True,'producer_receipt_id_reserved':rid,'successor_producer_path':path,
                 'counter_review_task_id':None,'adjudicator_task_id':None,'formal_acceptance':False}
        document={'schema_version':1,'dossier_type':'m1-alignment-batch','stage':'M1','batch_id':bid,
                  'input_manifest_sha256':mapping['candidate_29_manifest_sha256'],
                  'subject_sha256':mapping['candidate_subject_sha256'],
                  'scope_records':[{'scope_id':sid,'scope_subject_sha256':p.governed_subject_sha256(rows[sid],exclude_status=False),
                     'source_critical_sha256':rows[sid]['source_critical_sha256'],'review_status':rows[sid]['review_status'],
                     'issue_ids':[x for x in rows[sid]['issue_ids'].split(';') if x],'notes':rows[sid]['notes']} for sid in sids],
                  'inheritance':{'mapping_path':mapped,'mapping_sha256':sha(jb(mapping)),
                     'original_responsibility_unchanged':True,'new_work':'29段已裁修订的机械实施与依赖承接生产；未变判断继承原链，不倒署为本任务新通读。',
                     'review_chain_pending':True}}
        put(out/'delivery'/mapped,jb(mapping));put(out/'delivery'/path,jb(document))
        # One actual payload copy at its proposed repository-relative destination.
        put(iso/path,jb(document))
        p_receipts.append({'receipt_id':rid,'task_id':'','role':'producer','stage':'M1','scope_id':bid,
           'input_sha256':document['input_manifest_sha256'],'output_path':path,'output_sha256':sha(jb(document)),
           'review_of_receipt_id':'','context_policy':'full-context','status':'completed','created_at':timestamp,
           'notes':'本次29段修订机械承接；旧文学责任保全；task_id仅由宿主本次thread.started绑定后发行。'})
        for r in chain:
            lifecycle.append({'receipt_id':r['receipt_id'],'before_status':r['status'],'before_notes':r['notes'],
                  'after_status':'stale','after_notes':r['notes']+f' | Input dependency successor {rid}; original literary responsibility preserved.'})
        mappings.append(mapping);newpaths.append(path)
        if index%30==0:print(f'generated {index+1}/182 P payloads',flush=True)
    assert len(lifecycle)==546 and len({x['receipt_id'] for x in lifecycle})==546
    put(out/'batch-index.json',jb([{'batch_id':m['batch_id'],'scope_ids':m['scope_ids'],
        'mapping_path':f"{SUPPORT}/batches/{m['batch_id']}.json",'mapping_sha256':sha(jb(m)),
        'producer_path':r['output_path'],'producer_sha256':r['output_sha256'],'candidate_subject_sha256':m['candidate_subject_sha256'],
        'candidate_manifest_sha256':m['candidate_29_manifest_sha256'],'original_receipt_ids':[x['receipt_id'] for x in m['original_chain_receipts_P_C_A']]} for m,r in zip(mappings,p_receipts,strict=True)]))
    put(out/'candidate-producer-receipts.unbound.tsv',tsv(header,p_receipts))
    put(out/'lifecycle-proposal.json',jb(lifecycle))
    lc={x['receipt_id']:x for x in lifecycle}
    before_lines=registry.decode('utf-8').splitlines(keepends=True)
    after_lines=[];life_raw=[]
    for i,line in enumerate(before_lines):
        rid=line.split('\t',1)[0]
        if rid in lc:
            fields=line.rstrip('\r\n').split('\t');change=lc[rid]
            assert fields[10]==change['before_status'] and fields[12]==change['before_notes']
            fields[10],fields[12]=change['after_status'],change['after_notes']
            newline=line[len(line.rstrip('\r\n')):]
            after='\t'.join(fields)+newline
            life_raw.append({'line_index':i,'before_raw_line':line,'after_raw_line':after})
            after_lines.append(after)
        else:after_lines.append(line)
    appended=tsv(header,p_receipts).decode('utf-8').splitlines(keepends=True)[1:]
    p_only=''.join(after_lines+appended).encode('utf-8')
    transition={'status':'unbound-P-only-candidate-not-issuable','before_length':len(registry),'before_sha256':REGISTRY_SHA,
        'before_row_count':1737,'after_row_count':1919,'after_sha256':sha(p_only),'before_raw_lines':before_lines,
        'lifecycle_changes':life_raw,'appended_raw_lines':appended,'future_CA_rows':364,'full_chain_row_count_if_no_other_append':2283}
    assert restore_p_candidate(p_only,transition)==registry
    put(out/'registry-with-P.unbound.tsv',p_only);put(out/'registry-transition-P-only.json',jb(transition))
    projection=[p.governed_subject_payload(rows[s['scope_id']],exclude_status=False) for s in scopes]
    put(out/'scope-payload-projection.json',jb(projection))
    with mock.patch.object(p,'chinese_alignment_scopes',return_value=scopes), mock.patch.object(p,'chinese_alignment_scope_evidence',return_value=ev):
        report=p.validate_chinese_alignment(corpus)
    put(out/'m1-before-successor-chain-qa.json',jb(report))
    put(out/'verification.json',jb({'batch_total':182,'scope_total':2093,'new_P_payload_count':182,
        'C_A_artifacts_generated':0,'signed_receipts_generated':0,'old_P_C_A_lifecycle_proposals':546,
        'declared_anchor_count':len(anchor_map),'missing_historical_manifest_bodies':sum(m['original_manifest']['availability'].startswith('missing') for m in mappings),
        'batch_payload_changes':sum(bool(m['scope_payload_changes']) for m in mappings),
        'batch_scope_input_changes':sum(bool(m['scope_input_differences']) for m in mappings),
        'global_manifest_changes':sum(m['actual_formal_prestate_manifest_sha256']!=m['candidate_29_manifest_sha256'] for m in mappings),
        'changed_governed_scope_count':sum(len(m['scope_payload_changes']) for m in mappings),
        'projected_status_counts':dict(Counter(r['review_status'] for r in rows.values())),
        'exact_registry_reversal':True,'M1_QA_valid_before_new_chain':report['valid'],
        'M1_QA_error_count_before_new_chain':len(report['errors']),'M1_acceptance':False}))
    formal_merge=[{'path':rel,'before':lock(ROOT/rel,rel),'after':lock(iso/rel,rel),'source':f'isolated/{rel}'}
        for rel in ['data/editorial/patches.json','data/editorial/issues.tsv','data/editorial/issue-scopes.tsv']]
    formal_merge.extend({'path':path,'before':None,'after':lock(out/'delivery'/path,path),'source':f'delivery/{path}'}
                       for path in sorted(p.relative_to(out/'delivery').as_posix() for p in (out/'delivery').rglob('*') if p.is_file()))
    put(out/'merge-file-set.json',jb({'formal_acceptance':False,'immediate_copy_is_not_authorized_for_helper':True,
        'ready_bytes':formal_merge,'pipeline_guard_base':EXPECTED['scripts/novel_pipeline.py'],'pipeline_guard_result':sha(patched),
        'preserved_formal_prestate':protected_locks,'preserved_shared_candidate_inputs':stage_locks,
        'after_CA_required_files':['364 actual C/A JSON payloads and signed receipts','host-bound 182 P receipt rows',
            'exact complete registry tail + 546 declared lifecycle changes','standard m1-assemble generated data/alignment/zh-review.tsv',
            'fixed bounded recovery successor evidence for new source and registry','standard build outputs and actual M1 five-lock gate decision after QA'],
        'old_history_files_never_overwrite':True}))
    for rel,original in protected_locks.items():assert lock(ROOT/rel,rel)==original,rel
    for rel,original in stage_locks.items():assert lock(STAGE/rel,rel)==original,rel
    put(out/'input-locks.json',jb({'formal':protected_locks,'shared':stage_locks,'completion_recheck':'all equal'}))
    print(json.dumps(load(out/'verification.json'),ensure_ascii=False),flush=True)


if __name__=='__main__':
    main()
