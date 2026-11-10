"""Bounded mechanical reception of one explicitly mapped, real completed M6 slice.

Default check mode never writes the project. Only the named parent may invoke
install, after the actual A and authenticated entry.py prepare have completed.
This helper does not create literary judgments, stage, commit or touch native.
"""
import argparse
import copy
import datetime
import hashlib
import json
import math
import pathlib
import re
import subprocess
import sys

ARTIFACT_HOME = pathlib.Path(__file__).resolve().parent
HOME = ARTIFACT_HOME.parent
REPO = HOME / 'latest-main'


def require_fresh_external_pycache():
    """Fail before project imports; -B alone can still read old cached code.

    The externally chosen prefix must never exist throughout this process.
    No cache is created/deleted and no global/interpreter setting is changed.
    """
    prefix = sys._xoptions.get('pycache_prefix')
    if not (sys.flags.dont_write_bytecode == 1 and sys.dont_write_bytecode is True
            and '-B' in sys.orig_argv and type(prefix) is str and prefix
            and sys.pycache_prefix == prefix):
        raise RuntimeError('launch requires python -B -X pycache_prefix=ABSOLUTE_FRESH_EXTERNAL_PREFIX before all project imports')
    candidate = pathlib.Path(prefix)
    if (not candidate.is_absolute() or candidate != candidate.resolve()
            or candidate.is_relative_to(REPO.resolve())
            or candidate.exists() or candidate.is_symlink()
            or any(parent.is_symlink() for parent in candidate.parents)):
        raise RuntimeError('pycache_prefix must be an absolute normalized never-existing external path without symlink ancestors')
    return prefix


LAUNCH_PYCACHE_PREFIX = require_fresh_external_pycache()

sys.path.insert(0, str(REPO / 'scripts/optimized_translation'))
import mainline_bridge as b
import combined_adjudication as combined
from entry import verify_pipeline

OUTLET = '/root/advance_translation_m6'
INDEX_SHA = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
CONTINUATION = 'docs/workflow/continuation-20260919.md'
SUMMARY = re.compile(r'^本轮本地累计(?P<units>[0-9]+)单元、(?P<paragraphs>[0-9]+)源段(?P<middle>[^\n]*?)按全书120697源段计落稿覆盖(?P<percent>[0-9]+\.[0-9]+)%；实际(?P<en_changes>[0-9]+)处en改动、(?P<notes_additions>[0-9]+)处完整notes新增。', re.M)
SLICES = {
    'v02-117-125': {'volume': 'v02', 'first': 117, 'last': 125, 'previous': 116},
    'v03-181-185': {'volume': 'v03', 'first': 181, 'last': 185, 'previous': 180},
    'v04-217-224': {'volume': 'v04', 'first': 217, 'last': 224, 'previous': 216},
    'v04-225-240': {'volume': 'v04', 'first': 225, 'last': 240, 'previous': 224},
    'v05-436-451': {'volume': 'v05', 'first': 436, 'last': 451, 'previous': 435},
    'v06-474-489': {'volume': 'v06', 'first': 474, 'last': 489, 'previous': 473},
    'v04-241-256': {'volume': 'v04', 'first': 241, 'last': 256, 'previous': 240},
    'v05-452-457': {'volume': 'v05', 'first': 452, 'last': 457, 'previous': 451},
    'v06-490-505': {'volume': 'v06', 'first': 490, 'last': 505, 'previous': 489},
    'v04-257-272': {'volume': 'v04', 'first': 257, 'last': 272, 'previous': 256},
    'v06-522-537': {'volume': 'v06', 'first': 522, 'last': 537, 'previous': 521},
    'v06-506-521': {'volume': 'v06', 'first': 506, 'last': 521, 'previous': 505},
    'v07-660-675': {'volume': 'v07', 'first': 660, 'last': 675, 'previous': 659},
    'v04-273-288': {'volume': 'v04', 'first': 273, 'last': 288, 'previous': 272},
    'v07-676-691': {'volume': 'v07', 'first': 676, 'last': 691, 'previous': 675},
    'v08-891-906': {'volume': 'v08', 'first': 891, 'last': 906, 'previous': 890},
    'v08-907-922': {'volume': 'v08', 'first': 907, 'last': 922, 'previous': 906},
    'v04-289-304': {'volume': 'v04', 'first': 289, 'last': 304, 'previous': 288},
    'v06-538-553': {'volume': 'v06', 'first': 538, 'last': 553, 'previous': 537},
    'v07-692-707': {'volume': 'v07', 'first': 692, 'last': 707, 'previous': 691},
    'v09-1131-1146': {'volume': 'v09', 'first': 1131, 'last': 1146, 'previous': 1130},
    'v04-305-320': {'volume': 'v04', 'first': 305, 'last': 320, 'previous': 304},
    'v08-923-938': {'volume': 'v08', 'first': 923, 'last': 938, 'previous': 922},
    'v06-554-569': {'volume': 'v06', 'first': 554, 'last': 569, 'previous': 553},
    'v07-708-723': {'volume': 'v07', 'first': 708, 'last': 723, 'previous': 707},
    'v09-1147-1162': {'volume': 'v09', 'first': 1147, 'last': 1162, 'previous': 1146},
    'v04-321-336': {'volume': 'v04', 'first': 321, 'last': 336, 'previous': 320},
    'v06-570-585': {'volume': 'v06', 'first': 570, 'last': 585, 'previous': 569},
    'v07-724-739': {'volume': 'v07', 'first': 724, 'last': 739, 'previous': 723},
    'v08-939-954': {'volume': 'v08', 'first': 939, 'last': 954, 'previous': 938},
}
COUNT_KEYS = ('units', 'paragraphs', 'en_changes', 'notes_additions')
PROTECTED = (
    '仙逆.txt', 'data/editorial/patches.json', 'data/source/history',
    'data/alignment/status.tsv', 'data/editorial/translation-work-packages.json',
    'data/editorial/m5-full-draft-snapshot.json', 'data/editorial/history/M5-full-draft.zip',
    'data/editorial/full-draft-approval.json', 'data/editorial/bilingual-edit-approval.json',
    'data/governance/task-receipts.tsv', 'translation/en/metadata.json',
    'data/editorial/m6/metadata', 'scripts', 'schemas',
)


