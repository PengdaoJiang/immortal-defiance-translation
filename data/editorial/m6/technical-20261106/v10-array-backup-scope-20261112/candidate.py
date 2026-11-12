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

BASE = 'e7fd9b05cec72482b13086a8b27426d34072f0a5'
PREV = 'private-drive-b7e354a892cc050dee'
PREVSHA = 'e9621d41ae0c5d713de1ce0f4259edf59c5dc3c161af0e6ad08bcc90c70b3290'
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

def allowed(path):
    return (path == CORE or path in EXACT or re.fullmatch(r'translation/en/units/SU-\d{6}\.json', path)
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
    approved = sorted(p['scope_id'] for p in packages if p['scope_id'].startswith('TR-V') and p['m6']['status'] == 'approved')
    require(len(approved) < 13, 'final boundary needs separately reviewed adaptation')
    require(any(p['scope_id'] == 'TR-META' and p['m6']['status'] == 'approved' for p in packages), 'metadata not approved')
    require(committed_json(repo, head, 'data/editorial/bilingual-edit-approval.json')['status'] == 'not-started', 'PROJECT state outside restored scope')
    gate = committed_json(repo, head, 'data/editorial/delivery-gate.json')['editorial_decisions']
    require(gate['bilingual_edit_approved'] is False and gate['local_master_accepted'] is False, 'PROJECT/M7 boundary')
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
                require(status == 'M'
                        and sha(git(repo, 'show', parents[0]+':'+path)) == CORE_BEFORE
                        and sha(git(repo, 'show', c+':'+path)) == CORE_AFTER,
                        'only independently reviewed exact V10 array reader transition')
            mode = git(repo, 'ls-tree', c, '--', path).decode().split()[0]
            require(mode in ('100644', '100755'), 'nonregular intermediate member')
            touched.add(path)
    if CORE in touched:
        require(sha(git(repo, 'show', head+':'+CORE)) == CORE_AFTER,
                'exact reviewed reader must remain at checkpoint cut')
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
