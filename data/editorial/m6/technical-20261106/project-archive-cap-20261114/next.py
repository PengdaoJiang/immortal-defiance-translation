#!/usr/bin/env python3
"""Disaster-recovery NEW CANDIDATE, not original r28 bytes. No upload/commit.
Pre-PROJECT M6 and explicitly admitted actual PROJECT checkpoint increments. Standard library + Git; no pipeline imports.
Output is an existing-format six-member ZIP plus external identity receipt.
"""
import argparse
import csv
import io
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

BASE = '0171f6558d9b15561eb07673f48bc49249fb69aa'
PREV = 'private-drive-671354aa4bb0e6737a'
PREVSHA = 'c5b1c24c208cbbce9a1f0d40c855742659bede895c98d7b563a9c73c3932f910'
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

M5_ROW_TRANSITION = {'path': 'scripts/historical_m5.py', 'before': {'bytes': 7125, 'sha256': 'a2740e5a2aa48e43764df8ac4d446d5c78be46bb45c831897eb4c0877fb2a763'}, 'after': {'bytes': 9379, 'sha256': '81ec963e2e2634a1cc779a4d1040e6b195ebd33691de3c5d6ed92bc9743aba0a'}}

def verify_reviewed_script(path, status, before, after):
    if path == M5_ROW_TRANSITION["path"] and status == "M":
        rule = M5_ROW_TRANSITION
        require(type(before) is bytes and len(before) == rule["before"]["bytes"]
                and sha(before) == rule["before"]["sha256"], "exact M5 row helper predecessor")
        require(type(after) is bytes and len(after) == rule["after"]["bytes"]
                and sha(after) == rule["after"]["sha256"], "exact M5 row helper successor")
        return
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
    if path == M5_ROW_TRANSITION["path"] and type(data) is bytes:
        pin = M5_ROW_TRANSITION["after"]
        if len(data) == pin["bytes"] and sha(data) == pin["sha256"]:
            return
    require(path in REVIEWED_SCRIPTS, 'unreviewed script checkpoint path')
    pin = REVIEWED_SCRIPTS[path]['after']
    require(type(data) is bytes and len(data) == pin['bytes'] and sha(data) == pin['sha256'],
            'exact reviewed final script must remain at checkpoint cut')

# Fixed V12 representation-reader candidates only; activation remains independently reviewed.
READER_TRANSITIONS = {'scripts/pipeline_governance.py': {'before': {'bytes': 71304, 'sha256': '4be7b792367d574c8bce97d5aa17784aa49737c6ddc7fcbf6c6a494ece59a1f9'}, 'after': {'bytes': 72505, 'sha256': '38f1f9a58bb3f54c8b70406803e21b7037e40184afa4c138fb16d5cee88d06b2'}}, 'scripts/optimized_translation/combined_adjudication.py': {'before': {'bytes': 75290, 'sha256': '0d3abdfb7470638c1be99ece6ac6941c4d1c4bad1f2899c7482f6591dcca6e61'}, 'after': {'bytes': 80880, 'sha256': '5cc4cfaf7f37ec3f95bc1bd4f1328e12a2aef6e3b218da0f26174585ac613f33'}}}

# Exact V11 final338 candidate pair; activation requires independent review.
FINAL338_TRANSITIONS = {'scripts/pipeline_governance.py': {'before': {'bytes': 72505, 'sha256': '38f1f9a58bb3f54c8b70406803e21b7037e40184afa4c138fb16d5cee88d06b2'}, 'after': {'bytes': 73674, 'sha256': 'feb9d718af4aaada1b558f3262dd2aa00818db381b5fe431c0918f0e673d880d'}}, 'scripts/optimized_translation/combined_adjudication.py': {'before': {'bytes': 80880, 'sha256': '5cc4cfaf7f37ec3f95bc1bd4f1328e12a2aef6e3b218da0f26174585ac613f33'}, 'after': {'bytes': 90127, 'sha256': '1f813ec7b907f8ac7f2485fc8c1a5d7226b4854cec0ce5431802b36cd69baca7'}}}

