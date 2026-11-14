"""Narrow one-or-two-component final-A reader, with Git originals as sole authority.

Preparation only: no Git objects, index, refs, worktree, native state or literary
records are written. Components retain their real P/C identities and exact own
frozen deltas. This is deliberately not a general artifact/schema framework.
"""
import copy
import json
import hashlib
import pathlib
import re
import time

import mainline_bridge as b
import scoped_source as source

FORMAT = 'combined-final-adjudication/v1'
PINNED_SOURCE_INDEX_SHA256 = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
FINAL_STATUSES = {
    'final-A-accepted-exact-candidate-with-stated-limits-ready-for-root-formal-reception',
    'completed-final-literary-adjudication; exact selected candidate accepted; not installed',
    'completed-final-literary-adjudication; exact selected whole-volume candidate accepted; not installed',
}
TARGET = re.compile(r'translation/en/units/(SU-[0-9]{6})\.json\Z')
CHANGE = re.compile(r'/changes/(0|[1-9][0-9]*)\Z')
HEX64 = re.compile(r'[0-9a-fA-F]{64}\Z')
COUNTER_TASK_ID = re.compile(r'(?:/root(?:/[a-z0-9_]+)*|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\Z')


def _rows(snapshot, rows, label, *, nonempty=True):
    b.need(type(rows) is list and (bool(rows) or not nonempty), label + ' rows')
    result = {}
    for row in rows:
        b.need(type(row) is dict and {'path', 'bytes', 'sha256'} <= row.keys(), label + ' exact row')
        path = b.safe_path(row['path'])
        b.need(path not in result, label + ' duplicate path')
        b.need(type(row['bytes']) is int and row['bytes'] >= 0 and type(row['sha256']) is str and HEX64.fullmatch(row['sha256']), label + ' content identity')
        snapshot.verify(row)
        if 'git_blob' in row:
            b.need(snapshot.ref(path) == row['git_blob'], label + ' Git identity')
        # A historical commit is provenance, never an instruction to read another
        # tree. The selected bytes must be present in this exact current tree.
        result[path] = row
    return result


def _same(left, right):
    return left['path'] == right['path'] and left['bytes'] == right['bytes'] and left['sha256'].lower() == right['sha256'].lower()


def _id(document, field, expected):
    fields = (field, 'counter_task_id', 'task_id') if field == 'counter_reviewer_task_id' else (field, 'task_id')
    present = [document[name] for name in fields if name in document]
    b.need(present and all(value == expected for value in present), 'locked role identity correspondence or task identity disagreement')


def _counter_lock_id(document, field, expected):
    """Read worker/producer only on the observed independent-C root protocol.

    Canonical IDs still bind to the externally selected component. Task syntax
    is not proof of authenticity; neither prose nor other manifests supply IDs.
    """
    b.need(field in ('counter_reviewer_task_id', 'producer_task_id'), 'C lock identity field')
    fields = ('counter_reviewer_task_id', 'counter_task_id', 'task_id') if field == 'counter_reviewer_task_id' else ('producer_task_id',)
    if any(name in document for name in ('C_task_id', 'P_task_id', 'P_root')):
        b.need(type(document.get('schema_version')) is int and document['schema_version'] == 1
               and document.get('role') == 'independent M6 counter-review'
               and not any(name in document for name in ('schema', 'worker', 'producer')),
               'unsupported or mixed C_task_id/P_task_id alias protocol')
        b.need(all(type(document.get(name)) is str and COUNTER_TASK_ID.fullmatch(document[name]) for name in ('C_task_id', 'P_task_id')),
               'C_task_id/P_task_id require exact canonical task identities')
        b.need(document['C_task_id'] != document['P_task_id'], 'C_task_id/P_task_id require distinct P/C identities')
        b.need('P_root' in document, 'C explicit P_root upstream freeze missing')
        fields += ('C_task_id', 'canonical_task_id') if field == 'counter_reviewer_task_id' else ('P_task_id',)
    if 'worker' in document or 'producer' in document:
        b.need(document.get('schema') == 'm6-independent-counter-review-output-locks-v1' and document.get('role') == 'independent C', 'unsupported C identity alias schema or role')
        b.need(all(type(document.get(name)) is str and COUNTER_TASK_ID.fullmatch(document[name]) for name in ('worker', 'producer')), 'C aliases require exact canonical task identities')
        b.need(document['worker'] != document['producer'], 'C aliases require distinct P/C identities')
        b.need('exact_producer_root' in document, 'C explicit upstream freeze missing')
        fields += ('worker',) if field == 'counter_reviewer_task_id' else ('producer',)
    present = [document[name] for name in fields if name in document]
    label = 'locked role identity correspondence or task identity disagreement' if field == 'counter_reviewer_task_id' else 'C-to-P locked identity correspondence'
    b.need(present and all(value == expected for value in present), label)


def _counter_producer(snapshot, document, producer, producer_root):
    _counter_lock_id(document, 'producer_task_id', producer)
    for field in ('input_freeze_ref', 'exact_producer_root', 'P_root', 'producer_output_lock'):
        if field in document:
            row = document[field]
            b.need(type(row) is dict and {'path', 'bytes', 'sha256'} <= row.keys() and type(row['path']) is str and type(row['bytes']) is int and type(row['sha256']) is str and HEX64.fullmatch(row['sha256']) and _same(row, producer_root), 'C explicit upstream freeze mismatch')
            if 'commit' in row:
                b.need(type(row['commit']) is str and b.OID.fullmatch(row['commit']), 'C explicit upstream commit provenance')
            _rows(snapshot, [row], 'C explicit upstream freeze')


def _role(snapshot, lock_row, identity, field):
    _rows(snapshot, [lock_row], 'role root')
    b.need(lock_row['path'].endswith('/output-locks.json'), 'exact role output lock path')
    lock = snapshot.doc(lock_row['path'])
    if field == 'counter_reviewer_task_id':
        _counter_lock_id(lock, field, identity)
    else:
        _id(lock, field, identity)
    b.need(not ('files' in lock and 'outputs' in lock), 'ambiguous role output list')
    outputs = _rows(snapshot, lock.get('files', lock.get('outputs')), 'role output')
    inputs = [path for path in outputs if path.endswith('/input-locks.json')]
    b.need(len(inputs) == 1, 'one exact role input manifest')
    if 'input_lock' in lock:
        row = lock['input_lock']
        b.need(type(row) is dict and {'path', 'bytes', 'sha256'} <= row.keys() and type(row['path']) is str and type(row['bytes']) is int and type(row['sha256']) is str and HEX64.fullmatch(row['sha256']) and _same(row, outputs[inputs[0]]), 'role input_lock and selected input manifest disagree')
        _rows(snapshot, [row], 'role declared input_lock')
        if 'commit' in row:
            b.need(type(row['commit']) is str and b.OID.fullmatch(row['commit']), 'role input_lock commit provenance')
    return lock, outputs, snapshot.doc(inputs[0])


def _selected_edges(snapshot, selected, input_manifest):
    b.need(type(selected) is list and selected, 'selected role direct input rows')
    candidates = list(b.collect_rows(input_manifest))
    for row in selected:
        b.need(type(row) is dict and {'path', 'bytes', 'sha256'} <= row.keys() and any(_same(row, candidate) for candidate in candidates), 'unstated role direct input')
    return _rows(snapshot, selected, 'selected role direct input')


def _role_group_edges(snapshot, ai, component, groups, poutputs, pinputs,
                      coutputs, cinputs, adjudicator):
    """Observed single-component A role groups plus its explicit P selectors.

    Reading attestations never select edges. Only the locked A indices and C
    manifest selectors do. Historical originals retain their exact declared
    readers through selected current reading views, without replaying history.
    """
    b.need(ai.get('format') == 'combined-final-adjudication-inputs/v1' and ai.get('role') == 'adjudicator', 'observed role-group A input format')
    _id(ai, 'adjudicator_task_id', adjudicator)
    b.need(all(ai.get(field) == component[field] for field in ('producer_task_id', 'counter_reviewer_task_id')), 'A input participating role identities')
    roles = {}
    for group in groups:
        b.need(type(group) is dict and set(group) == {'role', 'task_id', 'root', 'children', 'actual_reading'} and group['role'] in ('producer', 'counter-reviewer') and group['role'] not in roles, 'exact unique actual role group')
        roles[group['role']] = group
    b.need(set(roles) == {'producer', 'counter-reviewer'}, 'one actual P and C role group')
    for role, field, root_field, outputs, inputs in (
            ('producer', 'producer_task_id', 'producer_output_lock', poutputs, pinputs),
            ('counter-reviewer', 'counter_reviewer_task_id', 'counter_output_lock', coutputs, cinputs)):
        group = roles[role]
        b.need(group['task_id'] == component[field], 'role-group task identity mismatch')
        roots = _rows(snapshot, [group['root']], 'A role-group root')
        b.need(len(roots) == 1 and _same(group['root'], component[root_field]), 'A role-group selected root mismatch')
        children = _rows(snapshot, group['children'], 'A role-group child')
        b.need(set(children) == set(outputs) and all(_same(row, outputs[path]) for path, row in children.items()), 'A role-group must select every exact own role output')
        b.need(type(group['actual_reading']) is str and bool(group['actual_reading'].strip()), 'role-group reading statement')
        b.need(inputs.get('role') == role, 'role-group input role mismatch')
        _id(inputs, field, component[field])
    pmanifest = next(row for path, row in poutputs.items() if path.endswith('/input-locks.json'))
    def same_manifest(row):
        return (type(row) is dict and {'path', 'bytes', 'sha256'} <= row.keys()
                and type(row['bytes']) is int and type(row['sha256']) is str
                and HEX64.fullmatch(row['sha256']) and _same(row, pmanifest)
                and ('git_blob' not in row or (type(row['git_blob']) is str
                     and b.OID.fullmatch(row['git_blob'])
                     and row['git_blob'] == snapshot.ref(pmanifest['path']))))
    dep = ai.get('existing_exact_dependency_index')
    b.need(type(dep) is dict and set(dep) <= {'locked_manifest', 'current_direct_inputs_pointer', 'selected_current_indices', 'historical_originals_pointer', 'selected_historical_indices', 'current_identity_rows_verified', 'historical_identity_rows_verified_at_recorded_commit', 'actual_A_reading_scope', 'clarifications'} and same_manifest(dep.get('locked_manifest')), 'A selected P dependency manifest mismatch')
    b.need(dep.get('current_direct_inputs_pointer') == '/current_direct_inputs' and dep.get('historical_originals_pointer') == '/historical_selected_originals', 'exact A dependency pointers')
    selected = {}
    for field, indices_field in (('current_direct_inputs', 'selected_current_indices'), ('historical_selected_originals', 'selected_historical_indices')):
        rows, indices = pinputs.get(field), dep.get(indices_field)
        b.need(type(rows) is list and rows and type(indices) is list and all(type(value) is int for value in indices) and indices == list(range(len(rows))), 'explicit complete ordered A dependency selection')
        selected[field] = [rows[value] for value in indices]
    current = _rows(snapshot, selected['current_direct_inputs'], 'A selected current dependency')
    cselection = cinputs.get('selected_producer_manifest')
    b.need(type(cselection) is dict and set(cselection) <= {'path', 'sha256', 'current_direct_inputs_selectors', 'target_bases_selector', 'interface_bases_selectors', 'historical_selected_originals_selectors', 'source_inputs_selector', 'source_basis_guards_selector', 'authenticated_ranges_selector', 'identities_checked', 'no_whole_chain_mirror'} and cselection.get('path') == pmanifest['path'] and type(cselection.get('sha256')) is str and cselection['sha256'].lower() == pmanifest['sha256'].lower(), 'C selected P dependency manifest mismatch')
    for field in ('current_direct_inputs', 'historical_selected_originals'):
        b.need(cselection.get(field + '_selectors') == ['/' + field + '/' + str(value) for value in range(len(selected[field]))], 'C and A dependency selections must match exactly')
    pedge_rows = list(current.values())
    for field in ('target_bases', 'source_inputs', 'interfaces'):
        declared = _rows(snapshot, pinputs.get(field), 'P explicit ' + field, nonempty=field != 'interfaces')
        rows = ai[field]
        b.need(len(rows) == len(declared) and all(row['path'] in declared and _same(row, declared[row['path']]) for row in rows), 'A and P direct source target interface correspondence')
        pedge_rows.extend(rows)
    b.need(cselection.get('target_bases_selector') == '/target_bases/0 through /target_bases/' + str(len(ai['target_bases']) - 1) and cselection.get('interface_bases_selectors') == ['/interfaces/' + str(value) for value in range(len(ai['interfaces']))], 'explicit complete C target and interface selectors')
    b.need(all(cselection.get(field + '_selector') == '/' + field for field in ('source_inputs', 'source_basis_guards', 'authenticated_ranges')), 'explicit C source and range selectors')
    guards = pinputs.get('source_basis_guards')
    b.need(type(guards) is list and guards == ai.get('source_basis_guards') and all(type(row) is dict and {'path', 'git_blob'} <= row.keys() and type(row['path']) is str and type(row['git_blob']) is str and b.OID.fullmatch(row['git_blob']) for row in guards), 'role-group source basis guard rows')
    b.need(len(guards) == len(snapshot.admission_guards) and {row['path']: row['git_blob'] for row in guards} == snapshot.admission_guards, 'role-group source basis guards correspondence')
    ranges = ai.get('authenticated_ranges_reference')
    b.need(type(ranges) is dict and same_manifest(ranges.get('locked_manifest')) and ranges.get('pointer') == '/authenticated_ranges' and type(pinputs.get('authenticated_ranges')) is dict, 'A explicit authenticated range reader correspondence')
    prows = _rows(snapshot, cinputs.get('producer_files'), 'C selected P files')
    expected = {component['producer_output_lock']['path']: component['producer_output_lock'], **poutputs}
    b.need(set(prows) == set(expected) and all(_same(row, expected[path]) for path, row in prows.items()), 'C must select exact P root and every own output')
    histories = selected['historical_selected_originals']
    historical_paths = set()
    views = [snapshot.doc(path) for path in current if path.endswith('.reading.json')]
    for row in histories:
        b.need(type(row) is dict and {'path', 'bytes', 'sha256', 'commit', 'git_blob', 'selected_record_pointers'} <= row.keys(), 'explicit historical original reader')
        path = b.safe_path(row['path'])
        b.need(path not in historical_paths and type(row['bytes']) is int and row['bytes'] >= 0 and type(row['sha256']) is str and HEX64.fullmatch(row['sha256']) and all(type(row[name]) is str and b.OID.fullmatch(row[name]) for name in ('commit', 'git_blob')), 'historical original content and Git identities')
        historical_paths.add(path)
        pointers = row['selected_record_pointers']
        b.need(type(pointers) is list and pointers and all(type(pointer) is str and re.fullmatch(r'/item_records/(0|[1-9][0-9]*)', pointer) for pointer in pointers) and len(set(pointers)) == len(pointers), 'explicit unique historical record selectors')
        matches = [view for view in views if type(view.get('original')) is dict and {'path', 'bytes', 'sha256'} <= view['original'].keys() and type(view['original']['sha256']) is str and _same(view['original'], row)]
        b.need(len(matches) == 1 and matches[0].get('kind') == 'literary-judgment-reading-v1' and matches[0].get('source_git_commit') == row['commit'], 'selected current reading view must bind exact historical original reader')
        records = matches[0].get('document', {}).get('item_records')
        b.need(type(records) is list and all(int(pointer.rsplit('/', 1)[1]) < len(records) for pointer in pointers), 'historical selectors require their explicit current reading-view records')
        metadata = snapshot.git('ls-tree', '-z', row['commit'], '--', path)
        b.need(metadata == ('100644 blob ' + row['git_blob'] + '\t' + path + '\0').encode(), 'historical original exact Git mode type path and blob identity mismatch')
    return (_selected_edges(snapshot, pedge_rows, pinputs),
            _selected_edges(snapshot, list(prows.values()), cinputs))



