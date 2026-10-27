def _m2_source_old_read_bindings(
    corpus: Corpus, critical_sha256: str, document: dict[str, Any], receipts: dict[str, Any],
    *, candidate_root: Path, originals: dict[Path, bytes],
) -> tuple[dict[Path, bytes], Corpus, str, tuple[Path, Path, Path], dict[str, Any], list[dict[str, str]]]:
    """Bind eight historical reads to actual pre-source bytes, never new rows."""
    old_corpus, old_critical, source_inputs, alignment = _m2_signed_source_transaction_context(
        corpus, critical_sha256, document, receipts, candidate_root=candidate_root, originals=originals)
    row = receipts["by_id"][document["producer_receipt_id"]]
    producer = load_json(_m2_locked_reference({"path": row["output_path"], "sha256": row["output_sha256"]}))
    manifest = load_json(_m2_locked_reference(producer["input_manifest"]))
    prior = manifest["accepted_successor"].get("source_predecessor")
    if not isinstance(prior, dict) or set(prior) != {"registry", "gate", "alignment"}:
        raise PipelineError("M2 cross-source input must lock the actual pre-source registry/gate/alignment")
    paths = {key: _m2_locked_reference(ref) for key, ref in prior.items()}
    targets = {"registry": TASK_RECEIPTS_PATH, "gate": GATE_PATH, "alignment": CHINESE_REVIEW_STATUS_PATH}
    if any(paths[key] == targets[key].resolve() for key in paths) or len(set(paths.values())) != 3:
        raise PipelineError("M2 pre-source witnesses must survive their formal replacement")
    old_raw = {key: path.read_bytes() for key, path in paths.items()}
    parse = lambda raw: list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))
    before, after = parse(old_raw["registry"]), parse(originals[TASK_RECEIPTS_PATH])
    new_m1_ids: set[str] = set()
    old_m1_ids: set[str] = set()
    witness = load_json(source_inputs[0])
    for package in witness["m1_packages"]:
        chain = resolve_accepted_receipt_scope(receipts, stage="M1", scope_id=package["batch_id"],
            subject_sha256=package["subject_sha256"])
        if not chain.get("valid"):
            raise PipelineError("M2 pre-source comparison lacks the actual current M1 chain")
        aid = chain["adjudication_receipt_id"]
        cid = receipts["by_id"][aid]["review_of_receipt_id"]
        pid = receipts["by_id"][cid]["review_of_receipt_id"]
        new_m1_ids.update((pid, cid, aid))
        p_row = receipts["by_id"][pid]
        p_doc = load_json(_m2_locked_reference({"path": p_row["output_path"], "sha256": p_row["output_sha256"]}))
        ids = p_doc.get("inheritance", {}).get("actual_prior_chain_ids")
        if not isinstance(ids, list) or len(ids) != 3 or any(not isinstance(value, str) for value in ids):
            raise PipelineError("M2 pre-source comparison lacks the exact old three M1 receipts")
        control = dict(zip(("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"), ids, strict=True))
        old_m1_ids.update(_accepted_control_chain_ids(before, control, "M1", package["batch_id"]))
    if len(old_m1_ids) != 12 or len(new_m1_ids) != 12 or len(after) != len(before) + 12:
        raise PipelineError("M2 pre-source registry differs beyond the exact four old/new M1 chains")
    if ([value["receipt_id"] for value in after[:len(before)]] != [value["receipt_id"] for value in before]
            or {value["receipt_id"] for value in after[len(before):]} != new_m1_ids):
        raise PipelineError("M2 pre-source registry order or actual twelve appended IDs differ")
    changed = set()
    for original, current in zip(before, after[:len(before)], strict=True):
        if original == current:
            continue
        if (original["receipt_id"] not in old_m1_ids or current["status"] not in {"stale", "superseded"}
                or not current["notes"].strip() or current["notes"] == original["notes"]
                or any(original[key] != current[key] for key in TASK_RECEIPT_HEADER if key not in {"status", "notes"})):
            raise PipelineError("M2 pre-source registry cannot rewrite provenance or unrelated lifecycle")
        changed.add(original["receipt_id"])
    if changed != old_m1_ids:
        raise PipelineError("M2 pre-source registry must close exactly the four old M1 chains")
    for value in after[len(before):]:
        if any(value[key] != receipts["by_id"][value["receipt_id"]].get(key) for key in TASK_RECEIPT_HEADER):
            raise PipelineError("M2 pre-source append is not the exact real current M1 output")
    def history_reader(logical: str) -> bytes:
        return old_raw["registry"] if logical == TASK_RECEIPTS_PATH.relative_to(ROOT).as_posix() else (ROOT / logical).read_bytes()
    selected = _pipeline_governance.validate_selected_task_receipts(sorted(old_m1_ids), workspace_root=ROOT,
        byte_reader=history_reader)
    if not selected["valid"]:
        raise PipelineError("M2 pre-source witness does not retain the actual old M1 outputs: " + "; ".join(selected["errors"][:3]))
    old_gate, new_gate = json.loads(old_raw["gate"]), json.loads(originals[GATE_PATH])
    for gate in (old_gate, new_gate):
        if gate.get("editorial_decisions", {}).get("full_text_alignment_completed") is not True:
            raise PipelineError("M2 source transition cannot invent old or current M1 completion")
    old_gate.pop("notes", None)
    new_gate.pop("notes", None)
    for gate in (old_gate, new_gate):
        gate["artifact_locks"].pop("full_text_alignment_completed", None)
    if old_gate != new_gate:
        raise PipelineError("M2 source transition gate differs beyond the actual M1 lock and notes")
    bindings = {targets[key]: raw for key, raw in old_raw.items()}
    bindings[ROOT / "build/zh-critical.txt"] = source_inputs[2].read_bytes()
    for logical, ref in witness["before_ledgers"].items():
        bindings[ROOT / logical] = _m2_locked_reference(ref).read_bytes()
    expected = {TASK_RECEIPTS_PATH, GATE_PATH, CHINESE_REVIEW_STATUS_PATH, ROOT / "build/zh-critical.txt",
        *(ROOT / logical for logical in M1_ALIGNMENT_INPUT_PATHS)}
    if set(bindings) != expected or len(bindings) != 8:
        raise PipelineError("M2 pre-source read domain must be exactly eight bound inputs")
    watched = [{"path": row["output_path"], "sha256": row["output_sha256"]}, producer["input_manifest"],
        *manifest["accepted_successor"]["source_inputs"], *prior.values(), *witness["before_ledgers"].values()]
    return bindings, old_corpus, old_critical, source_inputs, alignment, watched


