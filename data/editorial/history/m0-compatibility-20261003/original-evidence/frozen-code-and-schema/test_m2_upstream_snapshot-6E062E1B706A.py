import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = (
    ROOT / "data/nomenclature/discovery/m2-upstream-contract-producer-ledger.jsonl"
)
SNAPSHOT_RELATIVE = (
    "data/nomenclature/discovery/"
    "m2-pending-upstream-producer-literary-ledger.jsonl"
)
SNAPSHOT = ROOT / SNAPSHOT_RELATIVE
SNAPSHOT_SHA256 = (
    "23CF74679A45E69397C32DEC90EB0112D472E0195843FECBC05398F68D6B9D1C"
)
# This is the producer's acyclic 2026-08-31 snapshot, explicitly locked in
# m2-final-authority-refresh-20260831.producer.md and the mechanical adoption
# dossier. The test checks projection consistency, not literary acceptance.


def canonical_sha256(value: object) -> str:
    raw = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(raw).hexdigest().upper()


class M2UpstreamSnapshotTests(unittest.TestCase):
    def test_pending_rows_use_acyclic_producer_snapshot(self) -> None:
        snapshot_raw = SNAPSHOT.read_bytes()
        self.assertEqual(hashlib.sha256(snapshot_raw).hexdigest().upper(), SNAPSHOT_SHA256)
        snapshot = {
            row["item_id"]: row
            for row in map(json.loads, snapshot_raw.decode("utf-8").splitlines())
        }
        contract = [
            json.loads(line)
            for line in CONTRACT.read_text(encoding="utf-8").splitlines()
        ]
        pending = [row for row in contract if row["source_artifact_path"] == SNAPSHOT_RELATIVE]

        self.assertEqual(len(snapshot), 454)
        self.assertEqual(len(pending), 454)
        self.assertFalse(
            any(
                ".m2-repair-20260828.producer.json" in row["source_artifact_path"]
                for row in contract
            )
        )
        for row in pending:
            source = snapshot[row["item_id"]]
            self.assertEqual(row["source_artifact_sha256"], SNAPSHOT_SHA256)
            self.assertEqual(row["upstream_decision"], source["upstream_decision"])
            legacy_record = {
                "disposition": source["upstream_decision"]["decision"],
                "rationale": source["upstream_decision"]["claim"],
            }
            self.assertEqual(row["source_record_sha256"], canonical_sha256(legacy_record))

        overrides = [row for row in contract if row["depth_override"]]
        self.assertEqual(len(overrides), 5)
        for row in overrides:
            source = snapshot[row["item_id"]]
            self.assertEqual(row["depth_source_path"], SNAPSHOT_RELATIVE)
            self.assertEqual(row["depth_source_sha256"], SNAPSHOT_SHA256)
            self.assertEqual(row["depth_override"], source["depth_override"])
            self.assertTrue(source["depth_rationale"].strip())


if __name__ == "__main__":
    unittest.main()
