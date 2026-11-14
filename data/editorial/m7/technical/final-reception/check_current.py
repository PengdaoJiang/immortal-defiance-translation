"""Read-only M7 preparation/reception adapter; never writes literary artifacts.

This is not a replacement validator or a literary role.  The accepted M6
originals are inherited by exact identity.  Current targets are independently
validated with the existing pipeline, without run_build, archive replay, source
re-admission, native import, or an all-history nomenclature validation.
"""
from __future__ import annotations

import argparse
import copy
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
from types import SimpleNamespace
import zipfile

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p
from scripts import m5_bounded_freeze as bounded
from scripts import editorial_delta
from scripts.optimized_translation.mainline_bridge import apply_content_changes

CRITICAL = "B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0"
M6 = "data/editorial/m6/project-20261114/reception/"
ACCEPTED_REPORT = M6 + "actual-bounded-accepted-report.json"
FIXED = {
    ACCEPTED_REPORT: "34318EC508C0D6A737E93BD197F76F578CB85FF13F40A9D5327397CF29607599",
    "data/editorial/bilingual-edit-approval.json": "5FFAB110EB67C5CBF36407257E78DFBD4781A4C4C12F7A0C87585C515A854E83",
    "data/editorial/m6-bilingual-approved-snapshot.json": "4CFB85AA5A76C8BABC5CB4B79E8B001E9FC670FF87840C23D81B1187B59F6D0E",
    "data/editorial/history/M6-bilingual-approved.zip": "4C584A967E52D7F3BADE1F1CC2CA8A9AABC3D20768B149261F7897C081DBD38A",
}
SOURCE = {
    "units": ("data/source/history/source-units-8E0A7047DCB2.jsonl", "8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141"),
    "paragraphs": ("data/source/history/paragraphs-BFB1F7BD9B4C.jsonl", "BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD"),
    "volumes": ("data/editorial/history/m1-m2-source-installation/locked-inputs/volumes-7AF50FDDF0B3.jsonl", "7AF50FDDF0B3C4DC26473CA1BD4D2BC1EBA2B66218B885553C27046AD4DE3180"),
    "paratext": ("data/editorial/history/m1-m2-source-installation/locked-inputs/paratext-2F4F0903AF2A.jsonl", "2F4F0903AF2A8308A7E7A96248DFC41B52C4304E703CF436B609CCFACCF157F6"),
}
SOURCE_BASIS = {"仙逆.txt": "128eb21cc9cfd7aa96adfa24d10ca186d237f092",
                "data/editorial/patches.json": "17f019d870cd577768d581daca411ccf934eec46"}
METADATA_INPUT = "data/editorial/m5/local-20261028/metadata/input-manifest.json"
METADATA_INPUT_SHA = "F066D51B08B8F746810217B14F5CFCFA835C372DC7A317DE5137A4CE81E973FA"
RESEARCH_INPUT = "data/nomenclature/batches/attempts/M3-PROJECT.next-locals-20261028/input-manifest.json"
RESEARCH_INPUT_SHA = "CE968E51B504EF86C8FA2CA356D00CC606CAD12474B2C983B184987EA0C7B6A1"
RECEIPT_FIELDS = ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")


def need(condition, message):
    if not condition:
        raise p.PipelineError(message)


def document(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result
    def nonfinite(value):
        raise p.PipelineError("nonfinite JSON value: " + value)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=nonfinite)


def head():
    return subprocess.check_output(["git", "rev-parse", "--verify", "HEAD^{commit}"], cwd=ROOT).decode("ascii").strip()


def require_head(expected):
    need(head() == expected, "project HEAD changed")


