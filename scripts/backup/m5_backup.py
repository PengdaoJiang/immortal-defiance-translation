#!/usr/bin/env python3
"""Existing M5 WIP transport, with reusable scope and increment/consolidation paths.

No network, credentials, Git writes, publication, literary judgment, or deletion.
A scope exit affects NEW WIP only; previous archives remain historical evidence.
"""
from pathlib import Path
import argparse, datetime, hashlib, io, json, os, re, subprocess, tarfile, sys
from portable_paths import safe_name, validate_names, destination

FORBIDDEN = {'.aws', '.codex', '.orbit-os', '.git', '.config', '.ssh'}
SCHEMA = 'immortal-defiance-wip-v2'
BASE_SCHEMA = 'immortal-defiance-backup-scope-v1'


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def safe(name):
    return safe_name(name)


def signature(path):
    s = path.stat()
    return [s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def file_identity(path):
    require(path.is_file() and not path.is_symlink(), 'Not a regular archive: ' + str(path))
    a = signature(path)
    h = hashlib.sha256()
    with path.open('rb') as f:
        while b := f.read(1024 * 1024):
            h.update(b)
    require(a == signature(path), 'Archive changed while hashing: ' + str(path))
    return {'bytes': a[3], 'sha256': h.hexdigest()}


def git(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env['GIT_OPTIONAL_LOCKS'] = '0'
    return subprocess.check_output(['git', '-C', str(repo), *map(str, args)], env=env)


class Scope:
    def __init__(self, config, workspace, shared, tools, temporary=None):
        self.config_path = config.resolve()
        self.config_bytes = config.read_bytes()
        self.config = json.loads(self.config_bytes)
        require(self.config.get('schema') == BASE_SCHEMA, 'Wrong backup scope schema')
        self.anchors = {'workspace': str(workspace.resolve()), 'shared': str(shared.resolve()),
                        'tools': str(tools.resolve())}
        if temporary is not None:
            require(temporary.is_absolute() and temporary.is_dir() and not temporary.is_symlink(),
                    'Temporary evidence root must be an explicit existing directory')
            self.anchors['temporary'] = str(temporary.resolve())
        self.workspace = workspace.resolve()
        self.shared = shared.resolve()
        self.tools = tools.resolve()
        self.repo = self.expand(self.config['canonical_repo'])
        self.dirs = {safe(k): self.expand(v) for k, v in self.config['recovery_dirs'].items()}
        self.files = {safe(k): self.expand(v) for k, v in self.config['recovery_files'].items()}
        self.exits = []
        self.exit_locks = {}
        for row in self.config.get('retired_roots', []):
            prefix = safe(row['prefix'])
            require(prefix in self.dirs, 'Retired root was not an existing explicit directory: ' + prefix)
            require(isinstance(row.get('evidence'), str) and row['evidence'].strip(),
                    'Scope exit needs the existing closure/recovery evidence')
            self.exits.append(prefix)
            locks = row.get('locked_files', {})
            require(isinstance(locks, dict), 'Invalid retired file locks: ' + prefix)
            for rel, digest in locks.items():
                safe(rel)
                require(isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest),
                        'Invalid retired file SHA256: ' + prefix + '/' + rel)
            self.exit_locks[prefix] = locks

    def expand(self, text):
        require(isinstance(text, str), 'Invalid scope source')
        require('{temporary}' not in text or 'temporary' in self.anchors,
                'Scope references temporary evidence: supply its exact --temporary source root')
        p = Path(text.format(**self.anchors))
        require(p.is_absolute(), 'Scope source must resolve absolutely')
        return p

    def retired(self, key):
        # Prior byte versions are retained unless their precise source root exits.
        return any(key == p or key.startswith(p + '/') for p in self.exits)

    def allowed(self, path):
        a = path.absolute()
        z = path.resolve()
        require(not any(x.casefold() in FORBIDDEN or x.casefold() == '.env' or x.casefold().startswith('.env.')
                        for x in (*a.parts, *z.parts)), 'Configuration path is outside scope')
        explicit = {self.config_path, Path(__file__).resolve(), self.tools / 'archive_transport.py', self.tools / 'portable_paths.py',
                    *self.files.values()}
        if a in explicit:
            return not path.is_symlink() and a == z
        for root in [self.shared, self.repo, *self.dirs.values()]:
            if a.is_relative_to(root) and z.is_relative_to(root):
                try:
                    return destination(root, a.relative_to(root).as_posix()) == a
                except ValueError:
                    return False
        return False

    def stable_read(self, path):
        require(self.allowed(path), 'Outside declared scope or symlink: ' + str(path))
        a = signature(path)
        b = path.read_bytes()
        require(a == signature(path) and len(b) == a[3], 'Unstable file: ' + str(path))
        return b, a

    def selected(self, include_retired=False):
        c = self.config['shared_discovery']
        candidate = re.compile(c['volume_candidate_pattern'])
        role = re.compile(c['volume_role_pattern'])
        dirs = [p for p in self.shared.iterdir()
                if p.is_dir() and not p.name.startswith('.') and p.resolve().is_relative_to(self.shared)
                and (('candidate' in p.name and
                      (p.name.startswith(tuple(c['prefixes'])) or candidate.match(p.name)))
                     or role.fullmatch(p.name))]
        dirs += [self.shared / n for n in c['extra_names'] if (self.shared / n).is_dir()]
        files = {}
        for d in sorted(set(dirs)):
            for p in sorted(d.rglob('*')):
                if p.is_file():
                    files[safe(p.relative_to(self.shared).as_posix())] = p
        # Check each Git edge: comparing HEAD to the working tree alone can hide
        # staged work cancelled by an unstaged edit (MM with net zero diff).
        changed = git(self.repo, 'diff', '--cached', '--no-renames', '--name-only', '-z', 'HEAD', '--').split(b'\0')
        changed += git(self.repo, 'diff', '--no-renames', '--name-only', '-z', '--').split(b'\0')
        # A scope exit may omit old untracked candidates, never hide later tracked work.
        for raw in set(changed) - {b''}:
            key = 'repo-wip/' + safe(raw.decode())
            require(not self.retired(key), 'Retired WIP prefix contains a tracked change: ' + key)
        # A prefix exit can omit only explicit locked bytes. Any unknown,
        # changed, or symlinked material stops the capture.
        for prefix in self.exits:
            root = self.dirs[prefix]
            require(not root.is_symlink(), 'Symlinked retired root: ' + prefix)
            if not root.exists():
                continue
            require(root.is_dir(), 'Retired root is not a directory: ' + prefix)
            def walk_error(err):
                raise err
            for current, directories, names in os.walk(root, onerror=walk_error, followlinks=False):
                for name in directories:
                    require(not (Path(current) / name).is_symlink(), 'Symlink in retired root: ' + prefix)
                for name in names:
                    path = Path(current) / name
                    rel = safe(path.relative_to(root).as_posix())
                    require(not path.is_symlink(), 'Symlink in retired root: ' + prefix + '/' + rel)
                    expected = self.exit_locks[prefix].get(rel)
                    require(expected is not None, 'Unknown file in retired root: ' + prefix + '/' + rel)
                    require(file_identity(path)['sha256'] == expected,
                            'Retired file bytes changed: ' + prefix + '/' + rel)
        changed += git(self.repo, 'ls-files', '--others', '--exclude-standard', '-z').split(b'\0')
        for raw in set(changed) - {b''}:
            key = safe(raw.decode())
            p = self.repo / key
            if p.is_file():
                files['repo-wip/' + key] = p
        for p in self.shared.glob('install_*_m5_producer.py'):
            files['tools/shared/' + p.name] = p
        for key, d in self.dirs.items():
            require(not d.is_symlink() and d.resolve() == d.absolute(), 'Relocated recovery root: ' + str(d))
            if d.is_dir():
                for p in sorted(d.rglob('*')):
                    if p.is_file():
                        files[key + '/' + p.relative_to(d).as_posix()] = p
        for key, p in self.files.items():
            if p.is_file():
                files[key] = p
        explicit = self.shared / 'install_frozen_m5_batch.py'
        if explicit.is_file():
            files['tools/shared/' + explicit.name] = explicit
        # Stable current sources replace growing per-round runtime copies.
        files['tools/backup/m5_backup.py'] = Path(__file__).resolve()
        files['tools/backup/backup-scope.json'] = self.config_path
        files['tools/backup/archive_transport.py'] = self.tools / 'archive_transport.py'
        files['tools/backup/portable_paths.py'] = self.tools / 'portable_paths.py'
        validate_names(files)
        # Keep predecessor only when still explicitly selected by existing scope.
        return {k: p for k, p in files.items() if include_retired or not self.retired(k)}


def read_manifest(path):
    with tarfile.open(path, 'r:*') as t:
        members = t.getmembers()
        validate_names(m.name for m in members)
        require(all(m.isfile() for m in members), 'Nonregular archive member')
        m = t.extractfile('RESTORE-WIP.json')
        require(m is not None, 'Archive has no restore manifest')
        meta = json.load(m)
        validate_names(f['path'] for f in meta['files'])
        return meta


def parent_inputs(args):
    if args.inputs_json:
        cfg = json.loads(args.inputs_json.read_bytes())
        require(cfg.get('schema') == 'immortal-defiance-consolidation-inputs-v1', 'Wrong input schema')
        rows = cfg['archives']
    else:
        require(args.base and args.base_drive_id and args.base_sha256, 'Supply exact verified standalone base')
        rows = [{'path': str(args.base), 'drive_id': args.base_drive_id, 'sha256': args.base_sha256}]
        rows += [{'path': p, 'drive_id': d} for p, d in args.parent_delta]
    require(rows and len(rows) <= 9, 'Use one base and at most eight deltas')
    require(all(isinstance(r.get('drive_id'), str) and r['drive_id'].strip() == r['drive_id'] and r['drive_id'] for r in rows), 'Every archive needs an exact nonempty Drive locator')
    require(len({r['drive_id'] for r in rows}) == len(rows), 'Duplicate archive Drive IDs')
    out = []
    for row in rows:
        p = Path(row['path']).resolve()
        info = file_identity(p)
        require(not row.get('sha256') or info['sha256'] == row['sha256'].lower(), 'Input archive SHA differs: ' + str(p))
        require(not row.get('bytes') or info['bytes'] == row['bytes'], 'Input archive length differs')
        out.append({'path': str(p), 'drive_id': row['drive_id'], **info})
    if args.base_transport_manifest:
        import archive_transport
        mp, expected = args.base_transport_manifest
        raw = Path(mp).read_bytes()
        require(sha(raw) == expected, 'Base transport manifest lock differs')
        transport = archive_transport.validate_manifest(json.loads(raw))
        logical = transport['logical_archive']
        require(logical['name'] == Path(out[0]['path']).name and all(logical[k] == out[0][k] for k in ('bytes', 'sha256')), 'Logical manifest does not describe exact standalone base')
        require(all(r.get('drive_id') for r in transport['transport_files']), 'Incomplete remote transport IDs')
        require(out[0]['drive_id'] not in [r['drive_id'] for r in transport['transport_files']], 'Use logical manifest ID, not a transport part')
    return out


def load_chain(rows):
    """Verify boundary identities; use the last flat index, or bootstrap legacy manifests once."""
    last = read_manifest(Path(rows[-1]['path']))
    ids = [r['drive_id'] for r in rows]
    require(last.get('required_wip_base') == (None if len(rows) == 1 else ids[0]), 'Wrong terminal base')
    require(last.get('required_wip_deltas') == ([] if len(rows) == 1 else ids[1:-1]), 'Wrong terminal delta chain')
    if last.get('schema') == SCHEMA and 'active_index' in last:
        inherited = last['parent_archives']
        require(len(inherited) == len(rows) - 1, 'Flat index parent count differs')
        for a, b in zip(inherited, rows[:-1]):
            require(all(a[k] == b[k] for k in ('drive_id', 'bytes', 'sha256')), 'Flat index parent identity differs')
        index = {safe(k): dict(v) for k, v in last['active_index'].items()}
        current = {safe(v['path']): v for v in last['files']}
        require(len(current) == len(last['files']), 'Duplicate current manifest path')
        available = set(ids[:-1]) | {'SELF'}
        for key, row in index.items():
            safe(row['member'])
            require(row['archive'] in available, 'Index origin is outside explicit chain')
            require(type(row['bytes']) is int and row['bytes'] >= 0 and re.fullmatch('[0-9a-f]{64}', row['sha256']), 'Invalid index identity')
            if row['archive'] == 'SELF':
                require(row['member'] in current and all(row[k] == current[row['member']][k] for k in ('bytes', 'sha256')), 'SELF index and current member disagree')
        # SELF becomes the current terminal archive. No archive hash self-reference.
        for v in index.values():
            if v['archive'] == 'SELF':
                v['archive'] = rows[-1]['drive_id']
        validate_names(index)
        return index, last.get('necessary_git_inputs', [])
    index = {}
    refs = {}
    for i, row in enumerate(rows):
        meta = last if i == len(rows) - 1 else read_manifest(Path(row['path']))
        require(meta.get('required_wip_base') == (None if i == 0 else ids[0]), 'Wrong standalone/delta base')
        require(meta.get('required_wip_deltas') == ([] if i == 0 else ids[1:i]), 'Wrong preceding delta order')
        for f in meta['files']:
            key = safe(f['path'])
            index[key] = {'bytes': f['bytes'], 'sha256': f['sha256'].lower(),
                          'archive': row['drive_id'], 'member': key}
            # Only a current content record's actual capture signature can skip a future read.
            cap = f.get('capture', {})
            if cap.get('stat_after') and cap.get('source_absolute_path'):
                index[key].update(source=cap['source_absolute_path'], stat=list(cap['stat_after']))
        for ref in meta.get('necessary_git_inputs', []):
            key = (ref['commit_oid'], ref['path'])
            require(key not in refs or refs[key] == ref, 'Conflicting inherited Git reference')
            refs[key] = ref
    validate_names(index)
    return index, list(refs.values())


def member_bytes(index_row, rows):
    source = next((r for r in rows if r['drive_id'] == index_row['archive']), None)
    require(source is not None, 'Index requires an unlisted archive')
    with tarfile.open(source['path'], 'r:*') as t:
        m = t.getmember(index_row['member'])
        require(m.isfile(), 'Needed member is not regular')
        b = t.extractfile(m).read()
    require(len(b) == index_row['bytes'] and sha(b) == index_row['sha256'], 'Needed historical member differs')
    return b


def read_index_payloads(index, rows):
    result = {}
    for source in rows:
        wanted = {k: r for k, r in index.items() if r['archive'] == source['drive_id']}
        if not wanted:
            continue
        with tarfile.open(source['path'], 'r:*') as t:
            members = {m.name: m for m in t.getmembers()}
            require(len(members) == len(t.getmembers()), 'Duplicate archive member')
            for key, row in wanted.items():
                m = members[row['member']]; require(m.isfile(), 'Needed member not regular')
                b = t.extractfile(m).read()
                require(len(b) == row['bytes'] and sha(b) == row['sha256'], 'Needed historical member differs')
                result[key] = b
    require(set(result) == set(index), 'Index references an unavailable archive')
    return result


def write_archive(output, payloads, meta):
    validate_names([*payloads, 'RESTORE-WIP.json'])
    require(output.is_absolute() and not output.exists(), 'Use a new explicit output archive')
    require(output.parent.is_dir() and not output.parent.is_symlink(), 'Output directory missing/relocated')
    with output.open('xb') as raw_output, tarfile.open(fileobj=raw_output, mode='w:gz') as t:
        for key, b in sorted(payloads.items()):
            info = tarfile.TarInfo(safe(key)); info.size = len(b); info.mode = 0o600
            t.addfile(info, io.BytesIO(b))
        raw = json.dumps(meta, ensure_ascii=False, separators=(',', ':')).encode()
        info = tarfile.TarInfo('RESTORE-WIP.json'); info.size = len(raw); info.mode = 0o600
        t.addfile(info, io.BytesIO(raw))
    return {'path': str(output), **file_identity(output), 'members': len(payloads),
            'uncompressed_member_bytes': sum(map(len, payloads.values())),
            'formal_base': meta['formal_base'], 'restore_chain_archives': len(meta['required_wip_deltas']) + 2 if meta['required_wip_base'] else 1}


def require_clean_index(scope):
    require(not git(scope.repo, 'diff', '--cached', '--name-only', '-z', '--'),
            'Git index has staged changes; preserve or commit them before WIP capture')


def capture(args, scope):
    require_clean_index(scope)
    require(git(scope.repo, 'rev-parse', 'HEAD').decode().strip() == args.formal_base, 'Actual HEAD differs')
    rows = parent_inputs(args)
    require(args.command != 'increment' or len(rows) <= 8, 'Eight deltas reached; consolidate before another')
    index, refs = load_chain(rows)
    index = {k: v for k, v in index.items() if not scope.retired(k)}
    initial = scope.selected()
    started = now(); captured = {}; payloads = {}; entries = []; reused = 0; same_content_reads = 0
    for key, path in sorted(initial.items()):
        old = index.get(key)
        st = signature(path)
        require(scope.allowed(path), 'Outside declared scope: ' + str(path))
        if old and old.get('source') == str(path) and old.get('stat') == st:
            captured[str(path)] = st; reused += 1; continue
        b, st = scope.stable_read(path); h = sha(b); captured[str(path)] = st
        if old and old['sha256'] == h:
            old.update(source=str(path), stat=st); same_content_reads += 1; continue
        if old:
            # Keep a real changed byte version, not a nested copy of its entire earlier proof.
            prior = safe('prior-wip/' + args.stamp + '-before/' + key)
            require(prior not in index and prior not in payloads, 'Prior-byte destination collision')
            before = member_bytes(old, rows)
            payloads[prior] = before
            index[prior] = {'bytes': len(before), 'sha256': sha(before), 'archive': 'SELF', 'member': prior}
            entries.append({'path': prior, 'bytes': len(before), 'sha256': sha(before), 'previous_path': key})
        payloads[key] = b
        index[key] = {'bytes': len(b), 'sha256': h, 'archive': 'SELF', 'member': key,
                      'source': str(path), 'stat': st}
        entries.append({'path': key, 'bytes': len(b), 'sha256': h})
    ended = now()
    after = [p for p, st in captured.items() if not Path(p).exists() or signature(Path(p)) != st]
    new = [str(p) for key, p in scope.selected().items() if key not in initial]
    require_clean_index(scope)
    require(git(scope.repo, 'rev-parse', 'HEAD').decode().strip() == args.formal_base, 'HEAD changed during capture')
    if args.command == 'consolidate':
        # A natural checkpoint: read each necessary current/history byte once, not a full workspace clone.
        missing = {key: row for key, row in index.items() if key not in payloads}
        payloads.update(read_index_payloads(missing, rows))
        entries = [{'path': k, 'bytes': len(b), 'sha256': sha(b)} for k, b in sorted(payloads.items())]
        index = {k: {**v, 'archive': 'SELF', 'member': k} for k, v in index.items()}
    meta = {'schema': SCHEMA, 'formal_base': args.formal_base,
            'required_wip_base': None if args.command == 'consolidate' else rows[0]['drive_id'],
            'required_wip_deltas': [] if args.command == 'consolidate' else [r['drive_id'] for r in rows[1:]],
            'parent_archives': [] if args.command == 'consolidate' else rows,
            'created_utc': now(), 'collection_started_utc': started, 'file_capture_finished_utc': ended,
            'per_file_capture_not_atomic_global_instant': True,
            'changed_after_capture_not_included': after, 'new_after_inventory_not_included': new,
            'files': entries, 'active_index': index, 'necessary_git_inputs': refs,
            'scope_sha256': sha(scope.config_bytes), 'retired_roots': scope.config.get('retired_roots', []),
            'incremental_reuse': {'unchanged_payloads_not_rehashed': reused,
                                 'unchanged_content_verified_after_stat_change': same_content_reads,
                                 'new_or_changed_payloads': len(payloads)},
            'state': 'WIP/candidates only, not formal literary acceptance. Restore only into new separate scratch. Historical archives are retained.'}
    if args.check_only:
        return {'check_only': True, 'scope_files': len(initial), 'scope_bytes': sum(p.stat().st_size for p in initial.values()),
                'would_write_members': len(payloads), 'would_write_bytes': sum(map(len, payloads.values())),
                'reused_unchanged_without_content_read': reused, 'unchanged_content_read': same_content_reads, 'changed_after_capture': after, 'new_after_inventory': new}
    return write_archive(args.output, payloads, meta)


def verify_archive(path):
    with tarfile.open(path, 'r:*') as t:
        members = t.getmembers()
        validate_names(m.name for m in members)
        require(all(m.isfile() for m in members), 'Nonregular archive member')
        meta = json.load(t.extractfile('RESTORE-WIP.json'))
        validate_names([f['path'] for f in meta['files']] + ['RESTORE-WIP.json'])
        expected = {safe(f['path']): f for f in meta['files']}
        members = t.getmembers()
        require(len({m.name for m in members}) == len(members), 'Duplicate tar member')
        require({m.name for m in members} == set(expected) | {'RESTORE-WIP.json'}, 'Unexpected/missing member')
        for key, row in expected.items():
            m = t.getmember(key); require(m.isfile(), 'Nonregular WIP member')
            b = t.extractfile(m).read()
            require(len(b) == row['bytes'] and sha(b) == row['sha256'].lower(), 'Member integrity differs: ' + key)
    if meta.get('schema') == SCHEMA:
        origins = {r['drive_id'] for r in meta['parent_archives']} | {'SELF'}
        validate_names(meta['active_index'])
        for key, row in meta['active_index'].items():
            safe(key); safe(row['member'])
            require(row['archive'] in origins, 'Index origin outside declared chain')
            if row['archive'] == 'SELF':
                require(row['member'] in expected and all(row[k] == expected[row['member']][k] for k in ('bytes', 'sha256')), 'SELF index differs from member manifest')
    return {'archive': str(path), **file_identity(path), 'verified_members': len(expected),
            'formal_base': meta.get('formal_base'), 'required_wip_base': meta.get('required_wip_base'),
            'required_wip_deltas': meta.get('required_wip_deltas')}


def restore(args, scope):
    # Restore the archive's own historical index, never today's retirement policy.
    rows = parent_inputs(args); index, _ = load_chain(rows)
    require(args.output.is_absolute() and not args.output.exists(), 'Restore only into a NEW explicit scratch directory')
    validate_names(index)
    args.output.mkdir()
    restore_root = args.output.resolve(strict=True)
    # Each necessary input archive is opened once, never once per member.
    for source in rows:
        wanted = {k: r for k, r in index.items() if r['archive'] == source['drive_id']}
        if not wanted:
            continue
        with tarfile.open(source['path'], 'r:*') as t:
            members = {m.name: m for m in t.getmembers()}
            require(len(members) == len(t.getmembers()), 'Duplicate archive member')
            for key, row in sorted(wanted.items()):
                m = members[row['member']]; require(m.isfile(), 'Needed member is not regular')
                b = t.extractfile(m).read()
                require(len(b) == row['bytes'] and sha(b) == row['sha256'], 'Needed restore bytes differ')
                dest = destination(restore_root, key)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest = destination(restore_root, key)
                with dest.open('xb') as f:
                    f.write(b)
                require(dest.read_bytes() == b, 'Restored bytes differ')
    return {'restored_files': len(index), 'restored_bytes': sum(r['bytes'] for r in index.values()),
            'input_archives': len(rows), 'output': str(args.output), 'retired_roots_excluded': [],
            'restore_scope': 'archive historical index; no filtering by current retired roots'}


def check_git_chain(args, scope):
    """Reuse the existing archive-input list; inspect real bundle boundaries, not a counter."""
    baseline = scope.config.get('git_original_baseline')
    require(isinstance(baseline, str) and re.fullmatch('[0-9a-f]{40}', baseline),
            'Scope needs the exact original Git baseline')
    require(args.base != args.target, 'Git target must advance beyond its prerequisite')
    if args.base == baseline:
        require(not args.inputs_json, 'A baseline cumulative needs no predecessor chain')
        return {'original_baseline': baseline, 'increments_after_cumulative': 0, 'parents': []}
    require(args.inputs_json, 'Git increment needs the actual cumulative and preceding increments via --inputs-json')
    cfg = json.loads(args.inputs_json.read_bytes())
    require(cfg.get('schema') == 'immortal-defiance-consolidation-inputs-v1', 'Wrong Git input schema')
    rows = cfg.get('archives')
    require(isinstance(rows, list) and rows, 'Supply the actual cumulative first')
    require(len(rows) <= 8, 'Eight Git increments reached; build a new original-baseline cumulative')
    seen = set(); verified = []; previous = baseline
    for row in rows:
        require(isinstance(row, dict), 'Invalid Git archive input')
        locator = row.get('drive_id')
        require(isinstance(locator, str) and locator.strip() == locator and locator and locator not in seen,
                'Every Git parent needs a unique exact Drive locator')
        seen.add(locator)
        require(type(row.get('bytes')) is int and row['bytes'] > 0 and
                isinstance(row.get('sha256'), str) and re.fullmatch('[0-9a-f]{64}', row['sha256']),
                'Git parent requires exact bytes and SHA256')
        path = Path(row['path']).resolve(); before = signature(path); identity = file_identity(path)
        require(all(identity[k] == row[k] for k in ('bytes', 'sha256')), 'Git parent identity differs: ' + str(path))
        prerequisites = []; targets = []
        with path.open('rb') as f:
            require(f.readline() == b'# v2 git bundle\n', 'Expected the existing SHA1 v2 Git bundle')
            for _ in range(64):
                line = f.readline(65537)
                require(line and len(line) <= 65536, 'Invalid or excessive Git bundle header')
                if line == b'\n':
                    break
                raw = line.decode('utf-8').rstrip('\n')
                if raw.startswith('-'):
                    oid = raw[1:].split(' ', 1)[0]
                    require(re.fullmatch('[0-9a-f]{40}', oid), 'Invalid Git prerequisite')
                    prerequisites.append(oid)
                else:
                    fields = raw.split(' ')
                    require(len(fields) == 2 and re.fullmatch('[0-9a-f]{40}', fields[0]) and
                            fields[1] in ('HEAD', 'refs/heads/main'), 'Unexpected Git bundle reference')
                    targets.append(fields[0])
            else:
                raise ValueError('Excessive Git bundle header')
        require(prerequisites == [previous] and len(targets) == 1,
                'Git parent chain is missing, out of order, or does not start at original baseline')
        target = targets[0]
        require(target != previous, 'Git parent does not advance')
        git(scope.repo, 'bundle', 'verify', path)
        git(scope.repo, 'merge-base', '--is-ancestor', previous, target)
        require(before == signature(path), 'Git parent changed during verification')
        verified.append({'path': str(path), 'drive_id': locator, **identity,
                         'prerequisite': previous, 'target': target})
        previous = target
    require(previous == args.base, 'Git parent chain endpoint differs from requested prerequisite')
    return {'original_baseline': baseline, 'increments_after_cumulative': len(rows), 'parents': verified}


def build_git_bundle(args, scope):
    require(re.fullmatch('[0-9a-f]{40}', args.target) and re.fullmatch('[0-9a-f]{40}', args.base), 'Exact Git OIDs required')
    require(git(scope.repo, 'rev-parse', 'HEAD').decode().strip() == args.target, 'Actual HEAD differs from target')
    git(scope.repo, 'merge-base', '--is-ancestor', args.base, args.target)
    chain = check_git_chain(args, scope)
    require(args.output.is_absolute() and not args.output.exists(), 'Use a new explicit bundle output')
    # Same named-HEAD route already used by daily increments; no repository/ref/index write.
    git(scope.repo, 'bundle', 'create', args.output, 'HEAD', '^' + args.base)
    verification = git(scope.repo, 'bundle', 'verify', args.output).decode()
    heads = git(scope.repo, 'bundle', 'list-heads', args.output).decode()
    require(heads.strip() == args.target + ' HEAD', 'Unexpected bundle ref/target')
    return {'path': str(args.output), **file_identity(args.output), 'target': args.target,
            'prerequisite': args.base, 'target_tree': git(scope.repo, 'rev-parse', args.target + '^{tree}').decode().strip(),
            'verified': True, 'bundle_ref': 'HEAD', 'git_chain': chain, 'mode': 'increment or cumulative selected solely by explicit prerequisite OID',
            'restore': 'Restore original complete Git baseline, then this bundle if its prerequisite is the original baseline; for an incremental bundle use the explicitly listed preceding cumulative/increments. Fetch HEAD into a new isolated repository, verify target/tree. No source repository fallback.'}


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace', type=Path, default=Path.cwd())
    p.add_argument('--shared', type=Path, help='Explicit shared work directory on this machine')
    p.add_argument('--temporary', type=Path, help='Exact existing root of the selected temporary evidence; no machine default')
    p.add_argument('--scope', type=Path, default=Path(__file__).with_name('backup-scope.json'))
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('inventory')
    g = sub.add_parser('git-bundle'); g.add_argument('--base', required=True); g.add_argument('--target', required=True); g.add_argument('--output', type=Path, required=True); g.add_argument('--inputs-json', type=Path)
    for cmd in ('increment', 'consolidate', 'restore'):
        s = sub.add_parser(cmd)
        s.add_argument('--inputs-json', type=Path)
        s.add_argument('--base-transport-manifest', nargs=2, metavar=('MANIFEST', 'SHA256'))
        s.add_argument('--base', type=Path); s.add_argument('--base-drive-id'); s.add_argument('--base-sha256')
        s.add_argument('--parent-delta', nargs=2, action='append', default=[], metavar=('PATH', 'DRIVE_ID'))
        s.add_argument('--output', type=Path, required=True)
        if cmd != 'restore':
            s.add_argument('--formal-base', required=True); s.add_argument('--stamp', required=True)
            s.add_argument('--check-only', action='store_true')
    s = sub.add_parser('verify'); s.add_argument('archive', type=Path)
    a = p.parse_args()
    if a.command == 'verify':
        result = verify_archive(a.archive.resolve())
    elif a.command == 'restore':
        result = restore(a, None)
    else:
        require(a.shared is not None, '--shared is required for operations that read the current work scope')
        scope = Scope(a.scope, a.workspace, a.shared, Path(__file__).resolve().parent, a.temporary)
        if a.command == 'git-bundle':
            result = build_git_bundle(a, scope)
        elif a.command == 'inventory':
            old = scope.selected(True); current = scope.selected()
            result = {'before_files': len(old), 'before_bytes': sum(p.stat().st_size for p in old.values()),
                      'after_files': len(current), 'after_bytes': sum(p.stat().st_size for p in current.values()),
                      'retired_selected_files': len(set(old) - set(current)),
                      'retired_roots': scope.config.get('retired_roots', [])}
        elif a.command == 'restore':
            result = restore(a, scope)
        else:
            require(re.fullmatch(r'[0-9]{8}-[0-9]{4,6}', a.stamp), 'Use YYYYMMDD-HHMM[SS] stamp')
            result = capture(a, scope)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
