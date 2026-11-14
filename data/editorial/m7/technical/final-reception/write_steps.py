"""Explicit-root M7 write steps, candidate tooling pending independent review.

Nothing executes on import.  The dispatcher supplies exact existing literary
objects and real receipt rows.  This tool allocates no receipt/role IDs, authors
no translation or literary approval, and writes no Git refs.  Its only production
entry is an explicitly pinned request plus --execute by the sole formal root.
"""
from __future__ import annotations

import argparse
import copy
import csv
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from types import SimpleNamespace

import check_current as a

p = a.p
REGISTRY = "data/governance/task-receipts.tsv"
SELECTION = "data/editorial/m7/reader-notes.json"
CHECKSUMS = "data/editorial/local-master-checksums.json"
QA = "data/editorial/final-qa.json"
MASTER = "data/editorial/book-master-approval.json"
GATE = "data/editorial/delivery-gate.json"
ADAPTER = "data/editorial/m7/technical/final-reception/check_current.py"
WRITER = "data/editorial/m7/technical/final-reception/write_steps.py"
ENTRY = "docs/workflow/continuation-20260919.md"
OPERATIONS = {"install-successor", "render-master", "install-qa", "install-master"}


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def now():
    return datetime.now(timezone.utc).isoformat()


def expected_hash(value):
    return value is None or (isinstance(value, str) and re.fullmatch(r"[A-F0-9]{64}", value))


def file_state(guard, name):
    path = guard._path(name)
    if not path.exists():
        return None
    a.need(path.is_file(), "output is not an ordinary file: " + name)
    return p.sha256_bytes(path.read_bytes())


def entry_authorized_writer(raw):
    """Read the existing current entry, not a new authority file/registry."""
    text = raw.decode("utf-8")
    matches = list(re.finditer(r"(?m)^## 当前执行入口\s*$", text))
    a.need(len(matches) == 1, "one actual current execution entry required")
    tail = text[matches[0].end():]
    next_section = re.search(r"(?m)^## ", tail)
    current = tail[:next_section.start()] if next_section else tail
    writers = re.findall(r"用户授权[^\r\n`]*主任务 `([^`]+)`[^\r\n]*接管 M7", current)
    a.need(len(writers) == 1 and p.is_canonical_codex_task_id(writers[0]), "unsupported or ambiguous current formal M7 writer authorization")
    return writers[0]


