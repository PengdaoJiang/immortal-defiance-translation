"""Optional local pre-first-freeze shape check; no acceptance or dependency reads."""
import argparse
import hashlib
import json
import pathlib
import re
import stat
import time

TASK = re.compile(r'(?:/root(?:/[a-z0-9_]+)*|[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})\Z')
HEX = re.compile(r'[0-9a-fA-F]{64}\Z')
CHANGE = re.compile(r'/changes/(0|[1-9][0-9]*)\Z')
FIELD = re.compile(r'/segments/(0|[1-9][0-9]*)/(en|notes)\Z')
ROLES = {'producer': 'producer_task_id', 'counter-reviewer': 'counter_reviewer_task_id', 'adjudicator': 'adjudicator_task_id'}
ALIASES = {'files', 'C_task_id', 'P_task_id', 'worker', 'producer', 'canonical_task_id', 'counter_task_id', 'P_root', 'exact_producer_root', 'target_inputs', 'complete_locked_P_C_chain'}
LIMIT = 1024 * 1024  # Per file, including oversized-input detection; at most four files.
FINAL_STATUSES = {
    'completed-final-literary-adjudication; exact selected candidate accepted; not installed',
    'completed-final-literary-adjudication; exact selected whole-volume candidate accepted; not installed',
    'final-A-accepted-exact-candidate-with-stated-limits-ready-for-root-formal-reception',
}


class NotApplicable(ValueError):
    pass


def need(ok, message):
    if not ok:
        raise ValueError(message)


def path(value):
    need(type(value) is str and value and '\\' not in value, 'project-relative path required')
    parts = value.split('/')
    need(all(part not in ('', '.', '..') for part in parts) and ':' not in parts[0], 'unsafe path')
    return pathlib.PurePosixPath(value)


def row(value):
    need(type(value) is dict and {'path', 'bytes', 'sha256'} <= value.keys(), 'identity row fields')
    path(value['path'])
    need(type(value['bytes']) is int and value['bytes'] >= 0 and type(value['sha256']) is str and HEX.fullmatch(value['sha256']), 'identity row types')
    return (value['path'], value['bytes'], value['sha256'].lower())


def rows(value, nonempty=True):
    need(type(value) is list and (value or not nonempty), 'identity row list')
    result = [row(item) for item in value]
    need(len({item[0] for item in result}) == len(result), 'duplicate identity path')
    return result


def strict(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, 'duplicate JSON key: ' + key)
        result[key] = value
    return result


def document(raw):
    def bad_constant(_):
        raise ValueError('non-finite JSON number')
    value = json.loads(raw, object_pairs_hook=strict, parse_constant=bad_constant)
    need(type(value) is dict, 'JSON object required')
    return value


def identity(doc, role, task, *, root=False):
    need(not ALIASES.intersection(doc), 'legacy identity/packaging aliases are not new-draft canonical fields')
    need(type(doc.get('schema_version')) is int and doc['schema_version'] == 1, 'schema_version must be integer 1')
    need(doc.get('role') == role and doc.get('task_id') == task, 'role/task_id must equal dispatched identity')
    field = ROLES[role]
    need((field in doc or not root) and (field not in doc or doc[field] == task), 'role-specific ID disagreement or omission')