def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args], env=b.safe_git_env(), stderr=subprocess.PIPE).decode().strip()


def pinned(path, digest):
    b.need(type(digest) is str and re.fullmatch(r'[0-9a-f]{64}', digest), 'external lowercase SHA256 required')
    raw = pathlib.Path(path).read_bytes()
    b.need(b.sha(raw) == digest, 'externally pinned file changed: ' + str(path))
    return raw, b.strict_json(raw)


def identity(raw):
    return {'bytes': len(raw), 'sha256': b.sha(raw), 'git_blob': hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest()}


def scope_for(name):
    b.need(name in SLICES, 'only explicitly mapped M6 slices are supported')
    selected = SLICES[name]
    return ['translation/en/units/SU-%06d.json' % number for number in range(selected['first'], selected['last'] + 1)]


def addresses(name):
    row = SLICES[name]
    return ('data/editorial/m6/%s/installation-%03d-%03d-continuation-20261110.md' % (row['volume'], row['first'], row['last']),
            'data/editorial/m6/technical-20261106/%s-reception-20261110' % name)


def strict_count(value, label, *, positive=False):
    b.need(type(value) is int and value >= (1 if positive else 0), 'strict integer count: ' + label)


def check_scope_input(snapshot, selected, contract, final_a_lock):
    required = {'format', 'base_commit', 'slice', 'scope_units', 'scope_paragraphs',
                'en_changes', 'changed_unit_files', 'preserved_missing_segment_notes',
                'preserved_present_segment_notes', 'notes_additions', 'scope_previously_counted',
                'final_a_lock', 'role_ids'}
    if selected in ('v06-522-537', 'v08-907-922', 'v07-692-707'): required.add('title_changes')
    if selected in ('v08-907-922', 'v09-1131-1146', 'v09-1147-1162'): required.add('accepted_note_additions')
    b.need(type(contract) is dict and set(contract) == required, 'exact explicit actual-scope input contract')
    b.need(contract['format'] == 'm6-next-slice-reception-scope/v1' and contract['base_commit'] == snapshot.commit and contract['slice'] == selected, 'current actual-scope selection')
    b.need(contract['scope_units'] == scope_for(selected) and contract['scope_previously_counted'] is False, 'exact assigned uncounted ordered slice scope')
    for key in ('scope_paragraphs', 'en_changes', 'changed_unit_files', 'preserved_missing_segment_notes', 'preserved_present_segment_notes', 'notes_additions'):
        strict_count(contract[key], key, positive=key == 'scope_paragraphs')
    b.need(contract['changed_unit_files'] <= len(scope_for(selected)), 'bounded content reception')
    if selected == 'v08-907-922':
        b.need(contract['notes_additions'] == 1 and contract['accepted_note_additions'] == [{'path': 'translation/en/units/SU-000914.json', 'pointer': '/segments/53/notes'}], 'only explicitly selected complete V08 SU914 P54 missing-note addition')
    elif selected == 'v09-1131-1146':
        b.need(contract['notes_additions'] == 2 and contract['accepted_note_additions'] == [{'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/18/notes'}, {'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/38/notes'}], 'only explicitly selected complete V09 SU1141 P19 and P39 missing-note additions')
    elif selected == 'v09-1147-1162':
        b.need(contract['en_changes'] == 0 and contract['notes_additions'] == 3 and contract['accepted_note_additions'] == [{'path': 'translation/en/units/SU-001147.json', 'pointer': '/segments/48/notes'}, {'path': 'translation/en/units/SU-001148.json', 'pointer': '/segments/13/notes'}, {'path': 'translation/en/units/SU-001160.json', 'pointer': '/segments/24/notes'}], 'only explicitly selected complete V09 SU1147 P49, SU1148 P14 and SU1160 P25 missing-note additions; no en changes')
    else:
        b.need(contract['notes_additions'] == 0, 'complete notes preserved in old scopes')
    if selected in ('v06-522-537', 'v08-907-922', 'v07-692-707'):
        b.need(type(contract['title_changes']) is int and contract['title_changes'] == 1, 'exact complete body-plus-one-title candidate required')
    row = contract['final_a_lock']
    b.need(type(row) is dict and set(row) == {'commit', 'path', 'bytes', 'sha256', 'git_blob'} and row['commit'] == snapshot.commit and row['path'] == b.safe_path(final_a_lock), 'externally selected exact current final A root')
    strict_count(row['bytes'], 'final A bytes', positive=True)
    b.need(type(row['sha256']) is str and re.fullmatch(r'[0-9a-f]{64}', row['sha256']) and type(row['git_blob']) is str and b.OID.fullmatch(row['git_blob']), 'exact final A content identity')
    snapshot.verify(row)
    b.need(snapshot.evidence(row['path']) == row, 'complete current final A evidence correspondence')
    roles = contract['role_ids']
    b.need(type(roles) is list and len(roles) >= 3 and all(type(role) is str and role for role in roles) and len(roles) == len(set(roles)), 'explicit actual distinct role identity list')


