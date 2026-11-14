"""Read-only, bounded 11:30 report auditor. No snapshot capture or repo writes.
Precheck (not a report): python audit.py --output precheck.json
Final: python audit.py --snapshot [historical staging path omitted]<root-final-snapshot>.json --output final-audit.json
The final snapshot must identify a complete committed formal tree. It is never created here.
"""
import argparse, collections, csv, datetime, hashlib, io, json, math, pathlib, subprocess, sys, tarfile
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parent.parent / 'immortal-defiance-translation'
BASE = pathlib.Path('[historical staging path omitted]')
BASE_SHA = 'faad62fddc175d43b1b006135a0b7b1cd44558701827edd7684bb62833ac55dd'
FORMAL = 'data/editorial/m5/local-20261101/progress-report-0830.json'
BASE_HEAD = '11afaa1fc22e4e1c828a8b7fc4bba84af47d5ab9'
SOURCES = ['project.json', 'data/editorial/patches.json', 'data/source/history/source-units-8E0A7047DCB2.jsonl']
def git(*args): return subprocess.check_output(['git', *args], cwd=R)
def sha(b): return hashlib.sha256(b).hexdigest()
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def tree(head):
    out = {}; blobs = {}; issues = []
    with tarfile.open(fileobj=io.BytesIO(git('archive', head, 'translation/en/units'))) as tf:
        for m in tf:
            if not m.isfile() or not m.name.endswith('.json'): continue
            b = tf.extractfile(m).read(); d = json.loads(b); uid = d['source_unit_id']
            if uid in out: issues.append([uid, 'duplicate source-unit file'])
            if pathlib.PurePosixPath(m.name).name != uid + '.json': issues.append([uid, 'file/unit identity mismatch'])
            out[uid] = d; blobs[uid] = b
    return out, blobs, issues

def inspect(ds, expected, unitmap):
    issues = []; statuses = collections.Counter(); seen_all = []; drafts = []; byvol = collections.Counter()
    for uid, d in sorted(ds.items()):
        statuses[d.get('status')] += 1
        if uid not in unitmap: issues.append([uid, 'unknown source unit']); continue
        segments = d.get('segments', []); seen = [p for seg in segments for p in seg.get('source_paragraph_ids', [])]
        if seen != expected[uid]: issues.append([uid, 'source paragraph completeness/order mismatch'])
        if len(set(seen)) != len(seen): issues.append([uid, 'duplicate paragraph coverage'])
        if d.get('source_critical_sha256', '').upper() != unitmap[uid].critical_sha256.upper(): issues.append([uid, 'source-critical hash mismatch'])
        if not segments or any(not isinstance(s.get('en'), str) or not s['en'].strip() for s in segments): issues.append([uid, 'empty English'])
        if d.get('status') == 'draft':
            drafts.append(uid); seen_all.extend(seen); byvol[unitmap[uid].volume_id] += 1
    if len(seen_all) != len(set(seen_all)): issues.append(['global', 'duplicate draft paragraph coverage'])
    return {'statuses': dict(statuses), 'drafts': len(drafts), 'source_paragraphs': len(set(seen_all)), 'issues': issues, 'units': drafts, 'by_volume': dict(byvol)}