def _flat_chain_edges(snapshot, ai, component, plock, poutputs, pinputs,
                      clock, coutputs, cinputs, adjudicator, index, index_identity):
    """Observed explicit A chain and matching P/C direct partitions only.

    No reading boolean selects dependencies, and no selected support document's
    internal references are followed. Recorded commits remain provenance;
    exact current blob/bytes/SHA identities are checked by the existing reader.
    """
    b.need(type(ai.get('schema_version')) is int and ai['schema_version'] == 1
           and ai.get('role') == 'adjudicator' and 'format' not in ai,
           'observed flat-chain A input format')
    _id(ai, 'adjudicator_task_id', adjudicator)
    if 'canonical_task_id' in ai:
        b.need(ai['canonical_task_id'] == adjudicator, 'flat-chain A canonical task identity disagreement')
    b.need(all(ai.get(field) == component[field] for field in ('producer_task_id', 'counter_reviewer_task_id')),
           'flat-chain A participating role identities')
    for document, role, field, identity in (
            (plock, 'producer', 'producer_task_id', component['producer_task_id']),
            (pinputs, 'producer', 'producer_task_id', component['producer_task_id']),
            (clock, 'counter-reviewer', 'counter_reviewer_task_id', component['counter_reviewer_task_id']),
            (cinputs, 'counter-reviewer', 'counter_reviewer_task_id', component['counter_reviewer_task_id'])):
        b.need(document.get('role') == role, 'flat-chain actual role mismatch')
        _id(document, field, identity)
        if 'canonical_task_id' in document:
            b.need(document['canonical_task_id'] == identity, 'flat-chain canonical task identity disagreement')
    b.need(cinputs.get('producer_task_id') == component['producer_task_id'], 'flat-chain C-to-P input identity correspondence')

    def rows(value, label):
        b.need(type(value) is list, label + ' rows')
        for row in value:
            b.need(type(row) is dict, label + ' exact row')
            if 'commit' in row:
                b.need(type(row['commit']) is str and b.OID.fullmatch(row['commit']), label + ' commit provenance')
            if 'git_blob' in row:
                b.need(type(row['git_blob']) is str and b.OID.fullmatch(row['git_blob']), label + ' Git identity')
        return _rows(snapshot, value, label)

    expected = {component['producer_output_lock']['path']: component['producer_output_lock'],
                component['counter_output_lock']['path']: component['counter_output_lock'],
                **poutputs, **coutputs}
    rows(list(expected.values()), 'flat-chain actual roots and children')
    chain = rows(ai.get('complete_locked_P_C_chain'), 'A complete P/C chain')
    b.need(len(expected) == 8 and set(chain) == set(expected)
           and all(_same(row, expected[path]) for path, row in chain.items()),
           'A complete chain must select the exact two roots and all six own children')
    prows = rows(cinputs.get('producer_artifacts'), 'C selected P artifacts')
    expected_p = {component['producer_output_lock']['path']: component['producer_output_lock'], **poutputs}
    b.need(set(prows) == set(expected_p) and all(_same(row, expected_p[path]) for path, row in prows.items()),
           'C must select exact P root and every own output')
    access = cinputs.get('source_access')
    b.need(type(access) is dict and access.get('guard_git_blobs') == snapshot.admission_guards,
           'flat-chain C source basis guards')
    source_selections = []
    required_units = {TARGET.fullmatch(row['path'])[1] for row in ai['target_inputs']}
    for document, declaration in ((ai, ai.get('external_source_index')),
                                   (pinputs, pinputs.get('external_source_index')),
                                   (cinputs, access.get('external_index'))):
        if document is not cinputs:
            b.need(document.get('source_guard_git_blobs') == snapshot.admission_guards,
                   'flat-chain A/P source basis guards')
        b.need(type(declaration) is dict and set(declaration) == {'path', 'bytes', 'sha256'}
               and type(declaration['path']) is str and bool(declaration['path'].strip())
               and type(declaration['bytes']) is int and declaration['bytes'] == index_identity['bytes']
               and type(declaration['sha256']) is str and declaration['sha256'].lower() == index_identity['sha256'],
               'flat-chain explicit external source index identity')
        source_inputs = document.get('source_inputs')
        b.need(type(source_inputs) is list, 'flat-chain explicit source input rows')
        selection = {}
        for row in source_inputs:
            b.need(type(row) is dict and type(row.get('path')) is str, 'flat-chain source input row')
            entries = [(kind, entry) for kind, entry in index['files'].items() if entry['path'] == row['path']]
            b.need(len(entries) == 1, 'flat-chain source kind correspondence')
            kind, entry = entries[0]
            if 'kind' in row:
                b.need(row['kind'] == kind, 'flat-chain explicit source kind mismatch')
            b.need('selected_ranges' in row, 'flat-chain explicit selected source ranges required')
            if 'selected_ranges' in row:
                ranges = row['selected_ranges']
                b.need(type(ranges) is list and ranges, 'flat-chain explicit selected source ranges')
                units = set()
                for selected_range in ranges:
                    b.need(type(selected_range) is dict and set(selected_range) == {'source_unit_id', 'offset', 'bytes', 'rows', 'sha256'},
                           'flat-chain exact selected source range fields')
                    unit = selected_range['source_unit_id']
                    b.need(type(unit) is str and unit in entry['ranges'] and unit not in units,
                           'flat-chain unique admitted source range unit')
                    units.add(unit)
                    admitted_range = entry['ranges'][unit]
                    b.need(all(type(selected_range[field]) is int and selected_range[field] == admitted_range[field] for field in ('offset', 'bytes', 'rows'))
                           and type(selected_range['sha256']) is str and selected_range['sha256'].lower() == admitted_range['sha256'],
                           'flat-chain selected source range identity')
                b.need(required_units <= units, 'flat-chain target requires an explicitly selected source range')
                b.need(row['path'] not in selection, 'flat-chain duplicate source selection file')
                selection[row['path']] = units
        source_selections.append(selection)
    b.need(source_selections[0] == source_selections[1] == source_selections[2],
           'flat-chain A/P/C selected source ranges disagree')
    selected = []
    for afield, role_field in (('source_inputs', 'source_inputs'), ('target_inputs', 'target_inputs'),
                               ('interfaces', 'interface_inputs'), ('selected_support_inputs', 'selected_support_inputs'),
                               ('inherited_previous_A', 'inherited_previous_A')):
        declared = rows(ai.get(afield), 'A explicit ' + afield)
        for manifest in (pinputs, cinputs):
            actual = rows(manifest.get(role_field), 'role explicit ' + role_field)
            b.need(set(actual) == set(declared) and all(_same(row, actual[path]) for path, row in declared.items()),
                   'A/P/C explicit direct partition correspondence: ' + afield)
        selected.extend(declared.values())
    b.need(len(selected) == len({row['path'] for row in selected}), 'duplicate flat-chain direct dependency across partitions')
    # Every present canonical target list is an assertion, never a fallback.
    for document in (ai, pinputs, cinputs):
        if 'target_bases' in document:
            canonical = rows(document['target_bases'], 'canonical target base')
            targets = rows(document.get('target_inputs'), 'alias target input')
            b.need(set(canonical) == set(targets) and all(_same(row, targets[path]) for path, row in canonical.items()),
                   'target_bases and target_inputs disagree')
    return (_selected_edges(snapshot, selected, pinputs),
            _selected_edges(snapshot, [*prows.values(), *selected], cinputs))


def _retained_scope(snapshot, declaration, bases, poutputs, pedges, cedges, delta_path):
    """Bind A's zero-delta selection to current P inputs and one locked judgment.

    The actual P/C/A read and dispose of the readable domain original. This
    verifies its direct ownership/selection only, never its literary meaning.
    """
    b.need(type(declaration) is dict and set(declaration) == {'target_bases', 'producer_retention_output'}, 'explicit retained scope and P judgment required')
    rows = declaration['target_bases']
    b.need(type(rows) is list and rows and all(type(row) is dict and type(row.get('path')) is str and row['path'] in bases for row in rows), 'nonempty retained current target scope')
    retained = _rows(snapshot, rows, 'retained target base')
    for path, row in retained.items():
        b.need(path in bases and _same(row, bases[path]) and path in pedges and _same(row, pedges[path]), 'retained scope must match A and selected P current target bases')
    carrier = declaration['producer_retention_output']
    b.need(type(carrier) is dict and type(carrier.get('path')) is str and carrier['path'] in poutputs and carrier['path'] != delta_path and not carrier['path'].endswith('/input-locks.json'), 'retention judgment must be a nonempty own locked P output')
    selected = _rows(snapshot, [carrier], 'P retention judgment')
    carrier_path = next(iter(selected))
    b.need(carrier['bytes'] > 0 and _same(carrier, poutputs[carrier_path]), 'retention judgment must be a nonempty own locked P output')
    b.need(carrier_path in cedges and _same(carrier, cedges[carrier_path]), 'C must select exact locked P retention judgment')
    return {'target_bases': [snapshot.evidence(path) for path in retained], 'producer_retention_output': snapshot.evidence(carrier_path)}



