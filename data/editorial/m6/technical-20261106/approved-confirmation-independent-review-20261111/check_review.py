"""Bounded independent AST/parser review. Never imports project modules or runs pipeline IO."""
from __future__ import annotations

import ast
import copy
import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath, PureWindowsPath
from types import SimpleNamespace
from typing import Any

HERE = Path(__file__).resolve().parent
R = HERE.parents[4]
H = R.parent
CANDIDATE = HERE.parent / 'approved-confirmation-compat-r2-20261111'
P_PATH = 'data/editorial/m6/v07/clan-correction-producer-20261111/output-locks.json'
ACTOR = '/root/resume_m6_and_backup/produce_v07_clan_correction'
REVIEWER = '/root/continue_m6_correction/review_confirmation_compatibility'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def patched(before, patch):
    """Apply only an exact unified patch in memory, checking original hunk coordinates."""
    old = before.splitlines(keepends=True)
    lines = patch.splitlines(keepends=True)
    assert lines[0].startswith('--- ') and lines[1].startswith('+++ ')
    output, cursor, i, hunks = [], 0, 2, 0
    while i < len(lines):
        match = re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\n]*\n?', lines[i])
        assert match, lines[i]
        start, size, new_start, new_size = (int(x) if x is not None else 1 for x in match.groups())
        i += 1
        removed, added = [], []
        while i < len(lines) and not lines[i].startswith('@@ '):
            line = lines[i]
            assert line[:1] in (' ', '-', '+')
            if line[:1] in (' ', '-'):
                removed.append(line[1:])
            if line[:1] in (' ', '+'):
                added.append(line[1:])
            i += 1
        assert len(removed) == size and len(added) == new_size
        assert start - 1 >= cursor and old[start - 1:start - 1 + size] == removed
        output += old[cursor:start - 1]
        assert len(output) == new_start - 1
        output += added
        cursor = start - 1 + size
        hunks += 1
    return ''.join(output + old[cursor:]), hunks


def function(tree, name):
    return next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)


def stripped(tree, replace_name, original, remove_name=None):
    result = copy.deepcopy(tree)
    result.body = [copy.deepcopy(original) if isinstance(node, ast.FunctionDef) and node.name == replace_name else node
                   for node in result.body
                   if not (isinstance(node, ast.FunctionDef) and node.name == remove_name)]
    return ast.dump(result, include_attributes=False)


def parser_namespace(tree):
    names = {'is_canonical_codex_task_id', '_parse_timezone_aware_iso8601',
             '_parse_dossier_scalar_field', '_parse_dossier_subject_sha256',
             '_matches_v07_narrow_confirmation', 'handoff_file_refs'}
    selected = [copy.deepcopy(node) for node in tree.body if
                (isinstance(node, ast.FunctionDef) and node.name in names) or
                (isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and
                 t.id == 'CANONICAL_CODEX_TASK_ID_PATTERN' for t in node.targets))]
    assert not any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in selected)
    namespace = dict(copy=copy, json=json, re=re, datetime=datetime, timedelta=timedelta,
                     timezone=timezone, PurePosixPath=PurePosixPath, PureWindowsPath=PureWindowsPath,
                     Any=Any)
    exec(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])),
                 '<selected-pure-governance-functions>', 'exec', dont_inherit=True), namespace)
    return namespace


def unique(pairs):
    result = {}
    for key, value in pairs:
        assert key not in result, ('actual root duplicate', key)
        result[key] = value
    return result