# Exact independently-reviewable V09 P102/C102/A102 parser and source-binding versions.
V09_TRANSITIONS = {'scripts/pipeline_governance.py': {'before': {'bytes': 73674, 'sha256': 'feb9d718af4aaada1b558f3262dd2aa00818db381b5fe431c0918f0e673d880d'}, 'after': {'bytes': 74844, 'sha256': '63966d72f86cf06d8126e08f875fa2122407ba76de67f4766689b5f0439b1d32'}}, 'scripts/optimized_translation/combined_adjudication.py': {'before': {'bytes': 90127, 'sha256': '1f813ec7b907f8ac7f2485fc8c1a5d7226b4854cec0ce5431802b36cd69baca7'}, 'after': {'bytes': 109151, 'sha256': '27be24f073da437b8ddcd7a26f4ce2021b731e29ef2506ea9c65838bf9e15ff0'}}, 'scripts/optimized_translation/scoped_source.py': {'before': {'bytes': 9608, 'sha256': 'ebfe9069e0a9eedd309d93942462d77721d5f266d97190ad4f4a3b8ec46e2f56'}, 'after': {'bytes': 15312, 'sha256': '4f849c75e06d88b0e42a86f75935c5643bf77ddc90c87bfd01c12591c00e8d57'}}}

def reader_transition(path, status, before, after):
    rules = (READER_TRANSITIONS.get(path), FINAL338_TRANSITIONS.get(path), V09_TRANSITIONS.get(path))
    return any(rule is not None and status == 'M' and type(before) is bytes
               and type(after) is bytes and len(before) == rule['before']['bytes']
               and sha(before) == rule['before']['sha256']
               and len(after) == rule['after']['bytes'] and sha(after) == rule['after']['sha256']
               for rule in rules)

def reader_cut(path, data):
    rules = (READER_TRANSITIONS.get(path), FINAL338_TRANSITIONS.get(path), V09_TRANSITIONS.get(path))
    return any(rule is not None and type(data) is bytes
               and len(data) == rule['after']['bytes'] and sha(data) == rule['after']['sha256']
               for rule in rules)