def bind_formal_authority(guard, request, caller_task_id):
    """Pin one formal write to actual HEAD and its existing effective entry.

    The explicit root-call boundary supplies the real caller identity; the repo
    proves it is the designated writer, not merely any canonical self-filled ID.
    This is not cryptographic proof of the orchestration identity.
    """
    expected = request.get("expected_head")
    ref = request.get("execution_entry")
    a.need(isinstance(expected, str) and re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", expected), "one actual formal-write HEAD required")
    a.need(isinstance(ref, dict) and ref.get("path") == ENTRY, "formal authority must use the existing execution entry")
    original = subprocess.check_output(["git", "show", expected + ":" + ENTRY], cwd=a.ROOT)
    a.need(p.sha256_bytes(original) == ref.get("sha256"), "selected execution entry differs from the exact expected HEAD")
    current = guard.add_ref(ref)
    a.need(current == original, "working execution entry differs from the pinned formal authorization")
    owner = entry_authorized_writer(original)
    a.need(caller_task_id == request.get("writer_task_id") == owner, "caller/request is not the actual currently authorized formal writer")
    def boundary():
        a.require_head(expected)
        guard.add(ENTRY, ref["sha256"])
    return boundary


def apply_transaction(guard, *, before, initial, dynamic_paths=(), derive=None,
                      verify, result_path, context, boundary_check=None):
    """One ordinary output_transaction, with an explicit old -> expected-new guard.

    Immutable inputs keep their original signatures.  Only the declared output
    paths leave that immutable set, and are immediately rebound to *known exact
    payload hashes*, never blindly accepted after a write.  The old guard stays
    intact for rollback verification.  No receipt read context spans writes.
    """
    output_names = set(before)
    a.need(output_names == set(initial) | set(dynamic_paths) | {result_path}, "exact transaction output set required")
    a.need(not (set(initial) & set(dynamic_paths)) and result_path not in initial
           and result_path not in dynamic_paths, "overlapping transaction outputs")
    a.need(len({name.casefold() for name in output_names}) == len(output_names), "case-aliased output paths")
    a.need(all(expected_hash(value) for value in before.values()), "before values must be exact uppercase SHA256 or null")
    for name in output_names:
        guard._path(name)
        a.need(file_state(guard, name) == before[name], "output compare-and-swap precondition differs: " + name)
    guard.verify()
    if boundary_check is not None:
        boundary_check()
    def preserved_guard():
        result = a.bounded.ReadGuard(guard.p)
        result.unit_names = guard.unit_names
        result.files = {name: value for name, value in guard.files.items() if name not in output_names}
        result.git_views = list(guard.git_views)
        result.git_bindings = list(guard.git_bindings)
        result.head = guard.head
        return result
    post = preserved_guard()
    payloads = dict(initial)
    result = None
    verified = False

    def write_known(name, raw):
        a.need(type(raw) is bytes and raw, "transaction payload must be nonempty exact bytes: " + name)
        path = post._path(name)
        p.atomic_write_bytes(path, raw)
        post.add(name, p.sha256_bytes(raw))
        a.need(path.read_bytes() == raw, "written output differs from exact payload: " + name)

    try:
        with a.bounded.output_transaction(guard, tuple(guard._path(name) for name in sorted(output_names))):
            # Close the backup-preparation race before changing any bytes.
            guard.verify()
            if boundary_check is not None:
                boundary_check()
            for name in output_names:
                a.need(file_state(guard, name) == before[name], "output changed during backup preparation: " + name)
            for name, raw in initial.items():
                write_known(name, raw)
            if derive is not None:
                derived = derive(post)
                a.need(type(derived) is dict and set(derived) == set(dynamic_paths), "canonical renderer returned a different exact artifact set")
                payloads.update(derived)
                for name, raw in derived.items():
                    write_known(name, raw)
            else:
                a.need(not dynamic_paths, "dynamic outputs require an explicit deterministic producer")
            facts = verify(post)
            post.verify()
            if boundary_check is not None:
                boundary_check()
            # Compact result, not a mirror of 2,079 targets or the literary chain.
            read_set = [{"path": name, "sha256": lock[0]} for name, lock in sorted(post.files.items()) if name not in output_names]
            result = {**context, "generated_at": now(), "facts": facts,
                      "before": before,
                      "outputs": [{"path": name, "bytes": len(raw), "sha256": p.sha256_bytes(raw)} for name, raw in sorted(payloads.items())],
                      "immutable_read_set_files": len(read_set),
                      "immutable_read_set_sha256": p.canonical_payload_sha256(read_set),
                      "literary_content_or_receipt_authored": False}
            write_known(result_path, encode(result))
            post.verify()
            if boundary_check is not None:
                boundary_check()
            verified = True
        if boundary_check is not None:
            boundary_check()
    except BaseException as exc:
        current = {name: file_state(guard, name) for name in output_names}
        if current == before:
            # Includes existing outputs restored and newly created outputs removed.
            # os.replace legitimately changes restored output inode/signature;
            # authenticate its *known old bytes*, not the obsolete old inode.
            rollback = preserved_guard()
            for name, digest in before.items():
                if digest is not None:
                    rollback.add(name, digest)
            rollback.verify()
            raise
        expected = {name: p.sha256_bytes(raw) for name, raw in payloads.items()}
        if result is not None:
            expected[result_path] = p.sha256_bytes(encode(result))
        if verified and current == expected:
            # The inherited helper deliberately leaves committed outputs in place
            # if only disposable backup cleanup fails.  Never claim rollback.
            label = "COMMITTED_BUT_BACKUP_CLEANUP_FAILED" if "backup cleanup failed" in str(exc) else "COMMITTED_BUT_POSTCHECK_FAILED"
            raise p.PipelineError(label + "; exact outputs remain installed: " + str(exc)) from exc
        raise p.PipelineError("TRANSACTION_RECOVERY_REQUIRED; preserve inherited rollback backups: " + str(exc)) from exc
    return {"result": {"path": result_path, "sha256": p.sha256_bytes(encode(result)), "bytes": len(encode(result))},
            "operation": context["operation"], "facts": result["facts"], "installed_exact_outputs": result["outputs"]}


def selected_chain(guard, raw_registry, binding, *, stage, scope, subject):
    ids = [binding.get(field) for field in a.RECEIPT_FIELDS]
    a.need(all(isinstance(rid, str) and re.fullmatch(r"RCP-\d{8}-\d{4}", rid) for rid in ids), "three actual receipt IDs required")
    def read(name):
        return raw_registry if name == REGISTRY else guard.add(name)
    report = p._pipeline_governance.validate_selected_task_receipts(ids, workspace_root=a.ROOT,
                       byte_reader=read, include_review_ancestors=True)
    a.need(report["valid"], "actual selected receipt outputs invalid: " + "; ".join(report["errors"]))
    checked = p.validate_codex_artifact_receipts(binding, report, stage=stage, scope_id=scope,
                      producer_required=True, review_required=True, acceptance_required=True, subject_sha256=subject)
    a.need(checked["valid"] and checked["receipt_chain_accepted"], "actual independent receipt chain invalid: " + "; ".join(checked["errors"]))
    return report, checked


def receipt_payload(guard, candidate_ref, binding, *, stage, scope, subject):
    candidate = guard._path(candidate_ref["path"])
    guard.add_ref(candidate_ref)
    guard.add(REGISTRY)
    text, rows, old_sha = p._prepare_task_receipt_merge(candidate, registry_path=p.TASK_RECEIPTS_PATH)
    a.need(p.sha256_bytes(guard.add(REGISTRY)) == old_sha, "official registry drift during append preparation")
    a.need(len(rows) == 3 and {row["receipt_id"] for row in rows} == {binding.get(field) for field in a.RECEIPT_FIELDS},
           "candidate must contain exactly the three actual receipts for this operation")
    raw = text.encode("utf-8")
    report, checked = selected_chain(guard, raw, binding, stage=stage, scope=scope, subject=subject)
    # Also bind the real P input manifest when the scope has a known direct one.
    guard.verify()
    return raw, report, checked


def bind_literary_locks(guard, refs, report, binding, subject, *, scope="PROJECT"):
    """Read the exact already-observed M7 P/C/A freeze representation."""
    a.bind_en_role_locks(guard, refs, report, binding, subject, scope)
    return refs


def en_receipt_groups(guard, selections):
    """Combine supplied real triples mechanically; never allocate/sign a row."""
    rows = []
    scopes = []
    for group in selections:
        a.need(set(group) == {"delta", "receipts", "receipt_candidate", "role_locks"}, "explicit exact accepted en group required")
        guard.add_ref(group["receipt_candidate"])
        incoming = p._read_exact_tsv_rows(guard._path(group["receipt_candidate"]["path"]), p.TASK_RECEIPT_HEADER,
                                        label="actual en group receipts", require_rows=True)
        a.need(len(incoming) == 3 and {r["receipt_id"] for r in incoming} == {group["receipts"].get(f) for f in a.RECEIPT_FIELDS}, "each en group supplies its own exact actual triple")
        producers = [row for row in incoming if row["role"] == "producer"]
        a.need(len(producers) == 1 and producers[0]["stage"] == "M7", "actual scoped M7 producer required")
        scopes.append(producers[0]["scope_id"])
        rows.extend(incoming)
    guard.add(REGISTRY)
    with tempfile.TemporaryDirectory(prefix="m7-actual-receipt-union-") as folder:
        candidate = Path(folder).resolve(strict=True) / "actual-union.tsv"
        candidate.write_bytes(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, rows).encode("utf-8"))
        text, _, old_sha = p._prepare_task_receipt_merge(candidate, registry_path=p.TASK_RECEIPTS_PATH)
    a.need(p.sha256_bytes(guard.add(REGISTRY)) == old_sha, "registry drift during actual group merge")
    raw = text.encode("utf-8")
    for group, scope in zip(selections, scopes):
        delta_raw = guard.add_ref(group["delta"])
        subject = p.sha256_bytes(delta_raw)
        report, _ = selected_chain(guard, raw, group["receipts"], stage="M7", scope=scope, subject=subject)
        a.need(report["by_id"][group["receipts"]["producer_receipt_id"]]["task_id"] == a.document(delta_raw)["author"], "actual en P does not own its exact delta")
        bind_literary_locks(guard, group["role_locks"], report, group["receipts"], subject, scope=scope)
    guard.verify()
    return raw