def main():
    raw_p = (R / P_PATH).read_bytes()
    document = json.loads(raw_p, object_pairs_hook=unique)
    proposal = json.loads((CANDIDATE / 'candidate.json').read_text())
    assert sha(raw_p) == 'a98e65ba382f5a8fd477657bf74d02fe7f2d4831f9d5d5b02e6c05c9312bac9d'
    patch_ids = []
    trees = {}
    for filename, actual in [('pipeline_governance.py', R / 'scripts/pipeline_governance.py'),
                             ('receive_volume.py', H / 'volume-scope-candidate-20261110/receive_volume.py')]:
        patch_bytes = (CANDIDATE / (filename + '.patch')).read_bytes()
        identity = next(row for row in proposal['patches'] if row['file'] == filename)
        assert sha(patch_bytes) == identity['patch_sha256']
        before = actual.read_text()
        after, hunk_count = patched(before, patch_bytes.decode())
        trees[filename] = ast.parse(before), ast.parse(after)
        patch_ids.append(dict(file=filename, patch_bytes=len(patch_bytes),
                              patch_sha256=sha(patch_bytes), exact_hunks=hunk_count))
    old_g, new_g = trees['pipeline_governance.py']
    old_r, new_r = trees['receive_volume.py']
    assert stripped(new_g, '_parse_dossier_subject_sha256', function(old_g, '_parse_dossier_subject_sha256'),
                    '_matches_v07_narrow_confirmation') == ast.dump(old_g, include_attributes=False)
    assert stripped(new_r, 'narrow_roles', function(old_r, 'narrow_roles')) == ast.dump(old_r, include_attributes=False)
    assert len(patch_ids) == 2 and [row['exact_hunks'] for row in patch_ids] == [2, 1]
    old, new = parser_namespace(old_g), parser_namespace(new_g)
    parse = lambda ns, obj, expected=ACTOR: ns['_parse_dossier_subject_sha256'](
        json.dumps(obj, ensure_ascii=False), suffix='.json', expected_producer_task_id=expected)
    helper = new['_matches_v07_narrow_confirmation']
    successor = document['subject_sha256']
    current = document['current_installed_subject_sha256']

    # Compile just the two receiver predicates and their local assignments.
    # No narrow_roles, snapshot, verification, preparation or QA function executes.
    receiver = function(new_r, 'narrow_roles')
    start = next(i for i, node in enumerate(receiver.body) if isinstance(node, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'confirmation' for t in node.targets))
    gates = ast.Module(body=copy.deepcopy(receiver.body[start:start + 4]), type_ignores=[])
    assert [type(node).__name__ for node in gates.body] == ['Assign', 'Expr', 'Assign', 'Expr']
    gate_code = compile(ast.fix_missing_locations(gates), '<two-original-receiver-gates>', 'exec')

    class Rejected(Exception):
        pass

    def need(value, reason):
        if not value:
            raise Rejected(reason)

    def receiver_accepts(obj, expected=ACTOR):
        namespace = dict(producer=obj, governance=SimpleNamespace(**new), need=need,
                         ROLE_IDS=[expected], FINAL_SUBJECT=successor, BASE_SUBJECT=current,
                         CONTRACT={'scope': document['scope'], 'amendment': {'source_unit_ids': ['SU-000874']}},
                         NARROW_SOURCE_IDS=['SU-000874-P0024', 'SU-000874-P0050'], json=json)
        try:
            exec(gate_code, namespace)
            return True
        except Rejected:
            return False

    checks = []

    def check(label, passed):
        assert passed, label
        checks.append(label)

    check('original parser rejects actual frozen root', parse(old, document) is None)
    check('candidate helper accepts actual frozen root', helper(document, ACTOR) is True)
    check('candidate parser extracts actual successor', parse(new, document) == successor)
    check('two actual receiver gates accept actual root', receiver_accepts(document))
    check('standalone parser preserves internal fixed author binding', parse(new, document, None) == successor)
    check('wrong selected actor rejected by helper/parser/receiver',
          helper(document, '/root/wrong_actor') is False and parse(new, document, '/root/wrong_actor') is None
          and not receiver_accepts(document, '/root/wrong_actor'))

    def reject_mutation(label, path, value=None, remove=False, parser_required=True):
        obj = copy.deepcopy(document)
        container = obj
        for part in path[:-1]:
            container = container[part]
        if remove:
            del container[path[-1]]
        else:
            container[path[-1]] = value
        check(label, helper(obj, ACTOR) is False and not receiver_accepts(obj) and
              (not parser_required or parse(new, obj) is None))

    for field, value in {
        'schema_version': True, 'role': 'counter-reviewer', 'stage': 'M5', 'scope_id': 'TR-V08',
        'task_id': '/root/wrong_actor', 'producer_task_id': '/root/wrong_actor',
        'frozen': 1, 'first_freeze': 1, 'first_frozen_at_utc': '2026-11-11T14:25:34',
        'subject_sha256': 'F' * 64, 'candidate_subject_sha256': 'F' * 64,
        'current_installed_subject_sha256': 'F' * 64,
    }.items():
        reject_mutation('strict top-level ' + field, [field], value)
    for field in ('schema_version', 'task_id', 'producer_task_id', 'scope', 'frozen', 'first_freeze',
                  'first_frozen_at_utc', 'current_installed_subject_sha256', 'actual_read_scope', 'producer_confirmation'):
        reject_mutation('required top-level ' + field, [field], remove=True)
    for field, value in {'scope_id': 'TR-V08', 'kind': 'unit', 'volume_id': 'V08',
                         'source_unit_ids': document['scope']['source_unit_ids'][:-1]}.items():
        reject_mutation('exact governed scope ' + field, ['scope', field], value)
    expanded = document['scope']['source_unit_ids'] + ['SU-000875']
    reject_mutation('scope rejects extra carrier', ['scope', 'source_unit_ids'], expanded)
    reject_mutation('scope rejects reversed order', ['scope', 'source_unit_ids'], list(reversed(document['scope']['source_unit_ids'])))
    for field, value in {
        'changed_carrier_units': ['SU-000873'], 'changed_source_paragraph_ids': ['SU-000874-P0024'],
        'complete_affected_unit_bilingual_and_final_English_paragraphs': 57.0,
        'other_full_volume_personal_reading': False,
    }.items():
        reject_mutation('strict actual reading ' + field, ['actual_read_scope', field], value)
    reject_mutation('two anchor order fixed', ['actual_read_scope', 'changed_source_paragraph_ids'],
                    ['SU-000874-P0050', 'SU-000874-P0024'])
    reject_mutation('no new personal whole reading', ['actual_read_scope', 'other_full_volume_personal_reading'], 13152)
    true_fields = [
        'complete_own_three_final_children_personally_read_before_first_freeze',
        'complete_affected_title_and_unit_notes_read', 'exact_two_after_strings_confirmed',
        'no_literary_candidate_change_after_final_English_round',
        'unchanged_valid_whole_volume_P_C_A_reading_and_judgments_inherited_not_reassigned',
        'full_scope_subject_calculation_is_identity_not_literary_reading']
    for field in true_fields:
        reject_mutation('required confirmation ' + field, ['producer_confirmation', field], remove=True)
        reject_mutation('strict bool confirmation ' + field, ['producer_confirmation', field], 1)
    for field in ('confirmed_by', 'author'):
        reject_mutation('fixed confirmation actor ' + field, ['producer_confirmation', field], '/root/wrong_actor')
    reject_mutation('whole reading false is required', ['producer_confirmation', 'whole_volume_13152_English_reread_by_this_author'], True)
    reject_mutation('numeric zero is not false', ['producer_confirmation', 'whole_volume_13152_English_reread_by_this_author'], 0)
    for field in ('complete_affected_SU874_bilingual_paragraphs', 'separate_final_candidate_SU874_English_paragraphs'):
        reject_mutation('integer count ' + field, ['producer_confirmation', field], 57.0)
        reject_mutation('not bool count ' + field, ['producer_confirmation', field], True)
    reject_mutation('nonempty readback required', ['producer_confirmation', 'complete_own_three_final_children_readback_scope'], ' \n ')
    reject_mutation('string readback required', ['producer_confirmation', 'complete_own_three_final_children_readback_scope'], True)

    # The helper deliberately does not replace legacy canonical-only extraction.
    reject_mutation('missing candidate alias: strict receiver rejects; legacy canonical-only parser retained',
                    ['candidate_subject_sha256'], remove=True, parser_required=False)
    no_alias = copy.deepcopy(document)
    del no_alias['candidate_subject_sha256']
    check('unchanged canonical-only parser behavior explicitly observed', parse(old, no_alias) == parse(new, no_alias) == successor)

    malformed_output = copy.deepcopy(document)
    malformed_output['outputs'] = []
    check('existing output-reference guard remains active', parse(new, malformed_output) is None and not receiver_accepts(malformed_output))
    conflict = copy.deepcopy(document)
    conflict['files'] = [dict(document['outputs'][0], sha256='0' * 64)]
    check('existing output-alias conflict guard remains active', parse(new, conflict) is None and not receiver_accepts(conflict))
    for key in ('subject_sha256', 'candidate_subject_sha256'):
        raw = json.dumps(document)
        duplicated = raw[:-1] + ', ' + json.dumps(key) + ': ' + json.dumps(successor) + '}'
        check('duplicate governed alias rejected: ' + key,
              new['_parse_dossier_subject_sha256'](duplicated, suffix='.json', expected_producer_task_id=ACTOR) is None)

    for scope in ['TR-META'] + ['TR-V%02d' % n for n in range(1, 14)]:
        legacy = dict(document, producer_confirmation='retained legacy confirmation', scope_id=scope)
        check('legacy string unchanged ' + scope, parse(old, legacy) == parse(new, legacy) == successor)
    for confirmation in ('', ' ', None, False, [], {'statement': 'unsupported generic dict'}):
        legacy = dict(document, producer_confirmation=confirmation)
        check('old unsupported confirmation parity ' + repr(confirmation), parse(old, legacy) == parse(new, legacy) is None)
    whole_actor = '/root/unchanged_whole_volume_producer'
    whole = dict(document, role='actual whole-volume literary producer', producer_task_id=whole_actor,
                 status='completed-and-first-frozen-producer-proposal; independent-whole-volume-C/A-and-formal-reception-pending',
                 producer_confirmation={'confirmed_by': whole_actor, 'statement': 'retained controlled whole-volume form',
                                        'complete_own_four_files_read_back_before_first_freeze': True})
    check('other controlled whole-volume dict form unchanged', parse(old, whole, whole_actor) == parse(new, whole, whole_actor) == successor)
    check('other whole-volume wrong actor remains rejected', parse(old, whole, ACTOR) == parse(new, whole, ACTOR) is None)
    scalar = 'subject_sha256: ' + successor + '\n'
    check('non-JSON scalar extraction unchanged',
          old['_parse_dossier_subject_sha256'](scalar, suffix='.md') == new['_parse_dossier_subject_sha256'](scalar, suffix='.md') == successor)
    result = {
        'reviewer_task_id': REVIEWER,
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'actual_P': {'path': P_PATH, 'bytes': len(raw_p), 'sha256': sha(raw_p), 'duplicate_keys': False},
        'patches': patch_ids,
        'exact_patch_hunks_apply_in_memory': True,
        'module_AST_unchanged_except_governance_helper_and_subject_parser': True,
        'receiver_module_AST_unchanged_except_narrow_roles': True,
        'checks_passed': len(checks), 'checks': checks,
        'source_content_reads': 0, 'target_content_reads': 0,
        'whole_code_hashes_recomputed': 0, 'project_module_imports': 0,
        'real_or_synthetic_prepare_calls': 0, 'real_or_synthetic_QA_calls': 0,
        'real_or_synthetic_apply_calls': 0, 'prior_23_test_suite_rerun': False,
        'git_calls': 0,
    }
    (HERE / 'check-results.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({key: result[key] for key in ('checks_passed', 'exact_patch_hunks_apply_in_memory',
          'source_content_reads', 'target_content_reads', 'whole_code_hashes_recomputed', 'real_or_synthetic_QA_calls')}, indent=2))


if __name__ == '__main__':
    main()
