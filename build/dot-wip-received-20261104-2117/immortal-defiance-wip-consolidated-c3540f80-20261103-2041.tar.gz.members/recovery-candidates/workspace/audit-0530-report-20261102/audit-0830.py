"""Reusable M5 read-only scheduled capture/audit (historical filename retained).

All modes require --config <explicit pinned adjacent-report config>.
Prepare identity only: --baseline-only --output <scratch>/baseline-preparation-<slot>.json
Root at actual slot: --capture --fixed-head <actual full HEAD> --output <scratch>/raw-<slot>.json
Audit immutable raw: --snapshot <raw> --expect-head <HEAD> --expect-sha <SHA256> --output <scratch>/final-audit-<slot>.json
No synthetic/missing snapshots, live-count preparation, formal writes or Git mutations.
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
# Set only by explicit --config; no implicit historical baseline or speed fallback.
CONFIG = None
CONFIG_PATH = None
CONFIG_SHA = None
BASE = BASE_SHA = BASE_HEAD = BASE_COLLECTED = None
BASE_PARAS = BASE_DRAFTS = BASE_FORMAL = BASE_AUDIT = BASE_AUDIT_SHA = None
BASE_MESSAGE = BASE_SENT = BASE_RATE = None
BASE_SLOT = SLOT = EARLIEST_CAPTURE = None
SOURCE_UNITS = 2079
SOURCE_PARAS = 120697
HISTORY_SHA = '8e0a7047dcb2b6a968360736c9c8f6b8f2ce8a27a87b0ecb0be37d7a449e6141'
SOURCES = ['project.json', 'data/editorial/patches.json', 'data/source/history/source-units-8E0A7047DCB2.jsonl']
def parse_utc(value):
    parsed = dt.datetime.fromisoformat(value)
    if parsed.tzinfo is None or parsed.utcoffset() != dt.timedelta(0):
        raise ValueError('All configuration/capture timestamps must explicitly use UTC')
    return parsed

def configure(path):
    """Only small explicit config files, not a registry or inferred latest report."""
    global CONFIG, CONFIG_PATH, CONFIG_SHA, BASE, BASE_SHA, BASE_HEAD, BASE_COLLECTED
    global BASE_PARAS, BASE_DRAFTS, BASE_FORMAL, BASE_AUDIT, BASE_AUDIT_SHA
    global BASE_MESSAGE, BASE_SENT, BASE_RATE, BASE_SLOT, SLOT, EARLIEST_CAPTURE
    path = path.resolve()
    if path.parent != HERE or path.is_symlink():
        raise ValueError('--config must be an ordinary file directly in existing audit directory')
    raw = path.read_bytes(); c = json.loads(raw); b = c['baseline']
    def local(name):
        if pathlib.PurePosixPath(name).name != name or name in ('', '.', '..'):
            raise ValueError('Baseline evidence must be an explicit filename in existing audit directory')
        return HERE / name
    for k in ['raw_sha256', 'final_audit_sha256', 'formal_sha256']:
        if not re.fullmatch(r'[0-9a-f]{64}', b[k]):
            raise ValueError('Invalid pinned ' + k)
    if not re.fullmatch(r'[0-9a-f]{40}', b['head']):
        raise ValueError('Invalid pinned baseline HEAD')
    for k in ['raw_bytes', 'drafts', 'source_paragraphs']:
        if type(b[k]) is not int or b[k] < 0:
            raise ValueError('Invalid baseline integer: ' + k)
    fp = pathlib.PurePosixPath(b['formal_path'])
    if fp.is_absolute() or '..' in fp.parts or not b['formal_path'].startswith('data/editorial/'):
        raise ValueError('Formal baseline must be a project-relative editorial path')
    SLOT = parse_utc(c['report_slot_utc']); BASE_SLOT = parse_utc(b['report_slot_utc'])
    BASE_COLLECTED = b['collected_at']; collected = parse_utc(BASE_COLLECTED)
    if SLOT <= BASE_SLOT or SLOT <= collected:
        raise ValueError('Requested slot must follow the explicit adjacent baseline slot/capture')
    rate = b['actual_elapsed_source_paragraphs_per_hour']
    if rate is not None and (type(rate) not in (int, float) or not math.isfinite(rate) or rate < 0):
        raise ValueError('Baseline speed must be finite nonnegative actual elapsed rate or null')
    comparison = c.get('speed_comparison')
    if comparison is not None and (not isinstance(comparison, dict) or
            comparison.get('enabled') is not False or
            not isinstance(comparison.get('reason'), str) or
            not comparison['reason'].startswith('unavailable: ')):
        raise ValueError('speed_comparison may only explicitly disable comparison with an unavailable reason')
    CONFIG = c; CONFIG_PATH = path; CONFIG_SHA = sha(raw)
    BASE = local(b['raw_file']); BASE_SHA = b['raw_sha256']; BASE_HEAD = b['head']
    BASE_PARAS = b['source_paragraphs']; BASE_DRAFTS = b['drafts']; BASE_FORMAL = b['formal_path']
    BASE_AUDIT = local(b['final_audit_file']); BASE_AUDIT_SHA = b['final_audit_sha256']
    BASE_MESSAGE = b['delivery']['message_id']; BASE_SENT = b['delivery']['created_at']; BASE_RATE = rate
    parse_utc(BASE_SENT)
    EARLIEST_CAPTURE = SLOT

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
        raise ValueError('All output must be directly in existing authorized audit-0530-report-20261102 scratch directory')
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

def formal_metrics_match(raw, formal, audit, baseline_config):
    """Permit only the pinned 9h baseline's two explicitly declared reporting corrections."""
    expected = dict(raw['metrics'])
    overrides = baseline_config.get('formal_metric_overrides', {})
    if overrides:
        permitted = {'rate_change_percent': None,
                     'speed_comparison_status': 'unavailable: adjacent 3h timed snapshots missing; observed window approximately nine hours'}
        if overrides != permitted:
            return False
        try:
            previous = audit['adjacent_scheduled_baseline']
            nominal = (parse_utc(raw['report_slot_utc']) - parse_utc(previous['report_slot_utc'])).total_seconds()
            elapsed = (parse_utc(raw['collected_at']) - parse_utc(raw['baseline_collected_at'])).total_seconds()
            if (nominal != 32400 or raw['metrics']['scheduled_slot_interval_seconds'] != nominal or
                    previous['collected_at'] != raw['baseline_collected_at'] or elapsed <= 0 or
                    not math.isclose(raw['metrics']['actual_elapsed_seconds'], elapsed, rel_tol=1e-12)):
                return False
        except (KeyError, TypeError, ValueError):
            return False
        expected.update(overrides)
    return formal.get('metrics') == expected

