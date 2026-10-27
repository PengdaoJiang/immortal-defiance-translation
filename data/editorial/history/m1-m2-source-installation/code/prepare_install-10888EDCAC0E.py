"""Root-only controlled M1 installation; exact frozen P/C/A, unchanged validators.

Default prepares and validates an isolated candidate. --install uses only that
locked plan, checks the unchanged prestate, and rolls back on verification error.
No literary decisions or new receipt identities are made here.
"""
from pathlib import Path
import csv
import io
import json
import sys
import argparse
from datetime import datetime, timezone

sys.dont_write_bytecode = True
ROOT = Path('.')
OUT = Path(__file__).resolve().parent
STAGE = OUT / 'candidate-root'
BASE = 'data/alignment/carryover/m3-thirty-20261011'
PJOB = ROOT / 'build/cli-construction/m1-approved-thirty-successor-20261011-dx/job-01'
CJOB = ROOT / 'build/cli-construction/m1-thirty-successor-counter-20261011-eb/job-01'
AJOB = ROOT / 'build/cli-construction/m3-rolling-source-title-org-closures-20261011-ee/job-01'
ISSUE_BASE = 'data/alignment/carryover/m3-thirty-issuefield-20261011'
IPJOB = ROOT / 'build/cli-construction/m1-one-batch-issuefield-successor-20261011-eh/job-01'
ICJOB = ROOT / 'build/cli-construction/m1-one-batch-issuefield-counter-20261011-ej/job-01'
IAJOB = ROOT / 'build/cli-construction/m1-one-batch-issuefield-adjudication-20261011-el/job-01'
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

PIPE = 'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A'
OLD_CRITICAL = 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
NEW_CRITICAL = 'D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A'
OLD_REG = '5DCE6C7B54644F84F6F428B317549E92C8652B0158B233AC29C53A74366C8FC9'
OLD_M2 = 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
OLD_PATCH = '7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA'
BASELINE = '0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3'

def sha(path):
    return p.sha256_bytes(path.read_bytes())

def require(path, digest):
    raw = path.read_bytes()
    assert p.sha256_bytes(raw) == digest, f'Lock drift: {path}'
    return raw

def js(path):
    return json.loads(path.read_text(encoding='utf-8'))

def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

def put(path, raw):
    path.resolve().relative_to(OUT.resolve())
    path.parent.mkdir(parents=True, exist_ok=True)
    p.atomic_write_bytes(path, raw)

def copy_equal(src, dst):
    raw = src.read_bytes()
    if dst.exists():
        assert dst.read_bytes() == raw, f'Mirror collision: {dst}'
    else:
        put(dst, raw)

def tsv(path):
    with path.open(encoding='utf-8', newline='') as f:
        r = csv.DictReader(f, delimiter='\t')
        return list(r.fieldnames), list(r)

