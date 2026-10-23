def _m3_locked_package_predecessor_context(
    producer: dict[str, Any], producer_receipt: dict[str, Any],
    receipts: dict[str, Any], receipt_path: Path | None,
    seen: frozenset[str],
) -> dict[str, Any]:
    """Read a confirmed package successor without reattributing its old carriers.

    Current P/C/A validation remains at the existing public caller. Here the
    complete unsigned payload, exact registered predecessor and each unchanged
    item are witnesses, not a new literary judgment or an author allowlist.
    """
    confirmation = producer.get("current_producer_confirmation")
    author = producer_receipt.get("task_id")
    if (not isinstance(confirmation, dict) or confirmation.get("confirmed") is not True
            or confirmation.get("task_id") != author
            or confirmation.get("producer_task_id", author) != author
            or confirmation.get("context_policy") != producer.get("context_policy")
            or confirmation.get("context_policy") != producer_receipt.get("context_policy")
            or confirmation.get("context_policy") not in {"full-context", "isolated-context", "blind-review"}):
        raise PipelineError("current package P confirmation identity/context differs from its receipt")
    unsigned_path = _m2_locked_reference({
        "path": confirmation.get("exact_unsigned_input_path"),
        "sha256": confirmation.get("exact_unsigned_input_sha256"),
    })
    unsigned = load_json(unsigned_path)
    def payload(value: Any) -> dict[str, Any]:
        if not isinstance(value, dict):
            raise PipelineError("confirmed unsigned package P must be an object")
        result = {key: val for key, val in value.items()
                  if key not in {"candidate_state", "limits", "current_producer_confirmation"}}
        binding = result.get("final_binding_and_inheritance")
        if not isinstance(binding, dict):
            raise PipelineError("confirmed package P must retain its inheritance binding")
        result["final_binding_and_inheritance"] = {
            key: val for key, val in binding.items() if key != "pending_actual_responsibility"
        }
        return result
    if payload(producer) != payload(unsigned):
        raise PipelineError("current package P differs from its exact confirmed unsigned payload")
    inherited = producer["final_binding_and_inheritance"]
    reference = inherited.get("actual_package_predecessor")
    prior_path = _m2_locked_reference({key: reference.get(key) for key in ("path", "sha256")}
                                      if isinstance(reference, dict) else reference)
    if reference["path"] in seen:
        raise PipelineError("cyclic package predecessor inheritance")
    prior = load_json(prior_path)
    if (not isinstance(prior, dict) or prior.get("stage") != "M3"
            or prior.get("batch_id") != producer.get("batch_id")):
        raise PipelineError("locked package predecessor is not the same M3 package")
    registry_rows = _read_exact_tsv_rows(
        receipt_path or TASK_RECEIPTS_PATH, TASK_RECEIPT_HEADER,
        label="M3 inherited carrier receipt registry", require_rows=True,
    )
    matches = [row for row in registry_rows if row["role"] == "producer"
               and row["stage"] == "M3" and row["scope_id"] == producer.get("batch_id")
               and row["output_path"] == reference["path"]
               and row["output_sha256"] == reference["sha256"]]
    if len(matches) != 1 or matches[0]["status"] not in {"completed", "superseded"}:
        raise PipelineError("package predecessor does not resolve one actual historical producer receipt")
    historical = matches[0]
    supplied = receipts.get("by_id", {}).get(historical["receipt_id"], {})
    if any(supplied.get(key) != historical[key] for key in TASK_RECEIPT_HEADER):
        raise PipelineError("package predecessor differs from the actual receipt registry")
    if prior.get("producer_task_id") != historical["task_id"]:
        raise PipelineError("package predecessor author differs from its historical receipt")
    def indexed(value: Any) -> dict[str, Any]:
        if (not isinstance(value, list) or any(not isinstance(row, dict)
                or not isinstance(row.get("item_id"), str) or not row["item_id"] for row in value)):
            raise PipelineError("package predecessor item records must have item IDs")
        result = {row["item_id"]: row for row in value}
        if len(result) != len(value):
            raise PipelineError("package predecessor contains duplicate item IDs")
        return result
    current_records, prior_records = indexed(producer.get("item_records")), indexed(prior.get("item_records"))
    if current_records.keys() != prior_records.keys():
        raise PipelineError("package successor must retain the exact predecessor item set")
    changed = {key for key in current_records if current_records[key] != prior_records[key]}
    declared = inherited.get("current_literary_change_item_ids")
    if (not isinstance(declared, list) or any(not isinstance(key, str) for key in declared)
            or len(declared) != len(set(declared)) or set(declared) != changed
            or type(inherited.get("inherited_unchanged_item_count")) is not int
            or inherited["inherited_unchanged_item_count"] != len(prior_records) - len(changed)):
        raise PipelineError("package successor changed/unchanged scope differs from its exact predecessor")
    context = {"author": historical["task_id"], "records": prior_records,
               "package_predecessor": True, "changed_item_ids": changed}
    prior_binding = prior.get("final_binding_and_inheritance")
    if isinstance(prior_binding, dict) and any(key in prior_binding for key in ("actual_package_predecessor", "actual_prior_P")):
        context["prior_context"] = _m3_locked_inherited_item_context(
            prior, historical, receipts, receipt_path, _seen=seen | {reference["path"]},
        )
    return context


def _m3_package_inherited_review_reason(
    producer: dict[str, Any], review: dict[str, Any],
    record: dict[str, Any], item_id: str, context: dict[str, Any] | None,
) -> str | None:
    """Read this exact unchanged-item C disposition, never supply a judgment."""
    if not context or not context.get("package_predecessor"):
        return None
    scope = review.get("review_scope")
    if not isinstance(scope, dict):
        return None
    changed = scope.get("current_literary_successor_items")
    if (not isinstance(changed, list) or any(not isinstance(key, str) for key in changed)
            or len(changed) != len(set(changed)) or set(changed) != context["changed_item_ids"]
            or scope.get("current_route_only_items") != []
            or scope.get("complete_package_item_count") != len(context["records"])
            or scope.get("unchanged_item_count") != len(context["records"]) - len(changed)
            or item_id in context["changed_item_ids"]
            or record.get("recommendation") != "accepted"
            or record.get("review_basis") != "unchanged-complete-effective-P-C-A-inherited-not-newly-reread"):
        return None
    matches = [(index, value) for index, value in enumerate(producer.get("item_records", []))
               if isinstance(value, dict) and value.get("item_id") == item_id]
    if (len(matches) != 1 or matches[0][1] != context["records"].get(item_id)
            or record.get("producer_item_pointer") != f"/item_records/{matches[0][0]}"):
        return None
    reason = scope.get("inherited_review")
    return reason if isinstance(reason, str) and reason.strip() else None
