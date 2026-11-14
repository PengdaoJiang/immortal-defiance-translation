"""Read-only independent 22nd candidate audit. Outputs stay beside this file.

No production builders, restoration, upload, live-snapshot edits or cleanup.
The maker's unchanged test functions are called directly because its CLI
deliberately restricts fixture destinations to its own prep directory.
"""
from pathlib import Path, PurePosixPath
import ast, csv, hashlib, importlib.util, io, json, os, re, subprocess, sys, tarfile
sys.dont_write_bytecode = True
A = Path(__file__).resolve().parent
W = A.parent
P = W / 'twentysecond-backup-prep'
R = W / 'immortal-defiance-translation'
TARGET = '92057f2b8f8f9c5d2d6e6d1212ef0b8cd0646aff'
TREE = 'a47aeb3fd202aaff674a0b81b8a0f22334d23700'
ENV = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
ENV.update(GIT_OPTIONAL_LOCKS='0', GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1')

def sha(b): return hashlib.sha256(b).hexdigest()
def filehash(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        while b := f.read(1024*1024): h.update(b)
    return h.hexdigest()
def git(*a): return subprocess.check_output(['git', '-C', str(R), *a], env=ENV)
def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def write(name, data):
    with (A/name).open('x') as f: json.dump(data, f, ensure_ascii=False, indent=2); f.write('\n')
def funcs(path):
    return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(path.read_bytes()).body if isinstance(n, ast.FunctionDef)}
def must_reject(name, call):
    try: call()
    except (AssertionError, ValueError, RuntimeError, FileNotFoundError): return {'case': name, 'rejected': True}
    raise AssertionError('Unexpected acceptance: '+name)

def main():
    assert filehash(P/'SHA256SUMS.json') == 'caa568a750fff87bb9f664ad3f73386ac5e2eb8bab162cfc64d0dbcb8243ff31'
    locks = json.loads((P/'SHA256SUMS.json').read_bytes())['files']
    for rel, row in locks.items():
        p = P/rel; assert p.stat().st_size == row['bytes'] and filehash(p) == row['sha256'], rel
    for p in P.glob('*.py'): compile(p.read_bytes(), str(p), 'exec')
    config = P/'inputs-twentyfirst-plus-five.json'
    assert filehash(config) == '365bde1547b87babda34b8c5b0eee2d61408221d7d761ff888b543ed27816b51'
    rows = json.loads(config.read_bytes())['archives']; assert len(rows) == 6
    assert [Path(r['path']).name for r in rows] == [
        'immortal-defiance-wip-consolidated-twentyfirst-9535519f-20261031-195500.tar.gz',
        'immortal-defiance-wip-delta-20261031-2003.tar.gz', 'immortal-defiance-wip-delta-20261031-2022.tar.gz',
        'immortal-defiance-wip-delta-20261101-0444.tar.gz', 'immortal-defiance-wip-delta-20261101-0527.tar.gz',
        'immortal-defiance-wip-delta-20261101-0619.tar.gz']
    sys.path.insert(0, str(P))
    transport = module(P/'archive_transport.py', 'independent_transport')
    complete = Path(rows[0]['path']+'.complete.transport.json'); raw = complete.read_bytes()
    assert len(raw) == 2170 and sha(raw) == '0ca5ca20d788bb2685a41dd9f60b55216c18b38fd8f781b2ae21cb1d8ffff502'
    manifest = transport.validate_manifest(json.loads(raw))
    assert manifest['logical_archive'] == {'name': Path(rows[0]['path']).name, 'bytes': rows[0]['bytes'], 'sha256': rows[0]['sha256']}
    assert rows[0]['drive_id'] not in [r['drive_id'] for r in manifest['transport_files']]
    assert all(r['drive_id'] for r in manifest['transport_files'])
    latest, versions, refs, verified, instances = {}, {}, {}, [], 0
    for i, row in enumerate(rows):
        p = Path(row['path']); assert p.is_file() and not p.is_symlink()
        assert p.stat().st_size == row['bytes'] and filehash(p) == row['sha256']
        with tarfile.open(p, 'r:gz') as t:
            members = t.getmembers(); assert len(members) == len({m.name for m in members})
            meta_raw = t.extractfile('RESTORE-WIP.json').read(); meta = json.loads(meta_raw)
            index = {r['path']: r for r in meta['files']}; assert len(index) == len(meta['files'])
            assert {m.name for m in members} == set(index)|{'RESTORE-WIP.json'}
            assert meta['required_wip_base'] == (None if i == 0 else rows[0]['drive_id'])
            assert meta['required_wip_deltas'] == [r['drive_id'] for r in rows[1:i]]
            if i == 0:
                sidecar = p.with_name(p.name.removesuffix('.tar.gz')+'-manifest.json')
                assert sidecar.read_bytes() == meta_raw
                s = json.loads((W/'backups/WIP-consolidation-twentyfirst-summary-20261031-195500.json').read_bytes())
                assert len(meta_raw) == s['manifest_bytes'] and sha(meta_raw) == s['manifest_sha256']
            else:
                assert meta['required_wip_base_locator_kind'] == 'archive-transport-manifest-v1'
                btm = meta['base_transport_manifest']; assert btm['drive_id'] == rows[0]['drive_id']
                assert btm['manifest_sha256'] == sha(raw) and btm['manifest_bytes'] == len(raw) and btm['logical_archive'] == manifest['logical_archive']
                assert len(meta['parent_archives']) == i
                for parent, expected in zip(meta['parent_archives'], rows[:i]):
                    assert all(parent[k] == expected[k] for k in ('drive_id', 'drive_locator_kind', 'bytes', 'sha256'))
                    assert parent['path'] in (expected['path'], os.path.relpath(expected['path'], R))
            for m in members:
                assert m.isfile() and not m.issym() and not m.islnk()
                assert not PurePosixPath(m.name).is_absolute() and all(z not in ('', '.', '..') for z in m.name.split('/')) and '\\' not in m.name
                if m.name == 'RESTORE-WIP.json': continue
                h = hashlib.sha256(); size = 0
                with t.extractfile(m) as f:
                    while b := f.read(1024*1024): h.update(b); size += len(b)
                r = index[m.name]; assert size == r['bytes'] == m.size and h.hexdigest() == r['sha256'].lower()
                key = (h.hexdigest(), size); versions.setdefault(m.name, {})[key] = p.name; latest[m.name] = key; instances += 1
            for ref in meta.get('necessary_git_inputs', []):
                key = (ref['commit_oid'], ref['path']); assert key not in refs or refs[key] == ref; refs[key] = ref
        verified.append({**row, 'whole_rehashed': True, 'all_payload_members_rehashed': len(index)})
    prior = {}
    for name, vv in versions.items():
        for key, archive in vv.items():
            if key == latest[name]: continue
            stamp = re.search(r'(2026\d{4}-\d{4})', archive)[1]; dest = 'prior-wip/'+stamp+'/'+name
            assert dest not in latest and dest not in prior; prior[dest] = {'path': name, 'sha256': key[0], 'bytes': key[1]}
    assert (instances, len(latest), sum(map(len, versions.values())), len(prior), len(refs)) == (11193, 11169, 11193, 24, 108)
    assert git('rev-parse', 'HEAD').decode().strip() == TARGET and git('rev-parse', TARGET+'^{tree}').decode().strip() == TREE
    for ref in refs.values():
        commit = ref['commit_oid']; git('merge-base', '--is-ancestor', commit, TARGET)
        b = git('show', commit+':'+ref['path'])
        assert len(b) == ref['bytes'] and sha(b) == ref['sha256'].lower()
        assert git('rev-parse', commit+':'+ref['path']).decode().strip() == ref['git_blob_oid']
    paths = [p for p in git('ls-tree', '-r', '--name-only', TARGET, '--', 'translation/en/units').decode().splitlines() if p.endswith('.json')]
    units = {u['source_unit_id']: u for u in map(json.loads, git('show', TARGET+':data/source/history/source-units-8E0A7047DCB2.jsonl').splitlines())}
    paragraphs = sum(units[Path(p).stem]['paragraph_count'] for p in paths)
    packages = json.loads(git('show', TARGET+':data/editorial/translation-work-packages.json'))['packages']
    produced = [r['scope_id'] for r in packages if r['m5']['status'] == 'produced']
    assert (len(paths), paragraphs, len(produced), len(packages)) == (1613, 94399, 11, 14)
    assert all(r['m6']['status'] == 'not-started' for r in packages)
    receipts = list(csv.DictReader(io.StringIO(git('show', TARGET+':data/governance/task-receipts.tsv').decode()), delimiter='\t'))
    matching = [r for r in receipts if 'RCP-20261101-0001' in r.values()]; assert len(matching) == 1 and 'TR-V10' in matching[0].values()
    actual = Path('[historical staging path omitted]'); frozen = actual.read_bytes()
    m = module(actual, 'independent_current_scope'); scope = []
    for reference in (W/'twentyfirst-backup-prep/snapshot_m5_wip_workspace_twentyfirst_candidate.py', P/'snapshot_m5_wip_workspace_twentysecond_candidate.py'):
        assert funcs(actual) == funcs(reference)
        old = module(reference, 'reference_'+reference.parent.name.replace('-', '_'))
        for k, v in old.RECOVERY_DIRS.items():
            if m.RECOVERY_DIRS.get(k) == v: continue
            assert k == 'recovery-candidates/workspace/review-1619-artifacts'
            assert v == W/'review-1619-artifacts' and m.RECOVERY_DIRS[k] == R/'review-1619-artifacts'
            assert not v.exists() and not v.is_symlink() and (R/'review-1619-artifacts/C.md').is_file()
            assert not (R/'review-1619-artifacts').is_symlink() and not (R/'review-1619-artifacts/C.md').is_symlink()
            assert not any(n.startswith(k+'/') for n in latest)
        for k, v in old.RECOVERY_FILES.items():
            wanted = actual.with_name('archive_transport.py') if k == 'tools/backup/archive_transport.py' else v
            assert m.RECOVERY_FILES.get(k) == wanted, ('lost inherited exact file', k)
        scope.append({'reference': str(reference), 'old_roots': len(old.RECOVERY_DIRS), 'old_exact_files': len(old.RECOVERY_FILES), 'all_function_AST_unchanged': True})
    selection = m.selected_files()
    for k, d in m.RECOVERY_DIRS.items():
        assert not d.resolve().is_relative_to(P) and not d.resolve().is_relative_to(A)
        if d.is_dir():
            for f in d.rglob('*'):
                if f.is_file(): assert selection[k+'/'+f.relative_to(d).as_posix()] == f
    assert not any(p.resolve().is_relative_to(A) for p in selection.values())
    prep_allow = json.loads((P/'ROOT-ALLOWLIST.json').read_bytes())['exact_RECOVERY_FILES_additions']
    assert all(prep_allow.get(k) == str(v) for k, v in selection.items() if v.resolve().is_relative_to(P))
    checker = module(P/'check_bindings_and_scope.py', 'independent_checker')
    checker.verify_scope_subset(actual, P/'snapshot_m5_wip_workspace_twentysecond_candidate.py')
    negative = []
    text = frozen.decode()
    for name, old, new in (
        ('reject-unrelated-root-remap', "'recovery-candidates/workspace/review-1619-artifacts':Path('"+str(R/'review-1619-artifacts')+"')", "'recovery-candidates/workspace/review-1619-artifacts':Path('"+str(R)+"')"),
        ('reject-other-key-path-remap', "'recovery-candidates/workspace/review-1618-locals':Path('"+str(W/'review-1618-locals')+"')", "'recovery-candidates/workspace/review-1618-locals':Path('"+str(R)+"')"),
    ):
        assert old in text, name
        f = A/(name+'.py'); f.write_text(text.replace(old, new, 1))
        negative.append(must_reject(name, lambda f=f: checker.verify_scope_subset(f, P/'snapshot_m5_wip_workspace_twentysecond_candidate.py')))
    original = W/'../shared/immortal-defiance-restore-20261027.VwZ9Gh/transfer'
    original = Path('[historical staging path omitted]')
    baseline = original/'immortal-defiance-e237f01b.bundle'; lfs = original/'immortal-defiance-lfs.tar.gz'
    assert filehash(baseline) == '50f060b2e0332cfaec3a6fa23fa301a57db4daa369f8597b982407ff3f5240fe'
    assert filehash(lfs) == '22d127301f236b7a9821170f5ab7c67d182d2bbf1a3a267186d6e2aa3d3d837b'
    lfsrows = []
    with tarfile.open(lfs, 'r:gz') as t:
        for member in t:
            assert member.isfile()
            h = hashlib.sha256(); count = 0
            with t.extractfile(member) as f:
                while b := f.read(1024*1024): h.update(b); count += len(b)
            assert count == member.size and h.hexdigest() == Path(member.name).name
            lfsrows.append({'name': member.name, 'bytes': count, 'sha256': h.hexdigest()})
    assert len(lfsrows) == 3 and sum(r['bytes'] for r in lfsrows) == 362913008
    # Unchanged maker functions, new independent scratch destination. Not main().
    tests = module(P/'test_candidates.py', 'independent_maker_test_functions')
    dest = A/'fixtures'; assert not dest.exists(); dest.mkdir(); (dest/'transport').mkdir(); (dest/'git-and-wip').mkdir()
    static = tests.static_checks(); policy = tests.production_policy_metadata_tests()
    saved = tests.transport.LIMIT, tests.transport.PART_BYTES, tests.transport.BLOCK
    try:
        tests.transport.LIMIT, tests.transport.PART_BYTES, tests.transport.BLOCK = 32768, 16384, 1024
        tr = tests.transport_tests(dest/'transport')
    finally: tests.transport.LIMIT, tests.transport.PART_BYTES, tests.transport.BLOCK = saved
    gh = tests.git_and_preservation_tests(dest/'git-and-wip')
    assert len(tr)+len(gh) == 39 and len(policy) == 4
    write('INDEPENDENT-SYNTHETIC-REPORT.json', {'maker_functions_unchanged': True, 'CLI_not_run_because_destination_guard': True, 'small_payload_cases': len(tr)+len(gh), 'production_metadata_cases': len(policy), 'actual_32MiB_payload_exercised': False, 'static': static, 'transport': tr, 'git_history': gh, 'production_policy_metadata': policy, 'independent_negative_scope_cases': negative})
    assert actual.read_bytes() == frozen
    assert git('rev-parse', 'HEAD').decode().strip() == TARGET
    result = {'verdict': 'PASS_CANDIDATE_ONLY_PENDING_ROOT_REAL_EXECUTION', 'candidate_lock': filehash(P/'SHA256SUMS.json'), 'all_locked_files_verified': len(locks), 'inputs': verified, 'old_member_instances_actually_rehashed': instances, 'old_unique_paths': len(latest), 'old_distinct_versions': sum(map(len, versions.values())), 'prior_destinations_no_collision': len(prior), 'historical_refs_exactly_read_from_live_repo_for_preflight_not_isolation_proof': len(refs), 'formal_boundary': {'target': TARGET, 'tree': TREE, 'drafts': len(paths), 'paragraphs': paragraphs, 'produced': produced, 'all_M6_not_started': True, 'producer_receipt': matching}, 'snapshot_observation': {'sha256': sha(frozen), 'selected_paths': len(selection), 'references_checked': scope, 'precise_1619_exception_only': True, 'no_audit_or_fixture_selected': True, 'not_final_future_root_snapshot_lock': True}, 'full_baseline': {'path': str(baseline), 'bytes': baseline.stat().st_size, 'sha256': filehash(baseline), 'no_restore_performed': True}, 'historical_lfs': {'path': str(lfs), 'bytes': lfs.stat().st_size, 'sha256': filehash(lfs), 'all_members_rehashed': lfsrows}, 'completed': ['candidate locks', 'all six whole archives and every old payload byte', 'ordered actual lineage', '108 historical Git refs', 'fixed commit/tree/counts', 'current scope subset and narrow 1619 exception', '39 maker small payload cases and 4 production metadata cases', 'two independent negative scope cases', 'original full and historical LFS hashes'], 'pending': ['Root exact prep/audit additions to current snapshot and fresh snapshot SHA', 'New real cumulative and consolidated WIP', 'Original full + exactly one cumulative into new empty isolated bare and fsck', 'Pure new-WIP restore against that successful bare', 'All-old-byte preservation audit on new WIP', 'All actual remote files raw downloaded size/hash/byte compared', 'Completed logical manifests raw verified and remote-only reconstruction/recovery', 'Accurate root receipt then default switch'], 'denied': [], 'uncertain': [], 'no_production_build_restore_upload_or_formal_write': True}
    write('INDEPENDENT-RESULTS.json', result)
    print(json.dumps({'verdict': result['verdict'], 'old_instances_rehashed': instances, 'historical_refs': len(refs), 'maker_small_cases': 39, 'metadata_only_cases': 4, 'snapshot_observed': sha(frozen)}, indent=2))

if __name__ == '__main__': main()