def _nested_base_view(change, delta_revision):
    """Read only the complete observed V13 nested identity group in memory.

    The frozen delta remains authority; this view reuses the existing exact
    current-base and authenticated selected-paragraph checks without changing
    its bytes, role responsibility or delta path/pointer provenance.
    """
    if 'base_target' not in change:
        return change
    required = {'path', 'source_paragraph_ids', 'source_line',
                'source_critical_sha256', 'source_patch_ids',
                'target_segment_id', 'base_git_revision', 'base_target'}
    aliases = {'source_anchors', 'sourceIDs', 'source_ids', 'paragraph_id',
               'patch_ids', 'source', 'target', 'target_baseline',
               'target_segment_ids'}
    b.need(required <= change.keys() and not (aliases & change.keys())
           and not any(key.startswith('base_') and key not in
                       {'base_git_revision', 'base_target'} for key in change),
           'complete unmixed observed V13 nested source/base identity fields required')
    descriptor = change['base_target']
    b.need(type(descriptor) is dict and set(descriptor) ==
           {'commit', 'path', 'git_blob', 'bytes', 'sha256'},
           'exact V13 nested base_target fields required')
    b.need(type(change['base_git_revision']) is str
           and b.OID.fullmatch(change['base_git_revision'])
           and change['base_git_revision'] == delta_revision
           and type(descriptor['commit']) is str
           and b.OID.fullmatch(descriptor['commit'])
           and descriptor['commit'] == change['base_git_revision'],
           'nested change, target and delta base revision provenance conflict')
    b.need(type(change['path']) is str and TARGET.fullmatch(change['path'])
           and type(descriptor['path']) is str
           and descriptor['path'] == change['path'],
           'nested base_target exact change path mismatch')
    b.need(type(descriptor['git_blob']) is str
           and b.OID.fullmatch(descriptor['git_blob'])
           and type(descriptor['bytes']) is int and descriptor['bytes'] >= 0
           and type(descriptor['sha256']) is str
           and HEX64.fullmatch(descriptor['sha256']),
           'nested base_target content and Git identity types')
    source_ids, patches = change['source_paragraph_ids'], change['source_patch_ids']
    b.need(type(source_ids) is list and len(source_ids) == 1
           and type(source_ids[0]) is str and bool(source_ids[0])
           and type(change['target_segment_id']) is str
           and bool(change['target_segment_id'])
           and type(change['source_line']) is int and change['source_line'] > 0
           and type(change['source_critical_sha256']) is str
           and HEX64.fullmatch(change['source_critical_sha256'])
           and type(patches) is list
           and all(type(value) is str and bool(value) for value in patches)
           and len(set(patches)) == len(patches),
           'nested source paragraph, line, hash, target and patch identity types')
    return {**change, 'base_git_blob': descriptor['git_blob'],
            'base_file_bytes': descriptor['bytes'],
            'base_file_sha256': descriptor['sha256'], 'patch_ids': patches}


def _flat_patch_view(change, delta_revision):
    """Read the observed complete flat source_patch_ids group without edits.

    Canonical, nested and source_anchors protocols retain their old readers.
    Only the missing flat patch spelling is normalized; every source/current
    target check below still authenticates the frozen change independently.
    """
    flat_base = {'base_git_revision', 'base_git_blob',
                 'base_file_bytes', 'base_file_sha256'}
    if ('base_target' in change or 'source_anchors' in change
            or 'patch_ids' in change or 'source_patch_ids' not in change
            or not (flat_base & change.keys())):
        return change
    required = {'path', 'source_paragraph_ids', 'source_line',
                'source_critical_sha256', 'source_patch_ids',
                'target_segment_id'} | flat_base
    aliases = {'sourceIDs', 'source_ids', 'paragraph_id', 'source',
               'target', 'target_baseline', 'target_segment_ids'}
    b.need(required <= change.keys() and not (aliases & change.keys())
           and not any(key.startswith('base_') and key not in flat_base
                       for key in change),
           'complete unmixed observed V13 flat source/base identity fields required')
    b.need(type(change['base_git_revision']) is str
           and b.OID.fullmatch(change['base_git_revision'])
           and change['base_git_revision'] == delta_revision,
           'flat change and delta base revision provenance conflict')
    b.need(type(change['path']) is str and TARGET.fullmatch(change['path'])
           and type(change['base_git_blob']) is str
           and b.OID.fullmatch(change['base_git_blob'])
           and type(change['base_file_bytes']) is int
           and change['base_file_bytes'] >= 0
           and type(change['base_file_sha256']) is str
           and HEX64.fullmatch(change['base_file_sha256']),
           'flat target path, content and Git identity types')
    source_ids, patches = change['source_paragraph_ids'], change['source_patch_ids']
    b.need(type(source_ids) is list and len(source_ids) == 1
           and type(source_ids[0]) is str and bool(source_ids[0])
           and type(change['target_segment_id']) is str
           and bool(change['target_segment_id'])
           and type(change['source_line']) is int and change['source_line'] > 0
           and type(change['source_critical_sha256']) is str
           and HEX64.fullmatch(change['source_critical_sha256'])
           and type(patches) is list
           and all(type(value) is str and bool(value) for value in patches)
           and len(set(patches)) == len(patches),
           'flat source paragraph, line, hash, target and patch identity types')
    return {**change, 'patch_ids': patches}


def _git_show_target(snapshot, descriptor, current_base, selected):
    """Observed V03 historical reader is provenance, not an old-object dependency.

    A explicitly selects the current base. Exact matching bytes/hash prove that
    it supplies the frozen target descriptor's payload without opening old Git.
    """
    required = {'reader', 'revision', 'path', 'bytes', 'sha256'}
    b.need(type(descriptor) is dict and set(descriptor) == required, 'exact git-show target descriptor fields')
    b.need(descriptor['reader'] == 'git-show' and type(descriptor['revision']) is str and b.OID.fullmatch(descriptor['revision']), 'explicit git-show target reader and revision')
    b.need(type(descriptor['sha256']) is str and _same(descriptor, current_base), 'explicit git-show target base identity')
    _rows(snapshot, [descriptor], 'explicit git-show target base')
    key = (descriptor['revision'], descriptor['path'])
    if key not in selected:
        selected[key] = {'original_target_descriptor': copy.deepcopy(descriptor), 'current_base': snapshot.evidence(descriptor['path']), 'historical_object_read': False}


def _index(snapshot, index_path, index_sha256):
    b.need(index_sha256 == PINNED_SOURCE_INDEX_SHA256, 'unsupported source index identity; exact admitted v2 index required')
    raw = pathlib.Path(index_path).read_bytes()
    b.need(b.sha(raw) == index_sha256, 'external source index hash')
    index = b.strict_json(raw)
    b.need(index.get('format') == 'pinned-source-ranges/v1', 'source index format')
    b.need(snapshot.admission_guards and snapshot.admission_guards == index['guards'], 'snapshot admission correspondence')
    b.need(snapshot.admitted == {row['path']: row for row in index['files'].values()}, 'snapshot admitted source correspondence')
    source.check_basis(snapshot)
    return index


def _title_delta(snapshot, component, plock, poutputs, pedges, cedges,
                 bases, index, producer, delta_paths):
    """One observed separate title original, explicitly selected by real A.

    The P root declares its exact own output. C and A directly select those
    bytes. Omission is a failure, never permission to install body-only.
    """
    candidate = plock.get('candidate', {})
    b.need(type(candidate) is dict, 'P candidate declaration')
    declared = candidate.get('title_change_file')
    title_outputs = [path for path in poutputs if path.endswith('/title-change.json')]
    selected_fields = {'title_change_file', 'accepted_title_change_pointers'}
    if declared is None:
        b.need(not title_outputs and not (selected_fields & set(component)), 'undeclared or unselected separate title output')
        return None
    b.need(selected_fields <= component.keys(), 'A must explicitly select declared P title candidate')
    row = component['title_change_file']
    b.need(type(row) is dict and type(declared) is dict and {'path', 'bytes', 'sha256'} <= row.keys() and {'path', 'bytes', 'sha256'} <= declared.keys() and _same(row, declared), 'A title selection must match declared P original')
    selected = _rows(snapshot, [row], 'selected title delta')
    path = next(iter(selected))
    b.need(title_outputs == [path] and path not in delta_paths and path in poutputs and _same(row, poutputs[path]), 'title must be one distinct own locked P output')
    b.need(path in cedges and _same(row, cedges[path]), 'C must directly select exact locked P title original')
    b.need(component['accepted_title_change_pointers'] == ['/changes/0'], 'A must accept the one exact title pointer once')
    delta = snapshot.doc(path)
    _id(delta, 'producer_task_id', producer)
    b.need(type(delta.get('schema_version')) is int and delta['schema_version'] == 1 and delta.get('role') == 'producer', 'observed separate title delta schema')
    b.need(type(delta.get('base_git_revision')) is str and b.OID.fullmatch(delta['base_git_revision']), 'title delta base revision provenance')
    changes = delta.get('changes')
    b.need(type(changes) is list and len(changes) == 1 and type(changes[0]) is dict, 'one exact title change')
    change = changes[0]
    required = {'path', 'pointer', 'source_unit_id', 'source_heading_anchor',
                'source_line', 'source_title_zh', 'heading_critical',
                'source_anchor_sha256', 'source_unit_critical_sha256',
                'base_git_revision', 'base_file_bytes', 'base_file_sha256',
                'base_git_blob', 'before', 'after', 'before_utf8_sha256',
                'after_utf8_sha256', 'reason'}
    b.need(required <= set(change) <= required | {'patch_ids'} and change['pointer'] == '/chapter_title_en', 'exact observed title fields; no segment or source mutation')
    target = change['path']
    b.need(type(target) is str and TARGET.fullmatch(target) and target in bases, 'title outside exact target allowlist')
    b.need(target in pedges and _same(pedges[target], bases[target]), 'P must directly select current title target base')
    source_path = index['files']['units']['path']
    b.need(source_path in pedges and _same(pedges[source_path], index['files']['units']), 'P must directly select authenticated source units original')
    b.need(type(change['base_git_revision']) is str and change['base_git_revision'] == delta['base_git_revision'], 'title change and delta base revision provenance conflict')
    b.need(type(change['base_file_bytes']) is int and change['base_file_bytes'] == bases[target]['bytes'] and type(change['base_file_sha256']) is str and change['base_file_sha256'].lower() == bases[target]['sha256'].lower(), 'title current target base identity mismatch')
    b.need(type(change['base_git_blob']) is str and b.OID.fullmatch(change['base_git_blob']) and change['base_git_blob'] == snapshot.ref(target), 'title current target Git identity mismatch')
    for name in ('before', 'after'):
        b.need(type(change[name]) is str and type(change[name + '_utf8_sha256']) is str and b.sha(change[name].encode()) == change[name + '_utf8_sha256'].lower(), 'title exact UTF-8 content identity')
    b.need(change['before'] != change['after'] and bool(change['after'].strip()), 'title requires exact nonempty changed strings')
    delta_paths.add(path)
    return row, change



def _unit_note_change(snapshot, change, pedges, bases, index):
    """Only complete existing unit.notes string replacement, no field aliases."""
    required = {'path', 'pointer', 'target_unit_id', 'source_unit_id',
                'source_unit_critical_sha256', 'source_paragraph_ids', 'source_anchors',
                'base_git_revision', 'base_file_bytes', 'base_file_sha256', 'base_git_blob',
                'op', 'before_present', 'before', 'after_present', 'after',
                'before_utf8_sha256', 'after_utf8_sha256'}
    b.need(set(change) == required and change['pointer'] == '/notes', 'exact unit-note replacement fields; no segment/title/alias fields')
    path = change['path']; unit = TARGET.fullmatch(path)[1]
    b.need(change['target_unit_id'] == change['source_unit_id'] == unit, 'unit-note exact whole-unit identity')
    b.need(path in pedges and _same(pedges[path], bases[path]), 'unit-note P must directly select current whole target base')
    for kind in ('units', 'paragraphs'):
        row = index['files'][kind]
        b.need(row['path'] in pedges and _same(pedges[row['path']], row), 'unit-note P must directly select authenticated source ' + kind)
    b.need(type(change['base_file_bytes']) is int and change['base_file_bytes'] == bases[path]['bytes'] and type(change['base_file_sha256']) is str and change['base_file_sha256'].lower() == bases[path]['sha256'].lower(), 'unit-note current whole target base mismatch')
    b.need(type(change['base_git_blob']) is str and b.OID.fullmatch(change['base_git_blob']) and change['base_git_blob'] == snapshot.ref(path), 'unit-note current whole target Git identity mismatch')
    b.need(change['op'] == 'replace' and change['before_present'] is True and change['after_present'] is True, 'unit-note only existing present-to-present replacement')
    for name in ('before', 'after'):
        b.need(type(change[name]) is str and bool(change[name].strip()), 'unit-note complete nonempty strings required')
        b.need(type(change[name + '_utf8_sha256']) is str and b.sha(change[name].encode()) == change[name + '_utf8_sha256'].lower(), 'unit-note exact full-value ' + name + ' hash mismatch')
    b.need(change['before'] != change['after'], 'unit-note requires changed complete value')


def _unit_note_operation(change, source_unit, paragraphs, document):
    unit = source_unit['source_unit_id']
    b.need(change['target_unit_id'] == change['source_unit_id'] == unit == document['source_unit_id'], 'unit-note whole-unit correspondence')
    digest = change['source_unit_critical_sha256']
    b.need(type(digest) is str and digest.lower() == source_unit['critical_sha256'].lower() == document['source_critical_sha256'].lower(), 'unit-note complete critical unit basis mismatch')
    ids = change['source_paragraph_ids']; anchors = change['source_anchors']
    b.need(type(ids) is list and len(ids) == 1 and type(ids[0]) is str and ids[0] in paragraphs and paragraphs[ids[0]]['source_unit_id'] == unit, 'unit-note one actual affected source paragraph required')
    b.need(type(anchors) is list and len(anchors) == 1 and type(anchors[0]) is dict and set(anchors[0]) == {'source_paragraph_id', 'source_line', 'critical_sha256', 'patch_ids'}, 'unit-note one exact affected paragraph anchor required')
    anchor = anchors[0]; paragraph = paragraphs[ids[0]]
    b.need(anchor['source_paragraph_id'] == ids[0] and type(anchor['source_line']) is int and anchor['source_line'] == paragraph['source_line'], 'unit-note affected paragraph identity or line mismatch')
    b.need(type(anchor['critical_sha256']) is str and anchor['critical_sha256'].lower() == paragraph['critical_sha256'].lower() and type(anchor['patch_ids']) is list and anchor['patch_ids'] == paragraph['patch_ids'], 'unit-note affected paragraph hash or patch mismatch')
    return {key: change[key] for key in ('op', 'pointer', 'before_present', 'before', 'after_present', 'after')}


