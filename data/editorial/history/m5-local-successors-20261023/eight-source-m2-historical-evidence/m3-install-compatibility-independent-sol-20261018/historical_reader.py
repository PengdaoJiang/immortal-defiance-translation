def _m2_screening_evidence_reader(
    corpus: Corpus | None, critical_sha256: str, manifest: dict[str, Any],
    screening: dict[str, Any], receipts: dict[str, Any] | None,
    *, input_count: int, item_count: int,
) -> tuple[Any, Any]:
    """Resolve only old critical group evidence through the real signed source.

    One screening invocation owns this lazy proof. Current source/anchors are
    not routed; no persistent cache or caller-supplied permission is accepted.
    The provisional document binds the actual accepted P/input only. The
    caller still recomputes the complete current projection and validates it.
    """
    historical_ref: dict[str, str] | None = None
    historical_path: Path | None = None
    watched: list[dict[str, str]] = []
    def read_evidence(ref: Any) -> Path:
        nonlocal historical_ref, historical_path, watched
        if historical_ref is not None and ref == historical_ref:
            assert historical_path is not None
            return historical_path
        try:
            return _m2_locked_reference(ref)
        except PipelineError:
            if (corpus is None or not isinstance(ref, dict) or set(ref) != {"path", "sha256"}
                    or ref.get("path") != "build/zh-critical.txt"):
                raise
            if historical_ref is None:
                # Never use a historical witness to waive the live new source.
                _m2_locked_reference({"path": "build/zh-critical.txt", "sha256": critical_sha256})
                chain = resolve_accepted_receipt_scope(receipts or {}, stage="M2", scope_id="PROJECT")
                if not chain["valid"]:
                    raise PipelineError("M2 historical source evidence lacks the actual accepted PROJECT chain")
                by_id = (receipts or {})["by_id"]
                aid = chain["adjudication_receipt_id"]
                cid = by_id[aid]["review_of_receipt_id"]
                pid = by_id[cid]["review_of_receipt_id"]
                producer = load_json(_m2_locked_reference({"path": by_id[pid]["output_path"], "sha256": by_id[pid]["output_sha256"]}))
                root = producer.get("candidate_root")
                if not isinstance(root, str) or Path(root).is_absolute() or not (ROOT / root).resolve().is_relative_to(ROOT.resolve()):
                    raise PipelineError("M2 historical source evidence lacks the exact signed candidate root")
                document = m2_nomenclature_snapshot_document({"acceptance_profile": M2_EXTERNAL_PROFILE,
                    "external_screening": {"input_total": input_count,
                        "screening_sha256": manifest["screening_evidence"]["sha256"], "prior_snapshot": screening["prior_snapshot"]},
                    "chinese_projection_sha256": producer.get("chinese_projection_sha256"), "item_count": item_count}, critical_sha256,
                    producer_receipt_id=pid, review_receipt_id=cid, adjudication_receipt_id=aid, dossier_path=by_id[pid]["output_path"])
                originals, _ = _m2_signed_successor_inputs(by_id[pid], document, (ROOT / root).resolve())
                _, _, old_critical, source_inputs, _, checked = _m2_source_old_read_bindings(
                    corpus, critical_sha256, document, receipts or {}, candidate_root=(ROOT / root).resolve(), originals=originals)
                historical_path = source_inputs[2]
                historical_ref = {"path": "build/zh-critical.txt", "sha256": old_critical}
                input_manifest = load_json(_m2_locked_reference(producer["input_manifest"]))
                watched = [*checked, *({"path": entry["path"], "sha256": entry["sha256"]}
                    for entry in input_manifest["accepted_successor"]["predecessor_files"])]
                _m2_locked_reference({"path": historical_path.relative_to(ROOT).as_posix(), "sha256": old_critical})
            if ref != historical_ref:
                raise  # A different hash/path still fails the original reader.
            assert historical_path is not None
            return historical_path
    def verify_evidence() -> None:
        for ref in watched:
            _m2_locked_reference(ref)
    return read_evidence, verify_evidence