def census(before, after, changes, scope_contract):
    """Inverse every field; only selected V08/V09 permit one full missing-note add."""
    scope = scope_contract['scope_units']
    b.need(list(before) == scope and list(after) == scope, 'exact ordered selected-unit census scope')
    b.need(type(changes) is list, 'explicit accepted operation list')
    expected = {}
    selected_notes = scope_contract.get('accepted_note_additions', [])
    b.need(type(selected_notes) is list, 'explicit note-addition selection list')
    if selected_notes or scope_contract.get('notes_additions', 0) or scope_contract.get('slice') == 'v09-1147-1162':
        if scope_contract.get('slice') == 'v09-1131-1146':
            b.need(scope == scope_for('v09-1131-1146') and scope_contract.get('notes_additions') == 2 and selected_notes == [{'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/18/notes'}, {'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/38/notes'}], 'only exact explicitly selected V09 P19 and P39 note scope')
        elif scope_contract.get('slice') == 'v09-1147-1162':
            b.need(scope == scope_for('v09-1147-1162') and scope_contract.get('en_changes') == 0 and 'title_changes' not in scope_contract and scope_contract.get('notes_additions') == 3 and selected_notes == [{'path': 'translation/en/units/SU-001147.json', 'pointer': '/segments/48/notes'}, {'path': 'translation/en/units/SU-001148.json', 'pointer': '/segments/13/notes'}, {'path': 'translation/en/units/SU-001160.json', 'pointer': '/segments/24/notes'}], 'only exact explicitly selected V09 SU1147 P49, SU1148 P14 and SU1160 P25 note scope; no en/title changes')
        else:
            b.need(scope_contract.get('slice') == 'v08-907-922' and scope == scope_for('v08-907-922') and scope_contract.get('notes_additions') == 1 and selected_notes == [{'path': 'translation/en/units/SU-000914.json', 'pointer': '/segments/53/notes'}], 'only exact explicitly selected V08 note scope')
    for row in changes:
        b.need(type(row) is dict and row.get('field_kind') in ('en', 'chapter_title_en', 'notes'), 'only accepted exact content operations')
        key = (row.get('path'), row.get('pointer'))
        is_title = row['field_kind'] == 'chapter_title_en'
        is_note = row['field_kind'] == 'notes'
        if is_title and scope_contract.get('slice') == 'v07-692-707':
            b.need(scope == scope_for('v07-692-707') and key == ('translation/en/units/SU-000704.json', '/chapter_title_en'), 'only exact explicitly selected V07 SU704 title')
        if is_note:
            b.need(row.get('operation') == 'add' and row.get('before_present') is False and row.get('after_present') is True and row.get('before_sha256') is None and {'path': key[0], 'pointer': key[1]} in selected_notes, 'only exact selected missing-to-full-note addition')
        else:
            b.need(row.get('operation') == 'replace' and row.get('before_present') is True and row.get('after_present') is True, 'exact en/title replacement presence')
        b.need(key not in expected and key[0] in scope and type(key[1]) is str and ((is_title and key[1] == '/chapter_title_en' and scope_contract.get('title_changes') == 1) or (is_note and re.fullmatch(r'/segments/(0|[1-9][0-9]*)/notes', key[1])) or (row['field_kind'] == 'en' and re.fullmatch(r'/segments/(0|[1-9][0-9]*)/en', key[1]))), 'unique scoped accepted content pointer')
        expected[key] = row
    actual = set()
    paragraphs = missing = present = title_changes = notes_additions = 0
    changed_files = set()
    for path, old in before.items():
        new = after[path]
        b.need(type(old) is dict and type(new) is dict and type(old.get('segments')) is list and type(new.get('segments')) is list and len(old['segments']) == len(new['segments']), 'unchanged complete segment array')
        reverse = copy.deepcopy(new)
        paragraphs += len(old['segments'])
        b.need(('chapter_title_en' in old) == ('chapter_title_en' in new), 'title presence unchanged')
        if old.get('chapter_title_en') != new.get('chapter_title_en'):
            key = (path, '/chapter_title_en')
            b.need(key in expected and type(old['chapter_title_en']) is str and type(new['chapter_title_en']) is str and b.sha(old['chapter_title_en'].encode()) == expected[key].get('before_sha256') and b.sha(new['chapter_title_en'].encode()) == expected[key].get('after_sha256'), 'exact selected complete title before/after identities')
            actual.add(key); changed_files.add(path); title_changes += 1
            reverse['chapter_title_en'] = old['chapter_title_en']
        for index, (left, right) in enumerate(zip(old['segments'], new['segments'])):
            b.need(type(left) is dict and type(right) is dict and type(left.get('en')) is str and type(right.get('en')) is str, 'exact English paragraph strings')
            note_key = (path, '/segments/%d/notes' % index)
            if 'notes' not in left and 'notes' in right:
                b.need(note_key in expected and expected[note_key]['field_kind'] == 'notes' and type(right['notes']) is str and bool(right['notes'].strip()) and b.sha(right['notes'].encode()) == expected[note_key].get('after_sha256'), 'exact selected complete new note identity; no empty/null substitute')
                actual.add(note_key); changed_files.add(path); notes_additions += 1
                del reverse['segments'][index]['notes']
            else:
                b.need(('notes' in left) == ('notes' in right) and ('notes' not in left or b.canonical(left['notes']) == b.canonical(right['notes'])), 'all unselected complete segment notes and missing/null/empty presence unchanged')
                if 'notes' in left: present += 1
                else: missing += 1
            if left['en'] != right['en']:
                key = (path, '/segments/%d/en' % index)
                b.need(key in expected and expected[key]['field_kind'] == 'en' and b.sha(left['en'].encode()) == expected[key].get('before_sha256') and b.sha(right['en'].encode()) == expected[key].get('after_sha256'), 'exact selected complete English before/after identities')
                actual.add(key)
                changed_files.add(path)
                reverse['segments'][index]['en'] = left['en']
        b.need(b.canonical(reverse) == b.canonical(old), 'entire unit preserved except exact accepted en/title/note addition: unselected full notes/source/TIDs/presentation/status')
        b.need(old.get('status') == new.get('status') == 'draft', 'no status promotion')
    b.need(actual == set(expected), 'all and only the exact accepted operation pointers')
    found = {'scope_paragraphs': paragraphs, 'en_changes': len(actual) - title_changes - notes_additions, 'changed_unit_files': len(changed_files),
             'preserved_missing_segment_notes': missing, 'preserved_present_segment_notes': present, 'notes_additions': notes_additions}
    if 'title_changes' in scope_contract: found['title_changes'] = title_changes
    else: b.need(title_changes == 0, 'no title edits in en-only scope')
    for key, value in found.items():
        strict_count(scope_contract.get(key), key)
        b.need(scope_contract[key] == value, 'actual-scope count mismatch: ' + key)
    b.need(missing + present + notes_additions == paragraphs, 'whole-scope notes census including only selected additions')
    preserved = 'unselected_unit_titles_and_notes_source_bindings_presentation_draft_status_preserved' if notes_additions else ('unselected_unit_titles_full_notes_source_bindings_presentation_draft_status_preserved' if title_changes else 'unit_titles_full_notes_source_bindings_presentation_draft_status_preserved')
    return {**found, 'scope_units': len(scope), 'unchanged_en_paragraphs': paragraphs - found['en_changes'], preserved: True}