def check(repository, root, role, task, pairs):
    start = time.perf_counter()
    result = {'kind': 'local-draft-structure-only', 'applicable': True, 'issues': [], 'read_files': 0, 'read_bytes': 0,
              'dependency_files_read': 0, 'acceptance_checked': False, 'author_statements_verified': False}
    try:
        need(type(task) is str and TASK.fullmatch(task), 'dispatched task ID syntax')
        need(len(pairs) == (0 if role == 'producer' else 1) or role == 'adjudicator' and len(pairs) == 2, 'dispatched P/C pair count')
        for producer, counter in pairs:
            need(all(type(v) is str and TASK.fullmatch(v) for v in (producer, counter)), 'dispatched P/C identity syntax')
            need(producer != counter and (role != 'adjudicator' or task not in (producer, counter)), 'distinct dispatched P/C/A IDs')
        if role == 'counter-reviewer':
            need(pairs[0][1] == task, 'dispatched C pair does not name this C')
        root_path = path(root)
        need(root_path.parts[:2] == ('data', 'editorial') and root_path.name == 'output-locks.json', 'domain output-locks.json draft required')
        repository = pathlib.Path(repository).resolve()

        def read(relative):
            relative = path(relative)
            current = repository
            for part in relative.parts:
                current = current / part
                need(not current.is_symlink(), 'symlink input forbidden')
            need(stat.S_ISREG(current.stat().st_mode), 'regular input file required')
            with current.open('rb') as stream:
                result['read_files'] += 1
                raw = stream.read(LIMIT + 1)
            result['read_bytes'] += len(raw)
            need(len(raw) <= LIMIT, 'local file exceeds 1 MiB check bound')
            return raw

        root_doc = document(read(root))
        identity(root_doc, role, task, root=True)
        need(type(root_doc.get('status')) is str and bool(root_doc['status'].strip()), 'explicit status string')
        if role == 'adjudicator':
            need(root_doc['status'] in FINAL_STATUSES, 'unsupported final adjudicator status')
        outputs = root_doc.get('outputs')
        need(type(outputs) is list, 'identity row list')
        if len(outputs) > 3:
            raise NotApplicable('more than three own children: outside local check bound; no acceptance disposition')
        outputs = rows(outputs)
        need((len(outputs) == 3 if role != 'counter-reviewer' else len(outputs) >= 2), 'local minimal own-output count')
        need(all(path(item[0]).parent == root_path.parent and item[0] != root for item in outputs), 'only distinct immediate own children permitted')
        need(any(path(name).suffix == '.md' and size > 0 for name, size, _ in outputs), 'nonempty own readable judgment carrier required')
        inputs = [item for item in outputs if path(item[0]).name == 'input-locks.json']
        need(len(inputs) == 1, 'one own input-locks.json')
        if 'input_lock' in root_doc:
            need(row(root_doc['input_lock']) == inputs[0], 'input_lock differs from own output identity')
        children = {}
        for name, size, digest in outputs:
            raw = read(name)
            need(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest, 'own child byte identity mismatch: ' + name)
            if name.endswith('.json'):
                child = document(raw)
                need(not ALIASES.intersection(child), 'legacy aliases in own JSON child')
                need('role' not in child or child['role'] == role, 'own JSON child role disagreement')
                need(all(k not in child or child[k] == task for k in ('task_id', ROLES[role])), 'own JSON child task identity disagreement')
                children[path(name).name] = child
        manifest = children['input-locks.json']
        identity(manifest, role, task)
        confirmation = root_doc.get('author_confirmation')
        need(type(confirmation) is dict, 'author_confirmation object required; author supplies it')
        author_key = 'confirmed_by' if role == 'adjudicator' else 'actual_author'
        need(confirmation.get(author_key) == task, 'author confirmation identity mismatch')
        if role == 'producer':
            need('changes.json' in children, 'own changes.json required')
            delta = children['changes.json']
            need(not ALIASES.intersection(delta) and delta.get('role') == role and delta.get('producer_task_id') == task, 'canonical P delta identity')
            need(type(delta.get('schema_version')) is int and delta['schema_version'] == 1 and ('task_id' not in delta or delta['task_id'] == task), 'P delta schema/task identity')
            changes = delta.get('changes')
            need(type(changes) is list, 'P changes list')
            if 'change_count' in delta:
                need(type(delta['change_count']) is int and delta['change_count'] == len(changes), 'P change_count type/count')
            seen = set()
            for change in changes:
                need(type(change) is dict, 'P change object')
                target = path(change.get('path')).as_posix()
                pointer = change.get('pointer')
                need(re.fullmatch(r'translation/en/units/SU-[0-9]{6}\.json', target) and type(pointer) is str and (FIELD.fullmatch(pointer) or pointer == '/notes'), 'P target path and canonical field pointer')
                need((target, pointer) not in seen, 'duplicate P path/pointer')
                seen.add((target, pointer))
                unit = pathlib.PurePosixPath(target).stem
                if pointer == '/notes':
                    required = {'path', 'pointer', 'target_unit_id', 'source_unit_id', 'source_unit_critical_sha256',
                                'source_paragraph_ids', 'source_anchors', 'base_git_revision', 'base_file_bytes',
                                'base_file_sha256', 'base_git_blob', 'op', 'before_present', 'before',
                                'after_present', 'after', 'before_utf8_sha256', 'after_utf8_sha256'}
                    need(set(change) == required and change['target_unit_id'] == change['source_unit_id'] == unit, 'P exact unit-note fields and whole-unit identities')
                    need(change['op'] == 'replace' and change['before_present'] is True and change['after_present'] is True, 'P unit-note replacement presence')
                    need(all(type(change[k]) is str and bool(change[k].strip()) for k in ('before', 'after')) and change['before'] != change['after'], 'P unit-note complete changed nonempty strings')
                    for key in ('source_unit_critical_sha256', 'base_file_sha256', 'before_utf8_sha256', 'after_utf8_sha256'):
                        need(type(change[key]) is str and HEX.fullmatch(change[key]), 'P unit-note SHA256 shape')
                    for key in ('before', 'after'):
                        need(hashlib.sha256(change[key].encode()).hexdigest() == change[key + '_utf8_sha256'].lower(), 'P unit-note own full-value hash')
                    need(type(change['base_file_bytes']) is int and change['base_file_bytes'] > 0, 'P unit-note base byte count shape')
                    need(all(type(change[k]) is str and re.fullmatch(r'[0-9a-f]{40}', change[k]) for k in ('base_git_revision', 'base_git_blob')) and change['base_git_revision'] == delta.get('base_git_revision'), 'P unit-note base revision/blob shape and own revision correspondence')
                    ids = change['source_paragraph_ids']; anchors = change['source_anchors']
                    need(type(ids) is list and len(ids) == 1 and type(ids[0]) is str and re.fullmatch(unit + r'-P[0-9]{4}', ids[0]), 'P unit-note affected paragraph shape')
                    need(type(anchors) is list and len(anchors) == 1 and type(anchors[0]) is dict and set(anchors[0]) == {'source_paragraph_id', 'source_line', 'critical_sha256', 'patch_ids'}, 'P unit-note exact affected anchor fields')
                    anchor = anchors[0]
                    need(anchor['source_paragraph_id'] == ids[0] and type(anchor['source_line']) is int and anchor['source_line'] > 0 and type(anchor['critical_sha256']) is str and HEX.fullmatch(anchor['critical_sha256']) and type(anchor['patch_ids']) is list and all(type(v) is str for v in anchor['patch_ids']), 'P unit-note affected anchor shape')
                    continue
                need(type(change.get('target_segment_id')) is str and re.fullmatch(unit + r'-T[0-9]{4}', change['target_segment_id']), 'P target segment identity shape')
                source_ids = change.get('source_paragraph_ids')
                need(type(source_ids) is list and len(source_ids) == 1 and type(source_ids[0]) is str and re.fullmatch(unit + r'-P[0-9]{4}', source_ids[0]), 'P canonical source paragraph identity shape')
                need(change.get('op') in ('add', 'replace', 'remove') and all(type(change.get(k)) is bool for k in ('before_present', 'after_present')), 'P operation/presence types')
                need(all(k in change and (change[k] is None or type(change[k]) is str) for k in ('before', 'after')), 'P before/after types')
            rows(manifest.get('target_bases'))
        elif role == 'counter-reviewer':
            producer = pairs[0][0]
            need('producer_output_lock' not in root_doc, 'new C root uses input_freeze_ref, not producer_output_lock alias')
            need(root_doc.get('producer_task_id') == manifest.get('producer_task_id') == producer, 'C-to-P dispatched identity')
            upstream = row(root_doc.get('input_freeze_ref'))
            need(upstream == row(manifest.get('producer_output_lock')) and path(upstream[0]).name == 'output-locks.json' and path(upstream[0]).parent != root_path.parent, 'C explicit P root correspondence')
            rows(manifest.get('producer_children'))
            need(all(path(item[0]).parent == path(upstream[0]).parent and item[0] != upstream[0] for item in rows(manifest['producer_children'])), 'C declared P own-child paths')
        else:
            need(root_doc.get('format') == 'combined-final-adjudication/v1' and manifest.get('format') == 'combined-final-adjudication-inputs/v1', 'canonical combined A format')
            for key in ('complete_effective_assigned_P_C_chain_read', 'actual_final_literary_adjudication'):
                need(type(confirmation.get(key)) is bool, 'A author statement boolean type: ' + key)
            candidate = root_doc.get('candidate')
            need(type(candidate) is dict, 'A candidate object')
            for key in ('new_mandatory_revisions', 'new_local_holds', 'extra_English_edits'):
                need(type(candidate.get(key)) is int and candidate[key] >= 0, 'A counter integer type')
            for key in ('pending_requirements', 'unresolved_holds'):
                need(type(candidate.get(key)) is list, 'A pending list type')
            components = candidate.get('components')
            need(type(components) is list and len(components) == len(pairs), 'A component count')
            ids = []
            for component, pair in zip(components, pairs):
                need(type(component) is dict and type(component.get('component_id')) is str and component['component_id'], 'A component ID')
                ids.append(component['component_id'])
                need(tuple(component.get(k) for k in ('producer_task_id', 'counter_reviewer_task_id')) == tuple(pair), 'A component dispatched P/C IDs')
                for key, value in zip(('producer_task_id', 'counter_reviewer_task_id'), pair):
                    need(all(key not in d or d[key] == value for d in (root_doc, manifest)), 'A optional participating ID disagreement')
                p, c, delta = [row(component.get(k)) for k in ('producer_output_lock', 'counter_output_lock', 'change_file')]
                need(all(path(v[0]).name == 'output-locks.json' for v in (p, c)) and len({path(p[0]).parent, path(c[0]).parent, root_path.parent}) == 3, 'A distinct role root paths')
                need(path(delta[0]).parent == path(p[0]).parent and path(delta[0]).name == 'changes.json', 'A selected P delta identity path')
                if 'title_change_file' in component or 'accepted_title_change_pointers' in component:
                    title = row(component.get('title_change_file'))
                    need(path(title[0]).parent == path(p[0]).parent and path(title[0]).name == 'title-change.json' and component.get('accepted_title_change_pointers') == ['/changes/0'], 'A explicit separate title row and pointer shape')
                pointers = component.get('accepted_change_pointers')
                need(type(pointers) is list and all(type(v) is str and CHANGE.fullmatch(v) for v in pointers) and len(set(pointers)) == len(pointers), 'A unique exact change pointers (external bounds unchecked)')
                if not pointers:
                    retained = component.get('retained_scope')
                    need(type(retained) is dict and set(retained) == {'target_bases', 'producer_retention_output'}, 'A zero-change retained_scope shape')
                    rows(retained['target_bases'])
                    row(retained['producer_retention_output'])
            need(len(set(ids)) == len(ids), 'A duplicate component ID')
            for key in ('target_bases', 'source_inputs', 'interfaces'):
                rows(manifest.get(key), nonempty=key != 'interfaces')
            direct = manifest.get('direct_P_C_inputs')
            need(type(direct) is list and len(direct) == len(ids), 'A direct component entries')
            selected = []
            for entry in direct:
                need(type(entry) is dict and set(entry) == {'component_id', 'producer_inputs', 'counter_inputs'}, 'canonical A direct component fields; no role-group/flat-chain alias')
                selected.append(entry['component_id'])
                rows(entry['producer_inputs'])
                rows(entry['counter_inputs'])
            need(len(set(selected)) == len(selected) and set(selected) == set(ids), 'A direct component ID correspondence')
    except NotApplicable as error:
        result.update(applicable=False, reason=str(error))
    except (ValueError, OSError, TypeError, KeyError, RecursionError) as error:
        result['issues'].append(str(error))
    result['seconds'] = time.perf_counter() - start
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', required=True)
    parser.add_argument('--root', required=True, help='project-relative unfrozen output-locks.json')
    parser.add_argument('--role', required=True, choices=ROLES)
    parser.add_argument('--task-id', required=True, help='actual ID from dispatch; syntax is not authenticity')
    parser.add_argument('--pair', nargs=2, action='append', default=[], metavar=('P_ID', 'C_ID'), help='one for C; ordered one/two for A; none for P')
    args = parser.parse_args()
    result = check(args.repository, args.root, args.role, args.task_id, args.pair)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 2 if not result['applicable'] else 1 if result['issues'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
