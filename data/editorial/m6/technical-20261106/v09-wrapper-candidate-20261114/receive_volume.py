#!/usr/bin/env python3
"""Bounded whole-volume M6 reception, adapted from the actual V01 receiver.

Default prepare only. A strict, externally pinned contract supplies the exact
final P/C/A, subjects, scope, code identity, counts, receipt IDs and actual
contexts. No evidence is fabricated and unknown literary formats stop.
Only the current sole parent may explicitly invoke apply. One final-approved
scoped QA is reused, never rerun during apply. Existing writer rollback covers
ordinary in-process Exception only, not a crash-atomic multi-file transaction.
"""
import argparse
import copy
import csv
import hashlib
import io
import json
import pathlib
import re
import sys
import os
import subprocess
from datetime import datetime, timezone

sys.dont_write_bytecode = True
Path = pathlib.Path
WRITER = '/root/resume_translation_work'
INDEX_SHA = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
INDEX_BYTES = 539241
FORMAT = 'reviewed-volume-reception-byte-set/v1'
CONTRACT_FORMAT = 'm6-whole-volume-reception-input/v1'
STATUS = 'data/alignment/status.tsv'
CONTROL = 'data/editorial/translation-work-packages.json'
REGISTRY = 'data/governance/task-receipts.tsv'
STATUS_HEADER = ('source_unit_id', 'volume_id', 'declared_chapter', 'translation_status',
                 'source_critical_sha256', 'updated_at', 'notes')
STAGE_KEYS = {'status', 'producer_receipt_id', 'review_receipt_id',
              'adjudication_receipt_id', 'dossier_path', 'updated_at', 'notes'}
# Only these newly admitted whole ranges; legacy scopes retain their guards.
FINAL_WHOLE_SCOPES = {'V09': (1123, 1467, 19134),
                      'V11': (1604, 1784, 9999),
                      'V12': (1785, 1991, 11717)}
EXISTING_NOTE_REPLACEMENTS = {
    'V11': ('translation/en/units/SU-001768.json', '/segments/7/notes',
            'SU-001768-T0008', 'SU-001768-P0008'),
    'V12': ('translation/en/units/SU-001787.json', '/segments/11/notes',
            'SU-001787-T0012', 'SU-001787-P0012'),
}
CONTRACT = None