def load_corpus(guard):
    """Instantiate all real dataclass fields from four exact retained originals."""
    for name, oid in SOURCE_BASIS.items():
        raw = guard.add(name)
        actual = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
        need(actual == oid, "unsupported changed source basis: " + name)
    rows = {kind: [document(line) for line in guard.add(name, digest).splitlines()]
            for kind, (name, digest) in SOURCE.items()}
    corpus = p.Corpus(volumes=[p.Volume(**row) for row in rows["volumes"]],
                      units=[p.SourceUnit(**row) for row in rows["units"]],
                      paragraphs=[p.Paragraph(**row) for row in rows["paragraphs"]],
                      paratext_paragraphs=[p.Paragraph(**row) for row in rows["paratext"]],
                      coverage={})
    config = document(guard.add("project.json"))
    signature = p.structure_signature(corpus.volumes, corpus.units)
    need(signature == config["expected_structure"]["structure_signature_sha256"], "retained complete source structure mismatch")
    need([u.source_unit_id for u in corpus.units] == [f"SU-{n:06d}" for n in range(1, 2080)], "complete ordered unit membership")
    need(len(corpus.volumes) == 13 and len(corpus.paragraphs) == 120697 and len(corpus.paratext_paragraphs) == 10, "complete corpus cardinality")
    paragraph_ids = set()
    counts = Counter()
    for row in corpus.paragraphs + corpus.paratext_paragraphs:
        need(row.paragraph_id not in paragraph_ids, "duplicate source paragraph")
        paragraph_ids.add(row.paragraph_id)
        counts[row.source_unit_id] += 1
        need(row.paragraph_id == f"{row.source_unit_id}-P{counts[row.source_unit_id]:04d}"
             and row.ordinal == counts[row.source_unit_id], "source paragraph ordering mismatch")
        need(p.sha256_text(row.zh_critical) == row.critical_sha256
             and p.sha256_text(row.zh_diplomatic) == row.diplomatic_sha256, "retained source paragraph hash mismatch")
    need(all(counts[u.source_unit_id] == u.paragraph_count for u in corpus.units), "per-unit source coverage mismatch")
    metadata_input = document(guard.add(METADATA_INPUT, METADATA_INPUT_SHA))
    need(metadata_input["source_critical_sha256"] == CRITICAL
         and p.build_metadata_source(corpus) == metadata_input["source_metadata"], "retained volume/paratext metadata mismatch")
    corpus.coverage.update(structure_signature_sha256=signature,
                           topology_signature_sha256=p.structure_topology_signature(corpus.volumes, corpus.units))
    return corpus


def load_research(guard):
    """Read the accepted M3 semantic tables, retaining their real control chains.

    This does not re-adjudicate Chinese research or replay earlier packages.
    It explicitly refuses a changed/unrecognised successor basis.
    """
    accepted = editorial_delta.read_accepted_editorial_controls(ROOT)
    for ref in accepted["bindings"]:
        guard.add(ref["path"], ref["sha256"])
    m3 = accepted["controls"]["data/editorial/m3-english-naming-snapshot.json"]
    producer = accepted["chains"]["data/editorial/m3-english-naming-snapshot.json"]["receipts"][0]
    manifest = document(guard.add(RESEARCH_INPUT, RESEARCH_INPUT_SHA))
    need(producer["input_sha256"] == RESEARCH_INPUT_SHA
         and manifest["m3_project_subject_sha256"] == p.governed_subject_sha256(m3)
         and manifest["m3_project_subject_payload"] == p.governed_subject_payload(m3)
         and m3["source_critical_sha256"] == CRITICAL, "accepted M3 input/subject/source mismatch")
    expected = {"data/nomenclature/manifest.json", "data/nomenclature/n0-inventory-coverage.tsv", "data/research/sources.tsv"}
    expected.update(f"data/nomenclature/{name}.tsv" for name in p.NOMENCLATURE_TABLE_SCHEMAS)
    expected.update(f"data/termbase/{name}.tsv" for name in p.TERMBASE_TABLE_SCHEMAS)
    refs = [ref for ref in manifest["formal_poststate_files"] if ref["path"] in expected]
    need(len(refs) == len(expected) and {ref["path"] for ref in refs} == expected, "complete accepted research/termbase projection required")
    tables = {}
    for ref in refs:
        raw = guard.add_ref(ref)
        tables[ref["path"]] = (document(raw) if ref["path"].endswith(".json")
                               else list(csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), delimiter="\t")))
    return {"controls": accepted, "tables": tables, "input_manifest": RESEARCH_INPUT}


