"""Focused real receipt/lock/byte preflight. Never installs or writes files."""
import argparse
import csv
import io
import json
from pathlib import Path

import write_steps as w


def preflight(delta_ref, receipt_ref, a_ref, producer_lock_path, counter_lock_path, *, source_and_compose=False):
    guard = w.a.bounded.ReadGuard(w.p)
    guard.record_units()
    registry_before = guard.add(w.REGISTRY)
    raw = guard.add_ref(delta_ref)
    delta = w.a.document(raw)
    rows = list(csv.DictReader(io.StringIO(guard.add_ref(receipt_ref).decode("utf-8"), newline=""), delimiter="\t"))
    by_role = {row["role"]: row for row in rows}
    w.a.need(set(by_role) == {"producer", "counter-reviewer", "adjudicator"} and len(rows) == 3, "exact actual three-role candidate required")
    binding = dict(zip(w.a.RECEIPT_FIELDS, (by_role[role]["receipt_id"] for role in ("producer", "counter-reviewer", "adjudicator"))))
    binding["dossier_path"] = by_role["producer"]["output_path"]
    _, report, chain = w.receipt_payload(guard, receipt_ref, binding, stage="M7", scope="PROJECT", subject=w.p.sha256_bytes(raw))
    final = w.a.document(guard.add_ref(a_ref))
    lock_refs = {"adjudicator": {**a_ref, "bytes": len(guard.add_ref(a_ref))}}
    for role, path, key in (("producer", producer_lock_path, "producer_lock_sha256"),
                            ("counter-reviewer", counter_lock_path, "counter_lock_sha256")):
        source = guard.add(path, final[key])
        lock_refs[role] = {"path": path, "sha256": final[key], "bytes": len(source)}
    w.bind_literary_locks(guard, lock_refs, report, binding, w.p.sha256_bytes(raw))
    afters = {}
    for change in delta["changes"]:
        base = w.a.document(guard.add(change["path"], change["base_file_sha256"]))
        afters[change["path"]] = w.a.apply_content_changes(base, [{"op": "replace", "pointer": change["pointer"],
                       "before_present": True, "before": change["before"], "after_present": True, "after": change["after"]}])
    payloads = w.exact_en_payloads(guard, delta, afters)
    source_check = "not rerun here; execute_request requires the complete exact source and post-install scoped QA"
    composition_facts = None
    if source_and_compose:
        corpus = w.a.load_corpus(guard)
        snapshot = w.a.document(guard.add("data/editorial/m6-bilingual-approved-snapshot.json", w.a.FIXED["data/editorial/m6-bilingual-approved-snapshot.json"]))
        guard.add("data/editorial/history/M6-bilingual-approved.zip", w.a.FIXED["data/editorial/history/M6-bilingual-approved.zip"])
        composed = w.a.compose_en_deltas(guard, corpus, snapshot, [delta_ref])
        w.a.need(composed.raw_afters == payloads, "generic composition differs from the exact actual byte-preserving candidate")
        w.en_receipt_groups(guard, [{"delta": delta_ref, "receipt_candidate": receipt_ref,
                                      "receipts": binding, "role_locks": lock_refs}])
        source_check = "complete exact retained corpus and every selected actual source paragraph/line/hash validated; no source re-admission or historical QA replay"
        composition_facts = {"source_units": len(corpus.units), "source_paragraphs": len(corpus.paragraphs),
                             "exact_composed_target_tree_sha256": composed.tree, "actual_generic_receipt_group_merge_preflight": True}
    guard.verify()
    w.a.need(guard.add(w.REGISTRY) == registry_before, "formal registry changed during read-only preflight")
    return {"scope": "focused actual receipt/freeze/byte preflight; not installation or final QA",
            "actual_chain_valid": chain["valid"], "actual_chain_accepted": chain["receipt_chain_accepted"],
            "receipt_binding": binding, "role_locks": lock_refs,
            "exact_byte_preserving_after_payloads": [{"path": path, "bytes": len(value), "sha256": w.p.sha256_bytes(value)} for path, value in sorted(payloads.items())],
            "source_anchor_validation": source_check, "actual_generic_composition": composition_facts,
            "formal_registry_unchanged_sha256": w.p.sha256_bytes(registry_before),
            "formal_files_written": False, "MASTER_accepted": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("delta", "delta-sha256", "receipts", "receipts-sha256", "a-lock", "a-lock-sha256", "producer-lock", "counter-lock"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--source-and-compose", action="store_true")
    args = parser.parse_args()
    print(json.dumps(preflight({"path": args.delta, "sha256": args.delta_sha256.upper()},
        {"path": args.receipts, "sha256": args.receipts_sha256.upper()},
        {"path": args.a_lock, "sha256": args.a_lock_sha256.upper()}, args.producer_lock, args.counter_lock,
        source_and_compose=args.source_and_compose),
        ensure_ascii=False, indent=2))
