# Version 2 is opt-in. Frozen input witnesses are stage evidence, never a queue.
M2_EXTERNAL_PROFILE = "zh-external-screening-v2"
M2_EXTERNAL_INPUT_LOCKS = (
    {"path": "data/nomenclature/history/m2-external-input-items-72ACEAC00A61C131B08EDC2E6A11D80F6FB79BF9706DC5CEB0732B663CC3DB7F.tsv", "sha256": "72ACEAC00A61C131B08EDC2E6A11D80F6FB79BF9706DC5CEB0732B663CC3DB7F"},
    {"path": "build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv", "sha256": "A47C164CD62E64C4E46A5F843E80A66B28F9D628A7A68D76B303B8EA21DB7048"},
    {"path": "build/translation-preparation/tp4-v2/materials-v2.json", "sha256": "63F8DE753FA0C0A5712690B37E68D6F939BDC94499AC5735198A8FC1319C5805"},
    {"path": "docs/research/translation-preparation/tp4-materials-v2.md", "sha256": "2D6E648355D54C5C0E4A5FCBD32E350E6BFD27077868D9CB48089AED1CCF71E6"},
    {"path": "docs/research/translation-preparation/tp4-outcome-v2-20261003.md", "sha256": "1F8D6FADB5EA9486B32C602D08FBD4151C560FEC289FC50726FABE4ACFBDD7D0"},
)
M2_EXTERNAL_TP_COUNT = 427
M2_EXTERNAL_TP_CRITICAL = "852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835"


def _m2_external_route(manifest: dict[str, Any]) -> bool:
    return manifest.get("schema_version") == 2 and manifest.get("acceptance_profile") == M2_EXTERNAL_PROFILE


def _m2_locked_reference(ref: Any) -> Path:
    if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
        raise PipelineError("M2 locked reference keys mismatch")
    if not isinstance(ref["path"], str) or not ref["path"] or Path(ref["path"]).is_absolute():
        raise PipelineError("M2 evidence path must be workspace relative")
    path = (ROOT / ref["path"]).resolve()
    try:
        path.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise PipelineError("M2 evidence escapes the workspace") from exc
    if not isinstance(ref["sha256"], str) or not re.fullmatch(r"[A-F0-9]{64}", ref["sha256"]):
        raise PipelineError("M2 evidence has invalid SHA-256")
    if not path.is_file() or sha256_bytes(path.read_bytes()) != ref["sha256"]:
        raise PipelineError(f"M2 evidence missing or drifted: {ref['path']}")
    return path


def m2_external_input_census(item_owners: dict[str, dict[str, str]]) -> dict[str, dict[str, Any]]:
    """Derive the exact universe from fixed witnesses plus actual formal additions."""
    paths = [_m2_locked_reference(ref) for ref in M2_EXTERNAL_INPUT_LOCKS]
    inputs: dict[str, dict[str, Any]] = {}
    inherited_ids: set[str] = set()
    for label, path in zip(("formal", "repair"), paths[:2], strict=True):
        rows = _read_exact_tsv_rows(path, NOMENCLATURE_TABLE_SCHEMAS["items"], label=f"M2 {label} input", require_rows=True)
        seen: set[str] = set()
        for row in rows:
            item_id = row["item_id"]
            if not re.fullmatch(r"NOM-[0-9]{6}", item_id) or item_id in seen:
                raise PipelineError(f"M2 frozen {label} input has unknown/duplicate identity")
            seen.add(item_id)
            inherited_ids.add(item_id)
            inputs[f"{label}:{item_id}"] = {"item_id": item_id, "record_sha256": canonical_payload_sha256(row), "anchor": row["context_anchor"]}
    tp = load_json(paths[2])
    entries = tp.get("entries")
    if not isinstance(entries, list) or len(entries) != M2_EXTERNAL_TP_COUNT:
        raise PipelineError("M2 TP input census differs from the locked completed preparation")
    for entry in entries:
        key = entry.get("id", "")
        if not re.fullmatch(r"TP-[0-9]{3}", key) or key in inputs or not entry.get("body"):
            raise PipelineError("M2 TP input has unknown/duplicate identity or absent text")
        inputs[key] = {"record_sha256": canonical_payload_sha256(entry), "anchor": entry.get("first_anchor"), "tp": True}
    for item_id, row in item_owners.items():
        if item_id not in inherited_ids:
            inputs[f"added:{item_id}"] = {"item_id": item_id, "record_sha256": nomenclature_item_subject_sha256(item_id, "M2", item_owners=item_owners, tables={"forms": [], "chinese-origins": [], "name-analysis": []}), "anchor": row["context_anchor"]}
    return inputs


