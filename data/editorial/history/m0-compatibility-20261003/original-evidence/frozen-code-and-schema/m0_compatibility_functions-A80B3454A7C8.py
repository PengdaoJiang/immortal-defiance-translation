def m0_operational_compatibility(p: Any, audit: dict[str, Any] | None,
                                receipts: dict[str, Any]) -> dict[str, Any]:
    """Bind one exact current foundation to unchanged accepted v6 evidence.

    This is technical inheritance, not acceptance of a new literary subject.
    The old schema bytes are unavailable; digest attribution is labelled as such.
    """
    path = p.M0_OPERATIONAL_COMPATIBILITY_PATH
    if path.resolve() != (p.ROOT / 'data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json').resolve():
        raise p.PipelineError('M0 operational compatibility path differs')
    if not path.is_file() or p.sha256_bytes(path.read_bytes()) != p.M0_OPERATIONAL_COMPATIBILITY_SHA256:
        raise p.PipelineError('M0 operational compatibility evidence hash has drifted or is missing')
    evidence = p.load_json(path)
    if evidence['schema_version'] != 1 or evidence['compatibility_id'] != 'M0-OPERATIONAL-COMPATIBILITY-20261003':
        raise p.PipelineError('M0 operational compatibility identity differs')
    for locked in evidence['current_files']:
        actual = p.ROOT / locked['path']
        if not actual.is_file() or p.sha256_bytes(actual.read_bytes()) != locked['sha256']:
            raise p.PipelineError(f"M0 operational compatibility current file has drifted: {locked['path']}")
    for ref, actual in (
        (evidence['predecessor'], p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH),
        (evidence['continuation'], p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH),
        (evidence['incident'], p.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH),
    ):
        if (ref['path'] != actual.relative_to(p.ROOT).as_posix()
            or not actual.is_file() or p.sha256_bytes(actual.read_bytes()) != ref['sha256']):
            raise p.PipelineError('M0 operational compatibility historical evidence has drifted')
    prior = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
    authority = prior['m0_authority']
    changes = {row['path']: row for row in evidence['known_operational_deltas']}
    if set(changes) != {'data/governance/schema.md', 'docs/workflow/route-revision-20260919.md'}:
        raise p.PipelineError('M0 operational compatibility extends the known delta boundary')
    seen = set()
    for locked in authority['locked_files']:
        actual = p.ROOT / locked['path']
        expected = locked['sha256']
        if locked['path'] in changes:
            change = changes[locked['path']]
            if expected != change['historical_sha256']:
                raise p.PipelineError('M0 operational compatibility historical lock differs')
            expected = change['current_sha256']
            seen.add(locked['path'])
        if not actual.is_file() or p.sha256_bytes(actual.read_bytes()) != expected:
            raise p.PipelineError(f"M0 operational compatibility M0 evidence has drifted: {locked['path']}")
    if seen != set(changes):
        raise p.PipelineError('M0 operational compatibility historical delta missing')
    if audit is None:
        config = p.load_config()
        raw, source_text, lines, stats = p.read_and_validate_baseline(config)
        del raw, source_text
        records, patch_log = p.apply_patches(lines, config)
        corpus = p.segment_corpus(records, lines, config)
        text = '\r\n'.join(row.text for row in records) + '\r\n'
        audit = p.build_audit(stats, text.encode('utf-8'), text, corpus, patch_log)
    payload = p.m0_foundation_payload(audit)
    current_subject = p.canonical_payload_sha256(payload)
    foundation = evidence['foundation']
    if current_subject != foundation['current_subject_sha256'] or payload != foundation['current_payload']:
        raise p.PipelineError('M0 operational compatibility current foundation has drifted')
    stable = {key: value for key, value in payload.items() if key != 'receipt_contract_sha256'}
    if p.canonical_payload_sha256(stable) != foundation['stable_projection_sha256']:
        raise p.PipelineError('M0 operational compatibility stable foundation has drifted')
    attributed = {**payload, 'receipt_contract_sha256': changes['data/governance/schema.md']['historical_sha256']}
    old_subject = authority['subject_sha256']
    if old_subject != foundation['accepted_historical_subject_sha256'] or p.canonical_payload_sha256(attributed) != old_subject:
        raise p.PipelineError('M0 operational compatibility digest attribution differs')
    historical = p.resolve_accepted_receipt_scope(receipts, stage='M0', scope_id='PROJECT', subject_sha256=old_subject)
    if not historical['valid']:
        raise p.PipelineError('M0 operational compatibility accepted M0 chain differs: ' + '; '.join(historical['errors']))
    # Exact original rows also protect task IDs, provenance, dates, notes and edges.
    for row in prior['registry_transition']['appended_rows']:
        actual_row = receipts['by_id'].get(row['receipt_id'], {})
        if {key: actual_row.get(key) for key in p.TASK_RECEIPT_HEADER} != row:
            raise p.PipelineError('M0 operational compatibility accepted M0 chain differs')
    if (authority['receipt_ids'] != [row['receipt_id'] for row in prior['registry_transition']['appended_rows']]
        or historical['adjudication_receipt_id'] != authority['receipt_ids'][2]):
        raise p.PipelineError('M0 operational compatibility accepted M0 chain differs')
    return {**historical,
            'binding': 'inherited-v6-with-fixed-operational-compatibility',
            'current_subject_sha256': current_subject,
            'accepted_historical_subject_sha256': old_subject,
            'compatibility_path': path.relative_to(p.ROOT).as_posix(),
            'compatibility_sha256': p.M0_OPERATIONAL_COMPATIBILITY_SHA256,
            'new_literary_acceptance': False,
            'historical_schema_bytes_recovered': False,
            'receipt_input_rewritten': False}
