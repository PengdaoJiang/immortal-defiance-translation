"""Read-only preflight for the three SU2073/2074 source-retaining decisions.

No CLI, receipt write, reconstructor credential or acceptance route is added.
The registered P owns the exact delta and prior references. Callers supply no
source bytes, rows, scope set, receipt IDs or reviewed issue list to this entry.
"""
from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict
from typing import Any

if __package__:
    from . import novel_pipeline as p
else:
    import sys
    from pathlib import Path
    main = sys.modules.get("__main__")
    if (getattr(main, "__file__", None)
            and Path(main.__file__).resolve() == Path(__file__).with_name("novel_pipeline.py").resolve()):
        p = main
    else:
        import novel_pipeline as p

BATCH_ID = "M1-V13-07"
PREDECESSOR_SLOTS = (*p.M1_ALIGNMENT_INPUT_PATHS,
                     "data/alignment/zh-review.tsv", "data/governance/task-receipts.tsv")
ANCHORS = (
    ("ISSUE-M5-20261104-SU2073-P0029", "SU-002073-P0029", 126563, 61, 63, "犯人",
     "4F7144359BCF1CCE6C883E1FC753BBAE3EDD852A5F9F08DAA533DF7413CB1461"),
    ("ISSUE-M5-20261104-SU2073-P0034", "SU-002073-P0034", 126568, 40, 44, "一切未知",
     "B5E14C1E8FB4D23D8C1DEAF4CEEA6460D582E42241373337D09E70B7BFF7CD13"),
    ("ISSUE-M5-20261104-SU2074-P0001", "SU-002074-P0001", 126601, 53, 55, "凄后",
     "3179C1244E85966165C75770C557C4986579431ED728D26682FE51287996F3DB"),
)


def _fail(message):
    raise p.PipelineError("Registered preserved-source preflight: " + message)


def _rows(raw, header, label):
    try:
        rows = list(csv.reader(io.StringIO(raw.decode("utf-8")), delimiter="\t"))
    except (UnicodeError, csv.Error) as exc:
        _fail(label + " cannot be read: " + str(exc))
    if not rows or tuple(rows[0]) != tuple(header) or any(len(r) != len(header) for r in rows[1:]):
        _fail(label + " does not have its complete canonical columns")
    return [dict(zip(header, r, strict=True)) for r in rows[1:]]


def _chain_ids(rows, batch_id):
    by_id = {r["receipt_id"]: r for r in rows}
    accepted = [r for r in rows if r["stage"] == "M1" and r["scope_id"] == batch_id
                and r["role"] == "adjudicator" and r["status"] == "accepted"]
    if len(accepted) != 1:
        _fail(batch_id + " requires exactly one actual accepted chain")
    a = accepted[0]
    c = by_id.get(a["review_of_receipt_id"], {})
    producer = by_id.get(c.get("review_of_receipt_id"), {})
    if not producer or not c:
        _fail(batch_id + " has no complete registered P/C/A chain")
    return producer["receipt_id"], c["receipt_id"], a["receipt_id"]


def _exact_three_anchors(reviewed):
    expected = [dict(zip(("issue_id", "paragraph_id", "source_line", "start", "end",
                         "observed", "paragraph_sha256"), row, strict=True)) for row in ANCHORS]
    if not isinstance(reviewed, dict) or reviewed.get("anchors") != expected:
        _fail("the actual registered P must bind exactly the three adjudicated anchors")


def _registry_transition(before, after, previous_ids, current_ids):
    if len(after) != len(before) + 3 or set(previous_ids) & set(current_ids):
        _fail("registry must retain all old rows and add exactly one distinct three-role chain")
    if tuple(r["receipt_id"] for r in after[len(before):]) != current_ids:
        _fail("the only appended registry rows must be the actual new P/C/A, in order")
    old_id_set = {r["receipt_id"] for r in before}
    if set(current_ids) & old_id_set:
        _fail("the new chain cannot reuse a historical receipt ID")
    for old, new in zip(before, after[:len(before)], strict=True):
        expected = dict(old)
        if old["receipt_id"] in previous_ids:
            expected["status"] = "superseded"
        if new != expected:
            _fail("unrelated registry metadata or prior responsibility has changed")