def baseline_evidence(errors):
    """Identity/semantic binding only; does not count any live/formal tree or replay QA."""
    bs = BASE.read_bytes(); b = json.loads(bs)
    fb = (R / BASE_FORMAL).read_bytes(); f = json.loads(fb)
    ab = BASE_AUDIT.read_bytes(); a = json.loads(ab)
    cfg = CONFIG['baseline']
    if sha(bs) != BASE_SHA or len(bs) != cfg['raw_bytes']:
        errors.append('adjacent immutable raw identity mismatch')
    if b['head'] != BASE_HEAD or b['collected_at'] != BASE_COLLECTED or b.get('report_slot_utc') != BASE_SLOT.isoformat():
        errors.append('adjacent raw fixed HEAD/time/slot mismatch')
    if not b.get('stable') or b.get('capture_errors') or not b.get('fixed_formal_bytes_equal_live_before_after'):
        errors.append('adjacent raw lacks stable successful fixed-tree capture')
    for side in ('worktree', 'committed'):
        s = b[side]
        if (s['drafts'], s['source_paragraphs']) != (BASE_DRAFTS, BASE_PARAS) or s['statuses'] != {'draft': BASE_DRAFTS} or s['bad']:
            errors.append('adjacent raw ' + side + ' facts mismatch')
        if len(s['units']) != BASE_DRAFTS or len(set(s['units'])) != BASE_DRAFTS:
            errors.append('adjacent raw ' + side + ' identity/duplicate mismatch')
    if set(b['worktree']['units']) != set(b['committed']['units']):
        errors.append('adjacent raw committed/worktree IDs differ')
    if sha(fb) != cfg['formal_sha256']:
        errors.append('adjacent enriched formal identity mismatch')
    # Both actual supported structures: legacy raw mirror, or enriched fixed_head/facts.
    formal_head = f.get('fixed_head', f.get('head'))
    if formal_head != BASE_HEAD or f.get('collected_at') != BASE_COLLECTED or f.get('immutable_capture_sha256') != BASE_SHA:
        errors.append('adjacent enriched formal/raw HEAD/time/hash binding mismatch')
    if not formal_metrics_match(b, f, a, cfg):
        errors.append('adjacent enriched formal/raw metrics mismatch outside explicitly verified reporting corrections')
    ff = f.get('facts', f.get('committed', {}))
    if any(ff.get(k) != b['committed'][k] for k in ('statuses', 'drafts', 'source_paragraphs')):
        errors.append('adjacent enriched formal/raw coverage facts mismatch')
    delivery = f.get('delivery', {})
    if any(delivery.get(k) != v for k, v in [('message_id', BASE_MESSAGE), ('created_at', BASE_SENT), ('status', 'accepted')]):
        errors.append('adjacent actual delivery identity/time/status mismatch')
    if sha(ab) != BASE_AUDIT_SHA or a.get('errors') or a.get('warnings'):
        errors.append('adjacent existing final audit identity/result mismatch')
    if any(a['snapshot'].get(k) != v for k, v in [('sha256', BASE_SHA), ('bytes', len(bs)), ('head', BASE_HEAD), ('collected_at', BASE_COLLECTED)]):
        errors.append('adjacent existing final audit/raw binding mismatch')
    if any(a['facts'].get(k) != b['committed'][k] for k in ('statuses', 'drafts', 'source_paragraphs')) or a.get('metrics') != b['metrics']:
        errors.append('adjacent existing final audit/raw facts/metrics mismatch')
    # Intentionally only this exact metric. No context-rate or hard-divided fallback.
    got = b['metrics'].get('actual_elapsed_source_paragraphs_per_hour')
    if BASE_RATE is None:
        if got is not None: errors.append('configured null prior actual rate differs from baseline raw')
    elif type(got) not in (int, float) or not math.isclose(got, BASE_RATE, rel_tol=1e-12):
        errors.append('configured prior actual elapsed rate differs from baseline raw')
    record = {'raw_path': str(BASE), 'raw_bytes': len(bs), 'raw_sha256': sha(bs),
              'formal_path': BASE_FORMAL, 'formal_sha256': sha(fb),
              'raw_and_enriched_formal_intentionally_differ': bs != fb,
              'head': BASE_HEAD, 'report_slot_utc': BASE_SLOT.isoformat(), 'collected_at': BASE_COLLECTED,
              'drafts': BASE_DRAFTS, 'source_paragraphs': BASE_PARAS, 'percent': BASE_PARAS / SOURCE_PARAS * 100,
              'actual_elapsed_source_paragraphs_per_hour': BASE_RATE,
              'prior_rate_metric_used': 'actual_elapsed_source_paragraphs_per_hour ONLY; never context rate',
              'message_id': BASE_MESSAGE, 'sent_at_utc': BASE_SENT,
              'final_audit_path': str(BASE_AUDIT), 'final_audit_sha256': sha(ab),
              'is_explicit_adjacent_scheduled_report': True}
    return b, record

