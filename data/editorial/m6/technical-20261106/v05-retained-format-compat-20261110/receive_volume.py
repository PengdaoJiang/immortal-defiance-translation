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
WRITER = '/root/continue_m6_reading'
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


def configure(contract):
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
         and scope['kind'] == 'volume' and scope['volume_id'] in ('V02', 'V03', 'V05')
         and scope['scope_id'] == 'TR-' + scope['volume_id'], 'supported exact volume scope')
    units = scope['source_unit_ids']
    need(type(units) is list and units and all(type(x) is str and re.fullmatch('SU-[0-9]{6}', x)
         for x in units) and len(units) == len(set(units)), 'unique ordered scope IDs')
    numbers = [int(x[3:]) for x in units]
    need(numbers == list(range(numbers[0], numbers[-1] + 1)), 'continuous ordered whole-volume IDs')
    counts = contract['counts']
    count_keys = {'units', 'paragraphs', 'changed_en', 'changed_unit_files',
                  'present_segment_notes', 'missing_segment_notes', 'retained_installed_afters'}
    need(type(counts) is dict and set(counts) == count_keys, 'exact explicit count contract')
    for name, value in counts.items():
        strict_count(value, name, positive=name in ('units', 'paragraphs'))
    need(counts['units'] == len(units) and counts['paragraphs'] ==
         counts['present_segment_notes'] + counts['missing_segment_notes']
         and counts['changed_en'] <= counts['paragraphs']
         and counts['changed_unit_files'] <= counts['units']
         and (counts['changed_en'] == 0) == (counts['changed_unit_files'] == 0), 'count bounds')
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
        need(Path(role['output_lock']['path']).parent == Path(role['input_lock']['path']).parent,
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


def verify_retained_afters(snapshot, repo, bases, literary, changes, aroot):
    selection = CONTRACT['retained_selection']
    manifest = snapshot.doc(ROLE_INPUT_PATHS[selection['role_input_index']])
    rows = json_pointer(manifest, selection['pointer'])
    need(type(rows) is list and (rows or COUNTS['retained_installed_afters'] == 0),
         'explicit selected installed-after evidence list required')
    paths, seen, used_supersessions, joint_seen = [], set(), set(), set()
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


def unit_invariants(documents):
    need([d['source_unit_id'] for d in documents] == UNIT_IDS, 'ordered exact target IDs')
    segments = [s for d in documents for s in d['segments']]
    need(len(segments) == COUNTS['paragraphs'], 'exact whole-volume segment count')
    need(sum('notes' in s for s in segments) == COUNTS['present_segment_notes'],
         'segment note presence census changed')
    need(all('notes' in d for d in documents), 'complete unit notes must remain present')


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
    need(type(root) is dict and root.get('role') == 'actual whole-volume literary producer',
         'exact actual whole-volume P role required')
    candidate = governance._parse_dossier_subject_sha256(
        json.dumps(root, ensure_ascii=False, allow_nan=False), suffix='.json',
        expected_producer_task_id=expected_producer_task_id)
    need(candidate is not None, 'unknown/conflicting/unfrozen whole-volume P representation')
    nested = 'frozen_at_utc' in root
    frozen = root['frozen_at_utc' if nested else 'first_frozen_at_utc']
    current = (root['candidate']['current_installed_subject_sha256'] if nested
               else root['current_installed_subject_sha256'])
    return frozen, current, candidate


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
    producer_fields = producer_freeze_fields(roots[0], governance, ROLE_IDS[0])
    for i, (path, root) in enumerate(zip(ROLE_PATHS, roots)):
        verify_row(snapshot, repo, CONTRACT['roles'][i]['output_lock'])
        verify_row(snapshot, repo, CONTRACT['roles'][i]['input_lock'])
        governance.verify_handoff_files(root, kind='outputs', workspace_root=repo)
        outputs = root.get('outputs', root.get('files'))
        need(type(outputs) is list and sum(same_frozen_input_member(row, CONTRACT['roles'][i]['input_lock'])
             for row in outputs) == 1, 'one exact frozen role input lock required')
        frozen = datetime.fromisoformat((producer_fields[0] if i == 0
            else root['first_frozen_at_utc']).replace('Z', '+00:00'))
        need(frozen.tzinfo is not None and created >= frozen, 'receipt time predates role freeze')
    need([roots[0]['producer_task_id'], roots[1]['counter_reviewer_task_id'],
          roots[2]['adjudicator_task_id']] == ROLE_IDS, 'actual distinct P/C/A identities changed')
    c_input = snapshot.doc(ROLE_INPUT_PATHS[1])
    a_input = snapshot.doc(ROLE_INPUT_PATHS[2])
    scope = CONTRACT['scope']
    need(roots[0]['scope'] == c_input['scope'] == a_input['scope'] == scope,
         'P/C/A exact ordered scope disagreement')
    for root in roots:
        if 'scope' in root:
            need(root['scope'] == scope, 'role root scope disagrees')
    need(producer_fields[1] == BASE_SUBJECT and producer_fields[2] == FINAL_SUBJECT,
         'whole-volume P exact current/candidate literary subject pins')
    plan, en_patches = combined.prepare_combined_adjudication(
        snapshot, ROLE_PATHS[2], index_path, INDEX_SHA)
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
    unit_invariants(bases)
    unit_invariants(literary)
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
    for rel in sorted(ALLOW | set(retained_paths)):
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
    staged_docs = [js(payloads[live(repo, rel)]) for rel in UNIT_PATHS]
    unit_invariants(staged_docs)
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
        unit_invariants(installed_docs)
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
    configure(js(raw))
    args.head = CONTRACT['head']
    args.created_at = CONTRACT['created_at']
    modules = load_modules(repo)
    (prepare if args.mode == 'prepare' else apply)(args, repo, out, modules)


if __name__ == '__main__':
    main()