def need(value, message):
    if not value:
        raise RuntimeError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def js(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, 'duplicate JSON key: ' + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def json_bytes(value, previous=b''):
    text = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    if b'\r\n' in previous:
        text = text.replace('\n', '\r\n')
    return text.encode()


def outside(path, repo):
    need(not path.resolve().is_relative_to(repo), 'preparation path must be outside R')
    need(path.is_absolute() and path == path.resolve() and not path.is_symlink()
         and all(not parent.is_symlink() for parent in path.parents),
         'preparation path must be absolute normalized and without symlink ancestors')


def live(repo, rel):
    need(type(rel) is str and rel and not rel.startswith('/') and '\\' not in rel
         and all(x not in ('', '.', '..') for x in rel.split('/')), 'unsafe relative path')
    cursor = repo
    for part in rel.split('/'):
        cursor /= part
        need(not cursor.is_symlink(), 'symlink in selected path: ' + rel)
    need(cursor.resolve().is_relative_to(repo), 'selected path escapes R')
    return cursor


def stat_identity(path):
    if not path.exists():
        return None
    s = path.stat()
    return {'size': s.st_size, 'mtime_ns': s.st_mtime_ns, 'ctime_ns': s.st_ctime_ns,
            'device': s.st_dev, 'inode': s.st_ino}


def require_fresh_external_pycache(repo):
    """-B alone can still read caches; refuse all project legacy bytecode."""
    prefix = sys._xoptions.get('pycache_prefix')
    need(sys.flags.dont_write_bytecode == 1 and sys.dont_write_bytecode is True
         and '-B' in sys.orig_argv and type(prefix) is str and prefix
         and sys.pycache_prefix == prefix, 'launch needs -B and a fresh external pycache_prefix')
    candidate = Path(prefix)
    need(candidate.is_absolute() and candidate == candidate.resolve()
         and not candidate.is_relative_to(repo) and not candidate.exists()
         and not candidate.is_symlink() and all(not p.is_symlink() for p in candidate.parents),
         'pycache_prefix must be normalized, external, never-existing and without symlinks')
    need(not any(p for p in (repo / 'scripts').rglob('*.pyc')
                 if p.parent.name != '__pycache__'), 'project legacy pyc requires inspection before import')
    return prefix


def git_read(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_NO_REPLACE_OBJECTS='1', GIT_CONFIG_NOSYSTEM='1',
               GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
    process = subprocess.run(['git', '-C', str(repo), *args], env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    need(process.returncode == 0, 'Git read failed: ' + process.stderr.decode(errors='replace')[:300])
    return process.stdout


def bootstrap_code(repo, head, expected):
    need(git_read(repo, 'rev-parse', 'HEAD').strip().decode() == head, 'stale explicit HEAD')
    records = git_read(repo, 'ls-tree', '-r', '-z', head, '--', 'scripts').split(b'\0')
    known, size = set(), 0
    for row in records:
        if not row:
            continue
        meta, name = row.split(b'\t', 1)
        rel = name.decode()
        if not rel.endswith('.py'):
            continue
        mode, kind, oid = meta.decode().split()
        need(mode == '100644' and kind == 'blob', 'plain tracked Python code required')
        raw = live(repo, rel).read_bytes()
        need(hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest() == oid,
             'code differs from explicit HEAD: ' + rel)
        known.add(rel)
        size += len(raw)
    actual = {p.relative_to(repo).as_posix() for p in (repo / 'scripts').rglob('*.py')}
    identity = {'scripts_tree': git_read(repo, 'rev-parse', head + ':scripts').strip().decode(),
                'source_files': len(known), 'source_bytes': size}
    need(actual == known and identity == expected, 'external pipeline-code pin / Python inventory mismatch')
    return identity


def strict_count(value, name, positive=False):
    need(type(value) is int and value >= (1 if positive else 0), 'strict count: ' + name)


def check_row(row):
    need(type(row) is dict and set(row) == {'path', 'bytes', 'sha256', 'git_blob'},
         'exact external domain row fields')
    rel = row['path']
    need(type(rel) is str and rel and not rel.startswith('/') and '\\' not in rel
         and all(x not in ('', '.', '..') for x in rel.split('/')), 'safe external domain path')
    strict_count(row['bytes'], 'row/bytes', positive=True)
    need(type(row['sha256']) is str and re.fullmatch('[0-9a-f]{64}', row['sha256'])
         and type(row['git_blob']) is str and re.fullmatch('[0-9a-f]{40}', row['git_blob']),
         'externally supplied lowercase exact domain identities')


# Exact real V09 P102/C102/A102; no generic role or unit-note exception.
V09_ROLE_PATHS = ['data/editorial/m6/v09/volume-producer-final-20261114/output-locks.json', 'data/editorial/m6/v09/volume-counter-restart-20261113/output-locks.json', 'data/editorial/m6/v09/volume-adjudication-restart-20261113/output-locks.json']
V09_ROLE_CANON = ['73005eddbdcb4a5cc33f92d1e118ad84bb3087efecf14dfb073bbb67580dec8e', 'd799a7b488fecd023b178afb64faf453e52caaa585318bbb727a21238aee49c9', '6c8720e96fb1ecd023bd96edf55964af2c12ae3ab2183ad37312910ee3bb0f2c']
V09_PINS = {'data/editorial/m6/v09/volume-producer-final-20261114/output-locks.json': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/output-locks.json', 'bytes': 5498, 'sha256': '85d0d808705702e5e696b1dcc81980029236df110edb68219c476886ebcd9c20'}, 'data/editorial/m6/v09/volume-producer-final-20261114/producer-reading.md': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/producer-reading.md', 'bytes': 3687, 'sha256': 'c57fccae2171d1b8edcf2430cab533fcdfddba3062c2b27c67d3589a9d92489e'}, 'data/editorial/m6/v09/volume-producer-final-20261114/reading-scope.md': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/reading-scope.md', 'bytes': 1377, 'sha256': '3e3b1f380ebdf4c61f724d76948648ce0488316c4da7d8f1252e4a2fbb00f355'}, 'data/editorial/m6/v09/volume-producer-final-20261114/input-locks.json': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/input-locks.json', 'bytes': 48827, 'sha256': '2fbda0bbcfeddccd9af9fb26dd78c9963876e21211fee331994575909c20e2ad'}, 'data/editorial/m6/v09/volume-producer-final-20261114/changes.json': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/changes.json', 'bytes': 381016, 'sha256': '1976a90bb1867e95f2dfc8b3277938cc059d3cdcab457fe86aef4942c284ede8'}, 'data/editorial/m6/v09/volume-counter-restart-20261113/output-locks.json': {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/output-locks.json', 'bytes': 2998, 'sha256': 'b8a12a2de41973810942c6f32d8bddd798cd0e80d9bb5fd45197c08c22cfe428'}, 'data/editorial/m6/v09/volume-counter-restart-20261113/counter-review.md': {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/counter-review.md', 'bytes': 10492, 'sha256': 'b3fd0789676098d8ecb522145766c4636853da848977a8686d887b29ca82ee13'}, 'data/editorial/m6/v09/volume-counter-restart-20261113/reading-scope.md': {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/reading-scope.md', 'bytes': 1921, 'sha256': '233520a636ef47496c835c17bd264e9dcc2177aa9746574b331d0da6a5b89139'}, 'data/editorial/m6/v09/volume-counter-restart-20261113/input-locks.json': {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/input-locks.json', 'bytes': 4225, 'sha256': 'd2b847511791d84c115f7607fb6a613487677840b9b7df6df3cfed0e25d28adf'}, 'data/editorial/m6/v09/volume-counter-restart-20261113/dispositions.json': {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/dispositions.json', 'bytes': 11689, 'sha256': '7205a7a6a732839cc8f5587261a8ae3a11b079fc1b84c7dcbeb6467b2f8de364'}, 'data/editorial/m6/v09/volume-adjudication-restart-20261113/output-locks.json': {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/output-locks.json', 'bytes': 3251, 'sha256': '254666cc37bdb7bbcb270287bf12c27e6dc39f5c75ce37d9f27efb608d34a73a'}, 'data/editorial/m6/v09/volume-adjudication-restart-20261113/adjudication.md': {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/adjudication.md', 'bytes': 12719, 'sha256': '350bcfd2773464698145c31b86f6d5d8e61b27c5d382be3e17c6ca4311625432'}, 'data/editorial/m6/v09/volume-adjudication-restart-20261113/reading-scope.md': {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/reading-scope.md', 'bytes': 1875, 'sha256': 'c6fa47ab7555a75ceff570cd1e2bc5560fa758485a63a12caf40cdf13d62ccdf'}, 'data/editorial/m6/v09/volume-adjudication-restart-20261113/input-locks.json': {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/input-locks.json', 'bytes': 3774, 'sha256': 'be9b7a99664dcc00809013735067569dc5aaa9a600e2606d46b33d5f21a1fb94'}, 'data/editorial/m6/v09/volume-adjudication-restart-20261113/changes.json': {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/changes.json', 'bytes': 10070, 'sha256': '4da00180bca6e93f73e1a1c02eb042f15999f547fa960de2235ee2b42c5529f5'}, 'data/editorial/m6/v09/producer-followup-unit-notes-20261113/correction-SU-001390.md': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-20261113/correction-SU-001390.md', 'bytes': 1369, 'sha256': '8c3e24d2f2f2a1f08acc6a0e83c9bec0c72b589fc0dc97891663bf61c311d48b'}, 'data/editorial/m6/v09/producer-followup-unit-notes-successor-20261113/correction-SU-001395.md': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-successor-20261113/correction-SU-001395.md', 'bytes': 3744, 'sha256': '4ff6a19b1315e9e63f426d5c2b208ac38eec3ea9b13f0ff67be4cd30e1335b36'}, 'data/editorial/m6/v09/producer-followup-unit-notes-20261113/correction-SU-001396.md': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-20261113/correction-SU-001396.md', 'bytes': 2246, 'sha256': '38af27e636e7a116ea302548ea3279459e3fb8e90ad91c0d750a4e3212ced721'}, 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001404.md': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001404.md', 'bytes': 1235, 'sha256': 'a34e47c444efe108ac2ac6c389e1078785c9ce64021dbb3a30ecec9cbf89c553'}, 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001421.md': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001421.md', 'bytes': 1655, 'sha256': 'd138c5336891d4ac3edc1dc56559eb0281c55ea88849d1e89d6317b8401e7603'}, 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001441.md': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001441.md', 'bytes': 1134, 'sha256': 'd72614228d803505644f4d6b0ed9370bee9e5367d3419ea7559125de054746cf'}, 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001442.md': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001442.md', 'bytes': 1283, 'sha256': 'bb0a8374a262578b4f14427fafd11b40c3ffd929309c3204cf35be1b5c94ffe4'}, 'data/editorial/m6/v09/volume-producer-final-20261114/tail-C-working-excerpt.md': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/tail-C-working-excerpt.md', 'bytes': 2808, 'sha256': '78b7ee1f7bf9d2ff46d8f0b30f0aa92d6d23b49ad2eb9e37ca4e1142638b5bd7'}, 'data/editorial/m6/v09/volume-producer-final-20261114/tail-A-working-excerpt.md': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/tail-A-working-excerpt.md', 'bytes': 1418, 'sha256': '45b13647b9431218745adc40cb391c7d2a82546372ef7310e137fa4f0da24b88'}}
V09_RETENTION = {'path': 'data/editorial/m6/technical-20261106/v09-retained-selection-20261113/SELECTION.json', 'bytes': 912348, 'sha256': 'a70afb31473d20ac18438a19385b90952225d83022a2d90e9963ad0948545fc0'}
V09_SELECTOR = {'role_input_index': 2, 'pointer': '/__technical_v09_final102_retention__'}
V09_BASE = '59298333D60D7BA75283C5D21F68D53C4C7A7F595545BCEF6ABC42BF3E572EC4'
V09_FINAL = '0C6AF5BEFDB2E5B7617A9798628E2D1D1803E0FF37F338B5D28A8830364FD17A'
V09_UNIT_NOTES = {('translation/en/units/SU-001390.json', '/notes'): {'before_sha256': '4b395c4d06f75e51df01b16a7e57061edc953e777011c4ef15daa9f8da43acae', 'after_sha256': 'dd7f84a47ac2e6618eddd10ed21f908cb19dab9b6d131bf587a0a6d7baade481', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-20261113/correction-SU-001390.md', 'bytes': 1369, 'sha256': '8c3e24d2f2f2a1f08acc6a0e83c9bec0c72b589fc0dc97891663bf61c311d48b'}}, ('translation/en/units/SU-001395.json', '/notes'): {'before_sha256': 'd0791534e72b63b22c2f6cdde43ae2a0bc04e71066bd93494bd766eba7767ab6', 'after_sha256': 'f10133383d6d16f24a1bd2d2f3976e2f880a6719d6b215fedfa9b308c74ec09f', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-successor-20261113/correction-SU-001395.md', 'bytes': 3744, 'sha256': '4ff6a19b1315e9e63f426d5c2b208ac38eec3ea9b13f0ff67be4cd30e1335b36'}}, ('translation/en/units/SU-001396.json', '/notes'): {'before_sha256': 'e94d7ec9fffc59fdc143456fd5161191170194a00d535739d32a000a0451e8a2', 'after_sha256': '45942a39595d802a37a8a4d0483ed218dfd520d4c8763695982c7a08e3b202f0', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-20261113/correction-SU-001396.md', 'bytes': 2246, 'sha256': '38af27e636e7a116ea302548ea3279459e3fb8e90ad91c0d750a4e3212ced721'}}, ('translation/en/units/SU-001404.json', '/notes'): {'before_sha256': '3a7ac4d15781e4a7d7908d000da9b903627888d55a39d2aab6050b64d4e4d413', 'after_sha256': 'a474ed5767e949cca76dc77d9a0962ba8e938a66ea7a6e97a2be3655e33a408f', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001404.md', 'bytes': 1235, 'sha256': 'a34e47c444efe108ac2ac6c389e1078785c9ce64021dbb3a30ecec9cbf89c553'}}, ('translation/en/units/SU-001421.json', '/notes'): {'before_sha256': '6ac7e8e4d969a16d5353455a5197903c2263afc0ddb7239718e3007b71b21740', 'after_sha256': '4d7160f48741f249aa754b4ed1a7a556b7ce0ec9bc4c6baaf71bbc5481b9fc73', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001421.md', 'bytes': 1655, 'sha256': 'd138c5336891d4ac3edc1dc56559eb0281c55ea88849d1e89d6317b8401e7603'}}, ('translation/en/units/SU-001441.json', '/notes'): {'before_sha256': '466b8d08eee87d9608526595523b82beb8fec6e6a7a06667e2a57f86db992d3c', 'after_sha256': 'dc72d294b7a648432e067f2e4f3c57946ba8ec45b732b3bfd5f7a0335290b225', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001441.md', 'bytes': 1134, 'sha256': 'd72614228d803505644f4d6b0ed9370bee9e5367d3419ea7559125de054746cf'}}, ('translation/en/units/SU-001442.json', '/notes'): {'before_sha256': '226871edaf08f2a3b123aaa7c2eab9015e071f53adcbd1c7a35069204ed7f6d7', 'after_sha256': '289127b0466b7585a13b3aeb3cb91b5c23adb2cd4512a12106ee61e180794306', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001442.md', 'bytes': 1283, 'sha256': 'bb0a8374a262578b4f14427fafd11b40c3ffd929309c3204cf35be1b5c94ffe4'}}}
V09_ACCEPT_EXCERPT = '**最终文学处分：接受唯一 final P 的完整整卷组合，采用 102 个完整字段操作（95 EN、7 unit.notes，67 文件），其余正文、题名、完整段注、缺键及有效限制保持。无新增必修，无未解决文学 hold。** 这是真实整卷 A，不是把文学终裁再交主任务的建议；安装、机器验收、收据和项目完成仍属正式出口，本文不宣布它们已完成，不启动 M7。'

def v09_root_exact(root, index):
    raw = json.dumps(root, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    return sha(raw) == V09_ROLE_CANON[index]


def v09_verify_roles(snapshot, roots):
    need(ROLE_PATHS == V09_ROLE_PATHS and len(roots) == 3, 'exact V09 role paths')
    for row in V09_PINS.values():
        snapshot.verify(row)
    for i, root in enumerate(roots):
        need(v09_root_exact(root, i) and root == snapshot.doc(ROLE_PATHS[i]), 'exact immutable V09 root')
        need(root['scope_id'] == 'TR-V09', 'V09 genuine whole scope')
    p, c, a = roots
    need(c['producer_root'] == V09_PINS[ROLE_PATHS[0]] and
         a['producer_root'] == V09_PINS[ROLE_PATHS[0]] and
         a['counter_root'] == V09_PINS[ROLE_PATHS[1]], 'actual V09 P/C/A edges')
    chosen = snapshot.doc(ROLE_PATHS[2].replace('output-locks.json','changes.json'))
    need(chosen['selected_operations'] == [{'pointer':'/changes/%d'%i,'disposition':'accept full object'}
         for i in range(102)], 'actual A all102 full-object acceptance')
    need(chosen['producer_root'] == V09_PINS[ROLE_PATHS[0]], 'A selected true final P')
    return True


def v09_plan_objects(snapshot):
    path = V09_ROLE_PATHS[0].replace('output-locks.json','changes.json')
    snapshot.verify(V09_PINS[path])
    changes = snapshot.doc(path)['changes']
    need(len(changes) == 102, 'exact V09 accepted object count')
    return changes


def v09_census(bases, literary, changes, patches):
    """Full-document inversion: only exact accepted95EN+7unit notes differ.

    Segment-note keys/values, titles, all source mappings, order and lifecycle
    remain untouched. Unit notes retain full old pointer text plus exact locked
    factual-correction appendix; no invented segment anchor is admitted.
    """
    need(ROLE_PATHS == V09_ROLE_PATHS and VOLUME_ID == 'V09' and
         COUNTS['changed_unit_notes'] == 7 and len(bases) == len(literary) == 345,
         'exact V09 full102 census')
    expected = {}
    # Constants bind the actual before/after and attachment identities without
    # reading body/source again. Plan provenance is separately authenticated.
    for row in changes:
        need(type(row) is dict and row.get('field_kind') in ('en','unit_notes') and
             row.get('operation') == 'replace' and row.get('before_present') is True
             and row.get('after_present') is True, 'V09 exact existing-string replacement')
        address = (row.get('path'), row.get('pointer'))
        need(address[0] in UNIT_PATHS and address not in expected, 'unique V09 selected address')
        if row['field_kind'] == 'en':
            need(type(address[1]) is str and re.fullmatch(r'/segments/(0|[1-9][0-9]*)/en',address[1]),
                 'V09 exact EN pointer')
        else:
            need(address in V09_UNIT_NOTES and row.get('attachment') == V09_UNIT_NOTES[address]['attachment'],
                 'only seven exact V09 unit-note attachments')
            pin = V09_UNIT_NOTES[address]
            need(row['before_sha256'] == pin['before_sha256'] and row['after_sha256'] == pin['after_sha256'],
                 'V09 exact complete unit-note bytes')
        expected[address] = row
    actual=set(); changed_files=set(); en_count=note_count=0
    for path, old, new in zip(UNIT_PATHS,bases,literary):
        need(type(old['segments']) is list and type(new['segments']) is list and
             len(old['segments']) == len(new['segments']), 'V09 complete unchanged segment array')
        restored=copy.deepcopy(new)
        for i,(left,right) in enumerate(zip(old['segments'],new['segments'])):
            need(type(left['en']) is str and type(right['en']) is str, 'V09 exact English strings')
            if left['en'] == right['en']:continue
            address=(path,'/segments/%d/en'%i);row=expected.get(address)
            need(row is not None and row['field_kind']=='en' and
                 row['before_sha256']==sha(left['en'].encode()) and row['after_sha256']==sha(right['en'].encode()) and
                 row['target']==left['target_segment_id'] and row['source_ids']==left['source_paragraph_ids'],
                 'V09 accepted English bytes and original paragraph anchors')
            actual.add(address);changed_files.add(path);en_count+=1;restored['segments'][i]['en']=left['en']
        need('notes' in old and 'notes' in new and type(old['notes']) is str and type(new['notes']) is str,
             'V09 existing complete unit-note string required')
        if old['notes'] != new['notes']:
            address=(path,'/notes');row=expected.get(address);pin=V09_UNIT_NOTES.get(address)
            need(row is not None and pin is not None and row['field_kind']=='unit_notes', 'unaccepted V09 unit note')
            need(sha(old['notes'].encode())==pin['before_sha256'] and sha(new['notes'].encode())==pin['after_sha256'] and
                 new['notes']==old['notes']+'\nM6 factual correction: '+pin['attachment']['path'],
                 'V09 complete old note retained plus exact correction')
            need(row.get('source_unit_id')==old['source_unit_id'] and row.get('target')==old['source_unit_id'] and
                 row['source_ids']==[p for seg in old['segments'] for p in seg['source_paragraph_ids']] and
                 row.get('source_unit_critical_sha256')==old['source_critical_sha256'],
                 'V09 whole-unit note real complete source binding, not invented single anchor')
            actual.add(address);changed_files.add(path);note_count+=1;restored['notes']=old['notes']
        need(restored==old,'V09 changed outside accepted EN/unitnotes: segmentnotes/title/presence/order/source/status')
    need(actual==set(expected) and en_count==95 and note_count==7 and len(changed_files)==67 and
         set(patches)==changed_files,'V09 exact95EN7notes67payload conservation')


def v09_retained(snapshot, repo, bases, literary, changes, aroot):
    v09_verify_roles(snapshot,[snapshot.doc(p) for p in ROLE_PATHS])
    need(v09_root_exact(aroot,2) and CONTRACT['retained_selection']==V09_SELECTOR and
         COUNTS['retained_installed_afters']==381,'exact V09 technical retention admission')
    snapshot.verify(V09_RETENTION); selection=snapshot.doc(V09_RETENTION['path'])
    need(selection['counts']=={'total':389,'en':381,'segment_notes':7,'title':1,
         'selected_target_files':159,'current_exact_matches':389},'exact old V09 preservation census')
    paths={V09_RETENTION['path'],*V09_PINS}; verified=set()
    for row in selection['verified_selected_metadata']:
        snapshot.verify(row);paths.add(row['path']);verified.add(row['path'])
    chosen=v09_plan_objects(snapshot)
    newmap={(x['path'],x['pointer']):(i,x) for i,x in enumerate(chosen)}
    plan={(x['path'],x['pointer']):x for x in changes}
    need(len(plan)==102,'V09 exact selected plan cardinality')
    supers={(x['delta_path'],x['change_index']):x for x in CONTRACT['superseded_afters']}
    seen=set();used=set();en=notes=titles=0
    for row in selection['fields']:
        address=(row['path'],row['pointer']);need(address not in seen and address[0] in UNIT_PATHS,'unique V09 old field')
        seen.add(address);n=UNIT_PATHS.index(address[0]);old=json_pointer(bases[n],address[1]);new=json_pointer(literary[n],address[1])
        need(type(old) is str and old==row['after'] and sha(old.encode())==row['after_sha256'], 'V09 old approved after drift')
        delta=row['delta'];need(delta['path'] in verified,'V09 old delta must have exact metadata verification')
        rawold=json_pointer(snapshot.doc(delta['path']),row['delta_pointer'])
        need(rawold['after']==old,'V09 actual selected original after mismatch')
        kind=row['field_kind'];en+=kind=='en';notes+=kind=='notes';titles+=kind=='chapter_title_en'
        need(kind in ('en','notes','chapter_title_en'),'V09 old field type')
        if address in newmap:
            index,obj=newmap[address]
            need(kind=='en' and obj['before']==old and obj['after']==new,'V09 exact approved old-after successor')
            need(address in plan and plan[address]['before_sha256']==sha(old.encode()) and
                 plan[address]['after_sha256']==sha(new.encode()),'V09 exact new plan bytes')
            key=(delta['path'],int(row['delta_pointer'].rsplit('/',1)[1]))
            need(key in supers,'V09 missing actual supersession selection')
            d=supers[key]; carrier=ROLE_PATHS[2].replace('output-locks.json','adjudication.md')
            need(d['a_output_path']==carrier and d['excerpt']==V09_ACCEPT_EXCERPT and
                 V09_ACCEPT_EXCERPT in snapshot.read(carrier).decode(),'V09 actual complete102 A judgment required')
            used.add(key)
        else:need(new==old,'V09 unselected approved EN/note/title must remain complete')
    need((len(seen),en,notes,titles,len(used))==(389,381,7,1,5) and used==set(supers),
         'V09 old389 partition and exactly5 real accepted successors')
    return sorted(paths)


def configure(contract, *, v08_successor_A=False):
    global CONTRACT, SCOPE_ID, VOLUME_ID, UNIT_IDS, UNIT_PATHS, ALLOW, COUNTS
    global BASE_SUBJECT, FINAL_SUBJECT, ROLE_IDS, ROLE_PATHS, ROLE_SHA, ROLE_INPUT_PATHS, P_INPUT_SHA
    keys = {'format', 'formal_writer_task_id', 'head', 'pipeline_code', 'scope', 'counts',
            'base_subject_sha256', 'final_subject_sha256', 'roles', 'receipt_ids', 'created_at',
            'contexts', 'stage_notes', 'receipt_notes', 'retained_selection', 'superseded_afters'}
    need(type(contract) is dict and set(contract) == keys and contract['format'] == CONTRACT_FORMAT,
         'unknown/extra/missing exact reception input contract fields')
    need(contract['formal_writer_task_id'] == WRITER and
         type(contract['head']) is str and re.fullmatch('[0-9a-f]{40}', contract['head']),
         'actual sole outlet and explicit HEAD')
    code = contract['pipeline_code']
    need(type(code) is dict and set(code) == {'scripts_tree', 'source_files', 'source_bytes'}
         and type(code['scripts_tree']) is str and re.fullmatch('[0-9a-f]{40}', code['scripts_tree']),
         'explicit actual pipeline code identity')
    for key in ('source_files', 'source_bytes'):
        strict_count(code[key], key, positive=True)
    scope = contract['scope']
    need(type(scope) is dict and set(scope) == {'scope_id', 'kind', 'volume_id', 'source_unit_ids'}
         and scope['kind'] == 'volume' and scope['volume_id'] in ('V02', 'V03', 'V04', 'V05', 'V06', 'V07', 'V08', 'V09', 'V10', 'V11', 'V12', 'V13')
         and scope['scope_id'] == 'TR-' + scope['volume_id'], 'supported exact volume scope')
    units = scope['source_unit_ids']
    need(type(units) is list and units and all(type(x) is str and re.fullmatch('SU-[0-9]{6}', x)
         for x in units) and len(units) == len(set(units)), 'unique ordered scope IDs')
    numbers = [int(x[3:]) for x in units]
    need(numbers == list(range(numbers[0], numbers[-1] + 1)), 'continuous ordered whole-volume IDs')
    counts = contract['counts']
    count_keys = {'units', 'paragraphs', 'changed_en', 'changed_unit_files',
                  'present_segment_notes', 'missing_segment_notes', 'retained_installed_afters'}
    if scope['volume_id'] == 'V09':
        count_keys.add('changed_unit_notes')
        need(counts.get('changed_unit_notes') == 7 and type(counts.get('changed_unit_notes')) is int, 'exact V09 seven unit notes')
    if scope['volume_id'] in EXISTING_NOTE_REPLACEMENTS:
        count_keys.add('changed_segment_notes')
    need(type(counts) is dict and set(counts) == count_keys, 'exact explicit count contract')
    if scope['volume_id'] in EXISTING_NOTE_REPLACEMENTS:
        need(type(counts['changed_segment_notes']) is int and counts['changed_segment_notes'] == 1,
             'exactly one approved existing complete segment-note replacement')
    if scope['volume_id'] in FINAL_WHOLE_SCOPES:
        first, last, paragraphs = FINAL_WHOLE_SCOPES[scope['volume_id']]
        need(units == ['SU-%06d' % n for n in range(first, last + 1)]
             and counts['units'] == last - first + 1 and counts['paragraphs'] == paragraphs,
             'exact new whole-volume source range and count')
    for name, value in counts.items():
        strict_count(value, name, positive=name in ('units', 'paragraphs'))
    need(counts['units'] == len(units) and counts['paragraphs'] ==
         counts['present_segment_notes'] + counts['missing_segment_notes']
         and counts['changed_en'] <= counts['paragraphs']
         and counts['changed_unit_files'] <= counts['units']
         and (counts['changed_en'] + counts.get('changed_segment_notes', 0) + counts.get('changed_unit_notes', 0) == 0)
         == (counts['changed_unit_files'] == 0), 'count bounds')
    for key in ('base_subject_sha256', 'final_subject_sha256'):
        need(type(contract[key]) is str and re.fullmatch('[0-9A-F]{64}', contract[key]),
             'explicit exact uppercase literary subject identity')
    roles = contract['roles']
    need(type(roles) is list and len(roles) == 3, 'three explicit actual roles')
    for role in roles:
        need(type(role) is dict and set(role) == {'task_id', 'output_lock', 'input_lock'}
             and type(role['task_id']) is str and role['task_id'], 'exact role contract')
        for name in ('output_lock', 'input_lock'):
            check_row(role[name])
            need(role[name]['path'].endswith('/' + name.replace('_', '-') + 's.json'),
                 'exact supported role lock address')
        need(Path(role['output_lock']['path']).parent == Path(role['input_lock']['path']).parent or
             (v08_successor_A is True and role is roles[2] and
              scope['scope_id'] == 'TR-V08' and role['task_id'] == V08_NEW_IDS[2] and
              role['output_lock']['path'] == V08_SUCCESSOR_A_VIEW and
              v08_same_content(role['input_lock'], V08_SUCCESSOR_A_INPUT)),
             'same exact role domain directory')
    need(len({x['task_id'] for x in roles}) == 3 and
         len({x['output_lock']['path'] for x in roles}) == 3, 'three real distinct identities/roots')
    ids = contract['receipt_ids']
    need(type(ids) is list and len(ids) == len(set(ids)) == 3 and
         all(type(x) is str and re.fullmatch(r'RCP-[0-9]{8}-[0-9]{4}', x) for x in ids),
         'three parent-allocated real receipt IDs required')
    contexts = contract['contexts']
    need(type(contexts) is list and len(contexts) == 3 and all(x in
         ('full-context', 'isolated-context', 'blind-review') for x in contexts), 'actual role contexts')
    created = datetime.fromisoformat(contract['created_at'].replace('Z', '+00:00'))
    need(created.tzinfo is not None and created.utcoffset() == timezone.utc.utcoffset(created),
         'explicit aware UTC receipt time')
    need(type(contract['stage_notes']) is str and contract['stage_notes'].strip()
         and type(contract['receipt_notes']) is list and len(contract['receipt_notes']) == 3
         and all(type(x) is str and x.strip() and not any(c in x for c in '\t\r\n')
                 for x in contract['receipt_notes']), 'explicit retained stage/receipt notes')
    selection = contract['retained_selection']
    need(type(selection) is dict and set(selection) == {'role_input_index', 'pointer'}
         and type(selection['role_input_index']) is int and selection['role_input_index'] in (0, 1, 2)
         and type(selection['pointer']) is str and selection['pointer'].startswith('/'),
         'explicit retained-afters selector in one exact current role input manifest')
    need(type(contract['superseded_afters']) is list, 'explicit superseded-after selection list')
    seen = set()
    for row in contract['superseded_afters']:
        need(type(row) is dict and set(row) == {'delta_path', 'change_index', 'a_output_path', 'excerpt'},
             'unknown installed-after supersession format')
        strict_count(row['change_index'], 'superseded change_index')
        need(type(row['delta_path']) is str and type(row['a_output_path']) is str
             and type(row['excerpt']) is str and row['excerpt'].strip(), 'exact final A disposition excerpt')
        key = (row['delta_path'], row['change_index'])
        need(key not in seen, 'duplicate superseded-after selector')
        seen.add(key)
    CONTRACT = copy.deepcopy(contract)
    SCOPE_ID, VOLUME_ID, UNIT_IDS = scope['scope_id'], scope['volume_id'], list(units)
    UNIT_PATHS = ['translation/en/units/' + x + '.json' for x in UNIT_IDS]
    ALLOW = set(UNIT_PATHS + [STATUS, CONTROL, REGISTRY])
    COUNTS = dict(counts)
    BASE_SUBJECT, FINAL_SUBJECT = contract['base_subject_sha256'], contract['final_subject_sha256']
    ROLE_IDS = [x['task_id'] for x in roles]
    ROLE_PATHS = [x['output_lock']['path'] for x in roles]
    ROLE_INPUT_PATHS = [x['input_lock']['path'] for x in roles]
    ROLE_SHA = [x['output_lock']['sha256'].upper() for x in roles]
    P_INPUT_SHA = roles[0]['input_lock']['sha256'].upper()
    if VOLUME_ID == 'V09':
        need(ROLE_PATHS == V09_ROLE_PATHS and BASE_SUBJECT == V09_BASE and FINAL_SUBJECT == V09_FINAL, 'only exact V09 whole102 contract')
        need(COUNTS['changed_en'] == 95 and COUNTS['changed_unit_files'] == 67 and COUNTS['retained_installed_afters'] == 381, 'exact V09 census')
        need(CONTRACT['retained_selection'] == V09_SELECTOR, 'exact V09 technical selector')


def same_row(left, right):
    return (type(left) is dict and type(right) is dict and
            all(left.get(k) == right.get(k) for k in ('path', 'bytes', 'git_blob')) and
            type(left.get('sha256')) is str and type(right.get('sha256')) is str and
            left['sha256'].lower() == right['sha256'].lower())


def same_frozen_input_member(member, external):
    """Own-output membership is content identity; external Git pin is separate."""
    return (type(member) is dict and type(external) is dict and
            all(member.get(k) == external.get(k) for k in ('path', 'bytes')) and
            type(member.get('sha256')) is str and type(external.get('sha256')) is str and
            member['sha256'].lower() == external['sha256'].lower() and
            ('git_blob' not in member or member['git_blob'] == external.get('git_blob')))


def verify_row(snapshot, repo, row):
    snapshot.verify(row)
    need(snapshot.ref(row['path']) == row['git_blob'], 'external domain Git-blob pin mismatch')
    need(live(repo, row['path']).read_bytes() == snapshot.read(row['path']),
         'current domain working bytes differ from exact selected snapshot')


def json_pointer(value, pointer):
    need(type(pointer) is str and pointer.startswith('/'), 'explicit JSON pointer required')
    for token in pointer[1:].split('/'):
        need(not re.search(r'~(?![01])', token), 'unsupported JSON pointer escape')
        token = token.replace('~1', '/').replace('~0', '~')
        if type(value) is list:
            need(re.fullmatch(r'0|[1-9][0-9]*', token), 'exact JSON array pointer')
            value = value[int(token)]
        else:
            need(type(value) is dict and token in value, 'missing exact JSON pointer')
            value = value[token]
    return value


def census(bases, literary, changes, patches):
    """Invert complete selected documents; only accepted exact en may differ."""
    if VOLUME_ID == 'V09':
        return v09_census(bases, literary, changes, patches)
    if VOLUME_ID in EXISTING_NOTE_REPLACEMENTS:
        return census_existing_note(bases, literary, changes, patches)
    need(len(bases) == len(literary) == COUNTS['units'], 'complete selected census')
    expected = {}
    for row in changes:
        need(type(row) is dict and row.get('field_kind') == 'en' and row.get('operation') == 'replace'
             and row.get('before_present') is True and row.get('after_present') is True,
             'only exact accepted existing-en replacements; unknown operation refused')
        key = (row.get('path'), row.get('pointer'))
        need(key[0] in UNIT_PATHS and type(key[1]) is str and
             re.fullmatch(r'/segments/(0|[1-9][0-9]*)/en', key[1]) and key not in expected,
             'unique exact accepted scoped en address')
        expected[key] = row
    actual, changed_files = set(), set()
    for path, old, new in zip(UNIT_PATHS, bases, literary):
        need(type(old['segments']) is list and type(new['segments']) is list and
             len(old['segments']) == len(new['segments']), 'complete unchanged segment array')
        restored = copy.deepcopy(new)
        for i, (left, right) in enumerate(zip(old['segments'], new['segments'])):
            need(type(left['en']) is str and type(right['en']) is str, 'exact English strings')
            if left['en'] != right['en']:
                key = (path, '/segments/%d/en' % i)
                need(key in expected, 'unaccepted en edit')
                row = expected[key]
                need(row['before_sha256'] == sha(left['en'].encode()) and
                     row['after_sha256'] == sha(right['en'].encode()) and
                     row['target'] == left['target_segment_id'] and
                     row['source_ids'] == left['source_paragraph_ids'], 'exact plan en/anchor correspondence')
                actual.add(key)
                changed_files.add(path)
                restored['segments'][i]['en'] = left['en']
        need(restored == old, 'unit changed outside accepted en: title/notes/presence/source/TID/order/status')
    need(actual == set(expected) and len(actual) == COUNTS['changed_en'] and
         len(changed_files) == COUNTS['changed_unit_files'] and set(patches) == changed_files,
         'all and only exact accepted changes/payload files/counts')



def census_existing_note(bases, literary, changes, patches):
    """One exact existing whole-note replacement plus ordinary EN changes.

    A real combined-reader plan must already authenticate P/C/A and typed source
    anchors. This adds no role/receipt/QA bypass and cannot add/delete notes.
    """
    need(VOLUME_ID in EXISTING_NOTE_REPLACEMENTS and COUNTS['changed_segment_notes'] == 1,
         'explicit one-note whole contract')
    permitted = EXISTING_NOTE_REPLACEMENTS[VOLUME_ID]
    need(len(bases) == len(literary) == COUNTS['units'], 'complete selected census')
    expected = {}
    for row in changes:
        need(type(row) is dict and row.get('field_kind') in ('en', 'notes')
             and row.get('operation') == 'replace' and row.get('before_present') is True
             and row.get('after_present') is True, 'existing EN/note replacements only')
        key = (row.get('path'), row.get('pointer'))
        need(key[0] in UNIT_PATHS and type(key[1]) is str and key not in expected,
             'unique exact scoped replacement address')
        if row['field_kind'] == 'notes':
            need(key == permitted[:2] and row.get('target') == permitted[2]
                 and row.get('source_ids') == [permitted[3]], 'only exact admitted complete note carrier')
        else:
            need(re.fullmatch(r'/segments/(0|[1-9][0-9]*)/en', key[1]), 'exact accepted EN pointer')
        expected[key] = row
    actual, changed_files = set(), set()
    en_count = note_count = 0
    for path, old, new in zip(UNIT_PATHS, bases, literary):
        need(type(old['segments']) is list and type(new['segments']) is list and
             len(old['segments']) == len(new['segments']), 'complete unchanged segment array')
        restored = copy.deepcopy(new)
        for i, (left, right) in enumerate(zip(old['segments'], new['segments'])):
            need(type(left['en']) is str and type(right['en']) is str, 'exact English strings')
            for field in ('en', 'notes'):
                if field == 'notes':
                    need(('notes' in left) == ('notes' in right), 'no note add/delete/missing-key mutation')
                    if 'notes' not in left:
                        continue
                if left[field] == right[field]:
                    continue
                need(type(left[field]) is str and type(right[field]) is str, 'complete existing string replacement')
                key = (path, '/segments/%d/%s' % (i, field))
                need(key in expected and expected[key]['field_kind'] == field, 'unaccepted field replacement')
                row = expected[key]
                need(row['before_sha256'] == sha(left[field].encode())
                     and row['after_sha256'] == sha(right[field].encode())
                     and row['target'] == left['target_segment_id']
                     and row['source_ids'] == left['source_paragraph_ids'], 'exact complete replacement bytes and anchors')
                if field == 'notes':
                    need(key == permitted[:2] and left['target_segment_id'] == permitted[2]
                         and left['source_paragraph_ids'] == [permitted[3]], 'exact note source/target carrier')
                    note_count += 1
                else:
                    en_count += 1
                actual.add(key); changed_files.add(path)
                restored['segments'][i][field] = left[field]
        need(restored == old, 'unit changed outside accepted EN and complete note: title/presence/source/TID/order/status')
    need(actual == set(expected) and en_count == COUNTS['changed_en']
         and note_count == COUNTS['changed_segment_notes']
         and len(changed_files) == COUNTS['changed_unit_files'] and set(patches) == changed_files,
         'all and only declared EN/note changes, complete payload files and separate counts')


def unambiguous(change, names, required=True):
    values = [change[name] for name in names if name in change]
    need((values or not required) and all(value == values[0] for value in values),
         'missing/conflicting retained change aliases')
    return values[0] if values else None


def retained_address(change, documents):
    path = unambiguous(change, ('path', 'target_path'))
    need(path in UNIT_PATHS, 'retained delta outside whole-volume scope')
    document = documents[UNIT_PATHS.index(path)]
    pointer = unambiguous(change, ('pointer', 'json_pointer', 'target_json_pointer'), required=False)
    if 'field' in change:
        field = change['field']
        need(type(field) is str and (field == 'en' or field == pointer or
             (pointer is None and re.fullmatch(r'/segments/(0|[1-9][0-9]*)/en', field))),
             'unknown/conflicting retained field marker')
        if field != 'en' and pointer is None:
            pointer = field
    tid = change.get('target_segment_id')
    if 'target' in change:
        target = change['target']
        if type(target) is dict:
            # The observed original V03 descriptor is provenance only. Never
            # read its historical revision or demand its pre-install base now.
            need(set(target) == {'reader', 'revision', 'path', 'bytes', 'sha256'}
                 and target['reader'] == 'git-show' and target['path'] == path
                 and type(target['revision']) is str and re.fullmatch('[0-9a-f]{40}', target['revision'])
                 and type(target['bytes']) is int and target['bytes'] > 0
                 and type(target['sha256']) is str and re.fullmatch('[0-9a-fA-F]{64}', target['sha256']),
                 'unsupported retained historical target descriptor')
        else:
            need(type(target) is str and (tid is None or tid == target), 'conflicting retained target aliases')
            tid = target
    ids = unambiguous(change, ('source_paragraph_ids', 'sourceIDs', 'source_ids'), required=False)
    if 'paragraph_id' in change:
        need(ids is None or ids == [change['paragraph_id']], 'retained paragraph alias conflict')
        ids = [change['paragraph_id']]
    if pointer is not None:
        match = re.fullmatch(r'/segments/(0|[1-9][0-9]*)/en', pointer)
        need(match and int(match[1]) < len(document['segments']), 'unsupported retained en pointer')
        index = int(match[1])
    else:
        need(tid is not None and ids is not None, 'retained change needs explicit exact address')
        indices = [i for i, s in enumerate(document['segments'])
                   if s['target_segment_id'] == tid and s['source_paragraph_ids'] == ids]
        need(len(indices) == 1, 'unique retained TID/source address')
        index = indices[0]
        pointer = '/segments/%d/en' % index
    segment = document['segments'][index]
    # Some actual original V03 entries bind only a pointer and paragraph_id.
    # Derive the stable TID only from that exact current source-bound segment.
    if tid is None:
        need(pointer is not None and ids is not None, 'retained source-bound TID derivation')
        tid = segment['target_segment_id']
    need(ids is not None and segment['target_segment_id'] == tid and
         segment['source_paragraph_ids'] == ids and type(change.get('after')) is str,
         'exact retained TID/source/after binding')
    return path, pointer, index


def nested_retained_selection(row):
    """Read the actual frozen V05 A row, without rewriting its manifest."""
    keys = {'delta_file', 'selected_en_change_selectors', 'selected_en_change_count',
            'original_after_matches_installed_count', 'retained_original_after_selectors',
            'retained_original_after_count', 'superseded_original_afters', 'joint_retained_en_notes'}
    need(type(row) is dict and set(row) == keys, 'exact frozen nested retained row fields')
    identity = row['delta_file']
    need(type(identity) is dict and set(identity) == {'path', 'bytes', 'sha256'}
         and type(identity['path']) is str and type(identity['sha256']) is str
         and re.fullmatch('[0-9a-f]{64}', identity['sha256']), 'exact nested delta identity')
    strict_count(identity['bytes'], 'nested delta bytes', positive=True)
    selectors = row['selected_en_change_selectors']
    retained = row['retained_original_after_selectors']
    for values in (selectors, retained):
        need(type(values) is list and all(type(p) is str and
             re.fullmatch(r'/changes/(0|[1-9][0-9]*)', p) for p in values)
             and len(values) == len(set(values)), 'unique canonical nested change selectors')
    for name, actual in (('selected_en_change_count', len(selectors)),
                         ('original_after_matches_installed_count', len(selectors)),
                         ('retained_original_after_count', len(retained))):
        strict_count(row[name], name)
        need(row[name] == actual, 'nested retained selector/count disagreement: ' + name)
    superseded = row['superseded_original_afters']
    need(type(superseded) is list, 'explicit nested supersession list')
    replacements = {}
    for old in superseded:
        need(type(old) is dict and set(old) == {'prior_delta_path', 'prior_change_selector',
             'prior_after_selector', 'target_path', 'target_segment_id', 'target_pointer',
             'prior_after_utf8_sha256', 'new_delta_path', 'new_change_selector',
             'new_after_selector', 'new_after_utf8_sha256', 'adjudication_section', 'disposition'},
             'exact nested supersession fields')
        pointer = old['prior_change_selector']
        need(type(pointer) is str and pointer in selectors and pointer not in replacements
             and old['prior_delta_path'] == identity['path']
             and old['prior_after_selector'] == pointer + '/after', 'exact prior supersession selector')
        need(type(old['new_change_selector']) is str and
             re.fullmatch(r'/changes/(0|[1-9][0-9]*)', old['new_change_selector'])
             and old['new_after_selector'] == old['new_change_selector'] + '/after',
             'canonical successor selectors')
        need(all(type(old[k]) is str and re.fullmatch('[0-9a-f]{64}', old[k])
             for k in ('prior_after_utf8_sha256', 'new_after_utf8_sha256'))
             and type(old['disposition']) is str and old['disposition'].strip(),
             'explicit nested successor hashes/disposition')
        replacements[pointer] = old
    need(not (set(retained) & set(replacements)) and
         set(selectors) == set(retained) | set(replacements), 'complete disjoint retained/successor partition')
    joint = row['joint_retained_en_notes']
    need(type(joint) is list and (selectors or joint), 'nonempty nested preservation evidence')
    return identity, [int(p.rsplit('/', 1)[1]) for p in selectors], set(retained), replacements, joint


def verify_joint_retention(delta, declarations, bases, literary, selected, joint_seen):
    """The original complete en plus note remains one object, outside the en census."""
    selectors = set()
    for row in declarations:
        need(type(row) is dict and set(row) == {'selector', 'en_selector', 'notes_selector',
             'target_path', 'target_segment_id', 'target_en_pointer', 'target_notes_pointer',
             'complete_note_bytes', 'complete_note_sha256', 'disposition'}, 'exact joint-retention fields')
        pointer = row['selector']
        need(type(pointer) is str and re.fullmatch(r'/changes/(0|[1-9][0-9]*)', pointer)
             and pointer not in selectors and int(pointer.rsplit('/', 1)[1]) not in selected
             and row['en_selector'] == pointer + '/en/after'
             and row['notes_selector'] == pointer + '/notes/after', 'unique canonical joint selectors')
        selectors.add(pointer)
        old = json_pointer(delta, pointer)
        need(type(old) is dict and type(old.get('en')) is dict and type(old.get('notes')) is dict,
             'exact original joint en/note object')
        en, notes = old['en'], old['notes']
        need(en.get('operation') == 'retain' and en.get('before_present') is True
             and en.get('after_present') is True and type(en.get('after')) is str
             and en.get('before') == en['after'] and notes.get('operation') == 'add'
             and notes.get('before_present') is False and notes.get('before') is None
             and notes.get('after_present') is True and type(notes.get('after')) is str,
             'original joint retain-en/add-note semantics')
        path = unambiguous(old, ('path', 'target_path'))
        pointer_en = row['target_en_pointer']
        match = re.fullmatch(r'/segments/(0|[1-9][0-9]*)/en', pointer_en or '')
        need(path in UNIT_PATHS and path == row['target_path'] and match
             and en.get('pointer') == pointer_en and notes.get('pointer') == row['target_notes_pointer']
             and row['target_notes_pointer'] == pointer_en[:-2] + 'notes', 'exact joint target pointers')
        index = int(match[1])
        base, candidate = bases[UNIT_PATHS.index(path)], literary[UNIT_PATHS.index(path)]
        need(index < len(base['segments']) and index < len(candidate['segments']), 'joint segment bounds')
        left, right = base['segments'][index], candidate['segments'][index]
        ids = unambiguous(old, ('source_paragraph_ids', 'sourceIDs', 'source_ids'))
        need(left['target_segment_id'] == right['target_segment_id'] == row['target_segment_id']
             == old.get('target_segment_id') and left['source_paragraph_ids'] == right['source_paragraph_ids']
             == ids, 'exact joint TID/source binding')
        address = (path, pointer_en)
        need(address not in joint_seen, 'duplicate joint retained address')
        joint_seen.add(address)
        strict_count(row['complete_note_bytes'], 'complete joint note bytes', positive=True)
        need(type(row['complete_note_sha256']) is str and
             re.fullmatch('[0-9a-f]{64}', row['complete_note_sha256'])
             and len(notes['after'].encode()) == row['complete_note_bytes']
             and sha(notes['after'].encode()) == row['complete_note_sha256']
             and type(row['disposition']) is str and row['disposition'].strip(), 'complete original joint note identity')
        need(left['en'] == right['en'] == en['after'] and 'notes' in left and 'notes' in right
             and left['notes'] == right['notes'] == notes['after'], 'complete joint en/note retention lost')


def verify_nested_successor(snapshot, evidence, identity, index, old, address, candidate, new,
                            disposition, aroot, bases):
    """Bind the frozen A selector to the same accepted P change and full A section."""
    need(evidence['target_path'] == address[0] and evidence['target_pointer'] == address[1]
         and evidence['target_segment_id'] == candidate['target_segment_id']
         and evidence['prior_after_utf8_sha256'] == sha(old['after'].encode())
         and evidence['new_after_utf8_sha256'] == sha(candidate['en'].encode())
         and new.get('delta_path') == evidence['new_delta_path']
         and new.get('delta_pointer') == evidence['new_change_selector'], 'exact nested successor identity/binding')
    components = aroot['candidate']['components']
    selected = [x for x in components if x['change_file']['path'] == evidence['new_delta_path']]
    need(len(selected) == 1 and evidence['new_change_selector'] in selected[0]['accepted_change_pointers'],
         'nested successor must select the exact A-accepted producer change')
    snapshot.verify(selected[0]['change_file'])
    current = json_pointer(snapshot.doc(evidence['new_delta_path']), evidence['new_change_selector'])
    need(type(current) is dict and current.get('before') == old['after']
         and current.get('after') == candidate['en']
         and current.get('before_utf8_sha256') == evidence['prior_after_utf8_sha256']
         and current.get('after_utf8_sha256') == evidence['new_after_utf8_sha256'] and
         retained_address(current, bases)[:2] == address,
         'complete nested successor original before/after/address')
    match = re.fullmatch(r'SU-0*([0-9]+)-P0*([0-9]+)', candidate['source_paragraph_ids'][0])
    need(match and len(candidate['source_paragraph_ids']) == 1, 'exact successor source paragraph')
    anchor = 's%dp%d' % (int(match[1]), int(match[2]))
    carrier, excerpt = disposition['a_output_path'], disposition['excerpt']
    text = snapshot.read(carrier).decode('utf-8')
    marker = '<a id="' + anchor + '"></a>'
    need(text.count(marker) == 1, 'one exact final A successor anchor')
    start = text.index(marker)
    ends = [text.find(token, start + len(marker)) for token in ('<a id="', '\n## ')]
    end = min([position for position in ends if position >= 0] + [len(text)])
    need(excerpt == text[start:end].strip(), 'exact complete final A successor section excerpt')
    need(evidence['adjudication_section'] == Path(carrier).name + '#' + anchor
         and '<a id="' + anchor + '"></a>' in excerpt
         and identity['path'] + '#/changes/%d/after' % index in excerpt
         and evidence['new_delta_path'] + '#' + evidence['new_after_selector'] in excerpt
         and address[0] + '#' + address[1] in excerpt
         and old['after'] in excerpt and candidate['en'] in excerpt,
         'parent contract must select the exact full final A successor section')


# Exact technical selector, explicitly not a field added to frozen A input.
V11_FINAL338_RETENTION_SELECTOR = {'role_input_index': 2, 'pointer': '/__technical_v11_final338_retention__'}
V11_FINAL338_RETENTION = {'path': 'data/editorial/m6/technical-20261106/v11-retained-selection-20261113/SELECTION.json', 'bytes': 253316, 'sha256': '80530093596d132db5868d76de873fd3e324b20ce12a1de42f057f98467a6958'}
V11_FINAL338_ROLE_PINS = {'data/editorial/m6/v11/volume-producer-final-338-20261113/output-locks.json': {'path': 'data/editorial/m6/v11/volume-producer-final-338-20261113/output-locks.json', 'bytes': 6312, 'sha256': 'd03b83f22f2b2c3a37a939253f672abe5b104978ac9e4c1c710dfbd6dfa0e93d'}, 'data/editorial/m6/v11/volume-counter-final-338-20261113/output-locks.json': {'path': 'data/editorial/m6/v11/volume-counter-final-338-20261113/output-locks.json', 'bytes': 5750, 'sha256': '38a1780b603bf19b676844e754d976d561cd653d0db2ce2ed7d7af464a47b9ab'}, 'data/editorial/m6/v11/volume-adjudication-restart-20261113/output-locks.json': {'path': 'data/editorial/m6/v11/volume-adjudication-restart-20261113/output-locks.json', 'bytes': 9175, 'sha256': 'e3879c226ac89e54a59ace97c292db88c7587b80848e71923c3dcb9370e96a41'}, 'data/editorial/m6/v11/volume-producer-final-338-20261113/producer-reading.md': {'path': 'data/editorial/m6/v11/volume-producer-final-338-20261113/producer-reading.md', 'bytes': 4311, 'sha256': '9c43b4a4892872441b595d2fcfe623ba9a1fedb185cf599084d583430ca81192'}, 'data/editorial/m6/v11/volume-producer-final-338-20261113/reading-scope.md': {'path': 'data/editorial/m6/v11/volume-producer-final-338-20261113/reading-scope.md', 'bytes': 1740, 'sha256': 'd1b91054fe9dbc382b7ad6a361fb9cedad11ab23b274ae821b29adba884ca6de'}, 'data/editorial/m6/v11/volume-producer-final-338-20261113/input-locks.json': {'path': 'data/editorial/m6/v11/volume-producer-final-338-20261113/input-locks.json', 'bytes': 28553, 'sha256': '99bff003f76806cb870e425d270ddecd39f9d7cb17e4ac8d3d26b8c22878499d'}, 'data/editorial/m6/v11/volume-producer-final-338-20261113/changes.json': {'path': 'data/editorial/m6/v11/volume-producer-final-338-20261113/changes.json', 'bytes': 757649, 'sha256': '72fb5688f0cecdcd60eded2ef6c5d8705fbdc217c12359cd97b488a3bdb39559'}, 'data/editorial/m6/v11/volume-counter-final-338-20261113/counter-review.md': {'path': 'data/editorial/m6/v11/volume-counter-final-338-20261113/counter-review.md', 'bytes': 5955, 'sha256': '5a050e3cf111347d9557407115e800ef8eb53d969359ece636baa01f1aad9c30'}, 'data/editorial/m6/v11/volume-counter-final-338-20261113/reading-scope.json': {'path': 'data/editorial/m6/v11/volume-counter-final-338-20261113/reading-scope.json', 'bytes': 5594, 'sha256': '756215f332a7e024445fe35429bfac0dd7022fd640da6fb32c27966250c3a4f5'}, 'data/editorial/m6/v11/volume-counter-final-338-20261113/input-locks.json': {'path': 'data/editorial/m6/v11/volume-counter-final-338-20261113/input-locks.json', 'bytes': 21782, 'sha256': 'a3304ca1491cd03d314ef9d515eb19df15742d5829eb652b2a0358dbc439743f'}, 'data/editorial/m6/v11/volume-adjudication-restart-20261113/adjudication.md': {'path': 'data/editorial/m6/v11/volume-adjudication-restart-20261113/adjudication.md', 'bytes': 11604, 'sha256': '84642a9bf8d722604da29897856d1644068840dbc883276c90ddc73df072af07'}, 'data/editorial/m6/v11/volume-adjudication-restart-20261113/reading-scope.json': {'path': 'data/editorial/m6/v11/volume-adjudication-restart-20261113/reading-scope.json', 'bytes': 2113, 'sha256': '362d77052a84d75fbd21f16ec8c20fed4d1e8b9d7d6f37d52bf6ea4add620ec5'}, 'data/editorial/m6/v11/volume-adjudication-restart-20261113/input-locks.json': {'path': 'data/editorial/m6/v11/volume-adjudication-restart-20261113/input-locks.json', 'bytes': 5202, 'sha256': '9a1c2c925cb6288fab5518272ea4a0b81e0fcd2315a15b7a64f428be94c4924b'}, 'data/editorial/m6/v11/volume-producer-restart-20261113/input-locks.json': {'path': 'data/editorial/m6/v11/volume-producer-restart-20261113/input-locks.json', 'bytes': 227282, 'sha256': 'fa795d7a8e58f9082934b3f1424aaeedf38083b0a924a0b3535bb5c940aab746'}}
V11_FINAL338_A_PATH = 'data/editorial/m6/v11/volume-adjudication-restart-20261113/output-locks.json'


def v11_final338_exact(snapshot, root):
    if ROLE_PATHS[2] != V11_FINAL338_A_PATH:
        return False
    for row in V11_FINAL338_ROLE_PINS.values():
        snapshot.verify(row)
    need(root == snapshot.doc(V11_FINAL338_A_PATH), 'exact V11 final A required')
    need(root['accepted_change_indices'] == list(range(338)) and
         root['mandatory_changes'] == [], 'actual complete V11 decision')
    return True


def v11_final338_retained_rows(snapshot, bases, literary, aroot):
    need(v11_final338_exact(snapshot, aroot) and
         CONTRACT['retained_selection'] == V11_FINAL338_RETENTION_SELECTOR,
         'exact V11 technical retention selector required')
    snapshot.verify(V11_FINAL338_RETENTION)
    selection = snapshot.doc(V11_FINAL338_RETENTION['path'])
    need(selection['counts'] == {'total_old_fields':254,'old_en':253,'old_notes':1,
         'overlaps':17,'overlap_en':17,'retained_en':236} and
         COUNTS['retained_installed_afters'] == 253,
         'V11 exact old EN and separately retained note census')
    # The table is mechanical evidence of which installed old after each accepted
    # current before denotes. It adds no approval and does not change any root.
    expected = {(x['delta_path'],x['change_index']) for x in selection['overlap']}
    actual = {(x['delta_path'],x['change_index']) for x in CONTRACT['superseded_afters']}
    need(len(expected) == 17 and actual == expected, 'exact V11 installed supersession set')
    for item in selection['overlap']:
        need(item['new_index'] in aroot['accepted_change_indices'], 'V11 supersession must be actually accepted')
    # Old rolling note SU1632P26 remains complete and separate from the one
    # approved M5 note replacement SU1768P8. No title or unit-note exception.
    need(len(selection['notes']) == 1, 'V11 exact rolling note')
    note = selection['notes'][0]
    need(note['path'] == 'translation/en/units/SU-001632.json' and
         note['pointer'] == '/segments/25/notes', 'V11 fixed retained note address')
    n = UNIT_PATHS.index(note['path'])
    need(json_pointer(bases[n],note['pointer']) == note['after'] and
         json_pointer(literary[n],note['pointer']) == note['after'], 'V11 complete rolling note lost')
    return selection['selected_installed_en']


def verify_retained_afters(snapshot, repo, bases, literary, changes, aroot):
    if ROLE_PATHS == V09_ROLE_PATHS:
        return v09_retained(snapshot, repo, bases, literary, changes, aroot)
    selection = CONTRACT['retained_selection']
    if ROLE_PATHS[2] == V11_FINAL338_A_PATH:
        rows = v11_final338_retained_rows(snapshot, bases, literary, aroot)
    else:
        manifest = snapshot.doc(ROLE_INPUT_PATHS[selection['role_input_index']])
        rows = json_pointer(manifest, selection['pointer'])
    need(type(rows) is list and (rows or COUNTS['retained_installed_afters'] == 0),
         'explicit selected installed-after evidence list required')
    paths = [V11_FINAL338_RETENTION['path']] if ROLE_PATHS[2] == V11_FINAL338_A_PATH else []
    seen, used_supersessions, joint_seen = set(), set(), set()
    nested_totals = [0, 0, 0]
    forms = set()
    supersessions = {(x['delta_path'], x['change_index']): x for x in CONTRACT['superseded_afters']}
    accepted = {(x['path'], x['pointer']): x for x in changes}
    aoutputs = {x['path']: x for x in aroot['outputs']}
    for row in rows:
        nested = (VOLUME_ID == 'V05' and selection == {'role_input_index': 2,
                  'pointer': '/installed_delta_preservation_checks'})
        forms.add(nested)
        if nested:
            identity, indices, retained, replacements, joint = nested_retained_selection(row)
            for i, value in enumerate((len(indices), len(retained), len(replacements))):
                nested_totals[i] += value
        else:
            identity = row
        need(type(identity) is dict and {'path', 'bytes', 'sha256'} <= identity.keys(), 'retained exact delta row')
        snapshot.verify(identity)
        if 'git_blob' in identity:
            need(snapshot.ref(identity['path']) == identity['git_blob'], 'retained delta Git identity')
        need(identity['path'] not in paths, 'duplicate retained delta selection')
        paths.append(identity['path'])
        delta = snapshot.doc(identity['path'])
        if nested:
            selected = json_pointer(delta, '/changes')
            verify_joint_retention(delta, joint, bases, literary, indices, joint_seen)
        elif 'selected_array_indices' in row or 'array_locator' in row:
            need('selected_array_indices' in row and row.get('array_locator') in ('root', '/changes'),
                 'unknown retained array selection format')
            selected = delta if row['array_locator'] == 'root' else json_pointer(delta, '/changes')
            indices = row['selected_array_indices']
            need(type(indices) is list and all(type(i) is int and i >= 0 for i in indices)
                 and len(indices) == len(set(indices)), 'strict selected retained array indices')
        elif 'verified_installed_after_count' in row:
            selected = delta if type(delta) is list else delta.get('changes')
            strict_count(row['verified_installed_after_count'], 'verified_installed_after_count')
            need(type(selected) is list and len(selected) == row['verified_installed_after_count'],
                 'retained complete declared delta count')
            indices = list(range(len(selected)))
        else:
            raise RuntimeError('unsupported retained installed-after selection schema')
        need(type(selected) is list, 'explicit retained change array')
        for index in indices:
            need(index < len(selected), 'retained array selection bounds')
            old = selected[index]
            need(type(old) is dict, 'retained exact change record')
            path, pointer, segment_index = retained_address(old, bases)
            address = (path, pointer)
            need(address not in seen, 'duplicate retained installed-after address')
            seen.add(address)
            baseline = bases[UNIT_PATHS.index(path)]['segments'][segment_index]
            candidate = literary[UNIT_PATHS.index(path)]['segments'][segment_index]
            need(baseline['en'] == old['after'], 'retained installed after lost from current baseline')
            if nested:
                need((candidate['en'] == old['after']) == ('/changes/%d' % index in retained),
                     'actual retained/superseded after contradicts frozen partition')
            if candidate['en'] != old['after']:
                key = (identity['path'], index)
                need(key in supersessions and address in accepted,
                     'changed old installed after needs exact final A supersession disposition')
                new = accepted[address]
                need(new['before_sha256'] == sha(old['after'].encode()) and
                     new['after_sha256'] == sha(candidate['en'].encode()), 'exact approved successor bytes')
                disposition = supersessions[key]
                carrier = disposition['a_output_path']
                need(carrier in aoutputs and not carrier.endswith('/input-locks.json'),
                     'supersession disposition must select actual final A own readable output')
                snapshot.verify(aoutputs[carrier])
                if nested:
                    verify_nested_successor(snapshot, replacements['/changes/%d' % index], identity,
                                            index, old, address, candidate, new, disposition, aroot, bases)
                need(disposition['excerpt'] in snapshot.read(carrier).decode('utf-8'),
                     'exact explicit final A supersession excerpt missing')
                paths.append(carrier) if carrier not in paths else None
                used_supersessions.add(key)
    if True in forms:
        declared = aroot.get('installed_delta_preservation')
        need(forms == {True} and type(declared) is dict, 'one explicit frozen V05 retention dialect')
        names = ('original_selected_changed_en', 'verbatim_original_afters_retained',
                 'explicit_complete_successors_accepted')
        for name, actual in zip(names, nested_totals):
            strict_count(declared.get(name), 'A installed_delta_preservation/' + name)
            need(declared[name] == actual, 'frozen A preservation census disagreement: ' + name)
        need(declared.get('exact_manifest') == ROLE_INPUT_PATHS[selection['role_input_index']]
             + '#' + selection['pointer'] and declared.get('joint_408_en_and_730byte_note_retained') is True
             and joint_seen == {('translation/en/units/SU-000408.json', '/segments/53/en')},
             'exact frozen A retained manifest and required joint 408 object')
    need(not (seen & joint_seen), 'joint retention must not count again as changed en')
    need(len(seen) == COUNTS['retained_installed_afters'] and used_supersessions == set(supersessions),
         'exact installed-after census / no unused supersession exceptions')
    return paths


def load_modules(repo):
    require_fresh_external_pycache(repo)
    # Authenticate the complete actual scripts Python source against the
    # externally pinned code identity BEFORE executing project imports.
    bootstrap_code(repo, CONTRACT['head'], CONTRACT['pipeline_code'])
    sys.path[:0] = [str(repo), str(repo / 'scripts' / 'optimized_translation')]
    import mainline_bridge as b
    import combined_adjudication as combined
    import scoped_source
    from entry import verify_pipeline
    for module in (b, combined, scoped_source, sys.modules['entry']):
        need(Path(module.__file__).resolve().parent == repo / 'scripts/optimized_translation',
             'project module imported from wrong path')
    return b, combined, scoped_source, verify_pipeline


def load_pipeline(repo):
    # Import the actual QA/writer only after existing source identity checks.
    from scripts import novel_pipeline as p
    from scripts import pipeline_governance as governance
    need(Path(p.ROOT).resolve() == repo and Path(governance.ROOT).resolve() == repo,
         'pipeline/governance imported from wrong checkout')
    return p, governance


def status_check(snapshot, installed=False):
    # Other producers may retain unfrozen domain originals. They are not reception
    # payloads, and listing/reading them is not a new cleanliness requirement.
    records = snapshot.git('status', '--porcelain=v1', '-z', '--untracked-files=no')
    rows = [x for x in records.split(b'\0') if x]
    if not installed:
        need(not rows, 'tracked/index state must match the supplied stable HEAD before preparation/apply')
        return
    names = []
    for row in rows:
        need(row[:3] == b' M ', 'unexpected tracked/index/rename change after installation')
        names.append(row[3:].decode())
    need(set(names) == ALLOW and len(names) == len(ALLOW),
         'installed changed-path set must be exactly the scoped reception payloads')


def subject(p, scope, documents):
    return p.translation_work_package_subject_sha256(
        milestone_id='M6', scope=scope, documents=documents)


def unit_invariants(documents, *, note_baseline=None):
    need([d['source_unit_id'] for d in documents] == UNIT_IDS, 'ordered exact target IDs')
    segments = [s for d in documents for s in d['segments']]
    need(len(segments) == COUNTS['paragraphs'], 'exact whole-volume segment count')
    need(sum('notes' in s for s in segments) == COUNTS['present_segment_notes'],
         'segment note presence census changed')
    if note_baseline is None:
        need(all('notes' in d for d in documents), 'complete unit notes must remain present')
        return
    # Only the observed whole V13 may retain missing unit notes. Callers supply
    # the authenticated pre-install snapshot, never the staged/final documents.
    need(CONTRACT.get('format') == CONTRACT_FORMAT and SCOPE_ID == 'TR-V13'
         and VOLUME_ID == 'V13'
         and UNIT_IDS == ['SU-%06d' % n for n in range(1992, 2080)],
         'baseline note comparison is only for exact whole V13')
    need(type(note_baseline) is list and len(note_baseline) == len(UNIT_IDS)
         and all(type(d) is dict and d.get('source_unit_id') == unit
                 for unit, d in zip(UNIT_IDS, note_baseline)),
         'ordered complete V13 unit-note baseline required')
    for old, new in zip(note_baseline, documents):
        need(('notes' in new) == ('notes' in old)
             and ('notes' not in old or
                  (type(old['notes']) is str and type(new['notes']) is str
                   and new['notes'] == old['notes'])),
             'complete V13 unit note value/presence must match exact baseline')


def control_invariants(before, after, final_stage):
    need(type(before) is dict and type(after) is dict and set(before) == set(after),
         'work-package control shape changed')
    need(len(before['packages']) == len(after['packages']) == 14, '14 controlled packages required')
    need([x['scope_id'] for x in before['packages']] ==
         [x['scope_id'] for x in after['packages']], 'package order/membership changed')
    need(sum(x['scope_id'] == SCOPE_ID for x in before['packages']) == 1, 'unique selected volume package')
    reconstructed = copy.deepcopy(after)
    for old, new, restored in zip(before['packages'], after['packages'], reconstructed['packages']):
        if old['scope_id'] == SCOPE_ID:
            need(new['m6'] == final_stage and set(new['m6']) == STAGE_KEYS,
                 'selected final M6 fields mismatch')
            restored['m6'] = copy.deepcopy(old['m6'])
        else:
            need(new == old, 'another package changed: ' + old['scope_id'])
    need(reconstructed == before, 'selected M5/kind/notes or top-level control changed')


def selected_chain(p, governance, repo, registry_path, new_ids, stage):
    receipts = governance.validate_selected_task_receipts(
        new_ids, registry_path, workspace_root=repo, include_review_ancestors=False)
    need(receipts.get('valid'), 'selected receipt validation failed: ' +
         '; '.join(receipts.get('errors', [])[:8]))
    need(set(receipts['validated_output_receipt_ids']) == set(new_ids),
         'selected output validation did not cover exactly the three new IDs')
    artifact = p.validate_codex_artifact_receipts(
        stage, receipts, stage='M6', scope_id=SCOPE_ID, producer_required=True,
        review_required=True, acceptance_required=True, validate_references=True,
        subject_sha256=FINAL_SUBJECT)
    need(artifact.get('valid') and artifact.get('receipt_chain_accepted'),
         'selected artifact receipt chain / exact subject binding rejected: ' +
         '; '.join(artifact.get('errors', [])[:8]))
    return receipts, artifact


def guard(snapshot, repo, rel, *, blob_only=False):
    path = live(repo, rel)
    expected_blob = snapshot.ref(rel)
    if blob_only:
        actual = snapshot.git('hash-object', '--no-filters', '--', rel).strip().decode()
        need(actual == expected_blob, 'protected working-byte/Git-blob mismatch: ' + rel)
        return {'kind': 'blob', 'git_blob': expected_blob, 'bytes': path.stat().st_size}
    raw = path.read_bytes()
    need(raw == snapshot.read(rel), 'working bytes differ from supplied HEAD: ' + rel)
    return {'kind': 'sha256', 'git_blob': expected_blob, 'bytes': len(raw), 'sha256': sha(raw)}


def check_guards(snapshot, repo, guards, *, installed=False):
    for rel, expected in guards.items():
        path = live(repo, rel)
        if expected['kind'] == 'absent':
            need(not path.exists(), 'protected absent control appeared: ' + rel)
        elif expected['kind'] == 'admitted':
            need(snapshot.ref(rel) == expected['git_blob'] and
                 stat_identity(path) == expected['stat'], 'admitted source/guard drift: ' + rel)
        elif installed and rel in ALLOW:
            continue  # Intended prestate changes are checked against exact payload bytes instead.
        else:
            need(guard(snapshot, repo, rel, blob_only=expected['kind'] == 'blob') == expected,
                 'preflight/protected-file drift: ' + rel)


def producer_freeze_fields(root, governance, expected_producer_task_id):
    """Read observed P fields from strict Snapshot.doc/js, never accept prose."""
    if v09_root_exact(root, 0):
        need(root['producer_task_id'] == expected_producer_task_id, 'V09 actual producer identity')
        return root['first_freeze_utc'], root['current_installed_subject_sha256'], root['candidate_subject_sha256']
    observed = governance._v12_p61_observed_subject(
        json.dumps(root, ensure_ascii=False, allow_nan=False), expected_producer_task_id)
    need(type(root) is dict and (root.get('role') == 'actual whole-volume literary producer'
         or observed is not None), 'exact actual whole-volume P role required')
    candidate = governance._parse_dossier_subject_sha256(
        json.dumps(root, ensure_ascii=False, allow_nan=False), suffix='.json',
        expected_producer_task_id=expected_producer_task_id)
    need(candidate is not None, 'unknown/conflicting/unfrozen whole-volume P representation')
    nested = 'frozen_at_utc' in root
    frozen = root['frozen_at_utc' if nested else 'first_frozen_at_utc']
    current = (root['candidate']['current_installed_subject_sha256'] if nested
               else root['current_installed_subject_sha256'])
    return frozen, current, candidate


# Candidate injection only. This file is not installed or independently callable.
V08_CONTRACT_FORMAT = 'm6-v08-two-component-reception-input/v1'
V08_BASE = '271F72B72CBAD3193050AB4DD0A49D9D4E93542AA09BDB463A4D86DF47744AEC'
V08_EIGHT = '1330BE906F174A712747C44FDD5F2848290FF9C1713EC11DDF34EE914741666B'
V08_PREFIX = 'data/editorial/m6/v08/'
V08_OLD_IDS = ['/root/resume_m6_and_backup/produce_v08_volume_takeover',
               '/root/resume_m6_and_backup/review_v08_whole_volume']
V08_NEW_IDS = ['/root/continue_m6_correction/produce_v08_name_repairs',
               '/root/continue_m6_correction/review_v08_name_repairs',
               '/root/continue_m6_correction/adjudicate_v08_whole_volume']
V08_PINNED_ORIGINALS = [
    ('volume-producer-reception-view-20261111/output-locks.json', 11646,
     '213ddd0f75c862929c49cda9c264f0ff3f30462e5d5a63903448a1e4db07e33e'),
    ('volume-counter-resumed-20261111/output-locks.json', 18201,
     '435d6e2b5b47b52353574ea4ccd5b5771d9adddb190e2dd3834b49b641608411'),
    ('volume-producer-followup-names-20261111/output-locks.json', 4329,
     '8da774aa62ca5ba774ce90b67c6947ffba6d2437eb27662ac2badb4ec288b77e'),
    ('volume-counter-followup-names-20261111/output-locks.json', 7183,
     'a8247f3791e19d65914431c118a61557947587d36dd5c39869597f6accf24000'),
]
V08_FOUR_PARAGRAPHS = ['SU-000942-P0029', 'SU-000942-P0031',
                       'SU-000942-P0032', 'SU-000951-P0036']


def v08_same_content(left, right):
    return (type(left) is dict and type(right) is dict and
            all(left.get(k) == right.get(k) for k in ('path', 'bytes')) and
            type(left.get('sha256')) is str and type(right.get('sha256')) is str and
            left['sha256'].lower() == right['sha256'].lower() and
            not ('git_blob' in left and 'git_blob' in right and
                 left['git_blob'] != right['git_blob']))


def is_v08_combined():
    return CONTRACT.get('format') in (V08_CONTRACT_FORMAT, V08_SUCCESSOR_FORMAT)


def configure_v08(contract):
    """Select only this observed 8+4 V08 case; ordinary/V07 routes stay intact."""
    global CONTRACT
    need(type(contract) is dict and contract.get('format') == V08_CONTRACT_FORMAT,
         'exact V08 combination contract format')
    ordinary = copy.deepcopy(contract)
    combination = ordinary.pop('v08_combination', None)
    ordinary['format'] = CONTRACT_FORMAT
    configure(ordinary)  # Retain all existing strict contract/role/count checks.
    need(SCOPE_ID == 'TR-V08' and VOLUME_ID == 'V08' and
         UNIT_IDS == ['SU-%06d' % n for n in range(875, 1123)] and
         COUNTS == {'units': 248, 'paragraphs': 13911, 'changed_en': 12,
                    'changed_unit_files': 7, 'present_segment_notes': 94,
                    'missing_segment_notes': 13817, 'retained_installed_afters': 254}
         and BASE_SUBJECT == V08_BASE and FINAL_SUBJECT not in (V08_BASE, V08_EIGHT)
         and ROLE_IDS == V08_NEW_IDS and contract['superseded_afters'] == [],
         'exact observed V08 scope/counts/subjects/real final roles required')
    need(type(combination) is dict and set(combination) ==
         {'inherited_roles', 'original_narrow_roles', 'inherited_candidate_subject_sha256'},
         'exact V08 original role selection')
    need(combination['inherited_candidate_subject_sha256'] == V08_EIGHT,
         'exact inherited eight-change subject')
    old, narrow = combination['inherited_roles'], combination['original_narrow_roles']
    need(type(old) is list and len(old) == 2 and type(narrow) is list and len(narrow) == 2,
         'two inherited and two original narrow roles')
    for role, identity, pinned in zip(old + narrow, V08_OLD_IDS + V08_NEW_IDS[:2],
                                       V08_PINNED_ORIGINALS):
        need(type(role) is dict and set(role) == {'task_id', 'output_lock', 'input_lock'}
             and role['task_id'] == identity, 'exact original role identity')
        for field in ('output_lock', 'input_lock'):
            check_row(role[field])
        expected = {'path': V08_PREFIX + pinned[0], 'bytes': pinned[1], 'sha256': pinned[2]}
        need(v08_same_content(role['output_lock'], expected), 'changed selected original V08 root')
    # Existing configure's same-directory rule is intentionally not imposed on
    # inherited roots: original P legitimately references its original manifest.
    CONTRACT = copy.deepcopy(contract)


def v08_read_scope(index):
    n = (26, 31)[index]
    return {'bilingual_scene_paragraphs': n,
            'separate_final_candidate_english_scene_paragraphs': n,
            'full_volume_personally_read': False}


def v08_role_views(snapshot, repo, governance, roots):
    """Check actual same-author metadata views, never manufacture attestations."""
    combination = CONTRACT['v08_combination']
    old = combination['inherited_roles']
    original = combination['original_narrow_roles']
    all_original = []
    protected = set()
    for role in old + original:
        for field in ('output_lock', 'input_lock'):
            verify_row(snapshot, repo, role[field])
            protected.add(role[field]['path'])
        root = snapshot.doc(role['output_lock']['path'])
        governance.verify_handoff_files(root, kind='outputs', workspace_root=repo)
        outputs = root.get('outputs', root.get('files'))
        need(type(outputs) is list and sum(same_frozen_input_member(x, role['input_lock'])
             for x in outputs) == 1, 'exact original role input correspondence')
        protected.update(x['path'] for x in outputs)
        all_original.append(root)
    need(all_original[0]['scope'] == all_original[1]['scope'] == CONTRACT['scope'] and
         all_original[0]['producer_task_id'] == V08_OLD_IDS[0] and
         all_original[1]['counter_reviewer_task_id'] == V08_OLD_IDS[1] and
         all_original[1]['producer_task_id'] == V08_OLD_IDS[0] and
         producer_freeze_fields(all_original[0], governance, V08_OLD_IDS[0])[1:] ==
         (V08_BASE, V08_EIGHT) and
         all_original[1]['candidate_subject_sha256'] == V08_EIGHT,
         'unchanged actual old-eight scope/responsibility/subject required')
    for i in (0, 1):
        root, own = roots[i], all_original[i + 2]
        need(root.get('role') == ('producer', 'counter-reviewer')[i] and
             root.get('task_id') == ROLE_IDS[i] and root.get('frozen') is True and
             root.get('scope') == CONTRACT['scope'] and
             root.get('actual_read_scope') == v08_read_scope(i) and
             root.get('current_installed_subject_sha256') == V08_BASE and
             root.get('inherited_candidate_subject_sha256') == V08_EIGHT and
             root.get('candidate_subject_sha256') == FINAL_SUBJECT and
             ((i == 1 and 'subject_sha256' not in root) or
              root.get('subject_sha256') == FINAL_SUBJECT),
             'actual bounded-author view/governed subject disagreement')
        need(own['scope']['source_unit_ids'] == ['SU-000942', 'SU-000951'] and
             own['scope']['changed_paragraph_ids'] == V08_FOUR_PARAGRAPHS and
             own['scope']['whole_volume_reading_claim' if i else 'full_volume_reading_claim'] is False,
             'original bounded reading/ownership changed')
        original_frozen = datetime.fromisoformat(own['first_frozen_at_utc'].replace('Z', '+00:00'))
        view_frozen = datetime.fromisoformat(root['first_frozen_at_utc'].replace('Z', '+00:00'))
        need(original_frozen.tzinfo is not None and view_frozen.tzinfo is not None and
             view_frozen >= original_frozen, 'same-author view cannot predate original freeze')
        if i == 1:
            producer_frozen = datetime.fromisoformat(roots[0]['first_frozen_at_utc'].replace('Z', '+00:00'))
            need(view_frozen >= producer_frozen, 'C view cannot predate selected P view')
            adjudicator_frozen = datetime.fromisoformat(
                roots[2]['first_frozen_at_utc'].replace('Z', '+00:00'))
            need(adjudicator_frozen.tzinfo is not None and
                 adjudicator_frozen.utcoffset() == timezone.utc.utcoffset(None) and
                 view_frozen.utcoffset() == timezone.utc.utcoffset(None) and
                 adjudicator_frozen >= view_frozen,
                 'final A and selected C require aware UTC freezes; A cannot predate C view')
        conf = root.get('inheritance_confirmation')
        own_key = ('owns_only_four_new_en_afters', 'reviews_only_four_new_en_afters')[i]
        keys = {'confirmed_by', 'own_original_output_lock', 'inherited_producer_output_lock',
                'inherited_counter_output_lock', 'unchanged_old_eight_responsibility_retained',
                own_key, 'whole_subject_identity_is_not_reading',
                'complete_new_view_and_selected_original_own_outputs_read_back'}
        need(type(conf) is dict and set(conf) == keys and conf['confirmed_by'] == ROLE_IDS[i]
             and v08_same_content(conf['own_original_output_lock'], original[i]['output_lock']) and
             v08_same_content(conf['inherited_producer_output_lock'], old[0]['output_lock']) and
             v08_same_content(conf['inherited_counter_output_lock'], old[1]['output_lock']) and
             all(conf[k] is True for k in keys - {'confirmed_by', 'own_original_output_lock',
                 'inherited_producer_output_lock', 'inherited_counter_output_lock'}),
             'same actual author must confirm bounded inheritance and own readback')
        old_outputs = {x['path']: x for x in own['outputs']
                       if not x['path'].endswith('/input-locks.json')}
        outputs = {x['path']: x for x in root['outputs']}
        need(len(old_outputs) == 2 and set(outputs) == set(old_outputs) | {ROLE_INPUT_PATHS[i]}
             and all(v08_same_content(outputs[k], v) for k, v in old_outputs.items()),
             'view must preserve both original literary children without a merged delta')
        inputs = snapshot.doc(ROLE_INPUT_PATHS[i])
        need(inputs.get('scope') == CONTRACT['scope'] and
             inputs.get('actual_read_scope') == v08_read_scope(i), 'view input scope correspondence')
        original_chain = inputs.get('original_role_chain')
        wanted = [original[i]['output_lock']] + own['outputs']
        need(type(original_chain) is list and len(original_chain) == len(wanted) and
             all(sum(v08_same_content(x, row) for x in original_chain) == 1 for row in wanted),
             'view must select exact original root and all original own children')
        inherited = inputs.get('inherited_whole_volume_pc')
        need(type(inherited) is list and len(inherited) == 2 and
             all(sum(v08_same_content(x, row['output_lock']) for x in inherited) == 1 for row in old),
             'view must retain exact old-eight actual P/C roots')
        if i == 1:
            need(v08_same_content(root.get('producer_output_lock', {}), CONTRACT['roles'][0]['output_lock']),
                 'C view must bind exact new P view root')
            wanted_p = [CONTRACT['roles'][0]['output_lock']] + roots[0]['outputs']
            selected_p = inputs.get('producer_files')
            need(type(selected_p) is list and len(selected_p) == len(wanted_p) and
                 all(sum(v08_same_content(x, row) for x in selected_p) == 1 for row in wanted_p),
                 'C view must explicitly read exact new P root and every output')
    return protected


def v08_producer_fields(root, governance):
    candidate = governance._parse_dossier_subject_sha256(
        json.dumps(root, ensure_ascii=False, allow_nan=False), suffix='.json',
        expected_producer_task_id=ROLE_IDS[0])
    need(candidate == FINAL_SUBJECT and root.get('role') == 'producer' and
         root.get('producer_task_id') == ROLE_IDS[0], 'exact final governed producer subject')
    return root['first_frozen_at_utc'], root['current_installed_subject_sha256'], candidate


def v08_combined_plan(plan):
    old = CONTRACT['v08_combination']['inherited_roles']
    expected = [(old[0], old[1], 8), (CONTRACT['roles'][0], CONTRACT['roles'][1], 4)]
    need(plan['scope_units'] == UNIT_PATHS and
         len(plan['role_ids']) == 5 and set(plan['role_ids']) == set(V08_OLD_IDS + ROLE_IDS) and
         plan['adjudicator'] == ROLE_IDS[2] and len(plan['components']) == 2,
         'exact two-component five-identity whole-volume final A required')
    for component, (producer, counter, count) in zip(plan['components'], expected):
        need(component['producer_task_id'] == producer['task_id'] and
             component['counter_reviewer_task_id'] == counter['task_id'] and
             v08_same_content(component['producer_output_lock'], producer['output_lock']) and
             v08_same_content(component['counter_output_lock'], counter['output_lock']) and
             component['accepted_change_pointers'] == ['/changes/%d' % n for n in range(count)] and
             'title_change_file' not in component and 'retained_scope' not in component,
             'exact old-eight then new-four components; no re-signing or projection')
        selected = [x for x in plan['changes'] if x['component_id'] == component['component_id']]
        need(len(selected) == count and all(x['producer_task_id'] == producer['task_id'] and
             x['counter_reviewer_task_id'] == counter['task_id'] and
             x['delta_path'] == component['change_file']['path'] for x in selected),
             'per-change actual component responsibility required')
    narrow = [x for x in plan['changes'] if x['component_id'] == plan['components'][1]['component_id']]
    need([x['source_ids'] for x in narrow] == [[p] for p in V08_FOUR_PARAGRAPHS],
         'exact four new non-overlapping name carriers')


# Strict observed V08 8+10 successor only. Injected before prepare; not installed.
V08_SUCCESSOR_FORMAT = 'm6-v08-two-component-successor-input/v1'
V08_SUCCESSOR_A_VIEW = V08_PREFIX + 'volume-adjudication-six-followup-reception-view-20261111/output-locks.json'
V08_SUCCESSOR_A_INPUT = {'path': V08_PREFIX + 'volume-adjudication-six-followup-final-20261111/input-locks.json',
    'bytes': 117488, 'sha256': '43ab771ca6a15401870b6d410e43ed72e491008ba1615f1de53e826d87e7a00b'}
V08_TWELVE = 'A49F8259127450553BAB2F9272433762C24860A14EA422E435B49C5D7129CE86'
V08_EIGHTEEN = '09AAB3C13FED3FA072774C95B56B784BEB4F726933001DA6780984E5E959387D'
V08_SUCCESSOR_PARAGRAPHS = V08_FOUR_PARAGRAPHS + [
    'SU-001004-P0005', 'SU-001010-P0027', 'SU-001044-P0024',
    'SU-001048-P0008', 'SU-001052-P0012', 'SU-001053-P0018']
V08_SUCCESSOR_HISTORY_PINS = V08_PINNED_ORIGINALS + [
    ('volume-producer-names-reception-view-20261111/output-locks.json', 12177,
     'd4d3b3fc1b32cfd45cf8df63819d657fbf9c7d1cf9198806ba7605a7cea649f1'),
    ('volume-counter-names-reception-view-20261111/output-locks.json', 13493,
     '0fb68a3e5306e2bdf3c5289b62fda901896ec30b6822a37f11f3d1f2c48e9675'),
    ('volume-adjudication-continued-final-20261111/output-locks.json', 19092,
     'fe7cf1c7fd110ff67292b616583aa86ff4bd2a0fd5b052c07e5722d58bc1e3bb'),
    ('volume-adjudication-six-followup-final-20261111/output-locks.json', 18682,
     '68de7759d3958efa43ace93a8872a89986205df447778429f01c3619a67204d8'),
]
V08_SUCCESSOR_P_PIN = ('volume-producer-followup-six-repairs-20261111/output-locks.json',
    14522, 'ec259cda77f3c99af0cda502b0ab2db4e526686d21b2d88040f51b334c1d8968')
# Filled only from the real same-author C's first-frozen root supplied by parent.
V08_SUCCESSOR_C_PIN = ('volume-counter-followup-six-repairs-20261111/output-locks.json',
    19338, 'a414c90893bd95c5ae86e6462a632a22431d10556f4193b215133d3b7e106120')


def configure_v08_successor(contract):
    """Do not widen the old twelve-change format or any ordinary/V13 branch."""
    global CONTRACT
    need(type(contract) is dict and contract.get('format') == V08_SUCCESSOR_FORMAT,
         'exact eighteen-change V08 successor format')
    ordinary = copy.deepcopy(contract)
    selected = ordinary.pop('v08_successor', None)
    ordinary['format'] = CONTRACT_FORMAT
    configure(ordinary, v08_successor_A=True)
    need(SCOPE_ID == 'TR-V08' and VOLUME_ID == 'V08' and
         UNIT_IDS == ['SU-%06d' % n for n in range(875, 1123)] and
         COUNTS == {'units': 248, 'paragraphs': 13911, 'changed_en': 18,
                    'changed_unit_files': 13, 'present_segment_notes': 94,
                    'missing_segment_notes': 13817, 'retained_installed_afters': 254}
         and BASE_SUBJECT == V08_BASE and FINAL_SUBJECT == V08_EIGHTEEN and
         ROLE_IDS == V08_NEW_IDS and contract['superseded_afters'] == [],
         'exact V08 eighteen-change governed identity/counts/roles required')
    need(type(selected) is dict and set(selected) == {'inherited_roles',
         'original_narrow_roles', 'prior_reception_roles', 'needs_revision_adjudication',
         'completed_successor_adjudication'},
         'exact V08 successor necessary original selections')
    for field in ('inherited_roles', 'original_narrow_roles', 'prior_reception_roles'):
        need(type(selected[field]) is list and len(selected[field]) == 2,
             'exact ordered original P/C selections')
    history = (selected['inherited_roles'] + selected['original_narrow_roles'] +
               selected['prior_reception_roles'] + [selected['needs_revision_adjudication'],
                                                   selected['completed_successor_adjudication']])
    authors = V08_OLD_IDS + V08_NEW_IDS[:2] + V08_NEW_IDS + [V08_NEW_IDS[2]]
    for role, author, pinned in zip(history, authors, V08_SUCCESSOR_HISTORY_PINS):
        need(type(role) is dict and set(role) == {'task_id', 'output_lock', 'input_lock'}
             and role['task_id'] == author, 'exact actual original role descriptor')
        for field in ('output_lock', 'input_lock'):
            check_row(role[field])
        need(v08_same_content(role['output_lock'], {'path': V08_PREFIX + pinned[0],
             'bytes': pinned[1], 'sha256': pinned[2]}), 'changed necessary original root')
    need(V08_SUCCESSOR_C_PIN is not None, 'real frozen successor C has not been selected')
    for role, pinned in zip(contract['roles'][:2], (V08_SUCCESSOR_P_PIN, V08_SUCCESSOR_C_PIN)):
        need(v08_same_content(role['output_lock'], {'path': V08_PREFIX + pinned[0],
             'bytes': pinned[1], 'sha256': pinned[2]}), 'unknown successor P/C frozen root')
    need(contract['roles'][2]['output_lock']['path'] == V08_SUCCESSOR_A_VIEW and
         v08_same_content(contract['roles'][2]['input_lock'], V08_SUCCESSOR_A_INPUT),
         'exact final A view and original unchanged manifest required')
    CONTRACT = copy.deepcopy(contract)


def v08_successor_roles(snapshot, repo, governance, roots):
    """Read exact necessary own artifacts, never recursively replay history."""
    selected = CONTRACT['v08_successor']
    history = (selected['inherited_roles'] + selected['original_narrow_roles'] +
               selected['prior_reception_roles'] + [selected['needs_revision_adjudication'],
                                                   selected['completed_successor_adjudication']])
    prior = []
    protected = set()
    for role in history:
        for field in ('output_lock', 'input_lock'):
            verify_row(snapshot, repo, role[field])
            protected.add(role[field]['path'])
        document = snapshot.doc(role['output_lock']['path'])
        governance.verify_handoff_files(document, kind='outputs', workspace_root=repo)
        outputs = document.get('outputs', document.get('files'))
        need(type(outputs) is list and sum(same_frozen_input_member(x, role['input_lock'])
             for x in outputs) == 1, 'one exact original own input manifest')
        protected.update(row['path'] for row in outputs)
        prior.append(document)
    need(prior[0]['scope'] == prior[1]['scope'] == CONTRACT['scope'] and
         producer_freeze_fields(prior[0], governance, V08_OLD_IDS[0])[1:] ==
         (V08_BASE, V08_EIGHT) and prior[1]['producer_task_id'] == V08_OLD_IDS[0] and
         prior[1]['counter_reviewer_task_id'] == V08_OLD_IDS[1] and
         prior[1]['candidate_subject_sha256'] == V08_EIGHT and
         prior[6]['adjudicator_task_id'] == ROLE_IDS[2] and prior[6]['status'] == 'needs-revision',
         'original eight authors/subject and blocked whole A retained')
    inputs = [snapshot.doc(path) for path in ROLE_INPUT_PATHS[:2]]
    for i, root in enumerate(roots[:2]):
        need(root.get('role') == ('producer', 'counter-reviewer')[i] and
             root.get('task_id') == ROLE_IDS[i] and root.get('frozen') is True and
             root.get('scope') == inputs[i].get('scope') == CONTRACT['scope'] and
             root.get('governed_paragraph_count') == inputs[i].get('governed_paragraph_count') == 13911 and
             root.get('candidate_subject_sha256') == inputs[i].get('candidate_subject_sha256') == FINAL_SUBJECT and
             root.get('inherited_eight_candidate_subject_sha256') == V08_EIGHT and
             root.get('previous_twelve_candidate_subject_sha256') == V08_TWELVE and
             root.get('current_installed_subject_sha256') == V08_BASE and
             ((i == 1 and 'subject_sha256' not in root) or
              root.get('subject_sha256') == FINAL_SUBJECT),
             'actual successor author/governed scope/subject disagreement')
    p = roots[0]
    read = p.get('actual_read_scope', {})
    need(inputs[0].get('actual_read_scope') == read and read.get('full_volume_personally_read') is False and
         all(type(read.get(k)) is int and read[k] == n for k, n in (
             ('this_successor_bilingual_scene_paragraphs', 78),
             ('this_successor_separate_final_candidate_english_scene_paragraphs', 78),
             ('prior_own_four_bilingual_scene_paragraphs_inherited', 26),
             ('prior_own_four_separate_final_candidate_english_scene_paragraphs_inherited', 26),
             ('cumulative_distinct_bilingual_scene_paragraphs', 104),
             ('cumulative_distinct_separate_final_candidate_english_scene_paragraphs', 104))) and
         p.get('inherited_eight_candidate_subject_sha256') == V08_EIGHT and
         p.get('previous_twelve_candidate_subject_sha256') == V08_TWELVE,
         'actual P bounded new/inherited reading and distinct subjects required')
    conf = p.get('inheritance_confirmation', {})
    need(conf.get('confirmed_by') == ROLE_IDS[0] and all(conf.get(k) is True for k in (
             'unchanged_old_eight_responsibility_retained', 'owns_only_cumulative_ten_en_afters',
             'prior_four_full_after_values_unchanged', 'cumulative_component_replaces_original_four_component',
             'whole_subject_identity_is_not_reading',
             'complete_own_three_final_children_read_back_before_first_freeze', 'all_original_locks_untouched')) and
         all(v08_same_content(conf.get(k), history[n]['output_lock']) for k, n in (
             ('own_original_output_lock', 2), ('own_prior_reception_output_lock', 4),
             ('inherited_producer_output_lock', 0), ('inherited_counter_output_lock', 1))),
         'same actual P must retain original four and separate old-eight responsibility')
    old_delta_row = next(row for row in prior[2]['outputs'] if row['path'].endswith('/changes.json'))
    delta_row = next(row for row in p['outputs'] if row['path'].endswith('/changes.json'))
    old_delta, delta = snapshot.doc(old_delta_row['path']), snapshot.doc(delta_row['path'])
    need(delta.get('producer_task_id') == ROLE_IDS[0] and delta.get('change_count') == 10 and
         len(delta.get('changes', [])) == 10 and len(old_delta['changes']) == 4 and
         [row['source_paragraph_ids'] for row in delta['changes']] ==
         [[paragraph] for paragraph in V08_SUCCESSOR_PARAGRAPHS], 'exact cumulative ten carriers')
    for n, (old, new) in enumerate(zip(old_delta['changes'], delta['changes'][:4])):
        before = {k: value for k, value in old.items() if k not in ('base_git_revision', 'source_anchors')}
        after = {k: value for k, value in new.items() if k not in ('base_git_revision', 'carried_from')}
        anchor = old['source_anchors'][0]
        carried = new.get('carried_from', {})
        need(before == after and anchor == {'source_paragraph_id': new['source_paragraph_ids'][0],
             'source_line': new['source_line'], 'critical_sha256': new['source_critical_sha256'],
             'patch_ids': new['patch_ids']} and carried == {'path': old_delta_row['path'],
             'pointer': '/changes/%d' % n, 'sha256': old_delta_row['sha256'],
             'original_base_git_revision': old['base_git_revision'],
             'full_before_after_and_reason_unchanged': True},
             'original four complete values/reasons/hashes must remain exact, not an extra component')
    pc = inputs[0].get('component_inheritance', {})
    need(all(v08_same_content(pc.get(k), history[n]['output_lock']) for k, n in (
             ('eight_producer_root', 0), ('eight_counter_root', 1),
             ('own_original_root', 2), ('own_prior_reception_root', 4))),
         'P input must retain the exact actual predecessor and inherited roots')
    c = roots[1]
    read = c.get('actual_read_scope', {})
    need(inputs[1].get('actual_read_scope') == read and read.get('full_volume_personally_read') is False and
         all(type(read.get(k)) is int and read[k] == n for k, n in (
             ('this_successor_bilingual_scene_paragraphs', 82),
             ('this_successor_separate_final_candidate_english_scene_paragraphs', 82),
             ('prior_own_four_bilingual_scene_paragraphs_inherited', 31),
             ('prior_own_four_separate_final_candidate_english_scene_paragraphs_inherited', 31),
             ('cumulative_distinct_bilingual_scene_paragraphs', 113),
             ('cumulative_distinct_separate_final_candidate_english_scene_paragraphs', 113))) and
         type(c.get('counter_confirmation')) is str and bool(c['counter_confirmation'].strip()),
         'actual C must own its bounded 82 plus prior 31 reading and confirmation')
    conf = c.get('inheritance_confirmation', {})
    need(conf.get('confirmed_by') == ROLE_IDS[1] and all(conf.get(k) is True for k in (
             'unchanged_old_eight_responsibility_retained', 'reviews_only_own_cumulative_ten_en_afters',
             'original_four_recommendations_and_full_afters_unchanged',
             'cumulative_ten_replaces_original_four_component', 'whole_subject_identity_is_not_reading',
             'complete_own_three_final_children_read_back_before_first_freeze',
             'old_locks_and_blocked_A_unchanged')) and
         all(v08_same_content(conf.get(k), history[n]['output_lock']) for k, n in (
             ('own_original_output_lock', 3), ('own_prior_reception_output_lock', 5),
             ('inherited_producer_output_lock', 0), ('inherited_counter_output_lock', 1))),
         'same actual C must retain its original four and separate old-eight responsibility')
    selected_p = inputs[1].get('complete_locked_producer_chain')
    wanted_p = [CONTRACT['roles'][0]['output_lock']] + p['outputs']
    need(v08_same_content(c.get('producer_output_lock'), CONTRACT['roles'][0]['output_lock']) and
         v08_same_content(inputs[1].get('producer_output_lock'), CONTRACT['roles'][0]['output_lock']) and
         type(selected_p) is list and len(selected_p) == 4 and
         all(sum(v08_same_content(row, expected) for row in selected_p) == 1 for expected in wanted_p),
         'C must directly select exact current ten P root and all three children')
    own_chain = inputs[1].get('own_original_four_chain', {})
    inherited = inputs[1].get('inherited_eight_component', {})
    need(v08_same_content(own_chain.get('output_lock'), history[3]['output_lock']) and
         type(own_chain.get('outputs')) is list and len(own_chain['outputs']) == 3 and
         all(sum(v08_same_content(row, expected) for row in own_chain['outputs']) == 1
             for expected in prior[3]['outputs']) and
         v08_same_content(own_chain.get('prior_metadata_view_output_lock'), history[5]['output_lock']) and
         v08_same_content(own_chain.get('prior_metadata_view_input_lock'), history[5]['input_lock']) and
         v08_same_content(inherited.get('eight_producer_root'), history[0]['output_lock']) and
         v08_same_content(inherited.get('eight_counter_root'), history[1]['output_lock']),
         'C input must retain original own chain, prior view and actual old-eight roots')
    candidate = c.get('candidate', {})
    need(v08_same_content(candidate.get('own_cumulative_delta'), delta_row) and
         candidate.get('selected_array_indices') == list(range(10)) and
         candidate.get('original_four_component_replaced_not_added') is True and
         candidate.get('additional_must_fix') == [] and candidate.get('unresolved_holds') == [] and
         candidate.get('C_authored_after') is False,
         'C must review all ten once without pending requirements or authored afters')
    frozen = []
    for root in roots:
        value = datetime.fromisoformat(root['first_frozen_at_utc'].replace('Z', '+00:00'))
        need(value.tzinfo is not None and value.utcoffset() == timezone.utc.utcoffset(None),
             'all successor P/C/A freezes require aware UTC')
        frozen.append(value)
    for i in (0, 1):
        previous = datetime.fromisoformat(prior[i + 4]['first_frozen_at_utc'].replace('Z', '+00:00'))
        need(previous.tzinfo is not None and frozen[i] >= previous,
             'successor cannot predate its actual prior own view')
    need(frozen[0] <= frozen[1] <= frozen[2],
         'successor C cannot predate selected P; final A cannot predate selected C')
    a, original_a = roots[2], prior[7]
    need(v08_same_content(a.get('view_of'), history[7]['output_lock']) and
         a.get('literary_first_frozen_at_utc') == original_a['first_frozen_at_utc'] and
         a.get('view_frozen_at_utc') == a.get('first_frozen_at_utc'),
         'same actual A view must preserve original root and literary freeze')
    expected_confirmation = copy.deepcopy(original_a['author_confirmation'])
    expected_confirmation['actual_final_literary_adjudication'] = True
    allowed = {'status', 'first_frozen_at_utc', 'view_of',
               'literary_first_frozen_at_utc', 'view_frozen_at_utc', 'author_confirmation'}
    need(set(a) == set(original_a) | {'view_of', 'literary_first_frozen_at_utc', 'view_frozen_at_utc'} and
         {k: v for k, v in a.items() if k not in allowed} ==
         {k: v for k, v in original_a.items() if k not in allowed} and
         a.get('author_confirmation') == expected_confirmation and
         frozen[2] >= datetime.fromisoformat(original_a['first_frozen_at_utc'].replace('Z', '+00:00')),
         'A view may change only representation, exact original link and actual view time')
    need(roots[2].get('adjudicator_task_id') == ROLE_IDS[2] and
         roots[2].get('scope') == CONTRACT['scope'] and roots[2].get('status') in (
             'final-A-accepted-exact-candidate-with-stated-limits-ready-for-root-formal-reception',
             'completed-final-literary-adjudication; exact selected candidate accepted; not installed',
             'completed-final-literary-adjudication; exact selected whole-volume candidate accepted; not installed'),
         'actual final successor A required; blocked first A is not acceptance')
    return protected


def v08_successor_plan(plan):
    old = CONTRACT['v08_successor']['inherited_roles']
    need(plan['scope_units'] == UNIT_PATHS and len(plan['role_ids']) == 5 and
         set(plan['role_ids']) == set(V08_OLD_IDS + ROLE_IDS) and
         plan['adjudicator'] == ROLE_IDS[2] and len(plan['components']) == 2,
         'exact 8+10 two-component five-author whole-volume A required')
    for component, (producer, counter, count) in zip(plan['components'], (
            (old[0], old[1], 8), (CONTRACT['roles'][0], CONTRACT['roles'][1], 10))):
        need(component['producer_task_id'] == producer['task_id'] and
             component['counter_reviewer_task_id'] == counter['task_id'] and
             v08_same_content(component['producer_output_lock'], producer['output_lock']) and
             v08_same_content(component['counter_output_lock'], counter['output_lock']) and
             component['accepted_change_pointers'] == ['/changes/%d' % n for n in range(count)] and
             'title_change_file' not in component and 'retained_scope' not in component,
             'only original eight and cumulative ten, with their exact own P/C')
        changes = [row for row in plan['changes'] if row['component_id'] == component['component_id']]
        need(len(changes) == count and all(row['producer_task_id'] == producer['task_id'] and
             row['counter_reviewer_task_id'] == counter['task_id'] and
             row['delta_path'] == component['change_file']['path'] for row in changes),
             'exact per-change responsibility and complete component selection')
    narrow = [row for row in plan['changes'] if row['component_id'] == plan['components'][1]['component_id']]
    need([row['source_ids'] for row in narrow] == [[p] for p in V08_SUCCESSOR_PARAGRAPHS],
         'all ten exact carriers once; old four cannot be reapplied separately')


def prepare(args, repo, out, modules):
    b, combined, source, verify_pipeline = modules
    need(args.head == CONTRACT['head'], 'exact contract HEAD')
    created = datetime.fromisoformat(args.created_at.replace('Z', '+00:00'))
    need(created.tzinfo is not None and created.utcoffset() == timezone.utc.utcoffset(created),
         'created-at must be timezone-aware UTC')
    ids = CONTRACT['receipt_ids']
    need(len(set(ids)) == 3 and all(re.fullmatch(r'RCP-[0-9]{8}-[0-9]{4}', x) for x in ids),
         'parent must supply three distinct canonical unused receipt IDs')
    need(not out.exists(), 'output directory already exists; do not overwrite a prior preparation')
    index_path = repo.parent / 'pinned-source-index-v2.json'
    snapshot = b.Snapshot(repo, args.head, index_path, INDEX_SHA)
    pipeline_code = verify_pipeline(snapshot)
    need(pipeline_code == CONTRACT['pipeline_code'], 'external authenticated code pin mismatch')
    snapshot.unchanged_head()
    status_check(snapshot)
    p, governance = load_pipeline(repo)
    roots = [snapshot.doc(x) for x in ROLE_PATHS]
    v09_exact = v09_verify_roles(snapshot, roots) if ROLE_PATHS == V09_ROLE_PATHS else False
    successor = CONTRACT['format'] == V08_SUCCESSOR_FORMAT
    original_view_paths = ((v08_successor_roles if successor else v08_role_views)(
        snapshot, repo, governance, roots) if is_v08_combined() else set())
    producer_fields = (v08_producer_fields(roots[0], governance) if is_v08_combined()
                       else producer_freeze_fields(roots[0], governance, ROLE_IDS[0]))
    for i, (path, root) in enumerate(zip(ROLE_PATHS, roots)):
        verify_row(snapshot, repo, CONTRACT['roles'][i]['output_lock'])
        verify_row(snapshot, repo, CONTRACT['roles'][i]['input_lock'])
        governance.verify_handoff_files(root, kind='outputs', workspace_root=repo)
        outputs = root.get('outputs', root.get('files'))
        need(type(outputs) is list and sum(same_frozen_input_member(row, CONTRACT['roles'][i]['input_lock'])
             for row in outputs) == 1, 'one exact frozen role input lock required')
        frozen = datetime.fromisoformat((producer_fields[0] if i == 0
            else root['first_freeze_utc'] if v09_exact else root['first_frozen_at_utc']).replace('Z', '+00:00'))
        need(frozen.tzinfo is not None and created >= frozen, 'receipt time predates role freeze')
    need([roots[0]['producer_task_id'], roots[1]['reviewer_task_id'] if v09_exact else roots[1]['counter_reviewer_task_id'],
          roots[2]['adjudicator_task_id']] == ROLE_IDS, 'actual distinct P/C/A identities changed')
    c_input = snapshot.doc(ROLE_INPUT_PATHS[1])
    a_input = snapshot.doc(ROLE_INPUT_PATHS[2])
    scope = CONTRACT['scope']
    if v09_exact:
        need(snapshot.doc(ROLE_INPUT_PATHS[0])['scope'] == scope and
             all(r['scope_id'] == scope['scope_id'] for r in roots), 'V09 actual input scope')
    elif v11_final338_exact(snapshot, roots[2]):
        need(roots[0]['scope'] == roots[2]['scope'] == scope and
             c_input['scope_id'] == scope['scope_id'], 'V11 exact genuine role scope')
    else:
        need(roots[0]['scope'] == c_input['scope'] == a_input['scope'] == scope,
             'P/C/A exact ordered scope disagreement')
    for root in roots:
        if 'scope' in root and not v09_exact:
            need(root['scope'] == scope, 'role root scope disagrees')
    need(producer_fields[1] == BASE_SUBJECT and producer_fields[2] == FINAL_SUBJECT,
         'whole-volume P exact current/candidate literary subject pins')
    plan, en_patches = combined.prepare_combined_adjudication(
        snapshot, ROLE_PATHS[2], index_path, INDEX_SHA)
    if is_v08_combined():
        (v08_successor_plan if successor else v08_combined_plan)(plan)
    else:
        need(plan['scope_units'] == UNIT_PATHS and set(plan['role_ids']) == set(ROLE_IDS),
             'combined-A ordered whole-volume scope / identities changed')
        need(len(plan['components']) == 1 and
             same_row(plan['components'][0]['producer_output_lock'], CONTRACT['roles'][0]['output_lock']) and
             same_row(plan['components'][0]['counter_output_lock'], CONTRACT['roles'][1]['output_lock']),
             'one exact whole-volume P/C component required')
    changes = plan['changes']
    selected = source.read(snapshot, index_path, INDEX_SHA, UNIT_IDS)
    need([r['source_unit_id'] for r in selected['units']] == UNIT_IDS
         and all(r['volume_id'] == VOLUME_ID for r in selected['units'])
         and len(selected['paragraphs']) == COUNTS['paragraphs'], 'selected source coverage')
    vp = list(csv.DictReader(io.StringIO(snapshot.read(
        'data/editorial/translation-volume-plan.tsv').decode()), delimiter='\t'))
    volume_plan = [x for x in vp if x['checkpoint_id'] == SCOPE_ID]
    need(len(volume_plan) == 1 and volume_plan[0]['volume_id'] == VOLUME_ID and
         volume_plan[0]['first_source_unit'] == UNIT_IDS[0] and volume_plan[0]['last_source_unit'] == UNIT_IDS[-1]
         and volume_plan[0]['expected_units'] == str(COUNTS['units']) and
         volume_plan[0]['expected_paragraphs'] == str(COUNTS['paragraphs']),
         'controlled volume plan membership/count mismatch')
    bases = [snapshot.doc(x) for x in UNIT_PATHS]
    literary = [js(en_patches.get(x, snapshot.read(x))) for x in UNIT_PATHS]
    unit_note_baseline = bases if SCOPE_ID == 'TR-V13' else None
    unit_invariants(bases, note_baseline=unit_note_baseline)
    unit_invariants(literary, note_baseline=unit_note_baseline)
    need(subject(p, scope, bases) == BASE_SUBJECT, 'current candidate baseline subject changed')
    census(bases, literary, changes, en_patches)
    need(subject(p, scope, literary) == FINAL_SUBJECT, 'exact accepted candidate subject mismatch')
    retained_paths = verify_retained_afters(snapshot, repo, bases, literary, changes, roots[2])
    final = copy.deepcopy(literary)
    for old, new in zip(literary, final):
        need(old['status'] == 'draft', 'unexpected original target lifecycle state')
        new['status'] = 'approved'
        restored = copy.deepcopy(new)
        restored['status'] = old['status']
        need(restored == old, 'lifecycle install changed more than root status')
    need(subject(p, scope, final) == FINAL_SUBJECT, 'root-status exclusion changed subject')
    need(all(len(s['source_paragraph_ids']) == 1 for d in final for s in d['segments']) and
         [s['source_paragraph_ids'][0] for d in final for s in d['segments']] ==
         [x['paragraph_id'] for x in selected['paragraphs']], 'exact one-to-one complete paragraph order')
    status_path = live(repo, STATUS)
    old_rows = p._read_exact_tsv_rows(status_path, STATUS_HEADER, label='current alignment')
    need(p._tsv_rows_text(STATUS_HEADER, old_rows).encode() == status_path.read_bytes(),
         'alignment TSV exact unmodified helper roundtrip failed')
    need(len(old_rows) == 2079 and len({x['source_unit_id'] for x in old_rows}) == 2079,
         'alignment must retain 2079 unique rows')
    new_rows = copy.deepcopy(old_rows)
    selected_rows = []
    for old, new in zip(old_rows, new_rows):
        if old['source_unit_id'] in UNIT_IDS:
            need(old['translation_status'] == 'draft', 'selected alignment not original draft state')
            new['translation_status'] = 'approved'
            selected_rows.append(new)
            restored = dict(new, translation_status=old['translation_status'])
            need(restored == old, 'alignment non-status field changed')
        else:
            need(new == old, 'outside alignment row changed')
    need(len(selected_rows) == COUNTS['units'] and {x['source_unit_id'] for x in selected_rows} == set(UNIT_IDS),
         'exact selected alignment rows required')
    # Same order/row bytes outside this scope, not a sort or rewritten timestamp.
    before_lines = status_path.read_bytes().splitlines(keepends=True)
    status_bytes = p._tsv_rows_text(STATUS_HEADER, new_rows).encode()
    after_lines = status_bytes.splitlines(keepends=True)
    need(all(before_lines[i + 1] == after_lines[i + 1] for i, row in enumerate(old_rows)
             if row['source_unit_id'] not in UNIT_IDS), 'outside alignment row bytes changed')
    control_before = snapshot.doc(CONTROL)
    final_control = copy.deepcopy(control_before)
    stage = {'status': 'approved', 'producer_receipt_id': ids[0], 'review_receipt_id': ids[1],
             'adjudication_receipt_id': ids[2], 'dossier_path': ROLE_PATHS[0],
             'updated_at': args.created_at,
             'notes': CONTRACT['stage_notes']}
    volume_row = next(x for x in final_control['packages'] if x['scope_id'] == SCOPE_ID)
    need(set(volume_row['m6']) == STAGE_KEYS and volume_row['m6']['status'] == 'not-started',
         'unexpected existing selected M6 state/shape')
    volume_row['m6'] = stage
    control_invariants(control_before, final_control, stage)
    receipt_rows = []
    contexts = CONTRACT['contexts']
    notes = CONTRACT['receipt_notes']
    for i in range(3):
        receipt_rows.append(dict(zip(p.TASK_RECEIPT_HEADER, [ids[i], ROLE_IDS[i],
            ['producer', 'counter-reviewer', 'adjudicator'][i], 'M6', SCOPE_ID,
            [P_INPUT_SHA, ROLE_SHA[0], ROLE_SHA[1]][i], ROLE_PATHS[i], ROLE_SHA[i],
            '' if i == 0 else ids[i - 1], contexts[i],
            'accepted' if i == 2 else 'completed', args.created_at, notes[i]], strict=True)))
    # Capture selected live/direct baselines before running the single final QA.
    guards = {}
    for row in plan['direct_inputs']:
        rel = row['path']
        if rel in snapshot.admitted or rel in snapshot.admission_guards:
            guards[rel] = {'kind': 'admitted', 'git_blob': snapshot.ref(rel),
                           'stat': stat_identity(live(repo, rel))}
        else:
            guards[rel] = guard(snapshot, repo, rel)
    for rel in sorted(ALLOW | set(retained_paths) | original_view_paths):
        guards[rel] = guard(snapshot, repo, rel)
    explicit_protected = {
        'data/editorial/m5-full-draft-snapshot.json', 'data/editorial/history/M5-full-draft.zip',
        'data/editorial/full-draft-approval.json', 'data/editorial/gate.json',
        'data/editorial/delivery-gate.json', 'data/editorial/bilingual-edit-approval.json',
        'data/editorial/m6-bilingual-approved-snapshot.json',
        'data/editorial/history/M6-bilingual-approved.zip',
        'data/editorial/translation-issues.tsv', 'translation/en/metadata.json',
        'docs/workflow/continuation-20260919.md'}
    tracked = snapshot.git('ls-files', '-z').decode().split('\0')
    explicit_protected.update(x for x in tracked if x.startswith('data/editorial/') and
        ('m7' in x.casefold() or
         ('m6' in x.casefold() and ('snapshot' in x.casefold() or x.lower().endswith('.zip')))))
    for rel in sorted(explicit_protected):
        if rel in guards:
            continue
        guards[rel] = (guard(snapshot, repo, rel, blob_only=True) if live(repo, rel).exists()
                       else {'kind': 'absent'})
    index_before = {'bytes': index_path.stat().st_size, 'sha256': sha(index_path.read_bytes())}
    need(index_before['bytes'] == 539241 and index_before['sha256'] == INDEX_SHA,
         'pinned source index identity/size changed')
    outside(out, repo)
    out.mkdir(parents=True)
    target_dir = out / 'final-approved-units'
    target_dir.mkdir()
    payloads = {path: json_bytes(doc, snapshot.read(path))
                for path, doc in zip(UNIT_PATHS, final)}
    for rel in UNIT_PATHS:
        (target_dir / Path(rel).name).write_bytes(payloads[rel])
    selected_status = out / 'selected-status.tsv'
    selected_status.write_bytes(p._tsv_rows_text(STATUS_HEADER, selected_rows).encode())
    candidate_receipts = out / 'new-three-receipts.tsv'
    candidate_receipts.write_bytes(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, receipt_rows).encode())
    combined_text, merged_new_rows, official_before_sha = p._prepare_task_receipt_merge(
        candidate_receipts, registry_path=p.TASK_RECEIPTS_PATH)
    old_receipt_rows = p._read_exact_tsv_rows(live(repo, REGISTRY), p.TASK_RECEIPT_HEADER,
                                            label='old receipts')
    old_receipts = live(repo, REGISTRY).read_bytes()
    need(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, old_receipt_rows).encode() == old_receipts,
         'receipt TSV exact unmodified helper roundtrip failed')
    need(merged_new_rows == receipt_rows and combined_text.encode().startswith(old_receipts),
         'old receipt row fields/prefix changed')
    need(official_before_sha.upper() == sha(old_receipts).upper(), 'official registry prestate drift')
    combined_registry = out / 'combined-receipts.tsv'
    combined_registry.write_text(combined_text, encoding='utf-8', newline='')
    receipts, artifact = selected_chain(p, governance, repo, combined_registry, ids, stage)
    corpus = p.Corpus(volumes=[], units=[p.SourceUnit(**x) for x in selected['units']],
                      paragraphs=[p.Paragraph(**x) for x in selected['paragraphs']],
                      paratext_paragraphs=[], coverage={})
    # The only final target-structure QA invocation in this script's complete route.
    qa = p.validate_translation_units(corpus, translation_dir=target_dir,
        status_path=selected_status, pilot_entry_authorized=False,
        formal_entry_authorized=True, validation_only=True)
    (out / 'final-approved-qa.json').write_bytes(json_bytes(qa))
    need(qa['valid'] and qa['translation_files'] == COUNTS['units'] and
         qa['status_counts'] == {'approved': COUNTS['units']}, 'single approved selected QA failed: ' +
         '; '.join(qa.get('errors', [])[:8]))
    need([x['source_unit_id'] for x in qa['files']] == UNIT_IDS and
         sum(x['source_paragraphs_total'] for x in qa['files']) == COUNTS['paragraphs'] and
         sum(x['source_paragraphs_covered'] for x in qa['files']) == COUNTS['paragraphs'] and
         all(x['complete_source_coverage'] and x['empty_english_segments'] == 0 and
             x['title_translated'] for x in qa['files']), 'QA complete selected coverage mismatch')
    payloads.update({STATUS: status_bytes, CONTROL: json_bytes(final_control, snapshot.read(CONTROL)),
                     REGISTRY: combined_text.encode()})
    need(set(payloads) == ALLOW and len(payloads) == len(UNIT_PATHS) + 3, 'exact scoped formal payload allowlist')
    payload_records = {}
    for rel, raw in sorted(payloads.items()):
        destination = out / 'payloads' / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        payload_records[rel] = {'bytes': len(raw), 'sha256': sha(raw)}
    (out / 'combined-plan.json').write_bytes(json_bytes(plan))
    (out / 'selected-artifact-check.json').write_bytes(json_bytes(artifact))
    (out / 'selected-receipt-check.json').write_bytes(json_bytes({
        'valid': receipts['valid'], 'validated_output_receipt_ids': receipts['validated_output_receipt_ids'],
        'errors': receipts.get('errors', [])}))
    check_guards(snapshot, repo, guards)
    source.read(snapshot, index_path, INDEX_SHA, UNIT_IDS)  # range/hash drift check only, not another QA
    snapshot.unchanged_head()
    status_check(snapshot)
    need(verify_pipeline(snapshot) == pipeline_code, 'pipeline code changed during preparation')
    manifest = {'format': FORMAT, 'repo': str(repo),
        'formal_writer_task_id': WRITER, 'head': args.head, 'source_index': index_before,
        'pipeline_code': pipeline_code,
        'receipt_ids': ids, 'created_at': args.created_at, 'contexts': contexts,
        'contract_sha256': args.contract_sha256,
        'subject_sha256': FINAL_SUBJECT, 'scope': scope, 'final_stage': stage,
        'payloads': payload_records, 'prestate_guards': guards,
        'official_before_sha256': official_before_sha, 'qa_calls': 1,
        'qa_report_sha256': sha((out / 'final-approved-qa.json').read_bytes()),
        'script_sha256': sha(Path(__file__).read_bytes()), 'formal_installation': False,
        'counts': {**COUNTS, 'receipts': 3, 'formal_payloads': len(ALLOW)}}
    raw = json_bytes(manifest)
    (out / 'manifest.json').write_bytes(raw)
    print(json.dumps({'prepared': str(out), 'manifest_sha256': sha(raw),
                      'formal_installation': False, 'counts': manifest['counts']}, indent=2))


