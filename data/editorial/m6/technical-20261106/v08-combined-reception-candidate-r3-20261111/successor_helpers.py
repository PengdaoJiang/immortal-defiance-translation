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
