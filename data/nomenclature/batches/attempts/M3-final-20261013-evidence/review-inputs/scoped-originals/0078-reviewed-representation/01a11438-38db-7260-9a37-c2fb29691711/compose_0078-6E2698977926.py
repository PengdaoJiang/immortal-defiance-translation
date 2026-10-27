from __future__ import annotations

import copy
import hashlib
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path


ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
P_DIR = ROOT / "build/cli-construction/m3-0078-final-bounded-rework-producer-20261006-ai/job-01"
C_DIR = ROOT / "build/cli-construction/m3-0078-final-bounded-counter-20261006-am/job-01"
X_DIR = ROOT / "build/cli-construction/m3-0078-second-bounded-rework-20261006-x/job-01"
E_DIR = ROOT / "build/cli-construction/m3-0078-complete-producer-20261006-e/job-01"
O_DIR = ROOT / "build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-01"
AF_DIR = ROOT / "build/cli-construction/m3-0078-second-rework-counter-20261006-af/job-01"

CURRENT_A = ROOT / "data/nomenclature/batches/attempts/M3-N2N4-0078-20261006-final-rework/adjudication.md"
PREVIOUS_A = ROOT / "data/nomenclature/batches/attempts/M3-N2N4-0078-20261006-second-rework/adjudication.md"
COMMON = ROOT / "data/cli-construction/m3-reviewed-representation-common-20261007.txt"
D758_DIR = ROOT / "build/cli-construction/root-m3-read-source-20261007-a"
D758_PARAGRAPHS = D758_DIR / "build/manifests/paragraphs.jsonl"
D758_CRITICAL = D758_DIR / "build/zh-critical.txt"
PARAGRAPHS = D758_PARAGRAPHS
CURRENT_PARAGRAPHS = ROOT / "build/manifests/paragraphs.jsonl"
CURRENT_CRITICAL = ROOT / "build/zh-critical.txt"
PATCHES = ROOT / "data/editorial/patches.json"

EXPECTED = {
    "current_adjudication": "09E521B62650DB20D803D6ECED0ECB49BE0003724DD7DE95612D3C447E420495",
    "previous_adjudication": "2567A7267BB0A1B852493D80CDE1368A1177A8A9228A026F5DF34A1D0B48ADAC",
    "common": "472CF3B90CB8BDC06427C0ED62280ADC5A2F69277EE80BC8AA578012E587D44F",
    "p_handoff": "B5637CB7881E0781C9D5A2318E9E390557CD4A50E83168F5BC9387BFD3A8F744",
    "c_handoff": "8E2C2F7EE11D3695E162E56A23CAF974AC5DF8EFBC91B4FA4EC24A76EC77443B",
    "x_handoff": "B1D7E82B0DDB9CA0FBF23996EEC82CB4E4817881B334BF8A6F4D573A6E541CFC",
    "e_handoff": "26767F8120CBABC6C586BB9B7C4375C9A9823D33B62145A2A2CF3F9364EA78A6",
    "o_handoff": "F582BD6A7D56923311B8B2306177FE185AAB3FB850E543FFA36B6CDB573EA355",
    "p_choices": "7E988D831F9D94BB2F06B3F8427FBCE85266FC483587A81D4F3E90FC76FC2540",
    "p_delta": "E9EB3FB1B742C7250E79EEAAEFC6E4DF8CB43DCBE5BD36A217183ECEA498B017",
    "p_diff": "BBCF17BE5A0FABA69D97F8515A65E536AD0704957B0D09E1CD5AD7F76FE130F4",
    "e_row_proposals": "CCF7C91AA1869481A1783CEF11F824C97569C5E28689CDFCFE0E40B7FC844318",
    "o_choices": "E446F4DEB507FA03F26FA2005F2A2EE20FC89173C4E4AA139115676166988B09",
    "o_uses": "BFD8F82DC5590444EEAE97412F4131E7D95072D310EF44D408CCE56C69DA57E7",
    "paragraph_manifest": "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB",
    "critical_text": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
    "current_b571_text": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
    "current_paragraph_manifest": "4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD",
}


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_jsonl(path: Path, rows) -> None:
    path.write_text("".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows), encoding="utf-8", newline="\n")


def verify_digest(path: Path, expected: str, label: str) -> None:
    actual = sha(path)
    if actual != expected:
        raise RuntimeError(f"{label}: SHA256 mismatch: expected {expected}, got {actual} ({path})")


def verify_handoff(path: Path, expected: str):
    verify_digest(path, expected, "handoff")
    data = read_json(path)
    verified = []
    drifted = []
    for group in ("inputs", "outputs"):
        for entry in data.get(group, []):
            relpath = entry.get("path")
            expected_hash = entry.get("sha256")
            if not relpath or not expected_hash:
                continue
            target = ROOT / relpath
            actual_hash = sha(target)
            if actual_hash != expected_hash:
                if relpath in {"AGENTS.md", "build/manifests/paragraphs.jsonl", "build/zh-critical.txt"}:
                    drifted.append({
                        "path": relpath,
                        "locked_sha256": expected_hash,
                        "current_sha256": actual_hash,
                        "lock_group": group,
                    })
                    continue
                raise RuntimeError(f"{group}:{relpath}: SHA256 mismatch: expected {expected_hash}, got {actual_hash} ({target})")
            verified.append({"path": relpath, "sha256": expected_hash, "lock_group": group})
    return data, verified, drifted


def thread_id_from_stdout() -> str:
    stdout = JOB / "stdout.jsonl"
    for line in stdout.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        if event.get("type") == "thread.started":
            thread_id = event.get("thread_id")
            if not thread_id:
                break
            return thread_id
        break
    raise RuntimeError("No first thread.started record in this job's host-managed stdout.jsonl")


def source_ref(path: Path, line: int, task_id: str, sha256: str | None = None):
    result = {"path": rel(path), "line": line, "task_id": task_id}
    if sha256:
        result["sha256"] = sha256
    return result


def pnum(value: str) -> tuple[int, int]:
    m = re.fullmatch(r"SU-(\d+)-P(\d+)", value or "")
    if not m:
        return (10**9, 10**9)
    return (int(m.group(1)), int(m.group(2)))


def span_key(row):
    span = row.get("source_span") or {}
    return (row.get("paragraph_id"), row.get("item_id"), span.get("start"), span.get("end"))


def strip_retired_metadata(value):
    if isinstance(value, dict):
        return {
            key: strip_retired_metadata(child)
            for key, child in value.items()
            if key not in {"finding_id", "finding_ids", "second_bounded_rework", "second_bounded_rework_delta"}
        }
    if isinstance(value, list):
        return [strip_retired_metadata(child) for child in value]
    return value


