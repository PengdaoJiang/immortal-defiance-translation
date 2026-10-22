"""Reproducible identity/difference census. Never decides literary acceptance.

The historical and refreshed reviews remain untouched. Exact field equality
only identifies an inheritance candidate; it is not a finding that anyone read
the text or that their reasoning is adequate. Outputs are generated in build/.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DISCOVERY = ROOT / "data/nomenclature/discovery"
BATCHES = ROOT / "data/nomenclature/batches"
OUTPUT = ROOT / "build/staging/r1-review-evidence-census-20260919"


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def canonical(value) -> str:
    return digest(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def census():
    locks = {}
    cache = {}

    def load(path: Path, kind="json"):
        if path not in cache:
            raw = path.read_bytes()
            locks[path.relative_to(ROOT).as_posix()] = {"sha256": digest(raw), "length": len(raw)}
            text = raw.decode("utf-8-sig")
            cache[path] = ([json.loads(line) for line in text.splitlines() if line.strip()] if kind == "jsonl"
                           else list(csv.DictReader(text.splitlines(), delimiter="\t")) if kind == "tsv"
                           else json.loads(text))
        return cache[path]

    formal = load(ROOT / "data/nomenclature/n0-inventory-coverage.tsv", "tsv")
    formal_by_id = {row["scope_id"]: row for row in formal}
    dossiers = load(ROOT / "data/nomenclature/dossiers.tsv", "tsv")
    accepted_dossiers = {row["item_id"]: row for row in dossiers if row["stage"] == "M2" and row["status"] == "accepted"}
    registry = {row["receipt_id"]: row for row in load(ROOT / "data/governance/task-receipts.tsv", "tsv")}

    def registered_predecessor(batch, records_key, key, identity):
        # Formal tables contain the documented accidental prewrite. They are
        # lookup hints, not authority for an unregistered repair's own history.
        for producer in reversed(list(registry.values())):
            if producer["stage"] != "M2" or producer["scope_id"] != batch or producer["role"] != "producer":
                continue
            path = ROOT / producer["output_path"]
            if not path.is_file() or path.suffix != ".json":
                continue
            document = load(path)
            if not any(row.get(key) == identity for row in document.get(records_key, [])):
                continue
            reviews = [r for r in registry.values() if r["review_of_receipt_id"] == producer["receipt_id"]]
            review = reviews[0] if len(reviews) == 1 else None
            decisions = [r for r in registry.values() if review and r["review_of_receipt_id"] == review["receipt_id"]]
            adjudicator = decisions[0] if len(decisions) == 1 else None
            return producer, review, adjudicator
        return None

    families = {
        "N0": ("scope_id", "scope_records", "scope_reviews", "m2-n0-final-producer-literary-ledger.jsonl", "m2-n0-final-counter-review-literary-ledger.jsonl"),
        "N1": ("item_id", "item_records", "item_reviews", "m2-n1-final-producer-literary-ledger.jsonl", "m2-n1-final-counter-review-literary-ledger.jsonl"),
        "retirement": ("item_id", None, None, "m2-final-producer-retirement-literary-ledger.jsonl", "m2-final-counter-retirement-literary-ledger.jsonl"),
    }
    results = []
    for family, (key, records_key, reviews_key, prod_name, counter_name) in families.items():
        producers = load(DISCOVERY / prod_name, "jsonl")
        reviews = load(DISCOVERY / counter_name, "jsonl")
        counters = {row[key]: row for row in reviews}
        if len({row[key] for row in producers}) != len(producers) or len(counters) != len(reviews):
            raise ValueError(f"duplicate {family} identity")
        if {row[key] for row in producers} != set(counters):
            raise ValueError(f"{family} producer/counter census differs")
        for row in producers:
            identity = row[key]
            batch = row.get("batch_id", row.get("governing_batch_id"))
            review = counters[identity]
            item = {
                "family": family, "identity": identity, "batch_id": batch,
                "producer_ledger": (DISCOVERY / prod_name).relative_to(ROOT).as_posix(),
                "producer_record_sha256": canonical(row),
                "refreshed_counter_ledger": (DISCOVERY / counter_name).relative_to(ROOT).as_posix(),
                "refreshed_counter_record_sha256": canonical(review),
                "refreshed_record_binding_matches": review.get("producer_record_sha256", review.get("proposal_sha256")) == canonical(row),
                "literary_disposition": "not-determined-by-this-program",
                "earlier_record": None,
            }
            if records_key:
                current_path = BATCHES / f"{batch}.m2-repair-20260828.producer.json"
                current = load(current_path)
                matches = [r for r in current[records_key] if r[key] == identity]
                if len(matches) != 1:
                    raise ValueError(f"current membership differs: {family} {identity}")
                record = matches[0]
                item["current_package"] = current_path.relative_to(ROOT).as_posix()
                item["current_package_record_sha256"] = canonical(record)
                item["refreshed_record_binding_matches"] = review.get("producer_record_sha256") == canonical(record)
                item["refreshed_record_binding_target"] = "current-package-record"
                # Also lock the suspect published counter, without endorsing it.
                load(BATCHES / f"{batch}.m2-repair-20260828.counter-review.json")
                historical = formal_by_id.get(identity) if family == "N0" else accepted_dossiers.get(identity)
                previous_path = BATCHES / f"{batch}.producer.json"
                previous_counter_path = BATCHES / f"{batch}.counter-review.json"
                if historical:
                    item["formal_table_reference"] = {
                        "dossier_path": historical["dossier_path"],
                        "is_self_reference": historical["dossier_path"] == current_path.relative_to(ROOT).as_posix(),
                        "receipts_all_registered": all(historical[field] in registry for field in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")),
                    }
                chain = registered_predecessor(batch, records_key, key, identity)
                if chain:
                    previous_path = ROOT / chain[0]["output_path"]
                    if chain[1]:
                        previous_counter_path = ROOT / chain[1]["output_path"]
                    item["historical_chain"] = [
                        {"receipt_id": receipt["receipt_id"], "registry_row": receipt} if receipt else None
                        for receipt in chain
                    ]
                if previous_path.is_file():
                    previous = load(previous_path)
                    earlier = [r for r in previous[records_key] if r[key] == identity]
                    if len(earlier) > 1:
                        raise ValueError(f"duplicate earlier identity: {identity}")
                    if earlier:
                        old = earlier[0]
                        ignored = {key, "item_subject_sha256", "scope_subject_sha256"}
                        fields = sorted((set(old) | set(record)) - ignored)
                        changed = [field for field in fields if old.get(field) != record.get(field)]
                        item["earlier_record"] = {
                            "path": previous_path.relative_to(ROOT).as_posix(),
                            "registered_producer_bytes_match": bool(chain and chain[0]["output_sha256"] == locks[previous_path.relative_to(ROOT).as_posix()]["sha256"]),
                            "record_sha256": canonical(old),
                            "changed_payload_fields": changed,
                            "exact_payload_continuity": not changed,
                        }
                        if previous_counter_path.is_file():
                            old_review = load(previous_counter_path)
                            relevant = [r for r in old_review[reviews_key] if r[key] == identity]
                            item["earlier_record"]["counter"] = {
                                "path": previous_counter_path.relative_to(ROOT).as_posix(),
                                "locks_earlier_producer_bytes": old_review.get("producer_output_sha256") == locks[previous_path.relative_to(ROOT).as_posix()]["sha256"],
                                "record_sha256": canonical(relevant[0]) if len(relevant) == 1 else None,
                            }
                item["difference_route"] = ("no-earlier-record-in-same-package" if not item["earlier_record"]
                                            else "payload-fields-changed" if item["earlier_record"]["changed_payload_fields"]
                                            else "exact-payload-inheritance-candidate")
            else:
                item["difference_route"] = "retirement-needs-substantive-chain-review"
            item["priority_review"] = (
                "r1-20260919-n0-v06-07.counter-review.md" if family == "N0" and "SU-000530" <= identity <= "SU-000541"
                else "r1-20260919-n0-v11-14-v12-09.counter-review.md" if family == "N0" and ("SU-001760" <= identity <= "SU-001771" or "SU-001881" <= identity <= "SU-001892")
                else "r1-20260919-n1-seven.counter-review.md" if family == "N1" and identity in {"NOM-000752", "NOM-000929", "NOM-001111", "NOM-001456", "NOM-001500", "NOM-001502", "NOM-003004"}
                else None
            )
            if item["priority_review"]:
                path = DISCOVERY / item["priority_review"]
                raw = path.read_bytes()
                locks[path.relative_to(ROOT).as_posix()] = {"sha256": digest(raw), "length": len(raw)}
            results.append(item)

    repair_scopes = {r["identity"] for r in results if r["family"] == "N0"}
    for row in formal:
        if row["scope_id"] not in repair_scopes:
            results.append({
                "family": "N0-outside-repair-ledger", "identity": row["scope_id"],
                "batch_id": row["review_batch_id"], "formal_row_sha256": canonical(row),
                "dossier_path": row["dossier_path"],
                "difference_route": "formal-inheritance-not-yet-examined",
                "literary_disposition": "not-determined-by-this-program",
            })
    summary = {
        "schema_version": 1,
        "literary_acceptance": False,
        "limitations": "Field equality and hash binding are not evidence of literary sufficiency or actual reading. Same-package absence is not proof that no historical evidence exists elsewhere.",
        "record_count": len(results),
        "family_counts": dict(Counter(row["family"] for row in results)),
        "difference_routes": dict(Counter(f"{row['family']}:{row['difference_route']}" for row in results)),
        "changed_field_counts": dict(Counter(f"{row['family']}:{field}" for row in results for field in (row.get("earlier_record") or {}).get("changed_payload_fields", []))),
        "priority_review_record_count": sum(bool(row.get("priority_review")) for row in results),
        "formal_table_self_references": sum(row.get("formal_table_reference", {}).get("is_self_reference", False) for row in results),
        "input_locks": dict(sorted(locks.items())),
    }
    return results, summary


def main():
    rows, summary = census()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    raw = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows).encode("utf-8")
    (OUTPUT / "records.jsonl").write_bytes(raw)
    summary["records_sha256"] = digest(raw)
    (OUTPUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "input_locks"}, ensure_ascii=False, indent=2))
    print(f"input_files={len(summary['input_locks'])}; output={OUTPUT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