def _title_operation(change, source_unit, document):
    """Pure complete heading binding, independent of paragraph anchors."""
    unit = source_unit['source_unit_id']
    b.need(change['source_unit_id'] == unit and change['source_heading_anchor'] == unit + '#heading', 'title exact source heading identity')
    b.need(type(change['source_line']) is int and change['source_line'] == source_unit['source_line_start'], 'title source heading line mismatch')
    b.need(type(change['source_title_zh']) is str and change['source_title_zh'] == source_unit['title_zh'] and type(change['heading_critical']) is str and change['heading_critical'] == source_unit['heading_critical'], 'title source heading text mismatch')
    b.need(type(change['source_anchor_sha256']) is str and change['source_anchor_sha256'].lower() == source_unit['source_anchor_sha256'].lower() == b.sha(source_unit['heading_critical'].encode()), 'title source heading hash mismatch')
    b.need(type(change['source_unit_critical_sha256']) is str and change['source_unit_critical_sha256'].lower() == source_unit['critical_sha256'].lower() == document['source_critical_sha256'].lower(), 'title authenticated source unit basis mismatch')
    if 'patch_ids' in change:
        # SourceUnit.patch_ids is heading_record.patch_ids, not the union of
        # body paragraph patches in source-unit evidence summaries.
        for patch_ids in (change['patch_ids'], source_unit.get('patch_ids')):
            b.need(type(patch_ids) is list and all(type(value) is str and value for value in patch_ids) and len(set(patch_ids)) == len(patch_ids), 'title heading patch IDs require unique nonempty strings in a list')
        b.need(change['patch_ids'] == source_unit['patch_ids'], 'title heading patch identity mismatch')
    return {'op': 'replace', 'pointer': '/chapter_title_en', 'before_present': True,
            'before': change['before'], 'after_present': True, 'after': change['after']}


# Exact observed V12 final61 originals. This is representation admission only;
# subsequent original source/change/receipt/QA/guard checks still execute.
V12_FINAL61_PINS = {'data/editorial/m6/v12/volume-producer-final2-20261113/output-locks.json': {'path': 'data/editorial/m6/v12/volume-producer-final2-20261113/output-locks.json', 'bytes': 6968, 'sha256': '8e8c5ba7e25d8a9e3a650e98d61dd45525ab5b81763027be1930b427c5778fdb'}, 'data/editorial/m6/v12/volume-producer-final2-20261113/input-locks.json': {'path': 'data/editorial/m6/v12/volume-producer-final2-20261113/input-locks.json', 'bytes': 77637, 'sha256': '5f70e33db469c50a78b45f8f68d6a2d22153bf574680580202c459f25ee6f603'}, 'data/editorial/m6/v12/volume-counter-restart-20261113/output-locks.json': {'path': 'data/editorial/m6/v12/volume-counter-restart-20261113/output-locks.json', 'bytes': 6378, 'sha256': '9d90e3f45186ebb4ee2754ef88a2cefe956fa8d6b141f1d9b7757c61205da304'}, 'data/editorial/m6/v12/volume-counter-restart-20261113/input-locks.json': {'path': 'data/editorial/m6/v12/volume-counter-restart-20261113/input-locks.json', 'bytes': 10349, 'sha256': '7ec2a62a880b2bdb0ef858ce33f155f95301f380886286a7f758cf659252f405'}, 'data/editorial/m6/v12/volume-adjudication-restart-20261113/output-locks.json': {'path': 'data/editorial/m6/v12/volume-adjudication-restart-20261113/output-locks.json', 'bytes': 27167, 'sha256': 'ccbb2e38cb3384c3fcd8e841c0e6f03a67fd5436db047e7fe475bb5a385eb786'}, 'data/editorial/m6/v12/volume-adjudication-restart-20261113/input-locks.json': {'path': 'data/editorial/m6/v12/volume-adjudication-restart-20261113/input-locks.json', 'bytes': 61182, 'sha256': '06b2b33194841c451171e34bc1d3ca6e2ff35765c45e2ed365041ac3019d44c1'}}


def _v12_final61_observed(snapshot, path, document):
    if path != 'data/editorial/m6/v12/volume-adjudication-restart-20261113/output-locks.json':
        return False
    for row in V12_FINAL61_PINS.values():
        snapshot.verify(row)
    b.need(document == snapshot.doc(path), 'V12 original A document correspondence')
    return True


def _v12_final61_edges(snapshot, ai, component, plock, poutputs, pinputs,
                        clock, coutputs, cinputs, bases, source_rows, interfaces):
    """Resolve actual C selection of the exact P manifest, not fictional flat edges."""
    direct = _rows(snapshot, ai['direct_P_C_inputs'], 'V12 actual nine P/C files')
    expected = {component['producer_output_lock']['path']: component['producer_output_lock'],
                component['counter_output_lock']['path']: component['counter_output_lock'],
                **poutputs, **coutputs}
    b.need(len(direct) == 9 and set(direct) == set(expected) and
           all(_same(row, expected[path]) for path, row in direct.items()),
           'V12 complete exact P4/C3 children and two roots')
    p_manifest = plock['input_lock']
    cselected = _rows(snapshot, cinputs['input_locks'], 'V12 C explicit direct inputs')
    b.need(p_manifest['path'] in cselected and _same(p_manifest, cselected[p_manifest['path']])
           and all(path in cselected and _same(row, cselected[path]) for path, row in poutputs.items()),
           'V12 C exact complete current P selection')
    # Original C dependency_scope expressly selects the final P input target identities.
    # Both statements and their entire documents have been pinned by the caller.
    selected_targets = _rows(snapshot, pinputs['target_bases'], 'V12 P selected targets')
    selected_sources = _rows(snapshot, pinputs['source_inputs'], 'V12 P selected sources')
    selected_interfaces = _rows(snapshot, pinputs['interface_bases'], 'V12 P selected interfaces')
    for left, right in ((selected_targets, bases), (selected_sources, source_rows),
                        (selected_interfaces, interfaces)):
        b.need(set(left) == set(right) and all(_same(row, right[path]) for path, row in left.items()),
               'V12 exact shared source/target/interface identities')
    csource = _rows(snapshot, cinputs['source_inputs'], 'V12 C selected sources')
    b.need(set(csource) == set(source_rows) and all(_same(row, source_rows[path])
           for path, row in csource.items()), 'V12 C exact admitted sources')
    selected = {}
    for row in b.collect_rows(pinputs):
        path = row['path']
        b.need(path not in selected or _same(selected[path], row), 'V12 conflicting P input identities')
        selected[path] = row
    pedges = _selected_edges(snapshot, list(selected.values()), pinputs)
    # Only targets/interfaces are inherited through the authenticated exact P manifest;
    # no recursive history traversal and no attribution of P reading to C or A.
    cedges = dict(cselected)
    for group in (csource, selected_targets, selected_interfaces):
        for path, row in group.items():
            b.need(path not in cedges or _same(cedges[path], row), 'V12 C edge conflict')
            cedges[path] = row
    return pedges, cedges


# Exact observed V11 final338: technical representation only, never authored evidence.
V11_FINAL338_PINS = {'data/editorial/m6/v11/volume-producer-final-338-20261113/output-locks.json': {'path': 'data/editorial/m6/v11/volume-producer-final-338-20261113/output-locks.json', 'bytes': 6312, 'sha256': 'd03b83f22f2b2c3a37a939253f672abe5b104978ac9e4c1c710dfbd6dfa0e93d'}, 'data/editorial/m6/v11/volume-counter-final-338-20261113/output-locks.json': {'path': 'data/editorial/m6/v11/volume-counter-final-338-20261113/output-locks.json', 'bytes': 5750, 'sha256': '38a1780b603bf19b676844e754d976d561cd653d0db2ce2ed7d7af464a47b9ab'}, 'data/editorial/m6/v11/volume-adjudication-restart-20261113/output-locks.json': {'path': 'data/editorial/m6/v11/volume-adjudication-restart-20261113/output-locks.json', 'bytes': 9175, 'sha256': 'e3879c226ac89e54a59ace97c292db88c7587b80848e71923c3dcb9370e96a41'}, 'data/editorial/m6/v11/volume-producer-final-338-20261113/producer-reading.md': {'path': 'data/editorial/m6/v11/volume-producer-final-338-20261113/producer-reading.md', 'bytes': 4311, 'sha256': '9c43b4a4892872441b595d2fcfe623ba9a1fedb185cf599084d583430ca81192'}, 'data/editorial/m6/v11/volume-producer-final-338-20261113/reading-scope.md': {'path': 'data/editorial/m6/v11/volume-producer-final-338-20261113/reading-scope.md', 'bytes': 1740, 'sha256': 'd1b91054fe9dbc382b7ad6a361fb9cedad11ab23b274ae821b29adba884ca6de'}, 'data/editorial/m6/v11/volume-producer-final-338-20261113/input-locks.json': {'path': 'data/editorial/m6/v11/volume-producer-final-338-20261113/input-locks.json', 'bytes': 28553, 'sha256': '99bff003f76806cb870e425d270ddecd39f9d7cb17e4ac8d3d26b8c22878499d'}, 'data/editorial/m6/v11/volume-producer-final-338-20261113/changes.json': {'path': 'data/editorial/m6/v11/volume-producer-final-338-20261113/changes.json', 'bytes': 757649, 'sha256': '72fb5688f0cecdcd60eded2ef6c5d8705fbdc217c12359cd97b488a3bdb39559'}, 'data/editorial/m6/v11/volume-counter-final-338-20261113/counter-review.md': {'path': 'data/editorial/m6/v11/volume-counter-final-338-20261113/counter-review.md', 'bytes': 5955, 'sha256': '5a050e3cf111347d9557407115e800ef8eb53d969359ece636baa01f1aad9c30'}, 'data/editorial/m6/v11/volume-counter-final-338-20261113/reading-scope.json': {'path': 'data/editorial/m6/v11/volume-counter-final-338-20261113/reading-scope.json', 'bytes': 5594, 'sha256': '756215f332a7e024445fe35429bfac0dd7022fd640da6fb32c27966250c3a4f5'}, 'data/editorial/m6/v11/volume-counter-final-338-20261113/input-locks.json': {'path': 'data/editorial/m6/v11/volume-counter-final-338-20261113/input-locks.json', 'bytes': 21782, 'sha256': 'a3304ca1491cd03d314ef9d515eb19df15742d5829eb652b2a0358dbc439743f'}, 'data/editorial/m6/v11/volume-adjudication-restart-20261113/adjudication.md': {'path': 'data/editorial/m6/v11/volume-adjudication-restart-20261113/adjudication.md', 'bytes': 11604, 'sha256': '84642a9bf8d722604da29897856d1644068840dbc883276c90ddc73df072af07'}, 'data/editorial/m6/v11/volume-adjudication-restart-20261113/reading-scope.json': {'path': 'data/editorial/m6/v11/volume-adjudication-restart-20261113/reading-scope.json', 'bytes': 2113, 'sha256': '362d77052a84d75fbd21f16ec8c20fed4d1e8b9d7d6f37d52bf6ea4add620ec5'}, 'data/editorial/m6/v11/volume-adjudication-restart-20261113/input-locks.json': {'path': 'data/editorial/m6/v11/volume-adjudication-restart-20261113/input-locks.json', 'bytes': 5202, 'sha256': '9a1c2c925cb6288fab5518272ea4a0b81e0fcd2315a15b7a64f428be94c4924b'}, 'data/editorial/m6/v11/volume-producer-restart-20261113/input-locks.json': {'path': 'data/editorial/m6/v11/volume-producer-restart-20261113/input-locks.json', 'bytes': 227282, 'sha256': 'fa795d7a8e58f9082934b3f1424aaeedf38083b0a924a0b3535bb5c940aab746'}}
V11_FINAL338_A = 'data/editorial/m6/v11/volume-adjudication-restart-20261113/output-locks.json'
V11_FINAL338_P = 'data/editorial/m6/v11/volume-producer-final-338-20261113/output-locks.json'
V11_FINAL338_C = 'data/editorial/m6/v11/volume-counter-final-338-20261113/output-locks.json'
V11_FINAL338_INVENTORY = 'data/editorial/m6/v11/volume-producer-restart-20261113/input-locks.json'


