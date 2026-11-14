"""05:30 M5 read-only progress capture/audit; ONLY scratch output, never formal writes.

Preparation: --baseline-only --output <scratch>/baseline-preparation.json
Root at actual cutoff: --capture --fixed-head <actual full HEAD> --output <scratch>/raw-0530.json
Final: --snapshot <root raw> --expect-head <HEAD> --expect-sha <SHA256> --output <scratch>/final-audit.json

Missing scheduled snapshots are never synthesized. Existing legacy snapshot helper is NOT used.
"""
import argparse
import collections
import csv
import datetime as dt
import hashlib
import importlib.util
import io
import json
import math
import pathlib
import re
import subprocess
import sys
import tarfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
R = HERE.parent / 'immortal-defiance-translation'
PREDECESSOR = HERE.parent / 'audit-1730-report-20261101'
BASE = pathlib.Path('[historical staging path omitted]')
BASE_SHA = '6a82cb6e0f742f61f7d985385da605c41feb11c058a038384e1095731e14a5fe'
BASE_HEAD = '800c66e19abc1f137e6a7f912670fdad812c9929'
BASE_COLLECTED = '2026-11-01T17:29:22.298821+00:00'
BASE_PARAS = 100582
BASE_DRAFTS = 1726
BASE_FORMAL = 'data/editorial/m5/local-20261101/progress-report-1730.json'
BASE_AUDIT_SHA = '3a99c7112762772df17ec3ca7c2f1f6154ab10dc860331a1ddee09f10b19bca1'
BASE_MESSAGE = 'Sentinel_790d821a54008191b19dd8b60c4a6a80'
BASE_SENT = '2026-11-01T17:34:40.309243+00:00'
SOURCE_UNITS = 2079
SOURCE_PARAS = 120697
HISTORY_SHA = '8e0a7047dcb2b6a968360736c9c8f6b8f2ce8a27a87b0ecb0be37d7a449e6141'
SOURCES = ['project.json', 'data/editorial/patches.json', 'data/source/history/source-units-8E0A7047DCB2.jsonl']
SLOT = dt.datetime(2026, 11, 2, 5, 30, tzinfo=dt.timezone.utc)
EARLIEST_CAPTURE = dt.datetime(2026, 11, 2, 5, 29, tzinfo=dt.timezone.utc)
MISSING_SLOTS = ['2026-11-01T20:30:00+00:00', '2026-11-01T23:30:00+00:00', '2026-11-02T02:30:00+00:00']

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def git(*args):
    return subprocess.check_output(['git', *args], cwd=R)

def pin(head, path):
    return git('show', head + ':' + path)