def _canonical_rows(rows, scopes, label):
    if [r["scope_id"] for r in rows] != [s["scope_id"] for s in scopes]:
        _fail(label + " must contain the entire canonical ordered source scope set")
    for row, scope in zip(rows, scopes, strict=True):
        if any(row.get(key) != value for key, value in scope.items()):
            _fail(label + " differs from the independently reconstructed source projection")


def _governance_rows(rows_by_scope, batch, receipts, ids):
    producer, _, adjudicator = (receipts["by_id"][i] for i in ids)
    expected = dict(producer_receipt_id=ids[0], review_receipt_id=ids[1],
                    adjudication_receipt_id=ids[2], dossier_path=producer["output_path"],
                    updated_at=adjudicator["created_at"])
    for sid in batch["scope_ids"]:
        if any(rows_by_scope[sid].get(k) != v for k, v in expected.items()):
            _fail(batch["batch_id"] + " contains invented or mismatched governance fields")


def _direct_dossier_references(document):
    """Check declared direct references, without expanding historical dossiers."""
    selected = {}
    def visit(value):
        if isinstance(value, dict):
            if "path" in value and "sha256" in value:
                ref = {key: value[key] for key in ("path", "sha256")}
                raw = p._m2_locked_reference(ref).read_bytes()
                if "bytes" in value and (type(value["bytes"]) is not int or len(raw) != value["bytes"]):
                    _fail("new dossier direct reference byte count differs")
                selected[(ref["path"], ref["sha256"])] = ref
                return
            for child in value.values(): visit(child)
        elif isinstance(value, list):
            for child in value: visit(child)
    visit(document)
    return list(selected.values())