def _m2_source_predecessor_reads(
    corpus: Corpus, critical_sha256: str, document: dict[str, Any], receipts: dict[str, Any],
    *, candidate_root: Path, originals: dict[Path, bytes],
) -> Any:
    """Route exactly eight locked old reads for one synchronous old-state check.

    Existing validators and their nested current-source guard run unchanged.
    No callback, result, receipt status or persistent current view is accepted.
    """
    from contextlib import contextmanager
    from threading import get_ident
    bindings, old_corpus, old_critical, source_inputs, alignment, watched = _m2_source_old_read_bindings(
        corpus, critical_sha256, document, receipts, candidate_root=candidate_root, originals=originals)
    view = {path.resolve(): raw for path, raw in bindings.items()}
    @contextmanager
    def old_reads():
        for path, raw in originals.items():
            if path.read_bytes() != raw:
                raise PipelineError("M2 source predecessor changed before old-state validation")
        original_open = Path.open
        thread_id = get_ident()
        def read_old(path: Path, mode: str = "r", buffering: int = -1, encoding: str | None = None,
                     errors: str | None = None, newline: str | None = None):
            raw = view.get(path.resolve()) if get_ident() == thread_id else None
            if raw is None:
                return original_open(path, mode, buffering=buffering, encoding=encoding, errors=errors, newline=newline)
            if mode not in {"r", "rt", "rb"}:
                raise PipelineError("M2 historical source read domain is read-only")
            return io.BytesIO(raw) if "b" in mode else io.StringIO(raw.decode(encoding or "utf-8", errors=errors or "strict"), newline=newline)
        Path.open = read_old
        try:
            yield old_corpus, old_critical, source_inputs, alignment
        finally:
            Path.open = original_open
            for path, raw in originals.items():
                if path.read_bytes() != raw:
                    raise PipelineError("M2 source predecessor changed during old-state validation")
            for reference in watched:
                _m2_locked_reference(reference)
    return old_reads()


def _m2_validate_accepted_predecessor(
    corpus: Corpus, critical: str, official: list[dict[str, str]], proposed: list[dict[str, str]],
    originals: dict[Path, bytes],
) -> None:
    current = validate_nomenclature(corpus, critical)
    old_m2 = validate_m2_nomenclature_snapshot(current, critical)
    old_m3 = validate_m3_naming_snapshot(current, critical)
    pilot = validate_pilot_approval(corpus, critical, entry_authorized=True, path=PILOT_APPROVAL_PATH)
    style = validate_style_freeze(entry_authorized=True, pilot_report=pilot, path=STYLE_FREEZE_PATH)
    gate_doc = load_json(GATE_PATH)
    gate_decisions = validate_editorial_decisions(gate_doc)
    gate_locks = validate_gate_artifact_locks(gate_doc, gate_decisions)
    needed = ["chinese_nomenclature_research_completed", "english_naming_system_approved"]
    for control, decision in ((pilot, "pilot_translation_approved"), (style, "style_guide_frozen")):
        if not control["valid"] or (control["status"] != "not-started" and not control["complete"]):
            raise PipelineError("M2 accepted successor requires valid completed or absent M4 controls")
        if control["complete"]:
            needed.append(decision)
    if (not current["valid"] or not old_m2["complete"] or not old_m3["complete"]
            or not all(gate_decisions[key] and gate_locks["verified"].get(key) for key in needed)):
        raise PipelineError("M2 accepted successor requires the actual accepted M2/M3 predecessor")
    _prepare_m2_accepted_successor_registry(official, proposed, originals)