def validate_qa(qa, scope_contract, before):
    b.need(type(qa) is dict and qa.get('valid') is True and qa.get('new_approval') is False and qa.get('validation_only') is True and qa.get('production_authorized') is False and qa.get('entry_authorized') is False and qa.get('errors') == [] and qa.get('warnings') == [], 'completed scoped validation-only QA flags')
    paragraph_operations = scope_contract['en_changes'] + scope_contract['notes_additions']
    for key, expected in [('calls', 1), ('translation_files', len(before)), ('candidate_source_anchors_checked', paragraph_operations + scope_contract.get('title_changes', 0))]:
        strict_count(qa.get(key), key)
        b.need(qa[key] == expected, 'exact QA count: ' + key)
    if scope_contract.get('title_changes', 0):
        b.need(type(qa.get('candidate_paragraph_anchors_checked')) is int and qa['candidate_paragraph_anchors_checked'] == paragraph_operations and type(qa.get('candidate_title_anchors_checked')) is int and qa['candidate_title_anchors_checked'] == scope_contract['title_changes'], 'separate exact paragraph-operation/title QA anchor counts')
    for key in ('source_selected_bytes', 'source_index_bytes'):
        strict_count(qa.get(key), key, positive=True)
    counts = qa.get('status_counts')
    b.need(type(counts) is dict and set(counts) == {'draft'}, 'exact draft status counts')
    strict_count(counts['draft'], 'status_counts/draft')
    b.need(counts['draft'] == len(before), 'all selected draft files in QA')
    ids = [pathlib.PurePosixPath(path).stem for path in before]
    files = qa.get('files')
    b.need(qa.get('scope_units') == ids and type(files) is list and len(files) == len(ids) and all(type(row) is dict for row in files), 'exact QA file scope')
    b.need([row.get('source_unit_id') for row in files] == ids, 'exact ordered QA file identities')
    for path, row in zip(before, files):
        for key in ('segments', 'source_paragraphs_covered', 'source_paragraphs_total', 'nonempty_english_segments', 'empty_english_segments'):
            strict_count(row.get(key), 'files/' + key)
        b.need(row.get('status') == 'draft' and row.get('complete_source_coverage') is True and row.get('title_translated') is True, 'complete draft file QA flags')
        b.need(row['empty_english_segments'] == 0 and row['segments'] > 0 and row['nonempty_english_segments'] == row['source_paragraphs_covered'] == row['source_paragraphs_total'] == row['segments'] == len(before[path]['segments']), 'complete exact nonempty per-unit QA census')
    b.need(sum(row['segments'] for row in files) == scope_contract['scope_paragraphs'], 'exact complete actual-scope paragraphs in QA')


