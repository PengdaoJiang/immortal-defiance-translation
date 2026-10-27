

def m0_external_route_compatibility(p: Any, audit: dict[str, Any] | None,
                                   receipts: dict[str, Any]) -> dict[str, Any]:
    """Exact reviewed technical inheritance; never relabel M0 or M1 authorship."""
    path = p.ROOT / 'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json'
    evidence = p.load_json(path)
    expected = {'schema_version', 'compatibility_id', 'predecessor', 'before_milestones',
                'file_transitions', 'current_payload', 'stable_projection_sha256',
                'new_literary_acceptance', 'producer_receipt_id', 'review_receipt_id',
                'adjudication_receipt_id', 'dossier_path', 'notes'}
    if set(evidence) != expected or evidence['schema_version'] != 2 or evidence['compatibility_id'] != 'M0-M2-EXTERNAL-COMPATIBILITY-20261003' or evidence['new_literary_acceptance'] is not False:
        raise p.PipelineError('M0 external compatibility structure/identity differs')
    predecessor = p._m2_locked_reference(evidence['predecessor'])
    if predecessor.resolve() != p.M0_OPERATIONAL_COMPATIBILITY_PATH.resolve() or evidence['predecessor']['sha256'] != p.M0_OPERATIONAL_COMPATIBILITY_SHA256:
        raise p.PipelineError('M0 external compatibility predecessor differs')
    prior = p.load_json(predecessor)
    old_payload = prior['foundation']['current_payload']
    before_path = p._m2_locked_reference(evidence['before_milestones'])
    if evidence['before_milestones']['sha256'] != old_payload['milestone_contract_sha256']:
        raise p.PipelineError('M0 external compatibility before milestone witness differs')
    before = p.load_json(before_path)
    after = p.validate_milestone_contract()
    expected_after = copy.deepcopy(before)
    old_m2 = expected_after['milestones'][2]
    new_m2 = after['milestones'][2]
    if new_m2['machine_profile'] != 'zh-nomenclature-external-screening-final-v2' or new_m2['progress_profile'] != 'nomenclature-input-dispositions-v2':
        raise p.PipelineError('M0 external compatibility new M2 profile differs')
    for field in ('title_zh', 'machine_profile', 'progress_profile', 'deliverables', 'exit_criteria'):
        old_m2[field] = new_m2[field]
    if expected_after != after:
        raise p.PipelineError('M0 external compatibility changes core DAG or a non-M2 milestone')
    transitions = evidence['file_transitions']
    if not isinstance(transitions, list) or len(transitions) != 2:
        raise p.PipelineError('M0 external compatibility requires exact AGENTS and milestone transitions')
    prior_agents = next(row['sha256'] for row in prior['current_files'] if row['path'] == 'AGENTS.md')
    before_hashes = {'AGENTS.md': prior_agents, 'data/editorial/milestones.json': old_payload['milestone_contract_sha256']}
    seen = set()
    for transition in transitions:
        if set(transition) != {'path', 'before_sha256', 'after_sha256'} or transition['path'] not in before_hashes or transition['path'] in seen or transition['before_sha256'] != before_hashes[transition['path']]:
            raise p.PipelineError('M0 external compatibility transition boundary differs')
        p._m2_locked_reference({'path': transition['path'], 'sha256': transition['after_sha256']})
        seen.add(transition['path'])
    # Keep every prior fixed operational witness, except the one exact reviewed AGENTS delta.
    for ref in prior['current_files']:
        if ref['path'] != 'AGENTS.md':
            p._m2_locked_reference(ref)
    for key, actual in (('predecessor', p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH), ('continuation', p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH), ('incident', p.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH)):
        if p._m2_locked_reference(prior[key]).resolve() != actual.resolve():
            raise p.PipelineError('M0 external compatibility historical authority differs')
    if audit is None:
        config = p.load_config()
        _, _, lines, stats = p.read_and_validate_baseline(config)
        records, patch_log = p.apply_patches(lines, config)
        corpus = p.segment_corpus(records, lines, config)
        text = '\r\n'.join(row.text for row in records) + '\r\n'
        audit = p.build_audit(stats, text.encode('utf-8'), text, corpus, patch_log)
    current_payload = p.m0_foundation_payload(audit)
    if current_payload != evidence['current_payload']:
        raise p.PipelineError('M0 external compatibility current foundation has drifted')
    old_core = {key: value for key, value in old_payload.items() if key != 'milestone_contract_sha256'}
    new_core = {key: value for key, value in current_payload.items() if key != 'milestone_contract_sha256'}
    if old_core != new_core or p.canonical_payload_sha256(new_core) != evidence['stable_projection_sha256']:
        raise p.PipelineError('M0 external compatibility core identity/language/use/source/governance changed')
    validation = p.validate_codex_artifact_receipts(evidence, receipts, stage='M0', scope_id='M2-EXTERNAL-COMPATIBILITY',
        producer_required=True, review_required=True, acceptance_required=True,
        subject_sha256=p.governed_subject_sha256(evidence))
    if validation['errors'] or not validation['receipt_chain_accepted']:
        raise p.PipelineError('M0 external compatibility lacks independent technical P/C/A: ' + '; '.join(validation['errors']))
    successor = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
    authority = successor['m0_authority']
    for locked in authority['locked_files']:
        ref = locked
        change = next((row for row in prior['known_operational_deltas'] if row['path'] == locked['path']), None)
        if change:
            if locked['sha256'] != change['historical_sha256']:
                raise p.PipelineError('M0 external compatibility inherited historical lock differs')
            ref = {'path': locked['path'], 'sha256': change['current_sha256']}
        elif locked['path'] == 'data/editorial/milestones.json':
            if locked['sha256'] != evidence['before_milestones']['sha256']:
                raise p.PipelineError('M0 external compatibility historical milestone attribution differs')
            continue
        p._m2_locked_reference(ref)
    historical_subject = prior['foundation']['accepted_historical_subject_sha256']
    attributed = {**old_payload, 'receipt_contract_sha256': next(row['historical_sha256'] for row in prior['known_operational_deltas'] if row['path'] == 'data/governance/schema.md')}
    if p.canonical_payload_sha256(attributed) != historical_subject:
        raise p.PipelineError('M0 external compatibility historical subject attribution differs')
    historical = p.resolve_accepted_receipt_scope(receipts, stage='M0', scope_id='PROJECT', subject_sha256=historical_subject)
    if not historical['valid']:
        raise p.PipelineError('M0 external compatibility accepted historical M0 chain is missing')
    for row in successor['registry_transition']['appended_rows']:
        actual = receipts['by_id'].get(row['receipt_id'], {})
        if {key: actual.get(key) for key in p.TASK_RECEIPT_HEADER} != row:
            raise p.PipelineError('M0 external compatibility rewrites historical M0 attribution')
    return {**historical, 'binding': 'inherited-v6-with-reviewed-m2-external-technical-transition',
            'current_subject_sha256': p.canonical_payload_sha256(current_payload),
            'accepted_historical_subject_sha256': historical_subject,
            'compatibility_sha256': p.sha256_bytes(path.read_bytes()),
            'compatibility_path': path.relative_to(p.ROOT).as_posix(),
            'new_literary_acceptance': False, 'm1_re_signed': False, 'receipt_input_rewritten': False}