def validate_m2_external_screening(manifest: dict[str, Any], critical_sha256: str, *,
                                   item_owners: dict[str, dict[str, str]],
                                   tables: dict[str, list[dict[str, str]]],
                                   context_anchors: dict[str, str]) -> dict[str, Any]:
    """Check dispositions and links, never infer literary need from spelling."""
    errors: list[str] = []
    result: dict[str, Any] = {"valid": False, "complete": False, "input_total": 0,
        "disposed_inputs": 0, "external_required_inputs": 0, "external_satisfied_inputs": 0,
        "required_item_ids": set(), "covered_item_ids": set(), "groups": [],
        "input_census_sha256": None, "screening_sha256": None, "errors": errors}
    try:
        path = _m2_locked_reference(manifest.get("screening_evidence"))
        document = load_json(path)
        if set(document) != {"schema_version", "source_critical_sha256", "input_locks", "tp_source_migration", "dispositions", "notes"} or document["schema_version"] != 2:
            raise PipelineError("M2 screening payload keys/version mismatch")
        if document["source_critical_sha256"] != critical_sha256 or manifest["source_critical_sha256"] != critical_sha256:
            raise PipelineError("M2 screening source critical text has drifted")
        if document["input_locks"] != list(M2_EXTERNAL_INPUT_LOCKS):
            raise PipelineError("M2 screening cannot redefine the locked input universe")
        inputs = m2_external_input_census(item_owners)
        result.update(input_total=len(inputs), input_census_sha256=canonical_payload_sha256(inputs), screening_sha256=manifest["screening_evidence"]["sha256"])
        migration = document["tp_source_migration"]
        if critical_sha256 != M2_EXTERNAL_TP_CRITICAL:
            if not isinstance(migration, dict) or set(migration) != {"from_critical_sha256", "to_critical_sha256", "rationale", "evidence"}:
                raise PipelineError("M2 TP snapshot requires an explicit local migration argument")
            if migration["from_critical_sha256"] != M2_EXTERNAL_TP_CRITICAL or migration["to_critical_sha256"] != critical_sha256 or not migration["rationale"].strip() or not migration["evidence"]:
                raise PipelineError("M2 TP migration identity/evidence differs")
            for ref in migration["evidence"]:
                _m2_locked_reference(ref)
        elif migration is not None:
            raise PipelineError("M2 unchanged TP source must not invent a migration")
        groups = document["dispositions"]
        if not isinstance(groups, list) or not groups:
            raise PipelineError("M2 screening dispositions must be a nonempty array")
        seen: set[str] = set()
        group_ids: set[str] = set()
        origins = {row["claim_id"]: row for row in tables["chinese-origins"]}
        group_keys = {"group_id", "input_ids", "mode", "item_ids", "required_claim_ids", "rationale", "in_book_interpretation", "limits", "evidence", "local_anchors", "destination", "later_translation_guidance"}
        for group in groups:
            if not isinstance(group, dict) or set(group) != group_keys:
                raise PipelineError("M2 disposition keys mismatch (English candidates are not allowed)")
            gid = group["group_id"]
            if not isinstance(gid, str) or not re.fullmatch(r"M2-SCREEN-[A-Z0-9-]+", gid) or gid in group_ids:
                raise PipelineError("M2 disposition group identity is invalid/duplicate")
            group_ids.add(gid)
            for field in ("input_ids", "item_ids", "required_claim_ids", "evidence", "local_anchors"):
                if not isinstance(group[field], list):
                    raise PipelineError(f"{gid}: {field} must be an array")
            ids = group["input_ids"]
            if not ids or any(not isinstance(key, str) or key not in inputs or key in seen for key in ids) or len(ids) != len(set(ids)):
                raise PipelineError(f"{gid}: missing, unknown or duplicate screening input")
            seen.update(ids)
            targets = group["item_ids"]
            if any(not isinstance(key, str) or key not in item_owners for key in targets) or len(targets) != len(set(targets)):
                raise PipelineError(f"{gid}: unknown/duplicate item attachment")
            for field in ("rationale", "in_book_interpretation", "limits"):
                if not isinstance(group[field], str) or not group[field].strip():
                    raise PipelineError(f"{gid}: an argued {field} is required")
            if not isinstance(group["later_translation_guidance"], str):
                raise PipelineError(f"{gid}: later guidance must be a string")
            if not group["evidence"]:
                raise PipelineError(f"{gid}: no-external is not an unsupported rejection; evidence is required")
            for ref in group["evidence"]:
                evidence_path = _m2_locked_reference(ref)
                if evidence_path == path or evidence_path.name == "source-cleaning-log.md" or evidence_path.name in {"english-precedents.tsv", "rendering-candidates.tsv"}:
                    raise PipelineError(f"{gid}: inadmissible/self-referential Chinese evidence")
            anchors: dict[str, str] = {}
            for lock in group["local_anchors"]:
                if not isinstance(lock, dict) or set(lock) != {"anchor", "sha256"}:
                    raise PipelineError(f"{gid}: local anchor keys mismatch")
                anchor = lock["anchor"]
                if anchor in anchors or anchor not in context_anchors or sha256_text(context_anchors[anchor]) != lock["sha256"]:
                    raise PipelineError(f"{gid}: local source anchor is unknown, duplicate or drifted")
                anchors[anchor] = lock["sha256"]
            mode = group["mode"]
            claims = group["required_claim_ids"]
            if len(claims) != len(set(claims)) or any(key not in origins for key in claims):
                raise PipelineError(f"{gid}: required external claim missing/duplicate")
            if mode not in {"reuse", "new-research", "no-additional-external", "historical-exit"}:
                raise PipelineError(f"{gid}: unknown disposition mode")
            if mode == "historical-exit":
                if claims or targets or group["destination"] not in {"retained-history", "out-of-scope-internal"} | set(item_owners):
                    raise PipelineError(f"{gid}: historical exit needs a real destination, not completion")
            elif group["destination"] is not None:
                raise PipelineError(f"{gid}: active disposition cannot carry an exit destination")
            for key in ids:
                original = inputs[key].get("item_id")
                active = original in item_owners and item_owners[original]["research_status"] != "deprecated"
                if active and original not in targets:
                    raise PipelineError(f"{gid}: an active inventory input cannot silently exit/merge")
                if not active and original and mode != "historical-exit" and not targets:
                    raise PipelineError(f"{gid}: historical inventory input has no retained attachment/destination")
                if inputs[key].get("tp") and mode != "historical-exit" and not targets and not group["later_translation_guidance"].strip():
                    raise PipelineError(f"{gid}: unattached TP material needs retained translation guidance")
                if mode != "historical-exit" and inputs[key].get("tp") and inputs[key]["anchor"] not in anchors:
                    raise PipelineError(f"{gid}: TP use needs its current local anchor and migration limits")
            for key in targets:
                if item_owners[key]["context_anchor"] not in anchors:
                    raise PipelineError(f"{gid}: attached item lacks current local anchor evidence")
                if item_owners[key]["source_status"] == "source-question":
                    raise PipelineError(f"{gid}: unresolved meaning/source conflict blocks acceptance")
            if mode in {"reuse", "new-research"}:
                if not claims or not targets:
                    raise PipelineError(f"{gid}: known required external research is incomplete")
                for claim_id in claims:
                    claim = origins[claim_id]
                    if claim["item_id"] not in targets or claim["status"] != "supported" or claim["claim_type"] in {"novel-sense"}:
                        raise PipelineError(f"{gid}: required cultural evidence is absent or not attached")
                result["required_item_ids"].update(origins[c]["item_id"] for c in claims)
                result["external_required_inputs"] += len(ids)
            elif claims:
                raise PipelineError(f"{gid}: no-extra/exit cannot waive a declared required external claim")
            result["covered_item_ids"].update(targets)
        if seen != set(inputs):
            raise PipelineError(f"M2 screening missing inputs: {sorted(set(inputs) - seen)[:12]}")
        active_ids = {key for key,row in item_owners.items() if row["research_status"] != "deprecated"}
        if not active_ids <= result["covered_item_ids"]:
            raise PipelineError("M2 screening omits actual formal additions/active attachments")
        result.update(valid=True, complete=True, disposed_inputs=len(seen), groups=groups)
    except (PipelineError, OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(str(exc))
    return result


def validate_m2_external_project_artifacts(report: dict[str, Any], receipts: dict[str, Any], document: dict[str, Any]) -> list[str]:
    """The existing PROJECT P/C/A chain reviews all screening groups, not each TP."""
    errors: list[str] = []
    try:
        rows = [receipts["by_id"][document[key]] for key in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
        artifacts = [load_json(ROOT / row["output_path"]) for row in rows]
        common = {"schema_version", "stage", "scope_id", "task_id"}
        specifics = [{"subject_sha256", "screening_sha256", "conclusion"}, {"producer_output_sha256", "group_reviews"}, {"review_output_sha256", "group_adjudications"}]
        for art,row,extra in zip(artifacts,rows,specifics,strict=True):
            if set(art) != common | extra or art["schema_version"] != 2 or art["stage"] != "M2" or art["scope_id"] != "PROJECT" or art["task_id"] != row["task_id"]:
                raise PipelineError("M2 v2 PROJECT artifact structure/real task identity differs")
            if _receipt_output_path_is_staging(row["output_path"]):
                raise PipelineError("M2 v2 PROJECT evidence is still in staging")
        producer, review, adjudication = artifacts
        if producer["subject_sha256"] != governed_subject_sha256(document) or producer["screening_sha256"] != report["external_screening"]["screening_sha256"] or not isinstance(producer["conclusion"], str) or not producer["conclusion"].strip():
            raise PipelineError("M2 v2 PROJECT producer does not bind the complete screening")
        if review["producer_output_sha256"] != rows[0]["output_sha256"] or adjudication["review_output_sha256"] != rows[1]["output_sha256"]:
            raise PipelineError("M2 v2 PROJECT artifacts do not examine the locked review chain")
        groups = {g["group_id"]: canonical_payload_sha256(g) for g in report["external_screening"]["groups"]}
        for art, field, disposition in ((review,"group_reviews","pass"),(adjudication,"group_adjudications","accepted")):
            judgments = art[field]
            if not isinstance(judgments, list) or len(judgments) != len(groups):
                raise PipelineError("M2 v2 PROJECT judgment coverage differs")
            seen = set()
            for judgment in judgments:
                if not isinstance(judgment, dict) or set(judgment) != {"group_id", "record_sha256", "disposition", "reasoning"}:
                    raise PipelineError("M2 v2 PROJECT judgment structure differs")
                gid = judgment["group_id"]
                if gid not in groups or gid in seen or judgment["record_sha256"] != groups[gid] or judgment["disposition"] != disposition or not isinstance(judgment["reasoning"], str) or not judgment["reasoning"].strip():
                    raise PipelineError("M2 v2 PROJECT missing, duplicate, changed or unaccepted judgment")
                seen.add(gid)
    except (PipelineError, KeyError, TypeError, OSError, ValueError) as exc:
        errors.append(str(exc))
    return errors


def require_m2_external_acceptance_for_m3(snapshot_path: Path) -> dict[str, Any]:
    """Read the formal current projection; a captured flag alone never authorizes M3."""
    if snapshot_path.resolve() != M2_NOMENCLATURE_SNAPSHOT_PATH.resolve():
        raise PipelineError("M3 v2 requires the formally accepted M2 snapshot path")
    *_, corpus, critical_sha256 = _current_corpus_for_assembly()
    report = validate_nomenclature(corpus, critical_sha256, _chinese_only=True)
    snapshot = validate_m2_nomenclature_snapshot(report, critical_sha256, snapshot_path=snapshot_path)
    gate = load_json(GATE_PATH)
    decisions = validate_editorial_decisions(gate)
    locks = validate_gate_artifact_locks(gate, decisions)
    alignment = validate_chinese_alignment(corpus)
    if not report.get("valid") or not snapshot.get("complete") or not alignment.get("complete_for_translation") or not alignment.get("valid") or not all(decisions.get(key) and locks["verified"].get(key) for key in ("full_text_alignment_completed", "chinese_nomenclature_research_completed")):
        raise PipelineError("M3 v2 requires independently accepted current M1 and M2, with locked formal projection")
    return report


def _preflight_m2_external_receipts(receipt_path: Path, *, project: bool) -> None:
    *_, corpus, critical_sha256 = _current_corpus_for_assembly()
    report = validate_nomenclature(corpus, critical_sha256, receipt_path=receipt_path, _chinese_only=True)
    if not report.get("valid") or not report.get("chinese_research_complete"):
        raise PipelineError("M2 v2 receipt preflight requires complete argued screening and valid required N1 evidence: " + "; ".join(report["errors"][:12]))
    if project:
        receipts = validate_task_receipts(receipt_path)
        doc = m2_nomenclature_snapshot_document(report, critical_sha256)
        chain = resolve_accepted_receipt_scope(receipts, stage="M2", scope_id="PROJECT", subject_sha256=governed_subject_sha256(doc))
        if not chain["valid"]:
            raise PipelineError("M2 v2 PROJECT receipt preflight: " + "; ".join(chain["errors"]))
        adjudication = receipts["by_id"][chain["adjudication_receipt_id"]]
        review = receipts["by_id"][adjudication["review_of_receipt_id"]]
        producer = receipts["by_id"][review["review_of_receipt_id"]]
        doc.update(producer_receipt_id=producer["receipt_id"], review_receipt_id=review["receipt_id"], adjudication_receipt_id=adjudication["receipt_id"], dossier_path=producer["output_path"])
        errors = validate_m2_external_project_artifacts(report, receipts, doc)
        if errors:
            raise PipelineError("M2 v2 PROJECT receipt preflight: " + "; ".join(errors))


def assemble_m2_external_ledgers(corpus: Corpus, critical_sha256: str, *, nomenclature_dir: Path,
                                 manifest_path: Path, research_sources_path: Path,
                                 receipt_path: Path, coverage_path: Path | None = None) -> dict[str, Any]:
    """Assemble only the ready v2 manifest; preserve old N0 and item histories."""
    report = validate_nomenclature(corpus, critical_sha256, nomenclature_dir=nomenclature_dir,
        manifest_path=manifest_path, research_sources_path=research_sources_path,
        receipt_path=receipt_path, coverage_path=coverage_path, _chinese_only=True)
    if not report["valid"] or not report["external_screening"]["complete"] or not report["required_external_research_complete"]:
        raise PipelineError("M2 v2 assembly failed before any write: " + "; ".join(report["errors"][:12]))
    manifest = load_json(manifest_path)
    proposed = {**manifest, "inventory_frozen": True, "chinese_research_complete": True}
    with tempfile.TemporaryDirectory(prefix="m2-v2-assembly-", dir=manifest_path.parent) as name:
        candidate = Path(name) / "manifest.json"
        write_json(candidate, proposed)
        check = validate_nomenclature(corpus, critical_sha256, nomenclature_dir=nomenclature_dir,
            manifest_path=candidate, research_sources_path=research_sources_path,
            receipt_path=receipt_path, coverage_path=coverage_path, _chinese_only=True)
        if not check["valid"] or not check["chinese_research_complete"]:
            raise PipelineError("M2 v2 assembled candidate failed final validation")
        atomic_write_bytes(manifest_path, candidate.read_bytes())
    return check