def main() -> None:
    for path, expected, label in (
        (CURRENT_A, EXPECTED["current_adjudication"], "current A"),
        (PREVIOUS_A, EXPECTED["previous_adjudication"], "previous A"),
        (COMMON, EXPECTED["common"], "common instructions"),
    ):
        verify_digest(path, expected, label)

    p_hand, p_verified, p_drifts = verify_handoff(P_DIR / "handoff-locks.json", EXPECTED["p_handoff"])
    c_hand, c_verified, c_drifts = verify_handoff(C_DIR / "handoff-locks.json", EXPECTED["c_handoff"])
    x_hand, _, x_drifts = verify_handoff(X_DIR / "handoff-locks.json", EXPECTED["x_handoff"])

    e_hand_path = E_DIR / "handoff-locks.json"
    o_hand_path = O_DIR / "handoff-locks.json"
    verify_digest(e_hand_path, EXPECTED["e_handoff"], "e handoff")
    verify_digest(o_hand_path, EXPECTED["o_handoff"], "o handoff")
    e_hand = read_json(e_hand_path)
    e_locked_outputs = {row["path"]: row for row in e_hand.get("locked_outputs", [])}
    def verify_e_locked_output(path: Path) -> str:
        relpath = rel(path)
        locked = e_locked_outputs.get(relpath)
        if not locked:
            raise RuntimeError(f"e handoff has no locked-output entry for {relpath}")
        actual = sha(path)
        if actual != locked["sha256"] or path.stat().st_size != locked.get("bytes"):
            raise RuntimeError(f"e locked output mismatch at {relpath}")
        return locked["sha256"]

    verify_digest(P_DIR / "build/choices.json", EXPECTED["p_choices"], "P choices")
    verify_digest(P_DIR / "build/use-delta.jsonl", EXPECTED["p_delta"], "P complete delta")
    verify_digest(P_DIR / "build/final-diff.json", EXPECTED["p_diff"], "P final diff")
    verify_digest(E_DIR / "M3-N2N4-0078-row-proposals.json", EXPECTED["e_row_proposals"], "e row proposals")
    verify_e_locked_output(E_DIR / "M3-N2N4-0078-row-proposals.json")
    verify_digest(O_DIR / "M3-N2N4-0078-literary-choices.json", EXPECTED["o_choices"], "o choices")
    verify_digest(O_DIR / "M3-N2N4-0078-use-adaptation.jsonl", EXPECTED["o_uses"], "o use adaptation")
    verify_digest(D758_PARAGRAPHS, EXPECTED["paragraph_manifest"], "fixed D758 paragraph manifest")
    verify_digest(D758_CRITICAL, EXPECTED["critical_text"], "fixed D758 critical text")
    verify_digest(CURRENT_CRITICAL, EXPECTED["current_b571_text"], "current B571 comparison text")
    verify_digest(CURRENT_PARAGRAPHS, EXPECTED["current_paragraph_manifest"], "current B571 comparison manifest")
    current_paragraph_manifest_hash = sha(D758_PARAGRAPHS)

    p_choices = read_json(P_DIR / "build/choices.json")
    p_delta = read_jsonl(P_DIR / "build/use-delta.jsonl")
    p_diff = read_json(P_DIR / "build/final-diff.json")
    x_delta_path = X_DIR / "M3-N2N4-0078-second-rework-use-delta.jsonl"
    x_delta = read_jsonl(x_delta_path)
    x_choices = read_json(X_DIR / "M3-N2N4-0078-second-rework-choices.json")
    e_proposal_path = E_DIR / "M3-N2N4-0078-row-proposals.json"
    e_proposals = read_json(e_proposal_path)
    o_choices = read_json(O_DIR / "M3-N2N4-0078-literary-choices.json")
    o_use_path = O_DIR / "M3-N2N4-0078-use-adaptation.jsonl"
    o_uses = read_jsonl(o_use_path)
    o_record_type_counts = {}
    for row in o_uses:
        kind = row.get("record_type")
        o_record_type_counts[kind] = o_record_type_counts.get(kind, 0) + 1
    expected_o_record_type_counts = {
        "F1-short-form-replacement": 147,
        "F2-local-genitive-classification": 206,
        "F3-new-positive-use": 13,
        "F3-reclassified-positive-use": 1,
        "F3-existing-name-use-confirmed": 1,
        "F3-title-interface-use": 2,
        "F4-disclosure-scene": 4,
        "F4-voice-scene": 2,
        "F4-identity-interface": 3,
        "chapter-title-adaptation-inherited-and-confirmed": 8,
        "ENPR-projection-correction": 6,
    }
    if len(o_uses) != 393 or o_record_type_counts != expected_o_record_type_counts:
        raise RuntimeError(f"o's locked 393-record coverage changed: {o_record_type_counts}")
    o_heading_rows = {
        row["source_unit_id"]: (row, line_no)
        for line_no, row in enumerate(o_uses, 1)
        if row.get("record_type") == "chapter-title-adaptation-inherited-and-confirmed"
    }
    o_enpr_rows = {
        row["id"]: (row, line_no)
        for line_no, row in enumerate(o_uses, 1)
        if row.get("record_type") == "ENPR-projection-correction"
    }
    if len(o_heading_rows) != 8 or len(o_enpr_rows) != 6:
        raise RuntimeError("o chapter-heading or ENPR correction coverage is incomplete")

    # Confirm that the full delta is exactly the locked x layer with the listed 11 replacements.
    reconstructed = copy.deepcopy(x_delta)
    for replacement in p_diff["replacements"]:
        index = replacement["base_line"] - 1
        if not (0 <= index < len(reconstructed)):
            raise RuntimeError("final-diff contains an out-of-range base line")
        reconstructed[index] = replacement["replacement"]
    if reconstructed != p_delta:
        raise RuntimeError("complete delta does not equal x delta plus the exact final-diff replacements")

    e_rows = []
    e_refs = {}
    for part_no in range(1, 5):
        part_path = E_DIR / f"M3-N2N4-0078-usage-adaptation-part-{part_no:02}.jsonl"
        verify_e_locked_output(part_path)
        part_rows = read_jsonl(part_path)
        for line_no, row in enumerate(part_rows, 1):
            key = row.get("source_use_id")
            if not key or key in e_refs:
                raise RuntimeError(f"base use key missing or duplicated: {key}")
            e_refs[key] = source_ref(part_path, line_no, e_proposals["producer_task_id"], sha(part_path))
            e_rows.append(copy.deepcopy(row))
    if len(e_rows) != 1990:
        raise RuntimeError(f"expected the locked 1990-row e base, got {len(e_rows)}")
    use_by_id = {row["source_use_id"]: row for row in e_rows}

    # Verify the exact Chinese paragraph hashes and all supplied half-open spans mechanically.
    para_rows = read_jsonl(PARAGRAPHS)
    para_by_id = {row["paragraph_id"]: row for row in para_rows}
    current_para_rows = read_jsonl(CURRENT_PARAGRAPHS)
    current_para_by_id = {row["paragraph_id"]: row for row in current_para_rows}
    patch_data = read_json(PATCHES)
    expected_m1 = {
        "PATCH-M1-M3-0079-L9017": (9017, "化身后期", "化神后期"),
        "PATCH-M1-M3-0079-L17889": (17889, "化身中期", "化神中期"),
        "PATCH-M1-M3-0079-L18517": (18517, "婴便期", "婴变期"),
    }
    patch_by_id = {row.get("patch_id"): row for row in patch_data.get("patches", [])}
    m1_revision_impact = []
    use_layers_for_impact = [e_rows, o_uses, p_delta]
    for patch_id, (source_line, old_surface, new_surface) in expected_m1.items():
        patch = patch_by_id.get(patch_id)
        if not patch or patch.get("source_line") != source_line or patch.get("expected") != old_surface or patch.get("replacement") != new_surface:
            raise RuntimeError(f"current M1 patch does not match the authorized three-character revision: {patch_id}")
        d758_matches = [row for row in para_rows if row.get("source_line") == source_line]
        if len(d758_matches) != 1:
            raise RuntimeError(f"D758 source line does not resolve uniquely for {patch_id}")
        d758_paragraph = d758_matches[0]
        current_paragraph = current_para_by_id.get(d758_paragraph["paragraph_id"])
        old_text = d758_paragraph["zh_critical"]
        new_text = current_paragraph["zh_critical"] if current_paragraph else ""
        if old_text.count(old_surface) != 1 or old_text.replace(old_surface, new_surface, 1) != new_text:
            raise RuntimeError(f"the D758→B571 patch span is not exact for {patch_id}")
        affected_rows = [
            row for layer in use_layers_for_impact for row in layer
            if row.get("paragraph_id") == d758_paragraph["paragraph_id"]
        ]
        if affected_rows:
            raise RuntimeError(f"M1 patch selector intersects a 0078 positive-use layer: {patch_id}")
        old_start = old_text.index(old_surface)
        new_start = old_start
        m1_revision_impact.append({
            "patch_id": patch_id,
            "source_line": source_line,
            "paragraph_id": d758_paragraph["paragraph_id"],
            "D758_text": old_surface,
            "B571_text": new_surface,
            "D758_span": {"start": old_start, "end": old_start + len(old_surface), "surface": old_surface},
            "B571_span": {"start": new_start, "end": new_start + len(new_surface), "surface": new_surface},
            "0078_positive_use_layer_matches": 0,
        })
    if len(m1_revision_impact) != 3:
        raise RuntimeError("expected exactly three current M1 character-revision selectors")
    p_reading_scope = read_json(P_DIR / "build/reading-scope.json")
    c_reading_scope = read_json(C_DIR / "reading-scope.json")
    for label, scope, key in (
        ("P", p_reading_scope, "paragraphs"),
        ("C", c_reading_scope, "actual_newly_reviewed_body_paragraphs"),
    ):
        for paragraph in scope.get(key, []):
            current_hash = para_by_id.get(paragraph["paragraph_id"], {}).get("critical_sha256")
            if current_hash != paragraph.get("critical_sha256"):
                raise RuntimeError(f"{label} reviewed paragraph changed in current manifest: {paragraph['paragraph_id']}")

    def verify_anchor(paragraph_id, critical_hash, span, label):
        para = para_by_id.get(paragraph_id)
        if not para:
            raise RuntimeError(f"missing paragraph anchor {paragraph_id} in D758 manifest ({label})")
        if critical_hash and para["critical_sha256"] != critical_hash:
            raise RuntimeError(f"paragraph hash mismatch at {paragraph_id} ({label})")
        if span is None:
            return
        start, end, surface = span.get("start"), span.get("end"), span.get("surface")
        text = para["zh_critical"]
        if not isinstance(start, int) or not isinstance(end, int) or text[start:end] != surface:
            raise RuntimeError(f"span mismatch at {paragraph_id} ({label}): {span}")

    for part_no in range(1, 5):
        part_path = E_DIR / f"M3-N2N4-0078-usage-adaptation-part-{part_no:02}.jsonl"
        for line_no, row in enumerate(read_jsonl(part_path), 1):
            verify_anchor(row["paragraph_id"], row.get("source_critical_sha256"), row.get("source_span"), f"e:{part_no}:{line_no}")
    for line_no, row in enumerate(o_uses, 1):
        if row.get("paragraph_id") and row.get("source_critical_sha256"):
            verify_anchor(row["paragraph_id"], row.get("source_critical_sha256"), row.get("source_span"), f"o:{line_no}")

    # Apply the locked o short-form/genitive decisions to their exact stable source-use keys.
    o_line_by_id = {}
    o_new_rows = []
    o_context_rows = []
    o_title_rows = {}
    o_name_confirmation = {}
    o_exclusion_reclass = None
    for line_no, delta in enumerate(o_uses, 1):
        kind = delta.get("record_type")
        if kind in {"F1-short-form-replacement", "F2-local-genitive-classification", "F3-existing-name-use-confirmed"}:
            key = delta.get("source_use_id")
            if key not in use_by_id:
                raise RuntimeError(f"o adaptation does not resolve to e source_use_id: {key}")
            base = use_by_id[key]
            if base.get("paragraph_id") != delta.get("paragraph_id") or base.get("source_critical_sha256") != delta.get("source_critical_sha256"):
                raise RuntimeError(f"o adaptation anchor mismatch for {key}")
            if kind == "F1-short-form-replacement":
                base["predecessor_english_surface"] = delta.get("predecessor_english_surface")
                base["english_surface_proposal"] = delta.get("producer_english_phrase")
                base.setdefault("local_representation_notes", []).append({
                    "type": "short-form adaptation",
                    "local_rule": delta.get("local_rule"),
                    "source_record": source_ref(o_use_path, line_no, o_choices["producer_task_id"], EXPECTED["o_uses"]),
                })
            elif kind == "F2-local-genitive-classification":
                base["predecessor_english_surface"] = delta.get("predecessor_english_surface")
                base["english_surface_proposal"] = delta.get("producer_english_phrase")
                base.setdefault("local_representation_notes", []).append({
                    "type": "local genitive/attributive classification",
                    "syntax_class": delta.get("syntax_class"),
                    "local_head_window": delta.get("local_head_window"),
                    "local_relation": delta.get("local_relation"),
                    "source_record": source_ref(o_use_path, line_no, o_choices["producer_task_id"], EXPECTED["o_uses"]),
                })
            else:
                o_name_confirmation[key] = (delta, line_no)
                base.setdefault("local_representation_notes", []).append({
                    "type": "existing full-name use confirmed",
                    "local_rule": delta.get("local_voice_and_identity_rule"),
                    "source_record": source_ref(o_use_path, line_no, o_choices["producer_task_id"], EXPECTED["o_uses"]),
                })
            o_line_by_id[key] = (kind, line_no)
        elif kind in {"F3-new-positive-use", "F3-reclassified-positive-use", "F3-title-interface-use"}:
            row = copy.deepcopy(delta)
            row["source_kind"] = "body-paragraph-use"
            row["source_unit_id"] = row["paragraph_id"].split("-P", 1)[0]
            row["english_surface_proposal"] = row.pop("producer_english_phrase", None)
            row["representation_lineage"] = {
                "source_record": source_ref(o_use_path, line_no, o_choices["producer_task_id"], EXPECTED["o_uses"]),
                "base_positive_body_rows_are_not_recounted_here": True,
            }
            verify_anchor(row["paragraph_id"], row.get("source_critical_sha256"), row.get("source_span"), f"o:{line_no}")
            if kind == "F3-title-interface-use":
                o_title_rows[span_key(row)] = row
            if kind == "F3-reclassified-positive-use":
                o_exclusion_reclass = (row, line_no)
            o_new_rows.append(row)
        elif kind in {"F4-identity-interface", "F4-disclosure-scene", "F4-voice-scene"}:
            row = copy.deepcopy(delta)
            row["representation_lineage"] = {
                "source_record": source_ref(o_use_path, line_no, o_choices["producer_task_id"], EXPECTED["o_uses"])
            }
            o_context_rows.append(row)

    if len([x for x in o_uses if x.get("record_type") == "F1-short-form-replacement"]) != 147:
        raise RuntimeError("o short-form replacement coverage changed")
    if len([x for x in o_uses if x.get("record_type") == "F2-local-genitive-classification"]) != 206:
        raise RuntimeError("o genitive classification coverage changed")
    if len(o_new_rows) != 16 or o_exclusion_reclass is None or len(o_title_rows) != 2:
        raise RuntimeError("o additional use set does not match 14 positive + 2 title-interface records")

    # Resolve final P edits against stable source-use IDs, or by one exact containing locator.
    final_additions = []
    unresolved = []
    final_title_matches = {}
    context_notes = list(o_context_rows)
    source_note_correction = None
    exact_change_count = 0
    final_scope_updates = 0

    def row_ref(line_no):
        return source_ref(P_DIR / "build/use-delta.jsonl", line_no, p_choices["producer_task_id"], EXPECTED["p_delta"])

    for line_no, delta in enumerate(p_delta, 1):
        kind = delta.get("record_type")
        if kind == "R3-new-title-use":
            row = copy.deepcopy(delta)
            row.pop("finding_id", None)
            row.pop("overlay_line", None)
            row.pop("overlay_lines", None)
            row["source_kind"] = "body-paragraph-use"
            row["source_unit_id"] = row["paragraph_id"].split("-P", 1)[0]
            row["english_surface_proposal"] = row.pop("english_phrase", None)
            row["representation_lineage"] = {
                "source_record": row_ref(line_no),
                "inherited_producer_task_id": p_choices.get("inherited_producer_task_id"),
            }
            verify_anchor(row["paragraph_id"], row.get("source_critical_sha256"), row.get("source_span"), f"P:{line_no}:locator")
            verify_anchor(row["paragraph_id"], row.get("source_critical_sha256"), row.get("consumption_span"), f"P:{line_no}:consumption")
            final_additions.append(row)
            final_title_matches[span_key(row)] = row
        elif kind == "R3-unresolved-cross-package-hit":
            row = copy.deepcopy(delta)
            row.pop("finding_id", None)
            row.pop("overlay_line", None)
            row.pop("overlay_lines", None)
            row["record_type"] = "bounded-unresolved-title-reference"
            row["status"] = "unresolved; no owner identity or English rendering assigned"
            row["representation_lineage"] = {"source_record": row_ref(line_no)}
            verify_anchor(row["paragraph_id"], row.get("source_critical_sha256"), row.get("source_span"), f"P:{line_no}:unresolved")
            if row.get("item_id") is not None or row.get("english_phrase") is not None:
                raise RuntimeError("unresolved title hit unexpectedly has an owner or English phrase")
            unresolved.append(row)
        elif kind == "R3-retained-current-title-interface":
            key = span_key(delta)
            target = o_title_rows.get(key)
            if target is None or target.get("english_surface_proposal") != delta.get("english_phrase"):
                raise RuntimeError(f"retained title interface does not match exactly one o row: {key}")
            target.setdefault("local_representation_notes", []).append({
                "type": "retained existing title interface; no duplicate use row",
                "scope": delta.get("scope"),
                "source_record": row_ref(line_no),
            })
            final_title_matches[key] = target
        elif kind == "R4-local-epithet-retained":
            key = span_key(delta)
            target = next((r for r in o_new_rows if span_key(r) == key), None)
            if target is None or target.get("english_surface_proposal") != delta.get("english_phrase"):
                raise RuntimeError(f"retained local epithet does not match the o positive anchor: {key}")
            target.setdefault("local_representation_notes", []).append({
                "type": "local epithet retained at this use; no stable form added",
                "scope": delta.get("scope"),
                "source_record": row_ref(line_no),
            })
        elif kind == "locked-source-locator-correction-for-downstream-entry":
            source_note_correction = copy.deepcopy(delta)
            source_note_correction.pop("finding_id", None)
            source_note_correction["representation_lineage"] = {"source_record": row_ref(line_no)}
        elif kind == "R5-retained-scene-composition":
            note = {
                "record_type": "retained-scene-composition-note",
                "paragraph_id": delta.get("paragraph_id"),
                "scope": delta.get("scope"),
                "status": delta.get("status"),
                "representation_lineage": {"source_record": row_ref(line_no)},
            }
            # Deliberately do not serialize english_composition: it is explanatory text,
            # not a phrase to output as a naming-use row.
            context_notes.append(note)
        elif kind in {
            "second_pass_exact_english_change",
            "R5-retained-list-scope-confirmation",
            "R5-retained-co-list-scope-confirmation",
            "R5-outer-time-and-quantifier-confirmation",
        }:
            key = delta.get("source_use_id")
            if key:
                target = use_by_id.get(key)
                if target is None:
                    raise RuntimeError(f"final P record has unmatched source_use_id {key}")
                exact_change_count += int(kind == "second_pass_exact_english_change")
            else:
                # The full phrase locator at P0034 contains the base row's name locator.
                span = delta.get("source_span") or {}
                candidates = []
                for base in e_rows:
                    bspan = base.get("source_span") or {}
                    if (base.get("paragraph_id"), base.get("item_id")) != (delta.get("paragraph_id"), delta.get("item_id")):
                        continue
                    if isinstance(span.get("start"), int) and isinstance(span.get("end"), int) and isinstance(bspan.get("start"), int) and isinstance(bspan.get("end"), int):
                        if span["start"] <= bspan["start"] and bspan["end"] <= span["end"]:
                            candidates.append(base)
                if len(candidates) != 1:
                    raise RuntimeError(f"final P phrase locator resolves to {len(candidates)} base rows: {delta.get('paragraph_id')}")
                target = candidates[0]
                exact_change_count += int(kind == "second_pass_exact_english_change")
            old_english = target.get("english_surface_proposal")
            if delta.get("english_phrase") is not None:
                target["predecessor_english_surface"] = old_english
                target["english_surface_proposal"] = delta["english_phrase"]
            span = delta.get("consumption_span") or delta.get("source_span")
            if span:
                target["consumption_span"] = copy.deepcopy(span)
                verify_anchor(delta["paragraph_id"], delta.get("source_critical_sha256"), span, f"P:{line_no}:phrase")
            note = {
                "type": "final phrase representation",
                "english_phrase": delta.get("english_phrase"),
                "source_phrase_locator": copy.deepcopy(delta.get("source_span")),
                "consumption_span": copy.deepcopy(delta.get("consumption_span") or delta.get("source_span")),
                "scope": delta.get("scope"),
                "decision": delta.get("decision"),
                "required_downstream_edits": delta.get("required_downstream_edits"),
                "source_record": row_ref(line_no),
            }
            target.setdefault("local_representation_notes", []).append(note)
            final_scope_updates += int(kind != "second_pass_exact_english_change")
        else:
            raise RuntimeError(f"unhandled final delta record type at line {line_no}: {kind}")

    if len(final_additions) != 35 or len(unresolved) != 4:
        raise RuntimeError("final title addition/unresolved coverage does not match the ruling")
    if len(final_title_matches) != 37:
        raise RuntimeError("expected 35 new title bindings and two retained existing title interfaces")
    if exact_change_count != 6 or final_scope_updates != 8:
        raise RuntimeError("final phrase edit/confirmation coverage mismatch")

    pending_m2_selectors = [
        {
            "issue": "FORM-000201 first anchor",
            "source_use_id": "SU-000145-P0047#use-01",
            "paragraph_id": "SU-000145-P0047",
            "item_id": "NOM-001840",
            "surface": "八极魔君",
        },
        {
            "issue": "FORM-000201 later title-plus-name evidence",
            "source_use_id": "SU-000151-P0006#use-01",
            "paragraph_id": "SU-000151-P0006",
            "item_id": "NOM-001840",
            "surface": "八极魔君",
        },
        {
            "issue": "Black-Clad Demon Lord title surface",
            "source_use_id": "SU-000136-P0032#use-01",
            "paragraph_id": "SU-000136-P0032",
            "item_id": "NOM-001836",
            "surface": "黑衣魔君",
        },
        {
            "issue": "Black-Clad Demon Lord title surface",
            "source_use_id": "SU-000136-P0037#use-01",
            "paragraph_id": "SU-000136-P0037",
            "item_id": "NOM-001836",
            "surface": "黑衣魔君",
        },
    ]

    # Apply current English to the scene-level identity note; do not leave the superseded wording as a candidate.
    corrected_scene = None
    for note in context_notes:
        if note.get("record_type") == "F4-disclosure-scene" and note.get("paragraph_id") == "SU-000136-P0034":
            note["producer_english_phrase"] = "the unaffiliated cultivator and Demon Lord Shangguan Mo"
            note["rule"] = "Preserve one referent, the title and personal name, non-affiliation without itinerancy, and the local disclosure sequence."
            corrected_scene = note
    if corrected_scene is None:
        raise RuntimeError("missing inherited P0034 identity-interface context note")

    # Attach provenance to unchanged e rows and retain the exact e/O/P lineage on all rows.
    e_part_for_id = {}
    for part_no in range(1, 5):
        part_path = E_DIR / f"M3-N2N4-0078-usage-adaptation-part-{part_no:02}.jsonl"
        for line_no, row in enumerate(read_jsonl(part_path), 1):
            e_part_for_id[row["source_use_id"]] = source_ref(part_path, line_no, e_proposals["producer_task_id"], sha(part_path))
    for row in e_rows:
        key = row["source_use_id"]
        row["representation_lineage"] = {"base_record": e_part_for_id[key]}
        if key in o_line_by_id:
            row["representation_lineage"]["o_adaptation_record"] = source_ref(
                o_use_path, o_line_by_id[key][1], o_choices["producer_task_id"], EXPECTED["o_uses"]
            )
        if row.get("local_representation_notes"):
            # Normalize the current candidate status without upgrading it to acceptance.
            row["candidate_status"] = "proposal carried into controlled representation; not formally accepted"

    # The current P delta additions carry inherited x provenance where that is their source.
    x_task = x_choices.get("producer_task_id")
    for row in final_additions:
        line_no = next(i for i, d in enumerate(p_delta, 1) if d.get("paragraph_id") == row.get("paragraph_id") and d.get("source_span") == row.get("source_span") and d.get("english_phrase") == row.get("english_surface_proposal"))
        row["representation_lineage"]["inherited_locked_record"] = source_ref(x_delta_path, line_no, x_task, sha(x_delta_path))
        row["representation_lineage"]["current_binding_record"] = source_ref(P_DIR / "build/use-delta.jsonl", line_no, p_choices["producer_task_id"], EXPECTED["p_delta"])
        row["candidate_status"] = "proposal; current adjudication supports this bounded binding; formal M3 acceptance pending"
        row.pop("finding_id", None)
    # P0034 is an existing e row; preserve original name locator while recording the broader phrase span.
    p34 = use_by_id["SU-000136-P0034#use-01"]
    p34["representation_lineage"]["current_phrase_record"] = row_ref(47)

    # Ensure each positive anchor appears once in the materialized use list.
    all_uses = e_rows + o_new_rows + final_additions
    seen_anchors = {}
    for row in all_uses:
        key = span_key(row)
        if None in key:
            continue
        if key in seen_anchors:
            raise RuntimeError(f"duplicate positive source anchor in composed uses: {key}")
        seen_anchors[key] = row

    # Transfer the one formerly screened exclusion to its adjudicated positive disposition.
    exclusions_path = E_DIR / "M3-N2N4-0078-screened-exclusions.jsonl"
    verify_e_locked_output(exclusions_path)
    exclusions = read_jsonl(exclusions_path)
    for line_no, row in enumerate(exclusions, 1):
        verify_anchor(row["paragraph_id"], row.get("source_critical_sha256"), row.get("source_span"), f"exclusion:{line_no}")
    reclass_row, o_reclass_line = o_exclusion_reclass
    reclass_matches = [
        (i, row) for i, row in enumerate(exclusions, 1)
        if row.get("paragraph_id") == reclass_row.get("paragraph_id")
        and row.get("source_span") == reclass_row.get("source_span")
        and row.get("source_critical_sha256") == reclass_row.get("source_critical_sha256")
    ]
    if len(exclusions) != 115 or len(reclass_matches) != 1:
        raise RuntimeError("screened exclusion input/reclassification anchor mismatch")
    reclass_line, reclass_source = reclass_matches[0]
    effective_exclusions = []
    for line_no, source in enumerate(exclusions, 1):
        row = copy.deepcopy(source)
        row["source_record_ref"] = source_ref(exclusions_path, line_no, e_proposals["producer_task_id"], sha(exclusions_path))
        if line_no == reclass_line:
            row["predecessor_disposition"] = row.pop("disposition")
            row["disposition"] = "reclassified as a positive local address; see the corresponding positive-use row"
            row["current_status"] = "reclassified-positive-use"
            row["candidate_item_id"] = reclass_row.get("item_id")
            row["english_mapping"] = reclass_row.get("english_surface_proposal")
            row["reclassification_source_record"] = source_ref(o_use_path, o_reclass_line, o_choices["producer_task_id"], EXPECTED["o_uses"])
        else:
            row["current_status"] = "retained-screened-exclusion"
        effective_exclusions.append(row)

    # Copy the source and reading-scope records byte-for-byte; they retain actual attribution and access limits.
    copies = [
        (P_DIR / "build/reading-scope.json", JOB / "producer-reading-scope.json"),
        (C_DIR / "reading-scope.json", JOB / "counter-reading-scope.json"),
        (C_DIR / "source-scope.json", JOB / "counter-source-scope.json"),
    ]
    for source, target in copies:
        shutil.copyfile(source, target)

    # Construct the readable 18-item proposal from the final locked P choices, not stale item subjects.
    clean_items = []
    for item in p_choices["items"]:
        clean = strip_retired_metadata(item)
        if set(clean.get("six_literary_tests", {})) != {
            "semantic", "ecology_and_co_reference", "sound_and_transliteration",
            "morphology_and_visual_form", "register_and_disclosure", "false_association",
        }:
            raise RuntimeError(f"six tests missing or changed for {item.get('item_id')}")
        clean_items.append(clean)

    row_append = e_proposals["appends"]
    render_ids = [x["rendering_id"] for x in row_append["rendering-candidates.tsv"]]
    precedent_ids = [x["precedent_id"] for x in row_append["english-precedents.tsv"]]
    entity_ids = [x["entity_id"] for x in row_append["termbase/entities.tsv"]]
    if render_ids != [f"REND-{i:06d}" for i in range(3452, 3462)]:
        raise RuntimeError("existing rendering identifiers differ from the locked requested range")
    if precedent_ids != [f"ENPR-{i:06d}" for i in range(1712, 1731)]:
        raise RuntimeError("existing English precedent identifiers differ from the locked requested range")
    if entity_ids != [f"ENT-{i:04d}" for i in range(744, 754)]:
        raise RuntimeError("existing entity identifiers differ from the locked requested range")

    enpr_corrections = copy.deepcopy(p_choices.get("enpr_projection_corrections", []))
    if len(enpr_corrections) != 6 or {row.get("id") for row in enpr_corrections} != set(o_enpr_rows):
        raise RuntimeError("the six current P ENPR corrections do not cover o's six locked records")
    for correction in enpr_corrections:
        o_row, o_line = o_enpr_rows[correction["id"]]
        if any(o_row.get(key) != value for key, value in correction.items()):
            raise RuntimeError(f"current P ENPR projection differs from o's locked record: {correction['id']}")
        correction["representation_lineage"] = {
            "o_projection_record": source_ref(o_use_path, o_line, o_choices["producer_task_id"], EXPECTED["o_uses"]),
            "current_P_choice": {
                "path": rel(P_DIR / "build/choices.json"),
                "sha256": EXPECTED["p_choices"],
                "task_id": p_choices["producer_task_id"],
            },
        }

    items_output = {
        "schema_version": 1,
        "dossier_type": "m3-0078-reviewed-representation",
        "batch_id": "M3-N2N4-0078",
        "stage": "M3",
        "producer_task_id": p_choices["producer_task_id"],
        "producer_task_id_source": p_choices.get("producer_task_id_source"),
        "status": "mechanically composed proposal; not accepted; current P confirmation, independent C and A on this representation, current M2 subject binding, and formal QA remain",
        "formal_subject": None,
        "formal_receipt": None,
        "formal_acceptance": False,
        "scope": {
            "active_items": 18,
            "base_positive_body_rows_in_e": 1990,
            "o_historical_additional_positive_body_anchor_count": 14,
            "retained_o_title_interfaces": 2,
            "newly_bound_title_spans": 35,
            "locked_title_spans_total": 41,
            "retained_old_title_spans": 2,
            "bounded_unresolved_title_spans": 4,
            "predecessor_screened_exclusions": 115,
            "reclassified_exclusion_count": 1,
            "chapter_heading_rows": 8,
            "count_limit": "Counts retain their source-layer measures; no cross-layer net-use total is asserted.",
        },
        "items": clean_items,
        "enpr_projection_corrections": enpr_corrections,
        "local_chinese_dependencies": copy.deepcopy(p_choices.get("local_chinese_dependencies", [])),
        "cross_package_interfaces": copy.deepcopy(p_choices.get("cross_package_interfaces", [])),
        "external_source_locator_corrections": copy.deepcopy(p_choices.get("external_source_locator_corrections", [])),
        "reserved_existing_identifiers": {
            "rendering_candidates": {"range": "REND-003452–REND-003461", "ids": render_ids, "status": "retain assignments; do not allocate more"},
            "english_precedents": {"range": "ENPR-001712–ENPR-001730", "ids": precedent_ids, "status": "retain assignments; do not allocate more"},
            "entities": {"range": "ENT-0744–ENT-0753", "ids": entity_ids, "status": "retain assignments; current formal subject binding remains separate"},
        },
        "pending_current_m2_binding": [
            {
                "issue": "FORM-000201 first anchor",
                "anchors": ["SU-000145-P0047", "SU-000151-P0006"],
                "use_selectors": [s for s in pending_m2_selectors if s["issue"].startswith("FORM-000201")],
                "status": "await current M2 formal binding; do not install a subject or controlled row here",
            },
            {
                "issue": "Black-Clad Demon Lord title surface",
                "anchors": ["SU-000136-P0032", "SU-000136-P0037"],
                "use_selectors": [s for s in pending_m2_selectors if s["issue"] == "Black-Clad Demon Lord title surface"],
                "status": "await current M2 formal binding",
            },
            {
                "issue": "上官老魔 local epithet",
                "anchors": ["SU-000138-P0004"],
                "status": "Old Demon Shangguan at this local use only; no stable FORM or Chinese registry change",
            },
        ],
        "source_note_projection": {
            "source_id": "SRC-M3-BENDER-EIGHT-EXTREMES",
            "entry_id": "ENPR-001724",
            "old_locator": "Bender, p.49",
            "correct_locator": "printed p.50; PDF page index 49 (zero-based)",
            "required_consistency": "Apply the same locator in ENPR-001724 and source notes; preserve the inherited access date and limits; no re-access.",
            "limits": "Eight Extremes is constituent support only; no direct borrowing, eight-territory, sovereignty, or Ji-gloss claim.",
        },
        "source_version_impact": {
            "reviewed_source": {
                "version": "D758",
                "path": rel(D758_CRITICAL),
                "sha256": EXPECTED["critical_text"],
            },
            "current_formal_source": {
                "version": "B571",
                "path": rel(CURRENT_CRITICAL),
                "sha256": EXPECTED["current_b571_text"],
                "use": "comparison only; not substituted into this D758-bound representation",
            },
            "three_current_M1_character_revision_selectors": m1_revision_impact,
            "0078_M1_revision_impact": "No positive-use row in the 1990 base, 393-record o layer, or 62-record final P delta intersects the three exact M1 paragraph selectors.",
        },
    }

    # Remove any retired finding tags recursively from the structured choices; keep prose, six tests and source lineage.
    items_output = strip_retired_metadata(items_output)

    # Add exact source references and current adjudicated span notes to base rows.
    for row in e_rows:
        row.setdefault("representation_lineage", {})
    # Preserve the two retained title anchors as single rows and attach the exact final P confirmations.
    effective_uses = e_rows + o_new_rows + final_additions
    positive_by_id = {row.get("source_use_id"): row for row in effective_uses if row.get("source_use_id")}
    for selector in pending_m2_selectors:
        row = positive_by_id.get(selector["source_use_id"])
        if not row or row.get("paragraph_id") != selector["paragraph_id"] or row.get("item_id") != selector["item_id"] or row.get("source_span", {}).get("surface") != selector["surface"]:
            raise RuntimeError(f"current-M2 selector does not map to the expected 0078 use: {selector}")
        row["current_m2_binding_status"] = {
            "issue": selector["issue"],
            "status": "await current M2 formal binding; this representation does not install a subject or accepted form",
        }
    effective_uses.sort(key=lambda r: (*pnum(r.get("paragraph_id", "")), (r.get("source_span") or {}).get("start", -1), r.get("item_id") or ""))

    # Emit the unresolved title ledger without an owner or an English placeholder.
    unresolved_out = []
    for row in unresolved:
        unresolved_out.append({
            "record_type": row["record_type"],
            "paragraph_id": row["paragraph_id"],
            "source_critical_sha256": row["source_critical_sha256"],
            "source_span": row["source_span"],
            "status": row["status"],
            "representation_lineage": row["representation_lineage"],
        })

    # Copy current locked headings and preserve all scene-level voice/disclosure notes.
    headings_path = E_DIR / "M3-N2N4-0078-chapter-title-adaptation.jsonl"
    verify_e_locked_output(headings_path)
    inherited_headings = read_jsonl(headings_path)
    if len(inherited_headings) != 8 or set(o_heading_rows) != {row.get("source_unit_id") for row in inherited_headings}:
        raise RuntimeError("chapter heading count changed")
    headings = []
    for line_no, inherited in enumerate(inherited_headings, 1):
        confirmed, o_line = o_heading_rows[inherited["source_unit_id"]]
        for inherited_key, confirmed_key in (
            ("declared_chapter", "declared_chapter"),
            ("title_zh", "title_zh"),
            ("source_critical_sha256", "source_critical_sha256"),
            ("source_anchor_sha256", "source_anchor_sha256"),
            ("english_title_proposal", "producer_english_title"),
            ("segments", "segments"),
        ):
            if inherited.get(inherited_key) != confirmed.get(confirmed_key):
                raise RuntimeError(f"o heading confirmation differs from the inherited heading: {inherited['source_unit_id']} / {inherited_key}")
        row = copy.deepcopy(inherited)
        row["english_title_proposal"] = confirmed["producer_english_title"]
        row["segments"] = copy.deepcopy(confirmed["segments"])
        row["mapping_status"] = confirmed["candidate_status"]
        row["retained_limits"] = confirmed["retained_limits"]
        row["representation_lineage"] = {
            "e_inherited_heading_record": source_ref(headings_path, line_no, e_proposals["producer_task_id"], sha(headings_path)),
            "o_confirmation_record": source_ref(o_use_path, o_line, o_choices["producer_task_id"], EXPECTED["o_uses"]),
        }
        headings.append(row)
    context_notes.sort(key=lambda r: (*pnum(r.get("paragraph_id", "")), r.get("record_type", "")))

    choices_path = JOB / "items.json"
    uses_path = JOB / "effective-uses.jsonl"
    exclusions_out_path = JOB / "effective-exclusion-dispositions.jsonl"
    headings_out_path = JOB / "chapter-title-adaptations.jsonl"
    unresolved_out_path = JOB / "unresolved-title-references.jsonl"
    contexts_out_path = JOB / "context-notes.jsonl"
    source_note_out_path = JOB / "source-note-correction.json"

    write_json(choices_path, items_output)
    write_jsonl(uses_path, effective_uses)
    write_jsonl(exclusions_out_path, effective_exclusions)
    write_jsonl(headings_out_path, headings)
    write_jsonl(unresolved_out_path, unresolved_out)
    write_jsonl(contexts_out_path, context_notes)
    write_json(source_note_out_path, {
        "source_id": "SRC-M3-BENDER-EIGHT-EXTREMES",
        "entry_id": "ENPR-001724",
        "old_locator": "Bender, p.49",
        "corrected_locator": "printed p.50; PDF page index 49 (zero-based)",
        "support_limit": "The phrase supports only the English constituent; it does not establish direct borrowing, eight territories, or a gloss of Ji.",
        "apply_same_value_to": ["ENPR-001724", "source notes"],
        "access_date_and_source_limits": "Retain the inherited source record; no new external access.",
        "representation_lineage": {"source_record": row_ref(62)},
    })

    def retired_key_paths(value, path="$", found=None):
        found = [] if found is None else found
        if isinstance(value, dict):
            for key, child in value.items():
                if key in {"finding_id", "finding_ids", "second_bounded_rework", "second_bounded_rework_delta"}:
                    found.append(f"{path}.{key}")
                retired_key_paths(child, f"{path}.{key}", found)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                retired_key_paths(child, f"{path}[{index}]", found)
        return found

    for label, value in (
        ("items", items_output), ("uses", effective_uses),
        ("exclusions", effective_exclusions), ("unresolved", unresolved_out),
        ("context notes", context_notes),
    ):
        remaining = retired_key_paths(value)
        if remaining:
            raise RuntimeError(f"retired finding-tracking fields remain in {label}: {remaining[:5]}")
    if any("subject" in row for row in clean_items):
        raise RuntimeError("stale predecessor subject carried into current item representation")
    if p34.get("english_surface_proposal") != "the unaffiliated cultivator and Demon Lord Shangguan Mo":
        raise RuntimeError("superseded wording remains at SU-000136-P0034")

    # Keep the precise P/C reading and source-access ranges byte-for-byte in this job.
    reading_p_out = JOB / "producer-reading-scope.json"
    reading_c_out = JOB / "counter-reading-scope.json"
    source_c_out = JOB / "counter-source-scope.json"

    # Find a unique line reference for the current P title additions and confirm the key specified by the short task.
    title_rows_by_paragraph = {r.get("paragraph_id"): r for r in final_additions if r.get("item_id") == "NOM-001646"}
    expected_seven = {
        "SU-001469-P0019", "SU-001469-P0047", "SU-001471-P0050", "SU-001472-P0058",
        "SU-001473-P0007", "SU-001473-P0009", "SU-001473-P0016",
    }
    if not expected_seven.issubset(title_rows_by_paragraph):
        raise RuntimeError("one or more seven newly-bound title anchors are missing")
    retrospective = title_rows_by_paragraph.get("SU-001757-P0049")
    if not retrospective or retrospective.get("english_surface_proposal") != "the Xiang Family Ancestor of Donglin" or retrospective.get("consumption_span") != {"start": 46, "end": 52, "surface": "东临向家老祖"}:
        raise RuntimeError("1757-P0049 full-span retrospective representation mismatch")

    # Verify the task-local identity only from the first host-managed thread.started record.
    current_task_id = thread_id_from_stdout()

    # The common note and source references are locked as direct, read-only inputs.
    inputs = {}
    def add_input(path: Path, digest: str | None = None, note: str | None = None):
        relpath = rel(path)
        actual = digest or sha(path)
        if relpath in inputs and inputs[relpath]["sha256"] != actual:
            raise RuntimeError(f"conflicting input lock for {relpath}")
        row = {"path": relpath, "sha256": actual}
        if note:
            row["note"] = note
        inputs[relpath] = row

    add_input(COMMON, EXPECTED["common"], "complete shared instructions read")
    add_input(ROOT / "AGENTS.md", None, "current workspace rules read and followed; predecessor P/C recorded an earlier digest")
    add_input(CURRENT_A, EXPECTED["current_adjudication"], "sole current adjudication entry")
    add_input(PREVIOUS_A, EXPECTED["previous_adjudication"], "specific predecessor dependency")
    add_input(P_DIR / "handoff-locks.json", EXPECTED["p_handoff"], "locked final P and exact input chain")
    add_input(C_DIR / "handoff-locks.json", EXPECTED["c_handoff"], "locked independent C and exact input chain")
    add_input(X_DIR / "handoff-locks.json", EXPECTED["x_handoff"], "locked x predecessor")
    add_input(e_hand_path, EXPECTED["e_handoff"], "locked predecessor producer inputs")
    add_input(o_hand_path, EXPECTED["o_handoff"], "locked o producer and use layer")
    for record in p_verified + c_verified:
        path = ROOT / record["path"]
        add_input(path, record["sha256"], "verified through locked P/C handoff")
    for part_no in range(1, 5):
        part_path = E_DIR / f"M3-N2N4-0078-usage-adaptation-part-{part_no:02}.jsonl"
        add_input(part_path, verify_e_locked_output(part_path), "e locked positive-use part; exact handoff digest and byte count verified")
    for path, expected, note in (
        (P_DIR / "build/choices.json", EXPECTED["p_choices"], "locked final P item choices"),
        (P_DIR / "build/use-delta.jsonl", EXPECTED["p_delta"], "locked 62-row delta replacing x delta as a whole"),
        (P_DIR / "build/final-diff.json", EXPECTED["p_diff"], "locked exact 11-row alternative projection"),
        (E_DIR / "M3-N2N4-0078-row-proposals.json", EXPECTED["e_row_proposals"], "old row proposals used only for reserved IDs/counts; no stale subject inherited"),
        (O_DIR / "M3-N2N4-0078-literary-choices.json", EXPECTED["o_choices"], "inherited producer attribution and source layer"),
        (O_DIR / "M3-N2N4-0078-use-adaptation.jsonl", EXPECTED["o_uses"], "393 source layer materialized by exact anchor"),
        (D758_PARAGRAPHS, current_paragraph_manifest_hash, "fixed D758 manifest read source"),
        (D758_CRITICAL, EXPECTED["critical_text"], "fixed D758 generated critical text"),
        (PATCHES, None, "current approved M1 patch selectors used only for bounded impact comparison"),
        (E_DIR / "M3-N2N4-0078-screened-exclusions.jsonl", verify_e_locked_output(E_DIR / "M3-N2N4-0078-screened-exclusions.jsonl"), "e handoff-locked 115 exclusions; one has a later positive disposition"),
        (E_DIR / "M3-N2N4-0078-chapter-title-adaptation.jsonl", verify_e_locked_output(E_DIR / "M3-N2N4-0078-chapter-title-adaptation.jsonl"), "e handoff-locked eight heading rows reconciled with o confirmations"),
    ):
        add_input(path, expected, note)

    output_paths = [
        choices_path, uses_path, exclusions_out_path, headings_out_path,
        unresolved_out_path, contexts_out_path, source_note_out_path,
        reading_p_out, reading_c_out, source_c_out, JOB / "compose_0078.py",
    ]
    output_records = [{"path": rel(path), "sha256": sha(path)} for path in output_paths]

    verification = {
        "representation_task_id": current_task_id,
        "mechanical_only": True,
        "current_A_hash_verified": EXPECTED["current_adjudication"],
        "P_and_C_all_locked_hashes_except_recorded_drift_verified": True,
        "agents_digest_drift": {
            "current_sha256": sha(ROOT / "AGENTS.md"),
            "predecessor_locked_hashes": sorted({d["locked_sha256"] for d in p_drifts + c_drifts + x_drifts if d["path"] == "AGENTS.md"}),
            "scope": "P/C/x handoffs cite the earlier AGENTS.md bytes; current AGENTS.md was separately read and followed.",
        },
        "paragraph_manifest_drift": {
            "predecessor_locked_sha256": EXPECTED["paragraph_manifest"],
            "D758_archive_manifest_sha256": current_paragraph_manifest_hash,
            "current_root_B571_manifest_sha256": sha(CURRENT_PARAGRAPHS),
            "D758_archive_critical_text_sha256": sha(D758_CRITICAL),
            "current_root_B571_critical_text_sha256": sha(CURRENT_CRITICAL),
            "P_reviewed_paragraph_hashes_matched": len(p_reading_scope.get("paragraphs", [])),
            "C_reviewed_paragraph_hashes_matched": len(c_reading_scope.get("actual_newly_reviewed_body_paragraphs", [])),
            "all_e_o_and_final_P_delta_anchors_checked_against_D758_manifest": True,
            "scope": "The P/C reviewed version is the archived D758 source. Current root build files are B571 and were used only for the three-selector M1 impact check.",
        },
        "three_M1_revision_selectors": m1_revision_impact,
        "current_M2_form_selectors": pending_m2_selectors,
        "complete_delta_equals_x_plus_final_diff": True,
        "o_locked_record_coverage": {
            "input_rows": len(o_uses),
            "record_type_counts": o_record_type_counts,
            "all_locked_records_accounted_for": True,
            "materialized_as": {
                "F1_short_form_replacements_on_existing_rows": 147,
                "F2_local_genitive_classifications_on_existing_rows": 206,
                "F3_additional_positive_body_anchors": 14,
                "F3_existing_name_confirmation_attached_to_existing_row": 1,
                "F3_retained_title_interfaces_attached_without_duplicate_rows": 2,
                "F4_scene_notes": 9,
                "chapter_title_confirmations": 8,
                "ENPR_projection_corrections": 6,
            },
        },
        "stable_use_id_updates": {
            "o_short_form_replacements": 147,
            "o_local_genitive_classifications": 206,
            "final_exact_english_changes": exact_change_count,
            "final_phrase_scope_updates": final_scope_updates,
        },
        "positive_layer_counts_kept_separate": {
            "e_base_positive_body_rows": 1990,
            "o_historical_additional_positive_body_anchors": 14,
            "o_retained_title_interfaces": 2,
            "final_new_title_bindings": 35,
            "no_cross_layer_net_use_total_asserted": True,
        },
        "title_status": {
            "newly_bound": 35,
            "retained_old": 2,
            "bounded_unresolved": 4,
            "unresolved_have_owner_or_english": False,
        },
        "predecessor_exclusions": {
            "source_rows": 115,
            "reclassified_positive_anchor": "SU-001412-P0063",
            "reclassification_removed_from_exclusion_state": True,
        },
        "chapter_headings": 8,
        "six_literary_tests_retained_for_all_items": 18,
        "retired_finding_tracking_keys_present": False,
        "formal_subject": None,
        "formal_acceptance": False,
        "limitations": [
            "This job materializes the locked judgments; it does not make new literary selections.",
            "Current P must confirm the actual representation; another real C must review it and A must adjudicate it.",
            "Current M2 formal bindings and standard package QA remain outstanding.",
            "No full-book zero-miss claim and no fresh exhaustive exclusion review are made.",
        ],
    }
    write_json(JOB / "mechanical-verification.json", verification)

    # Short readable handoff; this task does not produce an acceptance receipt.
    notes = """# 0078 reviewed representation handoff

Status: mechanically composed proposal only. It is not formally accepted and does not create a current subject or receipt.

## Contents

- `items.json`: all 18 locked final P choices and six tests per item, with the six P ENPR projections linked to their corresponding o records. Retired finding-ID/count metadata is removed. No old `row-proposals` subject is carried forward.
- `effective-uses.jsonl`: the source-ordered representation assembled from the 1990 e base rows, exact o edits/additions, and the final P layer. Each row retains its stable source anchor and lineage; item-root location and wider phrase consumption are separate where the source provides both.
- `effective-exclusion-dispositions.jsonl`: the inherited 115 exclusions with the one adjudicated positive reclassification carried out of the exclusion state.
- `chapter-title-adaptations.jsonl`: all eight e headings reconciled against o's locked confirmations, with both source links retained.
- `unresolved-title-references.jsonl`: four bounded unresolved spans, without an owner or English.
- `context-notes.jsonl`: inherited voice/disclosure notes and final composition notes. Explanatory composition placeholders are not serialized as English outputs.
- `counter-source-scope.json`, `producer-reading-scope.json`, `counter-reading-scope.json`: byte-preserved review/scope records.
- `source-note-correction.json`: the Bender locator correction for both ENPR-001724 and source notes.

## Boundaries retained

The 41 title spans remain 35 newly bound, 2 existing, and 4 bounded unresolved. The seven newly bound routes are explicitly present. SU-001757-P0049 consumes 东临向家老祖 at 46–52 as `the Xiang Family Ancestor of Donglin`; Wang Lin remains the remembering subject, killer, and experiencer, while P0050 remains a question and P0051 remains the woman's denial. No identity is supplied for SU-000852-P0052, SU-000861-P0020, SU-000871-P0021, or SU-000903-P0038.

The “wandering” wording is not restored at SU-000136-P0034; its effective phrase is `the unaffiliated cultivator and Demon Lord Shangguan Mo`. “Old Demon Shangguan” remains only at SU-000138-P0004 with no stable FORM. FORM-000201's actual first anchor and the Black-Clad Demon Lord surface await current M2 formal binding. No M2 subject is synthesized here.

ENPR-001712–ENPR-001730, REND-003452–REND-003461, and ENT-0744–ENT-0753 remain the already assigned identifiers; no IDs are added. Eight Extremes remains constituent support only. The Bender page locator is printed p.50 / zero-based PDF page index 49 in both required destinations, with inherited date and evidence limits.

All 393 locked o records are accounted for across existing-row updates, new/interface uses, scene notes, eight confirmed headings, and six ENPR projections. The separate layer counts remain: 1990 base rows, the historical o count of 14 additional positive body anchors, 2 retained title interfaces, and 35 new title bindings. No cross-layer net-use total is asserted. Review responsibilities and external-source access limits remain attributed in the copied scope records and locked source handoffs.

## Review still required

The actual P must confirm this assembled representation. A separate real C must review the resulting English and fidelity, then a qualified A must record disposition. This helper's mechanical checks establish hashes, spans, linkage, coverage and reproducibility only; they do not supply M3 literary acceptance or standard QA.
"""
    (JOB / "representation.md").write_text(notes, encoding="utf-8", newline="\n")

    output_paths.append(JOB / "mechanical-verification.json")
    output_paths.append(JOB / "representation.md")
    output_records = [{"path": rel(path), "sha256": sha(path)} for path in output_paths]
    handoff = {
        "schema_version": 1,
        "dossier_type": "m3-0078-reviewed-representation-helper-handoff",
        "batch_id": "M3-N2N4-0078",
        "stage": "M3",
        "representation_task_id": current_task_id,
        "status": "frozen helper output; P confirmation, independent C, A disposition and formal M2/QA remain",
        "identity_evidence": {
            "path": rel(JOB / "stdout.jsonl"),
            "thread_id": current_task_id,
            "sha256": None,
            "note": "Host-managed append log; identity taken only from its first thread.started record. No owner or request/environment ID used.",
        },
        "literary_chain": {
            "inherited_positive_use_producer_task_id": e_proposals["producer_task_id"],
            "inherited_o_producer_task_id": o_choices["producer_task_id"],
            "inherited_x_producer_task_id": x_choices["producer_task_id"],
            "current_P_task_id": p_choices["producer_task_id"],
            "current_C_task_id": c_hand["counter_reviewer_task_id"],
            "current_A_task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
            "current_representation_formal_subject": None,
            "current_representation_formal_receipt": None,
            "current_representation_accepted": False,
        },
        "inputs": list(inputs.values()),
        "recorded_input_drift": p_drifts + c_drifts + x_drifts,
        "comparison_only_sources": [
            {
                "path": rel(CURRENT_CRITICAL),
                "sha256": EXPECTED["current_b571_text"],
                "version": "B571",
                "role": "current-version comparison only; not used for the D758 representation",
            },
            {
                "path": rel(CURRENT_PARAGRAPHS),
                "sha256": EXPECTED["current_paragraph_manifest"],
                "version": "B571",
                "role": "three M1 selector impact comparison only",
            },
        ],
        "outputs": output_records,
        "mechanical_summary": verification,
        "limits": [
            "This helper is not a literary P/C/A for the assembled artifact.",
            "No full-book, zero-miss or exhaustive-exclusion claim is made.",
            "No current M2 formal subject, M3 acceptance, formal receipt or standard QA is created.",
        ],
    }
    write_json(JOB / "handoff-locks.json", handoff)
    print(json.dumps({
        "representation_task_id": current_task_id,
        "inputs_locked": len(inputs),
        "outputs_locked": len(output_records),
        "base_rows": 1990,
        "o_update_rows": 353,
        "o_positive_addition_measure": 14,
        "o_title_interfaces": 2,
        "new_title_bindings": 35,
        "unresolved_title_spans": 4,
        "formal_acceptance": False,
        "handoff_sha256": sha(JOB / "handoff-locks.json"),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