def baseline(expected, unitmap, prior, errors):
    b, record = baseline_evidence(errors)
    old, raw, issues = fixed_tree(BASE_HEAD)
    facts = prior.inspect(old, expected, unitmap)
    errors.extend(issues + facts['issues'])
    verify_snapshot_side(b, facts, errors, 'adjacent baseline')
    if facts['drafts'] != BASE_DRAFTS or facts['source_paragraphs'] != BASE_PARAS:
        errors.append('adjacent baseline fixed complete-draft counts mismatch')
    return b, old, raw, facts, record

def metrics(facts, collected):
    elapsed = (parse_utc(collected) - parse_utc(BASE_COLLECTED)).total_seconds()
    delta = facts['source_paragraphs'] - BASE_PARAS
    rate = delta * 3600 / elapsed if elapsed > 0 else None
    compare = (rate / BASE_RATE - 1) * 100 if rate is not None and BASE_RATE is not None and BASE_RATE > 0 else None
    status = 'available: current/prior adjacent actual-elapsed source-paragraphs-per-hour rates'
    if rate is None: status = 'unavailable: nonpositive actual elapsed interval'
    elif BASE_RATE is None: status = 'unavailable: adjacent baseline prior actual elapsed rate is null'
    elif BASE_RATE == 0: status = 'unavailable: adjacent baseline prior actual elapsed rate is zero'
    if CONFIG.get('speed_comparison', {}).get('enabled') is False:
        compare = None
        status = CONFIG['speed_comparison']['reason']
    nominal = (SLOT - BASE_SLOT).total_seconds()
    return {'percent': facts['source_paragraphs'] / SOURCE_PARAS * 100,
            'unit_percent': facts['drafts'] / SOURCE_UNITS * 100,
            'new_drafts_since_baseline': facts['drafts'] - BASE_DRAFTS,
            'new_paragraphs_since_baseline': delta,
            'percentage_points_since_baseline': delta / SOURCE_PARAS * 100,
            'actual_elapsed_seconds': elapsed, 'actual_elapsed_hours': elapsed / 3600,
            'actual_elapsed_source_paragraphs_per_hour': rate,
            'scheduled_slot_interval_seconds': nominal,
            'elapsed_deviation_from_scheduled_interval_seconds': elapsed - nominal,
            'previous_adjacent_actual_elapsed_rate': BASE_RATE, 'rate_change_percent': compare,
            'speed_comparison_status': status,
            'collected_minus_scheduled_slot_seconds': (parse_utc(collected) - SLOT).total_seconds(),
            'window_basis': 'actual collected_at minus explicit adjacent ' + BASE_COLLECTED + '; disclose duration/deviation, never divide by hard-coded 3h'}