def inherit_m6(guard):
    originals = {name: guard.add(name, digest) for name, digest in FIXED.items()}
    actual = document(originals[ACCEPTED_REPORT])
    row = actual["milestone"]
    payload = {key: value for key, value in row.items() if key != "evidence_digest"}
    need(p.canonical_payload_sha256(payload) == row["evidence_digest"]
         and row["milestone_id"] == "M6" and row["state"] == "accepted"
         and actual["approval_complete"] is True and actual["snapshot_complete"] is True,
         "exact genuine M6 reception result is incomplete")
    snapshot = document(originals["data/editorial/m6-bilingual-approved-snapshot.json"])
    need(snapshot["source_critical_sha256"] == CRITICAL, "M6 source basis mismatch")
    approval = document(originals["data/editorial/bilingual-edit-approval.json"])
    bounded._watch_receipts(p, guard, approval)
    verified = p.validate_delivery_approval(p.BILINGUAL_EDIT_APPROVAL_PATH,
        entry_authorized=actual["upstream_m5"]["state"] == "accepted",
        machine_evidence_complete=actual["snapshot_complete"], critical_sha256=CRITICAL,
        translation_snapshot=snapshot["translation_snapshot_sha256"], historical_acceptance=True)
    need(verified["complete"], "actual inherited M6 PROJECT receipt chain failed")
    gate = document(guard.add("data/editorial/delivery-gate.json"))
    for refs in gate["artifact_locks"].values():
        for ref in refs:
            guard.add(ref["path"])
    delivery = p.validate_delivery_gate()
    need(delivery["decisions"]["bilingual_edit_approved"]
         and delivery["artifact_locks"]["verified"]["bilingual_edit_approved"], "M6 delivery decision/locks unavailable")
    return row, snapshot, delivery


def successor_bases_and_afters(guard, corpus, frozen, delta_ref):
    result = compose_en_deltas(guard, corpus, frozen, [delta_ref])
    group = result.groups[0]
    return group["delta"], group["raw"], result.bases, result.afters


