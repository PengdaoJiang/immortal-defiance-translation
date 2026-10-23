def _m3_locked_input_manifest(
    producer: dict[str, Any], producer_receipt: dict[str, str], batch_id: str,
) -> dict[str, Any]:
    """Read the P's exact canonical input across its existing locked layouts."""
    digest = producer_receipt.get("input_sha256")
    if (producer.get("producer_task_id") != producer_receipt.get("task_id")
            or producer.get("stage") != "M3" or producer.get("batch_id") != batch_id
            or producer_receipt.get("stage") != "M3" or producer_receipt.get("scope_id") != batch_id
            or producer.get("input_manifest_sha256") != digest):
        raise PipelineError("M3 inherited manifest author/scope/input binding differs")
    references = []
    direct = producer.get("input_manifest")
    canonical = producer.get("final_binding_and_inheritance", {}).get("canonical_input_manifest")
    for ref in (direct, canonical):
        if ref is not None:
            if not isinstance(ref, dict):
                raise PipelineError("M3 canonical input reference must be an object")
            references.append((ref, True))
    references.extend((ref, False) for ref in producer.get("attachments", [])
        if isinstance(ref, dict) and isinstance(ref.get("formal_target_path"), str)
        and Path(ref["formal_target_path"]).name == "input-manifest.json")
    matches = {}
    for ref, explicit in references:
        logical = ref.get("formal_target_path") or ref.get("path")
        raw_sha = ref.get("raw_sha256", ref.get("sha256"))
        path = _m2_locked_reference({"path": logical, "sha256": raw_sha})
        manifest = load_json(path)
        actual = canonical_payload_sha256(manifest)
        declared = ref.get("canonical_sha256", ref.get("canonical_payload_sha256", digest))
        if explicit and (actual != digest or declared != digest):
            raise PipelineError("M3 explicit canonical input differs from the actual P receipt")
        if actual == digest:
            if (manifest.get("stage") != "M3" or manifest.get("batch_id") != batch_id
                    or manifest.get("schema_version") != 1):
                raise PipelineError("M3 canonical input stage/package differs")
            matches[(logical, raw_sha)] = manifest
    if len(matches) != 1:
        raise PipelineError("M3 requires one exact hash-locked canonical input for this P")
    return next(iter(matches.values()))
