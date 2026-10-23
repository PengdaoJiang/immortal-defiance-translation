def _m1_registered_source_inputs(receipts: dict[str, Any]) -> tuple[Path, Path, Path] | None:
    """Locate source inputs through the current real M2 PROJECT and its P chain.

    This is not the M2/M3 semantic guard. Each historical locator must be bound
    by that exact P's signed prestate; actual source/M1 validation still follows.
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
        return None
    manifest = load_json(_m2_locked_reference(ref))
    declaration = manifest.get("accepted_successor")
    if not isinstance(declaration, dict) or not {"source_inputs", "predecessor_files"} & set(declaration):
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
    if "source_inputs" not in declaration:
        endpoint, history, _, _, watched = _m2_source_evidence_endpoint(
            snapshot, receipts, snapshot.get("source_critical_sha256"))
        row = history["by_id"][endpoint["producer_receipt_id"]]
        producer = load_json(_m2_locked_reference({"path": row["output_path"], "sha256": row["output_sha256"]}))
        declaration = load_json(_m2_locked_reference(producer["input_manifest"]))["accepted_successor"]
        for watched_ref in watched:
            _m2_locked_reference(watched_ref)
    return _m1_source_input_references(declaration, snapshot.get("source_critical_sha256"))


def _m2_source_evidence_endpoint(
    document: dict[str, Any], receipts: dict[str, Any], critical_sha256: str,
) -> tuple[dict[str, Any], dict[str, Any], Path, dict[Path, bytes], list[dict[str, str]]]:
    """Locate source evidence only through each real M2 P's signed prestate.

    This locates evidence, not source/M1 acceptance. The existing complete
    source transaction checks must still run at the original cross-source P.
    """
    watched: list[dict[str, str]] = []
    seen: set[str] = set()
    history_registry: bytes | None = None
    header_row = lambda row: {key: row[key] for key in TASK_RECEIPT_HEADER}
    current_m1 = [header_row(row) for row in receipts.get("by_id", {}).values() if row.get("stage") == "M1"]
    while True:
        chain = validate_codex_artifact_receipts(document, receipts, stage="M2", scope_id="PROJECT",
            producer_required=True, review_required=True, acceptance_required=True,
            subject_sha256=governed_subject_sha256(document))
        if (document.get("status") != "captured" or document.get("schema_version") != 2
                or document.get("source_critical_sha256") != critical_sha256
                or not receipts.get("valid") or chain["errors"] or not chain["receipt_chain_accepted"]):
            raise PipelineError("M2 source evidence requires each exact accepted same-source PROJECT")
        row = receipts["by_id"][document["producer_receipt_id"]]
        producer = load_json(_m2_locked_reference({"path": row["output_path"], "sha256": row["output_sha256"]}))
        root = producer.get("candidate_root")
        if (not isinstance(root, str) or Path(root).is_absolute()
                or not (ROOT / root).resolve().is_relative_to(ROOT.resolve())):
            raise PipelineError("M2 source evidence lacks the exact signed relative candidate root")
        candidate_root = (ROOT / root).resolve()
        originals, _ = _m2_signed_successor_inputs(row, document, candidate_root)
        manifest = load_json(_m2_locked_reference(producer["input_manifest"]))
        declaration = manifest["accepted_successor"]
        watched.extend({"path": receipts["by_id"][document[key]]["output_path"],
            "sha256": receipts["by_id"][document[key]]["output_sha256"]}
            for key in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"))
        watched.extend([producer["input_manifest"], producer["candidate_output_locks"],
            *({"path": ref["path"], "sha256": ref["sha256"]} for ref in declaration["predecessor_files"]),
            *({"path": ref["path"], "sha256": ref["sha256"]} for ref in manifest["candidate_files"])])
        old_raw = originals[M2_NOMENCLATURE_SNAPSHOT_PATH]
        old_hash = sha256_bytes(old_raw)
        old = json.loads(old_raw)
        prior = document.get("prior_snapshot")
        prior_path = _m2_locked_reference(prior)
        expected = M2_NOMENCLATURE_SNAPSHOT_PATH.parent / "history" / (
            f"{M2_NOMENCLATURE_SNAPSHOT_PATH.stem}-{old_hash}.json")
        if (prior_path != expected.resolve() or prior_path.read_bytes() != old_raw
                or old.get("status") != "captured" or old.get("schema_version") != 2):
            raise PipelineError("M2 source evidence predecessor is not its exact signed captured history")
        watched.append(prior)
        source_inputs = _m1_source_input_references(declaration, critical_sha256)
        if source_inputs is not None:
            if load_json(source_inputs[0]).get("before_critical_sha256") != old.get("source_critical_sha256"):
                raise PipelineError("M2 source evidence endpoint does not bind its own exact old source")
            watched.extend(declaration["source_inputs"])
            if history_registry is not None:
                # Only the original source endpoint needs the four M1 chains;
                # no whole-M1 output reread at every same-source history hop.
                rows = [header_row(value) for value in receipts["by_id"].values()]
                selected_ids = _accepted_control_chain_ids(rows, document, "M2", "PROJECT")
                for package in load_json(source_inputs[0])["m1_packages"]:
                    aids = [value["receipt_id"] for value in rows if value["stage"] == "M1"
                        and value["scope_id"] == package["batch_id"] and value["role"] == "adjudicator" and value["status"] == "accepted"]
                    if len(aids) != 1:
                        raise PipelineError("M2 source evidence endpoint lacks the exact current M1 chain")
                    cid = receipts["by_id"][aids[0]]["review_of_receipt_id"]
                    pid = receipts["by_id"][cid]["review_of_receipt_id"]
                    control = dict(zip(("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"), (pid, cid, aids[0]), strict=True))
                    selected_ids.update(_accepted_control_chain_ids(rows, control, "M1", package["batch_id"]))
                def endpoint_reader(logical: str) -> bytes:
                    return history_registry if logical == TASK_RECEIPTS_PATH.relative_to(ROOT).as_posix() else (ROOT / logical).read_bytes()
                receipts = _pipeline_governance.validate_selected_task_receipts(selected_ids, workspace_root=ROOT, byte_reader=endpoint_reader)
                if not receipts.get("valid"):
                    raise PipelineError("M2 source evidence endpoint lacks the actual source/M1 outputs")
                watched.extend({"path": receipts["by_id"][rid]["output_path"], "sha256": receipts["by_id"][rid]["output_sha256"]} for rid in selected_ids)
            return document, receipts, candidate_root, originals, watched
        if old.get("source_critical_sha256") != critical_sha256:
            raise PipelineError("M2 source evidence cannot cross source without that P's signed source inputs")
        if old_hash in seen:
            raise PipelineError("cyclic M2 source evidence predecessor inheritance")
        seen.add(old_hash)
        old_rows = list(csv.DictReader(io.StringIO(originals[TASK_RECEIPTS_PATH].decode("utf-8-sig")), delimiter="\t"))
        if [row for row in old_rows if row.get("stage") == "M1"] != current_m1:
            raise PipelineError("M2 same-source evidence inheritance cannot change the actual M1 chains")
        # Read historical statuses only from this P's exact immutable registry.
        # They are never installed or merged into the live receipt report.
        selected_ids = _accepted_control_chain_ids(old_rows, old, "M2", "PROJECT")
        closed = _m2_successor_closure_ids(old_rows, originals)
        for before in old_rows:
            if before["receipt_id"] in closed:
                after = receipts["by_id"].get(before["receipt_id"], {})
                if (after.get("status") not in {"stale", "superseded"}
                        or any(before[key] != after.get(key) for key in TASK_RECEIPT_HEADER if key not in {"status", "notes"})):
                    raise PipelineError("M2 source evidence lacks the exact closed predecessor chains")
        registry_raw = originals[TASK_RECEIPTS_PATH]
        def historical_reader(logical: str) -> bytes:
            return registry_raw if logical == TASK_RECEIPTS_PATH.relative_to(ROOT).as_posix() else (ROOT / logical).read_bytes()
        receipts = _pipeline_governance.validate_selected_task_receipts(selected_ids,
            workspace_root=ROOT, byte_reader=historical_reader)
        if not receipts.get("valid"):
            raise PipelineError("M2 source evidence predecessor lacks its actual hash-locked outputs")
        history_registry = registry_raw
        document = old


def _m2_screening_evidence_reader(
    corpus: Corpus | None, critical_sha256: str, manifest: dict[str, Any],
    screening: dict[str, Any], receipts: dict[str, Any] | None,
    *, input_count: int, item_count: int,
) -> tuple[Any, Any]:
    """Resolve only the three generated-source classes through signed history."""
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
                document = m2_nomenclature_snapshot_document({"acceptance_profile": M2_EXTERNAL_PROFILE,
                    "external_screening": {"input_total": input_count,
                        "screening_sha256": manifest["screening_evidence"]["sha256"], "prior_snapshot": screening["prior_snapshot"]},
                    "chinese_projection_sha256": producer.get("chinese_projection_sha256"), "item_count": item_count}, critical_sha256,
                    producer_receipt_id=pid, review_receipt_id=cid, adjudication_receipt_id=aid, dossier_path=by_id[pid]["output_path"])
                endpoint, history, candidate_root, originals, ancestry = _m2_source_evidence_endpoint(document, receipts or {}, critical_sha256)
                bindings, _, old_critical, source_inputs, _, checked = _m2_source_old_read_bindings(
                    corpus, critical_sha256, endpoint, history, candidate_root=candidate_root, originals=originals)
                watched = [live, *ancestry, *checked]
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
                raise
            return historical[logical][1]
    def verify_evidence() -> None:
        for ref in watched:
            _m2_locked_reference(ref)
    return read_evidence, verify_evidence