def apply(args, repo, out, modules):
    b, _combined, source, verify_pipeline = modules
    need(args.formal_writer_task_id == WRITER, 'only the retained sole formal parent may apply')
    need(args.manifest_sha256 and re.fullmatch('[0-9a-fA-F]{64}', args.manifest_sha256),
         'apply requires the explicitly reviewed manifest SHA256')
    raw = (out / 'manifest.json').read_bytes()
    need(sha(raw) == args.manifest_sha256.lower(), 'reviewed manifest drift')
    m = js(raw)
    need(m['format'] == FORMAT and m['contract_sha256'] == args.contract_sha256 and m['repo'] == str(repo)
         and m['formal_writer_task_id'] == WRITER and not m['formal_installation']
         and m['script_sha256'] == sha(Path(__file__).read_bytes()), 'wrong/changed preparation or script')
    need(args.head == m['head'], 'apply requires the same explicit stable HEAD as preparation')
    need(m['scope'] == CONTRACT['scope'] and m['receipt_ids'] == CONTRACT['receipt_ids']
         and m['contexts'] == CONTRACT['contexts'] and m['created_at'] == CONTRACT['created_at']
         and m['pipeline_code'] == CONTRACT['pipeline_code']
         and m['counts'] == {**COUNTS, 'receipts': 3, 'formal_payloads': len(ALLOW)},
         'prepared manifest differs from exact external reception contract')
    need(set(m['payloads']) == ALLOW and m['qa_calls'] == 1 and
         m['subject_sha256'] == FINAL_SUBJECT, 'invalid prepared payload/QA scope')
    qa_raw = (out / 'final-approved-qa.json').read_bytes()
    qa = js(qa_raw)
    need(sha(qa_raw) == m['qa_report_sha256'] and qa['valid'] and
         qa['translation_files'] == COUNTS['units'] and qa['status_counts'] == {'approved': COUNTS['units']},
         'prepared one-pass QA evidence changed/failed')
    index_path = repo.parent / 'pinned-source-index-v2.json'
    snapshot = b.Snapshot(repo, args.head, index_path, INDEX_SHA)
    need(verify_pipeline(snapshot) == m['pipeline_code'],
         'actual pipeline source differs from the one-QA preparation')
    snapshot.unchanged_head()
    status_check(snapshot)
    p, governance = load_pipeline(repo)
    payloads = {}
    for rel, record in m['payloads'].items():
        path = out / 'payloads' / rel
        need(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(out),
             'unsafe/missing staged payload')
        data = path.read_bytes()
        need({'bytes': len(data), 'sha256': sha(data)} == record, 'QA-validated payload bytes drift: ' + rel)
        payloads[live(repo, rel)] = data
    control_before = js(live(repo, CONTROL).read_bytes())
    old_receipts = live(repo, REGISTRY).read_bytes()
    old_rows = p._read_exact_tsv_rows(live(repo, REGISTRY), p.TASK_RECEIPT_HEADER,
                                     label='apply old receipts')
    need(sha(old_receipts).upper() == m['official_before_sha256'].upper(), 'official receipt registry drift')
    staged_control = js(payloads[live(repo, CONTROL)])
    control_invariants(control_before, staged_control, m['final_stage'])
    unit_note_baseline = ([snapshot.doc(path) for path in UNIT_PATHS]
                          if SCOPE_ID == 'TR-V13' else None)
    staged_docs = [js(payloads[live(repo, rel)]) for rel in UNIT_PATHS]
    unit_invariants(staged_docs, note_baseline=unit_note_baseline)
    need(all(x['status'] == 'approved' for x in staged_docs) and
         subject(p, m['scope'], staged_docs) == FINAL_SUBJECT, 'staged final target status/subject drift')
    selected_chain(p, governance, repo, out / 'payloads' / REGISTRY,
                   m['receipt_ids'], m['final_stage'])
    # No receipt_validation_context is open across installation.
    handoff = p._prepare_install_evidence_handoff(payloads, bindings=None)
    need(handoff is None, 'unexpected evidence alias handoff')
    check_guards(snapshot, repo, m['prestate_guards'])
    need({'bytes': index_path.stat().st_size, 'sha256': sha(index_path.read_bytes())} ==
         m['source_index'], 'source index drift before atomic write')
    source.read(snapshot, index_path, INDEX_SHA, UNIT_IDS)
    snapshot.unchanged_head()
    status_check(snapshot)
    need(verify_pipeline(snapshot) == m['pipeline_code'],
         'pipeline source changed before atomic write')

    def verify_exact_install():
        # Reuse exactly the prepared/QA-validated bytes, with existing rollback on failure.
        for path, expected in payloads.items():
            need(path.read_bytes() == expected, 'installed payload differs: ' + str(path))
        installed_docs = [js(live(repo, rel).read_bytes()) for rel in UNIT_PATHS]
        unit_invariants(installed_docs, note_baseline=unit_note_baseline)
        need(all(d['status'] == 'approved' for d in installed_docs) and
             subject(p, m['scope'], installed_docs) == FINAL_SUBJECT,
             'installed final subject/status mismatch')
        installed_control = js(live(repo, CONTROL).read_bytes())
        control_invariants(control_before, installed_control, m['final_stage'])
        installed_rows = p._read_exact_tsv_rows(live(repo, REGISTRY), p.TASK_RECEIPT_HEADER,
                                               label='installed receipts')
        need(installed_rows[:len(old_rows)] == old_rows and len(installed_rows) == len(old_rows) + 3
             and live(repo, REGISTRY).read_bytes().startswith(old_receipts), 'old receipt rows/prefix changed')
        selected_chain(p, governance, repo, live(repo, REGISTRY),
                       m['receipt_ids'], m['final_stage'])
        check_guards(snapshot, repo, m['prestate_guards'], installed=True)
        need(sha(index_path.read_bytes()) == INDEX_SHA, 'source index changed during install')
        source.read(snapshot, index_path, INDEX_SHA, UNIT_IDS)
        snapshot.unchanged_head()
        status_check(snapshot, installed=True)
        need(verify_pipeline(snapshot) == m['pipeline_code'],
             'pipeline source changed during installation')

    try:
        p._install_with_evidence_handoff(payloads, verify=verify_exact_install, handoff=handoff)
    except Exception:
        # The writer owns rollback. Confirm restoration without attempting a second writer.
        check_guards(snapshot, repo, m['prestate_guards'])
        snapshot.unchanged_head()
        status_check(snapshot)
        raise
    print(json.dumps({'installed': True, 'head_unchanged': args.head,
                      'scope_id': SCOPE_ID, 'subject_sha256': FINAL_SUBJECT,
                      'receipt_ids': m['receipt_ids'], 'counts': m['counts'],
                      'installation_record': 'Separate record remains the sole parent responsibility.'}, indent=2))


