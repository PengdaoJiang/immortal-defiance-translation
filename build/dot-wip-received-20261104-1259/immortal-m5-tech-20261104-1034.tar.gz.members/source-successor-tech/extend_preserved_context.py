from pathlib import Path
p=Path('source-successor-tech/candidate/scripts/source_preserved_successor.py');s=p.read_text()
s=s.replace('def check_registered_preserved_successor(*, historical_evidence_view,\n                                        historical_source_inputs: tuple[dict[str, str], ...]):','def _checked_transition(*, historical_evidence_view,\n                        historical_source_inputs: tuple[dict[str, str], ...]):',1)
s=s.replace('    for old_batch in batches:\n', '    old_manifests = {}\n    for old_batch in batches:\n',1)
s=s.replace('''        errors += p._validate_m1_alignment_batch_artifacts_against_manifest(corpus, batch=old_batch,''','''        old_manifest = p.chinese_alignment_batch_input_manifest(corpus, old_batch, _locked_ledgers=old_ledgers)\n        old_manifests[old_batch["batch_id"]] = old_manifest\n        errors += p._validate_m1_alignment_batch_artifacts_against_manifest(corpus, batch=old_batch,''',1)
s=s.replace('input_manifest=p.chinese_alignment_batch_input_manifest(corpus, old_batch, _locked_ledgers=old_ledgers))','input_manifest=old_manifest)',1)
a=s.index('    # Recheck every live input');b=s.index('    return dict(verified_delta_only',a);verify=s[a:b]
verify='    def verify_readset():\n'+''.join('    '+line+'\n' for line in verify.splitlines())
s=s[:a]+verify+'''    verify_readset()
    def reconstruct(current, signed_producer, responsibility_ids):
        verify_readset()
        bid = current.get("batch_id")
        if bid == BATCH_ID or bid not in old_manifests:
            _fail("new-source batch or unknown batch cannot receive inherited acceptance")
        expected = {**old_manifests[bid], "locked_inputs": delta["after_ledger_locks"]}
        prior_ids = _chain_ids(before_registry, bid)
        if current != expected or tuple(responsibility_ids) != prior_ids:
            _fail("inherited manifest or actual retained responsibility differs")
        prior_manifest = old_manifests[bid]
        if p.canonical_payload_sha256(prior_manifest) == signed_producer.get("input_manifest_sha256"):
            return p._m1_reconstruct_unchanged_input_sha256(current=current, predecessor=prior_manifest,
                producer=signed_producer, receipts=current_receipts, producer_receipt_id=prior_ids[0],
                review_receipt_id=prior_ids[1], adjudication_receipt_id=prior_ids[2])
        return p._m1_use_source_reconstructor(old_proof, prior_manifest, signed_producer, prior_ids)
    def predecessor_registry():
        verify_readset()
        return before["data/governance/task-receipts.tsv"], p.sha256_bytes(critical)
    report = dict(verified_delta_only=True, installation_authorized=False,
                  old_batches_verified=len(batches), scopes_verified=len(scopes),
                  prior_receipt_ids=list(previous_ids), current_receipt_ids=list(ids), delta=delta)
    return report, reconstruct, predecessor_registry, corpus, current_registry


def check_registered_preserved_successor(*, historical_evidence_view,
                                        historical_source_inputs: tuple[dict[str, str], ...]):
    """Expose the checked facts only, never a raw inheritance capability."""
    return _checked_transition(historical_evidence_view=historical_evidence_view,
                               historical_source_inputs=historical_source_inputs)[0]
'''
p.write_text(s)
# Append the explicit old source binding loader to the same case-specific module.
h=Path('source-successor-tech/historical_source_inputs.py').read_text();body=h[h.index('def load_exact_source_history('):]
body=body.replace('def load_exact_source_history(root, editorial):','def _load_exact_source_history():\n    from . import editorial_delta as editorial\n    root = p.ROOT',1)
body=body.replace('    root=Path(root).resolve(strict=True)','    root = p._NativePath(root).resolve(strict=True)',1)
body=body.replace('    assert __import__("hashlib").sha256(witness_raw).hexdigest().upper() == refs[0]["sha256"]','    if p.sha256_bytes(witness_raw) != refs[0]["sha256"]:\n        _fail("historical materialization locator drifted from its original lock")',1)
s=p.read_text()+"\n\n"+body+'''\n\ndef _verified_reconstructor(corpus, receipts):
    view, refs = _load_exact_source_history()
    _, reconstruct, prior_registry, rebuilt, registry = _checked_transition(
        historical_evidence_view=view, historical_source_inputs=refs)
    header = p._pipeline_governance.TASK_RECEIPT_HEADER
    supplied = [{key: row[key] for key in header} for row in receipts.get("by_id", {}).values()]
    if corpus != rebuilt or not receipts.get("valid") or supplied != registry:
        _fail("standard consumer does not name the same checked current source/registry")
    return reconstruct, prior_registry
'''
p.write_text(s)
