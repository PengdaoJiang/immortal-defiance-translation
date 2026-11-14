"""Read-only, bounded 17:30 report auditor. No snapshot capture or repo writes.
Baseline preparation (not a live capture/report): python audit.py --baseline-only --output baseline-preparation.json
Final: python audit.py --snapshot [historical staging path omitted]<root-final-snapshot>.json --output final-audit.json
The final snapshot must identify a complete committed formal tree. It is never created here.
"""
import argparse, collections, csv, datetime, hashlib, io, json, math, pathlib, re, subprocess, sys, tarfile
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parent.parent / 'immortal-defiance-translation'
BASE = pathlib.Path('[historical staging path omitted]')
BASE_SHA = '9ceafa7a44b137f38668bb13c76dd9460d16894e5ff88198b0eaf844ad564b6a'
FORMAL = 'data/editorial/m5/local-20261101/progress-report-1430.json'
BASE_HEAD = '233fb62577125706c0695bd37b59f0f9c2776e48'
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
        targets = [seg.get('target_segment_id') for seg in segments]
        if len(targets) != len(set(targets)) or targets != [f'{uid}-T{i:04d}' for i in range(1,len(segments)+1)]: issues.append([uid, 'target segment identity/order/duplicates mismatch'])
        if seen != expected[uid]: issues.append([uid, 'source paragraph completeness/order mismatch'])
        if len(set(seen)) != len(seen): issues.append([uid, 'duplicate paragraph coverage'])
        if d.get('source_critical_sha256', '').upper() != unitmap[uid].critical_sha256.upper(): issues.append([uid, 'source-critical hash mismatch'])
        if not segments or any(not isinstance(s.get('en'), str) or not s['en'].strip() for s in segments): issues.append([uid, 'empty English'])
        if d.get('status') == 'draft':
            drafts.append(uid); seen_all.extend(seen); byvol[unitmap[uid].volume_id] += 1
    if len(seen_all) != len(set(seen_all)): issues.append(['global', 'duplicate draft paragraph coverage'])
    return {'statuses': dict(statuses), 'drafts': len(drafts), 'source_paragraphs': len(set(seen_all)), 'issues': issues, 'units': drafts, 'by_volume': dict(byvol)}

def alignment_facts(head, ds, unitmap, errors):
    rows = list(csv.DictReader(io.StringIO(git('show', head + ':data/alignment/status.tsv').decode()), delimiter='\t'))
    ids = [r['source_unit_id'] for r in rows]
    if len(ids) != len(set(ids)): errors.append('duplicate alignment-status unit rows')
    if set(ids) != set(ds): errors.append('alignment-status/formal unit ID set mismatch')
    for row in rows:
        uid = row['source_unit_id']; d = ds.get(uid); u = unitmap.get(uid)
        if d is None or u is None: continue
        if row['translation_status'] != d['status'] or row['source_critical_sha256'].upper() != u.critical_sha256.upper() or row['volume_id'] != u.volume_id:
            errors.append([uid, 'alignment-status/stage/source binding mismatch'])
    return {'rows': len(rows), 'statuses': dict(collections.Counter(r['translation_status'] for r in rows)), 'unique_units': len(set(ids))}