def load_predecessor():
    spec = importlib.util.spec_from_file_location('m5_audit_1730_readonly', PREDECESSOR / 'audit.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def write_scratch(path, value):
    path = path.resolve()
    if path.parent != HERE:
        raise ValueError('All output must be directly in authorized audit-0530 scratch directory')
    with path.open('x', encoding='utf-8') as f:
        f.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def fixed_tree(head):
    """Single immutable archive; no checkout, no live formal count."""
    ds, raw, issues = {}, {}, []
    with tarfile.open(fileobj=io.BytesIO(git('archive', head, 'translation/en/units'))) as tf:
        for m in tf:
            if m.isdir():
                continue
            if not m.isfile():
                issues.append([m.name, 'nonregular formal entry'])
                continue
            if m.name == 'translation/en/units/.gitkeep':
                continue
            if not m.name.endswith('.json'):
                issues.append([m.name, 'unexpected non-json formal entry'])
                continue
            b = tf.extractfile(m).read()
            d = json.loads(b)
            uid = d['source_unit_id']
            if m.name != 'translation/en/units/' + uid + '.json' or uid in ds:
                issues.append([m.name, 'file/unit identity or duplicate mismatch'])
            ds[uid], raw[uid] = d, b
    return ds, raw, issues

def live_unit_bytes():
    """Used ONLY by root-invoked real cutoff capture, not preparation/audit."""
    root = R / 'translation/en/units'
    files, issues = {}, []
    for p in sorted(root.rglob('*')):
        if p.is_symlink() or not p.is_file():
            issues.append([str(p.relative_to(root)), 'nonregular live formal entry'])
            continue
        if p.name == '.gitkeep':
            continue
        if p.suffix != '.json' or p.parent != root:
            issues.append([str(p.relative_to(root)), 'unexpected live formal entry'])
            continue
        files[p.stem] = p.read_bytes()
    return files, issues

def source_context(errors):
    source_start = {p: (R / p).read_bytes() for p in SOURCES}
    if sha(source_start[SOURCES[2]]) != HISTORY_SHA:
        errors.append('authoritative source history hash mismatch')
    for p, b in source_start.items():
        if b != pin(BASE_HEAD, p):
            errors.append(p + ': current input differs from authentic baseline pin')
    sys.path.insert(0, str(R / 'scripts'))
    import novel_pipeline as np
    _, _, _, _, corpus, critical = np._current_corpus_for_assembly()
    if (len(corpus.units), len(corpus.paragraphs)) != (SOURCE_UNITS, SOURCE_PARAS):
        errors.append('authoritative whole-source denominator changed')
    expected = collections.defaultdict(list)
    unitmap = {u.source_unit_id: u for u in corpus.units}
    for p in corpus.paragraphs:
        expected[p.source_unit_id].append(p.paragraph_id)
    rows = [json.loads(x) for x in source_start[SOURCES[2]].decode().splitlines()]
    if len(rows) != len(unitmap) or len({r['source_unit_id'] for r in rows}) != len(rows):
        errors.append('source history identities/count mismatch')
    for r in rows:
        uid = r['source_unit_id']
        if uid not in unitmap or r['paragraph_count'] != len(expected[uid]) or r['critical_sha256'].upper() != unitmap[uid].critical_sha256.upper():
            errors.append([uid, 'source history/current generated source mismatch'])
    return source_start, np, corpus, critical, expected, unitmap

def verify_snapshot_side(snapshot, facts, errors, prefix):
    for side in ['worktree', 'committed']:
        s = snapshot[side]
        for k in ['statuses', 'drafts', 'source_paragraphs']:
            if s[k] != facts[k]:
                errors.append(prefix + ' ' + side + ' ' + k + ' differs from fixed tree')
        if len(s['units']) != len(set(s['units'])) or set(s['units']) != set(facts['units']):
            errors.append(prefix + ' ' + side + ' unit IDs mismatch/duplicates')
        if s['bad']:
            errors.append(prefix + ' ' + side + ' bad entries nonempty')
    if not snapshot.get('stable'):
        errors.append(prefix + ' snapshot unstable')

def baseline(expected, unitmap, prior, errors):
    bs = BASE.read_bytes()
    b = json.loads(bs)
    formal_raw = (R / BASE_FORMAL).read_bytes()
    f = json.loads(formal_raw)
    if sha(bs) != BASE_SHA or len(bs) != 66301:
        errors.append('authentic 17:30 raw identity mismatch')
    if b['head'] != BASE_HEAD or b['collected_at'] != BASE_COLLECTED:
        errors.append('authentic 17:30 fixed HEAD/capture time mismatch')
    for k in ['collected_at', 'head', 'stable', 'worktree', 'committed', 'metrics']:
        if f[k] != b[k]:
            errors.append('authentic 17:30 raw/formal core mismatch: ' + k)
    if f.get('immutable_capture_sha256') != BASE_SHA or f.get('final_audit_sha256') != BASE_AUDIT_SHA:
        errors.append('17:30 formal raw/audit binding mismatch')
    if f.get('delivery', {}).get('message_id') != BASE_MESSAGE or f.get('delivery', {}).get('created_at') != BASE_SENT:
        errors.append('17:30 actual delivery identity/timestamp mismatch')
    ab = (PREDECESSOR / 'final-audit.json').read_bytes()
    a = json.loads(ab)
    if sha(ab) != BASE_AUDIT_SHA or a['errors'] or a['warnings']:
        errors.append('inherited authentic 17:30 final audit identity/result mismatch')
    old, raw, issues = fixed_tree(BASE_HEAD)
    facts = prior.inspect(old, expected, unitmap)
    errors.extend(issues + facts['issues'])
    verify_snapshot_side(b, facts, errors, '17:30 baseline')
    if facts['drafts'] != BASE_DRAFTS or facts['source_paragraphs'] != BASE_PARAS:
        errors.append('authentic 17:30 baseline counts mismatch')
    if not math.isclose(b['metrics']['standard_3h_rate'], 1622 / 3, rel_tol=1e-12):
        errors.append('17:30 inherited historical prior rate mismatch')
    record = {'raw_path': str(BASE), 'raw_bytes': len(bs), 'raw_sha256': sha(bs), 'formal_path': BASE_FORMAL,
              'raw_and_enriched_formal_intentionally_differ': bs != formal_raw,
              'head': BASE_HEAD, 'collected_at': BASE_COLLECTED,
              'drafts': BASE_DRAFTS, 'source_paragraphs': BASE_PARAS, 'percent': BASE_PARAS / SOURCE_PARAS * 100,
              'historical_standard_3h_rate_NOT_adjacent_to_0530': b['metrics']['standard_3h_rate'],
              'message_id': BASE_MESSAGE, 'sent_at_utc': BASE_SENT,
              'last_trustworthy_scheduled_report_not_actual_adjacent_slot': True}
    return b, old, raw, facts, record

def metrics(facts, collected):
    elapsed = (dt.datetime.fromisoformat(collected) - dt.datetime.fromisoformat(BASE_COLLECTED)).total_seconds()
    delta = facts['source_paragraphs'] - BASE_PARAS
    return {'percent': facts['source_paragraphs'] / SOURCE_PARAS * 100,
            'unit_percent': facts['drafts'] / SOURCE_UNITS * 100,
            'cumulative_new_drafts_since_last_trustworthy_scheduled': facts['drafts'] - BASE_DRAFTS,
            'cumulative_new_paragraphs_since_last_trustworthy_scheduled': delta,
            'cumulative_percentage_points_since_last_trustworthy_scheduled': delta / SOURCE_PARAS * 100,
            'actual_elapsed_seconds': elapsed,
            'actual_elapsed_hours': elapsed / 3600,
            'actual_elapsed_rate_context_only': delta * 3600 / elapsed if elapsed > 0 else None,
            'near_3h_new_drafts': None, 'near_3h_new_paragraphs': None,
            'standard_3h_rate': None, 'rate_change_percent': None,
            'near_3h_and_speed_status': 'unavailable: missing authentic 02:30 and 23:30 adjacent scheduled snapshots',
            'missing_scheduled_report_slots_utc': MISSING_SLOTS,
            'collected_minus_scheduled_slot_seconds': (dt.datetime.fromisoformat(collected) - SLOT).total_seconds(),
            'window_basis': 'actual elapsed since authentic 2026-11-01 17:29:22.298821Z; about 12h, NOT a 3h window'}

def source_unchanged(source_start, errors):
    for p, bs in source_start.items():
        if (R / p).read_bytes() != bs:
            errors.append(p + ': source input changed during bounded operation')

def capture(args, prior, source_start, expected, unitmap, errors):
    started = now()
    if dt.datetime.fromisoformat(started) < EARLIEST_CAPTURE:
        raise ValueError('Real 05:30 scheduled capture is prohibited before 2026-11-02 05:29:00Z')
    if not args.fixed_head or not re.fullmatch(r'[0-9a-f]{40}', args.fixed_head):
        raise ValueError('--capture requires root-supplied exact --fixed-head')
    before_head = git('rev-parse', 'HEAD').decode().strip()
    if before_head != args.fixed_head:
        errors.append('capture start HEAD differs from root-supplied fixed HEAD')
    before, issues = live_unit_bytes()
    errors.extend(issues)
    ds, raw, issues = fixed_tree(args.fixed_head)
    errors.extend(issues)
    fixed = prior.inspect(ds, expected, unitmap)
    live = prior.inspect({u: json.loads(b) for u, b in before.items()}, expected, unitmap)
    errors.extend(fixed['issues'] + live['issues'])
    for p, bs in source_start.items():
        if pin(args.fixed_head, p) != bs:
            errors.append(p + ': fixed capture source differs from baseline/current source')
    after, issues = live_unit_bytes()
    errors.extend(issues)
    after_head = git('rev-parse', 'HEAD').decode().strip()
    source_unchanged(source_start, errors)
    equal = before == raw
    stable = before == after and before_head == after_head == args.fixed_head
    if not equal:
        errors.append('capture live formal bytes do not equal fixed committed formal tree')
    if not stable:
        errors.append('capture changed during read')
    if fixed['statuses'] != {'draft': fixed['drafts']}:
        errors.append('formal unit statuses not exclusively draft; inspect acceptance/counts before reporting')
    def side(f):
        return {k: f[k] for k in ['statuses', 'drafts', 'source_paragraphs', 'units']} | {'bad': f['issues']}
    collected = now()
    out = {'collected_at': collected, 'capture_started_at': started,
           'capture_duration_seconds': (dt.datetime.fromisoformat(collected) - dt.datetime.fromisoformat(started)).total_seconds(),
           'report_slot_utc': SLOT.isoformat(), 'head': args.fixed_head, 'stable': stable and equal and not errors,
           'worktree': side(live), 'committed': side(fixed), 'metrics': metrics(fixed, collected),
           'baseline_raw_sha256': BASE_SHA, 'baseline_collected_at': BASE_COLLECTED,
           'fixed_formal_bytes_equal_live_before_after': stable and equal,
           'capture_errors': errors,
           'scope': 'complete committed formal draft units only; candidates, metadata and revisions add zero new coverage'}
    write_scratch(args.output, out)
    text = {'path': str(args.output), 'sha256': sha(args.output.read_bytes()), 'head': args.fixed_head,
            'collected_at': collected, 'stable': out['stable'], 'facts': {k: fixed[k] for k in fixed if k != 'units'},
            'metrics': out['metrics'], 'errors': errors}
    print(json.dumps(text, ensure_ascii=False, indent=2))
    return bool(errors)

def package_facts(head, errors):
    packages = json.loads(pin(head, 'data/editorial/translation-work-packages.json'))['packages']
    rows = list(csv.DictReader(io.StringIO(pin(head, 'data/governance/task-receipts.tsv').decode()), delimiter='\t'))
    rcpts = {r['receipt_id']: r for r in rows}
    if len(rcpts) != len(rows):
        errors.append('duplicate governance receipt IDs')
    checks = []
    for p in packages:
        if p['m5']['status'] != 'produced':
            continue
        rid = p['m5']['producer_receipt_id']
        r = rcpts.get(rid)
        if not r:
            errors.append([p['scope_id'], 'missing producer receipt', rid])
            continue
        actual = sha(pin(head, r['output_path']))
        syntax = bool(re.fullmatch(r'/root(?:/[a-zA-Z0-9_-]+)*|[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}', r['task_id']))
        pathok = r['output_path'].startswith(('data/', 'docs/')) and '..' not in pathlib.PurePosixPath(r['output_path']).parts
        ok = all(r[k] == v for k, v in [('role', 'producer'), ('stage', 'M5'), ('scope_id', p['scope_id']), ('status', 'completed')]) and actual.upper() == r['output_sha256'].upper() and syntax and pathok and not r['review_of_receipt_id']
        checks.append({'scope': p['scope_id'], 'receipt': rid, 'task_id': r['task_id'], 'output_path': r['output_path'], 'actual_sha256': actual, 'passed': ok})
        if not ok:
            errors.append([p['scope_id'], 'producer receipt/output mismatch'])
    states = {p['scope_id']: {'m5': p['m5']['status'], 'm6': p['m6']['status']} for p in packages}
    full = {p: json.loads(pin(head, p))['status'] for p in ['data/editorial/m5-full-draft-snapshot.json', 'data/editorial/full-draft-approval.json', 'data/editorial/bilingual-edit-approval.json']}
    if len(packages) != 14:
        errors.append('translation package count changed from 14; inspect')
    if any(p['m5']['status'] == 'accepted' for p in packages):
        errors.append('M5 accepted packages unexpectedly nonzero; cannot inherit zero acceptance claim')
    if any(p['m6']['status'] != 'not-started' for p in packages) or any(v != 'not-started' for v in full.values()):
        errors.append('M6 or whole-book draft/approval state unexpectedly advanced')
    return {'total': len(packages), 'produced': sum(p['m5']['status'] == 'produced' for p in packages),
            'm5_accepted_packages': sum(p['m5']['status'] == 'accepted' for p in packages),
            'states': states, 'producer_receipt_checks': checks, 'whole_book_statuses': full,
            'produced_does_not_mean_accepted': True}

def body(d):
    if d is None:
        return None
    return [d.get('chapter_title_en'), [(x.get('target_segment_id'), x.get('en')) for x in d['segments']]]

def revision_detail(uid, old, new, oldraw, newraw):
    before = {x['target_segment_id']: x['en'] for x in old['segments']}
    after = {x['target_segment_id']: x['en'] for x in new['segments']}
    return {'uid': uid, 'title_changed': old.get('chapter_title_en') != new.get('chapter_title_en'),
            'changed_segments': sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k)),
            'old_sha256': sha(oldraw), 'new_sha256': sha(newraw),
            'source_coverage_unchanged': [p for x in old['segments'] for p in x['source_paragraph_ids']] == [p for x in new['segments'] for p in x['source_paragraph_ids']],
            'additional_coverage': 0,
            'actual_text_changes': [{'segment': k, 'before': before.get(k), 'after': after.get(k)} for k in sorted(before.keys() | after.keys()) if before.get(k) != after.get(k)]}

