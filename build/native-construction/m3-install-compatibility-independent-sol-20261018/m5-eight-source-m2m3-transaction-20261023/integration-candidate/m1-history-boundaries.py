"""Real signed four-M1 input, targeted precheck rejections, no assembly."""
from pathlib import Path
import copy
import ast
import csv
import io
import json
from prepare_m1_poststate import p, ROOT, PHYSICAL, MATERIAL, COMBINATION, HERE, exact_reads, digest
from candidate_loader import candidate_source

def main():
    witness_path = MATERIAL / "materialization-results.json"
    witness = json.loads(witness_path.read_bytes())
    inputs = (witness_path, COMBINATION.parent / "m5-eight-source-allocation-20261022/patches.append.json",
        ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/candidate-build/zh-critical.txt")
    mapping = {ROOT / logical: (ROOT / ref["path"]).read_bytes() for logical, ref in witness["candidate_ledgers"].items()}
    mapping[ROOT / "data/governance/task-receipts.tsv"] = (PHYSICAL / "proposed-post-M1-registry.tsv").read_bytes()
    results = []
    with exact_reads(mapping):
        config = p.load_config()
        _, _, lines, _ = p.read_and_validate_baseline(config)
        records, _ = p.apply_patches(lines, config)
        corpus = p.segment_corpus(records, lines, config)
        receipts = p.validate_task_receipts()
        assert receipts["valid"], receipts["errors"][:3]
        # Each mutation is only a negative pure-function argument; no receipt
        # file is created and no new chain or acceptance is fabricated.
        prior_id = "RCP-20261011-1002"
        cases = [("historic-P-current-accepted-not-producer-status", prior_id, "status", "accepted"),
            ("historic-P-unresolved-not-producer-status", prior_id, "status", "unresolved"),
            ("historic-P-unknown-status", prior_id, "status", "not-a-status"),
            ("historic-P-wrong-scope", prior_id, "scope_id", "M1-V01-02"),
            ("historic-P-wrong-output-lock", prior_id, "output_sha256", "0" * 64),
            ("historic-P-wrong-input-lock", prior_id, "input_sha256", "0" * 64),
            ("new-actual-A-not-accepted", "RCP-20261023-7609", "status", "stale")]
        for label, rid, field, value in cases:
            bad = copy.deepcopy(receipts)
            bad["by_id"][rid][field] = value
            try:
                p._m1_source_successor_reconstructor(corpus, bad, inputs)
            except p.PipelineError as error:
                results.append(dict(case=label, rejected=True, error=str(error)))
            else:
                raise AssertionError("invalid real-chain argument passed: " + label)
        package = next(value for value in witness["m1_packages"] if value["batch_id"] == "M1-V01-04")
        batch = next(value for value in p.chinese_alignment_batches(corpus) if value["batch_id"] == package["batch_id"])
        raw_rows = (ROOT / package["blank_governance_rows"]["path"]).read_bytes()
        original_rows = {row["scope_id"]: row for row in csv.DictReader(io.StringIO(raw_rows.decode("utf-8-sig")), delimiter="\t")}
        for field, value in (("review_status", "approved"), ("issue_ids", ""), ("source_critical_sha256", "0" * 64)):
            changed = copy.deepcopy(original_rows)
            changed["SU-000047"][field] = value
            errors = p.validate_m1_alignment_batch_artifacts(corpus, batch=batch, rows_by_scope=changed,
                receipts=receipts, producer_receipt_id="RCP-20261023-7602", review_receipt_id="RCP-20261023-7606",
                adjudication_receipt_id="RCP-20261023-7610",
                dossier_path=receipts["by_id"]["RCP-20261023-7602"]["output_path"], subject_sha256=package["subject_sha256"])
            assert errors, "governed repaired record mutation passed: " + field
            results.append(dict(case="accepted-repaired-record-mutation-" + field, rejected=True, errors=errors))
    # Directly evaluate each real function's route-local terminal-set expression.
    # This does not simulate the complete source precheck or grant credentials.
    route_checks = []
    for name in ("validate_chinese_alignment", "assemble_m1_alignment_ledger"):
        function = next(node for node in ast.parse(candidate_source()[1]).body if getattr(node, "name", "") == name)
        assignment = next(node for node in function.body if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "final_statuses" for target in node.targets))
        expression = compile(ast.Expression(assignment.value), "route-local-final-statuses", "eval")
        without = eval(expression, {"CHINESE_REVIEW_FINAL_STATUSES": p.CHINESE_REVIEW_FINAL_STATUSES, "input_reconstructor": None})
        assert without == {"approved", "unresolvable"} and "repaired" not in without
        route_checks.append(dict(function=name, ordinary_no_delta_terminal_statuses=sorted(without), repaired_without_source_precheck_is_not_terminal=True))
    output = dict(real_actual_input=True, post_registry_sha256=digest(mapping[ROOT / "data/governance/task-receipts.tsv"]),
        mutations_are_rejection_arguments_only=True, cases=results, route_checks=route_checks, full_QA_guard_or_assembly=False,
        formal_writes=False, positive_standard_assembly="see m1-poststate-v4/results.json")
    (HERE / "m1-history-boundaries.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(dict(cases=len(results), all_rejected=True)))

if __name__ == "__main__": main()