def compose_en_deltas(guard, corpus, frozen, delta_refs):
    """Pure en-only union over exact M6 or already selected known prefixes.

    Each independently reviewed group retains its own exact basis and subject.
    Fields may not overlap. Only affected original ZIP members are read; no
    extraction, old whole-target QA or historical literary replay occurs.
    """
    need(isinstance(delta_refs, list) and delta_refs, "explicit nonempty en delta selection required")
    source = {row.paragraph_id: row for row in corpus.paragraphs}
    frozen_entries = {row["path"]: row["sha256"] for row in frozen["files"]}
    original, current, groups, seen = {}, {}, [], set()
    states = {frozen["translation_snapshot_sha256"]: {}}
    archive_path = guard._path("data/editorial/history/M6-bilingual-approved.zip")
    with zipfile.ZipFile(archive_path) as archive:
        for ref in delta_refs:
            raw = guard.add_ref(ref)
            delta = document(raw)
            need(set(delta) == {"stage", "author", "base_commit", "base_target_tree_sha256", "changes"}
                 and delta["stage"] == "M7" and delta["base_target_tree_sha256"] in states,
                 "unsupported en delta basis; supply the exact selected predecessor prefix")
            basis = states[delta["base_target_tree_sha256"]]
            changes = delta["changes"]
            need(isinstance(changes, list) and changes, "en delta must contain actual operations")
            for change in changes:
                need(set(change) == {"source_paragraph_id", "target_segment_id", "source_line",
                     "source_paragraph_critical_sha256", "path", "base_file_sha256", "pointer", "before", "after"},
                     "unsupported en-only operation")
                paragraph = source.get(change["source_paragraph_id"])
                need(paragraph is not None and paragraph.source_line == change["source_line"]
                     and paragraph.critical_sha256 == change["source_paragraph_critical_sha256"], "successor exact source anchor mismatch")
                path = "translation/en/units/" + paragraph.source_unit_id + ".json"
                need(change["path"] == path and change["target_segment_id"] not in seen, "overlapping or misbound en delta")
                seen.add(change["target_segment_id"])
                if path not in original:
                    original[path] = archive.read(path)
                    need(p.sha256_bytes(original[path]) == frozen_entries[path], "selected original M6 member drift")
                base_raw = basis.get(path, original[path])
                need(p.sha256_bytes(base_raw) == change["base_file_sha256"], "exact declared prefix file basis differs")
                base = document(base_raw)
                index = next((n for n, segment in enumerate(base["segments"]) if segment["target_segment_id"] == change["target_segment_id"]), None)
                need(index is not None and change["pointer"] == f"/segments/{index}/en", "successor en pointer mismatch")
                segment = base["segments"][index]
                need(segment["source_paragraph_ids"] == [paragraph.paragraph_id] and segment["en"] == change["before"]
                     and isinstance(change["after"], str) and change["after"].strip() and change["after"] != change["before"], "successor exact before/after mismatch")
                current_raw = current.get(path, original[path])
                before_token = json.dumps(change["before"], ensure_ascii=False).encode("utf-8")
                need(current_raw.count(before_token) == 1, "exact en JSON string token is absent or non-unique")
                after_raw = current_raw.replace(before_token, json.dumps(change["after"], ensure_ascii=False).encode("utf-8"), 1)
                expected = apply_content_changes(document(current_raw), [{"op": "replace", "pointer": change["pointer"],
                    "before_present": True, "before": change["before"], "after_present": True, "after": change["after"]}])
                need(document(after_raw) == expected, "byte-preserving union differs from complete exact after document")
                current[path] = after_raw
            entries = [{"path": name, "sha256": p.sha256_bytes(current[name]) if name in current else digest} for name, digest in frozen_entries.items()]
            tree = p._target_tree_digest(entries)
            states[tree] = dict(current)
            groups.append({"ref": ref, "delta": delta, "raw": raw, "prefix_tree": tree})
    return SimpleNamespace(groups=groups, raw_bases=original, raw_afters=current,
        bases={name: document(raw) for name, raw in original.items()},
        afters={name: document(raw) for name, raw in current.items()}, entries=entries, tree=tree)


def inherited_package_check(corpus, plan, translation, metadata, documents, metadata_document, bases):
    """The unchanged original package validator sees exact inherited subjects."""
    historical_documents = dict(documents)
    for path, base in bases.items():
        historical_documents[Path(path).stem] = base
    return p.validate_translation_work_packages(corpus, plan, p.build_metadata_source(corpus),
        translation, metadata, m5_historical=True, captured_documents=historical_documents,
        captured_metadata=metadata_document)


def watch_selection_origins(guard, selection=None):
    """Watch exporter-selected originals and shared rendering/reading semantics.

    No placement, origin-marker or literary disposition is manufactured here.
    The exporter remains responsible for the complete placement protocol.
    """
    for name in ("scripts/master_note_text.py", "scripts/read_master_chapter.py"):
        guard.add(name)
    if selection is None:
        selection = document(guard.add("data/editorial/m7/reader-notes.json"))
    placements = selection.get("placements", [])
    need(isinstance(placements, list), "reader-note placements must be an array")
    for row in placements:
        need(isinstance(row, dict), "reader-note placement must be an object")
        if "parts" in row:
            parts = row["parts"]
            need(isinstance(parts, list) and len(parts) >= 2
                 and all(isinstance(part, dict) and set(part) == {"source", "reader_sha256"}
                         and p._master_hex(part["reader_sha256"]) for part in parts),
                 "invalid ordered reader-note parts")
        for part in p._master_placement_inputs(row):
            ref = part.get("source") if isinstance(part, dict) else None
            p._master_validate_note_source(ref, row.get("target_id"))
            guard.add(ref["path"], ref["sha256"].upper())