# This explicit branch is deliberately restricted to the evidenced V07 amendment.
# It never changes the default draft -> approved reception path above.
NARROW_CONTRACT_FORMAT = 'm6-approved-narrow-amendment-input/v1'
NARROW_FORMAT = 'reviewed-approved-narrow-amendment-byte-set/v1'
NARROW_APPROVED_COMMIT = '78b7479ae0b95cf8400ed164fd1be6772d66d7f1'
NARROW_BASE_SUBJECT = '6252A5DA157D2E60B8B7624E2F5A47BAEB7DEFB8B299033764662E498F92E50B'
NARROW_OLD_IDS = ['RCP-20261111-0001', 'RCP-20261111-0002', 'RCP-20261111-0003']
NARROW_RECEPTION = 'data/editorial/m6/technical-20261106/v07-volume-reception-20261111/manifest.json'
NARROW_QA = str(Path(NARROW_RECEPTION).parent / 'final-approved-qa.json')
NARROW_QA_SHA = '0e6fdf4119d6ed313770ef4701afcacc88bad4e4ca668121e6bb8e1b067d2056'
NARROW_ROLE_PATHS = ['data/editorial/m6/v07/volume-' + role +
                     '-canonical-resumed-20261111/output-locks.json'
                     for role in ('producer', 'counter', 'adjudication')]