def _checked_transition(*, historical_evidence_view,
                        historical_source_inputs: tuple[dict[str, str], ...]):
    """Verify the registered exact transition; do not grant installation.

    The historical view can only name immutable original evidence. The existing
    strict eight-patch precheck authenticates every selected original against
    the four actual predecessor chains. It is composed, never OR-replaced.
    """
    bound_root = p._NativePath(p.ROOT).resolve(strict=True)
    config_raw = p.CONFIG_PATH.read_bytes()
    config = p.load_config()
    baseline, _, lines, _ = p.read_and_validate_baseline(config)
    records, _ = p.apply_patches(lines, config)
    corpus = p.segment_corpus(records, lines, config)
    batches = p.chinese_alignment_batches(corpus)
    scopes = p.chinese_alignment_scopes(corpus)
    if len(batches) != 182 or len(scopes) != 2093:
        _fail("this bounded transition requires the actual 182-batch/2093-scope partition")
    batch = next((b for b in batches if b["batch_id"] == BATCH_ID), None)
    if batch is None:
        _fail("the canonical target batch is absent")
    current_registry_raw = (p.ROOT / "data/governance/task-receipts.tsv").read_bytes()
    current_registry = _rows(current_registry_raw, p._pipeline_governance.TASK_RECEIPT_HEADER, "registry")
    selected = {i for b in batches for i in _chain_ids(current_registry, b["batch_id"])}
    current_receipts = p._pipeline_governance.validate_selected_task_receipts(selected, workspace_root=p.ROOT)
    if not current_receipts["valid"]:
        _fail("actual current receipt/output validation failed: " + "; ".join(current_receipts["errors"][:4]))
    current_output_refs = [{"path": current_receipts["by_id"][i]["output_path"],
                            "sha256": current_receipts["by_id"][i]["output_sha256"]} for i in selected]
    ids = _chain_ids(current_registry, BATCH_ID)
    producer_row = current_receipts["by_id"][ids[0]]
    producer_ref = {"path": producer_row["output_path"], "sha256": producer_row["output_sha256"]}
    producer = p.load_json(p._m2_locked_reference(producer_ref))
    declaration = producer.get("source_preserved_successor")
    if (not isinstance(declaration, dict) or set(declaration) != {"schema_version", "reviewed_delta", "predecessor_files"}
            or type(declaration["schema_version"]) is not int or declaration["schema_version"] != 1):
        _fail("actual new P lacks the frozen preserved-source declaration")
    source_refs = producer.get("source_disposition_refs")
    if not isinstance(source_refs, list) or not source_refs:
        _fail("actual new P must retain its exact source disposition references")
    dossier_refs = []
    for rid in ids:
        record = current_receipts["by_id"][rid]
        document = p.load_json(p._m2_locked_reference({"path":record["output_path"], "sha256":record["output_sha256"]}))
        dossier_refs.extend(_direct_dossier_references(document))
    input_ref = {"path": producer.get("input_manifest_path"), "sha256": producer.get("input_manifest_file_sha256")}
    p._m2_locked_reference(input_ref)
    dossier_refs.append(input_ref)
    reviewed = declaration["reviewed_delta"]
    _exact_three_anchors(reviewed)
    refs = declaration["predecessor_files"]
    if not isinstance(refs, dict) or set(refs) != set(PREDECESSOR_SLOTS):
        _fail("actual P must bind the exact six predecessor slots")
    before = {logical: p._m2_locked_reference(refs[logical]).read_bytes() for logical in PREDECESSOR_SLOTS}
    before_registry = _rows(before[PREDECESSOR_SLOTS[-1]], p._pipeline_governance.TASK_RECEIPT_HEADER, "predecessor registry")
    previous_ids = _chain_ids(before_registry, BATCH_ID)
    _registry_transition(before_registry, current_registry, previous_ids, ids)
    old_by_id = {r["receipt_id"]: r for r in before_registry}
    selected_old = {i for b in batches for i in _chain_ids(before_registry, b["batch_id"])}
    old_output_refs = {r["output_path"]: {"path": r["output_path"], "sha256": r["output_sha256"]}
                       for r in before_registry if r["receipt_id"] in selected_old}
    def old_reader(logical):
        if logical == "data/governance/task-receipts.tsv":
            return before[logical]
        if logical not in old_output_refs:
            _fail("predecessor read escaped the selected actual M1 chain")
        return p._m2_locked_reference(old_output_refs[logical]).read_bytes()
    old_receipts = p._pipeline_governance.validate_selected_task_receipts(
        selected_old, workspace_root=p.ROOT, byte_reader=old_reader)
    if not old_receipts["valid"]:
        _fail("exact predecessor M1 receipt validation failed: " + "; ".join(old_receipts["errors"][:4]))
    current_alignment_raw = (p.ROOT / "data/alignment/zh-review.tsv").read_bytes()
    old_rows = _rows(before["data/alignment/zh-review.tsv"], p.CHINESE_REVIEW_HEADER, "predecessor alignment")
    _canonical_rows(old_rows, scopes, "predecessor alignment")
    old_rows_by_id = {r["scope_id"]: r for r in old_rows}
    errors = []
    indexed = p._records_by_declared_scope_set(producer.get("scope_records"), batch["scope_ids"],
                label="new source P scope_records", errors=errors)
    if errors:
        _fail("new source P does not cover its canonical batch: " + "; ".join(errors))
    current_rows_by_id = {sid: dict(row) for sid, row in old_rows_by_id.items()}
    scope_by_id = {row["scope_id"]: row for row in scopes}
    for sid in batch["scope_ids"]:
        record = indexed[sid][1]
        issue_ids = record.get("issue_ids")
        if not isinstance(issue_ids, list) or any(not isinstance(i, str) for i in issue_ids):
            _fail("new P scope issue IDs are malformed")
        candidate = {**scope_by_id[sid], "review_status": record.get("review_status", ""),
            "issue_ids": ";".join(issue_ids), "notes": record.get("notes", ""),
            "producer_receipt_id": ids[0], "review_receipt_id": ids[1], "adjudication_receipt_id": ids[2],
            "dossier_path": producer_row["output_path"],
            "updated_at": current_receipts["by_id"][ids[2]]["created_at"]}
        if p.governed_subject_sha256(candidate, exclude_status=False) != record.get("scope_subject_sha256"):
            with_prior = {**candidate, "notes": old_rows_by_id[sid]["notes"]}
            if p.governed_subject_sha256(with_prior, exclude_status=False) != record.get("scope_subject_sha256"):
                _fail("new P scope cannot produce its exact governed subject")
            candidate = with_prior
        current_rows_by_id[sid] = candidate
    current_rows = [current_rows_by_id[row["scope_id"]] for row in old_rows]
    _canonical_rows(current_rows, scopes, "new P candidate alignment")
    projected_alignment = ("\t".join(p.CHINESE_REVIEW_HEADER) + "\n" + "".join(
        "\t".join(row[key] for key in p.CHINESE_REVIEW_HEADER) + "\n" for row in current_rows)).encode("utf-8")
    if current_alignment_raw not in (before["data/alignment/zh-review.tsv"], projected_alignment):
        _fail("physical M1 ledger is neither the exact predecessor nor the exact new P projection")
    old_ledgers = {name: before[name] for name in p.M1_ALIGNMENT_INPUT_PATHS}
    current_ledgers = {name: (p.ROOT / name).read_bytes() for name in p.M1_ALIGNMENT_INPUT_PATHS}
    # The identical patch ledger is independently applied by the ordinary source algorithm.
    if old_ledgers["data/editorial/patches.json"] != current_ledgers["data/editorial/patches.json"]:
        _fail("this route cannot change source patches")
    source = {"baseline": baseline,
              "critical": (p.ROOT / "data/source/history/zh-critical-B180D6461297.txt").read_bytes(),
              "paragraphs": (p.ROOT / "data/source/history/paragraphs-BFB1F7BD9B4C.jsonl").read_bytes(),
              "source_units": (p.ROOT / "data/source/history/source-units-8E0A7047DCB2.jsonl").read_bytes()}
    critical = ("\r\n".join(r.text for r in records) + "\r\n").encode("utf-8")
    if source["critical"] != critical:
        _fail("retained critical original does not equal standard reconstruction")
    for name, values in (("paragraphs", corpus.paragraphs), ("source_units", corpus.units)):
        if [json.loads(line) for line in source[name].decode("utf-8").splitlines()] != [asdict(v) for v in values]:
            _fail(name + " is not the complete independently reconstructed projection")
    delta = p._source_preserved_issue_delta(old_ledgers, current_ledgers, reviewed,
        before_source=source, after_source=source,
        before_alignment=before["data/alignment/zh-review.tsv"], after_alignment=projected_alignment,
        batch_scope_ids=batch["scope_ids"])
    # Every old batch is checked against the real old input domain. The eight
    # source packages validate normally; other batches must use the real sealed
    # historic proof, never a fabricated acceptance or arbitrary callback.
    old_proof = p._m1_source_successor_reconstructor(corpus, old_receipts,
        historical_source_inputs, evidence_view=historical_evidence_view, _locked_ledgers=old_ledgers)
    old_manifests = {}
    for old_batch in batches:
        old_ids = _chain_ids(before_registry, old_batch["batch_id"])
        _governance_rows(old_rows_by_id, old_batch, old_receipts, old_ids)
        subject = p.chinese_alignment_batch_subject_sha256(old_batch["scope_ids"], old_rows_by_id)
        dossier = old_by_id[old_ids[0]]["output_path"]
        errors = p.validate_receipt_chain(old_receipts, producer_receipt_id=old_ids[0],
            review_receipt_id=old_ids[1], adjudication_receipt_id=old_ids[2], stage="M1",
            scope_id=old_batch["batch_id"], dossier_path=dossier, subject_sha256=subject)
        old_manifest = p.chinese_alignment_batch_input_manifest(corpus, old_batch, _locked_ledgers=old_ledgers)
        old_manifests[old_batch["batch_id"]] = old_manifest
        errors += p._validate_m1_alignment_batch_artifacts_against_manifest(corpus, batch=old_batch,
            rows_by_scope=old_rows_by_id, receipts=old_receipts, producer_receipt_id=old_ids[0],
            review_receipt_id=old_ids[1], adjudication_receipt_id=old_ids[2], dossier_path=dossier,
            subject_sha256=subject, _input_reconstructor=old_proof,
            input_manifest=old_manifest)
        if errors:
            _fail("real predecessor batch failed: " + old_batch["batch_id"] + "; " + "; ".join(errors[:4]))
    _governance_rows(current_rows_by_id, batch, current_receipts, ids)
    subject = p.chinese_alignment_batch_subject_sha256(batch["scope_ids"], current_rows_by_id)
    errors = p.validate_receipt_chain(current_receipts, producer_receipt_id=ids[0],
        review_receipt_id=ids[1], adjudication_receipt_id=ids[2], stage="M1", scope_id=BATCH_ID,
        dossier_path=producer_row["output_path"], subject_sha256=subject)
    errors += p.validate_m1_alignment_batch_artifacts(corpus, batch=batch, rows_by_scope=current_rows_by_id,
        receipts=current_receipts, producer_receipt_id=ids[0], review_receipt_id=ids[1],
        adjudication_receipt_id=ids[2], dossier_path=producer_row["output_path"], subject_sha256=subject)
    if errors:
        _fail("new exact batch contract failed: " + "; ".join(errors[:4]))
    if __package__:
        from . import editorial_delta as editorial
    else:
        import editorial_delta as editorial
    # Capture exact observed bytes, not caller-provided approval. The view is
    # immutable and purpose-local; conflicting declarations fail closed.
    bindings = {}
    def watch(path, digest):
        if path in bindings and bindings[path] != digest:
            _fail("conflicting live input locks: " + path)
        bindings[path] = digest
    for path, raw in current_ledgers.items():
        watch(path, p.sha256_bytes(raw))
    watch("data/governance/task-receipts.tsv", p.sha256_bytes(current_registry_raw))
    watch("data/alignment/zh-review.tsv", p.sha256_bytes(current_alignment_raw))
    for ref in [*refs.values(), *current_output_refs, *old_output_refs.values(), *dossier_refs]:
        watch(ref["path"], ref["sha256"])
    watch(p._NativePath(p.CONFIG_PATH).relative_to(bound_root).as_posix(), p.sha256_bytes(config_raw))
    for path, name in ((config["source_path"], "baseline"),
            ("data/source/history/zh-critical-B180D6461297.txt", "critical"),
            ("data/source/history/paragraphs-BFB1F7BD9B4C.jsonl", "paragraphs"),
            ("data/source/history/source-units-8E0A7047DCB2.jsonl", "source_units")):
        watch(path, p.sha256_bytes(source[name]))
    live_view = editorial.PinnedEditorialView(bound_root, [
        {"path": path, "storage_path": path, "sha256": digest}
        for path, digest in bindings.items()])
    # Initial physical read is mandatory, even if a caller never consumes an
    # individual binding. A read-only scope coalesces repeated checks only until
    # its uncached final verification; standalone use rereads on every verify.
    for path in live_view.paths:
        live_view.read_bytes(path)
    def verify_readset():
        if p._NativePath(p.ROOT).resolve(strict=True) != bound_root:
            _fail("proof consumer changed its project root")
        live_view.verify()
        historical_evidence_view.verify()
    verify_readset()
    def reconstruct(current, signed_producer, responsibility_ids):
        verify_readset()
        bid = current.get("batch_id")
        if bid == BATCH_ID or bid not in old_manifests:
            _fail("new-source batch or unknown batch cannot receive inherited acceptance")
        expected = {**old_manifests[bid], "locked_inputs": delta["after_ledger_locks"]}
        prior_ids = _chain_ids(before_registry, bid)
        if current != expected or tuple(responsibility_ids) != prior_ids:
            _fail("inherited manifest or actual retained responsibility differs")
        prior_manifest = old_manifests[bid]
        if p.canonical_payload_sha256(prior_manifest) == signed_producer.get("input_manifest_sha256"):
            return p._m1_reconstruct_unchanged_input_sha256(current=current, predecessor=prior_manifest,
                producer=signed_producer, receipts=current_receipts, producer_receipt_id=prior_ids[0],
                review_receipt_id=prior_ids[1], adjudication_receipt_id=prior_ids[2])
        return p._m1_use_source_reconstructor(old_proof, prior_manifest, signed_producer, prior_ids)
    def predecessor_registry():
        verify_readset()
        if current_alignment_raw != projected_alignment:
            _fail("M2 may consume this transition only after exact M1 assembly")
        return before["data/governance/task-receipts.tsv"], p.sha256_bytes(critical)
    report = dict(verified_delta_only=True, installation_authorized=False,
                  old_batches_verified=len(batches), scopes_verified=len(scopes),
                  candidate_alignment_sha256=p.sha256_bytes(projected_alignment),
                  current_alignment_is_assembled=(current_alignment_raw == projected_alignment),
                  prior_receipt_ids=list(previous_ids), current_receipt_ids=list(ids), delta=delta)
    return report, reconstruct, predecessor_registry, corpus, current_registry