def bind_en_role_locks(guard, refs, report, binding, subject, scope):
    roles = ("producer", "counter-reviewer", "adjudicator")
    need(isinstance(refs, dict) and set(refs) == set(roles), "three exact real en literary freeze roots required")
    locks = {}
    for role, field in zip(roles, RECEIPT_FIELDS):
        lock = document(guard.add_ref(refs[role]))
        row = report["by_id"][binding[field]]
        need(lock.get("role") == role and lock.get("task_id") == row["task_id"]
             and lock.get("stage") == "M7" and lock.get("scope_id") == scope
             and lock.get("frozen") is True and lock.get("subject_sha256") == subject
             and lock.get("status") == ("accepted" if role == "adjudicator" else "completed"), "actual en freeze root/receipt/subject mismatch")
        outputs = lock.get("outputs")
        need(isinstance(outputs, list) and outputs, "real frozen en role outputs absent")
        for ref in outputs:
            guard.add_ref(ref)
        need(any(ref.get("path") == row["output_path"] and ref.get("sha256") == row["output_sha256"] for ref in outputs), "real receipt dossier is not a frozen output")
        locks[role] = lock
    need(locks["counter-reviewer"].get("producer_lock") == refs["producer"], "C did not freeze this exact P root")
    need(locks["adjudicator"].get("producer_lock_sha256") == refs["producer"]["sha256"]
         and locks["adjudicator"].get("counter_lock_sha256") == refs["counter-reviewer"]["sha256"]
         and locks["adjudicator"].get("immediate_reviewed_dossier_sha256") == report["by_id"][binding["review_receipt_id"]]["output_sha256"], "A did not freeze this exact complete P/C chain")


def verify_approved_en_successor(prepared, delta_ref, receipt_binding, role_locks=None):
    return verify_approved_en_successors(prepared, [{"delta": delta_ref, "receipts": receipt_binding, "role_locks": role_locks or {}}])


def verify_approved_en_successors(prepared, selections):
    """Current approval = unchanged complete M6 responsibility + real local chain.

    No M6 receipt is superseded or relabelled M7.  The exact original M6 bodies
    remain the old whole-volume subjects.  The real M7 PROJECT receipts govern
    each complete explicitly selected en-only payload. Missing chains fail closed.
    """
    need(isinstance(selections, list) and selections, "actual accepted en chain selection required")
    composition = compose_en_deltas(prepared.guard, prepared.corpus, prepared.frozen, [row["delta"] for row in selections])
    chains = []
    for selected, group in zip(selections, composition.groups):
        binding = selected["receipts"]
        receipts = bounded._watch_receipts(p, prepared.guard, binding)
        producer = receipts["by_id"].get(binding.get("producer_receipt_id"), {})
        scope = producer.get("scope_id", "")
        chain = p.validate_codex_artifact_receipts(binding, receipts, stage="M7", scope_id=scope,
                    producer_required=True, review_required=True, acceptance_required=True, subject_sha256=p.sha256_bytes(group["raw"]))
        need(chain["valid"] and chain["receipt_chain_accepted"], "real accepted M7 en-successor P/C/A chain unavailable")
        need(producer["task_id"] == group["delta"]["author"], "actual successor producer identity mismatch")
        bind_en_role_locks(prepared.guard, selected.get("role_locks"), receipts, binding, p.sha256_bytes(group["raw"]), scope)
        chains.append({"scope_id": scope, "subject_sha256": p.sha256_bytes(group["raw"]), "receipt_validation": chain})
    need(sorted(p._target_tree_entries(prepared.corpus), key=lambda row: row["path"]) == sorted(composition.entries, key=lambda row: row["path"]), "actual target tree differs from the exact complete accepted en union")
    for name, raw in composition.raw_afters.items():
        need(prepared.guard.add(name) == raw, "current exact bytes differ from the accepted en union")
    documents = {unit.source_unit_id: p.load_json(p.TRANSLATION_DIR / (unit.source_unit_id + ".json"))
                 for unit in prepared.corpus.units}
    metadata_document = p.load_json(p.METADATA_TRANSLATION_PATH)
    inherited = inherited_package_check(prepared.corpus, prepared.plan, prepared.translation,
                  prepared.translation["metadata"], documents, metadata_document, composition.bases)
    need(inherited["valid"] and inherited["m6_complete"], "complete inherited M6 package responsibility invalid")
    prepared.guard.verify()
    return {"valid": True, "current_bilingual_approved": True,
            "historical_m6_work_packages": inherited, "current_local_m7_chains": chains,
            "current_local_m7_chain": chains[0]["receipt_validation"] if len(chains) == 1 else None,
            "changed_paths": sorted(composition.raw_afters),
            "new_m6_approval": False, "historical_archive_replayed": False}