def allowed(path):
    return (path in PROJECT_PATHS or path == CORE or path in REVIEWED_SCRIPTS or path in READER_TRANSITIONS or path in V09_TRANSITIONS or path in EXACT or re.fullmatch(r'translation/en/units/SU-\d{6}\.json', path)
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

# PROJECT admission is external immutable evidence, never inferred from filenames.
PROJECT_PATHS = frozenset({'data/editorial/bilingual-edit-approval.json',
    'data/editorial/m6-bilingual-approved-snapshot.json',
    'data/editorial/history/M6-bilingual-approved.zip', 'data/editorial/delivery-gate.json'})
PROJECT_APPROVAL = 'data/editorial/bilingual-edit-approval.json'
PROJECT_SNAPSHOT = 'data/editorial/m6-bilingual-approved-snapshot.json'
PROJECT_ARCHIVE = 'data/editorial/history/M6-bilingual-approved.zip'
PROJECT_GATE = 'data/editorial/delivery-gate.json'
PROJECT_RECEIPTS = 'data/governance/task-receipts.tsv'

ARCHIVE_CAP_EXCEPTION = {'path': 'data/editorial/history/M6-bilingual-approved.zip', 'bytes': 12034188, 'sha256': '4c584a967e52d7f3bade1f1cc2ca8a9aabc3d20768b149261f7897c081dbd38a', 'git_blob': '94571bfab63435f60aeefd7460dc345b44056c74'}

def object_identity_cap(path, size, digest=None):
    if type(size) is not int or size < 0:
        return False
    return size <= MAX_OBJECT or (path == ARCHIVE_CAP_EXCEPTION['path']
        and size == ARCHIVE_CAP_EXCEPTION['bytes']
        and (digest is None or digest == ARCHIVE_CAP_EXCEPTION['sha256']))

def verify_object_payload_cap(path, raw):
    require(type(raw) is bytes and object_identity_cap(path, len(raw), sha(raw)),
            'object exceeds cap without exact reviewed archive identity')

def verify_git_object_caps(info):
    rows = [line.split() for line in info]
    require(all(len(row) == 3 for row in rows), 'Git object size schema')
    require(all(int(row[2]) <= MAX_OBJECT or (row[0] == ARCHIVE_CAP_EXCEPTION['git_blob']
        and row[1] == 'blob' and int(row[2]) == ARCHIVE_CAP_EXCEPTION['bytes'])
        for row in rows) and sum(int(row[2]) for row in rows) <= MAX_TOTAL, 'object-size cap')

def project_read(repo, head, path):
    if not git(repo, 'ls-tree', head, '--', path).strip():
        return None
    size = int(git(repo, 'cat-file', '-s', head+':'+path))
    require(object_identity_cap(path, size), 'PROJECT artifact size outside exact admission: '+path)
    raw = git(repo, 'show', head+':'+path)
    verify_object_payload_cap(path, raw)
    return raw

def project_row(read, row):
    require(type(row) is dict and set(row) == {'path','bytes','sha256'} and
            type(row['path']) is str and allowed(row['path']) and
            object_identity_cap(row['path'], row['bytes'], row['sha256']) and
            type(row['sha256']) is str and re.fullmatch('[0-9a-f]{64}', row['sha256']),
            'exact bounded PROJECT evidence identity')
    raw = read(row['path'])
    require(type(raw) is bytes and len(raw) == row['bytes'] and sha(raw) == row['sha256'],
            'PROJECT exact identity mismatch')
    return raw

def project_state(read, cut, packages, baseline_gate):
    require(type(cut) is dict and set(cut) == {'phase','files','accepted_run'}, 'PROJECT cut schema')
    rows = cut['files']
    require(type(rows) is dict and set(rows) == PROJECT_PATHS, 'four exact PROJECT artifacts')
    payloads = {}
    for path, row in rows.items():
        if row is None:
            require(path == PROJECT_ARCHIVE and cut['phase'] == 'not-started', 'only absent pre-freeze archive')
            require(read(path) is None, 'unrecorded PROJECT archive exists')
        else:
            require(row.get('path') == path, 'PROJECT path alias')
            payloads[path] = project_row(read, row)
    approval = json.loads(payloads[PROJECT_APPROVAL]); snap = json.loads(payloads[PROJECT_SNAPSHOT])
    gate = json.loads(payloads[PROJECT_GATE]); decisions = gate['editorial_decisions']
    # Reuse exact package census only; the actual PROJECT phase is checked below.
    approved = preproject_approved(packages, {'status':'not-started'},
        {'bilingual_edit_approved':False,'local_master_accepted':False})
    require(len(approved) == 13, 'PROJECT artifacts require all thirteen actual approved packages')
    require(decisions.get('local_master_accepted') is False and
            gate['artifact_locks'].get('local_master_accepted') == [], 'M7 remains false/unlocked')
    def upstream(value):
        value = json.loads(json.dumps(value))
        value['editorial_decisions'].pop('bilingual_edit_approved', None)
        value['artifact_locks'].pop('bilingual_edit_approved', None)
        return value
    require(upstream(gate) == upstream(baseline_gate), 'upstream delivery data/locks must remain exact')
    require(approval.get('status') in ('not-started','in-review','approved'), 'unknown/stale PROJECT state')
    phase = cut['phase']; require(phase in ('not-started','frozen-reviewing','true-accepted'), 'PROJECT phase')
    if phase == 'not-started':
        require(approval['status'] == snap.get('status') == 'not-started' and
                PROJECT_ARCHIVE not in payloads and snap.get('file_count') == 0 and snap.get('files') == [] and
                snap.get('archive_path') is None and snap.get('archive_sha256') is None and
                decisions['bilingual_edit_approved'] is False and
                gate['artifact_locks']['bilingual_edit_approved'] == [] and cut['accepted_run'] is None,
                'truthful not-started controls without frozen artifact')
        return {'phase':phase,'accepted':False,'approved':approved,
                'dossier_work':'not inferred from approval status'}
    require(snap.get('status') == 'frozen' and snap.get('milestone_id') == 'M6' and
            snap.get('quality_profile') == 'bilingual-approved-v1' and
            snap.get('archive_path') == PROJECT_ARCHIVE and
            snap.get('archive_sha256','').lower() == sha(payloads[PROJECT_ARCHIVE]), 'exact frozen M6 archive relation')
    entries = snap.get('files'); expected = {f'translation/en/units/SU-{i:06d}.json' for i in range(1,2080)} | {
        'data/alignment/status.tsv','data/editorial/translation-issues.tsv',
        'data/editorial/translation-work-packages.json','translation/en/metadata.json'}
    require(type(entries) is list and snap.get('file_count') == len(entries) == 2083 and
            all(type(x) is dict and set(x)=={'path','sha256'} and type(x['sha256']) is str
                and re.fullmatch('[0-9A-F]{64}',x['sha256']) for x in entries) and
            {x['path'] for x in entries} == expected, 'exact frozen member manifest')
    tree = sha(json.dumps(entries,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).upper()
    require(entries == sorted(entries,key=lambda x:x['path']) and
            snap.get('translation_snapshot_sha256') == tree and
            type(snap.get('source_critical_sha256')) is str and re.fullmatch('[0-9A-F]{64}',snap['source_critical_sha256']) and
            type(snap.get('upstream_acceptance_digest')) is str and re.fullmatch('[0-9A-Fa-f]{64}',snap['upstream_acceptance_digest']) and
            type(snap.get('machine_facts')) is dict and bool(snap['machine_facts']) and
            all(v is True for v in snap['machine_facts'].values()), 'frozen identity/facts')
    with zipfile.ZipFile(io.BytesIO(payloads[PROJECT_ARCHIVE])) as z:
        require(len(z.infolist()) == 2083 and set(z.namelist()) == expected,
                'frozen ZIP exact central member identities; no payload re-QA')
    if phase == 'frozen-reviewing':
        require(approval['status'] in ('not-started','in-review') and
                decisions['bilingual_edit_approved'] is False and
                gate['artifact_locks']['bilingual_edit_approved'] == [] and cut['accepted_run'] is None,
                'freeze/review is not acceptance')
        if approval['status'] == 'in-review':
            require(approval.get('source_critical_sha256') == snap['source_critical_sha256'] and
                    approval.get('translation_snapshot_sha256') == tree, 'in-review exact frozen subject')
        return {'phase':phase,'accepted':False,'approved':approved,'dossier_work':'not inferred from approval status'}
    require(approval['status'] == 'approved' and decisions['bilingual_edit_approved'] is True and
            approval.get('source_critical_sha256') == snap['source_critical_sha256'] and
            approval.get('translation_snapshot_sha256') == tree, 'true accepted control correspondence')
    locks = gate['artifact_locks']['bilingual_edit_approved']
    require(type(locks) is list and len(locks)==3 and
            {r['path'] for r in locks} == {PROJECT_APPROVAL,PROJECT_SNAPSHOT,PROJECT_ARCHIVE} and
            all(set(r)=={'path','sha256'} and r['sha256'].lower()==sha(payloads[r['path']]) for r in locks),
            'three exact M6 delivery locks')
    run = cut['accepted_run']
    require(type(run) is dict and set(run)=={'report','receipt_registry','exit_code','scope'} and
            run['exit_code']==0 and run['scope']=='M6-current-bounded-reuse', 'actual bounded accepted run required')
    require(run['report']['path'].startswith('data/editorial/m6/') and
            run['receipt_registry']['path']==PROJECT_RECEIPTS, 'exact accepted evidence paths')
    report = json.loads(project_row(read,run['report']))
    require(report.get('scope')=='M6-current-bounded-reuse' and report.get('snapshot_complete') is True and
            report.get('approval_complete') is True and report.get('milestone',{}).get('state')=='accepted' and
            report.get('upstream_m5',{}).get('state')=='accepted', 'actual accepted report, not a fabricated boolean gate')
    receipt_rows = list(csv.DictReader(io.StringIO(project_row(read,run['receipt_registry']).decode()),delimiter='\t'))
    ids = [approval.get(k) for k in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id')]
    require(len(set(ids))==3 and all(type(x) is str and re.fullmatch('RCP-[0-9]{8}-[0-9]{4}',x) for x in ids), 'actual three receipt IDs')
    selected=[]
    for rid in ids:
        found=[r for r in receipt_rows if r['receipt_id']==rid];require(len(found)==1,'unique actual PROJECT receipt');selected+=found
    require(len({r['task_id'] for r in selected})==3 and
            [r['role'] for r in selected]==['producer','counter-reviewer','adjudicator'] and
            [r['status'] for r in selected]==['completed','completed','accepted'] and
            all(r['scope_id']=='PROJECT' and r['stage']=='M6' for r in selected) and
            selected[1]['review_of_receipt_id']==ids[0] and selected[2]['review_of_receipt_id']==ids[1] and
            approval.get('dossier_path')==selected[0]['output_path'], 'actual distinct linked PROJECT chain')
    for receipt in selected:
        require(receipt['output_path'].startswith('data/editorial/m6/'), 'PROJECT selected own dossier path')
        raw = read(receipt['output_path'])
        require(type(raw) is bytes and len(raw)<=MAX_OBJECT and sha(raw)==receipt['output_sha256'].lower(),
                'actual PROJECT receipt output identity')
    # Native bounded accepted report performs full dossier and role validation;
    # externally reviewed cut pins bind that actual run and these exact inputs.
    return {'phase':phase,'accepted':True,'approved':approved,'dossier_work':'actual accepted chain'}

def load_project_admission(path, expected_sha):
    require(path is not None and type(expected_sha) is str and re.fullmatch('[0-9a-f]{64}',expected_sha), 'externally pinned PROJECT admission required')
    require(Path(path).stat().st_size<=MAX_OBJECT,'PROJECT admission size cap')
    raw=Path(path).read_bytes();require(len(raw)<=MAX_OBJECT and sha(raw)==expected_sha,'PROJECT admission raw identity')
    doc=json.loads(raw)
    require(set(doc)=={'format','base','previous_drive_id','previous_zip_sha256','head','cuts'} and
            doc['format']=='reviewed-project-backup-admission/v1' and doc['base']==BASE and
            doc['previous_drive_id']==PREV and doc['previous_zip_sha256']==PREVSHA and
            type(doc['cuts']) is dict and doc['head'] in doc['cuts'] and
            all(re.fullmatch('[0-9a-f]{40}',h) for h in doc['cuts']), 'exact latest chain and cut admission')
    return doc


def build(repo, head, output, units, paragraphs, summary, previous_zip, project_admission=None, project_admission_sha256=None):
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
    admission = (load_project_admission(project_admission, project_admission_sha256)
                 if project_admission is not None else None)
    baseline_gate = committed_json(repo, BASE, PROJECT_GATE)
    def cut_state(cut):
        require(admission is not None and cut in admission['cuts'], 'actual changed PROJECT cut requires reviewed identities')
        return project_state(lambda path:project_read(repo,cut,path),admission['cuts'][cut],
            committed_json(repo,cut,'data/editorial/translation-work-packages.json')['packages'],baseline_gate)
    if admission is None:
        require(project_admission_sha256 is None, 'orphan PROJECT admission hash')
        require(committed_json(repo,head,PROJECT_SNAPSHOT).get('status') == 'not-started' and not git(repo,'ls-tree',head,'--',PROJECT_ARCHIVE).strip(), 'frozen PROJECT requires exact cut admission even without changed paths')
        approved = preproject_approved(packages, project, gate)
        phase = {'phase':'not-started','accepted':False,'approved':approved,
                 'dossier_work':'not inferred from approval status'}
    else:
        require(admission['head']==head, 'PROJECT exact selected checkpoint head')
        phase = cut_state(head); approved = phase['approved']
    previous = verify_previous(Path(previous_zip), BASE, PREVSHA)
    commits = git(repo, 'rev-list', f'{BASE}..{head}').decode().splitlines()
    require(len(commits) <= 300, 'commit cap')
    # Check every included commit, not merely the endpoint diff: no hidden reverted core/source writes.
    touched = set()
    project_cuts = set()
    for c in commits:
        parents = git(repo, 'show', '-s', '--format=%P', c).decode().split()
        require(len(parents) == 1, 'merge/root increment requires separate review')
        for status, path in changes(repo, parents[0], c):
            require(status in ('A','M') and allowed(path), 'out-of-scope or destructive path: '+path)
            if path in PROJECT_PATHS:
                if c not in project_cuts:
                    prior_project = committed_json(repo, parents[0], PROJECT_APPROVAL)
                    if prior_project.get('status') == 'approved':
                        require(all(project_read(repo,parents[0],q)==project_read(repo,c,q) for q in PROJECT_PATHS), 'accepted PROJECT artifact mutation requires separate review')
                    cut_state(c); project_cuts.add(c)
            if path == CORE:
                require((status == 'M'
                        and sha(git(repo, 'show', parents[0]+':'+path)) == CORE_BEFORE
                        and sha(git(repo, 'show', c+':'+path)) == CORE_AFTER)
                        or reader_transition(path, status,
                            git(repo, 'show', parents[0]+':'+path) if status == 'M' else None,
                            git(repo, 'show', c+':'+path)),
                        'only independently reviewed exact reader transitions')
            elif path in READER_TRANSITIONS or path in V09_TRANSITIONS:
                require(reader_transition(path, status,
                        git(repo, 'show', parents[0]+':'+path) if status == 'M' else None,
                        git(repo, 'show', c+':'+path)), 'exact V12 reader transition')
            if path in REVIEWED_SCRIPTS:
                verify_reviewed_script(path, status,
                    git(repo, 'show', parents[0]+':'+path) if status == 'M' else None,
                    git(repo, 'show', c+':'+path))
            mode = git(repo, 'ls-tree', c, '--', path).decode().split()[0]
            require(mode in ('100644', '100755'), 'nonregular intermediate member')
            size = int(git(repo, 'cat-file', '-s', c+':'+path))
            require(object_identity_cap(path, size), 'large intermediate path not admitted')
            if size > MAX_OBJECT:
                verify_object_payload_cap(path, git(repo, 'show', c+':'+path))
            touched.add(path)
    if admission is not None:
        require(set(admission['cuts']) == project_cuts | {head}, 'no omitted or unused PROJECT cut admission')
    if CORE in touched:
        require(sha(git(repo, 'show', head+':'+CORE)) == CORE_AFTER
                or reader_cut(CORE, git(repo, 'show', head+':'+CORE)),
                'exact reviewed reader must remain at checkpoint cut')
    for path in sorted((touched & (set(READER_TRANSITIONS) | set(V09_TRANSITIONS))) - {CORE}):
        require(reader_cut(path, git(repo, 'show', head+':'+path)), 'exact final V12 reader cut')
    for path in sorted(touched & set(REVIEWED_SCRIPTS)):
        verify_reviewed_script_cut(path, git(repo, 'show', head+':'+path))
    require(len(touched) <= MAX_PATHS, 'changed-path cap')
    ids = git(repo, 'rev-list', '--objects', '--no-object-names', f'{BASE}..{head}').splitlines()
    require(len(ids) <= 10000, 'object-count cap')
    info = git(repo, 'cat-file', '--batch-check=%(objectname) %(objecttype) %(objectsize)', data=b'\n'.join(ids)+b'\n').decode().splitlines()
    verify_git_object_caps(info)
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
                  f'\nReported installed coverage: {units} units / {paragraphs} source paragraphs (caller-supplied, not recomputed).\nApproved body packages: {", ".join(approved)} ({len(approved)}/13). TR-META approved; M6 PROJECT phase: {phase["phase"]}; accepted: {phase["accepted"]}. Dossier activity is not inferred from control status. M7 not started.\n\n{summary}\n\n'
                  'Only immutable committed increment; no uncommitted/untracked files. New evidence does not confer literary acceptance. Restore the prior chain and historical Git/LFS baseline first. Not an independent full-history/LFS backup or native pack. Verify raw ZIP and member hashes, bundle verify, then fetch into a separate recovery branch; only the authorized formal outlet integrates. No GitHub upload. Disaster-recovery new builder candidate, not original r28 bytes.\n').encode()
        files = {'README.txt':readme, 'project.bundle':raw,
                 'verification/committed-diff-manifest.json':js(manifest),
                 'verification/git-bundle-verify.txt':verification.stdout+verification.stderr,
                 'verification/strict-pack-index.txt':strict}
        checkpoint = dict(format='scoped-m6-local-checkpoint/v1', created_at_utc=datetime.now(timezone.utc).isoformat(), git_prerequisite=BASE, local_head=head, previous_drive_id=PREV, previous_zip_sha256=PREVSHA, local_units=units, local_paragraphs=paragraphs, approved_body_volumes=approved, approved_metadata_package='TR-META', M6_PROJECT_accepted=phase['accepted'], M6_PROJECT_phase=phase['phase'], PROJECT_admission_sha256=project_admission_sha256, complete_history_or_lfs_backup=False, uncommitted_files_included=False, git_bundle_objects=struct.unpack('>I',pack[8:12])[0], files=[dict(path=n,bytes=len(b),sha256=sha(b)) for n,b in sorted(files.items())])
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
    p.add_argument('--project-admission'); p.add_argument('--project-admission-sha256')
    a=p.parse_args(); print(json.dumps(build(a.repo,a.head,a.output,a.units,a.paragraphs,a.summary,a.previous_zip,a.project_admission,a.project_admission_sha256),indent=2))

if __name__ == '__main__': main()