def post_prepared(prepared, guard):
    result = copy.copy(prepared)
    result.guard = guard
    result.expected_head = None  # Exact scoped guards, not unrelated HEAD history.
    result.snapshot = p.translation_snapshot_sha256()
    result.current_tree = p._target_tree_digest(p._target_tree_entries(result.corpus))
    result.translation = copy.deepcopy(prepared.translation)
    result.checks = dict(prepared.checks)
    return result


def exact_en_payloads(guard, delta, afters):
    """Change one asserted JSON string token, preserving every other base byte.

    The exact whole after-document equality is checked against the existing
    content-operation reader.  No permanent or temporary full-unit mirror is
    created. An unsupported string encoding or non-unique token refuses.
    """
    payloads = {}
    for change in delta["changes"]:
        name = change["path"]
        base_raw = guard.add(name, change["base_file_sha256"])
        before_token = json.dumps(change["before"], ensure_ascii=False).encode("utf-8")
        after_token = json.dumps(change["after"], ensure_ascii=False).encode("utf-8")
        a.need(base_raw.count(before_token) == 1, "the exact JSON en token is absent or non-unique: " + name)
        new_raw = base_raw.replace(before_token, after_token, 1)
        a.need(a.document(new_raw) == afters[name], "byte-preserving en replacement differs from exact accepted whole document")
        payloads[name] = new_raw
    a.need(set(payloads) == set(afters), "exact en payload membership differs")
    return payloads