def checked_totals(snapshot, totals, continuation_raw, selected, proof):
    required = {'format', 'base_commit', *COUNT_KEYS, 'continuation_evidence'}
    b.need(type(totals) is dict and set(totals) == required and totals['format'] == 'm6-next-slice-reception-totals/v1' and totals['base_commit'] == snapshot.commit, 'exact current externally pinned totals contract')
    for key in COUNT_KEYS: strict_count(totals[key], key)
    row = totals['continuation_evidence']
    b.need(type(row) is dict and row.get('path') == CONTINUATION, 'current single primary summary evidence')
    snapshot.verify(row)
    b.need(snapshot.read(CONTINUATION) == continuation_raw, 'current continuation bytes')
    text = continuation_raw.decode('utf-8')
    matches = list(SUMMARY.finditer(text))
    b.need(len(matches) == 1, 'one authoritative current cumulative summary')
    match = matches[0]
    for key in COUNT_KEYS: b.need(int(match[key]) == totals[key], 'current summary mismatch: ' + key)
    b.need(match['percent'] == '%.2f' % (100 * totals['paragraphs'] / 120697), 'current summary coverage percentage')
    item = SLICES[selected]
    old_marker = 'V%s已装至%d' % (item['volume'][1:], item['previous'])
    new_marker = 'V%s已装至%d' % (item['volume'][1:], item['last'])
    old_boundary = re.compile(re.escape(old_marker) + r'(?![0-9])')
    new_boundary = re.compile(re.escape(new_marker) + r'(?![0-9])')
    b.need(len(old_boundary.findall(text)) == 1 and not new_boundary.search(text), 'current exact rolling boundary confirms this scope is not already installed/counted')
    after = {key: totals[key] + amount for key, amount in [('units', proof['scope_units']), ('paragraphs', proof['scope_paragraphs']), ('en_changes', proof['en_changes']), ('notes_additions', proof['notes_additions'])]}
    b.need(after['units'] <= 2079 and after['paragraphs'] <= 120697, 'bounded full-book coverage totals')
    prefix = '本轮本地累计%d单元、%d源段%s按全书120697源段计落稿覆盖%.2f%%；实际%d处en改动、%d处完整notes新增。' % (after['units'], after['paragraphs'], match['middle'], 100 * after['paragraphs'] / 120697, after['en_changes'], after['notes_additions'])
    updated = text[:match.start()] + prefix + text[match.end():]
    # Boundary only: V04's following clause carries accepted presentation
    # limits. Never consume it or any unrelated/unknown current dispatch text.
    # The sole parent synchronizes stale P/C dispatch prose before its commit.
    updated, replaced = old_boundary.subn(new_marker, updated)
    b.need(replaced == 1, 'one exact selected current rolling boundary updated')
    return after, updated


def semantic_plan(plan):
    """Only observation timings/cache read counts vary on an identical rebind."""
    value = copy.deepcopy(plan)
    strict_count(value.get('read_bytes'), 'plan/read_bytes')
    duration = value.get('prepare_seconds')
    b.need(type(duration) in (int, float) and math.isfinite(duration) and duration >= 0, 'finite nonnegative plan preparation duration')
    del value['read_bytes']; del value['prepare_seconds']
    return b.canonical(value)


def plain_target(path):
    candidate = REPO / b.safe_path(path)
    b.need(all(not parent.is_symlink() for parent in [candidate, *candidate.parents] if parent != REPO.parent), 'no symlink in formal destination path')
    return candidate