def history_revisions(head, baseids, newids, errors):
    """Distinct actual body-edited unit IDs, including reverted intermediate changes."""
    subprocess.check_call(['git', 'merge-base', '--is-ancestor', BASE_HEAD, head], cwd=R)
    commits = git('log', '--reverse', '--format=%H %P', BASE_HEAD + '..' + head, '--', 'translation/en/units/').decode().splitlines()
    events = []
    for line in commits:
        parts = line.split()
        commit, parent = parts[0], parts[1]
        names = git('diff', '--name-status', '--no-renames', parent, commit, '--', 'translation/en/units/').decode().splitlines()
        for row in names:
            status, path = row.split('\t', 1)
            if not re.fullmatch(r'translation/en/units/SU-\d{6}\.json', path):
                continue
            uid = pathlib.PurePosixPath(path).stem
            before = None if status == 'A' else json.loads(pin(parent, path))
            after = None if status == 'D' else json.loads(pin(commit, path))
            if before is not None and after is not None and body(before) != body(after):
                events.append({'uid': uid, 'commit': commit, 'parent': parent,
                               'existed_at_1730_baseline': uid in baseids,
                               'new_unit_already_counted_once': uid in newids,
                               'additional_coverage': 0})
    return {'distinct_existing_body_revised_ids': sorted({e['uid'] for e in events if e['existed_at_1730_baseline']}),
            'distinct_new_units_repaired_after_first_formal_ids': sorted({e['uid'] for e in events if e['new_unit_already_counted_once']}),
            'body_revision_events': events,
            'coverage_rule': 'all revision events add zero coverage; final complete draft IDs are counted only once'}