def package_facts(head, errors):
    packages = json.loads(git('show', head + ':data/editorial/translation-work-packages.json'))['packages']
    rcpts = {x['receipt_id']: x for x in csv.DictReader(io.StringIO(git('show', head + ':data/governance/task-receipts.tsv').decode()), delimiter='\t')}
    checks = []; produced = []
    for p in packages:
        if p['m5']['status'] != 'produced': continue
        produced.append(p['scope_id']); rid = p['m5']['producer_receipt_id']; r = rcpts.get(rid)
        if not r: errors.append([p['scope_id'], 'missing producer receipt', rid]); continue
        actual = sha(git('show', head + ':' + r['output_path']))
        ok = all(r[k] == v for k,v in [('role','producer'),('stage','M5'),('scope_id',p['scope_id']),('status','completed')]) and actual.upper() == r['output_sha256'].upper()
        checks.append({'scope': p['scope_id'], 'receipt': rid, 'actual_sha256': actual, 'passed': ok})
        if not ok: errors.append([p['scope_id'], 'producer receipt/output mismatch'])
    states = {p['scope_id']: {'m5': p['m5']['status'], 'm6': p['m6']['status']} for p in packages}
    full = {p: json.loads(git('show', head + ':' + p))['status'] for p in ['data/editorial/m5-full-draft-snapshot.json','data/editorial/full-draft-approval.json','data/editorial/bilingual-edit-approval.json']}
    return {'total': len(packages), 'produced': len(produced), 'produced_scopes': produced, 'm5_accepted_packages': sum(p['m5']['status'] == 'accepted' for p in packages), 'states': states, 'producer_receipt_checks': checks, 'whole_book_statuses': full}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--snapshot', type=pathlib.Path); ap.add_argument('--output', required=True, type=pathlib.Path); args = ap.parse_args()
    started = now(); errors = []; warnings = []; basebytes = BASE.read_bytes(); base = json.loads(basebytes); formal = json.loads((R / FORMAL).read_bytes())
    if sha(basebytes) != BASE_SHA: errors.append('immutable08:30 raw snapshot hash changed')
    if base['head'] != BASE_HEAD: errors.append('immutable08:30 HEAD mismatch')
    for k in ['collected_at','head','stable','worktree','committed','metrics']:
        if formal[k] != base[k]: errors.append('enriched08:30/formal core mismatch: ' + k)
    if formal.get('capture_snapshot_sha256') != BASE_SHA: errors.append('formal08:30 raw capture binding mismatch')
    if formal.get('message_id') != 'Sentinel_fc6beffa31c881918b921291bf8264b2': errors.append('formal08:30 message identity mismatch')
    if base['worktree']['drafts'] != 1636 or base['worktree']['source_paragraphs'] != 95613: errors.append('08:30 counts mismatch')
    if base['metrics']['standard_3h_rate'] != 1730 / 3: errors.append('08:30 usable prior standard rate mismatch')
    source_start = {p: (R / p).read_bytes() for p in SOURCES}
    sys.path.insert(0, str(R / 'scripts')); import novel_pipeline as np
    _, _, _, _, corpus, critical = np._current_corpus_for_assembly()
    expected = collections.defaultdict(list); unitmap = {u.source_unit_id: u for u in corpus.units}
    for p in corpus.paragraphs: expected[p.source_unit_id].append(p.paragraph_id)
    if (len(corpus.units), len(corpus.paragraphs)) != (2079, 120697): errors.append('authoritative source denominator changed')
    metadata = [json.loads(x) for x in source_start[SOURCES[2]].decode().splitlines()]
    if len(metadata) != len(unitmap) or len({r['source_unit_id'] for r in metadata}) != len(metadata): errors.append('source metadata unit identity/count mismatch')
    for row in metadata:
        uid = row['source_unit_id']; u = unitmap.get(uid)
        if u is None or row['paragraph_count'] != len(expected[uid]) or row['critical_sha256'].upper() != u.critical_sha256.upper(): errors.append([uid,'history/current generated source mismatch'])
    old, oraw, oldfileissues = tree(base['head']); oldfacts = inspect(old, expected, unitmap)
    errors.extend(oldfileissues); errors.extend(oldfacts['issues'])
    if oldfacts['drafts'] != 1636 or oldfacts['source_paragraphs'] != 95613 or set(oldfacts['units']) != set(base['worktree']['units']): errors.append('08:30 pinned tree does not match immutable raw')
    if args.snapshot:
        sb = args.snapshot.read_bytes(); snapshot = json.loads(sb); head = snapshot['head']; collected = snapshot['collected_at']; ds, raw, fileissues = tree(head)
        facts = inspect(ds, expected, unitmap); errors.extend(fileissues)
        for p, bs in source_start.items():
            if bs != git('show', head + ':' + p): errors.append(p + ' current source input differs from final pin')
        for side in ['worktree','committed']:
            if any(snapshot[side][k] != facts[k] for k in ['statuses','drafts','source_paragraphs']): errors.append(side + ' counts differ from fixed pinned tree')
            if set(snapshot[side]['units']) != set(facts['units']): errors.append(side + ' draft IDs differ from fixed pinned tree')
            if snapshot[side]['bad']: errors.append(side + ' snapshot bad nonempty')
        if not snapshot.get('stable'): errors.append('final snapshot unstable')
        snapshot_identity = {'path': str(args.snapshot), 'sha256': sha(sb), 'collected_at': collected, 'head': head}
        stable = True; worktree_info = None
    else:
        head = git('rev-parse','HEAD').decode().strip(); ds, raw, fileissues = tree(head); committedfacts = inspect(ds, expected, unitmap); errors.extend(fileissues); errors.extend(committedfacts['issues'])
        initial = {p.name: p.read_bytes() for p in sorted((R / 'translation/en/units').glob('*.json'))}; ds = {}; raw = {}; fileissues=[]
        for name, bs in initial.items():
            d = json.loads(bs); uid = d['source_unit_id']
            if uid in ds: fileissues.append([uid,'duplicate current source-unit file'])
            if name != uid + '.json': fileissues.append([uid,'file/unit identity mismatch'])
            ds[uid] = d; raw[uid] = bs
        facts = inspect(ds, expected, unitmap); errors.extend(fileissues); collected = now()
        ending = {p.name: p.read_bytes() for p in sorted((R / 'translation/en/units').glob('*.json'))}
        stable = initial == ending and head == git('rev-parse','HEAD').decode().strip()
        worktree_info = {'stable_during_read': stable, 'committed': {k:v for k,v in committedfacts.items() if k != 'units'}}; snapshot_identity = None
        if not stable: warnings.append('live precheck changed during read; not a reporting snapshot or baseline')
    errors.extend(facts['issues']); baseids = set(base['worktree']['units']); newids = set(facts['units']) - baseids; missing = sorted(baseids - set(facts['units']))
    if missing: errors.append('08:30 draft coverage missing from current report scope')
    revisions = []; file_revisions = []; body = lambda d: [d.get('chapter_title_en'), [(x.get('target_segment_id'),x.get('en')) for x in d['segments']]]
    for uid in sorted(baseids & set(ds)):
        if raw[uid] != oraw[uid]: file_revisions.append(uid)
        if body(ds[uid]) != body(old[uid]):
            before = {x.get('target_segment_id'):x.get('en') for x in old[uid]['segments']}; after = {x.get('target_segment_id'):x.get('en') for x in ds[uid]['segments']}
            revisions.append({'uid':uid,'title_changed':ds[uid].get('chapter_title_en') != old[uid].get('chapter_title_en'), 'changed_segments':sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k)), 'old_sha256':sha(oraw[uid]),'new_sha256':sha(raw[uid]),'source_coverage_unchanged':[p for x in old[uid]['segments'] for p in x['source_paragraph_ids']] == [p for x in ds[uid]['segments'] for p in x['source_paragraph_ids']]})
    delta = facts['source_paragraphs'] - 95613; priorrate = base['metrics']['standard_3h_rate']; elapsed = (datetime.datetime.fromisoformat(collected) - datetime.datetime.fromisoformat(base['collected_at'])).total_seconds()
    metrics = {'percent': facts['source_paragraphs']/120697*100, 'unit_percent': facts['drafts']/2079*100,'new_drafts':facts['drafts']-1636,'new_paragraphs':delta,'percentage_points':delta/120697*100,'standard_3h_rate':delta/3,'rate_change_percent':((delta/3)/priorrate-1)*100 if priorrate else None,'actual_elapsed_seconds':elapsed,'actual_elapsed_rate_context_only':delta*3600/elapsed if elapsed > 0 else None,'actual_interval_minus_standard_seconds':elapsed-10800}
    if args.snapshot:
        for k,v in metrics.items():
            if k not in ['actual_elapsed_seconds','actual_elapsed_rate_context_only','actual_interval_minus_standard_seconds']:
                got=snapshot['metrics'].get(k)
                if not isinstance(got,(int,float)) or not math.isclose(got,v,rel_tol=1e-12,abs_tol=1e-10): errors.append(k + ' snapshot arithmetic mismatch')
    packages = package_facts(head, errors)
    if not all((R / p).read_bytes() == bs for p,bs in source_start.items()): errors.append('source inputs changed during audit')
    result = {'kind':'final-fixed-report-audit' if args.snapshot else 'bounded-precheck-NOT-report-snapshot','audit_started_at':started,'audit_finished_at':now(),'snapshot':snapshot_identity,'head':head,'worktree_precheck':worktree_info,'source':{'units':len(corpus.units),'paragraphs':len(corpus.paragraphs),'critical_sha256':critical,'metadata_sha256':sha(source_start[SOURCES[2]])},'facts':{k:v for k,v in facts.items() if k!='units'},'adjacent_fixed_baseline':{'raw_path':str(BASE),'raw_sha256':sha(basebytes),'formal_path':FORMAL,'raw_and_formal_intentionally_not_byte_identical':basebytes != (R/FORMAL).read_bytes(),'collected_at':base['collected_at'],'head':base['head'],'drafts':1636,'source_paragraphs':95613,'standard_3h_rate':priorrate,'message_id':formal['message_id'],'sent_at_utc':formal['sent_at_utc']},'metrics' if args.snapshot else 'precheck_context_not_fixed_window_metrics':metrics,'new_draft_ids_since_0830':sorted(newids),'baseline_missing':missing,'existing_body_revisions_since_0830':revisions,'existing_whole_file_revisions_since_0830':file_revisions,'packages':packages,'errors':errors,'warnings':warnings,'limits':'Mechanical completeness/source binding/count/receipt audit only, not literary acceptance. No candidate files outside formal translation/en/units counted. Existing body revisions add zero source coverage. Standard3h rate and exact-elapsed rate are distinct; speed change compares adjacent standard rates, not cumulative completion. No report sent, no formal edits, no remote operations.'}
    with args.output.open('x') as f: f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['packages','new_draft_ids_since_0830','existing_body_revisions_since_0830']},ensure_ascii=False,indent=2)); print('PACKAGE_COUNTS',packages['produced'],packages['total'],'ACCEPTED',packages['m5_accepted_packages'],'BODY_REVISIONS',len(revisions),'RECEIPT_PASSED',all(x['passed'] for x in packages['producer_receipt_checks']))
    return bool(errors)
if __name__ == '__main__': raise SystemExit(main())