def source_unchanged(source_start, errors):
    for p, bs in source_start.items():
        if (R / p).read_bytes() != bs:
            errors.append(p + ': source input changed during bounded operation')

def capture(args, prior, source_start, expected, unitmap, errors):
    started = now()
    if dt.datetime.fromisoformat(started) < EARLIEST_CAPTURE:
        raise ValueError('Real scheduled capture is prohibited before ' + EARLIEST_CAPTURE.isoformat())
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
           'report_slot_utc': SLOT.isoformat(), 'report_configuration_sha256': CONFIG_SHA, 'head': args.fixed_head, 'stable': stable and equal and not errors,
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
                               'existed_at_adjacent_baseline': uid in baseids,
                               'new_unit_already_counted_once': uid in newids,
                               'additional_coverage': 0})
    return {'distinct_existing_body_revised_ids': sorted({e['uid'] for e in events if e['existed_at_adjacent_baseline']}),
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
    if s.get('report_slot_utc') != SLOT.isoformat() or s.get('report_configuration_sha256') != CONFIG_SHA:
        errors.append('raw requested slot/configuration identity mismatch')
    if parse_utc(s.get('capture_started_at', collected)) < EARLIEST_CAPTURE:
        errors.append('raw capture started before authorized real cutoff')
    if dt.datetime.fromisoformat(collected) < EARLIEST_CAPTURE:
        errors.append('raw was captured before authorized real cutoff')
    if dt.datetime.fromisoformat(collected) > dt.datetime.now(dt.timezone.utc):
        errors.append('raw capture time lies in future')
    if s.get('baseline_raw_sha256') != BASE_SHA or s.get('baseline_collected_at') != BASE_COLLECTED:
        errors.append('new capture does not explicitly bind authentic last scheduled baseline')
    ds, raw, issues = fixed_tree(head)
    facts = prior.inspect(ds, expected, unitmap)
    errors.extend(issues + facts['issues'] + s.get('capture_errors', []))
    verify_snapshot_side(s, facts, errors, 'scheduled fixed final')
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
            errors.append('ambiguous unbound legacy delta metric prohibited: ' + forbidden)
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
    out = {'kind': 'final-fixed-scheduled-report-audit-NOT-literary-acceptance', 'audit_started_at': started, 'audit_finished_at': now(),
           'snapshot': {'path': str(args.snapshot), 'sha256': sha(sb), 'bytes': len(sb), 'head': head, 'collected_at': collected},
           'report_slot_utc': SLOT.isoformat(), 'report_configuration_sha256': CONFIG_SHA,
           'adjacent_scheduled_baseline': baseline_record,
           'source': {'units': SOURCE_UNITS, 'paragraphs': SOURCE_PARAS, 'critical_sha256': critical, 'metadata_sha256': HISTORY_SHA},
           'facts': {k: v for k, v in facts.items() if k != 'units'}, 'metrics': m,
           'new_draft_ids_since_baseline': sorted(newids), 'baseline_missing': missing,
           'existing_body_net_revisions_since_baseline': net_revisions,
           'existing_body_net_revision_distinct_count': len(net_revisions),
           'existing_whole_file_net_revisions_since_baseline': file_revisions,
           'historical_formal_revisions_since_baseline': history,
           'packages': packages, 'alignment': alignment, 'metadata_separate': meta,
           'latest_git_checked_at_audit': latest, 'latest_git_is_capture_head': latest == head,
           'private_drive_backup': {'status': 'pending separate root-supplied verified receipt; not inferred from local Git',
                                    'backup_may_lag_live_report': True},
           'errors': errors, 'warnings': warnings,
           'limits': 'Mechanical source/coverage/count/receipt/hash audit only. Candidates outside formal unit directory excluded; metadata separate; revisions zero additional coverage; draft/produced not accepted. Uses only the configured immutable adjacent scheduled snapshot, not ad-hoc/checksnap observations. Both speed and any comparison use actual elapsed source-paragraphs-per-hour rates; null/zero prior rates cannot provide a ratio. No hard-coded 3h division. No formal edits, commits, uploads or user messages.'}
    write_scratch(args.output, out)
    print(json.dumps({'output': str(args.output), 'sha256': sha(args.output.read_bytes()), 'snapshot': out['snapshot'], 'facts': out['facts'],
                      'metrics': m, 'net_existing_revision_count': len(net_revisions), 'historical_existing_revised_ids': history['distinct_existing_body_revised_ids'],
                      'new_unit_repair_ids': history['distinct_new_units_repaired_after_first_formal_ids'], 'packages_produced': packages['produced'],
                      'accepted_packages': packages['m5_accepted_packages'], 'errors': errors, 'warnings': warnings}, ensure_ascii=False, indent=2))
    return bool(errors)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config', required=True, type=pathlib.Path)
    modes = ap.add_mutually_exclusive_group(required=True)
    modes.add_argument('--baseline-only', action='store_true')
    modes.add_argument('--capture', action='store_true')
    modes.add_argument('--snapshot', type=pathlib.Path)
    ap.add_argument('--fixed-head'); ap.add_argument('--expect-head'); ap.add_argument('--expect-sha')
    ap.add_argument('--output', required=True, type=pathlib.Path)
    args = ap.parse_args()
    configure(args.config)
    # Before ANY baseline/source/live count read. Reading explicit small config is safe.
    if args.capture and dt.datetime.now(dt.timezone.utc) < EARLIEST_CAPTURE:
        raise ValueError('Do not capture early: earliest real root capture is ' + EARLIEST_CAPTURE.isoformat())
    errors = []
    if args.baseline_only:
        _, record = baseline_evidence(errors)
        out = {'kind': 'adjacent-evidence-identity-preparation-ONLY-no-live-count-or-QA-replay',
               'prepared_at': now(), 'report_slot_utc': SLOT.isoformat(),
               'configuration': {'path': str(CONFIG_PATH), 'sha256': CONFIG_SHA},
               'adjacent_scheduled_baseline': record,
               'calculation_contract': {'denominator': 'complete draft source paragraphs / 120697; units / 2079 secondary',
                    'adjacent_net_delta': 'final complete draft coverage/count minus explicit baseline',
                    'actual_elapsed_rate': 'net source-paragraph delta * 3600 / (actual collected_at - baseline collected_at)',
                    'rate_change_percent': '(current_actual_elapsed_rate / prior_actual_elapsed_rate - 1) * 100 only for finite positive prior rate',
                    'revision_coverage': 'zero; count each complete new draft once'},
               'capture_not_before': EARLIEST_CAPTURE.isoformat(), 'errors': errors,
               'limits': 'Only explicit adjacent raw/formal/existing-audit identity and semantic bindings checked. No current source/formal unit read, full-history QA, capture, formal write, commit, upload, acceptance or user message.'}
        write_scratch(args.output, out)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return bool(errors)
    prior = load_predecessor()
    source_start, np, corpus, critical, expected, unitmap = source_context(errors)
    base, old, oldraw, facts, record = baseline(expected, unitmap, prior, errors)
    if args.capture:
        return capture(args, prior, source_start, expected, unitmap, errors)
    return final_audit(args, prior, source_start, np, corpus, critical, expected, unitmap, base, old, oldraw, record, errors)

if __name__ == '__main__':
    raise SystemExit(main())
