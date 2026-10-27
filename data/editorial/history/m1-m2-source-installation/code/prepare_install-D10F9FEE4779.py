"""Assemble the exact A5012-authorized governance delta; use standard M2 QA/install."""
from pathlib import Path
import argparse
import csv
import hashlib
import io
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

FF = ROOT / 'build/cli-construction/m2-d9a4-completion-state-producer-20261011-fj/job-01'
FH = ROOT / 'build/cli-construction/m2-d9a4-completion-state-counter-20261011-fl/job-01'
FI = ROOT / 'build/cli-construction/m2-d9a4-completion-state-adjudicator-20261011-fm/job-01'
CANDIDATE = HERE / 'candidate-root'
SUBJECT = '3DCADEFA0372AD184C7FA153ABAE3DFEE19A4CD87DE363017E6453E6D1450168'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def exact(path, sha):
    assert digest(path) == sha, str(path)

def prepare(adjudication_sha256, governance_sha256):
    assert not CANDIDATE.exists(), 'Use a new staging directory; do not overwrite a frozen candidate.'
    exact(FI / 'data/nomenclature/discovery/m2-d9a4-completion-state-20261011.adjudication.json',
          adjudication_sha256)
    exact(FI / 'build/governance-119-adjudication.json',
          governance_sha256)
    locks = read(FF / 'build/output-locks.json')
    source = FF / 'build/candidate-root'
    assert len(locks['files']) == 68
    for item in locks['files']:
        exact(source / item['path'], item['sha256'])
    shutil.copytree(source, CANDIDATE)
    a = read(FI / 'data/nomenclature/discovery/m2-d9a4-completion-state-20261011.adjudication.json')
    assert a['status'] == 'accepted' and a['subject_sha256'] == SUBJECT
    assert not a['precise_literary_rework_requests'] and not a['new_unresolved_findings']
    assert len({a[k] for k in ('task_id', 'producer_task_id', 'counter_reviewer_task_id')}) == 3
    changes = read(FI / 'build/governance-119-adjudication.json')['rows']
    assert len(changes) == 119
    changed = []
    for table, field, count, before, after in [
        ('chinese-origins.tsv', 'evidence_receipt_id', 13, 'RCP-20261007-4001', 'RCP-20261011-5010'),
        ('name-analysis.tsv', 'review_receipt_id', 106, 'RCP-20261007-4002', 'RCP-20261011-5011'),
    ]:
        path = CANDIDATE / 'nomenclature' / table
        lines = path.read_bytes().splitlines(keepends=True)
        header = next(csv.reader([lines[0].decode('utf-8').rstrip('\r\n')], delimiter='\t'))
        selected = [r for r in changes if r['table'] == table]
        assert len(selected) == count
        for r in selected:
            pointer = r['authorized_pointer_change']
            assert (pointer['field'], pointer['before'], pointer['after']) == (field, before, after)
            assert r['A_disposition'] == 'accepted-bounded-current-responsibility'
            assert not r['changed_literary_fields']
            pos = r['line_1based'] - 1
            line = lines[pos].decode('utf-8')
            ending = '\r\n' if line.endswith('\r\n') else '\n'
            cells = next(csv.reader([line.rstrip('\r\n')], delimiter='\t'))
            actual = dict(zip(header, cells))
            assert actual == r['current_exact_row'], r['id']
            assert actual[field] == before
            cells[header.index(field)] = after
            stream = io.StringIO(newline='')
            csv.writer(stream, delimiter='\t', lineterminator=ending).writerow(cells)
            lines[pos] = stream.getvalue().encode('utf-8')
            changed.append({'id': r['id'], 'table': table, 'field': field, 'before': before, 'after': after})
        path.write_bytes(b''.join(lines))
    registry = CANDIDATE / 'task-receipts.tsv'
    original = registry.read_bytes()
    rows = list(csv.DictReader(io.StringIO(original.decode('utf-8')), delimiter='\t'))
    header = list(rows[0])
    assert len(rows) == 3396
    additions = []
    for job, rid in [(FF, 'RCP-20261011-5010'), (FH, 'RCP-20261011-5011'), (FI, 'RCP-20261011-5012')]:
        row = read(job / 'build/receipt-candidate.json')['row']
        assert row['receipt_id'] == rid and rid not in {r['receipt_id'] for r in rows}
        event = json.loads((job / 'stdout.jsonl').open('rb').readline())
        assert event['type'] == 'thread.started' and event['thread_id'] == row['task_id']
        exact(ROOT / row['output_path'], row['output_sha256'])
        assert set(row) == set(header)
        additions.append(row)
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=header, delimiter='\t', lineterminator='\n')
    writer.writerows(additions)
    assert original.endswith(b'\n')
    registry.write_bytes(original + stream.getvalue().encode('utf-8'))
    # Only these three files may differ from the producer's exact candidate.
    differences = [r['path'] for r in locks['files'] if digest(CANDIDATE / r['path']) != r['sha256']]
    assert set(differences) == {'nomenclature/chinese-origins.tsv', 'nomenclature/name-analysis.tsv', 'task-receipts.tsv'}
    formal = [p.NOMENCLATURE_DIR / f'{name}.tsv' for name in p.NOMENCLATURE_TABLE_SCHEMAS]
    formal += [p.NOMENCLATURE_MANIFEST_PATH, p.RESEARCH_SOURCES_PATH, p.TASK_RECEIPTS_PATH,
               p.M2_NOMENCLATURE_SNAPSHOT_PATH, p.GATE_PATH]
    state = []
    for path in formal:
        rel = path.relative_to(ROOT)
        backup = HERE / 'prestate' / rel
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, backup)
        state.append({'path': rel.as_posix(), 'sha256': digest(path)})
    save(HERE / 'installation-plan.json', {
        'subject_sha256': SUBJECT, 'adjudication_task_id': a['task_id'],
        'adjudication_sha256': digest(FI / 'data/nomenclature/discovery/m2-d9a4-completion-state-20261011.adjudication.json'),
        'candidate_root': CANDIDATE.relative_to(ROOT).as_posix(),
        'pointer_changes': changed, 'new_receipts': additions, 'prestate': state,
        'candidate_files': [{'path': r['path'], 'sha256': digest(CANDIDATE / r['path'])} for r in locks['files']],
    })
    print('Prepared exact 119-pointer successor and real C/A receipts; no formal write.')

