def _m3_unaffected_m4_inputs(
    root: Path, registry: Path, originals: dict[Path, bytes],
    corpus: Corpus, critical_sha256: str,
    *, candidate_file: Any | None = None, official_registry_path: Path | None = None,
) -> tuple[frozenset[str], dict[Path, bytes]]:
    """Read the exact new package P/C/A's bounded M4 dependency disposition.

    No attachment means the existing conservative invalidation. A supplied
    attachment is checked, never treated as a skip flag. Literary relevance is
    decided by that real chain, not by a string search or a new use census.
    """
    observed: dict[Path, bytes] = {}

    def locked(ref: Any) -> bytes:
        path = _m2_locked_reference(ref)
        raw = path.read_bytes()
        if sha256_bytes(raw) != ref.get("sha256"):
            raise PipelineError("M4 inheritance reference changed while reading")
        observed[path] = raw
        return raw

    def attachment(ref: dict[str, Any]) -> tuple[str, str]:
        return ref.get("formal_target_path") or ref.get("path"), ref.get("sha256")

    official = list(csv.DictReader(io.StringIO(originals[official_registry_path or TASK_RECEIPTS_PATH].decode("utf-8-sig")), delimiter="\t"))
    proposed = _read_exact_tsv_rows(registry, TASK_RECEIPT_HEADER, label="M4 inheritance registry")
    incoming = proposed[len(official):]
    producers = [row for row in incoming if row["role"] == "producer"]
    documents = [(row, json.loads(locked({"path": row["output_path"], "sha256": row["output_sha256"]})))
                 for row in producers]
    declarations = [
        [ref for ref in doc.get("attachments", []) if isinstance(ref, dict)
         and ref.get("kind") == "unaffected M4 inheritance"]
        for _, doc in documents]
    if not any(declarations):
        return frozenset(), {}
    if not declarations or any(len(refs) != 1 for refs in declarations):
        raise PipelineError("Every changed M3 package must bind the same M4 inheritance evidence")
    refs = {attachment(refs[0]) for refs in declarations}
    if len(refs) != 1:
        raise PipelineError("M4 inheritance evidence differs between changed packages")
    path, digest = refs.pop()
    if not locked({"path": path, "sha256": digest}).strip():
        raise PipelineError("M4 inheritance requires the locked readable disposition")
    evidence = declarations[0][0]
    fields = ("pilot", "style", "changed_item_ids", "changed_use_source_keys", "asset_deltas")
    if any(any(refs[0].get(field) != evidence.get(field) for field in fields) for refs in declarations):
        raise PipelineError("M4 inheritance scope differs between changed packages")

    def unique(values: Any, pattern: str) -> set[str]:
        if (not isinstance(values, list) or not values
                or any(not isinstance(value, str) or not re.fullmatch(pattern, value) for value in values)
                or len(set(values)) != len(values)):
            raise PipelineError("M4 inheritance has malformed or duplicate declared scope")
        return set(values)

    changed = unique(evidence.get("changed_item_ids"), r"NOM-[0-9]{6}")
    use_keys = unique(evidence.get("changed_use_source_keys"), r"[A-F0-9]{64}")
    controls = [(PILOT_APPROVAL_PATH, "pilot", "approved", "PROJECT-M4-PILOT"),
                (STYLE_FREEZE_PATH, "style", "frozen", "PROJECT-M4-STYLE")]
    control_docs = {}
    ids = [row["receipt_id"] for row in incoming]
    for formal, name, status, scope in controls:
        if evidence.get(name) != {"path": formal.relative_to(ROOT).as_posix(), "sha256": sha256_bytes(originals[formal])}:
            raise PipelineError("M4 inheritance control bytes do not identify the exact predecessor")
        doc = json.loads(originals[formal])
        if doc.get("status") != status:
            raise PipelineError("M4 inheritance needs actual approved/frozen controls")
        control_docs[name] = doc
        ids.extend(doc.get(field, "") for field in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"))
    receipts = _pipeline_governance.validate_selected_task_receipts(ids, registry, workspace_root=ROOT)
    if not receipts["valid"]:
        raise PipelineError("M4 inheritance requires valid actual selected receipt outputs")
    for rid in ids:
        row = receipts["by_id"][rid]
        locked({"path": row["output_path"], "sha256": row["output_sha256"]})
    before_by_id = {row["receipt_id"]: row for row in official}
    for formal, name, _, scope in controls:
        doc = control_docs[name]
        chain_ids = [doc[field] for field in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
        if any({field: receipts["by_id"][rid].get(field) for field in TASK_RECEIPT_HEADER} != before_by_id.get(rid)
               for rid in chain_ids):
            raise PipelineError("M4 inheritance cannot mutate the original accepted chain")
        errors = validate_receipt_chain(receipts, producer_receipt_id=chain_ids[0], review_receipt_id=chain_ids[1],
            adjudication_receipt_id=chain_ids[2], stage="M4", scope_id=scope,
            dossier_path=doc["dossier_path"], subject_sha256=governed_subject_sha256(doc))
        if errors:
            raise PipelineError("M4 inheritance chain: " + "; ".join(errors))
    pilot, style = control_docs["pilot"], control_docs["style"]
    if pilot.get("source_critical_sha256") != critical_sha256:
        raise PipelineError("M4 inheritance cannot cross a source change")
    bindings = [(pilot, "nomenclature_manifest_sha256", NOMENCLATURE_MANIFEST_PATH),
                (pilot, "style_guide_sha256", ROOT / "docs/editorial/translation-style-guide.md"),
                (style, "pilot_approval_sha256", PILOT_APPROVAL_PATH),
                (style, "nomenclature_manifest_sha256", NOMENCLATURE_MANIFEST_PATH),
                (style, "termbase_manifest_sha256", TERMBASE_MANIFEST_PATH),
                (style, "style_guide_sha256", ROOT / "docs/editorial/translation-style-guide.md"),
                (style, "taste_profile_sha256", ROOT / "docs/editorial/taste-profile.md")]
    for doc, field, formal in bindings:
        locked({"path": formal.relative_to(ROOT).as_posix(), "sha256": doc.get(field)})
    gate = json.loads(originals[GATE_PATH])
    if any(gate["editorial_decisions"].get(key) is not True for key in ("pilot_translation_approved", "style_guide_frozen")):
        raise PipelineError("M4 inheritance cannot promote inactive governance")

    pairs = [(NOMENCLATURE_MANIFEST_PATH, root / "nomenclature/manifest.json"),
             (N0_INVENTORY_COVERAGE_PATH, root / "nomenclature/n0-inventory-coverage.tsv"),
             (RESEARCH_SOURCES_PATH, root / "research/sources.tsv")]
    pairs.extend((NOMENCLATURE_DIR / f"{name}.tsv", root / f"nomenclature/{name}.tsv") for name in NOMENCLATURE_TABLE_SCHEMAS)
    pairs.extend((TERMBASE_DIR / f"{name}.tsv", root / f"termbase/{name}.tsv") for name in TERMBASE_TABLE_SCHEMAS)
    if candidate_file is not None:
        pairs = [(formal, candidate_file(formal.relative_to(ROOT).as_posix())) for formal, _ in pairs]
    candidates = {candidate: candidate.read_bytes() for _, candidate in pairs}
    observed.update(candidates)
    before_tables, after_tables = {}, {}
    for formal, candidate in pairs:
        before = originals.get(formal)
        if before is None:
            before = formal.read_bytes()
            observed[formal] = before
        if formal.suffix == ".tsv":
            old_rows = list(csv.DictReader(io.StringIO(before.decode("utf-8-sig")), delimiter="\t"))
            new_rows = list(csv.DictReader(io.StringIO(candidates[candidate].decode("utf-8-sig")), delimiter="\t"))
            before_tables[formal.name] = old_rows
            after_tables[formal.name] = new_rows
        elif candidates[candidate] != before:
            raise PipelineError("M4 inheritance cannot change its manifest or source bindings")
    items = {row["item_id"]: row for row in before_tables["items.tsv"]}
    if not changed <= items.keys():
        raise PipelineError("M4 inheritance is limited to existing objects")
    owners = {items[item]["canonical_owner_id"] for item in changed}
    actual_changed = set()
    actual_added_keys, selected_additional_assets, expected_asset_pairs = set(), set(), set()
    old_attachments, new_attachments = set(), set()
    new_chain_by_scope = {}
    for row, doc in documents:
        scope = row["scope_id"]
        accepted = resolve_accepted_receipt_scope(receipts, stage="M3", scope_id=scope, subject_sha256=doc.get("subject_sha256"))
        accepted_a = receipts["by_id"].get(accepted.get("adjudication_receipt_id"), {})
        accepted_c = receipts["by_id"].get(accepted_a.get("review_of_receipt_id"), {})
        if not accepted["valid"] or accepted_c.get("review_of_receipt_id") != row["receipt_id"]:
            raise PipelineError("M4 inheritance requires each actual accepted new M3 chain")
        new_chain_by_scope[scope] = (row, accepted)
        old_a = [r for r in official if r["stage"] == "M3" and r["scope_id"] == scope
                 and r["role"] == "adjudicator" and r["status"] == "accepted"]
        if len(old_a) != 1:
            raise PipelineError("M4 inheritance cannot resolve its exact old package")
        old_c = before_by_id[old_a[0]["review_of_receipt_id"]]
        old_p = before_by_id[old_c["review_of_receipt_id"]]
        old_doc = json.loads(locked({"path": old_p["output_path"], "sha256": old_p["output_sha256"]}))
        old_records = {record["item_id"]: record for record in old_doc["item_records"]}
        new_records = {record["item_id"]: record for record in doc["item_records"]}
        if (len(old_records) != len(old_doc["item_records"]) or len(new_records) != len(doc["item_records"])
                or old_records.keys() != new_records.keys()):
            raise PipelineError("M4 inheritance cannot change package membership")
        actual_changed.update(item for item in old_records if old_records[item] != new_records[item])
        for item in old_records.keys() & changed:
            old_uses, new_uses = old_records[item].get("actual_uses", {}), new_records[item].get("actual_uses", {})
            old_keys = set(old_uses.get("additional_source_key_sha256s", []))
            new_keys = set(new_uses.get("additional_source_key_sha256s", []))
            if (not old_keys <= new_keys or any(old_uses.get(field) != new_uses.get(field)
                    for field in ("source_key_sha256s", "current_use_asset", "explicit_dependency_edges"))):
                raise PipelineError("M4 inheritance cannot remove uses or change primary use scope")
            actual_added_keys.update(new_keys - old_keys)
            selected_additional_assets.add(new_uses.get("additional_current_source_asset"))
            for field in ("additional_current_source_asset", "exact_scope_handoff_asset"):
                old_path, new_path = old_uses.get(field), new_uses.get(field)
                if old_path != new_path:
                    if not isinstance(old_path, str) or not isinstance(new_path, str):
                        raise PipelineError("M4 inheritance requires exact current old/new asset pointers")
                    expected_asset_pairs.add((old_path, new_path))
        old_attachments.update(attachment(ref) for ref in old_doc.get("attachments", []))
        new_attachments.update(attachment(ref) for ref in doc.get("attachments", []))
    if actual_changed != changed or actual_added_keys != use_keys:
        raise PipelineError("M4 inheritance declaration does not cover the complete item-record delta")
    for name, old_rows in before_tables.items():
        new_rows = after_tables[name]
        key = next(iter(old_rows[0])) if old_rows else next(iter(new_rows[0])) if new_rows else None
        old = {row[key]: row for row in old_rows} if key else {}
        new = {row[key]: row for row in new_rows} if key else {}
        if len(old) != len(old_rows) or len(new) != len(new_rows) or not old.keys() <= new.keys():
            raise PipelineError("M4 inheritance has removed or duplicate table rows")
        for identifier in old.keys() | new.keys():
            a, b = old.get(identifier), new.get(identifier)
            if a == b:
                continue
            if name == "rendering-candidates.tsv" and b and b.get("item_id") in changed:
                if a and a.get("item_id") != b["item_id"]:
                    raise PipelineError("M4 inheritance cannot transfer a rendering owner")
                continue
            if a is None or b is None:
                raise PipelineError("M4 inheritance cannot add unrelated table rows")
            if name == "rendering-candidates.tsv":
                if {k: v for k, v in a.items() if k != "review_receipt_id"} == {k: v for k, v in b.items() if k != "review_receipt_id"}:
                    continue  # Actual new C and unchanged scopes are checked by the assembler.
            elif name == "entities.tsv" and identifier in owners:
                if {k: v for k, v in a.items() if k != "en_preferred"} == {k: v for k, v in b.items() if k != "en_preferred"}:
                    continue
            elif name == "dossiers.tsv" and a.get("stage") == "M3" and a.get("research_batch_id") in new_chain_by_scope:
                mutable = {"producer_receipt_id", "review_receipt_id", "adjudication_receipt_id", "dossier_path", "notes"}
                if {k: v for k, v in a.items() if k not in mutable} == {k: v for k, v in b.items() if k not in mutable}:
                    continue
            raise PipelineError("M4 inheritance cannot conceal an undeclared table delta: " + name)

    paragraph_hashes = {paragraph.paragraph_id: paragraph.critical_sha256 for paragraph in corpus.paragraphs}
    pilot_anchors = {anchor for sample in pilot["samples"] for anchor in sample["source_paragraph_ids"]}
    added_keys = set()
    deltas = evidence.get("asset_deltas")
    if not isinstance(deltas, list) or not deltas:
        raise PipelineError("M4 inheritance requires exact old/new use and mirror references")
    seen_deltas, checked_additional_assets, checked_asset_pairs = set(), set(), set()
    for delta in deltas:
        if not isinstance(delta, dict) or set(delta) != {"before", "after"}:
            raise PipelineError("M4 inheritance has a malformed asset delta")
        before, after = delta["before"], delta["after"]
        if not isinstance(before, dict) or not isinstance(after, dict):
            raise PipelineError("M4 inheritance has a malformed asset reference")
        pair = (before.get("path"), before.get("sha256"), after.get("path"), after.get("sha256"))
        if pair in seen_deltas:
            raise PipelineError("M4 inheritance has duplicate asset deltas")
        seen_deltas.add(pair)
        if (before.get("path"), after.get("path")) not in expected_asset_pairs:
            raise PipelineError("M4 inheritance delta is not the item's actual old/new asset")
        checked_asset_pairs.add((before["path"], after["path"]))
        if ((before.get("path"), before.get("sha256")) not in old_attachments
                or (after.get("path"), after.get("sha256")) not in new_attachments):
            raise PipelineError("M4 inheritance asset delta lacks the exact old/new P attachment")
        old_raw, new_raw = locked(before), locked(after)
        old_rows = [json.loads(line) for line in old_raw.splitlines() if line.strip()]
        new_rows = [json.loads(line) for line in new_raw.splitlines() if line.strip()]
        kind = Path(before["path"]).name
        after_name = Path(after["path"]).name
        if after_name != kind and not after_name.endswith("-" + kind):
            raise PipelineError("M4 inheritance asset kind changed")
        if kind == "additional-current-use-projections.jsonl":
            if not new_raw.startswith(old_raw) or after["path"] not in selected_additional_assets:
                raise PipelineError("M4 inheritance must preserve every old additional byte")
            checked_additional_assets.add(after["path"])
            for record in new_rows[len(old_rows):]:
                linked = unique(record.get("linked_item_ids"), r"NOM-[0-9]{6}")
                key = record.get("source_key_sha256")
                projection = record.get("current_projection", {})
                anchor = projection.get("source_anchor")
                if (not linked <= changed or projection.get("item_id") not in linked
                        or key not in use_keys or key in added_keys
                        or anchor in pilot_anchors or anchor not in paragraph_hashes
                        or projection.get("source_critical_sha256") != paragraph_hashes[anchor]):
                    raise PipelineError("M4 inheritance has an out-of-scope or stale additional use")
                added_keys.add(key)
        elif kind == "exact-P-scope-handoffs.jsonl":
            old = {row["item_id"]: row for row in old_rows}
            new = {row["item_id"]: row for row in new_rows}
            if (len(old) != len(old_rows) or len(new) != len(new_rows) or old.keys() != new.keys()
                    or any(old[item] != new[item] for item in old if item not in changed)):
                raise PipelineError("M4 inheritance handoff changes an undeclared object")
        else:
            raise PipelineError("M4 inheritance asset delta is outside the bounded existing interfaces")
    if (added_keys != use_keys or checked_additional_assets != selected_additional_assets
            or checked_asset_pairs != expected_asset_pairs):
        raise PipelineError("M4 inheritance does not cover its exact added source keys")
    return frozenset({"PROJECT-M4-PILOT", "PROJECT-M4-STYLE"}), observed
