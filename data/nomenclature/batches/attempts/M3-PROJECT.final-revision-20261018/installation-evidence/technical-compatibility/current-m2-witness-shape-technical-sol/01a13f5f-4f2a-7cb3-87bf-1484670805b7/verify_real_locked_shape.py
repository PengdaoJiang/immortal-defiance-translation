"""Read-only, narrow replay of the frozen real P locks, not a PROJECT guard.

No registry file is written. Three exact frozen registry rows are streamed to
the real governance validator; its valid result is computed, never supplied.
Only the snapshot path is redirected to a disposable fixture built from the
frozen subject payload. ROOT remains the repository, so real locked bytes are
read at their exact declared paths. This does not certify the other 3399 rows.
"""
import copy
import csv
import importlib.util
import io
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
sys.path.insert(0, str(JOB / "candidate"))
from scripts import novel_pipeline as p

V2 = "build/native-construction/m3-final-combination-astra-20261013/canglong-2146-m2-final-binding-v2/"
REGISTRY = "build/native-construction/m3-final-combination-astra-20261013/canglong-2146-m2-install-ready-v3/candidate-root/task-receipts.tsv"
P_PATH = "data/nomenclature/discovery/m2-canglong-2146-successor-20261015.producer.json"
C_PATH = "data/nomenclature/discovery/attempts/m2-canglong-2146-successor-20261015-counter/counter-review.json"
A_PATH = "data/nomenclature/discovery/attempts/m2-canglong-2146-successor-20261015-adjudication/adjudication.json"
EXPECTED = {
    P_PATH: "15DA598EF6BAD6B3043761E7ECD0DB3A64AE9AAD9F23A522F25FC858E12D367B",
    C_PATH: "DB2497FB41010C816A27E995903AD4F5E789D86014331914405B32897B4652A6",
    A_PATH: "2597E754C0A3F4E11D6D0A932054CA56193390D5A32A45F39CB50E510EC7D61E",
    REGISTRY: "C942B241984E5C8436AE81018B23C7DF5F92DEEB37C626EA558E606EB6616444",
    V2 + "PROJECT-input-manifest.json": "68C9A6883305B8374732A4F721707210DB293DE3E0D536CE4DC4D0BDEDE821BB",
    V2 + "output-locks.json": "A6FEACA7B0729D3A16CC34436E61A6C55C5CEBCC2846A7C7A2668050820FC1C1",
    V2 + "candidate-root/nomenclature/name-analysis.tsv": "FC9F0D4FA28A475E596C356014B32ABC83DCB6200359527F5108117995B68560",
    V2 + "PROJECT-subject-payload.json": "7199FA548E0E7BD8894486F2701823D5935E0ED348DFBD0F19DC58F81509C1B1",
}


class ReadOnlyReceiptSlice:
    """File-like read view of exact selected lines; no validity is fabricated."""
    def __init__(self, source, content):
        self.source, self.content = source, content
        self.name = source.name + "[exact-three-row-read-view]"

    def open(self, mode, **kwargs):
        assert mode == "r"
        return io.StringIO(self.content)

    def resolve(self):
        return self.source.resolve()


def main():
    inputs = []
    for relative, expected in EXPECTED.items():
        data = (REPO / relative).read_bytes()
        actual = p.sha256_bytes(data)
        assert actual == expected, (relative, actual)
        inputs.append({"path": relative, "sha256": actual, "bytes": len(data)})
    producer = p.load_json(REPO / P_PATH)
    subject_payload = p.load_json(REPO / (V2 + "PROJECT-subject-payload.json"))
    ids = ["RCP-20261015-7004", "RCP-20261015-7005", "RCP-20261015-7006"]
    raw_lines = (REPO / REGISTRY).read_text(encoding="utf-8").splitlines(keepends=True)
    selected = [raw_lines[0]] + [line for line in raw_lines[1:] if line.split("\t", 1)[0] in ids]
    assert len(raw_lines) - 1 == 3402 and len(selected) == 4
    receipt_view = ReadOnlyReceiptSlice(REPO / REGISTRY, "".join(selected))
    with mock.patch.object(p, "ROOT", REPO):
        receipts = p.validate_task_receipts(receipt_view)
    assert receipts["valid"], receipts["errors"]
    assert receipts["receipt_count"] == 3 and receipts["accepted_chains"] == 1
    snapshot = {**subject_payload, "status": "captured", "producer_receipt_id": ids[0],
        "review_receipt_id": ids[1], "adjudication_receipt_id": ids[2], "dossier_path": P_PATH}
    assert p.governed_subject_sha256(snapshot) == producer["subject_sha256"]
    name_path = REPO / (V2 + "candidate-root/nomenclature/name-analysis.tsv")
    historical = p._read_exact_tsv_rows(name_path, p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], label="real frozen NAME")
    current = copy.deepcopy(historical)
    selected_row = next(row for row in current if row["status"] in {"proposed", "reviewed"})
    selected_row.update(pinyin_form="Synthetic technical probe", recommended_strategy="pinyin", status="approved",
                        review_receipt_id="RCP-20261013-9999")
    before = copy.deepcopy(current)
    with tempfile.TemporaryDirectory(prefix="real-locked-shape-", dir=JOB) as temp:
        snapshot_path = Path(temp) / "subject-derived-snapshot.json"
        snapshot_path.write_text(json.dumps(snapshot, ensure_ascii=False) + "\n", encoding="utf-8")
        with mock.patch.multiple(p, ROOT=REPO, M2_NOMENCLATURE_SNAPSHOT_PATH=snapshot_path):
            view = p._m2_external_accepted_name_view(current, snapshot_path=snapshot_path, receipts=receipts)
        for actual, expected in zip(view, historical, strict=True):
            self_english = {key: actual[key] for key in ("pinyin_form", "recommended_strategy", "status")}
            assert self_english == {key: expected[key] for key in self_english}
            assert all(actual[key] == expected[key] for key in expected if key != "review_receipt_id")
        assert current == before
        baseline = REPO / "build/native-construction/root-m3-technical-combined-review-20261013/candidate/scripts/novel_pipeline.py"
        spec = importlib.util.spec_from_file_location("frozen_fbe_pipeline", baseline)
        old = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = old
        spec.loader.exec_module(old)
        try:
            with mock.patch.multiple(old, ROOT=REPO, M2_NOMENCLATURE_SNAPSHOT_PATH=snapshot_path):
                old._m2_external_accepted_name_view(current, snapshot_path=snapshot_path, receipts=receipts)
        except AttributeError as exc:
            old_failure = str(exc)
        else:
            raise AssertionError("The frozen FBE failure was not reproduced")
    for entry in inputs:
        assert p.sha256_bytes((REPO / entry["path"]).read_bytes()) == entry["sha256"]
    result = {"scope": "Frozen real new-P lock structure and exact three-row accepted chain only",
        "whole_project_guard_run": False, "formal_snapshot_used": False, "registry_file_written": False,
        "full_registry_validated": False, "real_registry_rows_validated": 3,
        "real_registry_total_rows": 3402, "receipt_validator_valid": receipts["valid"],
        "receipt_errors": receipts["errors"], "name_rows_checked": len(view),
        "subject_sha256": producer["subject_sha256"], "chinese_projection_sha256": producer["chinese_projection_sha256"],
        "frozen_FBE_error_reproduced": old_failure, "candidate_helper_passed": True,
        "current_m3_cells_unmodified": current == before, "inputs_unchanged_after": True, "inputs": inputs}
    (JOB / "real-locked-shape-observation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "inputs"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
