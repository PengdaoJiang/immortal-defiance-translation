_M1_SOURCE_RECONSTRUCTOR_CAPABILITY = object()


def _m1_source_successor_reconstructor(
    corpus: Corpus, receipts: dict[str, Any], inputs: tuple[Path, Path, Path],
) -> Any:
    """Check the real source/M1 successor once, then reconstruct only old locks.

    inputs are existing materialization results, reviewed patch append, and an
    immutable old critical file. They locate evidence, not grant acceptance.
    The four actual accepted M1 chains and their current canonical inputs are
    mandatory. No M2/M3 permission or acceptance is produced here.
    """
    if (not receipts.get("valid") or not isinstance(inputs, tuple) or len(inputs) != 3
            or any(not isinstance(path, Path) or not path.resolve().is_relative_to(ROOT.resolve())
                   or not path.is_file() for path in inputs)):
        raise PipelineError("M1 source successor requires its exact three evidence paths")
    witness = load_json(inputs[0])
    packages = witness.get("m1_packages")
    if (not isinstance(packages, list) or len(packages) != 4
            or len({row.get("batch_id") for row in packages if isinstance(row, dict)}) != 4):
        raise PipelineError("M1 source successor requires the four real changed packages")
    batches = {row["batch_id"]: row for row in chinese_alignment_batches(corpus)}
    prior_locks: list[dict[str, str]] | None = None
    after_locks: list[dict[str, str]] | None = None
    expected_changed: set[str] = set()
    for package in packages:
        batch_id = package.get("batch_id")
        batch = batches.get(batch_id)
        if batch is None:
            raise PipelineError("M1 source successor changed package is not current")
        chain = resolve_accepted_receipt_scope(receipts, stage="M1", scope_id=batch_id,
            subject_sha256=package.get("subject_sha256", ""))
        if not chain.get("valid"):
            raise PipelineError(f"M1 source successor lacks actual accepted new chain: {batch_id}")
        adjudication_id = chain["adjudication_receipt_id"]
        review_id = receipts["by_id"][adjudication_id]["review_of_receipt_id"]
        producer_id = receipts["by_id"][review_id]["review_of_receipt_id"]
        ids = [producer_id, review_id, adjudication_id]
        row = receipts["by_id"][ids[0]]
        producer = load_json(_m2_locked_reference({"path": row["output_path"], "sha256": row["output_sha256"]}))
        canonical = chinese_alignment_batch_input_manifest(corpus, batch)
        signed_input = load_json(_m2_locked_reference(package["canonical_input"]))
        digest = canonical_payload_sha256(canonical)
        if (canonical != signed_input or digest != package.get("input_manifest_sha256")
                or producer.get("input_manifest_sha256") != digest or row.get("input_sha256") != digest
                or producer.get("input_manifest_path") != package["canonical_input"]["path"]
                or producer.get("producer_task_id") != row["task_id"]
                or producer.get("context_policy") != row["context_policy"]):
            raise PipelineError("M1 source successor canonical input/real P binding differs")
        # The existing complete validator checks actual C/A, every scope subject,
        # source hash, issue set and disposition. No synthetic accepted fallback.
        scope_rows = _read_exact_tsv_rows(_m2_locked_reference(package["blank_governance_rows"]),
            CHINESE_REVIEW_HEADER, label="M1 source successor governed rows", require_rows=True)
        rows_by_scope = {value["scope_id"]: value for value in scope_rows}
        if (len(rows_by_scope) != len(scope_rows) or set(rows_by_scope) != set(batch["scope_ids"])
                or chinese_alignment_batch_subject_sha256(batch["scope_ids"], rows_by_scope) != package["subject_sha256"]):
            raise PipelineError("M1 source successor complete governed scope differs")
        errors = validate_m1_alignment_batch_artifacts(corpus, batch=batch, rows_by_scope=rows_by_scope,
            receipts=receipts, producer_receipt_id=ids[0], review_receipt_id=ids[1], adjudication_receipt_id=ids[2],
            dossier_path=row["output_path"], subject_sha256=package["subject_sha256"])
        if errors:
            raise PipelineError("M1 source successor actual P/C/A artifacts differ: " + "; ".join(errors[:4]))
        prior = load_json(_m2_locked_reference(producer.get("inheritance", {}).get("actual_prior_input")))
        prior_ref = producer.get("inheritance", {}).get("actual_prior_P")
        prior_producer = load_json(_m2_locked_reference(prior_ref))
        historical = [value for value in receipts.get("by_id", {}).values()
                      if value.get("role") == "producer" and value.get("stage") == "M1"
                      and value.get("scope_id") == batch_id
                      and value.get("output_path") == prior_ref["path"]
                      and value.get("output_sha256") == prior_ref["sha256"]]
        if (len(historical) != 1 or historical[0].get("status") not in {"completed", "superseded"}
                or prior.get("batch_id") != batch_id or prior.get("stage") != "M1"
                or prior_producer.get("batch_id") != batch_id
                or prior_producer.get("input_manifest_sha256") != canonical_payload_sha256(prior)
                or historical[0].get("input_sha256") != canonical_payload_sha256(prior)):
            raise PipelineError("M1 source successor does not identify its exact real predecessor P/input")
        current_locks, old_locks = canonical.get("locked_inputs"), prior.get("locked_inputs")
        if prior_locks is not None and (prior_locks != old_locks or after_locks != current_locks):
            raise PipelineError("M1 source successor packages disagree on old/new ledger locks")
        prior_locks, after_locks = old_locks, current_locks
        expected_changed.update(package.get("changed_scopes", []))
    assert prior_locks is not None and after_locks is not None
    for key, locks in (("before_ledgers", prior_locks), ("candidate_ledgers", after_locks)):
        refs = witness.get(key, {})
        if (set(refs) != set(M1_ALIGNMENT_INPUT_PATHS)
                or len(locks) != len(M1_ALIGNMENT_INPUT_PATHS)
                or {lock["path"] for lock in locks} != set(M1_ALIGNMENT_INPUT_PATHS)):
            raise PipelineError("M1 source successor ledger witness set differs")
        for lock in locks:
            ref = refs[lock["path"]]
            if ref.get("sha256") != lock["sha256"]:
                raise PipelineError("M1 source successor ledger witness is not signed by the real M1 input")
            _m2_locked_reference(ref)
    config = load_config()
    before_patch_ref = witness["before_ledgers"]["data/editorial/patches.json"]
    after_patch_ref = witness["candidate_ledgers"]["data/editorial/patches.json"]
    before_patch, after_patch = [load_json(_m2_locked_reference(ref)) for ref in (before_patch_ref, after_patch_ref)]
    delta = _source_anchored_patch_delta(before_patch, after_patch, load_json(inputs[1]), config)
    if (len(delta) != 8 or sorted(row["source_line"] for row in delta) != witness.get("changed_source_lines")
            or len(expected_changed) != 5):
        raise PipelineError("M1 source successor is not the exact eight-line/five-unit delta")
    appended: dict[str, list[dict[str, str]]] = {}
    for logical in M1_ALIGNMENT_INPUT_PATHS:
        if not logical.endswith(".tsv"):
            continue
        before_raw, after_raw = [_m2_locked_reference(witness[key][logical]).read_bytes()
                                 for key in ("before_ledgers", "candidate_ledgers")]
        prior_rows = list(csv.DictReader(io.StringIO(before_raw.decode("utf-8-sig")), delimiter="\t"))
        current_rows = list(csv.DictReader(io.StringIO(after_raw.decode("utf-8-sig")), delimiter="\t"))
        if (not before_raw.endswith(b"\n") or not after_raw.startswith(before_raw)
                or current_rows[:len(prior_rows)] != prior_rows or len(current_rows) != len(prior_rows) + len(delta)):
            raise PipelineError("M1 source successor must preserve every old ledger byte and append exactly eight rows")
        appended[logical] = current_rows[len(prior_rows):]
    issue_ids = {row["issue_id"] for row in delta}
    for logical in ("data/editorial/issues.tsv", "data/editorial/issue-scopes.tsv"):
        if {row["issue_id"] for row in appended[logical]} != issue_ids:
            raise PipelineError("M1 source successor issue/scope append does not bind the exact eight patches")
    if ({row["scope_id"] for row in appended["data/editorial/issue-scopes.tsv"]} != expected_changed
            or {row["sample_lines"] for row in appended["data/editorial/typo-candidates.tsv"]} != {str(row["source_line"]) for row in delta}
            or len({row["candidate_id"] for row in appended["data/editorial/typo-candidates.tsv"]}) != len(delta)):
        raise PipelineError("M1 source successor typo/scope append exceeds the exact changed lines/units")
    # Standard source processing only. No run_build, QA, gate or receipt writes.
    baseline_raw, _, original_lines, _ = read_and_validate_baseline(config)
    if _m2_locked_reference(witness.get("baseline")).read_bytes() != baseline_raw:
        raise PipelineError("M1 source successor immutable baseline differs")
    corpora = []
    for ref in (before_patch_ref, after_patch_ref):
        records, _ = apply_patches(original_lines, {**config, "patches_path": ref["path"]})
        raw = ("\r\n".join(record.text for record in records) + "\r\n").encode("utf-8")
        if ref is before_patch_ref:
            if (sha256_bytes(raw) != witness.get("before_critical_sha256")
                    or inputs[2].read_bytes() != raw):
                raise PipelineError("M1 source successor exact old critical reproduction differs")
        else:
            critical_ref = witness["source_generated_outputs"]["critical"]
            if (sha256_bytes(raw) != witness.get("after_critical_sha256")
                    or _m2_locked_reference(critical_ref).read_bytes() != raw):
                raise PipelineError("M1 source successor exact new critical reproduction differs")
        corpora.append(segment_corpus(records, original_lines, config))
    if corpora[1] != corpus or chinese_alignment_batches(corpora[0]) != chinese_alignment_batches(corpus):
        raise PipelineError("M1 source successor current corpus or partition differs")
    before_scopes = {row["scope_id"]: row for row in chinese_alignment_scopes(corpora[0])}
    current_scopes = {row["scope_id"]: row for row in chinese_alignment_scopes(corpus)}
    if (before_scopes.keys() != current_scopes.keys()
            or {key for key in current_scopes if current_scopes[key] != before_scopes[key]} != expected_changed):
        raise PipelineError("M1 source successor changed scopes exceed the accepted four packages")
    changed_batches = {row["batch_id"] for row in packages}
    def reconstruct(current: dict[str, Any], producer: dict[str, Any], ids: tuple[str, str, str]) -> str:
        if current.get("batch_id") in changed_batches or current.get("locked_inputs") != after_locks:
            raise PipelineError("M1 source inheritance cannot replace a changed package or unbound ledger")
        predecessor = {**current, "locked_inputs": prior_locks}
        return _m1_reconstruct_unchanged_input_sha256(current=current, predecessor=predecessor,
            producer=producer, receipts=receipts, producer_receipt_id=ids[0], review_receipt_id=ids[1], adjudication_receipt_id=ids[2])
    # An internal, invocation-local reconstruction capability, not an input
    # boolean or caller-supplied validator callback. The ordinary no-delta path
    # never creates or consumes it; current C/A remain independently mandatory.
    return reconstruct, _M1_SOURCE_RECONSTRUCTOR_CAPABILITY
