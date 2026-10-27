"""Finish the specific retained-input mapping in a timed-out mechanical draft.

The failed job remains failed and unchanged. No literary chain is reassigned.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "build/cli-construction/resume-m2-middle391-payload-20261004-e/job-01/build_payload.py"
DIGEST = "AEE9F930ADB80C6A92741B74EB385CCD7787BCFD7DA3975560BD372468598FA8"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out = (ROOT / args.out).resolve()
    if not out.is_relative_to(ROOT / "build") or out.exists():
        raise ValueError("Use a fresh generated build directory")
    raw = SCRIPT.read_bytes()
    if hashlib.sha256(raw).hexdigest().upper() != DIGEST:
        raise ValueError("Timed-out helper draft changed")
    source = raw.decode("utf-8")
    old = 'owner_by_id = {row["item_id"]: row for row in current_items if row["research_status"] != "deprecated"}'
    new = 'owner_by_id = {row["item_id"]: row for row in current_items}'
    if source.count(old) != 1:
        raise ValueError("Specific erroneous inventory filter is not unique")
    namespace = {"__file__": str(SCRIPT), "__name__": "m391_recovered_mapping"}
    exec(compile(source.replace(old, new), str(SCRIPT), "exec"), namespace)
    # These identities are in the original locked A/C, but the mechanical map
    # omitted the redundant task_id field. Do not write them back to that map.
    reviewers = {
        "talisman-banner": "01a1032f-f805-7313-8252-454dd4a18938",
        "incense-oath": "01a1032f-f805-76c3-bea1-c9d3e6e2d41d",
        "yinyang-elements": "01a10334-ef84-7023-8935-8e24446c84aa",
        "buddhist-stages": "01a1030c-1964-72d3-abdb-a9fe0229e87f",
        "four-beasts": "01a102e7-a110-7860-a204-5957482d4466",
    }
    original_read = namespace["read_json"]
    def read_map(path):
        document = original_read(path)
        if path == namespace["MAP_FIVE"]:
            for batch, task in reviewers.items():
                row = document["locks"][batch]
                text = (ROOT / row["adjudication"]["path"]).read_text(encoding="utf-8")
                if task not in text:
                    raise ValueError("Original A does not identify the actual C")
                row["counter_review"]["task_id"] = task
                row["adjudication"]["task_id"] = "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"
        return document
    namespace["read_json"] = read_map
    producer = namespace["PRODUCERS"]["four-beasts-tp"]
    correct_hash = "271B7619CCE401BAC9F8932AC717004FA8AB9E1D6DBB6FCFCBB29A579D99DE7F"
    if hashlib.sha256((ROOT / producer[0]).read_bytes()).hexdigest().upper() != correct_hash:
        raise ValueError("Actual four-beasts TP producer lock drifted")
    namespace["PRODUCERS"]["four-beasts-tp"] = (*producer[:2], correct_hash)
    out.mkdir(parents=True)
    namespace["JOB"] = out
    namespace["PAYLOAD"] = out / "payload"
    evidence = {
        "failed_task_id": "01a10472-95da-7f70-8438-f8b0ee72542c",
        "failed_job_unchanged": True, "original_script": str(SCRIPT.relative_to(ROOT)), "sha256": DIGEST,
        "change": "Retain all existing inventory owners in the mapping input, including already-deprecated NOM-001189 and NOM-001199. Their status, identity and cultural conclusions do not change.",
        "before": old, "after": new, "new_literary_acceptance": False,
        "map_task_ids_from_original_A": reviewers,
        "four_beasts_P_hash_typo_corrected_to_original_A": {"before": producer[2], "after": correct_hash},
    }
    (out / "recovery.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    try:
        namespace["main"]()
    except Exception as exc:
        trace = exc.__traceback__
        while trace:
            if trace.tb_frame.f_code.co_name == "build":
                local = trace.tb_frame.f_locals
                print(json.dumps({key: local.get(key) for key in ("item_id", "batch", "selected_keys", "positive_specs")}, ensure_ascii=False))
            trace = trace.tb_next
        raise


if __name__ == "__main__":
    main()