def final_audit(args, prior, source_start, np, corpus, critical, expected, unitmap, base, old, oldraw, baseline_record, errors):
    if not args.expect_head or not args.expect_sha:
        raise ValueError('Final audit requires root-supplied --expect-head and --expect-sha, not a moving HEAD')
    started = now()
    sb = args.snapshot.read_bytes()
    s = json.loads(sb)
    if sha(sb) != args.expect_sha or s['head'] != args.expect_head:
        errors.append('root-authorized raw SHA256/fixed HEAD mismatch')
    head, collected = s['head'], s['collected_at']
    if dt.datetime.fromisoformat(collected) < EARLIEST_CAPTURE:
        errors.append('raw was captured before authorized real cutoff')
    if dt.datetime.fromisoformat(collected) > dt.datetime.now(dt.timezone.utc):
        errors.append('raw capture time lies in future')
    if s.get('baseline_raw_sha256') != BASE_SHA or s.get('baseline_collected_at') != BASE_COLLECTED:
        errors.append('new capture does not explicitly bind authentic last scheduled baseline')
    ds, raw, issues = fixed_tree(head)
    facts = prior.inspect(ds, expected, unitmap)
    errors.extend(issues + facts['issues'] + s.get('capture_errors', []))
    verify_snapshot_side(s, facts, errors, '05:30 final')
    if not s.get('fixed_formal_bytes_equal_live_before_after'):
        errors.append('raw does not certify fixed formal bytes equal live before/after')
    if facts['statuses'] != {'draft': facts['drafts']}:
        errors.append('fixed formal unit states not exclusively draft')
    for p, bs in source_start.items():
        if pin(head, p) != bs:
            errors.append(p + ': final fixed source inputs differ')
    m = metrics(facts, collected)
    for k, v in m.items():
        got = s['metrics'].get(k)
        if isinstance(v, (int, float)):
            if not isinstance(got, (int, float)) or not math.isclose(got, v, rel_tol=1e-12, abs_tol=1e-10):
                errors.append(k + ': raw arithmetic mismatch')
        elif got != v:
            errors.append(k + ': raw metric/window declaration mismatch')
    for forbidden in ['new_drafts', 'new_paragraphs', 'percentage_points']:
        if forbidden in s['metrics']:
            errors.append('ambiguous legacy metric prohibited after missing scheduled windows: ' + forbidden)
    if m['actual_elapsed_seconds'] <= 0:
        errors.append('nonpositive cumulative actual elapsed interval')
    baseids = set(base['worktree']['units'])
    newids = set(facts['units']) - baseids
    missing = sorted(baseids - set(facts['units']))
    if missing:
        errors.append('authentic baseline draft coverage missing from fixed final tree')
    net_revisions = [revision_detail(u, old[u], ds[u], oldraw[u], raw[u]) for u in sorted(baseids & set(ds)) if body(old[u]) != body(ds[u])]
    file_revisions = sorted(u for u in baseids & set(ds) if oldraw[u] != raw[u])
    history = history_revisions(head, baseids, newids, errors)
    packages = package_facts(head, errors)
    alignment = prior.alignment_facts(head, ds, unitmap, errors)
    meta = prior.metadata_facts(head, corpus, np, errors)
    source_unchanged(source_start, errors)
    latest = git('rev-parse', 'HEAD').decode().strip()
    warnings = []
    if latest != head:
        warnings.append('latest Git HEAD is later/different than fixed report capture; no later counts included')
    out = {'kind': 'final-fixed-0530-report-audit-NOT-literary-acceptance', 'audit_started_at': started, 'audit_finished_at': now(),
           'snapshot': {'path': str(args.snapshot), 'sha256': sha(sb), 'bytes': len(sb), 'head': head, 'collected_at': collected},
           'last_trustworthy_scheduled_baseline': baseline_record,
           'source': {'units': SOURCE_UNITS, 'paragraphs': SOURCE_PARAS, 'critical_sha256': critical, 'metadata_sha256': HISTORY_SHA},
           'facts': {k: v for k, v in facts.items() if k != 'units'}, 'metrics': m,
           'new_draft_ids_since_1730': sorted(newids), 'baseline_missing': missing,
           'existing_body_net_revisions_since_1730': net_revisions,
           'existing_body_net_revision_distinct_count': len(net_revisions),
           'existing_whole_file_net_revisions_since_1730': file_revisions,
           'historical_formal_revisions_since_1730': history,
           'packages': packages, 'alignment': alignment, 'metadata_separate': meta,
           'latest_git_checked_at_audit': latest, 'latest_git_is_capture_head': latest == head,
           'private_drive_backup': {'status': 'pending separate root-supplied verified receipt; not inferred from local Git',
                                    'backup_may_lag_live_report': True},
           'errors': errors, 'warnings': warnings,
           'limits': 'Mechanical source/coverage/count/receipt/hash audit only. Candidates outside formal unit directory excluded; metadata separate; revisions zero additional coverage; draft/produced not accepted. Missing scheduled snapshots unavailable, never reconstructed. About-12h actual elapsed rate is context only, not near-3h or speed comparison. No formal edits, commits, uploads or user messages.'}
    write_scratch(args.output, out)
    print(json.dumps({'output': str(args.output), 'sha256': sha(args.output.read_bytes()), 'snapshot': out['snapshot'], 'facts': out['facts'],
                      'metrics': m, 'net_existing_revision_count': len(net_revisions), 'historical_existing_revised_ids': history['distinct_existing_body_revised_ids'],
                      'new_unit_repair_ids': history['distinct_new_units_repaired_after_first_formal_ids'], 'packages_produced': packages['produced'],
                      'accepted_packages': packages['m5_accepted_packages'], 'errors': errors, 'warnings': warnings}, ensure_ascii=False, indent=2))
    return bool(errors)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modes = ap.add_mutually_exclusive_group(required=True)
    modes.add_argument('--baseline-only', action='store_true')
    modes.add_argument('--capture', action='store_true')
    modes.add_argument('--snapshot', type=pathlib.Path)
    ap.add_argument('--fixed-head')
    ap.add_argument('--expect-head')
    ap.add_argument('--expect-sha')
    ap.add_argument('--output', required=True, type=pathlib.Path)
    args = ap.parse_args()
    # Check temporal capture gate BEFORE reading any live source/candidate/count data.
    if args.capture and dt.datetime.now(dt.timezone.utc) < EARLIEST_CAPTURE:
        raise ValueError('Do not capture early: earliest real root capture is 2026-11-02 05:29:00Z')
    prior = load_predecessor()
    errors = []
    source_start, np, corpus, critical, expected, unitmap = source_context(errors)
    base, old, oldraw, facts, record = baseline(expected, unitmap, prior, errors)
    if args.baseline_only:
        source_unchanged(source_start, errors)
        out = {'kind': 'baseline-preparation-ONLY-no-live-report-capture', 'prepared_at': now(),
               'last_trustworthy_scheduled_baseline': record,
               'source': {'units': SOURCE_UNITS, 'paragraphs': SOURCE_PARAS, 'critical_sha256': critical, 'metadata_sha256': HISTORY_SHA},
               'baseline_fixed_facts': {k: v for k, v in facts.items() if k != 'units'},
               'baseline_alignment': prior.alignment_facts(BASE_HEAD, old, unitmap, errors),
               'baseline_packages': package_facts(BASE_HEAD, errors),
               'baseline_metadata_separate': prior.metadata_facts(BASE_HEAD, corpus, np, errors),
               'calculation_contract': {'denominator': 'complete draft source paragraphs / 120697; units / 2079 secondary',
                    'cumulative_delta': 'final complete draft coverage minus 100582; draft count minus 1726',
                    'actual_elapsed_rate_context_only': 'cumulative paragraph delta * 3600 / (actual collected_at - 2026-11-01T17:29:22.298821Z)',
                    'near_3h_new_drafts': None, 'near_3h_new_paragraphs': None, 'standard_3h_rate': None, 'rate_change_percent': None,
                    'reason': 'authentic 20:30, 23:30 and 02:30 report snapshots missing after quota interruption; cumulative ~12h delta must never be divided by 3',
                    'revision_coverage': 'zero; list distinct existing formal body revisions separately, count each new draft once'},
               'capture_not_before': EARLIEST_CAPTURE.isoformat(), 'missing_scheduled_slots': MISSING_SLOTS,
               'errors': errors, 'limits': 'No 05:30 or live progress snapshot, no current unit count, no formal write, commit, upload, acceptance or user message.'}
        write_scratch(args.output, out)
        print(json.dumps({k: v for k, v in out.items() if k != 'baseline_packages'}, ensure_ascii=False, indent=2))
        return bool(errors)
    if args.capture:
        return capture(args, prior, source_start, expected, unitmap, errors)
    return final_audit(args, prior, source_start, np, corpus, critical, expected, unitmap, base, old, oldraw, record, errors)

if __name__ == '__main__':
    raise SystemExit(main())
