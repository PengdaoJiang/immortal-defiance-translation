def _m3_inherited_m2_input_sha256(
    *, producer: dict[str, Any], producer_receipt: dict[str, str],
    review_receipt: dict[str, str], adjudication_receipt: dict[str, str],
    batch_id: str, item_inputs: list[dict[str, str]], receipts: dict[str, Any],
    snapshot_path: Path, tables: dict[str, list[dict[str, str]]],
    research_source_metadata: dict[str, dict[str, str]],
    _m2_acceptance_reuse: tuple[M3M2AcceptanceReuseProof, object] | None = None,
) -> str:
    """Keep exact old M2 inputs through actual signed successor snapshots."""
    manifest = _m3_locked_input_manifest(producer, producer_receipt, batch_id)
    snapshot = load_json(snapshot_path)
    originals, _ = _m2_accepted_successor_evidence(snapshot, receipts,
        _m2_acceptance_reuse=_m2_acceptance_reuse)
    seen = set()
    while True:
        _m3_verify_unchanged_m2_dependencies(
            originals, {row["item_id"] for row in item_inputs}, tables, research_source_metadata)
        old_raw = originals[M2_NOMENCLATURE_SNAPSHOT_PATH]
        old = json.loads(old_raw)
        old_hash = sha256_bytes(old_raw)
        old_rows = list(csv.DictReader(io.StringIO(
            originals[TASK_RECEIPTS_PATH].decode("utf-8-sig")), delimiter="\t"))
        old_by_id = {row["receipt_id"]: row for row in old_rows}
        for row in (producer_receipt, review_receipt, adjudication_receipt):
            if old_by_id.get(row["receipt_id"]) != {field: row[field] for field in TASK_RECEIPT_HEADER}:
                raise PipelineError("M3 M2-input inheritance requires the exact unchanged old package chain")
        if old_hash == manifest.get("m2_snapshot_sha256"):
            break
        if old_hash in seen:
            raise PipelineError("cyclic M2 predecessor input inheritance")
        seen.add(old_hash)
        # Only a real earlier M2 P's exact signed 24 may supply another hop.
        # Historical statuses come from those immutable bytes, never revived
        # in the current registry or treated as a new acceptance.
        selected_ids = _accepted_control_chain_ids(old_rows, old, "M2", "PROJECT")
        registry_raw = originals[TASK_RECEIPTS_PATH]
        def historical_reader(logical: str) -> bytes:
            return registry_raw if logical == TASK_RECEIPTS_PATH.relative_to(ROOT).as_posix() else (ROOT / logical).read_bytes()
        history = _pipeline_governance.validate_selected_task_receipts(selected_ids,
            workspace_root=ROOT, byte_reader=historical_reader)
        binding = validate_codex_artifact_receipts(old, history, stage="M2", scope_id="PROJECT",
            producer_required=True, review_required=True, acceptance_required=True,
            subject_sha256=governed_subject_sha256(old))
        if not history.get("valid") or binding["errors"] or not binding["receipt_chain_accepted"]:
            raise PipelineError("M3 older M2 input lacks the exact historical accepted chain")
        row = history["by_id"][old["producer_receipt_id"]]
        prior_p = load_json(_m2_locked_reference({"path": row["output_path"], "sha256": row["output_sha256"]}))
        root = prior_p.get("candidate_root")
        if not isinstance(root, str) or Path(root).is_absolute():
            raise PipelineError("M3 older M2 input lacks its exact signed candidate root")
        earlier, _ = _m2_signed_successor_inputs(row, old, (ROOT / root).resolve())
        earlier_doc = json.loads(earlier[M2_NOMENCLATURE_SNAPSHOT_PATH])
        prior_path = _m2_locked_reference(old.get("prior_snapshot"))
        if (prior_path.read_bytes() != earlier[M2_NOMENCLATURE_SNAPSHOT_PATH]
                or earlier_doc.get("status") != "captured"
                or earlier_doc.get("source_critical_sha256") != old.get("source_critical_sha256")):
            raise PipelineError("M3 older M2 input is not the exact same-source signed predecessor")
        originals = earlier
    expected = {"schema_version": 1, "stage": "M3", "batch_id": batch_id,
        "m2_snapshot_sha256": old_hash, "m2_chinese_projection_sha256": old["chinese_projection_sha256"],
        "item_inputs": item_inputs}
    if manifest != expected:
        raise PipelineError("M3 inherited manifest must retain exact old M2 and unchanged complete item inputs")
    if _m2_acceptance_reuse is not None:
        # Recheck the same sealed snapshot/code/readset and signed source
        # endpoints before this inheritance result leaves its owning call.
        _m2_accepted_successor_evidence(snapshot, receipts,
            _m2_acceptance_reuse=_m2_acceptance_reuse)
    return canonical_payload_sha256(manifest)