def prepare_current(expected_head, pipeline_sha256, *, successor=None):
    """One explicit final current-target check, not an ordinary read/restart."""
    if expected_head is not None:
        require_head(expected_head)
    guard = bounded.ReadGuard(p)
    guard.record_units()
    guard.add("scripts/novel_pipeline.py", pipeline_sha256)
    for name in ("scripts/pipeline_governance.py", "scripts/project_paths.py", "scripts/editorial_delta.py",
                 "scripts/m5_bounded_freeze.py", "scripts/translation_presentation.py",
                 "scripts/master_note_text.py", "scripts/read_master_chapter.py",
                 "scripts/optimized_translation/mainline_bridge.py",
                 Path(__file__).relative_to(ROOT).as_posix()):
        guard.add(name)
    corpus = load_corpus(guard)
    research = load_research(guard)
    upstream, frozen, delivery = inherit_m6(guard)
    guard.add("data/editorial/translation-volume-plan.tsv")
    guard.add("data/editorial/milestones.json")
    contract = p.validate_milestone_contract()
    plan = p.validate_translation_volume_plan(corpus)
    need(plan["valid"], "current volume plan failed")
    entries = p._target_tree_entries(corpus)
    for ref in entries:
        guard.add_ref(ref)
    packages = document(guard.add("data/editorial/translation-work-packages.json"))
    bounded._watch_receipts(p, guard, packages)
    translation = p.validate_translation_units(corpus, pilot_entry_authorized=True,
                                                formal_entry_authorized=True, validation_only=True)
    metadata = p.validate_metadata_translation(p.build_metadata_source(corpus),
                                               pilot_entry_authorized=True, formal_entry_authorized=True)
    package_qa = p.validate_translation_work_packages(corpus, plan, p.build_metadata_source(corpus),
                       translation, metadata, m5_historical=True)
    issues = p.validate_translation_issues(corpus)
    unit_qa_valid = translation["valid"]
    translation.update(metadata=metadata, work_packages=package_qa)
    totals = p.build_translation_volume_rollup(corpus, translation, plan)["totals"]
    snapshot = p.translation_snapshot_sha256()
    current_tree = p._target_tree_digest(entries)
    prepared = SimpleNamespace(guard=guard, corpus=corpus, research=research, translation=translation,
                           issues=issues, upstream=upstream, frozen=frozen, delivery=delivery,
                           contract=contract, plan=plan, snapshot=snapshot, current_tree=current_tree,
                           expected_head=expected_head, selected_successor=copy.deepcopy(successor))
    effective_approval = bool(package_qa["valid"] and package_qa["m6_complete"])
    if successor is not None:
        local = verify_approved_en_successors(prepared, successor if isinstance(successor, list) else [successor])
        translation["current_approval_basis"] = local
        effective_approval = local["current_bilingual_approved"]
    translation["valid"] = bool(unit_qa_valid and metadata["valid"] and effective_approval)
    prepared.checks = {
        "current_translation_qa_valid": bool(translation["valid"]),
        "current_source_units_approved": totals["approved_units"] == len(corpus.units),
        "current_metadata_approved": bool(metadata.get("present") and metadata.get("status") == "approved"
             and metadata.get("complete_source_coverage") and metadata.get("empty_english_segments") == 0
             and effective_approval),
        "translation_issue_ledger_valid": bool(issues.get("valid")),
        "no_unresolved_high_severity_target_text_blockers": issues.get("unresolved_high_severity_count") == 0,
    }
    # These two existing digests deliberately remain separate.
    watch_selection_origins(guard)
    guard.verify()
    if expected_head is not None:
        require_head(expected_head)
    return prepared


