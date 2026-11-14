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

from . import novel_pipeline as p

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


def check_registered_preserved_successor(*, historical_evidence_view,
                                        historical_source_inputs: tuple[dict[str, str], ...]):
    """Verify the registered exact transition; do not grant installation.

    The historical view can only name immutable original evidence. The existing
    strict eight-patch precheck authenticates every selected original against
    the four actual predecessor chains. It is composed, never OR-replaced.
    """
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
    current_rows = _rows(current_alignment_raw, p.CHINESE_REVIEW_HEADER, "current alignment")
    _canonical_rows(old_rows, scopes, "predecessor alignment")
    _canonical_rows(current_rows, scopes, "current alignment")
    old_rows_by_id = {r["scope_id"]: r for r in old_rows}
    current_rows_by_id = {r["scope_id"]: r for r in current_rows}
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
        before_alignment=before["data/alignment/zh-review.tsv"], after_alignment=current_alignment_raw,
        batch_scope_ids=batch["scope_ids"])
    # Every old batch is checked against the real old input domain. The eight
    # source packages validate normally; other batches must use the real sealed
    # historic proof, never a fabricated acceptance or arbitrary callback.
    old_proof = p._m1_source_successor_reconstructor(corpus, old_receipts,
        historical_source_inputs, evidence_view=historical_evidence_view, _locked_ledgers=old_ledgers)
    for old_batch in batches:
        old_ids = _chain_ids(before_registry, old_batch["batch_id"])
        _governance_rows(old_rows_by_id, old_batch, old_receipts, old_ids)
        subject = p.chinese_alignment_batch_subject_sha256(old_batch["scope_ids"], old_rows_by_id)
        dossier = old_by_id[old_ids[0]]["output_path"]
        errors = p.validate_receipt_chain(old_receipts, producer_receipt_id=old_ids[0],
            review_receipt_id=old_ids[1], adjudication_receipt_id=old_ids[2], stage="M1",
            scope_id=old_batch["batch_id"], dossier_path=dossier, subject_sha256=subject)
        errors += p._validate_m1_alignment_batch_artifacts_against_manifest(corpus, batch=old_batch,
            rows_by_scope=old_rows_by_id, receipts=old_receipts, producer_receipt_id=old_ids[0],
            review_receipt_id=old_ids[1], adjudication_receipt_id=old_ids[2], dossier_path=dossier,
            subject_sha256=subject, _input_reconstructor=old_proof,
            input_manifest=p.chinese_alignment_batch_input_manifest(corpus, old_batch, _locked_ledgers=old_ledgers))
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
    # Recheck every live input and retained reference before exposing a report.
    if ((p.ROOT / "data/governance/task-receipts.tsv").read_bytes() != current_registry_raw
            or (p.ROOT / "data/alignment/zh-review.tsv").read_bytes() != current_alignment_raw
            or any((p.ROOT / name).read_bytes() != raw for name, raw in current_ledgers.items())):
        _fail("current input drifted during the preflight")
    for logical in PREDECESSOR_SLOTS:
        if p._m2_locked_reference(refs[logical]).read_bytes() != before[logical]:
            _fail("predecessor original drifted during the preflight")
    for ref in [*current_output_refs, *old_output_refs.values()]:
        p._m2_locked_reference(ref)
    if (p.CONFIG_PATH.read_bytes() != config_raw
            or (p.ROOT / config["source_path"]).read_bytes() != source["baseline"]
            or (p.ROOT / "data/source/history/zh-critical-B180D6461297.txt").read_bytes() != source["critical"]
            or (p.ROOT / "data/source/history/paragraphs-BFB1F7BD9B4C.jsonl").read_bytes() != source["paragraphs"]
            or (p.ROOT / "data/source/history/source-units-8E0A7047DCB2.jsonl").read_bytes() != source["source_units"]):
        _fail("source originals or configuration drifted during the preflight")
    historical_evidence_view.verify()
    return dict(verified_delta_only=True, installation_authorized=False,
                old_batches_verified=len(batches), scopes_verified=len(scopes),
                prior_receipt_ids=list(previous_ids), current_receipt_ids=list(ids), delta=delta)