def _v11_final338_observed(snapshot, path, document):
    if path != V11_FINAL338_A:
        return False
    for row in V11_FINAL338_PINS.values():
        snapshot.verify(row)
    b.need(document == snapshot.doc(path), 'V11 exact actual A object required')
    b.need(document['accepted_change_indices'] == list(range(338)) and
           document['mandatory_changes'] == [], 'V11 exact complete acceptance')
    return True


def _v11_final338_selection(snapshot, a, ai):
    # All originals remain untouched. Derive address selectors from actual A's
    # explicit indices, and base/source edges from P/C's identical fixed inventory.
    p, c = snapshot.doc(V11_FINAL338_P), snapshot.doc(V11_FINAL338_C)
    pi_path = next(r['path'] for r in p['outputs'] if r['path'].endswith('/input-locks.json'))
    ci_path = next(r['path'] for r in c['outputs'] if r['path'].endswith('/input-locks.json'))
    pi, ci = snapshot.doc(pi_path), snapshot.doc(ci_path)
    inventory = V11_FINAL338_PINS[V11_FINAL338_INVENTORY]
    b.need(_same(pi['original_complete_target_source_inventory'], inventory) and
           _same(ci['original_target_inventory'], inventory), 'V11 shared original inventory')
    original = snapshot.doc(V11_FINAL338_INVENTORY)
    b.need(ai['interfaces'] == pi['interfaces'], 'V11 current interface selection')
    expected = [V11_FINAL338_PINS[V11_FINAL338_P], *p['outputs'],
                V11_FINAL338_PINS[V11_FINAL338_C], *c['outputs']]
    direct = {r['path']:r for r in ai['inputs']}
    b.need(len(direct) == 12 and all(r['path'] in direct and _same(r, direct[r['path']])
           for r in expected), 'V11 actual A directly selects P4/C3 plus both roots')
    for row in ai['inputs']:
        snapshot.verify(row)
    b.need(_same(ci['producer_output_lock'], V11_FINAL338_PINS[V11_FINAL338_P]) and
           ci['producer_children'] == p['outputs'], 'V11 C actual complete selected P')
    b.need(pi['complete_object_selection'] == ci['complete_object_selection'],
           'V11 C same complete-object selection')
    delta = next(r for r in p['outputs'] if r['path'].endswith('/changes.json'))
    component = {'component_id':'v11-exact-final338',
                 'producer_task_id':a['producer_task_id'],
                 'counter_reviewer_task_id':a['counter_reviewer_task_id'],
                 'producer_output_lock':a['producer_output_lock'],
                 'counter_output_lock':a['counter_output_lock'], 'change_file':delta,
                 'accepted_change_pointers':['/changes/%d' % i for i in a['accepted_change_indices']]}
    view = {'target_bases': original['target_bases'], 'source_inputs':original['source_inputs'],
            'interfaces':[r['current'] for r in pi['interfaces']]}
    return view, [component]


def _v11_final338_edges(snapshot, bases, source_rows, interfaces):
    # This is only a selected-edge transport view. It does not attribute P's
    # reading to another role, recurse history, or replace actual current checks.
    selected = {**bases, **source_rows, **interfaces}
    selected[V11_FINAL338_INVENTORY] = V11_FINAL338_PINS[V11_FINAL338_INVENTORY]
    return dict(selected), dict(selected)


def _v11_final338_revision(change, original, revisions):
    # Exact raw delta is already pinned. Mixed revisions are provenance of
    # unchanged whole objects; current base bytes/blob, typed before, source
    # anchors, uniqueness and scope checks remain mandatory below.
    return (change == original and bool(revisions) and
            all(type(v) is str and b.OID.fullmatch(v) and v == revisions[0] for v in revisions))


