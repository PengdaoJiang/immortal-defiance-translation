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
    return CONTRACT.get('format') == V08_CONTRACT_FORMAT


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
             (i == 1 or root.get('subject_sha256') == FINAL_SUBJECT),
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