def preflight(args):
    b.need(require_fresh_external_pycache() == LAUNCH_PYCACHE_PREFIX, 'same never-existing launch pycache prefix')
    b.need(args.formal_outlet == OUTLET, 'only actual assigned sole parent outlet')
    b.need(type(args.expected_head) is str and b.OID.fullmatch(args.expected_head), 'exact expected HEAD')
    b.need(git('rev-parse', 'HEAD') == args.expected_head, 'stale formal HEAD; reprepare from current exact commit')
    b.need(not git('diff', '--name-only') and not git('diff', '--cached', '--name-only'), 'clean tracked/index prestate')
    scope = scope_for(args.slice)
    installation, technical = addresses(args.slice)
    output = pathlib.Path(args.output).resolve(); folder = pathlib.Path(args.prepared).resolve()
    b.need(not output.exists() and not output.is_relative_to(REPO), 'fresh external operation output only')
    b.need(not folder.is_relative_to(REPO), 'authenticated preparation must be external to formal project')
    b.need(not plain_target(installation).exists() and not plain_target(technical).exists(), 'new scope installation/evidence addresses; inspect prior outcome first')
    s = b.Snapshot(REPO, args.expected_head, HOME / 'pinned-source-index-v2.json', INDEX_SHA)
    prepared_raw, prepared = pinned(folder / 'PREPARED.json', args.prepared_sha256)
    qa_raw, qa = pinned(folder / 'QA.json', args.qa_sha256)
    plan_raw, plan = pinned(folder / 'plan-1.json', args.plan_sha256)
    scope_raw, contract = pinned(args.scope_input, args.scope_sha256)
    totals_raw, totals = pinned(args.totals, args.totals_sha256)
    check_scope_input(s, args.slice, contract, args.final_a_lock)
    b.need(type(prepared) is dict and prepared.get('base_commit') == s.commit and prepared.get('plan_sha256') == [args.plan_sha256] and prepared.get('qa_sha256') == args.qa_sha256, 'exact one completed slice plan and QA, never force batching')
    b.need(prepared.get('published') is False and prepared.get('literary_approval_added') is False and prepared.get('formal_writer_required') is True and prepared.get('approval_from_existing_domain_originals_only') is True, 'prepared-only existing-domain authority')
    b.need(prepared.get('source_index_sha256') == INDEX_SHA and b.canonical(prepared.get('pipeline_code')) == b.canonical(verify_pipeline(s)), 'same authenticated source index and actual complete pipeline code')
    b.need(type(plan) is dict and plan.get('format') == 'exact-existing-combined-adjudication-plan/v1' and plan.get('scope_units') == scope and plan.get('new_approval') is False and plan.get('formal_installation') is False and plan.get('recursive_history_revalidation') is False and plan.get('native_pending_resolution') is False, 'exact bounded existing combined-A plan')
    b.need(b.canonical(plan) == plan_raw, 'exact canonical entry plan bytes')
    b.recheck_plan(s, plan, args.plan_sha256)
    b.need(plan.get('adjudication') == contract['final_a_lock'] and plan.get('role_ids') == contract['role_ids'], 'externally selected actual final A and exact real roles')
    rebound, expected_payloads = combined.prepare_combined_adjudication(s, args.final_a_lock, HOME / 'pinned-source-index-v2.json', INDEX_SHA)
    b.need(semantic_plan(rebound) == semantic_plan(plan), 'same complete exact actual role/source/code/base/operation evidence after existing narrow adapter rebind')
    payloads = {}
    b.need(type(plan.get('target_outputs')) is dict and set(plan['target_outputs']) == set(expected_payloads), 'exact rederived payload write set')
    for path, row in plan['target_outputs'].items():
        b.need(path in scope, 'target payload outside assigned scope')
        raw = (folder / 'payloads' / path).read_bytes()
        b.need(identity(raw) == {key: row[key] for key in ('bytes', 'sha256', 'git_blob')} and raw == expected_payloads[path] and row['before_git_blob'] == s.ref(path), 'all exact accepted payload bytes and current base identities')
        payloads[path] = raw
    before = {path: s.doc(path) for path in scope}
    after = {path: b.strict_json(payloads.get(path, s.read(path))) for path in scope}
    proof = census(before, after, plan['changes'], contract)
    validate_qa(qa, contract, before)
    index_raw = (HOME / 'pinned-source-index-v2.json').read_bytes()
    b.need(b.sha(index_raw) == INDEX_SHA and qa['source_index_bytes'] == len(index_raw) and qa['source_selected_bytes'] == plan['source_selected_bytes'], 'QA exact authenticated index size and selected source-byte census')
    tree = prepared.get('tree')
    b.need(type(tree) is str and b.OID.fullmatch(tree) and git('cat-file', '-t', tree) == 'tree', 'existing authenticated prepared tree')
    changed = git('diff-tree', '--no-commit-id', '--name-only', '-r', s.commit, tree).splitlines()
    b.need(len(changed) == len(set(changed)) and set(changed) == set(payloads), 'prepared tree changes only exact accepted target files')
    b.need(prepared.get('changed_paths') == sorted(payloads), 'exact prepared changed-path correspondence')
    for path, raw in payloads.items(): b.need(git('rev-parse', tree + ':' + path) == identity(raw)['git_blob'], 'prepared tree exact payload blobs')
    totals_after, updated = checked_totals(s, totals, s.read(CONTINUATION), args.slice, proof)
    protected = {path: git('rev-parse', s.commit + ':' + path) for path in PROTECTED}
    for row in plan['direct_inputs']:
        if row['path'] not in payloads and row['path'] != CONTINUATION: protected[row['path']] = row['git_blob']
    b.need(all(plain_target(path).read_bytes() == s.read(path) for path in scope + [CONTINUATION]), 'unchanged current scoped worktree bytes')
    s.unchanged_head()
    return {'snapshot': s, 'folder': folder, 'output': output, 'installation': installation, 'technical': technical,
            'prepared_raw': prepared_raw, 'qa_raw': qa_raw, 'plan_raw': plan_raw, 'scope_raw': scope_raw, 'totals_raw': totals_raw,
            'prepared': prepared, 'plan': plan, 'A': s.doc(args.final_a_lock), 'patches': payloads,
            'before': before, 'after': after, 'proof': proof, 'protected': protected,
            'totals_before': {key: totals[key] for key in COUNT_KEYS}, 'totals_after': totals_after, 'updated_continuation': updated}