NARROW_SOURCE_IDS = ['SU-000874-P0024', 'SU-000874-P0050']


def configure_narrow(contract):
    global CONTRACT, SCOPE_ID, VOLUME_ID, UNIT_IDS, UNIT_PATHS, ALLOW, COUNTS
    global BASE_SUBJECT, FINAL_SUBJECT, ROLE_IDS, ROLE_PATHS, ROLE_SHA, ROLE_INPUT_PATHS, P_INPUT_SHA
    keys = {'format', 'formal_writer_task_id', 'head', 'pipeline_code', 'scope', 'counts',
            'base_subject_sha256', 'final_subject_sha256', 'roles', 'receipt_ids', 'created_at',
            'contexts', 'stage_notes', 'receipt_notes', 'approved_prestate', 'amendment'}
    need(type(contract) is dict and set(contract) == keys and
         contract['format'] == NARROW_CONTRACT_FORMAT, 'exact approved-narrow contract fields')
    need(contract['formal_writer_task_id'] == WRITER and type(contract['head']) is str and
         re.fullmatch('[0-9a-f]{40}', contract['head']), 'actual sole writer / exact HEAD')
    code = contract['pipeline_code']
    need(type(code) is dict and set(code) == {'scripts_tree', 'source_files', 'source_bytes'} and
         type(code['scripts_tree']) is str and re.fullmatch('[0-9a-f]{40}', code['scripts_tree']),
         'exact pipeline code identity')
    for name in ('source_files', 'source_bytes'):
        strict_count(code[name], name, positive=True)
    units = ['SU-%06d' % n for n in range(644, 875)]
    scope = {'scope_id': 'TR-V07', 'kind': 'volume', 'volume_id': 'V07', 'source_unit_ids': units}
    need(contract['scope'] == scope, 'only exact full governed TR-V07 scope is supported')
    counts = contract['counts']
    need(type(counts) is dict and counts == {'units': 231, 'paragraphs': 13152,
         'changed_en': 2, 'changed_unit_files': 1, 'present_segment_notes': 30,
         'missing_segment_notes': 13122, 'affected_paragraphs': 57} and
         all(type(v) is int for v in counts.values()), 'exact full / affected V07 counts')
    need(contract['base_subject_sha256'] == NARROW_BASE_SUBJECT and
         type(contract['final_subject_sha256']) is str and
         re.fullmatch('[0-9A-F]{64}', contract['final_subject_sha256']) and
         contract['final_subject_sha256'] != NARROW_BASE_SUBJECT, 'explicit old / successor subjects')
    roles = contract['roles']
    need(type(roles) is list and len(roles) == 3, 'three actual narrow P/C/A roles')
    for role in roles:
        need(type(role) is dict and set(role) == {'task_id', 'output_lock', 'input_lock'} and
             type(role['task_id']) is str and role['task_id'], 'exact actual narrow role')
        for name in ('output_lock', 'input_lock'):
            check_row(role[name])
            need(role[name]['path'].endswith('/' + name.replace('_', '-') + 's.json'),
                 'exact role lock address')
        need(Path(role['output_lock']['path']).parent == Path(role['input_lock']['path']).parent,
             'same role domain directory')
    need(len({r['task_id'] for r in roles}) == 3 and
         len({r['output_lock']['path'] for r in roles}) == 3 and
         not ({r['output_lock']['path'] for r in roles} & set(NARROW_ROLE_PATHS)),
         'three distinct actual tasks / new immutable outputs')
    ids = contract['receipt_ids']
    need(type(ids) is list and len(ids) == len(set(ids)) == 3 and
         all(type(x) is str and re.fullmatch(r'RCP-[0-9]{8}-[0-9]{4}', x) for x in ids) and
         not (set(ids) & set(NARROW_OLD_IDS)), 'three new distinct parent-allocated IDs')
    need(type(contract['contexts']) is list and len(contract['contexts']) == 3 and
         all(c in ('full-context', 'isolated-context', 'blind-review') for c in contract['contexts']) and
         contract['contexts'][2] == 'full-context', 'actual narrow contexts; final A reconciles full context')
    need(type(contract['created_at']) is str and
         re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z', contract['created_at']),
         'UTC receipt timestamp with seconds')
    datetime.fromisoformat(contract['created_at'].replace('Z', '+00:00'))
    for values in ([contract['stage_notes']], contract['receipt_notes']):
        need(type(values) is list and len(values) in (1, 3) and
             all(type(v) is str and v.strip() and not any(c in v for c in '\t\r\n') for v in values),
             'explicit single-line narrow notes')
    need(len(contract['receipt_notes']) == 3, 'three receipt notes')
    inherited = contract['approved_prestate']
    need(type(inherited) is dict and set(inherited) == {'commit', 'stage', 'receipt_ids',
         'roles', 'reception_manifest', 'qa_report'} and inherited['commit'] == NARROW_APPROVED_COMMIT and
         inherited['receipt_ids'] == NARROW_OLD_IDS and type(inherited['stage']) is dict and
         set(inherited['stage']) == STAGE_KEYS and inherited['stage']['status'] == 'approved',
         'exact original approved stage / commit / receipts')
    rows = inherited['roles']
    need(type(rows) is list and len(rows) == 3 and
         [r.get('path') for r in rows] == NARROW_ROLE_PATHS, 'exact inherited whole P/C/A roots')
    for row in rows + [inherited['reception_manifest'], inherited['qa_report']]:
        check_row(row)
    need(inherited['reception_manifest']['path'] == NARROW_RECEPTION and
         inherited['qa_report']['path'] == NARROW_QA and
         inherited['qa_report']['sha256'] == NARROW_QA_SHA, 'original retained whole reception / QA pins')
    amendment = contract['amendment']
    need(type(amendment) is dict and set(amendment) == {'source_unit_ids', 'changes'} and
         amendment['source_unit_ids'] == ['SU-000874'] and type(amendment['changes']) is list and
         len(amendment['changes']) == 2, 'only complete affected carrier SU874')
    seen = set()
    for change in amendment['changes']:
        need(type(change) is dict and set(change) == {'path', 'pointer', 'target', 'source_ids',
             'before_sha256', 'after_sha256'} and change['path'] == 'translation/en/units/SU-000874.json'
             and type(change['pointer']) is str and re.fullmatch(r'/segments/(0|[1-9][0-9]*)/en', change['pointer'])
             and type(change['source_ids']) is list and len(change['source_ids']) == 1 and
             change['source_ids'][0] in NARROW_SOURCE_IDS and change['source_ids'][0] not in seen and
             type(change['target']) is str and re.fullmatch(r'SU-000874-T[0-9]{4}', change['target']),
             'only exact two evidenced English source-bound addresses')
        seen.add(change['source_ids'][0])
        need(all(type(change[k]) is str and re.fullmatch('[0-9a-f]{64}', change[k])
                 for k in ('before_sha256', 'after_sha256')) and
             change['before_sha256'] != change['after_sha256'], 'exact changed English hashes')
    CONTRACT = copy.deepcopy(contract)
    SCOPE_ID, VOLUME_ID, UNIT_IDS = scope['scope_id'], scope['volume_id'], units
    UNIT_PATHS = ['translation/en/units/' + unit + '.json' for unit in units]
    ALLOW = {'translation/en/units/SU-000874.json', CONTROL, REGISTRY}
    COUNTS = dict(counts)
    BASE_SUBJECT, FINAL_SUBJECT = contract['base_subject_sha256'], contract['final_subject_sha256']
    ROLE_IDS = [r['task_id'] for r in roles]
    ROLE_PATHS = [r['output_lock']['path'] for r in roles]
    ROLE_INPUT_PATHS = [r['input_lock']['path'] for r in roles]
    ROLE_SHA = [r['output_lock']['sha256'].upper() for r in roles]
    P_INPUT_SHA = roles[0]['input_lock']['sha256'].upper()