def run(install):
    plan = read(HERE / 'installation-plan.json')
    for r in plan['prestate']:
        exact(ROOT / r['path'], r['sha256'])
    for r in plan['candidate_files']:
        exact(CANDIDATE / r['path'], r['sha256'])
    if install:
        previous = read(HERE / 'dry-run-result.json')
        assert previous['valid'] and previous['snapshot_complete'] and previous['dry_run']
    assert read(CANDIDATE / 'nomenclature/manifest.json')['chinese_research_complete'] is True
    report = p.assemble_m2_repair(CANDIDATE, captured_at=None, dry_run=not install,
                                accidental_prewrite_recovery_manifest=None)
    save(HERE / ('installation-result.json' if install else 'dry-run-result.json'), report)
    print(json.dumps({k: report.get(k) for k in ('valid', 'item_count', 'chinese_research_complete',
        'chinese_projection_sha256', 'dry_run', 'formal_acceptance', 'snapshot_complete', 'errors')}, ensure_ascii=False))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['prepare', 'dry-run', 'install'])
    parser.add_argument('--adjudication-sha256')
    parser.add_argument('--governance-sha256')
    args = parser.parse_args()
    if args.action == 'prepare':
        assert args.adjudication_sha256 and args.governance_sha256
        prepare(args.adjudication_sha256, args.governance_sha256)
    else:
        run(args.action == 'install')