def distinct_master_originals(guard):
    qa = document(guard.add("data/editorial/final-qa.json"))
    master = document(guard.add("data/editorial/book-master-approval.json"))
    need(qa.get("status") == "approved" and master.get("status") == "approved",
         "actual approved final-QA and MASTER originals/role chains are absent")
    ids = []
    paths = []
    for doc in (qa, master):
        report = bounded._watch_receipts(p, guard, doc)
        chain = [doc.get(field) for field in RECEIPT_FIELDS]
        need(len(set(chain)) == 3, "each actual MASTER chain needs three receipts")
        ids.extend(chain)
        paths.extend(report["by_id"][rid]["output_path"] for rid in chain)
    need(len(set(ids)) == 6 and len(set(paths)) == 6,
         "final-QA and MASTER require their own distinct receipt/output originals")
    return qa, master


def bind_master_role_input(prepared, control, *, include_final_qa):
    """Read the real P's one exact input manifest and current direct edges.

    This implements the receipt contract's input hash, not a new approval status.
    Markdown input_manifest declarations and JSON string fields are the already
    observed representations.  An unknown future representation is refused.
    """
    receipts = bounded._watch_receipts(p, prepared.guard, control)
    producer = receipts["by_id"][control["producer_receipt_id"]]
    output = prepared.guard.add(producer["output_path"], producer["output_sha256"])
    if producer["output_path"].endswith(".json"):
        manifest_name = document(output).get("input_manifest")
        need(isinstance(manifest_name, str), "unsupported producer input-manifest representation")
    else:
        names = re.findall(r"^input_manifest: ([^\r\n]+)\r?$", output.decode("utf-8"), re.MULTILINE)
        need(len(names) == 1, "actual producer must identify its one exact canonical input manifest")
        manifest_name = names[0]
    manifest = document(prepared.guard.add(manifest_name, producer["input_sha256"]))
    need(manifest.get("source_critical_sha256") == CRITICAL
         and manifest.get("translation_snapshot_sha256") == prepared.snapshot,
         "actual final-role input source/current-target hashes differ")
    refs = {}
    def collect(value):
        if isinstance(value, dict):
            if isinstance(value.get("path"), str) and isinstance(value.get("sha256"), str):
                refs.setdefault(value["path"], set()).add(value["sha256"].upper())
            for child in value.values():
                if isinstance(child, (dict, list)):
                    collect(child)
        elif isinstance(value, list):
            if len(value) >= 2 and isinstance(value[0], str) and isinstance(value[1], str) and re.fullmatch(r"[A-Fa-f0-9]{64}", value[1]):
                refs.setdefault(value[0], set()).add(value[1].upper())
            else:
                for child in value:
                    collect(child)
    collect(manifest.get("inputs"))
    required = ["data/editorial/m7/reader-notes.json", "data/editorial/local-master-checksums.json",
                "data/editorial/translation-issues.tsv"]
    if include_final_qa:
        required.append("data/editorial/final-qa.json")
    for name in required:
        digest = p.sha256_bytes(prepared.guard.add(name))
        need(refs.get(name) == {digest}, "actual role input does not bind its current direct original: " + name)
    return {"path": manifest_name, "sha256": producer["input_sha256"]}


