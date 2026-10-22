def _source_anchored_patch_delta(
    before: dict[str, Any], after: dict[str, Any],
    reviewed: dict[str, Any], config: dict[str, Any],
) -> list[dict[str, Any]]:
    """Check an exact approved append, not its literary acceptance.

    The caller must resolve reviewed bytes through the actual locked P/C/A and
    signed before/after witnesses. This pure comparison confers no acceptance,
    allocates no IDs and is deliberately not an active source-successor route.
    """
    header = {key: value for key, value in before.items() if key != "patches"}
    if (header != {key: value for key, value in after.items() if key != "patches"}
            or header != {key: value for key, value in reviewed.items() if key != "patches"}):
        raise PipelineError("Source delta must retain the exact ledger baseline and format")
    validate_patch_ledger(before, config)
    validate_patch_ledger(after, config)
    prior = before["patches"]
    additions = after["patches"][len(prior):]
    expected = reviewed.get("patches")
    if (after["patches"][:len(prior)] != prior
            or not isinstance(expected, list) or not expected
            or len(additions) != len(expected)):
        raise PipelineError("Source delta must preserve every old record and append exactly the reviewed edits")
    fields = {"kind", "source_line", "expected", "replacement", "reason"}
    review_keys = fields | {"patch_id", "issue_id", "status", "depends_on"}
    anchors: set[int] = set()
    for actual, original in zip(additions, expected, strict=True):
        if (not isinstance(original, dict) or set(original) - review_keys
                or not fields <= set(original)
                or original.get("kind") != "replace_line"
                or original.get("status") not in {"proposed", "approved"}
                or not isinstance(original.get("source_line"), int)
                or isinstance(original["source_line"], bool)
                or original.get("depends_on", []) != []
                or actual.get("depends_on", []) != []
                or actual["status"] != "approved"
                or any(actual.get(key) != original[key] for key in fields)
                or not isinstance(actual["replacement"], list)
                or len(actual["replacement"]) != 1
                or actual["replacement"][0] == actual["expected"]):
            raise PipelineError("Source delta differs from the exact reviewed single-line edit")
        # IDs are assigned only by the combination outlet. If a reviewed
        # artifact already assigned them, the installation cannot rename them.
        if any(original.get(key) is not None and original.get(key) != actual[key]
               for key in ("patch_id", "issue_id")):
            raise PipelineError("Source delta cannot replace reviewed assigned identifiers")
        line = actual["source_line"]
        if line in anchors:
            raise PipelineError("Source delta has a duplicate anchor")
        anchors.add(line)
    return additions


def _m1_reconstruct_unchanged_input_sha256(
    *, current: dict[str, Any], predecessor: dict[str, Any],
    producer: dict[str, Any], receipts: dict[str, Any],
    producer_receipt_id: str, review_receipt_id: str, adjudication_receipt_id: str,
) -> str:
    """Reconstruct a signed old input, changing only four ledger byte locks.

    No scope, paragraph, neighbor, patch ID, subject or original P/C/A may be
    substituted. This is a necessary equality check, NOT an inheritance grant:
    a future caller still needs the accepted exact source/ledger-delta witness.
    In particular, affected M1 packages cannot use this to avoid new chains.
    """
    for manifest in (current, predecessor):
        locks = manifest.get("locked_inputs")
        if (manifest.get("schema_version") != 1 or manifest.get("stage") != "M1"
                or not isinstance(manifest.get("batch_id"), str)
                or not manifest["batch_id"]
                or not isinstance(locks, list) or len(locks) != len(M1_ALIGNMENT_INPUT_PATHS)
                or any(not isinstance(lock, dict) or set(lock) != {"path", "sha256"}
                       or not isinstance(lock.get("path"), str)
                       or not isinstance(lock.get("sha256"), str)
                       or not re.fullmatch(r"[0-9A-F]{64}", lock["sha256"])
                       for lock in locks)
                or {lock["path"] for lock in locks} != set(M1_ALIGNMENT_INPUT_PATHS)):
            raise PipelineError("M1 source inheritance requires the exact canonical ledger-lock set")
    reconstructed = {**current, "locked_inputs": predecessor["locked_inputs"]}
    if reconstructed != predecessor:
        raise PipelineError("M1 source inheritance cannot conceal changed scope or neighboring evidence")
    digest = canonical_payload_sha256(reconstructed)
    row = receipts.get("by_id", {}).get(producer_receipt_id, {})
    if (producer.get("schema_version") != 1
            or producer.get("dossier_type") != "m1-alignment-batch"
            or producer.get("stage") != "M1"
            or producer.get("batch_id") != predecessor["batch_id"]
            or producer.get("input_manifest_sha256") != digest
            or row.get("input_sha256") != digest
            or not isinstance(producer.get("subject_sha256"), str)
            or not re.fullmatch(r"[0-9A-F]{64}", producer["subject_sha256"])):
        raise PipelineError("M1 reconstructed input must equal the actual old P and receipt input")
    errors = validate_receipt_chain(
        receipts, producer_receipt_id=producer_receipt_id,
        review_receipt_id=review_receipt_id, adjudication_receipt_id=adjudication_receipt_id,
        stage="M1", scope_id=predecessor["batch_id"],
        dossier_path=row.get("output_path", ""), subject_sha256=producer["subject_sha256"],
    )
    if errors:
        raise PipelineError("M1 source inheritance requires the unchanged accepted old chain: " + "; ".join(errors))
    signed_producer = load_json(_m2_locked_reference({
        "path": row["output_path"], "sha256": row["output_sha256"],
    }))
    if producer != signed_producer:
        raise PipelineError("M1 source inheritance cannot substitute the locked old producer dossier")
    return digest