def tsv_bytes(header, rows):
    s = io.StringIO(newline='')
    w = csv.DictWriter(s, fieldnames=header, delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return s.getvalue().encode('utf-8')

def remap_for_m1(root):
    # Workspace paths only; the validator functions and rules are unchanged.
    p.ROOT = root
    p.TASK_RECEIPTS_PATH = root / 'data/governance/task-receipts.tsv'
    p.ISSUE_SCOPES_PATH = root / 'data/editorial/issue-scopes.tsv'
    p.CHINESE_REVIEW_STATUS_PATH = root / 'data/alignment/zh-review.tsv'

def prepare(issue_adjudication_lock):
    assert not (OUT / 'install-plan.json').exists(), 'Frozen plan already exists'
    assert issue_adjudication_lock and len(issue_adjudication_lock) == 64
    for rel, digest in {
        'scripts/novel_pipeline.py': PIPE, '仙逆.txt': BASELINE,
        'data/editorial/patches.json': OLD_PATCH,
        'data/governance/task-receipts.tsv': OLD_REG,
        'build/zh-critical.txt': OLD_CRITICAL,
        'data/editorial/m2-chinese-nomenclature-snapshot.json': OLD_M2,
    }.items():
        require(ROOT / rel, digest)
    handoffs = [
        (PJOB, '5FF94ECA5E82A8B088A805052BB66DBF5E3787BCEA83AD13DFCF608406518786'),
        (CJOB, 'D658AF0C8E900BCFDCC31574B63819F80C764AEBAFFFDC007A180981F7B495F4'),
        (AJOB, '2DA1F11B0A59516BE27353CB4E49BF16F86FB35900A6CE94B5A4709243E76C21'),
        (IPJOB, '289A3E3D41EA2E41AC8D3B7C2A307E844B0627A4C8E28AEFD064EC517E8A0ECB'),
        (ICJOB, '25628B96F264B86458D390AF0F765E9FF936E80B4759E79DFA91EF1CB968684E'),
        (IAJOB, issue_adjudication_lock),
    ]
    archive_locks = {}
    for job, h in handoffs:
        doc = json.loads(require(job / 'handoff-locks.json', h))
        for ref in doc.get('output_locks', doc.get('outputs', [])):
            rel = ref['path']
            require(job / rel, ref['sha256'])
            if rel.startswith('data/alignment/'):
                require(ROOT / rel, ref['sha256'])
                archive_locks[rel] = ref['sha256']
                copy_equal(ROOT / rel, STAGE / rel)
    header, rows = tsv(ROOT / 'data/governance/task-receipts.tsv')
    original_rows = {r['receipt_id']: dict(r) for r in rows}
    suggestions = js(PJOB / BASE / 'future-superseded-suggestions.json')['suggestions']
    assert len(suggestions) == 546
    for s in suggestions:
        old = s['original_receipt']
        assert original_rows[old['receipt_id']] == old
    suggest = {s['original_receipt']['receipt_id']: s for s in suggestions}
    for r in rows:
        if r['receipt_id'] in suggest:
            r['status'] = 'superseded'
            r['notes'] += ' Replaced at root-controlled installation by the accepted m3-thirty-20261011 exact M1 successor; original identities, artifacts, inputs and edges preserved.'
    for job, name in [(PJOB, 'producer'), (CJOB, 'counter-review'), (AJOB, 'adjudication')]:
        rh, extra = tsv(job / BASE / f'{name}-receipts.candidate.tsv')
        assert rh == header and len(extra) == 182
        assert not (set(original_rows) & {r['receipt_id'] for r in extra})
        rows.extend(extra)
    assert len(rows) == len(original_rows) + 546
    # The already-frozen thirty-change chain remains traceable. Only its one
    # issue-field batch is superseded by the independently reviewed successor.
    replaced = {'RCP-20261011-1098', 'RCP-20261011-2098', 'RCP-20261011-3098'}
    found = set()
    for r in rows:
        if r['receipt_id'] in replaced:
            assert r['stage'] == 'M1' and r['scope_id'] == 'M1-V08-20'
            assert r['status'] in {'completed', 'accepted'}
            r['status'] = 'superseded'
            r['notes'] += ' Replaced by the exact m3-thirty-issuefield-20261011 chain; only SU-001103 issue_ids changes, source corrections and original literary responsibility retained.'
            found.add(r['receipt_id'])
    assert found == replaced
    issue_rows = []
    for job, name, rid in [(IPJOB, 'producer', '4001'), (ICJOB, 'counter-review', '4002'), (IAJOB, 'adjudication', '4003')]:
        rh, extra = tsv(job / ISSUE_BASE / f'{name}-receipts.candidate.tsv')
        assert rh == header and len(extra) == 1
        r = extra[0]
        assert r['receipt_id'] == f'RCP-20261011-{rid}'
        assert r['stage'] == 'M1' and r['scope_id'] == 'M1-V08-20'
        assert r['status'] == ('accepted' if name == 'adjudication' else 'completed')
        assert r['receipt_id'] not in {x['receipt_id'] for x in rows}
        rows.append(r)
        issue_rows.append(r)
    assert len({r['task_id'] for r in issue_rows}) == 3
    assert len(rows) == len(original_rows) + 549
    for r in rows:
        copy_equal(ROOT / r['output_path'], STAGE / r['output_path'])
    put(STAGE / 'data/governance/task-receipts.tsv', tsv_bytes(header, rows))
    for name in ['patches.json', 'issues.tsv', 'issue-scopes.tsv', 'typo-candidates.tsv']:
        copy_equal(PJOB / 'data/editorial' / name, STAGE / 'data/editorial' / name)
    copy_equal(ROOT / 'data/alignment/zh-review.tsv', STAGE / 'data/alignment/zh-review.tsv')
    config = p.load_config()
    _, _, lines, _ = p.read_and_validate_baseline(config)
    remap_for_m1(STAGE)
    records, patch_log = p.apply_patches(lines, config)
    corpus = p.segment_corpus(records, lines, config)
    critical = ('\r\n'.join(r.text for r in records) + '\r\n').encode('utf-8')
    assert p.sha256_bytes(critical) == NEW_CRITICAL
    assert len(patch_log) == 421
    registry = p.validate_task_receipts()
    assert registry['valid'], registry['errors']
    report = p.assemble_m1_alignment_ledger(corpus, output_path=STAGE / 'data/alignment/zh-review.tsv')
    assert report['valid'] and report['complete_for_translation'], report['errors']
    assert report['final_scope_count'] == 2093 and report['final_batch_count'] == 182
    remap_for_m1(ROOT)
    generated = ['build/zh-critical.txt'] + ['build/manifests/' + n for n in
        ['paragraphs.jsonl', 'paratext.jsonl', 'patch-log.jsonl', 'source-units.jsonl', 'volumes.jsonl']]
    for rel in generated:
        copy_equal(PJOB / rel, STAGE / rel)
    assert (STAGE / 'build/zh-critical.txt').read_bytes() == critical
    # Reopen only the dependent M2 version binding; preserve research history.
    m2rel = 'data/editorial/m2-chinese-nomenclature-snapshot.json'
    old_m2 = require(ROOT / m2rel, OLD_M2)
    m2 = json.loads(old_m2)
    assert m2['status'] == 'captured'
    m2['status'] = 'stale'
    m2['notes'] += ' Source-version binding reopened by root 01a0b8cd-4168-7bb2-a7fd-afa33b150d85 after the accepted thirty-change M1 successor (data/alignment/carryover/m3-thirty-20261011/adjudication.md). Prior Chinese research and finite screening retain their actual evidence and limits. Adopted local Chinese fields and 37 new organization inputs require their exact Chinese-only successor and independent formal P/C/A; no historical negative review is reopened.'
    stale = encoded(m2)
    history = {
        f'data/editorial/history/m2-chinese-nomenclature-snapshot-{OLD_M2}.json': old_m2,
        f'data/editorial/history/m2-chinese-nomenclature-snapshot-{p.sha256_bytes(stale)}.json': stale,
    }
    put(STAGE / m2rel, stale)
    for rel, raw in history.items():
        if (ROOT / rel).exists():
            assert (ROOT / rel).read_bytes() == raw
        put(STAGE / rel, raw)
    gate = js(ROOT / 'data/editorial/gate.json')
    assert gate['editorial_decisions']['full_text_alignment_completed']
    assert not gate['editorial_decisions']['english_naming_system_approved']
    gate['editorial_decisions']['chinese_nomenclature_research_completed'] = False
    for lock in gate['artifact_locks']['full_text_alignment_completed']:
        candidate = STAGE / lock['path']
        lock['sha256'] = sha(candidate if candidate.exists() else ROOT / lock['path'])
    put(STAGE / 'data/editorial/gate.json', encoded(gate))
    writes = ['data/editorial/patches.json', 'data/editorial/issues.tsv', 'data/editorial/issue-scopes.tsv',
        'data/alignment/zh-review.tsv', 'data/governance/task-receipts.tsv', 'data/editorial/gate.json', m2rel,
        *generated, *history]
    plan = {'root_task_id': '01a0b8cd-4168-7bb2-a7fd-afa33b150d85', 'prepared_at': datetime.now(timezone.utc).isoformat(),
        'formal_installation': False, 'critical_sha256': NEW_CRITICAL,
        'readable_A': {'path': BASE + '/adjudication.md', 'sha256': 'F0EDEA9AF128656B7980A9217FF680BDCFA6B6B24671DBFDAA964AEDDEE08C7B'},
        'issuefield_successor_A_handoff_sha256': issue_adjudication_lock,
        'issuefield_receipts': issue_rows,
        'source_validation': {'valid': report['valid'], 'complete_for_translation': report['complete_for_translation'],
            'final_scope_count': report['final_scope_count'], 'final_batch_count': report['final_batch_count'],
            'status_counts': report.get('status_counts'), 'receipt_count': registry['receipt_count']},
        'archive_locks': archive_locks,
        'writes': [{'path': r, 'prestate_sha256': sha(ROOT / r) if (ROOT / r).exists() else None,
            'candidate_sha256': sha(STAGE / r)} for r in writes],
        'protected': {r: sha(ROOT / r) for r in ['仙逆.txt', 'scripts/novel_pipeline.py',
            'data/editorial/typo-candidates.tsv', *[x.relative_to(ROOT).as_posix() for d in
            ['data/nomenclature', 'data/termbase'] for x in (ROOT / d).glob('*.tsv')], 'data/research/sources.tsv']}}
    put(OUT / 'dry-run-alignment.json', encoded(report))
    put(OUT / 'install-plan.json', encoded(plan))
    print(json.dumps({'prepared': True, 'installed': False, 'writes': len(writes), 'M1': plan['source_validation'],
        'plan_sha256': sha(OUT / 'install-plan.json')}, ensure_ascii=False))

def install():
    assert not (OUT / 'installation-result.json').exists(), 'Installation already complete'
    plan = js(OUT / 'install-plan.json')
    require(ROOT / 'scripts/novel_pipeline.py', PIPE)
    for rel, digest in plan['archive_locks'].items():
        require(ROOT / rel, digest)
    payloads = {}
    for item in plan['writes']:
        target = ROOT / item['path']
        if item['prestate_sha256']:
            before = require(target, item['prestate_sha256'])
            copy_equal(target, OUT / 'prestate' / item['path'])
        else:
            assert not target.exists(), f'Unexpected new file: {target}'
        payloads[target] = require(STAGE / item['path'], item['candidate_sha256'])
    for rel, digest in plan['protected'].items():
        require(ROOT / rel, digest)
    result = {}
    def verify():
        config, source, lines, records, corpus, critical = p._current_corpus_for_assembly()
        assert critical == NEW_CRITICAL
        rr = p.validate_task_receipts()
        aa = p.validate_chinese_alignment(corpus)
        gate = p.load_json(p.GATE_PATH)
        decisions = p.validate_editorial_decisions(gate)
        locks = p.validate_gate_artifact_locks(gate, decisions)
        assert rr['valid'], rr['errors']
        assert aa['valid'] and aa['complete_for_translation'], aa['errors']
        assert locks['verified'].get('full_text_alignment_completed')
        assert not decisions['chinese_nomenclature_research_completed']
        for rel, digest in plan['protected'].items():
            require(ROOT / rel, digest)
        for item in plan['writes']:
            require(ROOT / item['path'], item['candidate_sha256'])
        result.update(root_task_id=plan['root_task_id'], completed_at=datetime.now(timezone.utc).isoformat(),
            formal_M1_complete=True, formal_M2_current_version_complete=False, formal_M3_complete=False,
            source_critical_sha256=critical, receipt_count=rr['receipt_count'],
            final_scope_count=aa['final_scope_count'], final_batch_count=aa['final_batch_count'],
            status_counts=aa.get('status_counts'), plan_sha256=sha(OUT / 'install-plan.json'),
            installed=plan['writes'], preserved=plan['protected'], errors=[])
    p._atomic_replace_file_set(payloads, verify=verify)
    put(OUT / 'installation-result.json', encoded(result))
    print(json.dumps({k: result[k] for k in ['formal_M1_complete', 'formal_M2_current_version_complete',
        'formal_M3_complete', 'source_critical_sha256', 'receipt_count', 'final_scope_count', 'final_batch_count']}, ensure_ascii=False))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--install', action='store_true')
    parser.add_argument('--issuefield-adjudication-lock')
    args = parser.parse_args()
    if args.install:
        assert not args.issuefield_adjudication_lock
        install()
    else:
        prepare(args.issuefield_adjudication_lock)
