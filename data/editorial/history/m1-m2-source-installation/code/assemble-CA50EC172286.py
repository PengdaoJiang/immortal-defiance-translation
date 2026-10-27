"""Finite assembly of the locked M2 P, C governance delta, and real A.

No literary choices or validation overrides. The existing pipeline owns the
formal transaction and rollback. Run prepare/dry-run before explicit install.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01'
CJOB = ROOT / 'build/cli-construction/m2-local-version-bind-counter-20261007-m/job-01'
AJOB = ROOT / 'build/cli-construction/m2-local-version-bind-adjudicator-20261007-p/job-01'
CAND = OUT / 'candidate-root'
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as n

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def locked(path, digest):
    assert sha(path) == digest, str(path)

def rows(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8-sig')), delimiter='\t'))

def output(name, value):
    n.write_json(OUT / name, value)

def summary(report):
    return {key: report.get(key) for key in (
        'valid', 'chinese_research_complete', 'chinese_projection_sha256',
        'dry_run', 'formal_acceptance', 'snapshot_complete', 'errors', 'warnings')}

ap = argparse.ArgumentParser()
ap.add_argument('--a-sha256', required=True)
ap.add_argument('--a-receipt', required=True, type=Path)
ap.add_argument('--install', action='store_true')
ap.add_argument('--retry-dry-run', action='store_true')
args = ap.parse_args()
assert not (args.install and args.retry_dry_run)

locked(PJOB / 'build/handoff-locks.json', 'CB3781E8EF8027F160A8330B35B48F69911D03A560CE237359ECA7E95F60328B')
locked(CJOB / 'handoff-locks.json', '05F0DE36C53E40912A632F7A52031701082D71E219BCF70D797082F77C6B9CCB')
locked(ROOT / 'scripts/novel_pipeline.py', 'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A')
locked(ROOT / '仙逆.txt', '0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3')
locked(ROOT / 'build/zh-critical.txt', 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0')
locked(ROOT / 'data/nomenclature/discovery/m2-local-version-bind-20261007.adjudication.json', args.a_sha256)
arecords = rows(args.a_receipt)
assert len(arecords) == 1
a = arecords[0]
assert (a['receipt_id'], a['task_id'], a['role'], a['status'], a['review_of_receipt_id']) == (
    'RCP-20261007-4003', '01a11443-bb39-76c3-921b-f0b245d782a3',
    'adjudicator', 'accepted', 'RCP-20261007-4002')
assert a['input_sha256'] == '1E39528D240CFE53F053235AD6FDCBF18F8FBC174981B54FCF2494A1AEF38A24'
assert a['output_sha256'] == args.a_sha256
assert read(AJOB / 'request.json')['status'] == 'completed'

if not args.install and not args.retry_dry_run:
    assert not CAND.exists(), 'Never overwrite an earlier candidate'
    locked(ROOT / 'data/governance/task-receipts.tsv', '5EEFE9C5E05001FA6E0A408D32CC2ADFA6E0B6C7403E8FC630126698DA6E9BC8')
    locked(ROOT / 'data/editorial/gate.json', '8D696DE52BA5EA9B74C1AEE0575BDCB8872DAEFD133DCE4837F720C1135046B3')
    locked(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json', '135F8451A6D25AE9E1E4EED02CD1F2163C44EEF7C9AD6F447D093A1FB5FE1AE1')
    shutil.copytree(PJOB / 'build/candidate-root', CAND)
    delta = read(CJOB / 'build/name106-review-receipt-delta.json')
    locked(CJOB / 'build/name106-review-receipt-delta.json', 'CF78B6218114846F65E0289ADCCB798796622289183D2C8B7B9E1A1FEE8D46D8')
    before = rows(CAND / 'nomenclature/name-analysis.tsv')
    after_path = CJOB / 'build/governance-projection-check/nomenclature/name-analysis.tsv'
    locked(after_path, delta['candidate_after_table_sha256'])
    after = rows(after_path)
    expected = {r['name_analysis_id']: r for r in delta['changes']}
    observed = set()
    assert len(before) == len(after)
    for old, new in zip(before, after):
        assert old['name_analysis_id'] == new['name_analysis_id']
        if old != new:
            key = old['name_analysis_id']; d = expected[key]
            assert {k for k in old if old[k] != new[k]} == {'review_receipt_id'}
            assert old['review_receipt_id'] == d['locked_p_before']
            assert new['review_receipt_id'] == d['after'] == 'RCP-20261007-4002'
            observed.add(key)
    assert observed == set(expected) and len(observed) == 106
    shutil.copyfile(after_path, CAND / 'nomenclature/name-analysis.tsv')
    registry = CAND / 'task-receipts.tsv'
    initial = registry.read_bytes()
    assert initial.endswith(b'\n')
    addition = b''
    for fragment in (CJOB / 'build/c-receipt-candidate.tsv', args.a_receipt):
        lines = fragment.read_bytes().splitlines(keepends=True)
        assert lines[0].rstrip(b'\r\n') == initial.splitlines()[0]
        assert len(lines) == 2
        addition += lines[1].rstrip(b'\r\n') + b'\n'
    registry.write_bytes(initial + addition)
    paths = [n.NOMENCLATURE_DIR / f'{table}.tsv' for table in n.NOMENCLATURE_TABLE_SCHEMAS]
    paths += [n.NOMENCLATURE_MANIFEST_PATH, n.RESEARCH_SOURCES_PATH,
              n.TASK_RECEIPTS_PATH, n.M2_NOMENCLATURE_SNAPSHOT_PATH, n.GATE_PATH]
    prestate = {}
    for path in paths:
        rel = path.relative_to(ROOT).as_posix()
        target = OUT / 'prestate' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        assert not target.exists()
        shutil.copyfile(path, target)
        prestate[rel] = sha(path)
    capture = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    candidate_locks = {path.relative_to(CAND).as_posix(): sha(path)
                       for path in CAND.rglob('*') if path.is_file()}
    output('assembly-state.json', {'captured_at': capture, 'a_sha256': args.a_sha256,
           'prestate': prestate, 'candidate_locks': candidate_locks,
           'governance_delta_count': 106, 'root_task_id': '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'})
    report = n.assemble_m2_repair(CAND, captured_at=capture, dry_run=True)
    output('dry-run.json', report)
    assert report['valid'] and report['snapshot_complete'] and not report['formal_acceptance']
else:
    state = read(OUT / 'assembly-state.json')
    assert state['a_sha256'] == args.a_sha256
    for rel, digest in state['prestate'].items(): locked(ROOT / rel, digest)
    for rel, digest in state['candidate_locks'].items(): locked(CAND / rel, digest)
    if args.retry_dry_run:
        assert not (OUT / 'dry-run.json').exists(), 'Do not overwrite a successful dry-run'
        report = n.assemble_m2_repair(CAND, captured_at=state['captured_at'], dry_run=True)
        output('dry-run.json', report)
        assert report['valid'] and report['snapshot_complete'] and not report['formal_acceptance']
    else:
        dry = read(OUT / 'dry-run.json')
        assert dry['valid'] and dry['snapshot_complete'] and not dry['formal_acceptance']
        report = n.assemble_m2_repair(CAND, captured_at=state['captured_at'], dry_run=False)
        output('installation-result.json', report)
        output('installed-file-locks.json', {rel: sha(ROOT / rel) for rel in state['prestate']})
        assert report['valid'] and report['formal_acceptance'] and report['snapshot_complete']
print(json.dumps(summary(report), ensure_ascii=False))
