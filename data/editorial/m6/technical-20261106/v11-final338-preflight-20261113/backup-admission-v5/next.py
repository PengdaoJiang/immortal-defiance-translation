#!/usr/bin/env python3
"""Disaster-recovery NEW CANDIDATE, not original r28 bytes. No upload/commit.
Only pre-PROJECT M6 increments. Standard library + Git; no pipeline imports.
Output is an existing-format six-member ZIP plus external identity receipt.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zipfile
from datetime import datetime, timezone

BASE = '782d4ff9fadb3148e8a312bd7b63ba735ff9b1f4'
PREV = 'private-drive-2816c6cdc0e168589e'
PREVSHA = '88e6bc5db131d88926d0c513b1e3783c27b2bc7bbf191a598d208e60d2b43e0a'
MAX_OBJECT = 8 * 1024**2
MAX_TOTAL = 32 * 1024**2
MAX_BUNDLE = 16 * 1024**2
MAX_ZIP = 17 * 1024**2
MAX_PATHS = 2000
EXACT = {'data/alignment/status.tsv', 'data/editorial/translation-work-packages.json',
         'data/governance/task-receipts.tsv', 'docs/workflow/continuation-20260919.md'}
MEMBERS = {'README.txt', 'project.bundle', 'CHECKPOINT.json',
           'verification/committed-diff-manifest.json',
           'verification/git-bundle-verify.txt', 'verification/strict-pack-index.txt'}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def js(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()

def git(repo, *args, data=None):
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS='1', GIT_CONFIG_NOSYSTEM='1')
    return subprocess.run(['git', '-C', str(repo), *args], input=data,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          env=env, check=True).stdout

CORE = 'scripts/optimized_translation/combined_adjudication.py'
CORE_BEFORE = '8e7b4257ee51c1e4e2630caeacef2b1205b104cc83370b9267031b913fb19fde'
CORE_AFTER = '0d3abdfb7470638c1be99ece6ac6941c4d1c4bad1f2899c7482f6591dcca6e61'

REVIEWED_SCRIPTS = {'scripts/novel_pipeline.py': {'before': {'bytes': 1386515, 'sha256': '0ecf023d1d45d0dc3853f11144625fd690aef636a9de4297e573a7e94e0b7f6d'}, 'after': {'bytes': 1384739, 'sha256': 'dd21cd773eac371e1889b614fc6e8ae65844b33003c2cf42180a70aa370a830b'}}, 'scripts/m6_final_reuse.py': {'before': None, 'after': {'bytes': 19680, 'sha256': '7ce671c3789f635af0b6d644820711bc66f944e2b81ebfd3be944e56d84a63c8'}}, 'scripts/reuse_kernel.py': {'before': None, 'after': {'bytes': 11064, 'sha256': '33cd33d43f39a6e503455b1cfd2aaa6f7c664128e2c93295d92b1c2546eb0cfe'}}, 'scripts/capture_archive.py': {'before': None, 'after': {'bytes': 2315, 'sha256': 'b6bc4f8949ae0a8bc0d720dd559c9e7a71380f0a911a9c20e7067a21147a27c2'}}, 'scripts/status_relations.py': {'before': None, 'after': {'bytes': 3295, 'sha256': '821d2def7d0ffe283fa63aef00484c739c8e1b4f42458a5d55a9290f3312ff25'}}, 'scripts/historical_m5.py': {'before': None, 'after': {'bytes': 7125, 'sha256': 'a2740e5a2aa48e43764df8ac4d446d5c78be46bb45c831897eb4c0877fb2a763'}}}

def verify_reviewed_script(path, status, before, after):
    require(path in REVIEWED_SCRIPTS, 'unreviewed script path')
    rule = REVIEWED_SCRIPTS[path]
    require(status == ('M' if rule['before'] is not None else 'A'), 'only exact reviewed script add/transition')
    if rule['before'] is None:
        require(before is None, 'new reviewed helper must not replace existing content')
    else:
        require(type(before) is bytes and len(before) == rule['before']['bytes']
                and sha(before) == rule['before']['sha256'], 'reviewed script predecessor mismatch')
    require(type(after) is bytes and len(after) == rule['after']['bytes']
            and sha(after) == rule['after']['sha256'], 'reviewed script final bytes mismatch')

def verify_reviewed_script_cut(path, data):
    require(path in REVIEWED_SCRIPTS, 'unreviewed script checkpoint path')
    pin = REVIEWED_SCRIPTS[path]['after']
    require(type(data) is bytes and len(data) == pin['bytes'] and sha(data) == pin['sha256'],
            'exact reviewed final script must remain at checkpoint cut')

# Fixed V12 representation-reader candidates only; activation remains independently reviewed.
READER_TRANSITIONS = {'scripts/pipeline_governance.py': {'before': {'bytes': 71304, 'sha256': '4be7b792367d574c8bce97d5aa17784aa49737c6ddc7fcbf6c6a494ece59a1f9'}, 'after': {'bytes': 72505, 'sha256': '38f1f9a58bb3f54c8b70406803e21b7037e40184afa4c138fb16d5cee88d06b2'}}, 'scripts/optimized_translation/combined_adjudication.py': {'before': {'bytes': 75290, 'sha256': '0d3abdfb7470638c1be99ece6ac6941c4d1c4bad1f2899c7482f6591dcca6e61'}, 'after': {'bytes': 80880, 'sha256': '5cc4cfaf7f37ec3f95bc1bd4f1328e12a2aef6e3b218da0f26174585ac613f33'}}}

# Exact V11 final338 candidate pair; activation requires independent review.
FINAL338_TRANSITIONS = {'scripts/pipeline_governance.py': {'before': {'bytes': 72505, 'sha256': '38f1f9a58bb3f54c8b70406803e21b7037e40184afa4c138fb16d5cee88d06b2'}, 'after': {'bytes': 73674, 'sha256': 'feb9d718af4aaada1b558f3262dd2aa00818db381b5fe431c0918f0e673d880d'}}, 'scripts/optimized_translation/combined_adjudication.py': {'before': {'bytes': 80880, 'sha256': '5cc4cfaf7f37ec3f95bc1bd4f1328e12a2aef6e3b218da0f26174585ac613f33'}, 'after': {'bytes': 90127, 'sha256': '1f813ec7b907f8ac7f2485fc8c1a5d7226b4854cec0ce5431802b36cd69baca7'}}}

def reader_transition(path, status, before, after):
    rules = (READER_TRANSITIONS.get(path), FINAL338_TRANSITIONS.get(path))
    return any(rule is not None and status == 'M' and type(before) is bytes
               and type(after) is bytes and len(before) == rule['before']['bytes']
               and sha(before) == rule['before']['sha256']
               and len(after) == rule['after']['bytes'] and sha(after) == rule['after']['sha256']
               for rule in rules)

def reader_cut(path, data):
    rules = (READER_TRANSITIONS.get(path), FINAL338_TRANSITIONS.get(path))
    return any(rule is not None and type(data) is bytes
               and len(data) == rule['after']['bytes'] and sha(data) == rule['after']['sha256']
               for rule in rules)


def allowed(path):
    return (path == CORE or path in REVIEWED_SCRIPTS or path in READER_TRANSITIONS or path in EXACT or re.fullmatch(r'translation/en/units/SU-\d{6}\.json', path)
            or path.startswith('data/editorial/m6/')) and not any(
                p in ('', '.', '..') for p in path.split('/'))

def changes(repo, base, head):
    parts = git(repo, 'diff', '--no-ext-diff', '--no-renames', '--name-status', '-z', base, head).split(b'\0')[:-1]
    require(len(parts) % 2 == 0, 'unexpected diff format')
    return [(parts[i].decode(), parts[i+1].decode('utf-8')) for i in range(0, len(parts), 2)]

def committed_json(repo, head, path):
    return json.loads(git(repo, 'show', f'{head}:{path}'))

def verify_previous(path, base, expected_sha):
    require(path.stat().st_size <= MAX_ZIP, 'previous ZIP too large')
    raw = path.read_bytes()
    require(sha(raw) == expected_sha, 'previous raw ZIP SHA mismatch')
    with zipfile.ZipFile(path) as z:
        require(len(z.infolist()) == 6 and set(z.namelist()) == MEMBERS, 'previous member set')
        require(sum(i.file_size for i in z.infolist()) <= MAX_TOTAL, 'previous expansion cap')
        cp = json.loads(z.read('CHECKPOINT.json'))
        require(cp['format'] == 'scoped-m6-local-checkpoint/v1' and cp['local_head'] == base, 'previous cut/schema')
        require(len(cp['files']) == 5 and {v['path'] for v in cp['files']} == MEMBERS-{'CHECKPOINT.json'}, 'previous file manifest')
        for f in cp['files']:
            b = z.read(f['path'])
            require(len(b) == f['bytes'] and sha(b) == f['sha256'], 'previous member SHA mismatch')
        return {'drive_id': PREV, 'bytes': len(raw), 'sha256': sha(raw),
                'local_head': base, 'members': [dict(path=n, bytes=len(z.read(n)), sha256=sha(z.read(n))) for n in sorted(MEMBERS)]}

def preproject_approved(packages, project, gate):
    # Exact known package census; 13 approved bodies are NOT PROJECT approval.
    bodies = {f'TR-V{i:02d}' for i in range(1, 14)}
    require(type(packages) is list and all(type(p) is dict for p in packages),
            'package census must be a list of objects')
    ids = [p.get('scope_id') for p in packages]
    require(all(type(i) is str for i in ids) and len(ids) == len(set(ids))
            and set(ids) == bodies | {'TR-META'}, 'exact unique thirteen body packages and META required')
    approved = sorted(p['scope_id'] for p in packages
                      if p['scope_id'] in bodies and p['m6']['status'] == 'approved')
    require(any(p['scope_id'] == 'TR-META' and p['m6']['status'] == 'approved'
                for p in packages), 'metadata not approved')
    require(project['status'] == 'not-started', 'PROJECT state outside restored scope')
    require(gate['bilingual_edit_approved'] is False and gate['local_master_accepted'] is False,
            'PROJECT/M7 boundary')
    return approved

def build(repo, head, output, units, paragraphs, summary, previous_zip):
    repo, output = Path(repo).resolve(), Path(output).resolve()
    require(re.fullmatch('[0-9a-f]{40}', head) and re.fullmatch('[0-9a-f]{40}', BASE), 'full immutable SHA required')
    require(re.fullmatch('[0-9a-f]{64}', PREVSHA) and re.fullmatch('[A-Za-z0-9_-]+', PREV), 'previous identity required')
    require(git(repo, 'rev-parse', f'{head}^{{commit}}').decode().strip() == head, 'head is not exact commit')
    git(repo, 'merge-base', '--is-ancestor', BASE, head)
    require(BASE != head, 'empty increment')
    require(not output.exists() and not Path(str(output)+'.identity.json').exists(), 'output already exists')
    require(output.suffix == '.zip' and output.parent.is_dir(), 'existing output parent and .zip required')
    require(0 <= units <= 2079 and 0 <= paragraphs <= 120697, 'coverage range')
    packages = committed_json(repo, head, 'data/editorial/translation-work-packages.json')['packages']
    project = committed_json(repo, head, 'data/editorial/bilingual-edit-approval.json')
    gate = committed_json(repo, head, 'data/editorial/delivery-gate.json')['editorial_decisions']
    approved = preproject_approved(packages, project, gate)
    previous = verify_previous(Path(previous_zip), BASE, PREVSHA)
    commits = git(repo, 'rev-list', f'{BASE}..{head}').decode().splitlines()
    require(len(commits) <= 300, 'commit cap')
    # Check every included commit, not merely the endpoint diff: no hidden reverted core/source writes.
    touched = set()
    for c in commits:
        parents = git(repo, 'show', '-s', '--format=%P', c).decode().split()
        require(len(parents) == 1, 'merge/root increment requires separate review')
        for status, path in changes(repo, parents[0], c):
            require(status in ('A','M') and allowed(path), 'out-of-scope or destructive path: '+path)
            if path == CORE:
                require((status == 'M'
                        and sha(git(repo, 'show', parents[0]+':'+path)) == CORE_BEFORE
                        and sha(git(repo, 'show', c+':'+path)) == CORE_AFTER)
                        or reader_transition(path, status,
                            git(repo, 'show', parents[0]+':'+path) if status == 'M' else None,
                            git(repo, 'show', c+':'+path)),
                        'only independently reviewed exact reader transitions')
            elif path in READER_TRANSITIONS:
                require(reader_transition(path, status,
                        git(repo, 'show', parents[0]+':'+path) if status == 'M' else None,
                        git(repo, 'show', c+':'+path)), 'exact V12 reader transition')
            if path in REVIEWED_SCRIPTS:
                verify_reviewed_script(path, status,
                    git(repo, 'show', parents[0]+':'+path) if status == 'M' else None,
                    git(repo, 'show', c+':'+path))
            mode = git(repo, 'ls-tree', c, '--', path).decode().split()[0]
            require(mode in ('100644', '100755'), 'nonregular intermediate member')
            touched.add(path)
    if CORE in touched:
        require(sha(git(repo, 'show', head+':'+CORE)) == CORE_AFTER
                or reader_cut(CORE, git(repo, 'show', head+':'+CORE)),
                'exact reviewed reader must remain at checkpoint cut')
    for path in sorted((touched & set(READER_TRANSITIONS)) - {CORE}):
        require(reader_cut(path, git(repo, 'show', head+':'+path)), 'exact final V12 reader cut')
    for path in sorted(touched & set(REVIEWED_SCRIPTS)):
        verify_reviewed_script_cut(path, git(repo, 'show', head+':'+path))
    require(len(touched) <= MAX_PATHS, 'changed-path cap')
    ids = git(repo, 'rev-list', '--objects', '--no-object-names', f'{BASE}..{head}').splitlines()
    require(len(ids) <= 10000, 'object-count cap')
    info = git(repo, 'cat-file', '--batch-check=%(objectname) %(objecttype) %(objectsize)', data=b'\n'.join(ids)+b'\n').decode().splitlines()
    sizes = [int(line.split()[2]) for line in info]
    require(all(s <= MAX_OBJECT for s in sizes) and sum(sizes) <= MAX_TOTAL, 'object-size cap')
    manifest = []
    for status, path in changes(repo, BASE, head):
        blob = git(repo, 'rev-parse', f'{head}:{path}').decode().strip()
        data = git(repo, 'cat-file', 'blob', blob)
        mode = git(repo, 'ls-tree', head, '--', path).decode().split()[0]
        require(mode in ('100644','100755'), 'nonregular changed member')
        manifest.append(dict(status=status, path=path, bytes=len(data), sha256=sha(data), git_blob=blob))
    with tempfile.TemporaryDirectory(prefix='m6-scoped-') as temp:
        tmp = Path(temp); isolated = tmp/'git'
        git(tmp, 'init', '--bare', str(isolated))
        objects = git(repo, 'rev-parse', '--path-format=absolute', '--git-path', 'objects').decode().strip()
        (isolated/'objects/info/alternates').write_text(objects+'\n')
        git(isolated, 'update-ref', 'refs/heads/checkpoint', head)
        git(isolated, 'symbolic-ref', 'HEAD', 'refs/heads/checkpoint')
        bundle = tmp/'project.bundle'
        git(isolated, 'bundle', 'create', str(bundle), 'HEAD', '^'+BASE)
        require(bundle.stat().st_size <= MAX_BUNDLE, 'bundle cap')
        raw = bundle.read_bytes(); header, pack = raw.split(b'\n\n',1)
        prereqs = [line[1:41].decode() for line in header.splitlines() if line.startswith(b'-')]
        require(prereqs == [BASE] and (head+' HEAD').encode() in header.splitlines(), 'bundle exact prerequisite/head')
        require(pack[:4] == b'PACK', 'pack header')
        strict = git(isolated, 'index-pack', '--stdin', '--strict', '--fix-thin', data=pack)
        verification = subprocess.run(['git','-C',str(isolated),'bundle','verify',str(bundle)],capture_output=True,check=True)
        readme = (f'M6 scoped committed continuation increment.\nExact Git cut: {head}\nRequired prior Git cut: {BASE}\nRequired prior Drive package: {PREV}\nRequired prior archive SHA256: {PREVSHA}\n'
                  f'\nReported installed coverage: {units} units / {paragraphs} source paragraphs (caller-supplied, not recomputed).\nApproved body packages: {", ".join(approved)} ({len(approved)}/13). TR-META approved; M6 PROJECT not started/accepted. M7 not started.\n\n{summary}\n\n'
                  'Only immutable committed increment; no uncommitted/untracked files. New evidence does not confer literary acceptance. Restore the prior chain and historical Git/LFS baseline first. Not an independent full-history/LFS backup or native pack. Verify raw ZIP and member hashes, bundle verify, then fetch into a separate recovery branch; only the authorized formal outlet integrates. No GitHub upload. Disaster-recovery new builder candidate, not original r28 bytes.\n').encode()
        files = {'README.txt':readme, 'project.bundle':raw,
                 'verification/committed-diff-manifest.json':js(manifest),
                 'verification/git-bundle-verify.txt':verification.stdout+verification.stderr,
                 'verification/strict-pack-index.txt':strict}
        checkpoint = dict(format='scoped-m6-local-checkpoint/v1', created_at_utc=datetime.now(timezone.utc).isoformat(), git_prerequisite=BASE, local_head=head, previous_drive_id=PREV, previous_zip_sha256=PREVSHA, local_units=units, local_paragraphs=paragraphs, approved_body_volumes=approved, approved_metadata_package='TR-META', M6_PROJECT_accepted=False, complete_history_or_lfs_backup=False, uncommitted_files_included=False, git_bundle_objects=struct.unpack('>I',pack[8:12])[0], files=[dict(path=n,bytes=len(b),sha256=sha(b)) for n,b in sorted(files.items())])
        files['CHECKPOINT.json'] = js(checkpoint)
        archive = tmp/'out.zip'
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
            for n,b in sorted(files.items()): z.writestr(n,b)
        require(archive.stat().st_size <= MAX_ZIP, 'ZIP cap')
        with zipfile.ZipFile(archive) as z:
            require(z.testzip() is None and set(z.namelist()) == MEMBERS, 'ZIP check')
            for n,b in files.items(): require(z.read(n) == b, 'ZIP member check')
        receipt = dict(local_head=head, git_prerequisite=BASE, previous=previous,
                       current=dict(drive_id=None, upload_status='not_uploaded', bytes=archive.stat().st_size, sha256=sha(archive.read_bytes()), members=[dict(path=n,bytes=len(b),sha256=sha(b)) for n,b in sorted(files.items())]))
        # Exclusive creation: never overwrite a prior backup. Identity remains external because
        # Drive assigns its new ID only after upload; the formal uploader must bind it then.
        with output.open('xb') as f: f.write(archive.read_bytes())
        with Path(str(output)+'.identity.json').open('xb') as f: f.write(js(receipt))
    return receipt

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',default='.')
    p.add_argument('--head',required=True); p.add_argument('--output',required=True)
    p.add_argument('--units',required=True,type=int); p.add_argument('--paragraphs',required=True,type=int)
    p.add_argument('--summary',required=True); p.add_argument('--previous-zip',required=True)
    a=p.parse_args(); print(json.dumps(build(a.repo,a.head,a.output,a.units,a.paragraphs,a.summary,a.previous_zip),indent=2))

if __name__ == '__main__': main()
