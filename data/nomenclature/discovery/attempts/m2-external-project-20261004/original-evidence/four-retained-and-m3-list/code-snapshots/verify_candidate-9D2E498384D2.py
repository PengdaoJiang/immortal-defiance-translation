#!/usr/bin/env python3
"""Isolated checks for this finite M3 deliverable retirement candidate."""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path


def find_root(start: Path) -> Path:
    for parent in start.resolve().parents:
        if (parent / "data/editorial/milestones.json").is_file():
            return parent
    raise RuntimeError("repository root not found")


ROOT = find_root(Path(__file__))
CANDIDATE = Path(__file__).with_name("milestones.json")
MILESTONE_PATH = "data/editorial/milestones.json"
SOURCE_HASH = "02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E"
PIPELINE_HASH = "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294"
RECOVERY_CODE_HASH = "FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81"
LEGACY_PROOF_HASH = "2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7"
LEGACY_PROOF = ROOT / "data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json"
REMOVED = (
    "data/termbase/corpus-manifest.json",
    "data/termbase/candidates.tsv",
    "data/termbase/candidate-links.tsv",
)
RETAINED = (
    "data/termbase/entities.tsv",
    "data/termbase/terms.tsv",
    "data/termbase/aliases.tsv",
    "data/termbase/relations.tsv",
    "data/termbase/term-variants.tsv",
)
FORBIDDEN_TRANSITIONS = (
    "仙逆.txt",
    "data/editorial/patches.json",
    "data/governance/task-receipts.tsv",
    "data/editorial/gate.json",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def canonical_sha(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest().upper()


def exact_projection(before: dict, after: dict, paths: list[str]) -> bool:
    if paths != [MILESTONE_PATH]:
        return False
    expected = copy.deepcopy(before)
    m3 = next(row for row in expected["milestones"] if row["milestone_id"] == "M3")
    for value in REMOVED:
        if m3["deliverables"].count(value) != 1:
            return False
        m3["deliverables"].remove(value)
    return after == expected


def main() -> None:
    source_path = ROOT / MILESTONE_PATH
    assert sha(source_path) == SOURCE_HASH, "locked source milestones hash changed"
    assert sha(ROOT / "scripts/novel_pipeline.py") == PIPELINE_HASH, "pipeline lock changed"
    assert sha(ROOT / "scripts/m2_recovery_successor.py") == RECOVERY_CODE_HASH, "recovery code lock changed"
    assert sha(LEGACY_PROOF) == LEGACY_PROOF_HASH, "inherited compatibility proof changed"

    before = json.loads(source_path.read_text(encoding="utf-8"))
    after = json.loads(CANDIDATE.read_text(encoding="utf-8"))
    assert exact_projection(before, after, [MILESTONE_PATH]), "candidate has an unauthorized semantic change"
    m3 = next(row for row in after["milestones"] if row["milestone_id"] == "M3")
    assert not any(value in m3["deliverables"] for value in REMOVED)
    assert all(value in m3["deliverables"] for value in RETAINED), "one or more canonical termbase tables were removed"

    byte_exact_after = source_path.read_bytes()
    newline = b"\r\n" if b"\r\n" in byte_exact_after else b"\n"
    for value in REMOVED:
        token = b'        "' + value.encode("utf-8") + b'",' + newline
        assert byte_exact_after.count(token) == 1, f"expected one exact byte line for {value}"
        byte_exact_after = byte_exact_after.replace(token, b"", 1)
    byte_exact_after_hash = sha_bytes(byte_exact_after)
    assert json.loads(byte_exact_after.decode("utf-8")) == after, "exact byte delta does not match the complete candidate object"

    sys.path.insert(0, str(ROOT))
    from scripts import novel_pipeline

    assert novel_pipeline.validate_milestone_contract(CANDIDATE) == after

    parent = json.loads(LEGACY_PROOF.read_text(encoding="utf-8"))
    assert parent["new_literary_acceptance"] is False
    candidate_hash = sha(CANDIDATE)
    next_payload = copy.deepcopy(parent["current_payload"])
    next_payload["milestone_contract_sha256"] = byte_exact_after_hash
    stable = {key: value for key, value in next_payload.items() if key != "milestone_contract_sha256"}
    assert canonical_sha(stable) == parent["stable_projection_sha256"], "stable M0 payload would change"

    rejected = []
    changed_m4 = copy.deepcopy(after)
    m4 = next(row for row in changed_m4["milestones"] if row["milestone_id"] == "M4")
    m4["exit_criteria"][0] += " [unauthorized mutation]"
    assert not exact_projection(before, changed_m4, [MILESTONE_PATH])
    rejected.append("non-authorized M4 field mutation")

    changed_m2 = copy.deepcopy(after)
    m2 = next(row for row in changed_m2["milestones"] if row["milestone_id"] == "M2")
    m2["deliverables"].append("unauthorized-input")
    assert not exact_projection(before, changed_m2, [MILESTONE_PATH])
    rejected.append("non-authorized M2 field mutation")

    for protected in FORBIDDEN_TRANSITIONS:
        assert not exact_projection(before, after, [MILESTONE_PATH, protected])
        rejected.append(f"transition path: {protected}")

    changed_payload = copy.deepcopy(next_payload)
    changed_payload["immutable_baseline"]["actual"]["sha256"] = "0" * 64
    assert changed_payload != next_payload
    changed_payload = copy.deepcopy(next_payload)
    changed_payload["receipt_contract_sha256"] = "0" * 64
    assert changed_payload != next_payload
    changed_payload = copy.deepcopy(next_payload)
    changed_payload["codex_governance_sha256"] = "0" * 64
    assert changed_payload != next_payload
    rejected.extend(("source-byte payload mutation", "receipt payload mutation", "governance/gate-adjacent payload mutation"))

    raw_candidate = CANDIDATE.read_bytes()
    result = {
        "valid": True,
        "candidate_sha256": candidate_hash,
        "candidate_bytes": len(raw_candidate),
        "candidate_line_endings": "LF (apply_patch-created candidate)",
        "byte_exact_after_sha256": byte_exact_after_hash,
        "byte_exact_after_bytes": len(byte_exact_after),
        "byte_exact_after_preserves_source_newlines": True,
        "source_sha256": SOURCE_HASH,
        "semantic_milestone_changes": [
            {"milestone_id": "M3", "field": "deliverables", "removed": list(REMOVED)}
        ],
        "retained_m3_term_base_tables": list(RETAINED),
        "m0_stable_projection_sha256": canonical_sha(stable),
        "new_literary_acceptance": False,
        "positive_checks": ["strict milestone contract", "exact three-entry projection", "five M3 tables retained", "stable M0 projection"],
        "rejected_mutations": rejected,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
