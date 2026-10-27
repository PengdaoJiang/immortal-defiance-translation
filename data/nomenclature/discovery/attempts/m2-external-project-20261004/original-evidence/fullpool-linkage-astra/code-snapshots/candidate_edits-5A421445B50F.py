"""Uninstalled, exact-base candidate; load() only builds source in memory."""
import difflib
import hashlib
from pathlib import Path

BASE = Path('./scripts/novel_pipeline.py')
BASE_SHA256 = '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294'
MEMBER_EDIT = (
'''        "name_analysis": [names[key] for key in sorted(member["name_analysis_ids"])],
''',
'''        "name_analysis": [{field: value for field, value in names[key].items()
                           if field != "review_receipt_id"}
                          for key in sorted(member["name_analysis_ids"])],
''')
EDITS = [
('''    warnings: list[str] = []
    receipts = validate_task_receipts(receipt_path)
''', '''    warnings: list[str] = []
    project_row_receipts: list[tuple[str, str, str]] = []
    receipts = validate_task_receipts(receipt_path)
'''),
('''        referenced_paths = {ref["path"] for group in external_screening["groups"] for ref in group["evidence"]}
''', '''        referenced_paths = set()
        for group in external_screening["groups"]:
            direct = {ref["path"] for ref in group["evidence"]}
            # Only a successfully validated inner chain can classify attachments.
            # Per-group subtraction retains any direct use in a different group.
            if group["group_id"] in external_screening["inherited_group_ids"]:
                chain = group["inherited_chain"]
                direct -= {entry["artifact"]["path"] for entry in chain.get("attachments", [])}
                direct |= {chain[role]["artifact"]["path"]
                           for role in ("producer", "counter_review", "adjudication")}
            referenced_paths.update(direct)
'''),
('''            elif current_claim_receipt and row["evidence_receipt_id"].strip():
                membership = item_membership
''', '''            elif (external_route and current_claim_receipt
                  and receipts["by_id"].get(row["evidence_receipt_id"].strip(), {}).get("scope_id") == "PROJECT"):
                selected_groups = [group for group in external_screening["groups"]
                                   if row["claim_id"] in group["required_claim_ids"]]
                if (len(selected_groups) != 1 or not selected_groups[0]["input_ids"]
                        or selected_groups[0]["mode"] not in {"reuse", "new-research"}
                        or row["item_id"] not in selected_groups[0]["item_ids"]):
                    errors.append(f"{prefix}: PROJECT claim lacks exact selected item/input group")
                for message in validate_task_receipt_role(
                    receipts, receipt_id=row["evidence_receipt_id"].strip(),
                    role="producer", stage="M2", scope_id="PROJECT", allowed_statuses={"completed"},
                ):
                    errors.append(f"{prefix}: {message}")
                project_row_receipts.append((prefix, "producer_receipt_id", row["evidence_receipt_id"].strip()))
            elif current_claim_receipt and row["evidence_receipt_id"].strip():
                membership = item_membership
'''),
('''                    if row["review_receipt_id"].strip() and not _m2_inherited_receipt_matches(
                        receipts, row["review_receipt_id"].strip(), membership, role="counter-reviewer"
                    ):
                        errors.append(f"{prefix}: name review receipt is not the inherited counter-review output")
''', '''                    if not row["review_receipt_id"].strip() or not _m2_inherited_receipt_matches(
                        receipts, row["review_receipt_id"].strip(), membership, role="counter-reviewer"
                    ):
                        # A current PROJECT C may actually review the Chinese name
                        # independently of the inherited cultural C. Old DOS labels
                        # and empty receipts confer no such authority.
                        name_errors = validate_task_receipt_role(
                            receipts, receipt_id=row["review_receipt_id"].strip(),
                            role="counter-reviewer", stage="M2", scope_id="PROJECT",
                            allowed_statuses={"completed"},
                        )
                        errors.extend(f"{prefix}: independent Chinese name review: {message}" for message in name_errors)
                        if not name_errors:
                            project_row_receipts.append((prefix, "review_receipt_id", row["review_receipt_id"].strip()))
'''),
('''        chinese_projection.pop("seed_obligations")
        chinese_projection["external_screening"] = {
''', '''        chinese_projection.pop("seed_obligations")
        # PROJECT receipt assignment follows the literary subject lock. Its ID
        # cannot itself alter that subject; retain all claim content/status.
        for claim in chinese_projection["chinese_origins"]:
            claim.pop("evidence_receipt_id", None)
        chinese_projection["external_screening"] = {
'''),
('''    english_projection_sha256 = canonical_payload_sha256(english_projection)
    return {
''', '''    english_projection_sha256 = canonical_payload_sha256(english_projection)
    if project_row_receipts:
        # Resolve the existing PROJECT contract, without requiring a captured
        # snapshot (capture occurs only after this validation succeeds).
        project_report = {
            "acceptance_profile": M2_EXTERNAL_PROFILE, "external_screening": external_screening,
            "chinese_projection_sha256": chinese_projection_sha256, "item_count": len(item_owners),
        }
        document = m2_nomenclature_snapshot_document(project_report, critical_sha256)
        resolved = resolve_accepted_receipt_scope(
            receipts, stage="M2", scope_id="PROJECT", subject_sha256=governed_subject_sha256(document),
        )
        errors.extend(f"M2 current PROJECT row linkage: {message}" for message in resolved["errors"])
        if resolved["valid"]:
            adjudication = receipts["by_id"][resolved["adjudication_receipt_id"]]
            review = receipts["by_id"][adjudication["review_of_receipt_id"]]
            producer = receipts["by_id"][review["review_of_receipt_id"]]
            document.update(producer_receipt_id=producer["receipt_id"], review_receipt_id=review["receipt_id"],
                            adjudication_receipt_id=adjudication["receipt_id"], dossier_path=producer["output_path"])
            for prefix, field, receipt_id in project_row_receipts:
                if receipt_id != document[field]:
                    errors.append(f"{prefix}: row receipt is not the current accepted PROJECT {field}")
            errors.extend(validate_m2_external_project_artifacts(project_report, receipts, document))
        if errors:
            chinese_complete = english_complete = False
    return {
'''),
]

def load():
    raw = BASE.read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE_SHA256, 'frozen pipeline changed'
    source = raw.decode('utf-8').replace('\r\n','\n')
    # The first edit is confined to validate_nomenclature, even if other validators
    # happen to have the same initialization lines.
    start = source.index('def validate_nomenclature(')
    end = source.index('\ndef nomenclature_markdown(', start)
    chunk = source[start:end]
    for before, after in EDITS:
        assert chunk.count(before) == 1, ('exact replacement count', before[:100], chunk.count(before))
        chunk = chunk.replace(before, after, 1)
    source = source[:start] + chunk + source[end:]
    assert source.count(MEMBER_EDIT[0]) == 1
    return source.replace(*MEMBER_EDIT, 1)

if __name__ == '__main__':
    original = BASE.read_text(encoding='utf-8')
    print(''.join(difflib.unified_diff(original.splitlines(True), load().splitlines(True), fromfile='a/scripts/novel_pipeline.py', tofile='b/scripts/novel_pipeline.py')), end='')