def narrow_caller(args):
    need(args.formal_writer_task_id == WRITER, 'only the actual sole parent may prepare/apply an approved amendment')
    need(args.head == CONTRACT['head'] and args.created_at == CONTRACT['created_at'], 'exact narrow HEAD / timestamp')


def narrow_chain(p, governance, repo, registry, ids, stage, digest, *, selected=None):
    selected = ids if selected is None else selected
    report = governance.validate_selected_task_receipts(selected, registry, workspace_root=repo,
                                                        include_review_ancestors=False)
    need(report.get('valid') and set(report['validated_output_receipt_ids']) == set(selected),
         'selected narrow/inherited receipt validation failed: ' + '; '.join(report.get('errors', [])[:8]))
    artifact = p.validate_codex_artifact_receipts(stage, report, stage='M6', scope_id=SCOPE_ID,
        producer_required=True, review_required=True, acceptance_required=True,
        validate_references=True, subject_sha256=digest)
    need(artifact.get('valid') and artifact.get('receipt_chain_accepted'),
         'approved scope chain / subject rejected: ' + '; '.join(artifact.get('errors', [])[:8]))
    resolved = governance.resolve_accepted_receipt_scope(report, stage='M6', scope_id=SCOPE_ID,
                                                       subject_sha256=digest)
    need(resolved.get('valid'), 'not exactly one accepted scope adjudication')
    return report, artifact


