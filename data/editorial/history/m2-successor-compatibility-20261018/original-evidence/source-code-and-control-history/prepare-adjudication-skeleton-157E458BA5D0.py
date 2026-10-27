"""Prepare unsigned structural references requested by the real M2 adjudicator.

This does not adjudicate, issue receipts, change candidates, or install files.
The real adjudicator must supply every disposition and confirm its own output.
"""
from pathlib import Path
import copy
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline

C_PATH = "data/nomenclature/discovery/attempts/m2-ketu-successor-20261018/counter-review.json"
C_HASH = "307C15C735411D772A7129A7BCCCF7726F20F17477C68EA8484D23692041D326"
P_PATH = "data/nomenclature/discovery/attempts/m2-ketu-successor-20261018/producer.json"
P_HASH = "6F656BB2708A0FCEF7547397FF58DA4D957FF4ADBD648BFAB9B7F439A7BA101B"
OUT = Path(__file__).parent / "M2-PROJECT-unsigned-adjudication-skeleton.json"

if OUT.exists():
    raise SystemExit("Refusing to overwrite the unsigned skeleton")
for relative, expected in ((C_PATH, C_HASH), (P_PATH, P_HASH)):
    if pipeline.sha256_bytes((ROOT / relative).read_bytes()) != expected:
        raise SystemExit(f"Locked input drift: {relative}")
c = pipeline.load_json(ROOT / C_PATH)
if len(c["group_reviews"]) != 1566 or len(c["governance_119"]["rows"]) != 119:
    raise SystemExit("Unexpected locked C scope")
groups = []
for i, row in enumerate(c["group_reviews"]):
    groups.append({
        "group_id": row["group_id"],
        "record_sha256": row["record_sha256"],
        "checked_input_ids": copy.deepcopy(row["checked_input_ids"]),
        "disposition": "", "reason": "",
        "current_counter_review": {"path": C_PATH, "sha256": C_HASH,
                                   "pointer": f"/group_reviews/{i}"},
        "inheritance_map": copy.deepcopy(row["inheritance_map"]),
        "prior_adjudication": copy.deepcopy(row["prior_adjudication"]),
    })
rows = []
for i, row in enumerate(c["governance_119"]["rows"]):
    result = {key: copy.deepcopy(row[key]) for key in (
        "id", "item_id", "table", "index", "field", "before_receipt", "after_receipt",
        "complete_before_after", "prior_adjudication")}
    result.update(disposition="", reason="", current_counter_review={
        "path": C_PATH, "sha256": C_HASH, "pointer": f"/governance_119/rows/{i}"})
    rows.append(result)
document = {
    "schema_version": 2, "stage": "M2", "scope_id": "PROJECT",
    "task_id": "", "role": "adjudicator", "context_policy": "", "created_at": "",
    "status": "", "overall_disposition": "", "reason": "",
    "subject_sha256": c["subject_sha256"], "review_output_sha256": C_HASH,
    "locked_producer": {"path": P_PATH, "sha256": P_HASH},
    "locked_counter_review": {"path": C_PATH, "sha256": C_HASH},
    "mechanical_preparation": {
        "prepared_by": "/root", "not_an_adjudication": True,
        "note": "Unsigned references only. All literary dispositions, reasons, identity and time remain blank for the real adjudicator. No acceptance or receipt is conferred.",
        "script_path": Path(__file__).relative_to(ROOT).as_posix(),
    },
    "group_adjudications": groups,
    "governance_119_adjudication": {"disposition": "", "reason": "", "rows": rows},
}
pipeline.write_json(OUT, document)
print(OUT.relative_to(ROOT).as_posix())
print(pipeline.sha256_bytes(OUT.read_bytes()))