def package_facts(head, errors):
    packages = json.loads(git('show', head + ':data/editorial/translation-work-packages.json'))['packages']
    receipt_rows = list(csv.DictReader(io.StringIO(git('show', head + ':data/governance/task-receipts.tsv').decode()), delimiter='\t'))
    rcpts = {x['receipt_id']: x for x in receipt_rows}
    if len(receipt_rows) != len(rcpts): errors.append('duplicate governance receipt IDs')
    checks = []; produced = []
    for p in packages:
        if p['m5']['status'] != 'produced': continue
        produced.append(p['scope_id']); rid = p['m5']['producer_receipt_id']; r = rcpts.get(rid)
        if not r: errors.append([p['scope_id'], 'missing producer receipt', rid]); continue
        actual = sha(git('show', head + ':' + r['output_path']))
        task_syntax = bool(re.fullmatch(r'/root(?:/[a-zA-Z0-9_-]+)*|[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}', r['task_id']))
        path_ok = r['output_path'].startswith(('data/','docs/')) and '..' not in pathlib.PurePosixPath(r['output_path']).parts
        ok = all(r[k] == v for k,v in [('role','producer'),('stage','M5'),('scope_id',p['scope_id']),('status','completed')]) and actual.upper() == r['output_sha256'].upper() and task_syntax and path_ok and not r['review_of_receipt_id']
        checks.append({'scope': p['scope_id'], 'receipt': rid, 'task_id': r['task_id'], 'role': r['role'], 'stage': r['stage'], 'status': r['status'], 'output_path': r['output_path'], 'actual_sha256': actual, 'passed': ok})
        if not ok: errors.append([p['scope_id'], 'producer receipt/output mismatch'])
    states = {p['scope_id']: {'m5': p['m5']['status'], 'm6': p['m6']['status']} for p in packages}
    full = {p: json.loads(git('show', head + ':' + p))['status'] for p in ['data/editorial/m5-full-draft-snapshot.json','data/editorial/full-draft-approval.json','data/editorial/bilingual-edit-approval.json']}
    if len(packages) != 14 or len(produced) != 11: errors.append('expected 11 of 14 actually-produced packages changed; inspect before claiming')
    if any(p['m5']['status'] == 'accepted' for p in packages): errors.append('M5 accepted package count unexpectedly nonzero')
    if any(p['m6']['status'] != 'not-started' for p in packages): errors.append('M6 package unexpectedly started')
    if any(v != 'not-started' for v in full.values()): errors.append('whole-book draft/approval/bilingual status unexpectedly started')
    return {'total': len(packages), 'produced': len(produced), 'produced_scopes': produced, 'm5_accepted_packages': sum(p['m5']['status'] == 'accepted' for p in packages), 'states': states, 'producer_receipt_checks': checks, 'whole_book_statuses': full}

def metadata_facts(head, corpus, np, errors):
    """Metadata is checked separately and never added to 120697/2079."""
    source = np.build_metadata_source(corpus)
    raw = git('show', head + ':translation/en/metadata.json'); d = json.loads(raw)
    expected = [x['source_id'] for x in source['items']]
    seen = [x for seg in d.get('segments',[]) for x in seg.get('source_ids',[])]
    issues = []
    if len(expected) != 23: issues.append('metadata source total not 23')
    if d.get('source_metadata_sha256','').upper() != source['source_metadata_sha256'].upper(): issues.append('metadata source hash mismatch')
    if seen != expected or len(seen) != len(set(seen)): issues.append('metadata coverage/order/duplicates mismatch')
    if d.get('status') != 'draft': issues.append('metadata status not draft')
    if any(not isinstance(seg.get('en'),str) or not seg['en'].strip() for seg in d.get('segments',[])): issues.append('metadata empty English')
    errors.extend(issues)
    return {'status':d.get('status'),'source_items':len(expected),'covered_source_items':len(set(seen)),'sha256':sha(raw),'source_sha256':source['source_metadata_sha256'],'issues':issues,'excluded_from_novel_unit_and_paragraph_denominators':True}