def narrow_registry(p, old_raw, new_rows):
    """Keep creation order; old selected rows change only lifecycle and notes."""
    rows = list(csv.DictReader(io.StringIO(old_raw.decode()), delimiter='\t'))
    need(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, rows).encode() == old_raw,
         'exact receipt TSV roundtrip required')
    by_id = {row['receipt_id']: row for row in rows}
    need(len(by_id) == len(rows) and all(i in by_id for i in NARROW_OLD_IDS), 'unique old registry IDs')
    need([row['receipt_id'] for row in new_rows] == CONTRACT['receipt_ids'] and
         not (set(by_id) & set(CONTRACT['receipt_ids'])), 'new receipt IDs must never be reused')
    changed = copy.deepcopy(rows)
    for row in changed:
        if row['receipt_id'] in NARROW_OLD_IDS:
            index = NARROW_OLD_IDS.index(row['receipt_id'])
            need(row['status'] == ('accepted' if index == 2 else 'completed'), 'old chain already retired')
            row['status'] = 'superseded'
            row['notes'] = row['notes'] + ' Superseded by ' + CONTRACT['receipt_ids'][index] + ': ' + CONTRACT['stage_notes']
    result = p._tsv_rows_text(p.TASK_RECEIPT_HEADER, changed + new_rows).encode()
    narrow_registry_invariants(p, old_raw, result, new_rows)
    return result


def narrow_registry_invariants(p, old_raw, new_raw, new_rows):
    old = list(csv.DictReader(io.StringIO(old_raw.decode()), delimiter='\t'))
    new = list(csv.DictReader(io.StringIO(new_raw.decode()), delimiter='\t'))
    need(len(new) == len(old) + 3 and new[-3:] == new_rows and
         p._tsv_rows_text(p.TASK_RECEIPT_HEADER, new).encode() == new_raw, 'exact append-three registry shape')
    old_lines, new_lines = old_raw.splitlines(keepends=True), new_raw.splitlines(keepends=True)
    need(old_lines[0] == new_lines[0], 'registry header changed')
    for i, (before, after) in enumerate(zip(old, new)):
        if before['receipt_id'] not in NARROW_OLD_IDS:
            need(old_lines[i + 1] == new_lines[i + 1], 'unselected registry row bytes changed')
        else:
            restored = dict(after, status=before['status'], notes=before['notes'])
            index = NARROW_OLD_IDS.index(before['receipt_id'])
            expected_note = before['notes'] + ' Superseded by ' + CONTRACT['receipt_ids'][index] + ': ' + CONTRACT['stage_notes']
            need(restored == before and after['status'] == 'superseded' and after['notes'] == expected_note,
                 'old receipt immutable field / lifecycle changed')


def narrow_m4_authorized(snapshot, repo, p, governance):
    """Inherit the actual accepted M4 boundary at the approved Git revision.

    No corpus build, source scan, global gate replay, or fresh M4 literary claim.
    Same Git objects plus the current selected six receipts bind that inheritance.
    """
    gate = snapshot.doc('data/editorial/gate.json')
    need(gate['editorial_decisions'] and all(v is True for v in gate['editorial_decisions'].values()),
         'existing M4 gate is not accepted')
    paths = {'data/editorial/gate.json'}
    paths.update(row['path'] for group in gate['artifact_locks'].values() for row in group)
    for path in sorted(paths):
        prior = snapshot.git('rev-parse', NARROW_APPROVED_COMMIT + ':' + path).strip().decode()
        need(snapshot.ref(path) == prior, 'M4 inheritance differs from approved baseline: ' + path)
    specs = [('data/editorial/pilot-approval.json', 'approved', 'PROJECT-M4-PILOT'),
             ('data/editorial/style-freeze.json', 'frozen', 'PROJECT-M4-STYLE')]
    documents, selected = [], []
    for path, status, scope_id in specs:
        doc = snapshot.doc(path)
        need(doc['status'] == status, 'M4 control not approved/frozen')
        ids = [doc[field] for field in ('producer_receipt_id', 'review_receipt_id', 'adjudication_receipt_id')]
        selected.extend(ids)
        documents.append((path, doc, scope_id, ids))
    need(len(set(selected)) == 6, 'six distinct inherited M4 receipts')
    receipts = governance.validate_selected_task_receipts(selected, live(repo, REGISTRY), workspace_root=repo,
                                                        include_review_ancestors=False)
    need(receipts.get('valid'), 'current inherited M4 receipts rejected')
    prior_rows = {r['receipt_id']: r for r in csv.DictReader(io.StringIO(
        snapshot.git('show', NARROW_APPROVED_COMMIT + ':' + REGISTRY).decode()), delimiter='\t')}
    need(all({k: receipts['by_id'][i][k] for k in p.TASK_RECEIPT_HEADER} == prior_rows.get(i)
             for i in selected), 'inherited M4 receipt provenance changed since approval')
    outputs = []
    for path, doc, scope_id, ids in documents:
        errors = governance.validate_receipt_chain(receipts, producer_receipt_id=ids[0],
            review_receipt_id=ids[1], adjudication_receipt_id=ids[2], stage='M4', scope_id=scope_id,
            dossier_path=doc['dossier_path'], subject_sha256=p.governed_subject_sha256(doc))
        need(not errors, 'inherited M4 chain / governed subject rejected: ' + '; '.join(errors))
        for receipt_id in ids:
            output = receipts['by_id'][receipt_id]['output_path']
            outputs.append(output)
            need(snapshot.ref(output) == snapshot.git('rev-parse', NARROW_APPROVED_COMMIT + ':' + output).strip().decode(),
                 'M4 accepted output changed since approved baseline')
    return {'basis': NARROW_APPROVED_COMMIT, 'selected_receipt_ids': selected,
            'unchanged_gate_paths': sorted(paths), 'selected_output_paths': outputs,
            'scope': 'inherited-existing-M4-only'}


def narrow_prestate(snapshot, repo, p, governance):
    inherited = CONTRACT['approved_prestate']
    snapshot.git('merge-base', '--is-ancestor', NARROW_APPROVED_COMMIT, snapshot.commit)
    control = snapshot.doc(CONTROL)
    rows = [r for r in control['packages'] if r['scope_id'] == SCOPE_ID]
    need(len(rows) == 1 and rows[0]['m6'] == inherited['stage'], 'selected M6 is not the exact approved prestate')
    prior = js(snapshot.git('show', NARROW_APPROVED_COMMIT + ':' + CONTROL))
    need(next(r for r in prior['packages'] if r['scope_id'] == SCOPE_ID)['m6'] == inherited['stage'],
         'approved stage differs from original approved commit')
    for row in inherited['roles'] + [inherited['reception_manifest'], inherited['qa_report']]:
        verify_row(snapshot, repo, row)
    previous = snapshot.doc(NARROW_RECEPTION)
    old_qa = snapshot.doc(NARROW_QA)
    need(previous['format'] == FORMAT and previous['scope'] == CONTRACT['scope'] and
         previous['subject_sha256'] == BASE_SUBJECT and previous['receipt_ids'] == NARROW_OLD_IDS and
         previous['final_stage'] == inherited['stage'] and previous['qa_calls'] == 1 and
         previous['qa_report_sha256'] == NARROW_QA_SHA and old_qa['valid'] is True and
         old_qa['translation_files'] == 231 and old_qa['status_counts'] == {'approved': 231},
         'original full approved QA / scope / subject / chain mismatch')
    bases, identities = [], {}
    for path in UNIT_PATHS:
        raw = snapshot.read(path)
        need(snapshot.ref(path) == snapshot.git('rev-parse', NARROW_APPROVED_COMMIT + ':' + path).strip().decode(),
             'approved target Git identity changed: ' + path)
        need(previous['payloads'][path] == {'bytes': len(raw), 'sha256': sha(raw)},
             'approved target no longer equals original whole QA payload: ' + path)
        bases.append(js(raw))
        identities[path] = {'git_blob': snapshot.ref(path), 'bytes': len(raw), 'sha256': sha(raw)}
    unit_invariants(bases)
    need(all(doc['status'] == 'approved' for doc in bases) and
         subject(p, CONTRACT['scope'], bases) == BASE_SUBJECT, 'old approved target status / complete subject')
    old_raw = snapshot.read(REGISTRY)
    prior_rows = {r['receipt_id']: r for r in csv.DictReader(io.StringIO(
        snapshot.git('show', NARROW_APPROVED_COMMIT + ':' + REGISTRY).decode()), delimiter='\t')}
    current_rows = {r['receipt_id']: r for r in csv.DictReader(io.StringIO(old_raw.decode()), delimiter='\t')}
    need(all(current_rows.get(i) == prior_rows[i] for i in NARROW_OLD_IDS), 'old receipt provenance changed since approval')
    narrow_chain(p, governance, repo, live(repo, REGISTRY), NARROW_OLD_IDS, inherited['stage'], BASE_SUBJECT)
    m4 = narrow_m4_authorized(snapshot, repo, p, governance)
    return control, bases, identities, old_raw, m4


