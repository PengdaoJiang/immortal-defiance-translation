"""Uninstalled, unaccepted two-en test using real pipeline validators.

The exact producer proposal is a TEST INPUT, not an adjudication.  Only two
temporary target files and a temporary selected status ledger are written, in
an automatically cleaned system TemporaryDirectory.  No literary artifact,
formal status, receipt, source, selection, or master is written.
"""
import argparse
import copy
import csv
import io
import json
from pathlib import Path
import tempfile

import check_current as a


def probe(expected_head, pipeline_sha256, delta_sha256):
    prepared = a.prepare_current(expected_head, pipeline_sha256)
    delta_path = "data/editorial/m7/literary/producer/proposed-changes.json"
    delta_ref = {"path": delta_path, "sha256": delta_sha256}
    delta, raw, bases, afters = a.successor_bases_and_afters(prepared.guard, prepared.corpus, prepared.frozen, delta_ref)
    units = {Path(path).stem for path in afters}
    scoped = a.p.Corpus(volumes=prepared.corpus.volumes,
        units=[u for u in prepared.corpus.units if u.source_unit_id in units],
        paragraphs=[p for p in prepared.corpus.paragraphs if p.source_unit_id in units],
        paratext_paragraphs=prepared.corpus.paratext_paragraphs, coverage=prepared.corpus.coverage)
    with tempfile.TemporaryDirectory(prefix="m7-unaccepted-en-test-") as folder:
        temp = Path(folder)
        targets = temp / "units"
        targets.mkdir()
        for path, after in afters.items():
            (targets / Path(path).name).write_text(json.dumps(after, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="")
        reader = csv.DictReader(io.StringIO(prepared.guard.add("data/alignment/status.tsv").decode("utf-8"), newline=""), delimiter="\t")
        status_rows = [row for row in reader if row["source_unit_id"] in units]
        with (temp / "status.tsv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=reader.fieldnames, delimiter="\t")
            writer.writeheader()
            writer.writerows(status_rows)
        structural = a.p.validate_translation_units(scoped, translation_dir=targets, status_path=temp / "status.tsv",
                          pilot_entry_authorized=True, formal_entry_authorized=True, validation_only=True)
    documents = {unit.source_unit_id: a.p.load_json(a.p.TRANSLATION_DIR / (unit.source_unit_id + ".json"))
                 for unit in prepared.corpus.units}
    for path, after in afters.items():
        documents[Path(path).stem] = after
    metadata = prepared.translation["metadata"]
    metadata_document = a.p.load_json(a.p.METADATA_TRANSLATION_PATH)
    direct = a.p.validate_translation_work_packages(prepared.corpus, prepared.plan, a.p.build_metadata_source(prepared.corpus),
                    prepared.translation, metadata, m5_historical=True, captured_documents=documents,
                    captured_metadata=metadata_document)
    inherited = a.inherited_package_check(prepared.corpus, prepared.plan, prepared.translation, metadata,
                                         documents, metadata_document, bases)
    # Give the existing historical branch the actual different candidate tree,
    # not a fabricated PASS.  The real retained M6 PROJECT chain is still read.
    candidate_entries = copy.deepcopy(a.p._target_tree_entries(prepared.corpus))
    for ref in candidate_entries:
        if ref["path"] in afters:
            encoded = (json.dumps(afters[ref["path"]], ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            ref["sha256"] = a.p.sha256_bytes(encoded)
    candidate_tree = a.p._target_tree_digest(candidate_entries)
    historical = a.p.validate_delivery_approval(a.p.BILINGUAL_EDIT_APPROVAL_PATH,
        entry_authorized=prepared.upstream["dependencies"]["M5"] == "accepted",
        machine_evidence_complete=all(prepared.frozen["machine_facts"].values()), critical_sha256=a.CRITICAL,
        translation_snapshot=candidate_tree, historical_acceptance=True)
    missing = {field: None for field in a.RECEIPT_FIELDS}
    missing["dossier_path"] = None
    try:
        a.verify_approved_en_successor(prepared, delta_ref, missing)
    except a.p.PipelineError as exc:
        missing_chain_refusal = str(exc)
    else:
        raise AssertionError("unaccepted candidate unexpectedly received current literary approval")
    a.need(structural["valid"] and inherited["valid"] and inherited["m6_complete"] and historical["complete"],
           "actual structural/inherited validator probe failed")
    a.need(not direct["valid"] and len(direct["errors"]) == 2
           and all("subject_sha256 does not match" in message for message in direct["errors"])
           and {scope for scope, row in direct["by_scope"].items() if not row["m6_approved"]} == {"TR-V08", "TR-V11"},
           "expected only the two exact unamended M6 subject mismatches: " + json.dumps(direct["errors"]))
    prepared.guard.verify()
    a.require_head(expected_head)
    return {"scope": "technical uninstalled candidate probe; not final QA or literary acceptance",
            "delta_sha256": a.p.sha256_bytes(raw), "targets": sorted(row["target_segment_id"] for row in delta["changes"]),
            "candidate_scoped_structural_qa_valid": structural["valid"],
            "candidate_scoped_source_paragraphs": len(scoped.paragraphs),
            "unamended_current_package_validator_valid": direct["valid"],
            "unamended_current_package_errors": direct["errors"],
            "exact_inherited_package_validator_valid": inherited["valid"],
            "exact_inherited_m6_complete": inherited["m6_complete"],
            "actual_m6_historical_approval_complete_with_changed_candidate_digest": historical["complete"],
            "missing_local_chain_refusal": missing_chain_refusal,
            "current_successor_literary_approved": False, "final_reception_eligible": False,
            "candidate_hash_is_formal_final_hash": False, "formal_files_written": False,
            "historical_archive_replayed": False, "temporary_files_cleaned": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-head", required=True)
    parser.add_argument("--pipeline-sha256", required=True)
    parser.add_argument("--delta-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(probe(args.expected_head, args.pipeline_sha256.upper(), args.delta_sha256.upper()),
                     ensure_ascii=False, indent=2))