def current_binding(head, pinned_raw, expected, unitmap, errors, warnings):
    """Bounded direct read, never a report capture, with explicit post-capture drift."""
    started_head = git('rev-parse','HEAD').decode().strip()
    root = R / 'translation/en/units'
    paths = sorted(root.rglob('*')); other = [str(p.relative_to(root)) for p in paths if not p.is_file() or (p.suffix != '.json' and p.name != '.gitkeep')]
    files = [p for p in paths if p.is_file() and p.suffix == '.json']
    if any(p.is_symlink() for p in paths): errors.append('current formal directory contains symlink')
    if other: errors.append(['unexpected current formal unit directory entries',other])
    raw_by_name = {str(p.relative_to(root)):p.read_bytes() for p in files}; ds = {}; raws = {}
    for name,bs in raw_by_name.items():
        d = json.loads(bs); uid = d['source_unit_id']
        if uid in ds or name != uid + '.json': errors.append([uid,'current file identity/duplicate mismatch'])
        ds[uid] = d; raws[uid] = bs
    facts = inspect(ds,expected,unitmap); errors.extend(facts['issues'])
    end = {str(p.relative_to(root)):p.read_bytes() for p in sorted(root.rglob('*.json'))}
    ended_head = git('rev-parse','HEAD').decode().strip(); stable = raw_by_name == end and started_head == ended_head
    changed = sorted(uid for uid in raws.keys() & pinned_raw.keys() if raws[uid] != pinned_raw[uid])
    added = sorted(raws.keys() - pinned_raw.keys()); missing = sorted(pinned_raw.keys() - raws.keys())
    equal = not changed and not added and not missing
    if not stable or not equal: warnings.append('bounded current files differ/change after immutable root capture; pinned snapshot remains report scope; inspect current_binding')
    return {'kind':'bounded-current-bytes-binding-NOT-report-or-baseline-capture','head_before':started_head,'head_after':ended_head,'fixed_head':head,'stable_during_read':stable,'all_current_unit_bytes_equal_fixed_pin':equal,'file_count':len(raws),'different_existing_unit_bytes':changed,'postcapture_added_units':added,'missing_fixed_units':missing,'facts':{k:v for k,v in facts.items() if k!='units'}}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--snapshot', type=pathlib.Path); ap.add_argument('--baseline-only', action='store_true'); ap.add_argument('--output', required=True, type=pathlib.Path); args = ap.parse_args()
    started = now(); errors = []; warnings = []; basebytes = BASE.read_bytes(); base = json.loads(basebytes); formal = json.loads((R / FORMAL).read_bytes())
    if sha(basebytes) != BASE_SHA: errors.append('immutable14:30 raw snapshot hash changed')
    if base['head'] != BASE_HEAD: errors.append('immutable14:30 HEAD mismatch')
    for k in ['collected_at','head','stable','worktree','committed','metrics']:
        if formal[k] != base[k]: errors.append('enriched14:30/formal core mismatch: ' + k)
    if formal.get('immutable_capture_sha256') != BASE_SHA: errors.append('formal14:30 raw capture binding mismatch')
    if formal.get('delivery', {}).get('message_id') != 'Sentinel_c41552b1773c8191ac58780eaa8d4215': errors.append('formal14:30 message identity mismatch')
    if base['worktree']['drafts'] != 1697 or base['worktree']['source_paragraphs'] != 98960: errors.append('14:30 counts mismatch')
    if base['metrics']['standard_3h_rate'] != 1918 / 3: errors.append('14:30 usable prior standard rate mismatch')
    if base['collected_at'] != '2026-11-01T14:29:04.780355+00:00': errors.append('14:30 exact capture mismatch')
    if base['metrics']['new_drafts'] != 34 or base['metrics']['new_paragraphs'] != 1918: errors.append('14:30 prior window deltas mismatch')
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
    if oldfacts['drafts'] != 1697 or oldfacts['source_paragraphs'] != 98960 or set(oldfacts['units']) != set(base['worktree']['units']): errors.append('14:30 pinned tree does not match immutable raw')
    if not base.get('stable'): errors.append('immutable14:30 raw was not stable')
    for side in ['worktree','committed']:
        if any(base[side][k] != oldfacts[k] for k in ['statuses','drafts','source_paragraphs']): errors.append('14:30 ' + side + ' counts differ from exact pin')
        if set(base[side]['units']) != set(oldfacts['units']) or len(base[side]['units']) != len(set(base[side]['units'])): errors.append('14:30 ' + side + ' unit IDs differ or duplicate')
        if base[side]['bad']: errors.append('14:30 ' + side + ' bad nonempty')
    base_alignment = alignment_facts(base['head'], old, unitmap, errors)
    for p, bs in source_start.items():
        if bs != git('show', base['head'] + ':' + p): errors.append(p + ' current source input differs from adjacent baseline pin')
    if formal.get('delivery', {}).get('created_at') != '2026-11-01T14:35:07.925799+00:00': errors.append('formal14:30 sent timestamp mismatch')
    if args.baseline_only:
        if args.snapshot: raise ValueError('--baseline-only and --snapshot are mutually exclusive')
        if not all((R / p).read_bytes() == bs for p,bs in source_start.items()): errors.append('source inputs changed during baseline preparation')
        result = {'kind':'baseline-preparation-NOT-report-or-live-capture', 'audit_started_at':started, 'audit_finished_at':now(),
          'adjacent_fixed_baseline':{'raw_path':str(BASE),'raw_sha256':sha(basebytes),'formal_path':FORMAL,
            'raw_and_formal_intentionally_not_byte_identical':basebytes != (R/FORMAL).read_bytes(),
            'core_raw_formal_equal':all(formal[k] == base[k] for k in base), 'collected_at':base['collected_at'], 'head':base['head'],
            'drafts':1697,'source_paragraphs':98960,'percent':98960/120697*100,'standard_3h_rate':base['metrics']['standard_3h_rate'],
            'message_id':formal['delivery']['message_id'],'sent_at_utc':formal['delivery']['created_at']},
          'source':{'units':len(corpus.units),'paragraphs':len(corpus.paragraphs),'critical_sha256':critical,'metadata_sha256':sha(source_start[SOURCES[2]])},
          'fixed_baseline_facts':{k:v for k,v in oldfacts.items() if k!='units'}, 'baseline_alignment':base_alignment,
          'packages_at_baseline':package_facts(base['head'],errors),
          'metadata_at_baseline':metadata_facts(base['head'],corpus,np,errors),
          'known_in_window_revision_units_absent_from_baseline':{f'SU-{n:06d}':f'SU-{n:06d}' not in old for n in [1716]},
          'arithmetic_contract':{'main':'complete draft source paragraphs / 120697 * 100','new_paragraphs':'final complete draft coverage - 98960',
            'new_drafts':'final complete draft unit count - 1697','percentage_points':'new_paragraphs / 120697 * 100',
            'standard_3h_rate':'new_paragraphs / 3','speed_change_percent':'(standard_3h_rate / 639.3333333333334 - 1) * 100',
            'actual_elapsed_rate_context_only':'new_paragraphs * 3600 / (final collected_at - 14:29:04.780355Z).seconds; null if elapsed <= 0'},
          'errors':errors,'warnings':warnings,
          'limits':'Read-only source and exact immutable adjacent baseline inspection only. No 17:30 capture, live progress snapshot, final report, literary acceptance, formal/Git/Drive edits or user message. Root final snapshot and latest verified private Drive receipt remain pending.'}
        with args.output.open('x') as f: f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps({k:v for k,v in result.items() if k not in ['packages_at_baseline']},ensure_ascii=False,indent=2))
        return bool(errors)
    if not args.snapshot: raise ValueError('Final audit requires root immutable --snapshot; use --baseline-only for preparation')
    if args.snapshot != pathlib.Path('[historical staging path omitted]'): raise ValueError('Only the root 17:30 fixed scheduled snapshot is authorized')
    if args.snapshot:
        sb = args.snapshot.read_bytes(); snapshot = json.loads(sb); head = snapshot['head']; collected = snapshot['collected_at']; ds, raw, fileissues = tree(head)
        facts = inspect(ds, expected, unitmap); errors.extend(fileissues)
        for p, bs in source_start.items():
            if bs != git('show', head + ':' + p): errors.append(p + ' current source input differs from final pin')
        for side in ['worktree','committed']:
            if any(snapshot[side][k] != facts[k] for k in ['statuses','drafts','source_paragraphs']): errors.append(side + ' counts differ from fixed pinned tree')
            if len(snapshot[side]['units']) != len(set(snapshot[side]['units'])) or set(snapshot[side]['units']) != set(facts['units']): errors.append(side + ' draft IDs differ from fixed pinned tree')
            if snapshot[side]['bad']: errors.append(side + ' snapshot bad nonempty')
        if not snapshot.get('stable'): errors.append('final snapshot unstable')
        snapshot_identity = {'path': str(args.snapshot), 'sha256': sha(sb), 'collected_at': collected, 'head': head}
        stable = True; worktree_info = None
    errors.extend(facts['issues']); baseids = set(base['worktree']['units']); newids = set(facts['units']) - baseids; missing = sorted(baseids - set(facts['units']))
    if facts['statuses'] != {'draft':facts['drafts']}: errors.append('formal unit statuses not exclusively draft')
    if missing: errors.append('14:30 draft coverage missing from current report scope')
    revisions = []; file_revisions = []; body = lambda d: [d.get('chapter_title_en'), [(x.get('target_segment_id'),x.get('en')) for x in d['segments']]]
    for uid in sorted(baseids & set(ds)):
        if raw[uid] != oraw[uid]: file_revisions.append(uid)
        if body(ds[uid]) != body(old[uid]):
            before = {x.get('target_segment_id'):x.get('en') for x in old[uid]['segments']}; after = {x.get('target_segment_id'):x.get('en') for x in ds[uid]['segments']}
            revisions.append({'uid':uid,'title_changed':ds[uid].get('chapter_title_en') != old[uid].get('chapter_title_en'), 'changed_segments':sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k)), 'old_sha256':sha(oraw[uid]),'new_sha256':sha(raw[uid]),'source_coverage_unchanged':[p for x in old[uid]['segments'] for p in x['source_paragraph_ids']] == [p for x in ds[uid]['segments'] for p in x['source_paragraph_ids']], 'actual_text_changes':[{'segment':k,'before':before.get(k),'after':after.get(k)} for k in sorted(before.keys() | after.keys()) if before.get(k) != after.get(k)]})
    delta = facts['source_paragraphs'] - 98960; priorrate = base['metrics']['standard_3h_rate']; elapsed = (datetime.datetime.fromisoformat(collected) - datetime.datetime.fromisoformat(base['collected_at'])).total_seconds()
    metrics = {'percent': facts['source_paragraphs']/120697*100, 'unit_percent': facts['drafts']/2079*100,'new_drafts':facts['drafts']-1697,'new_paragraphs':delta,'percentage_points':delta/120697*100,'standard_3h_rate':delta/3,'rate_change_percent':((delta/3)/priorrate-1)*100 if isinstance(priorrate,(int,float)) and priorrate > 0 else None,'actual_elapsed_seconds':elapsed,'actual_elapsed_rate_context_only':delta*3600/elapsed if elapsed > 0 else None,'actual_interval_minus_standard_seconds':elapsed-10800}
    if args.snapshot:
        for k,v in metrics.items():
            if k not in ['actual_elapsed_seconds','actual_elapsed_rate_context_only','actual_interval_minus_standard_seconds']:
                got=snapshot['metrics'].get(k)
                if not isinstance(got,(int,float)) or not math.isclose(got,v,rel_tol=1e-12,abs_tol=1e-10): errors.append(k + ' snapshot arithmetic mismatch')
    packages = package_facts(head, errors)
    metadata = metadata_facts(head, corpus, np, errors)
    bound_current = current_binding(head, raw, expected, unitmap, errors, warnings)
    alignment = alignment_facts(head, ds, unitmap, errors)
    known_new_revision_units = []
    for n in [1716]:
        uid = f'SU-{n:06d}'; path = 'translation/en/units/' + uid + '.json'
        diff = git('diff','--name-status',base['head'],head,'--',path).decode().strip()
        recs = git('log','--reverse','--format=%H',base['head']+'..'+head,'--',path).decode().splitlines()
        first = json.loads(git('show',recs[0]+':'+path)) if recs and uid not in old else None
        first_segments = {x['target_segment_id']:x['en'] for x in first['segments']} if first else {}
        last_segments = {x['target_segment_id']:x['en'] for x in ds[uid]['segments']} if uid in ds else {}
        repairs = [{'segment':k,'initial':first_segments.get(k),'final':last_segments.get(k)} for k in sorted(first_segments.keys() | last_segments.keys()) if first and first_segments.get(k) != last_segments.get(k)]
        known_new_revision_units.append({'uid':uid,'present_at_baseline':uid in old,'present_at_final':uid in ds,'baseline_to_final_git_diff':diff,'counts_as_new_draft_once':uid not in old and uid in ds,'first_formal_commit_in_window':recs[0] if recs else None,'in_window_repairs_after_first_formal':repairs,'repair_additional_coverage':0})
    if not all((R / p).read_bytes() == bs for p,bs in source_start.items()): errors.append('source inputs changed during audit')
    result = {'kind':'final-fixed-report-audit' if args.snapshot else 'bounded-precheck-NOT-report-snapshot','audit_started_at':started,'audit_finished_at':now(),'snapshot':snapshot_identity,'head':head,'worktree_precheck':worktree_info,'source':{'units':len(corpus.units),'paragraphs':len(corpus.paragraphs),'critical_sha256':critical,'metadata_sha256':sha(source_start[SOURCES[2]])},'facts':{k:v for k,v in facts.items() if k!='units'},'adjacent_fixed_baseline':{'raw_path':str(BASE),'raw_sha256':sha(basebytes),'formal_path':FORMAL,'raw_and_formal_intentionally_not_byte_identical':basebytes != (R/FORMAL).read_bytes(),'collected_at':base['collected_at'],'head':base['head'],'drafts':1697,'source_paragraphs':98960,'standard_3h_rate':priorrate,'message_id':formal['delivery']['message_id'],'sent_at_utc':formal['delivery']['created_at']},'metrics' if args.snapshot else 'precheck_context_not_fixed_window_metrics':metrics,'new_draft_ids_since_1430':sorted(newids),'baseline_missing':missing,'existing_body_revisions_since_1430':revisions,'existing_whole_file_revisions_since_1430':file_revisions,'packages':packages,'metadata_separate':metadata,'current_binding':bound_current,'alignment':alignment,'known_in_window_new_draft_revisions':known_new_revision_units,'errors':errors,'warnings':warnings,'limits':'Mechanical completeness/source binding/count/receipt audit only, not literary acceptance. No candidate files outside formal translation/en/units counted. Existing body revisions add zero source coverage. Standard3h rate and exact-elapsed rate are distinct; speed change compares adjacent standard rates, not cumulative completion. No report sent, no formal edits, no remote operations. Canonical task identity syntax and exact inherited receipt/output hashes are verified; this offline audit cannot retroactively query runtime identity issuance.'}
    with args.output.open('x') as f: f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['packages','new_draft_ids_since_1430','existing_body_revisions_since_1430']},ensure_ascii=False,indent=2)); print('PACKAGE_COUNTS',packages['produced'],packages['total'],'ACCEPTED',packages['m5_accepted_packages'],'BODY_REVISIONS',len(revisions),'RECEIPT_PASSED',all(x['passed'] for x in packages['producer_receipt_checks']))
    return bool(errors)
if __name__ == '__main__': raise SystemExit(main())