def current_facts(prepared):
    return {"source_critical_sha256": a.CRITICAL,
            "translation_snapshot_sha256": prepared.snapshot,
            "current_target_tree_sha256": prepared.current_tree,
            "historical_M6_target_tree_sha256": prepared.frozen["translation_snapshot_sha256"],
            "current_checks": prepared.checks,
            "source_units": len(prepared.corpus.units), "source_paragraphs": len(prepared.corpus.paragraphs),
            "metadata_items": len(p.build_metadata_source(prepared.corpus)["items"])}


def scoped_installed_qa(prepared, paths):
    ids = {Path(name).stem for name in paths}
    corpus = p.Corpus(volumes=prepared.corpus.volumes,
        units=[u for u in prepared.corpus.units if u.source_unit_id in ids],
        paragraphs=[row for row in prepared.corpus.paragraphs if row.source_unit_id in ids],
        paratext_paragraphs=prepared.corpus.paratext_paragraphs, coverage=prepared.corpus.coverage)
    with tempfile.TemporaryDirectory(prefix="m7-installed-scoped-qa-") as folder:
        root = Path(folder).resolve(strict=True)
        units = root / "units"
        units.mkdir()
        for name in paths:
            (units / Path(name).name).write_bytes(prepared.guard.add(name))
        reader = csv.DictReader(io.StringIO(prepared.guard.add("data/alignment/status.tsv").decode("utf-8"), newline=""), delimiter="\t")
        selected = [row for row in reader if row["source_unit_id"] in ids]
        with (root / "status.tsv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, reader.fieldnames, delimiter="\t")
            writer.writeheader()
            writer.writerows(selected)
        qa = p.validate_translation_units(corpus, translation_dir=units, status_path=root / "status.tsv",
                     pilot_entry_authorized=True, formal_entry_authorized=True, validation_only=True)
    a.need(qa["valid"], "actual installed scoped QA failed: " + "; ".join(qa["errors"]))
    return {"valid": qa["valid"], "units": len(corpus.units), "paragraphs": len(corpus.paragraphs), "errors": qa["errors"]}


def master_members(guard):
    root = guard._path("build/master")
    if not root.exists():
        return set()
    result = set()
    for path in root.rglob("*"):
        name = path.relative_to(guard.root).as_posix()
        guard._path(name)
        if path.is_file():
            result.add(name)
    return result


def bind_existing_master(prepared):
    doc = a.document(prepared.guard.add(CHECKSUMS))
    a.need(doc.get("status") == "frozen", "actual frozen checksums required")
    for ref in doc.get("files", []):
        prepared.guard.add_ref(ref)
    expected = {ref["path"] for ref in doc["files"]}
    a.need(expected == master_members(prepared.guard), "master recursive membership differs from frozen inventory")
    return expected


def canonical_readback(prepared, expected_members):
    a.need(master_members(prepared.guard) == set(expected_members), "canonical master membership drift")
    rebuilt = p.build_expected_master_artifacts(prepared.corpus, critical_sha256=a.CRITICAL,
                                                translation_snapshot=prepared.snapshot)
    a.need(set(rebuilt) == set(expected_members), "rebuilt canonical artifact membership differs")
    for name, raw in rebuilt.items():
        a.need(prepared.guard.add(name) == raw, "actual master differs from fresh canonical rebuild: " + name)
    report = p.validate_local_master_artifacts(corpus=prepared.corpus,
        entry_authorized=prepared.upstream["state"] == "accepted", critical_sha256=a.CRITICAL,
        translation_snapshot=prepared.snapshot, translation_issues=prepared.issues)
    a.need(report["valid"], "existing canonical/QA validator failed: " + "; ".join(report["errors"]))
    prepared.guard.verify()
    return report


def require_stage_controls(prepared, *, qa_status, master_status):
    qa = a.document(prepared.guard.add(QA))
    master = a.document(prepared.guard.add(MASTER))
    gate = a.document(prepared.guard.add(GATE))
    a.need(qa.get("status") == qa_status and master.get("status") == master_status
           and gate["editorial_decisions"]["local_master_accepted"] is False,
           "operation prestate is not the exact unaccepted stage boundary")
    return qa, master, gate


def execute_request(request_ref, writer_task_id, *, prepared=None):
    """Root's only production entry. Request/roles/objects are externally selected."""
    initial_guard = a.bounded.ReadGuard(p)
    initial_guard.record_units()
    raw_request = initial_guard.add_ref(request_ref)
    request = a.document(raw_request)
    required = {"operation", "writer_task_id", "expected_head", "execution_entry", "code", "before", "result_path", "inputs", "current_successors"}
    a.need(set(request) == required and request["operation"] in OPERATIONS, "unsupported exact writer request shape")
    a.need(isinstance(request["current_successors"], list), "explicit installed en group list required")
    a.need(p.is_canonical_codex_task_id(writer_task_id) and request["writer_task_id"] == writer_task_id,
           "explicit actual sole-writer task identity required")
    boundary = bind_formal_authority(initial_guard, request, writer_task_id)
    boundary()
    code = request["code"]
    a.need(type(code) is list and len(code) == 3 and {ref.get("path") for ref in code} == {"scripts/novel_pipeline.py", ADAPTER, WRITER}, "pin the exact pipeline and both running adapters")
    for ref in code:
        initial_guard.add_ref(ref)
    pipeline_sha = next(ref["sha256"] for ref in code if ref["path"] == "scripts/novel_pipeline.py")
    # No stale/unrelated HEAD assumptions: all actually relevant bytes remain
    # guarded and the unchanged fixed historical basis remains explicitly pinned.
    if prepared is None:
        prepared = a.prepare_current(None, pipeline_sha, successor=request["current_successors"] or None)
    else:
        # A caller may refresh only the narrow request/HEAD after unrelated work
        # without repeating the same unchanged full current preparation.
        prepared.guard.verify()
        a.need(prepared.guard.files.get("scripts/novel_pipeline.py", (None,))[0] == pipeline_sha
               and getattr(prepared, "selected_successor", None) == (request["current_successors"] or None)
               and prepared.snapshot == p.translation_snapshot_sha256()
               and prepared.current_tree == p._target_tree_digest(p._target_tree_entries(prepared.corpus)), "cached preparation does not describe the exact current inputs")
    guard = prepared.guard
    for name, lock in initial_guard.files.items():
        guard.add(name, lock[0])
    operation = request["operation"]
    args = request["inputs"]
    result_path = request["result_path"]
    a.need(isinstance(result_path, str) and result_path.startswith("data/editorial/m7/") and result_path.endswith(".json"), "result belongs in the current M7 subject domain")
    context = {"operation": operation, "writer_task_id": writer_task_id, "request": request_ref,
               "expected_head": request["expected_head"], "execution_entry": request["execution_entry"],
               "code": code, "scope": "actual deterministic operation; no new literary role/approval inferred"}
    before = request["before"]
    a.need(isinstance(before, dict), "exact before-output hashes required")
    a.need(before.get(result_path, "not-declared") is None and not guard._path(result_path).exists(), "run result must be a new explicitly declared file, never overwrite a literary original")

    if operation == "install-successor":
        a.need(set(args) == {"groups"} and isinstance(args["groups"], list) and args["groups"], "nonempty explicitly adjudicated new en groups required")
        require_stage_controls(prepared, qa_status="not-started", master_status="not-started")
        a.need(a.document(guard.add(CHECKSUMS)).get("status") == "not-started" and not master_members(guard),
               "install literary successors before freezing any canonical master")
        a.need(all(prepared.checks.values()), "successor install requires complete actual current approval")
        all_groups = [*request["current_successors"], *args["groups"]]
        composition = a.compose_en_deltas(guard, prepared.corpus, prepared.frozen, [row["delta"] for row in all_groups])
        payloads = {name: raw for name, raw in composition.raw_afters.items() if guard.add(name) != raw}
        expected_paths = {change["path"] for group in composition.groups[len(request["current_successors"]):] for change in group["delta"]["changes"]}
        a.need(set(payloads) == expected_paths, "new exact en group file set differs from its declared effects")
        registry = en_receipt_groups(guard, args["groups"])
        payloads[REGISTRY] = registry
        a.need(set(before) == set(payloads) | {result_path}, "successor output set is exact selected targets, registry and result only")
        def verify(post):
            current = post_prepared(prepared, post)
            structural = scoped_installed_qa(current, expected_paths)
            effective = a.verify_approved_en_successors(current, all_groups)
            return {**current_facts(current), "installed_scoped_qa": structural,
                    "current_local_chains_accepted": all(row["receipt_validation"]["receipt_chain_accepted"] for row in effective["current_local_m7_chains"]),
                    "current_local_chain_count": len(effective["current_local_m7_chains"]),
                    "complete_historical_package_responsibility": effective["historical_m6_work_packages"]["m6_complete"],
                    "new_M6_approval": False, "M7_master_accepted": False}
        return apply_transaction(guard, before=before, initial=payloads, verify=verify,
                                 result_path=result_path, context=context, boundary_check=boundary)

    a.need(all(prepared.checks.values()), "actual current target quality/approval incomplete")

    if operation == "render-master":
        a.need(set(args) == {"selection", "selection_evidence", "artifact_paths"}, "exact renderer inputs required")
        require_stage_controls(prepared, qa_status="not-started", master_status="not-started")
        selection_raw = guard.add_ref(args["selection"])
        selection = a.document(selection_raw)
        a.need(selection.get("coverage") == "whole-book", "actual whole-book selection required; no partial promotion")
        a.need(type(args["selection_evidence"]) is list and args["selection_evidence"], "actual retained selected literary originals are required, not empty evidence")
        for ref in args["selection_evidence"]:
            guard.add_ref(ref)
        a.watch_selection_origins(guard, selection)
        artifact_paths = args["artifact_paths"]
        a.need(type(artifact_paths) is list and len(set(artifact_paths)) == len(artifact_paths)
               and p.LOCAL_MASTER_REQUIRED_PATHS <= set(artifact_paths)
               and all(name.startswith("build/master/") for name in artifact_paths), "explicit exact canonical artifact paths required")
        # The inherited transaction stores its rollback files beside outputs.
        # Canonical validation correctly refuses such extra files, so this first
        # freeze path requires absent canonical files rather than hiding backups
        # from the validator. Independent later rebuilds are read-only.
        a.need(not master_members(guard) and all(before.get(name) is None for name in artifact_paths),
               "first master freeze requires an empty master directory; existing files are never deleted or silently regenerated")
        a.need(set(before) == {SELECTION, CHECKSUMS, result_path, *artifact_paths}, "renderer output set differs from explicit scope")
        def derive(post):
            current = post_prepared(prepared, post)
            p._master_reader_notes(preview=False)
            artifacts = p.build_expected_master_artifacts(current.corpus, critical_sha256=a.CRITICAL,
                                                           translation_snapshot=current.snapshot)
            a.need(set(artifacts) == set(artifact_paths), "current renderer artifact set differs from explicit selection")
            files = [{"path": name, "sha256": p.sha256_bytes(raw)} for name, raw in sorted(artifacts.items())]
            checksum = {"schema_version": 1, "status": "frozen", "source_critical_sha256": a.CRITICAL,
                       "translation_snapshot_sha256": current.snapshot, "files": files,
                       "tree_sha256": p.canonical_payload_sha256(files), "generated_at": now(),
                       "notes": "Actual canonical output and checksum inventory; final QA and MASTER literary reception remain separate."}
            return {**artifacts, CHECKSUMS: encode(checksum)}
        def verify(post):
            current = post_prepared(prepared, post)
            report = canonical_readback(current, artifact_paths)
            a.need(report["qa_status"] == "not-started" and not report["complete"], "rendering cannot create final QA acceptance")
            return {**current_facts(current), "selection_sha256": p.sha256_bytes(selection_raw),
                    "canonical_rebuild_equal": True, "canonical_validation": report,
                    "final_QA_approved": False, "M7_master_accepted": False,
                    "selection_literary_disposition": "not decided by this operation; exact supplied originals remain the literary evidence"}
        return apply_transaction(guard, before=before, initial={SELECTION: selection_raw},
             dynamic_paths=[*artifact_paths, CHECKSUMS], derive=derive, verify=verify,
             result_path=result_path, context=context, boundary_check=boundary)

    p._master_reader_notes(preview=False)
    expected_members = bind_existing_master(prepared)

    if operation == "install-qa":
        a.need(set(args) == {"control", "receipt_candidate"}, "exact final-QA inputs required")
        require_stage_controls(prepared, qa_status="not-started", master_status="not-started")
        control_raw = guard.add_ref(args["control"])
        control = a.document(control_raw)
        a.need(control.get("status") == "approved", "actual approved final-QA candidate required")
        registry, _, _ = receipt_payload(guard, args["receipt_candidate"], control,
                          stage="M7", scope="MASTER", subject=p.governed_subject_sha256(control))
        a.need(set(before) == {QA, REGISTRY, result_path}, "QA output set is exact control, registry and result only")
        def verify(post):
            current = post_prepared(prepared, post)
            a.bind_master_role_input(current, control, include_final_qa=False)
            report = canonical_readback(current, expected_members)
            a.need(report["complete"] and report["receipt_chain_accepted"], "actual final-QA reception incomplete")
            return {**current_facts(current), "canonical_rebuild_equal": True,
                    "final_QA_validation": report, "final_QA_subject_sha256": p.governed_subject_sha256(control),
                    "M7_master_accepted": False}
        return apply_transaction(guard, before=before, initial={QA: control_raw, REGISTRY: registry},
                                 verify=verify, result_path=result_path, context=context, boundary_check=boundary)

    a.need(set(args) == {"control", "receipt_candidate", "gate"}, "exact MASTER reception inputs required")
    old_qa, old_master, old_gate = require_stage_controls(prepared, qa_status="approved", master_status="not-started")
    a.need(canonical_readback(prepared, expected_members)["complete"], "actual final-QA reception must be complete before MASTER reception")
    control_raw = guard.add_ref(args["control"])
    control = a.document(control_raw)
    a.need(control.get("status") == "approved", "actual approved MASTER candidate required")
    registry, _, _ = receipt_payload(guard, args["receipt_candidate"], control,
                       stage="M7", scope="MASTER", subject=p.governed_subject_sha256(control))
    gate_raw = guard.add_ref(args["gate"])
    gate = a.document(gate_raw)
    expected_gate = copy.deepcopy(old_gate)
    expected_gate["editorial_decisions"]["local_master_accepted"] = True
    expected_gate["artifact_locks"]["local_master_accepted"] = gate.get("artifact_locks", {}).get("local_master_accepted")
    a.need(gate == expected_gate, "MASTER gate candidate may change only its one decision and lock group")
    a.need(set(before) == {MASTER, REGISTRY, GATE, result_path}, "MASTER output set differs from exact root scope")
    def verify(post):
        current = post_prepared(prepared, post)
        milestone = a.verify_final(current)
        a.need(master_members(post) == expected_members, "master membership changed during reception")
        return {**current_facts(current), "M7_milestone": milestone,
                "MASTER_subject_sha256": p.governed_subject_sha256(control), "M7_master_accepted": milestone["state"] == "accepted"}
    return apply_transaction(guard, before=before, initial={MASTER: control_raw, REGISTRY: registry, GATE: gate_raw},
                             verify=verify, result_path=result_path, context=context, boundary_check=boundary)


def verify_result(result_ref, *, rebuild=False):
    """Independent exact readback; a historical report cannot masquerade as current."""
    guard = a.bounded.ReadGuard(p)
    guard.record_units()
    result = a.document(guard.add_ref(result_ref))
    request = a.document(guard.add_ref(result["request"]))
    a.need(request["expected_head"] == result["expected_head"] and request["execution_entry"] == result["execution_entry"]
           and request["writer_task_id"] == result["writer_task_id"], "result authority differs from its exact invocation")
    authority = subprocess.check_output(["git", "show", request["expected_head"] + ":" + ENTRY], cwd=a.ROOT)
    a.need(request["execution_entry"]["path"] == ENTRY and p.sha256_bytes(authority) == request["execution_entry"]["sha256"]
           and entry_authorized_writer(authority) == request["writer_task_id"], "actual historical formal-writer authorization mismatch")
    for ref in result["code"]:
        guard.add_ref(ref)
    for ref in result["outputs"]:
        guard.add_ref(ref)
    detail = None
    if rebuild:
        successor = request["current_successors"] or None
        if request["operation"] == "install-successor":
            successor = [*request["current_successors"], *request["inputs"]["groups"]]
        pipeline_sha = next(ref["sha256"] for ref in result["code"] if ref["path"] == "scripts/novel_pipeline.py")
        prepared = a.prepare_current(None, pipeline_sha, successor=successor)
        a.need(all(prepared.checks.values()), "independent current rebuild is not ready")
        recorded = result["facts"]
        a.need(prepared.snapshot == recorded["translation_snapshot_sha256"] and prepared.current_tree == recorded["current_target_tree_sha256"], "recorded result no longer describes exact current target")
        if request["operation"] != "install-successor":
            members = bind_existing_master(prepared)
            detail = canonical_readback(prepared, members)
        if request["operation"] == "install-master":
            detail = a.verify_final(prepared)
        prepared.guard.verify()
    guard.verify()
    return {"exact_current_outputs_verified": True, "operation": request["operation"],
            "rebuild_requested": rebuild, "actual_rebuild_validation": detail,
            "new_literary_acceptance": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    run = sub.add_parser("execute")
    run.add_argument("--request", required=True)
    run.add_argument("--request-sha256", required=True)
    run.add_argument("--writer-task-id", required=True)
    run.add_argument("--execute", action="store_true", help="explicit sole-root formal write authorization")
    check = sub.add_parser("verify-result")
    check.add_argument("--result", required=True)
    check.add_argument("--result-sha256", required=True)
    check.add_argument("--rebuild", action="store_true")
    args = parser.parse_args()
    if args.action == "execute":
        a.need(args.execute, "formal mutation requires explicit --execute by the sole authorized root")
        result = execute_request({"path": args.request, "sha256": args.request_sha256.upper()}, args.writer_task_id)
    else:
        result = verify_result({"path": args.result, "sha256": args.result_sha256.upper()}, rebuild=args.rebuild)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (p.PipelineError, a.editorial_delta.EditorialDeltaError, ValueError, KeyError, OSError) as exc:
        print("REFUSED: " + str(exc), file=sys.stderr)
        raise SystemExit(2)
