def _m1_source_input_references(declaration: Any, critical_sha256: str) -> tuple[Path, Path, Path] | None:
    """Read only exact source locators from the existing signed P input.

    These references grant no acceptance. The complete real source/M1 precheck
    must still issue the reconstructor subsequently consumed by M1.
    """
    if not isinstance(declaration, dict) or "source_inputs" not in declaration:
        return None
    refs = declaration["source_inputs"]
    if not isinstance(refs, list) or len(refs) != 3:
        raise PipelineError("M1 persisted source inputs require three exact locked references")
    paths = tuple(_m2_locked_reference(ref) for ref in refs)
    if len(set(paths)) != 3:
        raise PipelineError("M1 persisted source input references are duplicate")
    witness = load_json(paths[0])
    if (witness.get("after_critical_sha256") != critical_sha256
            or witness.get("before_critical_sha256") == critical_sha256
            or sha256_bytes(paths[2].read_bytes()) != witness.get("before_critical_sha256")):
        raise PipelineError("M1 persisted source inputs do not bind the current and exact prior critical text")
    return paths


def _m1_registered_source_inputs(receipts: dict[str, Any]) -> tuple[Path, Path, Path] | None:
    """Recover locators from the current real M2 PROJECT's locked input only.

    This does not call the M2/M3 semantic guard, avoiding a M1/M2 recursion. A
    current PROJECT chain is checked here only to locate its signed references;
    the independently accepted four M1 chains remain the source authority.
    """
    if not M2_NOMENCLATURE_SNAPSHOT_PATH.is_file():
        return None
    snapshot = load_json(M2_NOMENCLATURE_SNAPSHOT_PATH)
    row = receipts.get("by_id", {}).get(snapshot.get("producer_receipt_id"), {})
    if (snapshot.get("status") != "captured" or snapshot.get("schema_version") != 2
            or row.get("role") != "producer" or row.get("stage") != "M2"
            or row.get("scope_id") != "PROJECT"):
        return None
    producer = load_json(_m2_locked_reference({"path": row["output_path"], "sha256": row["output_sha256"]}))
    ref = producer.get("input_manifest")
    if not isinstance(ref, dict):
        return None  # Older no-delta M1 remains independent of an absent M2 locator.
    manifest = load_json(_m2_locked_reference(ref))
    declaration = manifest.get("accepted_successor")
    if not isinstance(declaration, dict) or "source_inputs" not in declaration:
        return None
    chain = validate_codex_artifact_receipts(snapshot, receipts, stage="M2", scope_id="PROJECT",
        producer_required=True, review_required=True, acceptance_required=True,
        subject_sha256=governed_subject_sha256(snapshot))
    if (not receipts.get("valid") or chain["errors"] or not chain["receipt_chain_accepted"]
            or ref.get("sha256") != row.get("input_sha256")
            or producer.get("task_id") != row.get("task_id")
            or producer.get("subject_sha256") != governed_subject_sha256(snapshot)
            or manifest.get("stage") != "M2" or manifest.get("scope_id") != "PROJECT"
            or manifest.get("subject_sha256") != governed_subject_sha256(snapshot)
            or manifest.get("chinese_projection_sha256") != snapshot.get("chinese_projection_sha256")
            or manifest.get("screening_sha256") != snapshot.get("screening_sha256")):
        raise PipelineError("M1 persisted source locator lacks the actual current M2 PROJECT/input binding")
    return _m1_source_input_references(declaration, snapshot.get("source_critical_sha256"))


def _m1_alignment_reconstructor(corpus: Corpus, receipts: dict[str, Any],
    source_inputs: tuple[Path, Path, Path] | None = None) -> Any:
    if source_inputs is None:
        source_inputs = _m1_registered_source_inputs(receipts)
    return (_m1_source_successor_reconstructor(corpus, receipts, source_inputs)
            if source_inputs is not None else None)