# Only the actual accepted V09 P102/C102/A102 originals. No general aliases.
V09_ROOT_PINS = {'data/editorial/m6/v09/volume-producer-final-20261114/output-locks.json': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/output-locks.json', 'bytes': 5498, 'sha256': '85d0d808705702e5e696b1dcc81980029236df110edb68219c476886ebcd9c20'}, 'data/editorial/m6/v09/volume-counter-restart-20261113/output-locks.json': {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/output-locks.json', 'bytes': 2998, 'sha256': 'b8a12a2de41973810942c6f32d8bddd798cd0e80d9bb5fd45197c08c22cfe428'}, 'data/editorial/m6/v09/volume-adjudication-restart-20261113/output-locks.json': {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/output-locks.json', 'bytes': 3251, 'sha256': '254666cc37bdb7bbcb270287bf12c27e6dc39f5c75ce37d9f27efb608d34a73a'}, 'data/editorial/m6/v09/volume-producer-final-20261114/producer-reading.md': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/producer-reading.md', 'bytes': 3687, 'sha256': 'c57fccae2171d1b8edcf2430cab533fcdfddba3062c2b27c67d3589a9d92489e'}, 'data/editorial/m6/v09/volume-producer-final-20261114/reading-scope.md': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/reading-scope.md', 'bytes': 1377, 'sha256': '3e3b1f380ebdf4c61f724d76948648ce0488316c4da7d8f1252e4a2fbb00f355'}, 'data/editorial/m6/v09/volume-producer-final-20261114/input-locks.json': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/input-locks.json', 'bytes': 48827, 'sha256': '2fbda0bbcfeddccd9af9fb26dd78c9963876e21211fee331994575909c20e2ad'}, 'data/editorial/m6/v09/volume-producer-final-20261114/changes.json': {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/changes.json', 'bytes': 381016, 'sha256': '1976a90bb1867e95f2dfc8b3277938cc059d3cdcab457fe86aef4942c284ede8'}, 'data/editorial/m6/v09/volume-counter-restart-20261113/counter-review.md': {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/counter-review.md', 'bytes': 10492, 'sha256': 'b3fd0789676098d8ecb522145766c4636853da848977a8686d887b29ca82ee13'}, 'data/editorial/m6/v09/volume-counter-restart-20261113/reading-scope.md': {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/reading-scope.md', 'bytes': 1921, 'sha256': '233520a636ef47496c835c17bd264e9dcc2177aa9746574b331d0da6a5b89139'}, 'data/editorial/m6/v09/volume-counter-restart-20261113/input-locks.json': {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/input-locks.json', 'bytes': 4225, 'sha256': 'd2b847511791d84c115f7607fb6a613487677840b9b7df6df3cfed0e25d28adf'}, 'data/editorial/m6/v09/volume-counter-restart-20261113/dispositions.json': {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/dispositions.json', 'bytes': 11689, 'sha256': '7205a7a6a732839cc8f5587261a8ae3a11b079fc1b84c7dcbeb6467b2f8de364'}, 'data/editorial/m6/v09/volume-adjudication-restart-20261113/adjudication.md': {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/adjudication.md', 'bytes': 12719, 'sha256': '350bcfd2773464698145c31b86f6d5d8e61b27c5d382be3e17c6ca4311625432'}, 'data/editorial/m6/v09/volume-adjudication-restart-20261113/reading-scope.md': {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/reading-scope.md', 'bytes': 1875, 'sha256': 'c6fa47ab7555a75ceff570cd1e2bc5560fa758485a63a12caf40cdf13d62ccdf'}, 'data/editorial/m6/v09/volume-adjudication-restart-20261113/input-locks.json': {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/input-locks.json', 'bytes': 3774, 'sha256': 'be9b7a99664dcc00809013735067569dc5aaa9a600e2606d46b33d5f21a1fb94'}, 'data/editorial/m6/v09/volume-adjudication-restart-20261113/changes.json': {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/changes.json', 'bytes': 10070, 'sha256': '4da00180bca6e93f73e1a1c02eb042f15999f547fa960de2235ee2b42c5529f5'}, 'data/editorial/m6/v09/volume-producer-restart-20261112/input-locks.json': {'path': 'data/editorial/m6/v09/volume-producer-restart-20261112/input-locks.json', 'bytes': 101284, 'sha256': 'ab117f2f679a878fa209c09b1f27fabcb01e8ef5dd95e820d15c8feb2626fb38'}}
V09_P = 'data/editorial/m6/v09/volume-producer-final-20261114/'
V09_C = 'data/editorial/m6/v09/volume-counter-restart-20261113/'
V09_A = 'data/editorial/m6/v09/volume-adjudication-restart-20261113/'
V09_BASE = 'data/editorial/m6/v09/volume-producer-restart-20261112/input-locks.json'
V09_INTERFACES = [{'path': 'translation/en/units/SU-001122.json', 'bytes': 24515, 'sha256': 'f49f621fe793a7bb266e5c7a066745599a64717414ea8b0707852271b05577f5', 'git_blob': '9eea141d3a177bbbdcdb7b00c03bdb1c087731d6'}, {'path': 'translation/en/units/SU-001468.json', 'bytes': 20077, 'sha256': 'cd19b44ff765b8d0f396ed76bad87022006048dd7dfacf8c940ead3acfa593aa', 'git_blob': '45cc1797667654307fa6f575b5fd4262e822e910'}]
V09_NOTES = {'translation/en/units/SU-001390.json': {'index': 71, 'before_sha256': '4b395c4d06f75e51df01b16a7e57061edc953e777011c4ef15daa9f8da43acae', 'after_sha256': 'dd7f84a47ac2e6618eddd10ed21f908cb19dab9b6d131bf587a0a6d7baade481', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-20261113/correction-SU-001390.md', 'bytes': 1369, 'sha256': '8c3e24d2f2f2a1f08acc6a0e83c9bec0c72b589fc0dc97891663bf61c311d48b'}}, 'translation/en/units/SU-001395.json': {'index': 73, 'before_sha256': 'd0791534e72b63b22c2f6cdde43ae2a0bc04e71066bd93494bd766eba7767ab6', 'after_sha256': 'f10133383d6d16f24a1bd2d2f3976e2f880a6719d6b215fedfa9b308c74ec09f', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-successor-20261113/correction-SU-001395.md', 'bytes': 3744, 'sha256': '4ff6a19b1315e9e63f426d5c2b208ac38eec3ea9b13f0ff67be4cd30e1335b36'}}, 'translation/en/units/SU-001396.json': {'index': 74, 'before_sha256': 'e94d7ec9fffc59fdc143456fd5161191170194a00d535739d32a000a0451e8a2', 'after_sha256': '45942a39595d802a37a8a4d0483ed218dfd520d4c8763695982c7a08e3b202f0', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-20261113/correction-SU-001396.md', 'bytes': 2246, 'sha256': '38af27e636e7a116ea302548ea3279459e3fb8e90ad91c0d750a4e3212ced721'}}, 'translation/en/units/SU-001404.json': {'index': 76, 'before_sha256': '3a7ac4d15781e4a7d7908d000da9b903627888d55a39d2aab6050b64d4e4d413', 'after_sha256': 'a474ed5767e949cca76dc77d9a0962ba8e938a66ea7a6e97a2be3655e33a408f', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001404.md', 'bytes': 1235, 'sha256': 'a34e47c444efe108ac2ac6c389e1078785c9ce64021dbb3a30ecec9cbf89c553'}}, 'translation/en/units/SU-001421.json': {'index': 83, 'before_sha256': '6ac7e8e4d969a16d5353455a5197903c2263afc0ddb7239718e3007b71b21740', 'after_sha256': '4d7160f48741f249aa754b4ed1a7a556b7ce0ec9bc4c6baaf71bbc5481b9fc73', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001421.md', 'bytes': 1655, 'sha256': 'd138c5336891d4ac3edc1dc56559eb0281c55ea88849d1e89d6317b8401e7603'}}, 'translation/en/units/SU-001441.json': {'index': 94, 'before_sha256': '466b8d08eee87d9608526595523b82beb8fec6e6a7a06667e2a57f86db992d3c', 'after_sha256': 'dc72d294b7a648432e067f2e4f3c57946ba8ec45b732b3bfd5f7a0335290b225', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001441.md', 'bytes': 1134, 'sha256': 'd72614228d803505644f4d6b0ed9370bee9e5367d3419ea7559125de054746cf'}}, 'translation/en/units/SU-001442.json': {'index': 95, 'before_sha256': '226871edaf08f2a3b123aaa7c2eab9015e071f53adcbd1c7a35069204ed7f6d7', 'after_sha256': '289127b0466b7585a13b3aeb3cb91b5c23adb2cd4512a12106ee61e180794306', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001442.md', 'bytes': 1283, 'sha256': 'bb0a8374a262578b4f14427fafd11b40c3ffd929309c3204cf35be1b5c94ffe4'}}}

def _v09_actual(snapshot, path, a):
    if path != V09_A + 'output-locks.json':
        return False
    for row in V09_ROOT_PINS.values():
        snapshot.verify(row)
    b.need(a == snapshot.doc(path), 'V09 exact original A object')
    return True


def _v09_selected(snapshot, a, ai, index):
    p,c = snapshot.doc(V09_P+'output-locks.json'),snapshot.doc(V09_C+'output-locks.json')
    pi,ci = snapshot.doc(V09_P+'input-locks.json'),snapshot.doc(V09_C+'input-locks.json')
    b.need(a['producer_root']==ai['producer_root']==c['producer_root']==ci['producer_root']==V09_ROOT_PINS[V09_P+'output-locks.json'] and
           a['counter_root']==ai['counter_root']==V09_ROOT_PINS[V09_C+'output-locks.json'], 'V09 actual role edges')
    b.need(ai['producer_children']==ci['producer_children']==p['files'] and ai['counter_children']==c['files'] and
           ci['note_attachments']==p['inherited_note_attachments'], 'V09 complete P4/C4 and all7 attachments')
    b.need(a['candidate_subject_sha256']==p['candidate_subject_sha256']==c['candidate_subject_sha256']==ai['candidate_subject_sha256']==ci['candidate_subject_sha256'], 'V09 exact final subject')
    deps={}
    for document in (pi,ci,ai):
        for row in b.collect_rows(document):
            path=row['path']; b.need(path not in deps or _same(row,deps[path]), 'V09 selected identity conflict')
            deps[path]=row
    for row in p['inherited_note_attachments']+p['independent_working_excerpts']:
        deps[row['path']]=row
    _rows(snapshot,list(deps.values()),'V09 finite selected input dependencies')
    b.need(_same(pi['whole_baseline_binding']['input'],V09_ROOT_PINS[V09_BASE]),'V09 real original baseline')
    original=snapshot.doc(V09_BASE)
    b.need(original['source_access']['pinned_index_sha256']==PINNED_SOURCE_INDEX_SHA256,'V09 original authenticated source basis')
    # Interface identity comes from exact locked C/A access records plus the
    # actual limited reading declarations, not attribution of access as reading.
    for key,manifest in (('own_display_access_log_not_reading_proof',ci),('own_access_not_literaryproof',ai)):
        records=[json.loads(line) for line in snapshot.read(manifest[key]['path']).splitlines() if line.strip()]
        for ref in V09_INTERFACES:
            unit=TARGET.fullmatch(ref['path'])[1]
            b.need(any(r.get('unit')==unit and r.get('target_sha256')==ref['sha256'] for r in records),'V09 actual locked interface identity')
    selected=snapshot.doc(V09_A+'changes.json')
    b.need(selected['producer_root']==a['producer_root'] and selected['producer_changes']==V09_ROOT_PINS[V09_P+'changes.json'] and
           selected['selected_operations']==[{'pointer':'/changes/%d'%n,'disposition':'accept full object'} for n in range(102)],'V09 real full102 accepted selectors')
    delta=snapshot.doc(V09_P+'changes.json'); b.need(delta['change_count']==len(delta['changes'])==102,'V09 exact102')
    components_by_root={entry['root']['path']:entry for entry in pi['inherited_component_roots']}
    b.need(len(components_by_root)==22,'V09 actual22 component roots')
    for change in delta['changes']:
        prov=change['inherited_object_provenance']; entry=components_by_root[prov['root']['path']]
        b.need(prov['root']==entry['root'] and prov['changes'] in entry['locked_children'],'V09 selected own original component')
        original_object=snapshot.doc(prov['changes']['path'])['changes'][int(CHANGE.fullmatch(prov['pointer'])[1])]
        b.need(prov['original_object']==original_object and all(change.get(k)==v for k,v in original_object.items()),'V09 complete original object preserved')
    disposition=snapshot.doc(V09_C+'dispositions.json'); actual={x['source_unit_id']+x['pointer']:x['inherited_object_provenance']['root']['path'] for x in delta['changes']}
    covered=[]
    for group in disposition['object_dispositions']:
        b.need(group['decision']=='support','V09 actual C disposition')
        for field in group['fields']:
            b.need(field in actual and actual[field]==group['root'],'V09 C exact selected object');covered.append(field)
    b.need(len(covered)==len(set(covered))==102 and set(covered)==set(actual) and disposition['must_fix']==disposition['unresolved']==[], 'V09 C complete102 with no pending issue')
    component={'component_id':'v09-exact-final102','producer_task_id':a['producer_task_id'],'counter_reviewer_task_id':a['counter_reviewer_task_id'],
        'producer_output_lock':a['producer_root'],'counter_output_lock':a['counter_root'],'change_file':selected['producer_changes'],
        'accepted_change_pointers':[x['pointer'] for x in selected['selected_operations']]}
    sources=[{k:row[k] for k in ('path','bytes','sha256','git_blob')} for row in index['files'].values()]
    return {'target_bases':original['target_bases'],'source_inputs':sources,'interfaces':V09_INTERFACES},[component],deps


def _v09_counter_role(snapshot, expected):
    root=snapshot.doc(V09_C+'output-locks.json')
    b.need(root['reviewer_task_id']==expected,'V09 exact genuine reviewer alias')
    outputs=_rows(snapshot,root['files'],'V09 C own four files')
    return root,outputs,snapshot.doc(V09_C+'input-locks.json')


def _v09_change_view(change, bases):
    # Internal transport only: original raw delta and full original subobjects
    # remain pinned. No history revision is replaced by consolidation HEAD.
    result=copy.deepcopy(change);path=result['path']; b.need(path in bases,'V09 target outside whole baseline')
    if 'base' in result:
        base=result.pop('base'); b.need(base['path']==path,'V09 nested base address')
        for dst,src in (('base_git_revision','commit'),('base_file_bytes','bytes'),('base_file_sha256','sha256'),('base_git_blob','git_blob')):
            b.need(dst not in result or result[dst]==base[src],'V09 base alias conflict');result[dst]=base[src]
    if 'base_git_blob' not in result:
        # Byte-identical original345 target row supplies its actual blob;
        # not an invented author field and not a historical body read.
        result['base_git_blob']=bases[path]['git_blob']
    b.need(result['base_file_bytes']==bases[path]['bytes'] and result['base_file_sha256']==bases[path]['sha256'] and
           result['base_git_blob']==bases[path]['git_blob'] and b.OID.fullmatch(result['base_git_revision']), 'V09 exact per-object current base/provenance')
    if result['pointer']!='/notes':
        if 'source_paragraph_id' in result:
            result['source_paragraph_ids']=[result['source_paragraph_id']]
        if 'critical_sha256' in result:
            result['source_critical_sha256']=result['critical_sha256']
        b.need(type(result['source_paragraph_ids']) is list and len(result['source_paragraph_ids'])==1 and
               type(result['source_line']) is int and HEX64.fullmatch(result['source_critical_sha256']) and
               result['source_unit_id']==TARGET.fullmatch(path)[1], 'V09 exact source address/line/hash')
    return result


def _v09_note_guard(snapshot, change, bases, pedges, index):
    path=change['path'];b.need(path in V09_NOTES and change['pointer']=='/notes','V09 only exact seven unit notes')
    fixed=V09_NOTES[path];attachment=fixed['attachment']
    b.need(change['source_unit_id']==TARGET.fullmatch(path)[1] and change['op']=='replace' and
           change['before_present'] is True and change['after_present'] is True and
           type(change['before']) is str and type(change['after']) is str and
           b.sha(change['before'].encode())==fixed['before_sha256'] and b.sha(change['after'].encode())==fixed['after_sha256'] and
           change['attachment']==attachment['path'] and change['after']==change['before']+'\nM6 factual correction: '+attachment['path'],
           'V09 exact complete old note path plus approved correction')
    snapshot.verify(attachment)
    b.need(path in pedges and _same(pedges[path],bases[path]) and
           change['base_git_blob']==snapshot.ref(path),'V09 unit-note exact selected current base')
    for row in index['files'].values():
        b.need(row['path'] in pedges and _same(pedges[row['path']],row),'V09 unit-note exact authenticated sources')


def _v09_note_binding(change, source_unit, paragraphs, document):
    unit=change['source_unit_id']
    b.need(unit==source_unit['source_unit_id']==document['source_unit_id'] and
           source_unit['critical_sha256'].lower()==document['source_critical_sha256'].lower() and
           'notes' in document and document['notes']==change['before'], 'V09 whole-unit note typed/source basis')
    # Whole-unit note attachments discuss multiple points. Bind ALL actual unit
    # paragraphs, not a fabricated single author-selected paragraph anchor.
    rows=[p for p in paragraphs.values() if p['source_unit_id']==unit]
    b.need(bool(rows),'V09 whole-unit note source coverage')
    ids=[p['paragraph_id'] for p in rows]
    anchors=[{'source_paragraph_id':p['paragraph_id'],'source_line':p['source_line'],'critical_sha256':p['critical_sha256'],'patch_ids':p['patch_ids']} for p in rows]
    return ids,anchors,source_unit['critical_sha256']


def prepare_combined_adjudication(snapshot, adjudication_lock, index_path, index_sha256):
    """Read one explicit final whole-slice A over at most two frozen P deltas.

    A selects current direct edges; frozen role input manifests are inspected for
    correspondence, not recursively followed. The caller must independently
    choose the actual final A through the project's sole formal outlet.
    """
    start = time.monotonic()
    index = _index(snapshot, index_path, index_sha256)
    a = snapshot.doc(adjudication_lock)
    v12_final61 = _v12_final61_observed(snapshot, adjudication_lock, a)
    v11_final338 = _v11_final338_observed(snapshot, adjudication_lock, a)
    v09_final102 = _v09_actual(snapshot, adjudication_lock, a)
    b.need(v09_final102 or v11_final338 or a.get('format') == FORMAT, 'unsupported combined A format')
    b.need(v09_final102 or v11_final338 or a.get('status') in FINAL_STATUSES, 'unfinished combined A disposition')
    adjudicator = a.get('adjudicator_task_id')
    b.need(type(adjudicator) is str and adjudicator, 'actual adjudicator ID')
    _id(a, 'adjudicator_task_id', adjudicator)
    if 'canonical_task_id' in a:
        b.need(a['canonical_task_id'] == adjudicator, 'A canonical task identity disagreement')
    confirmation = a.get('author_confirmation', {})
    reading_fields = ('complete_effective_assigned_P_C_chain_read',
                      'complete_effective_P_C_two_roots_and_six_children_personally_read')
    b.need(v09_final102 or v11_final338 or v12_final61 or (type(confirmation) is dict and confirmation.get('confirmed_by') == adjudicator
           and confirmation.get('actual_final_literary_adjudication') is True
           and any(field in confirmation for field in reading_fields)
           and all(confirmation[field] is True for field in reading_fields if field in confirmation)),
           'A author confirmation')
    two_roots_six_children = reading_fields[1] in confirmation
    outputs = _rows(snapshot, a.get('files') if v09_final102 else a.get('outputs'), 'A output')
    input_paths = [path for path in outputs if path.endswith('/input-locks.json')]
    b.need(len(outputs) >= 3 and len(input_paths) == 1 and adjudication_lock not in outputs, 'A exact direct outputs and one input manifest')
    if 'input_lock' in a:
        row = a['input_lock']
        b.need(type(row) is dict and {'path', 'bytes', 'sha256'} <= row.keys() and type(row['path']) is str and type(row['bytes']) is int and type(row['sha256']) is str and HEX64.fullmatch(row['sha256']) and _same(row, outputs[input_paths[0]]), 'A input_lock and selected input manifest disagree')
        _rows(snapshot, [row], 'A declared input_lock')
        if 'commit' in row:
            b.need(type(row['commit']) is str and b.OID.fullmatch(row['commit']), 'A input_lock commit provenance')
    ai = snapshot.doc(input_paths[0])
    v11_components = None
    v09_components = None
    v09_dependencies = {}
    if v09_final102:
        ai, v09_components, v09_dependencies = _v09_selected(snapshot,a,ai,index)
    if v11_final338:
        ai, v11_components = _v11_final338_selection(snapshot, a, ai)
    flat_chain = 'complete_locked_P_C_chain' in ai or 'target_inputs' in ai
    b.need(not flat_chain or 'direct_P_C_inputs' not in ai, 'ambiguous flat-chain and canonical direct inputs')
    target_rows = ai.get('target_inputs') if flat_chain else ai.get('target_bases')
    b.need(type(target_rows) is list and all(type(row) is dict and type(row.get('path')) is str and TARGET.fullmatch(row['path']) for row in target_rows), 'candidate target allowlist')
    bases = _rows(snapshot, target_rows, 'A target base')
    b.need(type(ai.get('source_inputs')) is list and all(type(row) is dict and type(row.get('path')) is str for row in ai['source_inputs']) and {row['path'] for row in ai['source_inputs']} == {row['path'] for row in index['files'].values()}, 'exact admitted source inputs required')
    source_rows = _rows(snapshot, ai['source_inputs'], 'A source input')
    interfaces = _rows(snapshot, ai.get('interfaces'), 'A interface', nonempty=False)
    b.need(not (set(interfaces) & set(bases)), 'target base cannot be an interface')
    candidate = a.get('candidate', {})
    for field in ('new_mandatory_revisions', 'new_local_holds', 'extra_English_edits'):
        b.need(v09_final102 or v11_final338 or (type(candidate.get(field)) is int and candidate[field] == 0), 'pending A requirements or extra edits')
    b.need(v09_final102 or v11_final338 or (candidate.get('pending_requirements') == [] and candidate.get('unresolved_holds') == []), 'pending A requirements or unresolved holds')
    components = v09_components if v09_final102 else (v11_components if v11_final338 else candidate.get('components'))
    b.need(type(components) is list and 1 <= len(components) <= 2, 'one or two explicit candidate components supported')
    for field in ('producer_task_id', 'counter_reviewer_task_id'):
        if field in a:
            b.need(all(type(component) is dict and component.get(field) == a[field] for component in components),
                   'A root participating role identity disagreement')
    if two_roots_six_children or flat_chain:
        b.need(len(components) == 1, 'A two-root/six-child reading requires one component')
    direct = ai.get('direct_P_C_inputs')
    role_groups = type(direct) is list and any(type(entry) is dict and 'role' in entry for entry in direct)
    b.need(v09_final102 or v11_final338 or v12_final61 or flat_chain or (type(direct) is list and (len(components) == 1 and len(direct) == 2 if role_groups else len(direct) == len(components))), 'explicit participating role direct inputs')
    edge_components = {}
    if v09_final102 or v11_final338 or v12_final61 or flat_chain or role_groups:
        b.need(type(components[0]) is dict and type(components[0].get('component_id')) is str, 'role groups require one exact component')
        edge_components[components[0]['component_id']] = None
    else:
        for entry in direct:
            b.need(type(entry) is dict and type(entry.get('component_id')) is str and entry['component_id'] not in edge_components, 'unique direct-input component')
            edge_components[entry['component_id']] = entry
    evidence_paths = {adjudication_lock, *outputs, *bases, *source_rows, *interfaces}
    if v11_final338:
        evidence_paths.update(V11_FINAL338_PINS)
    if v09_final102:
        evidence_paths.update(V09_ROOT_PINS);evidence_paths.update(v09_dependencies)
    role_ids = [adjudicator]
    component_ids = set()
    delta_paths = set()
    provenance = []
    pending_changes = []
    pending_titles = []
    occupied = set()
    retained_paths = set()
    for component in components:
        b.need(type(component) is dict, 'explicit component')
        component_id = component.get('component_id')
        b.need(type(component_id) is str and component_id and component_id not in component_ids and component_id in edge_components, 'unique matching component identity')
        component_ids.add(component_id)
        producer = component.get('producer_task_id')
        counter = component.get('counter_reviewer_task_id')
        b.need(all(type(value) is str and value for value in (producer, counter)), 'actual participating P/C IDs')
        b.need(len({producer, counter, adjudicator}) == 3, 'three distinct actual P/C/A IDs per component')
        role_ids.extend([producer, counter])
        plock, poutputs, pinputs = _role(snapshot, component['producer_output_lock'], producer, 'producer_task_id')
        clock, coutputs, cinputs = (_v09_counter_role(snapshot,counter) if v09_final102 else _role(snapshot, component['counter_output_lock'], counter, 'counter_reviewer_task_id'))
        if two_roots_six_children or flat_chain:
            # The observed attestation names two roots and all six own children,
            # not an arbitrary component count or a shared/partial output set.
            paths = {component['producer_output_lock']['path'], component['counter_output_lock']['path'], *poutputs, *coutputs}
            b.need(len(poutputs) == len(coutputs) == 3 and len(paths) == 8,
                   'A two-root/six-child reading requires two distinct roots and three distinct own children each')
        if not v09_final102:
            _counter_producer(snapshot, clock, producer, component['producer_output_lock'])
        b.need(any(_same(component['producer_output_lock'], row) for row in b.collect_rows(cinputs)), 'C must name the exact locked P root')
        selected = edge_components[component_id]
        if v09_final102:
            pedges = {**v09_dependencies,**bases,**source_rows,**interfaces}
            cedges = dict(pedges)
        elif v11_final338:
            pedges, cedges = _v11_final338_edges(snapshot, bases, source_rows, interfaces)
        elif v12_final61:
            pedges, cedges = _v12_final61_edges(snapshot, ai, component, plock, poutputs, pinputs,
                clock, coutputs, cinputs, bases, source_rows, interfaces)
        elif flat_chain:
            pedges, cedges = _flat_chain_edges(snapshot, ai, component, plock, poutputs, pinputs,
                                              clock, coutputs, cinputs, adjudicator, index,
                                              {'bytes': pathlib.Path(index_path).stat().st_size, 'sha256': index_sha256})
        elif role_groups:
            pedges, cedges = _role_group_edges(snapshot, ai, component, direct, poutputs, pinputs, coutputs, cinputs, adjudicator)
        else:
            pedges = _selected_edges(snapshot, selected.get('producer_inputs'), pinputs)
            cedges = _selected_edges(snapshot, selected.get('counter_inputs'), cinputs)
        delta_row = component['change_file']
        _rows(snapshot, [delta_row], 'component delta')
        delta_path = delta_row['path']
        b.need(delta_path not in delta_paths, 'duplicate candidate delta')
        delta_paths.add(delta_path)
        b.need(delta_path in poutputs and _same(delta_row, poutputs[delta_path]), 'delta must be its producer exact frozen output')
        delta = snapshot.doc(delta_path)
        # Exact historical P carrier: preserve its frozen raw array and derive
        # only the missing envelope from its already authenticated P root.
        if type(delta) is list:
            b.need(delta_path == 'data/editorial/m6/v10/read-1580-1603-followup-extents-20261112/changes.json'
                   and delta_row['bytes'] == 21836
                   and delta_row['sha256'].lower() == 'd20f05e6dbf6467f4ecac4dc21db0d748a0501853a1f874b8fcf690b5994b281'
                   and producer == '/root/continue_m6_correction/produce_v10_1580_1603'
                   and plock.get('base_git_revision') == 'b527a9f99e7a7d256dc92d28a1b224d4d35ae5bb'
                   and plock.get('candidate_en_changes') == 15 and len(delta) == 15,
                   'only exact frozen V10 cumulative array carrier is supported')
            delta = {'producer_task_id': producer,
                     'base_git_revision': plock['base_git_revision'],
                     'change_count': len(delta), 'changes': delta}
        _id(delta, 'producer_task_id', producer)
        changes = delta.get('changes')
        b.need(type(changes) is list, 'explicit component changes')
        if 'base_git_revision' in delta:
            b.need(type(delta['base_git_revision']) is str and b.OID.fullmatch(delta['base_git_revision']), 'explicit delta base revision provenance')
        if 'change_count' in delta:
            b.need(type(delta['change_count']) is int and delta['change_count'] == len(changes), 'component declared change count')
        accepted = component.get('accepted_change_pointers')
        b.need(type(accepted) is list and all(type(pointer) is str and CHANGE.fullmatch(pointer) for pointer in accepted), 'explicit accepted change pointers')
        b.need(len(accepted) == len(changes) and {int(CHANGE.fullmatch(pointer)[1]) for pointer in accepted} == set(range(len(changes))), 'all exact component changes accepted once; no unstated or duplicate changes')
        retained = None
        if not changes:
            retained = _retained_scope(snapshot, component.get('retained_scope'), bases, poutputs, pedges, cedges, delta_path)
            retained_paths.update(row['path'] for row in retained['target_bases'])
        else:
            b.need(v12_final61 or 'retained_scope' not in component,
                   'retained scope is only for an exact zero-change component')
            if v12_final61:
                b.need(component['retained_scope']['target_bases_reference'] ==
                       a['input_lock']['path'] + '#/target_bases' and len(changes) == 61,
                       'exact V12 nonzero composition annotation; not zero-delta retention')
        for pointer in accepted:
            change = changes[int(CHANGE.fullmatch(pointer)[1])]
            b.need(type(change) is dict, 'change record')
            if v09_final102:
                change = _v09_change_view(change,bases)
            else:
                change = _nested_base_view(change, delta.get('base_git_revision'))
                change = _flat_patch_view(change, delta.get('base_git_revision'))
            v04_fields = {'source_anchors', 'base_git_revision', 'base_file_bytes', 'base_file_sha256'}
            b.need(not any(key.startswith('base_file_') and key not in v04_fields for key in change), 'unsupported explicit base file identity field')
            if set(change) & v04_fields and not (v09_final102 and change['pointer']=='/notes'):
                # V07 spells the per-change revision base_commit. Accept it only
                # in the same complete source/base group, checking every alias.
                revisions = [change[key] for key in ('base_git_revision', 'base_commit') if key in change]
                flat_fields = {'source_paragraph_ids', 'source_critical_sha256', 'source_line', 'patch_ids',
                               'target_segment_id', 'base_git_revision', 'base_git_blob',
                               'base_file_bytes', 'base_file_sha256'}
                complete_anchor = (v04_fields - {'base_git_revision'} <= change.keys()
                                   if 'source_anchors' in change else flat_fields <= change.keys())
                if v11_final338 and 'patch_ids' not in change:
                    record = change.get('source_record')
                    complete_anchor = ((flat_fields - {'patch_ids'}) <= change.keys() and
                                       type(record) is dict and type(record.get('patch_ids')) is list and
                                       record.get('paragraph_id') == change['source_paragraph_ids'][0] and
                                       record.get('source_line') == change['source_line'] and
                                       record.get('critical_sha256', '').lower() == change['source_critical_sha256'].lower() and
                                       record.get('zh_critical') == change['zh_critical'])
                if v09_final102:
                    complete_anchor = (flat_fields - {'patch_ids'}) <= change.keys()
                b.need(complete_anchor and revisions, 'complete observed V04 source/base identity fields or V12 flat source/base identity fields required')
                b.need((change == _v09_change_view(changes[int(CHANGE.fullmatch(pointer)[1])],bases) and all(type(v) is str and b.OID.fullmatch(v) and v==revisions[0] for v in revisions) if v09_final102 else (_v11_final338_revision(change, changes[int(CHANGE.fullmatch(pointer)[1])], revisions) if v11_final338 else all(type(value) is str and b.OID.fullmatch(value) and value == delta.get('base_git_revision') for value in revisions))), 'change and delta base revision provenance conflict')
            path = change.get('path')
            field_pointer = change.get('pointer', change.get('field'))
            b.need(type(path) is str and TARGET.fullmatch(path) and path in bases, 'change outside exact target allowlist')
            b.need(type(field_pointer) is str and (b.FIELD.fullmatch(field_pointer) or field_pointer == '/notes'), 'scoped segment content or exact unit-note replacement only')
            if field_pointer == '/notes':
                if v09_final102:
                    _v09_note_guard(snapshot,change,bases,pedges,index)
                else:
                    _unit_note_change(snapshot, change, pedges, bases, index)
            key = (path, field_pointer)
            b.need(key not in occupied, 'duplicate or overlapping changes')
            occupied.add(key)
            pending_changes.append((component_id, producer, counter, delta_path, pointer, change))
        title = _title_delta(snapshot, component, plock, poutputs, pedges, cedges,
                             bases, index, producer, delta_paths)
        if title is not None:
            b.need(not pending_titles, 'at most one separate title delta per combined candidate')
            title_row, title_change = title
            key = (title_change['path'], '/chapter_title_en')
            b.need(key not in occupied, 'duplicate or overlapping title changes')
            occupied.add(key)
            pending_titles.append((component_id, producer, counter, title_row, title_change))
        evidence_paths.update([component['producer_output_lock']['path'], component['counter_output_lock']['path'], delta_path, *poutputs, *coutputs, *pedges, *cedges])
        provenance.append({'component_id': component_id, 'producer_task_id': producer, 'counter_reviewer_task_id': counter, 'producer_output_lock': snapshot.evidence(component['producer_output_lock']['path']), 'counter_output_lock': snapshot.evidence(component['counter_output_lock']['path']), 'change_file': snapshot.evidence(delta_path), 'accepted_change_pointers': accepted})
        if title is not None:
            provenance[-1].update(title_change_file=snapshot.evidence(title_row['path']),
                                  accepted_title_change_pointers=['/changes/0'])
        if retained is not None:
            provenance[-1]['retained_scope'] = retained
    b.need(set(edge_components) == component_ids, 'exact participating component correspondence')
    b.need(pending_changes or pending_titles or retained_paths == set(bases), 'zero-change candidate must explicitly retain every A target base')
    role_ids = list(dict.fromkeys(role_ids))
    base_docs = {path: snapshot.doc(path) for path in bases}
    unit_ids = [TARGET.fullmatch(path)[1] for path in bases]
    selected_source = source.read(snapshot, index_path, index_sha256, unit_ids)
    source_units = {row['source_unit_id']: row for row in selected_source['units']}
    paragraphs = {row['paragraph_id']: row for row in selected_source['paragraphs']}
    b.need(len(source_units) == len(unit_ids) and set(source_units) == set(unit_ids), 'source unit coverage')
    for path, document in base_docs.items():
        unit = TARGET.fullmatch(path)[1]
        b.need(document.get('source_unit_id') == unit, 'target unit identity')
        b.need(document.get('source_critical_sha256', '').lower() == source_units[unit]['critical_sha256'].lower(), 'target source unit basis mismatch')
    output = copy.deepcopy(base_docs)
    normalized = []
    historical_targets = {}
    for component_id, producer, counter, delta_path, delta_pointer, change in pending_changes:
        path = change['path']
        pointer = change.get('pointer', change.get('field'))
        if pointer == '/notes':
            unit = TARGET.fullmatch(path)[1]
            if v09_final102:
                ids,anchors,unit_hash = _v09_note_binding(change,source_units[unit],paragraphs,base_docs[path])
                # Derived runtime source binding, not fictional frozen author fields.
                change = dict(change,source_paragraph_ids=ids,source_anchors=anchors,source_unit_critical_sha256=unit_hash)
                operation = {k:change[k] for k in ('op','pointer','before_present','before','after_present','after')}
            else:
                operation = _unit_note_operation(change, source_units[unit], paragraphs, base_docs[path])
            output[path] = b.apply_content_changes(output[path], [operation])
            normalized.append({'path': path, 'pointer': '/notes', 'field_kind': 'unit_notes',
                               'operation': 'replace', 'before_present': True, 'after_present': True,
                               'target': unit, 'source_ids': change['source_paragraph_ids'],
                               'source_critical_sha256': change['source_unit_critical_sha256'],
                               'source_unit_critical_sha256': change['source_unit_critical_sha256'],
                               'source_anchors': copy.deepcopy(change['source_anchors']),
                               'before_sha256': b.sha(change['before'].encode()),
                               'after_sha256': b.sha(change['after'].encode()),
                               'component_id': component_id, 'producer_task_id': producer,
                               'counter_reviewer_task_id': counter, 'delta_path': delta_path,
                               'delta_pointer': delta_pointer, 'native_mutation_supported': False,
                               'base_git_revision_provenance': change['base_git_revision'],
                               'historical_base_object_read': False})
            if v09_final102:
                normalized[-1].update(source_unit_id=unit,attachment=V09_NOTES[path]['attachment'],source_binding='v09-exact-whole-unit-attachment/v1')
            continue
        match = b.FIELD.fullmatch(pointer)
        segment_index = int(match[1])
        b.need(segment_index < len(base_docs[path]['segments']), 'segment bounds')
        segment = base_docs[path]['segments'][segment_index]
        descriptor = change.get('target')
        if type(descriptor) is dict:
            _git_show_target(snapshot, descriptor, bases[path], historical_targets)
            target = change.get('target_segment_id', segment['target_segment_id'])
        else:
            target = change.get('target_segment_id', descriptor)
            if 'target' in change and 'target_segment_id' in change:
                b.need(descriptor == change['target_segment_id'], 'contradictory explicit target binding')
        source_ids = change.get('source_paragraph_ids', change.get('sourceIDs'))
        if 'source_paragraph_ids' in change and 'sourceIDs' in change:
            b.need(change['source_paragraph_ids'] == change['sourceIDs'], 'contradictory source ID bindings')
        if 'paragraph_id' in change:
            b.need(type(change['paragraph_id']) is str and (source_ids is None or source_ids == [change['paragraph_id']]), 'explicit paragraph ID binding')
            source_ids = [change['paragraph_id']]
        if 'source_ids' in change:
            b.need(change['source_ids'] == source_ids, 'contradictory explicit source_ids binding')
        b.need(type(source_ids) is list and len(source_ids) == 1 and type(source_ids[0]) is str and segment['source_paragraph_ids'] == source_ids and segment['target_segment_id'] == target, 'exact target and source binding')
        if 'target_segment_ids' in change:
            b.need(type(change['target_segment_ids']) is list and change['target_segment_ids'] == [target], 'explicit target segment IDs mismatch')
        b.need(source_ids[0] in paragraphs and paragraphs[source_ids[0]]['source_unit_id'] == TARGET.fullmatch(path)[1], 'source paragraph unit correspondence')
        paragraph = paragraphs[source_ids[0]]
        if v11_final338 and 'source_record' in change:
            b.need(change['source_record'] == paragraph, 'V11 complete original source record mismatch')
        source_hash = paragraph['critical_sha256']
        source_anchor_verified = False
        if 'source_anchors' in change:
            anchors = change['source_anchors']
            b.need(type(anchors) is list and len(anchors) == 1 and type(anchors[0]) is dict and set(anchors[0]) == {'source_paragraph_id', 'source_line', 'critical_sha256', 'patch_ids'}, 'one exact V04 source anchor required')
            anchor = anchors[0]
            b.need(anchor['source_paragraph_id'] == source_ids[0] and type(anchor['source_line']) is int and anchor['source_line'] == paragraph.get('source_line'), 'V04 source anchor paragraph or line mismatch')
            b.need(type(anchor['critical_sha256']) is str and anchor['critical_sha256'].lower() == source_hash.lower() and anchor['patch_ids'] == paragraph['patch_ids'], 'V04 source anchor hash or patches mismatch')
            source_anchor_verified = True
        if 'source_line' in change:
            b.need(type(change['source_line']) is int and change['source_line'] == paragraph.get('source_line'), 'explicit source line mismatch')
        if 'patch_ids' in change:
            b.need(type(change['patch_ids']) is list and change['patch_ids'] == paragraph['patch_ids'], 'explicit source patch identity mismatch')
        if 'base_file_bytes' in change:
            b.need(type(change['base_file_bytes']) is int and change['base_file_bytes'] == bases[path]['bytes'] and type(change['base_file_sha256']) is str and change['base_file_sha256'].lower() == bases[path]['sha256'].lower(), 'V04 current target base identity mismatch')
        if 'base_git_blob' in change:
            b.need(type(change['base_git_blob']) is str and b.OID.fullmatch(change['base_git_blob']) and change['base_git_blob'] == snapshot.ref(path), 'explicit target base Git identity mismatch')
        if 'zh_critical' in change:
            b.need(type(change['zh_critical']) is str and change['zh_critical'] == paragraph['zh_critical'], 'explicit critical source text mismatch')
        if 'source' in change:
            explicit_source = change['source']
            b.need(type(explicit_source) is dict and set(explicit_source) <= {'path', 'selector', 'critical_sha256', 'zh_critical', 'patch_ids', 'source_line'} and explicit_source.get('path') == index['files']['paragraphs']['path'] and explicit_source.get('selector') == {'paragraph_id': source_ids[0]}, 'explicit source reader correspondence')
            if 'source_line' in explicit_source:
                b.need(type(explicit_source['source_line']) is int and explicit_source['source_line'] == paragraph.get('source_line'), 'explicit source line mismatch')
            b.need(type(explicit_source.get('critical_sha256')) is str and explicit_source['critical_sha256'].lower() == source_hash.lower() and explicit_source.get('zh_critical') == paragraph['zh_critical'] and explicit_source.get('patch_ids') == paragraph['patch_ids'], 'explicit source content mismatch')
        if 'target_baseline' in change:
            baseline = change['target_baseline']
            b.need(type(baseline) is dict and {'path', 'bytes', 'sha256'} <= baseline.keys() and _same(baseline, bases[path]), 'explicit target baseline mismatch')
            _rows(snapshot, [baseline], 'explicit target baseline')
        if 'source_critical_sha256' in change:
            # The observed V07 field is a unit hash, not a paragraph hash.
            # Its complete paragraph anchor must already have passed above;
            # a unit hash alone never authenticates the selected paragraph.
            value = change['source_critical_sha256']
            b.need(type(value) is str and (value.lower() == source_hash.lower() or (source_anchor_verified and value.lower() == base_docs[path]['source_critical_sha256'].lower())), 'source paragraph anchor mismatch')
        if 'source_unit_critical_sha256' in change:
            b.need(type(change['source_unit_critical_sha256']) is str and change['source_unit_critical_sha256'].lower() == base_docs[path]['source_critical_sha256'].lower(), 'explicit source unit anchor mismatch')
        if 'source_patch_ids' in change:
            b.need(change['source_patch_ids'] == paragraph['patch_ids'], 'source patch identity mismatch')
        if 'source_unit_id' in change:
            b.need(change['source_unit_id'] == TARGET.fullmatch(path)[1], 'explicit change unit identity mismatch')
        kind = match[2]
        if 'field' in change:
            b.need(change['field'] in (kind, pointer), 'contradictory change field selector')
        if kind == 'en':
            b.need(type(change.get('before')) is str and type(change.get('after')) is str and change['before'] != change['after'], 'changed exact en delta')
            operation = {'op': 'replace', 'pointer': pointer, 'before_present': True, 'before': change['before'], 'after_present': True, 'after': change['after']}
            if 'op' in change:
                b.need(change['op'] == 'replace', 'en replace only')
            for field in ('before_present', 'after_present'):
                if field in change:
                    b.need(change[field] is True, 'en presence semantics')
        else:
            b.need({'op', 'before_present', 'before', 'after_present', 'after'} <= change.keys(), 'notes require exact presence and operation')
            operation = {field: change[field] for field in ('op', 'before_present', 'before', 'after_present', 'after')}
            operation['pointer'] = pointer
        output[path] = b.apply_content_changes(output[path], [operation])
        # Typed content application above authenticates actual absence and add
        # semantics. Either before-hash spelling may be null only for a missing-note add.
        missing_note_add = (kind == 'notes' and 'notes' not in segment
                            and operation['op'] == 'add'
                            and operation['before_present'] is False
                            and operation['before'] is None)
        for value_field in ('before', 'after'):
            for hash_field in (value_field + '_utf8_sha256', value_field + '_sha256'):
                if hash_field in change:
                    if hash_field in ('before_sha256', 'before_utf8_sha256') and change[hash_field] is None and missing_note_add:
                        continue
                    b.need(type(change.get(value_field)) is str and type(change[hash_field]) is str and b.sha(change[value_field].encode()) == change[hash_field].lower(), 'explicit ' + hash_field + ' mismatch')
        normalized.append({'path': path, 'pointer': pointer, 'field_kind': kind, 'operation': operation['op'], 'before_present': operation['before_present'], 'after_present': operation['after_present'], 'target': target, 'source_ids': source_ids, 'source_critical_sha256': source_hash, 'before_sha256': b.sha(change['before'].encode()) if type(change['before']) is str else None, 'after_sha256': b.sha(change['after'].encode()) if type(change['after']) is str else None, 'component_id': component_id, 'producer_task_id': producer, 'counter_reviewer_task_id': counter, 'delta_path': delta_path, 'delta_pointer': delta_pointer, 'native_mutation_supported': kind == 'en' and 'notes' not in segment and 'presentation' not in segment})
        if 'base_file_bytes' in change:
            normalized[-1].update(base_git_revision_provenance=change.get('base_git_revision', change.get('base_commit')), historical_base_object_read=False)
    for component_id, producer, counter, title_row, change in pending_titles:
        path = change['path']
        unit = TARGET.fullmatch(path)[1]
        operation = _title_operation(change, source_units[unit], base_docs[path])
        output[path] = b.apply_content_changes(output[path], [operation])
        normalized.append({'path': path, 'pointer': '/chapter_title_en',
                           'field_kind': 'chapter_title_en', 'operation': 'replace',
                           'before_present': True, 'after_present': True,
                           'target': unit, 'source_ids': [unit + '#heading'],
                           'source_critical_sha256': change['source_anchor_sha256'],
                           'source_unit_critical_sha256': change['source_unit_critical_sha256'],
                           'source_line': change['source_line'], 'source_title_zh': change['source_title_zh'],
                           'heading_critical': change['heading_critical'],
                           'before_sha256': b.sha(change['before'].encode()),
                           'after_sha256': b.sha(change['after'].encode()),
                           'component_id': component_id, 'producer_task_id': producer,
                           'counter_reviewer_task_id': counter, 'delta_path': title_row['path'],
                           'delta_pointer': '/changes/0', 'native_mutation_supported': False,
                           'base_git_revision_provenance': change['base_git_revision'],
                           'historical_base_object_read': False})
    patches = {}
    for path, document in output.items():
        if document == base_docs[path]:
            continue
        newline = '\r\n' if b'\r\n' in snapshot.read(path) else '\n'
        patches[path] = (b.json.dumps(document, ensure_ascii=False, indent=2) + '\n').replace('\n', newline).encode()
    plan = {'format': 'exact-existing-combined-adjudication-plan/v1', 'base_commit': snapshot.commit, 'adjudicator': adjudicator, 'role_ids': role_ids, 'existing_A_status': a['status'], 'adjudication': snapshot.evidence(adjudication_lock), 'components': provenance, 'direct_inputs': [snapshot.evidence(path) for path in sorted(evidence_paths)] + [snapshot.identity_ref(path) for path in sorted(snapshot.admission_guards)], 'changes': normalized, 'scope_units': list(bases), 'target_outputs': {path: {'before_git_blob': snapshot.ref(path), 'bytes': len(raw), 'sha256': b.sha(raw), 'git_blob': hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()} for path, raw in patches.items()}, 'historical_target_provenance': list(historical_targets.values()), 'source_index_sha256': index_sha256, 'source_selected_bytes': selected_source['read_bytes'], 'formal_installation': False, 'new_approval': False, 'native_pending_resolution': False, 'recursive_history_revalidation': False, 'read_bytes': snapshot.read_bytes, 'prepare_seconds': time.monotonic() - start}
    snapshot.unchanged_head()
    return plan, patches
