def _m2_source_predecessor_corpus(
    corpus: Corpus, critical_sha256: str, receipts: dict[str, Any],
    source_inputs: tuple[Path, Path, Path], *, prior_critical_sha256: str,
) -> tuple[Corpus, str]:
    """Select the exact old source only after the actual source/M1 precheck.

    This returns data for historical validation, not a guard result or a new
    M2/M3/M4 acceptance. Callers must still validate all signed old controls.
    """
    if (not isinstance(source_inputs, tuple) or len(source_inputs) != 3
            or any(not isinstance(path, Path) or not path.resolve().is_relative_to(ROOT.resolve())
                   or not path.is_file() for path in source_inputs)):
        raise PipelineError("M2 source predecessor requires the exact three source evidence paths")
    witness = load_json(source_inputs[0])
    if (witness.get("before_critical_sha256") != prior_critical_sha256
            or witness.get("after_critical_sha256") != critical_sha256
            or prior_critical_sha256 == critical_sha256):
        raise PipelineError("M2 source predecessor old/new critical binding differs")
    # Never replace this real precheck with a boolean or validator callback.
    _m1_source_successor_reconstructor(corpus, receipts, source_inputs)
    config = load_config()
    _, _, lines, _ = read_and_validate_baseline(config)
    before_ref = witness["before_ledgers"]["data/editorial/patches.json"]
    before_path = _m2_locked_reference(before_ref)
    records, _ = apply_patches(lines, {**config, "patches_path": before_path.relative_to(ROOT).as_posix()})
    raw = ("\r\n".join(record.text for record in records) + "\r\n").encode("utf-8")
    if (sha256_bytes(raw) != prior_critical_sha256 or source_inputs[2].read_bytes() != raw):
        raise PipelineError("M2 source predecessor standard reconstruction differs from the exact old critical")
    return segment_corpus(records, lines, config), prior_critical_sha256


def _m2_signed_source_transaction_context(
    corpus: Corpus, critical_sha256: str, document: dict[str, Any], receipts: dict[str, Any],
    *, candidate_root: Path, originals: dict[Path, bytes],
) -> tuple[Corpus, str, tuple[Path, Path, Path]]:
    """Bind pre-snapshot M1 validation to the real new PROJECT's signed input.

    This is a preflight component only. It neither replaces the existing
    accepted-successor transaction nor bypasses its old M2/M3/M4 validators.
    """
    chain = validate_codex_artifact_receipts(document, receipts, stage="M2", scope_id="PROJECT",
        producer_required=True, review_required=True, acceptance_required=True,
        subject_sha256=governed_subject_sha256(document))
    if (not receipts.get("valid") or document.get("status") != "captured"
            or document.get("schema_version") != 2 or chain["errors"]
            or not chain["receipt_chain_accepted"]
            or document.get("source_critical_sha256") != critical_sha256
            or set(originals) != set(_m2_successor_formal_paths())):
        raise PipelineError("M2 source transaction requires the actual new PROJECT chain and exact 24 predecessors")
    row = receipts["by_id"][document["producer_receipt_id"]]
    signed_originals, _ = _m2_signed_successor_inputs(row, document, candidate_root)
    if signed_originals != originals:
        raise PipelineError("M2 source transaction does not match its actual signed complete predecessor bytes")
    producer = load_json(_m2_locked_reference({"path": row["output_path"], "sha256": row["output_sha256"]}))
    manifest = load_json(_m2_locked_reference(producer["input_manifest"]))
    source_inputs = _m1_source_input_references(manifest.get("accepted_successor"), critical_sha256)
    if source_inputs is None:
        raise PipelineError("M2 cross-source transaction lacks the real new P's signed three source references")
    old_snapshot = json.loads(originals[M2_NOMENCLATURE_SNAPSHOT_PATH])
    old_corpus, old_critical = _m2_source_predecessor_corpus(corpus, critical_sha256, receipts,
        source_inputs, prior_critical_sha256=old_snapshot.get("source_critical_sha256"))
    # The new snapshot is not formal yet: ordinary discovery would find the old
    # PROJECT. Explicitly consume this real new P's exact references instead.
    alignment = validate_chinese_alignment(corpus, source_inputs=source_inputs)
    if not alignment.get("valid") or not alignment.get("complete_for_translation"):
        raise PipelineError("M2 source transaction requires complete actual current M1 with the signed source inputs")
    return old_corpus, old_critical, source_inputs
