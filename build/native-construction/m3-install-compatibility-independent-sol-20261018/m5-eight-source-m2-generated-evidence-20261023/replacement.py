def _m2_screening_evidence_reader(
    corpus: Corpus | None, critical_sha256: str, manifest: dict[str, Any],
    screening: dict[str, Any], receipts: dict[str, Any] | None,
    *, input_count: int, item_count: int,
) -> tuple[Any, Any]:
    """Resolve the three generated-source evidence classes, not arbitrary files.

    A single invocation owns the real signed source/M1 proof and exact old/new
    JSONL projection checks. Current source and anchor reads are never routed.
    """
    classes = {"build/zh-critical.txt", "build/manifests/paragraphs.jsonl", "build/manifests/source-units.jsonl"}
    historical: dict[str, tuple[dict[str, str], Path]] = {}
    source_inputs: tuple[Path, Path, Path] | None = None
    watched: list[dict[str, str]] = []
    def read_evidence(ref: Any) -> Path:
        nonlocal source_inputs, watched
        logical = ref.get("path") if isinstance(ref, dict) else None
        if isinstance(logical, str) and logical in historical and ref == historical[logical][0]:
            return historical[logical][1]
        try:
            return _m2_locked_reference(ref)
        except PipelineError:
            if (corpus is None or not isinstance(ref, dict) or set(ref) != {"path", "sha256"}
                    or not isinstance(logical, str) or logical not in classes):
                raise
            if source_inputs is None:
                # Never use historical evidence to waive the live new source.
                live = {"path": "build/zh-critical.txt", "sha256": critical_sha256}
                _m2_locked_reference(live)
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
                bindings, _, old_critical, source_inputs, _, checked = _m2_source_old_read_bindings(
                    corpus, critical_sha256, document, receipts or {}, candidate_root=(ROOT / root).resolve(), originals=originals)
                input_manifest = load_json(_m2_locked_reference(producer["input_manifest"]))
                watched = [live, *checked, *({"path": entry["path"], "sha256": entry["sha256"]}
                    for entry in input_manifest["accepted_successor"]["predecessor_files"])]
                historical["build/zh-critical.txt"] = ({"path": "build/zh-critical.txt", "sha256": old_critical}, source_inputs[2])
                for target in classes - {"build/zh-critical.txt"}:
                    path = bindings[ROOT / target]
                    if not isinstance(path, Path):
                        raise PipelineError("M2 generated-source binding is not the verified immutable original")
                    locked = [ref for ref in checked if ref["path"] == path.relative_to(ROOT).as_posix()]
                    if len(locked) != 1:
                        raise PipelineError("M2 generated-source binding lacks its exact projection lock")
                    historical[target] = ({"path": target, "sha256": locked[0]["sha256"]}, path)
            if ref != historical[logical][0]:
                raise  # A different old hash/path still fails the strict reader.
            return historical[logical][1]
    def verify_evidence() -> None:
        for ref in watched:
            _m2_locked_reference(ref)
    return read_evidence, verify_evidence