def install(args, state):
    """Explicit sole-parent mode, using only the existing evidence/atomic writer."""
    s = state['snapshot']; plan = state['plan']; out = state['output']; scope = scope_for(args.slice)
    when = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    proof = {**state['proof'], 'base_commit': s.commit, 'slice': args.slice, 'actual_formal_outlet': OUTLET,
             'actual_role_ids': plan['role_ids'], 'final_A': plan['adjudication'],
             'prepared_sha256': args.prepared_sha256, 'QA_sha256': args.qa_sha256, 'plan_sha256': args.plan_sha256,
             'scope_input_sha256': args.scope_sha256, 'totals_input_sha256': args.totals_sha256,
             'totals_before': state['totals_before'], 'totals_after': state['totals_after'],
             'protected_git_objects': state['protected'], 'new_whole_volume_or_M6_approval': False, 'M7_started': False,
             'QA_calls_added_at_install': 0, 'parent_dispatch_prose_sync_required_before_commit': True, 'native_projection': 'not updated; V04 presentation and note additions remain unsupported; prior native projection is not current',
             'remote_write': False, 'commit_by_helper': False, 'operation_time_UTC': when}
    payloads = {plain_target(path): raw for path, raw in state['patches'].items()}
    records = [('PREPARED.json', state['prepared_raw']), ('QA.json', state['qa_raw']), ('plan.json', state['plan_raw']),
               ('SCOPE_INPUT.json', state['scope_raw']), ('TOTALS_INPUT.json', state['totals_raw']), ('INSTALLATION_CHECKS.json', b.canonical(proof))]
    for name, raw in records: payloads[plain_target(state['technical'] + '/' + name)] = raw
    record = ('# M6 %s exact local reception\n\nUTC %s. Sole formal outlet `%s` receives actual final A `%s`, with real role IDs %s. The helper creates no literary judgment. The complete readable final adjudication and selected original P/C chain retain their own dispositions, actual uses, source uncertainties, cultural/naming alternatives, voice/disclosure limits and complete selected notes. No original is rewritten or re-signed.\n\nExact actual scope: %d new units/%d source paragraphs, %d accepted en replacements plus %d exact title replacements and %d complete missing-to-full-note additions in %d target files, %d unchanged en paragraphs. All %d unselected absent segment-note keys and %d already-present complete segment notes preserve their exact values/presence; complete unit notes, all unselected titles, source/TID bindings, presentation fields and draft statuses are unchanged. Read-only interfaces are not additional approved coverage. No whole-volume/M6 acceptance or M7 work is inferred.\n\nAuthenticated preparation base `%s`, plan SHA256 `%s`. Existing scoped QA ran once over the complete assigned scope with zero errors/warnings; installation adds zero QA, cold/fullbook/source rebuild or native operations. Evidence: `%s/`. Current cumulative totals, checked against the single primary continuation summary: %s -> %s. This scope was explicitly uncounted and its existing rolling boundary was verified.\n\nThe existing pipeline evidence-handoff and atomic file-set writer provide exact-byte verification and ordinary-Exception rollback, not KeyboardInterrupt/crash/power-loss multi-file atomicity. INTENT and RESULT remain outside the file-set transaction; inspect uncertain outcomes before any retry. Parent owns synchronizing stale P/C dispatch prose and the subsequent local commit. Source, M5, receipts, packages, metadata, code, current approvals and selected locked originals remain unchanged. No staging, commits, refs, native or remote writes by helper. V04 presentation and note additions remain unsupported in native; prior native projection is not claimed current.\n' % (args.slice, when, OUTLET, plan['adjudication']['path'], ', '.join('`%s`' % role for role in plan['role_ids']), state['proof']['scope_units'], state['proof']['scope_paragraphs'], state['proof']['en_changes'], state['proof'].get('title_changes', 0), state['proof']['notes_additions'], state['proof']['changed_unit_files'], state['proof']['unchanged_en_paragraphs'], state['proof']['preserved_missing_segment_notes'], state['proof']['preserved_present_segment_notes'], s.commit, args.plan_sha256, state['technical'], json.dumps(state['totals_before'], sort_keys=True), json.dumps(state['totals_after'], sort_keys=True))).encode()
    payloads[plain_target(state['installation'])] = record
    extra = '\n%s %s exact reception: sole outlet `%s` received actual A `%s`; %d new units/%d paragraphs, %d exact en changes/%d retained, %d exact title changes and %d complete note additions; all unselected titles/full notes/source/TIDs/presentation/draft states preserved. Current cumulative %d units/%d source paragraphs/%d en changes/%d complete-note additions. No whole-volume/M6 approval or M7. Prior native projection is not current; V04 presentation and note additions unsupported. Installation evidence `%s`. No helper commit, GitHub/Drive or native write.\n' % (when, args.slice, OUTLET, plan['adjudication']['path'], state['proof']['scope_units'], state['proof']['scope_paragraphs'], state['proof']['en_changes'], state['proof']['unchanged_en_paragraphs'], state['proof'].get('title_changes', 0), state['proof']['notes_additions'], *(state['totals_after'][key] for key in COUNT_KEYS), state['installation'])
    payloads[plain_target(CONTINUATION)] = (state['updated_continuation'] + extra).encode()
    b.need(not git('diff', '--name-only') and not git('diff', '--cached', '--name-only'), 'clean prestate immediately before sole writer')
    b.recheck_plan(s, plan, args.plan_sha256)
    b.need(all(plain_target(path).read_bytes() == s.read(path) for path in scope + [CONTINUATION]), 'same exact complete scoped prestate immediately before writing')
    b.need(not plain_target(state['installation']).exists() and not plain_target(state['technical']).exists(), 'fresh formal reception addresses immediately before writing')
    b.need(require_fresh_external_pycache() == LAUNCH_PYCACHE_PREFIX, 'same fresh pycache prefix before late pipeline import')
    out.mkdir()
    (out / 'INTENT.json').write_bytes(b.canonical({'base': s.commit, 'checks': proof, 'payloads': [{'path': path.relative_to(REPO).as_posix(), 'bytes': len(raw), 'sha256': b.sha(raw)} for path, raw in payloads.items()], 'git_index_ref_or_commit_writes': False}))
    sys.path.insert(0, str(REPO)); from scripts import novel_pipeline
    def verify():
        s.unchanged_head()
        b.need(not git('diff', '--cached', '--name-only'), 'index remains untouched')
        for path, raw in payloads.items(): b.need(path.read_bytes() == raw, 'exact installed byte verification')
        for path in scope: b.need(b.canonical(b.strict_json(plain_target(path).read_bytes())) == b.canonical(state['after'][path]), 'entire selected-unit installed preservation proof')
        b.need(not git('diff', '--name-only', s.commit, '--', *state['protected']), 'protected originals/source/M5/receipts/packages/metadata/code unchanged')
        b.need(set(git('diff', '--name-only').splitlines()) == set(state['patches']) | {CONTINUATION}, 'no unexpected tracked changes')
    handoff = novel_pipeline._prepare_install_evidence_handoff(payloads, None)
    novel_pipeline._install_with_evidence_handoff(payloads, verify=verify, handoff=handoff)
    result = {'status': 'PASS_EXACT_LOCAL_WORKTREE_RECEPTION_AWAITING_PARENT_COMMIT', 'base_commit': s.commit, 'proof': proof,
              'changed_paths': [path.relative_to(REPO).as_posix() for path in payloads], 'index_ref_commit_unchanged': True, 'parent_dispatch_prose_sync_required_before_commit': True, 'native_write': False, 'remote_write': False}
    (out / 'RESULT.json').write_bytes(b.canonical(result)); print(json.dumps(result))


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--slice', choices=sorted(SLICES), required=True)
    for name in ('expected-head', 'prepared', 'prepared-sha256', 'qa-sha256', 'plan-sha256', 'final-a-lock', 'scope-input', 'scope-sha256', 'totals', 'totals-sha256', 'output', 'formal-outlet'):
        p.add_argument('--' + name, required=True)
    p.add_argument('--mode', choices=['check', 'install'], default='check')
    return p


def main():
    args = parser().parse_args(); state = preflight(args)
    if args.mode == 'install': install(args, state)
    else: print(json.dumps({'status': 'PASS_READ_ONLY_PREFLIGHT_NO_INSTALL', 'base_commit': args.expected_head, 'slice': args.slice, 'proof': state['proof'], 'totals_before': state['totals_before'], 'totals_after': state['totals_after'], 'actual_P_C_A': state['plan']['role_ids'], 'parent_dispatch_prose_sync_required_before_commit': True, 'no_worktree_index_ref_commit_or_native_write': True}))


if __name__ == '__main__': main()