def check_registered_preserved_successor(*, historical_evidence_view,
                                        historical_source_inputs: tuple[dict[str, str], ...]):
    """Expose the checked facts only, never a raw inheritance capability."""
    return _checked_transition(historical_evidence_view=historical_evidence_view,
                               historical_source_inputs=historical_source_inputs)[0]


def _load_exact_source_history():
    if __package__:
        from . import editorial_delta as editorial
    else:
        import editorial_delta as editorial
    root = p.ROOT
    root = p._NativePath(root).resolve(strict=True)
    commit="d87ca7881adb59d9269a7d08a58112b113168153"
    project = json.loads((root / "data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/PROJECT-input-manifest.json").read_bytes())
    refs = tuple(project["accepted_successor"]["source_inputs"])
    witness_path = "data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/inputs/tp-source-migration-20261023/materialization-results.json"
    witness_raw = (root / witness_path).read_bytes()
    if p.sha256_bytes(witness_raw) != refs[0]["sha256"]:
        _fail("historical materialization locator drifted from its original lock")
    witness = json.loads(witness_raw)
    bindings = []
    def bind(ref, storage):
        bindings.append({"path": ref["path"], "sha256": ref["sha256"], "storage_path": storage})
    bind(refs[0], witness_path)
    bind(refs[1], "data/editorial/history/m5-local-successors-20261022/eight-source-allocation/m3-final-combination-astra-20261013/patches.append.json")
    bind(refs[2], "data/source/history/critical-D9A4BA1E983D/zh-critical.txt")
    bind(witness["baseline"], "仙逆.txt")
    bind(witness["source_generated_outputs"]["critical"], "data/source/history/zh-critical-B180D6461297.txt")
    prior_slots = {
        "data/editorial/patches.json": "candidate-patches-EDEE72D5AE94.json",
        "data/editorial/issues.tsv": "issues-DE4ADCE2C32E.tsv",
        "data/editorial/issue-scopes.tsv": "issue-scopes-1F5F92A5F054.tsv",
        "data/editorial/typo-candidates.tsv": "typo-candidates-F141003D6ED2.tsv",
    }
    for logical, filename in prior_slots.items():
        bind(witness["before_ledgers"][logical], "data/editorial/history/m1-m2-source-installation/locked-inputs/" + filename)
        bind(witness["candidate_ledgers"][logical], logical)
    domain = "data/editorial/m5/local-20261023/eight-source-materialization/original-evidence/m3-install-compatibility-independent-sol-20261018/"
    for package in witness["m1_packages"]:
        bid = package["batch_id"]
        bind(package["canonical_input"], domain + "m1/manifests/" + bid + ".json")
        bind(package["blank_governance_rows"], domain + "m1/rows/" + bid + ".tsv")
        producer = json.loads((root / f"data/alignment/batches/{bid}.m5-eight-source-20261023.production.json").read_bytes())
        old_input = producer["inheritance"]["actual_prior_input"]
        bind(old_input, old_input["path"])
    
    view = editorial.GitPinnedEditorialView(root, bindings, commit_oid=commit)
    view.verify()
    return view, refs


def _verified_reconstructor(corpus, receipts):
    view, refs = _load_exact_source_history()
    _, reconstruct, prior_registry, rebuilt, registry = _checked_transition(
        historical_evidence_view=view, historical_source_inputs=refs)
    header = p._pipeline_governance.TASK_RECEIPT_HEADER
    supplied = [{key: row[key] for key in header} for row in receipts.get("by_id", {}).values()]
    if corpus != rebuilt or not receipts.get("valid") or supplied != registry:
        _fail("standard consumer does not name the same checked current source/registry")
    return reconstruct, prior_registry