def narrow_roles(snapshot, repo, governance):
    roots = []
    for index, role in enumerate(CONTRACT['roles']):
        verify_row(snapshot, repo, role['output_lock'])
        verify_row(snapshot, repo, role['input_lock'])
        root = snapshot.doc(role['output_lock']['path'])
        governance.verify_handoff_files(root, kind='outputs', workspace_root=repo)
        outputs = root.get('outputs', root.get('files'))
        need(type(outputs) is list and sum(same_frozen_input_member(r, role['input_lock']) for r in outputs) == 1,
             'one exact current role input lock')
        need(root.get(('producer_task_id', 'counter_reviewer_task_id', 'adjudicator_task_id')[index]) == role['task_id'],
             'current actual narrow role identity changed')
        frozen = root.get('first_frozen_at_utc', root.get('frozen_at_utc'))
        need(type(frozen) is str, 'explicit actual role freeze time')
        frozen_at = datetime.fromisoformat(frozen.replace('Z', '+00:00'))
        need(frozen_at.tzinfo is not None and datetime.fromisoformat(CONTRACT['created_at'].replace('Z', '+00:00')) >= frozen_at,
             'receipt predates role freeze')
        roots.append(root)
    producer = roots[0]
    confirmation = producer.get('producer_confirmation')
    need(producer.get('frozen') is True and
         ((type(confirmation) is str and confirmation.strip()) or
          governance._matches_v07_narrow_confirmation(producer, ROLE_IDS[0])),
         'actual first-frozen narrow P confirmation required')
    digest = governance._parse_dossier_subject_sha256(json.dumps(producer, ensure_ascii=False),
        suffix='.json', expected_producer_task_id=ROLE_IDS[0])
    need(digest == FINAL_SUBJECT and producer.get('scope') == CONTRACT['scope'] and
         producer.get('current_installed_subject_sha256') == BASE_SUBJECT and
         type(producer.get('actual_read_scope')) is dict and
         producer['actual_read_scope'].get('changed_carrier_units') == CONTRACT['amendment']['source_unit_ids'] and
         producer['actual_read_scope'].get('changed_source_paragraph_ids') == NARROW_SOURCE_IDS and
         producer['actual_read_scope'].get('complete_affected_unit_bilingual_and_final_English_paragraphs') == 57 and
         producer['actual_read_scope'].get('other_full_volume_personal_reading') == 0,
         'new P must bind full governed subject and separately declare actual narrow read scope')
    inherited = CONTRACT['approved_prestate']
    members = list(snapshot_rows(snapshot.doc(ROLE_INPUT_PATHS[0])))
    for row in inherited['roles'] + [inherited['reception_manifest'], inherited['qa_report']]:
        need(any(same_frozen_input_member(member, row) for member in members),
             'new P must explicitly inherit exact old whole P/C/A / reception / QA')
    return roots


def snapshot_rows(value):
    # Same direct-manifest identity reader as the existing combined adapter.
    if type(value) is dict:
        if {'path', 'bytes', 'sha256'} <= set(value):
            yield value
        for child in value.values():
            yield from snapshot_rows(child)
    elif type(value) is list:
        for child in value:
            yield from snapshot_rows(child)


def narrow_source_scope(snapshot):
    """Reject expanded A target carriers BEFORE the combined adapter reads source."""
    inputs = snapshot.doc(ROLE_INPUT_PATHS[2])
    flat = 'complete_locked_P_C_chain' in inputs or 'target_inputs' in inputs
    need(not (flat and 'target_bases' in inputs), 'ambiguous A target carrier aliases')
    rows = inputs.get('target_inputs' if flat else 'target_bases')
    expected = ['translation/en/units/' + unit + '.json'
                for unit in CONTRACT['amendment']['source_unit_ids']]
    need(type(rows) is list and all(type(row) is dict for row in rows) and
         [row.get('path') for row in rows] == expected,
         'A target carriers must be exact affected units before any source range read')


def narrow_plan(plan, patches):
    paths = ['translation/en/units/' + unit + '.json' for unit in CONTRACT['amendment']['source_unit_ids']]
    need(plan['scope_units'] == paths and set(patches) == set(paths) and
         set(plan['role_ids']) == set(ROLE_IDS) and len(plan['components']) == 1 and
         same_row(plan['components'][0]['producer_output_lock'], CONTRACT['roles'][0]['output_lock']) and
         same_row(plan['components'][0]['counter_output_lock'], CONTRACT['roles'][1]['output_lock']),
         'A must contain exactly the narrow carriers and actual P/C/A component')
    expected = CONTRACT['amendment']['changes']
    fields = set(expected[0])
    actual = []
    for row in plan['changes']:
        need(row.get('field_kind') == 'en' and row.get('operation') == 'replace' and
             row.get('before_present') is True and row.get('after_present') is True,
             'only existing English replacements in approved amendment')
        actual.append({key: row.get(key) for key in fields})
    key = lambda row: (row['path'], row['pointer'])
    need(sorted(actual, key=key) == sorted(expected, key=key), 'A expanded / changed the exact amendment addresses or bytes')


def narrow_receipt_rows(p):
    rows = []
    for i in range(3):
        rows.append(dict(zip(p.TASK_RECEIPT_HEADER, [CONTRACT['receipt_ids'][i], ROLE_IDS[i],
            ('producer', 'counter-reviewer', 'adjudicator')[i], 'M6', SCOPE_ID,
            (P_INPUT_SHA, ROLE_SHA[0], ROLE_SHA[1])[i], ROLE_PATHS[i], ROLE_SHA[i],
            '' if i == 0 else CONTRACT['receipt_ids'][i - 1], CONTRACT['contexts'][i],
            'accepted' if i == 2 else 'completed', CONTRACT['created_at'], CONTRACT['receipt_notes'][i]], strict=True)))
    return rows


def narrow_stage():
    ids = CONTRACT['receipt_ids']
    return {'status': 'approved', 'producer_receipt_id': ids[0], 'review_receipt_id': ids[1],
            'adjudication_receipt_id': ids[2], 'dossier_path': ROLE_PATHS[0],
            'updated_at': CONTRACT['created_at'], 'notes': CONTRACT['stage_notes']}


def narrow_qa(qa):
    need(qa.get('valid') is True and qa['translation_files'] == 1 and
         qa['status_counts'] == {'approved': 1} and len(qa['files']) == 1 and
         [r['source_unit_id'] for r in qa['files']] == CONTRACT['amendment']['source_unit_ids'] and
         sum(r['source_paragraphs_total'] for r in qa['files']) == 57 and
         sum(r['source_paragraphs_covered'] for r in qa['files']) == 57 and
         all(r['complete_source_coverage'] and r['empty_english_segments'] == 0 and r['title_translated']
             for r in qa['files']), 'single complete approved affected-carrier QA failed')


def prepare_narrow(args, repo, out, modules):
    narrow_caller(args)
    need(not out.exists(), 'new narrow preparation directory only')
    b, combined, source, verify_pipeline = modules
    index = repo.parent / 'pinned-source-index-v2.json'
    snapshot = b.Snapshot(repo, args.head, index, INDEX_SHA)
    snapshot.unchanged_head()
    status_check(snapshot)
    need(verify_pipeline(snapshot) == CONTRACT['pipeline_code'], 'actual pipeline pin mismatch')
    p, governance = load_pipeline(repo)
    control, bases, identities, old_registry, m4 = narrow_prestate(snapshot, repo, p, governance)
    narrow_roles(snapshot, repo, governance)
    # Reject an expanded A before the adapter can request a wider source range.
    narrow_source_scope(snapshot)
    plan, patches = combined.prepare_combined_adjudication(snapshot, ROLE_PATHS[2], index, INDEX_SHA)
    narrow_plan(plan, patches)
    final = [js(patches.get(path, snapshot.read(path))) for path in UNIT_PATHS]
    unit_invariants(final)
    census(bases, final, plan['changes'], patches)
    need(all(doc['status'] == 'approved' for doc in final) and
         subject(p, CONTRACT['scope'], final) == FINAL_SUBJECT, 'complete new approved subject mismatch')
    selected = source.read(snapshot, index, INDEX_SHA, CONTRACT['amendment']['source_unit_ids'])
    need([row['source_unit_id'] for row in selected['units']] == CONTRACT['amendment']['source_unit_ids'] and
         all(row['volume_id'] == VOLUME_ID for row in selected['units']) and
         len(selected['paragraphs']) == 57, 'exact narrow source coverage')
    affected = [d for d in final if d['source_unit_id'] in CONTRACT['amendment']['source_unit_ids']]
    need([s['source_paragraph_ids'] for d in affected for s in d['segments']] ==
         [[r['paragraph_id']] for r in selected['paragraphs']], 'complete one-to-one affected paragraph order')
    status_rows = p._read_exact_tsv_rows(live(repo, STATUS), STATUS_HEADER, label='approved alignment')
    selected_rows = [r for r in status_rows if r['source_unit_id'] in UNIT_IDS]
    need(len(selected_rows) == COUNTS['units'] and {r['source_unit_id'] for r in selected_rows} == set(UNIT_IDS) and
         all(r['translation_status'] == 'approved' and r['volume_id'] == VOLUME_ID for r in selected_rows),
         'entire original scope alignment must already be approved')
    need(json_bytes(control, snapshot.read(CONTROL)) == snapshot.read(CONTROL),
         'work-package control must roundtrip byte-for-byte before scoped replacement')
    final_control = copy.deepcopy(control)
    stage = narrow_stage()
    next(r for r in final_control['packages'] if r['scope_id'] == SCOPE_ID)['m6'] = stage
    control_invariants(control, final_control, stage)
    receipt_rows = narrow_receipt_rows(p)
    registry = narrow_registry(p, old_registry, receipt_rows)
    guards = {}
    for row in plan['direct_inputs']:
        rel = row['path']
        guards[rel] = ({'kind': 'admitted', 'git_blob': snapshot.ref(rel), 'stat': stat_identity(live(repo, rel))}
                       if rel in snapshot.admitted or rel in snapshot.admission_guards else guard(snapshot, repo, rel))
    for rel in set(UNIT_PATHS + [STATUS, CONTROL, REGISTRY, NARROW_RECEPTION, NARROW_QA] + NARROW_ROLE_PATHS):
        guards[rel] = guard(snapshot, repo, rel)
    for rel in m4['selected_output_paths']:
        guards[rel] = guard(snapshot, repo, rel)
    for rel in m4['unchanged_gate_paths']:
        # Inherited Git objects, not a reread/hash of entire locked tables or source.
        guards.setdefault(rel, {'kind': 'admitted', 'git_blob': snapshot.ref(rel), 'stat': stat_identity(live(repo, rel))})
    index_record = {'bytes': index.stat().st_size, 'sha256': sha(index.read_bytes())}
    need(index_record == {'bytes': INDEX_BYTES, 'sha256': INDEX_SHA}, 'source index pin drift')
    outside(out, repo)
    out.mkdir(parents=True)
    targets = out / 'affected-approved-units'
    targets.mkdir()
    for path, raw in patches.items():
        (targets / Path(path).name).write_bytes(raw)
    selected_status = out / 'affected-approved-status.tsv'
    selected_status.write_text(p._tsv_rows_text(STATUS_HEADER, [r for r in selected_rows if
        r['source_unit_id'] in CONTRACT['amendment']['source_unit_ids']]), encoding='utf-8', newline='')
    candidate_registry = out / 'combined-receipts.tsv'
    candidate_registry.write_bytes(registry)
    report, artifact = narrow_chain(p, governance, repo, candidate_registry, CONTRACT['receipt_ids'], stage,
                                   FINAL_SUBJECT, selected=NARROW_OLD_IDS + CONTRACT['receipt_ids'])
    corpus = p.Corpus(volumes=[], units=[p.SourceUnit(**r) for r in selected['units']],
        paragraphs=[p.Paragraph(**r) for r in selected['paragraphs']], paratext_paragraphs=[], coverage={})
    # True is confined here: exact original approved prestate, unchanged accepted
    # M4, narrow final A, and the complete new receipt subject have all been checked.
    qa = p.validate_translation_units(corpus, translation_dir=targets, status_path=selected_status,
        pilot_entry_authorized=False, formal_entry_authorized=True, validation_only=True)
    (out / 'affected-approved-qa.json').write_bytes(json_bytes(qa))
    narrow_qa(qa)
    payloads = dict(patches)
    payloads.update({CONTROL: json_bytes(final_control, snapshot.read(CONTROL)), REGISTRY: registry})
    need(set(payloads) == ALLOW and len(payloads) == 3, 'only affected target / M6 stage / receipt registry payloads')
    payload_records = {}
    for rel, raw in sorted(payloads.items()):
        target = out / 'payloads' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        payload_records[rel] = {'bytes': len(raw), 'sha256': sha(raw)}
    (out / 'combined-plan.json').write_bytes(json_bytes(plan))
    (out / 'selected-artifact-check.json').write_bytes(json_bytes(artifact))
    (out / 'selected-receipt-check.json').write_bytes(json_bytes({'valid': report['valid'],
        'validated_output_receipt_ids': report['validated_output_receipt_ids'], 'errors': report.get('errors', [])}))
    check_guards(snapshot, repo, guards)
    snapshot.unchanged_head()
    status_check(snapshot)
    need(verify_pipeline(snapshot) == CONTRACT['pipeline_code'], 'pipeline changed during narrow preparation')
    manifest = {'format': NARROW_FORMAT, 'repo': str(repo), 'head': args.head,
        'formal_writer_task_id': WRITER, 'contract_sha256': args.contract_sha256,
        'script_sha256': sha(Path(__file__).read_bytes()), 'source_index': index_record,
        'pipeline_code': CONTRACT['pipeline_code'], 'subject_sha256': FINAL_SUBJECT,
        'base_subject_sha256': BASE_SUBJECT, 'scope': CONTRACT['scope'],
        'amendment': CONTRACT['amendment'], 'receipt_ids': CONTRACT['receipt_ids'],
        'retired_receipt_ids': NARROW_OLD_IDS, 'final_stage': stage, 'counts': COUNTS,
        'created_at': CONTRACT['created_at'], 'contexts': CONTRACT['contexts'],
        'payloads': payload_records, 'prestate_guards': guards,
        'official_before_sha256': sha(old_registry), 'old_approved_target_identities': identities,
        'inherited_m4': m4, 'inherited_whole_qa_sha256': NARROW_QA_SHA,
        'qa_calls': 1, 'qa_report_sha256': sha((out / 'affected-approved-qa.json').read_bytes()),
        'formal_installation': False}
    raw = json_bytes(manifest)
    (out / 'manifest.json').write_bytes(raw)
    print(json.dumps({'prepared': str(out), 'manifest_sha256': sha(raw), 'formal_installation': False,
                      'full_subject_units': 231, 'qa_units': 1, 'qa_paragraphs': 57, 'formal_payloads': 3}, indent=2))


def apply_narrow(args, repo, out, modules):
    narrow_caller(args)
    need(type(args.manifest_sha256) is str and re.fullmatch('[0-9a-fA-F]{64}', args.manifest_sha256),
         'reviewed explicit narrow manifest SHA required')
    raw = (out / 'manifest.json').read_bytes()
    need(sha(raw) == args.manifest_sha256.lower(), 'reviewed narrow manifest drift')
    m = js(raw)
    need(m['format'] == NARROW_FORMAT and m['repo'] == str(repo) and m['head'] == args.head and
         m['formal_writer_task_id'] == WRITER and m['contract_sha256'] == args.contract_sha256 and
         m['script_sha256'] == sha(Path(__file__).read_bytes()) and not m['formal_installation'] and
         m['pipeline_code'] == CONTRACT['pipeline_code'] and m['scope'] == CONTRACT['scope'] and
         m['amendment'] == CONTRACT['amendment'] and m['counts'] == COUNTS and
         m['receipt_ids'] == CONTRACT['receipt_ids'] and m['retired_receipt_ids'] == NARROW_OLD_IDS and
         m['final_stage'] == narrow_stage() and m['contexts'] == CONTRACT['contexts'] and
         m['created_at'] == CONTRACT['created_at'] and m['subject_sha256'] == FINAL_SUBJECT and
         m['base_subject_sha256'] == BASE_SUBJECT and m['inherited_whole_qa_sha256'] == NARROW_QA_SHA and
         set(m['payloads']) == ALLOW and m['qa_calls'] == 1, 'exact reviewed narrow preparation contract')
    qa_raw = (out / 'affected-approved-qa.json').read_bytes()
    need(sha(qa_raw) == m['qa_report_sha256'], 'prepared affected QA bytes changed')
    narrow_qa(js(qa_raw))
    b, _combined, source, verify_pipeline = modules
    index = repo.parent / 'pinned-source-index-v2.json'
    snapshot = b.Snapshot(repo, args.head, index, INDEX_SHA)
    snapshot.unchanged_head()
    status_check(snapshot)
    need(verify_pipeline(snapshot) == m['pipeline_code'], 'pipeline source differs from one-QA preparation')
    p, governance = load_pipeline(repo)
    control, bases, identities, old_registry, m4 = narrow_prestate(snapshot, repo, p, governance)
    need(sha(old_registry) == m['official_before_sha256'] and identities == m['old_approved_target_identities'] and
         m4 == m['inherited_m4'], 'approved preparation prestate drift')
    narrow_roles(snapshot, repo, governance)
    payloads = {}
    for rel, record in m['payloads'].items():
        path = live(out / 'payloads', rel)
        need(path.is_file(), 'missing narrow staged payload')
        data = path.read_bytes()
        need({'bytes': len(data), 'sha256': sha(data)} == record, 'prepared payload bytes changed: ' + rel)
        payloads[live(repo, rel)] = data
    staged_control = js(payloads[live(repo, CONTROL)])
    control_invariants(control, staged_control, m['final_stage'])
    narrow_registry_invariants(p, old_registry, payloads[live(repo, REGISTRY)], narrow_receipt_rows(p))
    final = [js(payloads.get(live(repo, path), snapshot.read(path))) for path in UNIT_PATHS]
    unit_invariants(final)
    # Recheck exact two prepared en edits without rerunning combined/source QA.
    changes = [{**row, 'field_kind': 'en', 'operation': 'replace', 'before_present': True, 'after_present': True}
               for row in CONTRACT['amendment']['changes']]
    target_patches = {rel: payloads[live(repo, rel)] for rel in ALLOW if rel not in (CONTROL, REGISTRY)}
    census(bases, final, changes, target_patches)
    need(all(d['status'] == 'approved' for d in final) and subject(p, CONTRACT['scope'], final) == FINAL_SUBJECT,
         'prepared approved complete subject changed')
    narrow_chain(p, governance, repo, out / 'payloads' / REGISTRY, m['receipt_ids'], m['final_stage'], FINAL_SUBJECT,
                 selected=NARROW_OLD_IDS + m['receipt_ids'])
    handoff = p._prepare_install_evidence_handoff(payloads, bindings=None)
    need(handoff is None, 'unexpected evidence alias handoff')
    check_guards(snapshot, repo, m['prestate_guards'])
    need({'bytes': index.stat().st_size, 'sha256': sha(index.read_bytes())} == m['source_index'], 'source index drift')
    source.read(snapshot, index, INDEX_SHA, CONTRACT['amendment']['source_unit_ids'])
    snapshot.unchanged_head()
    status_check(snapshot)
    need(verify_pipeline(snapshot) == m['pipeline_code'], 'pipeline changed before approved installation')

    def verify_exact_install():
        for path, expected in payloads.items():
            need(path.read_bytes() == expected, 'installed narrow payload differs: ' + str(path))
        control_invariants(control, js(live(repo, CONTROL).read_bytes()), m['final_stage'])
        narrow_registry_invariants(p, old_registry, live(repo, REGISTRY).read_bytes(), narrow_receipt_rows(p))
        narrow_chain(p, governance, repo, live(repo, REGISTRY), m['receipt_ids'], m['final_stage'], FINAL_SUBJECT,
                     selected=NARROW_OLD_IDS + m['receipt_ids'])
        check_guards(snapshot, repo, m['prestate_guards'], installed=True)
        need(sha(index.read_bytes()) == INDEX_SHA, 'source index changed during approved installation')
        source.read(snapshot, index, INDEX_SHA, CONTRACT['amendment']['source_unit_ids'])
        snapshot.unchanged_head()
        status_check(snapshot, installed=True)
        need(verify_pipeline(snapshot) == m['pipeline_code'], 'pipeline changed during approved installation')

    try:
        p._install_with_evidence_handoff(payloads, verify=verify_exact_install, handoff=handoff)
    except Exception:
        check_guards(snapshot, repo, m['prestate_guards'])
        snapshot.unchanged_head()
        status_check(snapshot)
        raise
    print(json.dumps({'installed': True, 'scope_id': SCOPE_ID, 'subject_sha256': FINAL_SUBJECT,
                      'receipt_ids': m['receipt_ids'], 'retired_receipt_ids': NARROW_OLD_IDS,
                      'qa_calls_during_apply': 0, 'formal_payloads': 3,
                      'installation_record': 'Separate record remains the sole parent responsibility.'}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['prepare', 'apply'], default='prepare')
    parser.add_argument('--repo', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--contract', required=True)
    parser.add_argument('--contract-sha256', required=True)
    parser.add_argument('--script-sha256', required=True)
    parser.add_argument('--formal-writer-task-id')
    parser.add_argument('--manifest-sha256')
    args = parser.parse_args()
    repo, out = Path(args.repo).resolve(), Path(args.out).absolute()
    outside(out, repo)
    need(sha(Path(__file__).read_bytes()) == args.script_sha256,
         'external reviewed helper source pin mismatch')
    contract_path = Path(args.contract).absolute()
    outside(contract_path, repo)
    raw = contract_path.read_bytes()
    need(sha(raw) == args.contract_sha256, 'external exact input contract pin mismatch')
    contract = js(raw)
    narrow = type(contract) is dict and contract.get("format") == NARROW_CONTRACT_FORMAT
    v08 = type(contract) is dict and contract.get("format") == V08_CONTRACT_FORMAT
    successor = type(contract) is dict and contract.get("format") == V08_SUCCESSOR_FORMAT
    (configure_narrow if narrow else configure_v08_successor if successor
     else configure_v08 if v08 else configure)(contract)
    args.head = CONTRACT['head']
    args.created_at = CONTRACT['created_at']
    modules = load_modules(repo)
    if narrow:
        (prepare_narrow if args.mode == 'prepare' else apply_narrow)(args, repo, out, modules)
    else:
        (prepare if args.mode == 'prepare' else apply)(args, repo, out, modules)


if __name__ == '__main__':
    main()
