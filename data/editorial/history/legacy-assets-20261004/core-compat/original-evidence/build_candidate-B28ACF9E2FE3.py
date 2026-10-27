"""Rebuild the seven adjudicated text/JSON edits as job-local byte witnesses."""
from __future__ import annotations

import copy
import hashlib
import json
import re
from pathlib import Path


JOB = Path(__file__).resolve().parents[1]
ROOT = JOB.parents[3]
CANDIDATE = JOB / "candidate"

ARTIFACTS = {
    "A": ("build/cli-construction/legacy-A-jisi-counter-20261004-a/job-01/corrected-edits.json",
          "01824C06749A98DBFE0F3B525459B3DE3FFF6DB42DE47257A77CF5BEEF0C61FA"),
    "B": ("build/cli-construction/legacy-assets-B-counter-20261004-a/job-01/corrected-edits.json",
          "2696919C2244BE4FDF963DE696D6018E5FCDA142694EE23BCF28252C05BE7B3C"),
    "H": ("build/cli-construction/legacy-assets-H-counter-20261004-a/job-01/corrected-edits.json",
          "A339B783E17C859DE313454449C483208677C21716B928CF1456A371C88E8EA1"),
}
ADJUDICATIONS = {
    "A": "data/governance/incidents/legacy-assets-A-20261004.adjudication.md",
    "B": "data/governance/incidents/legacy-assets-B-20261004.adjudication.md",
    "H": "data/governance/incidents/legacy-assets-H-20261004.adjudication.md",
}
INPUT_HASHES = {
    "AGENTS.md": "628ABD831B83B236DC84E54F94244D55B75E656C85B1A5C4D3C3910DE49CBA48",
    "docs/editorial/codex-governance.md": "6C95D5EFD5368E1D7A50548F227FA3E40F84B26B9975CACFACD7565CB44D9242",
    "data/editorial/milestones.json": "03DDB6FC687453802C1C2180253EAE58F3D26EB42C10B9DAA2B5B9CC2DC32E56",
}
PREDECESSOR = {
    "path": "data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json",
    "sha256": "6625A7810B50E6BB4AA2FECB789DC8826AA6B67D27A65BBBF30C8E6B9CA846A1",
}


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def canonical_digest(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return digest(raw)


def read_artifact(group: str) -> tuple[dict, str]:
    rel, expected = ARTIFACTS[group]
    raw = (ROOT / rel).read_bytes()
    if digest(raw) != expected:
        raise ValueError(f"locked {group} corrected-edits artifact drifted")
    return json.loads(raw.decode("utf-8")), rel


def replace_heading_range(text: str, edit: dict) -> str:
    loc = edit["locator"]
    start_marker = loc["replace_entire_heading_range_start"]
    stop_marker = loc["stop_before_heading"]
    if text.count(start_marker) != 1 or text.count(stop_marker) != 1:
        raise ValueError(f"{edit['id']} heading anchor is not unique")
    start, stop = text.index(start_marker), text.index(stop_marker)
    old = text[start:stop]
    if digest(old.encode("utf-8")) != edit["old_range_sha256"]:
        raise ValueError(f"{edit['id']} exact old range hash differs")
    return text[:start] + edit["new_text"] + "\n\n" + text[stop:]


def apply_agency_edits(raw: bytes, edits: list[dict]) -> bytes:
    text = raw.decode("utf-8")
    if "\r\n" in text:
        raise ValueError("AGENTS input line endings differ from the reviewed LF snapshot")
    for edit in edits:
        text = replace_heading_range(text, edit)
    return text.encode("utf-8")


def apply_governance_edits(raw: bytes, edits: list[dict]) -> bytes:
    text = raw.decode("utf-8")
    for edit in edits:
        if edit.get("operation") != "replace_exact" or text.count(edit["old"]) != 1:
            raise ValueError(f"{edit.get('edit_id')} literal old text is not unique")
        text = text.replace(edit["old"], edit["new"], 1)
    return text.encode("utf-8")


def apply_milestone_edits(raw: bytes, edits: list[dict]) -> bytes:
    text = raw.decode("utf-8")
    document = json.loads(text)
    if document["milestones"][2]["milestone_id"] != "M2":
        raise ValueError("H edits no longer point at M2")
    for edit in edits:
        path = edit["json_path"]
        if edit["id"] == "H-02":
            if path != "$.milestones[2].deliverables[5]" or document["milestones"][2]["deliverables"][5] != edit["old"]:
                raise ValueError("H-02 M2 deliverable anchor differs")
            token = json.dumps(edit["old"], ensure_ascii=False)
            line = re.compile(r"(?m)^(?P<indent>[ \t]*)" + re.escape(token) + r",\r?\n")
            text, count = line.subn("", text, count=1)
            if count != 1:
                raise ValueError("H-02 exact JSON element line is not unique")
            del document["milestones"][2]["deliverables"][5]
        elif edit["id"] == "H-03":
            if path != "$.milestones[2].exit_criteria[3]" or document["milestones"][2]["exit_criteria"][3] != edit["old"]:
                raise ValueError("H-03 M2 exit criterion anchor differs")
            old_token = json.dumps(edit["old"], ensure_ascii=False)
            new_token = json.dumps(edit["new"], ensure_ascii=False)
            if text.count(old_token) != 1:
                raise ValueError("H-03 exact JSON string is not unique")
            text = text.replace(old_token, new_token, 1)
            document["milestones"][2]["exit_criteria"][3] = edit["new"]
        else:
            raise ValueError(f"unexpected H proposal {edit.get('id')}")
    if json.loads(text) != document:
        raise ValueError("H byte edits do not reconstruct the declared JSON result")
    return text.encode("utf-8")


def build() -> dict:
    a, a_path = read_artifact("A")
    b, b_path = read_artifact("B")
    h, h_path = read_artifact("H")
    a_edits = [row for row in a["edits"] if row["id"] in {"A01", "A02"}]
    b_edits = [row for row in b["edits"] if row.get("edit_id") in {"B06", "B07", "B08"}]
    h_edits = [row for row in h["proposals"] if row["id"] in {"H-02", "H-03"}]
    if [row["id"] for row in a_edits] != ["A01", "A02"] or len(b_edits) != 3 or [row["id"] for row in h_edits] != ["H-02", "H-03"]:
        raise ValueError("the exact seven adjudicated edits are not present")

    before = {
        "AGENTS.md": (CANDIDATE / "before/AGENTS.md").read_bytes(),
        "docs/editorial/codex-governance.md": (CANDIDATE / "before/codex-governance.md").read_bytes(),
        "data/editorial/milestones.json": (CANDIDATE / "before/milestones.json").read_bytes(),
    }
    after = {
        "AGENTS.md": apply_agency_edits(before["AGENTS.md"], a_edits),
        "docs/editorial/codex-governance.md": apply_governance_edits(before["docs/editorial/codex-governance.md"], b_edits),
        "data/editorial/milestones.json": apply_milestone_edits(before["data/editorial/milestones.json"], h_edits),
    }
    transitions = []
    for path, raw in before.items():
        if digest(raw) != INPUT_HASHES[path]:
            raise ValueError(f"reviewed input hash differs: {path}")
        out = CANDIDATE / "after" / Path(path).name
        out.write_bytes(after[path])
        transitions.append({
            "path": path,
            "before_copy": (CANDIDATE / "before" / Path(path).name).relative_to(ROOT).as_posix(),
            "candidate_copy": out.relative_to(ROOT).as_posix(),
            "before_sha256": digest(raw),
            "after_sha256": digest(after[path]),
        })

    previous_path = ROOT / PREDECESSOR["path"]
    previous_raw = previous_path.read_bytes()
    if digest(previous_raw) != PREDECESSOR["sha256"]:
        raise ValueError("locked M0/M2 predecessor drifted")
    previous = json.loads(previous_raw.decode("utf-8"))
    old_payload = previous["current_payload"]
    current_payload = copy.deepcopy(old_payload)
    current_payload["codex_governance_sha256"] = digest(after["docs/editorial/codex-governance.md"])
    current_payload["milestone_contract_sha256"] = digest(after["data/editorial/milestones.json"])
    stable = {key: value for key, value in current_payload.items() if key != "milestone_contract_sha256"}

    authority = []
    for group, rel in ADJUDICATIONS.items():
        authority.append({"path": rel, "sha256": digest((ROOT / rel).read_bytes())})
    corrected = [{"path": rel, "sha256": expected} for rel, expected in ARTIFACTS.values()]
    candidate = {
        "schema_version": 1,
        "compatibility_id": "M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004",
        "predecessor": PREDECESSOR,
        "source_authority": authority,
        "corrected_edits": corrected,
        "file_transitions": transitions,
        "previous_current_payload_sha256": canonical_digest(old_payload),
        "current_payload": current_payload,
        "stable_projection_sha256": canonical_digest(stable),
        "new_literary_acceptance": False,
        "technical_evidence": [],
        "notes": "Candidate only. Exact reviewed byte transitions; no new literary acceptance, M0/M1 re-signing, receipt rewrite, gate refresh, or stage-state change. Independent technical review is pending.",
    }
    path = CANDIDATE / "compatibility-candidate.json"
    path.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return {"candidate": path.relative_to(ROOT).as_posix(), "transitions": transitions,
            "current_payload_sha256": canonical_digest(current_payload),
            "subject_sha256": canonical_digest({k: v for k, v in candidate.items() if k not in {"technical_evidence", "notes"}})}


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
