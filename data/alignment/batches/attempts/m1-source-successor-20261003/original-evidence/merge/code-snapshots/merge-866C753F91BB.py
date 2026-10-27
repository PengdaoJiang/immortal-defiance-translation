"""One-use mechanical adoption of real frozen M1 outputs; no literary decisions.

The standard pipeline validates/assembles the candidate and the formal result.
The root task must read the actual counter-review and adjudication before use.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
WORK = Path(__file__).resolve().parent
STAGE = ROOT / 'build/staging/m1-final-assembly-20261003-a'
PJOB = ROOT / 'build/cli-construction/resume-m1-final-thirty-producer-20261003-a/job-01'
PACKAGE = PJOB / 'package'
TAG = 'r1-source-merge-30-20261003'
SUPPORT = f'data/alignment/carryover/{TAG}'
CRITICAL = 'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00'
BEFORE_REGISTRY = '6F45242A8EF62D30E163EB40056C0359103D5650511616FD9F3E69E371858CEB'

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def table(raw):
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8')), delimiter='\t')
    return reader.fieldnames, list(reader)

def tsv(header, rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=header, delimiter='\t', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8')

def runtime(job):
    request = load(job / 'request.json')
    assert request['status'] == 'completed' and request['exit_code'] == 0, job
    with (job / 'stdout.jsonl').open(encoding='utf-8') as handle:
        starts = [json.loads(line)['thread_id'] for line in handle
                  if json.loads(line).get('type') == 'thread.started']
    assert starts == [request['task_id']], job
    return request

def pipeline():
    sys.path.insert(0, str(STAGE))
    sys.path.insert(0, str(STAGE / 'scripts'))
    spec = importlib.util.spec_from_file_location('m1_merge_pipeline', STAGE / 'scripts/novel_pipeline.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module

def command(where, name):
    subprocess.run([sys.executable, '-B', '-X', 'utf8', 'scripts/novel_pipeline.py', name], cwd=where, check=True)

def stage_result():
    rows = {r['milestone_id']: r for r in load(STAGE / 'build/reports/milestones.json')['milestones']}
    assert rows['M0']['state'] == rows['M1']['state'] == 'accepted', rows
    assert all(rows[s]['state'] != 'accepted' for s in ['M2', 'M3', 'M4', 'M5', 'M6', 'M7'])
    qa = load(STAGE / 'build/reports/chinese-alignment-qa.json')
    assert qa['valid'] and qa['complete_for_translation'], qa['errors']
    assert digest((STAGE / 'build/zh-critical.txt').read_bytes()) == CRITICAL
    return {k: v['state'] for k, v in rows.items()}

def prepare(cjob, ajob):
    assert not (WORK / 'merge-plan.json').exists(), 'Do not overwrite a locked merge plan'
    requests = [runtime(job) for job in [PJOB, cjob, ajob]]
    assert len({r['task_id'] for r in requests}) == 3
    assert requests[0]['task_id'] == '01a101dc-83b5-7a00-baff-6673b965334a'
    assert requests[1]['task_id'] == '01a101f2-84d8-7272-a48e-114c166c78eb'
    assert requests[2]['task_id'] == '01a10207-2a53-7760-bf4d-271cf4a71d61'
    for job, expected in [
        (PJOB, '39815A1DEC71EE9F3DC435614A473079CFDC0D33A205855ADF30CB792134EAE4'),
        (cjob, '98CF75D070FBE887AC5E65756B4C570C2F33E7384FE8E27D3109BFAEF67DE3E2'),
        (ajob, '7EF58B61137E968602CBF563A4B2848FBC7707CC6D11CEC017DB1F94F5D97FFA'),
    ]:
        assert digest((job/'frozen-files.json').read_bytes()) == expected, job
        for entry in load(job/'frozen-files.json')['files']:
            assert digest((job/entry['path']).read_bytes()) == entry['sha256'], entry['path']
    for entry in load(PJOB / 'frozen-files.json')['files']:
        raw = (PJOB / entry['path']).read_bytes()
        assert len(raw) == entry['bytes'] and digest(raw) == entry['sha256'], entry['path']
    for rel, entry in load(PACKAGE / 'input-locks.json')['formal'].items():
        assert digest((ROOT / rel).read_bytes()) == entry['sha256'], rel
    exact_technical = {
        'scripts/novel_pipeline.py': 'E595B2597F182D6238DCBD3DA540C9103BD518CED93F0D488A37FCCCA046BAD3',
        'scripts/m2_recovery_successor.py': 'AC1BA9848D88F2E277675FA0A94A167764C28B5DB83ED4E3E398761286939BA7',
        'data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json': '6CA0201A92993A439F05ED3D4C4A776D82BD4EC770CBE08AC0B4B6F676FEF48D',
        'docs/workflow/m0-operational-compatibility-20261003.md': '33DA8D5216C249120418B1601986576B6B4FC33D1C4463FF25D3E7D0D603BFBA',
    }
    for rel, expected in exact_technical.items():
        assert digest((STAGE/rel).read_bytes()) == expected, rel
    legacy_test = (ROOT/'tests/test_milestones.py').read_bytes()
    assert (STAGE/'tests/test_milestones.py').read_bytes().replace(b'\r\n', b'\n') == legacy_test.replace(
        b'owner_task_id must be a canonical /root Codex task path',
        b'owner_task_id must be a canonical Codex task path or runtime UUID').replace(b'\r\n', b'\n')
    ready = load(PACKAGE / 'merge-file-set.json')['ready_bytes']
    targets = {row['path'] for row in ready}
    for row in ready:
        assert digest((STAGE / row['path']).read_bytes()) == row['after']['sha256'], row['path']
    role_maps = []
    for job, dtype in [(cjob, 'm1-alignment-batch-counter-review'), (ajob, 'm1-alignment-batch-adjudication')]:
        batch_map = {}
        for src in (job / 'delivery').rglob('*'):
            if not src.is_file():
                continue
            rel = src.relative_to(job / 'delivery').as_posix()
            assert rel.startswith('data/alignment/'), rel
            dst = STAGE / rel
            if dst.exists():
                assert dst.read_bytes() == src.read_bytes(), rel
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
            targets.add(rel)
            if src.suffix == '.json':
                doc = load(src)
                if isinstance(doc, dict) and doc.get('dossier_type') == dtype:
                    assert doc['batch_id'] not in batch_map
                    batch_map[doc['batch_id']] = (rel, doc, digest(src.read_bytes()))
        assert len(batch_map) == 182
        role_maps.append(batch_map)
    old = (ROOT / 'data/governance/task-receipts.tsv').read_bytes()
    assert digest(old) == BEFORE_REGISTRY
    header, oldrows = table(old)
    _, prows = table((PACKAGE / 'candidate-producer-receipts.unbound.tsv').read_bytes())
    transition = load(PACKAGE / 'registry-transition-P-only.json')
    lines = old.decode('utf-8').splitlines(keepends=True)
    assert lines == transition['before_raw_lines']
    for item in transition['lifecycle_changes']:
        i = item['line_index']
        assert lines[i] == item['before_raw_line']
        a = item['before_raw_line'].rstrip('\r\n').split('\t')
        b = item['after_raw_line'].rstrip('\r\n').split('\t')
        assert len(a) == len(b) == 13
        assert all(a[j] == b[j] for j in range(13) if j not in (10, 12))
        assert b[10] == 'stale'
        lines[i] = item['after_raw_line']
    assert len(transition['lifecycle_changes']) == 546
    assert len(prows) == 182 and len(oldrows) == 1737
    crows, arows = [], []
    for i, row in enumerate(prows):
        row['task_id'] = requests[0]['task_id']
        assert row['receipt_id'] == f'RCP-20261003-{4000+i}'
        bid = row['scope_id']
        cpath, cdoc, chash = role_maps[0][bid]
        apath, adoc, ahash = role_maps[1][bid]
        cid, aid = f'RCP-20261003-{5000+i}', f'RCP-20261003-{6000+i}'
        assert cdoc['producer_receipt_id'] == adoc['producer_receipt_id'] == row['receipt_id']
        assert cdoc['producer_output_sha256'] == row['output_sha256']
        assert adoc['review_receipt_id'] == cid and adoc['review_output_sha256'] == chash
        assert adoc['disposition'] == 'accepted'
        for role, rid, req, rel, outputhash, previous, inputhash, status, sink in [
            ('counter-reviewer', cid, requests[1], cpath, chash, row['receipt_id'], row['output_sha256'], 'completed', crows),
            ('adjudicator', aid, requests[2], apath, ahash, cid, chash, 'accepted', arows),
        ]:
            created = datetime.fromisoformat(req['finished_at']).astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            sink.append(dict(zip(header, [rid, req['task_id'], role, 'M1', bid, inputhash, rel, outputhash,
                                         previous, 'full-context', status, created,
                                         '最终30段组合；本次真实thread.started身份；未变文学判断沿原锁继承，具体处置见锁定可读稿。'])))
    newraw = ''.join(lines).encode('utf-8') + tsv(header, prows+crows+arows).split(b'\n',1)[1]
    (STAGE / 'data/governance/task-receipts.tsv').write_bytes(newraw)
    targets.add('data/governance/task-receipts.tsv')
    archive_rel = f'{SUPPORT}/producer-readable-original.md'
    shutil.copyfile(PJOB / 'producer.md', STAGE / archive_rel)
    targets.add(archive_rel)
    identity_rel = f'{SUPPORT}/runtime-identity-binding.json'
    write_json(STAGE / identity_rel, {'binding': 'Exact thread.started.thread_id, not owner or role labels',
        'roles': [{'role': role, 'task_id': req['task_id'], 'request_path': job.relative_to(ROOT).as_posix()+'/request.json',
                   'request_sha256': digest((job/'request.json').read_bytes()), 'finished_at': req['finished_at']}
                  for role,req,job in zip(['producer','counter-reviewer','adjudicator'],requests,[PJOB,cjob,ajob])],
        'producer_readable_archive': {'path': archive_rel, 'sha256': digest((PJOB/'producer.md').read_bytes()),
                                     'original_location': PJOB.relative_to(ROOT).as_posix()+'/producer.md',
                                     'relative_links_resolve_at_original_location': True},
        'registry_before_sha256': BEFORE_REGISTRY, 'registry_after_sha256': digest(newraw),
        'old_rows': 1737, 'lifecycle_only_rows': 546, 'new_rows': 546,
        'M2_formal_promotion': False})
    targets.add(identity_rel)
    command(STAGE, 'm1-assemble')
    gate = load(STAGE/'data/editorial/gate.json')
    locks = gate['artifact_locks']['full_text_alignment_completed']
    assert len(locks) == 5
    for entry in locks:
        entry['sha256'] = digest((STAGE/entry['path']).read_bytes())
    gate['notes'] += (' 2026-10-03: The final 30-paragraph M1 composition has a new actual independent P/C/A chain; '
                      'the five M1 locks are refreshed only after standard M1 assembly. Original M0 literary receipts '
                      'remain unchanged under the fixed operational compatibility evidence. M2 remains unaccepted '
                      'with historical and newly stale inputs preserved; no partial M2 promotion, M3 acceptance or translation is authorized by this merge.')
    write_json(STAGE/'data/editorial/gate.json', gate)
    targets.update(['data/alignment/zh-review.tsv','data/editorial/gate.json','data/editorial/translation-volume-plan.tsv',
                    'scripts/novel_pipeline.py','scripts/m2_recovery_successor.py','tests/test_m1_current_manifest_guard.py',
                    'tests/test_milestones.py','data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json',
                    'docs/workflow/m0-operational-compatibility-20261003.md'])
    command(STAGE, 'build')
    states = stage_result()
    plan = []
    for rel in sorted(targets):
        current = ROOT/rel
        plan.append({'path':rel, 'before':digest(current.read_bytes()) if current.exists() else None,
                     'after':digest((STAGE/rel).read_bytes())})
    protected = {}
    for prefix in ['data/nomenclature', 'data/termbase']:
        protected.update({p.relative_to(ROOT).as_posix():digest(p.read_bytes())
                          for p in (ROOT/prefix).rglob('*') if p.is_file()})
    for rel in ['仙逆.txt','data/editorial/m2-chinese-nomenclature-snapshot.json','AGENTS.md','data/governance/schema.md']:
        protected[rel] = digest((ROOT/rel).read_bytes())
    for rel, lock in load(PACKAGE/'input-locks.json')['formal'].items():
        if not rel.startswith('build/') and rel not in targets:
            protected[rel] = lock['sha256']
    write_json(WORK/'merge-plan.json', {'targets':plan,'protected':protected,'candidate_states':states,
        'registry_before':BEFORE_REGISTRY,'registry_after':digest(newraw),'critical':CRITICAL,
        'process_rollback_only_not_power_loss_atomic':True})
    print(json.dumps({'candidate_states':states,'targets':len(plan),'actual_task_ids':[r['task_id'] for r in requests]},ensure_ascii=False),flush=True)

def commit():
    plan = load(WORK/'merge-plan.json')
    assert not (WORK/'formal-result.json').exists()
    stage_result()
    for rel, expected in plan['protected'].items():
        assert digest((ROOT/rel).read_bytes()) == expected, rel
    payloads = {}
    for row in plan['targets']:
        rel = row['path']
        dst = ROOT/rel
        actual = digest(dst.read_bytes()) if dst.exists() else None
        assert actual == row['before'], f'Formal prestate drift: {rel}'
        raw = (STAGE/rel).read_bytes()
        assert digest(raw) == row['after'], f'Candidate drift: {rel}'
        if dst.exists():
            backup = WORK/'before'/rel
            backup.parent.mkdir(parents=True, exist_ok=True)
            assert not backup.exists()
            shutil.copyfile(dst, backup)
        payloads[dst] = raw
    p = pipeline()
    def verify():
        command(ROOT,'build')
        rows = {r['milestone_id']:r for r in load(ROOT/'build/reports/milestones.json')['milestones']}
        assert rows['M0']['state'] == rows['M1']['state'] == 'accepted'
        assert all(rows[s]['state'] != 'accepted' for s in ['M2','M3','M4','M5','M6','M7'])
        qa = load(ROOT/'build/reports/chinese-alignment-qa.json')
        assert qa['valid'] and qa['complete_for_translation'] and not qa['errors']
        assert digest((ROOT/'build/zh-critical.txt').read_bytes()) == CRITICAL
        for row in plan['targets']:
            assert digest((ROOT/row['path']).read_bytes()) == row['after'], row['path']
        for rel, expected in plan['protected'].items():
            assert digest((ROOT/rel).read_bytes()) == expected, rel
    try:
        p._atomic_replace_file_set(payloads, verify=verify)
    except Exception:
        command(ROOT,'build')
        raise
    write_json(WORK/'formal-result.json', {'completed_at':datetime.now(timezone.utc).isoformat(),
        'critical_sha256':CRITICAL,'M0':'accepted','M1':'accepted','M2_promoted':False,
        'merge_plan_sha256':digest((WORK/'merge-plan.json').read_bytes()), 'baseline_and_M2_inputs_unchanged':True})
    print('Formal M1 merge verified; M2 remains unaccepted.',flush=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare','commit'])
    parser.add_argument('--counter', type=Path)
    parser.add_argument('--adjudicator', type=Path)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare(args.counter.resolve(),args.adjudicator.resolve())
    else:
        commit()