def verify_final(prepared):
    """Read-only final reception, only after real role chains and frozen outputs.

    No regeneration or receipt construction occurs.  The existing validator
    re-renders canonical bytes and verifies actual hashes, QA subjects and chains.
    """
    p._master_reader_notes(preview=False)
    need(all(prepared.checks.values()), "actual current target checks incomplete")
    qa_control, master_control = distinct_master_originals(prepared.guard)
    bind_master_role_input(prepared, qa_control, include_final_qa=False)
    bind_master_role_input(prepared, master_control, include_final_qa=True)
    checksums = document(prepared.guard.add("data/editorial/local-master-checksums.json"))
    need(checksums.get("status") == "frozen", "actual frozen canonical master is absent")
    for ref in checksums.get("files", []):
        prepared.guard.add_ref(ref)
    master_members = sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / "build/master").rglob("*") if path.is_file())
    artifacts = p.validate_local_master_artifacts(corpus=prepared.corpus, entry_authorized=prepared.upstream["state"] == "accepted",
                critical_sha256=CRITICAL, translation_snapshot=prepared.snapshot, translation_issues=prepared.issues)
    approval = p.validate_delivery_approval(p.BOOK_MASTER_APPROVAL_PATH, entry_authorized=prepared.upstream["state"] == "accepted",
                machine_evidence_complete=all(prepared.checks.values()) and artifacts["complete"],
                critical_sha256=CRITICAL, translation_snapshot=prepared.snapshot)
    definition = next(row for row in prepared.contract["milestones"] if row["milestone_id"] == "M7")
    delivery = p.validate_delivery_gate()
    result = p._milestone_row(definition,
        machine_checks={"bilingual_edit_accepted": prepared.upstream["state"] == "accepted", **prepared.checks,
                        "local_master_artifacts_valid": artifacts["complete"],
                        "local_master_approval_valid": approval["complete"]},
        progress={"current": artifacts["checks_passed"], "total": artifacts["checks_total"], "unit": "final master QA checks"},
        dependency_rows={"M6": prepared.upstream}, decisions=delivery["decisions"],
        artifact_locks=delivery["artifact_locks"], has_work=approval["has_work"])
    prepared.guard.verify()
    need(master_members == sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / "build/master").rglob("*") if path.is_file()),
         "canonical master membership changed during validation")
    if prepared.expected_head is not None:
        require_head(prepared.expected_head)
    need(artifacts["complete"] and approval["complete"] and result["state"] == "accepted",
         "M7 reception remains incomplete: " + json.dumps({"master": artifacts, "approval": approval, "milestone": result}))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("inspect-current", "verify-final"))
    parser.add_argument("--expected-head", required=True)
    parser.add_argument("--pipeline-sha256", required=True)
    args = parser.parse_args()
    # Refuse absent literary input before the expensive final check.
    if args.mode == "verify-final":
        p._master_reader_notes(preview=False)
    prepared = prepare_current(args.expected_head, args.pipeline_sha256.upper())
    if args.mode == "verify-final":
        result = verify_final(prepared)
    else:
        try:
            p._master_reader_notes(preview=False)
            note_boundary = "whole-book selection syntax only; literary selection chain not certified by inspect-current"
        except p.PipelineError as exc:
            note_boundary = str(exc)
        result = {"scope": "read-only M7 current preparation, not literary acceptance",
                  "corpus": {"volumes": len(prepared.corpus.volumes), "units": len(prepared.corpus.units),
                             "paragraphs": len(prepared.corpus.paragraphs), "metadata": len(p.build_metadata_source(prepared.corpus)["items"])},
                  "research_table_rows": {name: len(rows) for name, rows in prepared.research["tables"].items() if isinstance(rows, list)},
                  "current_checks": prepared.checks,
                  "current_target_tree_sha256": prepared.current_tree,
                  "frozen_M6_target_tree_sha256": prepared.frozen["translation_snapshot_sha256"],
                  "current_M7_translation_snapshot_sha256": prepared.snapshot,
                  "current_differs_from_M6_frozen": prepared.current_tree != prepared.frozen["translation_snapshot_sha256"],
                  "reader_note_boundary": note_boundary,
                  "translation_errors": prepared.translation.get("errors", []),
                  "metadata_errors": prepared.translation["metadata"].get("errors", []),
                  "package_errors": prepared.translation["work_packages"].get("errors", []),
                  "issue_errors": prepared.issues.get("errors", []),
                  "formal_outputs_written": False, "new_literary_acceptance": False}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (p.PipelineError, editorial_delta.EditorialDeltaError) as exc:
        print("REFUSED: " + str(exc), file=sys.stderr)
        raise SystemExit(2)
