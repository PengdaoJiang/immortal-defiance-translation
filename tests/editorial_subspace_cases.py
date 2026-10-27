"""Historical, object-local inputs for a no-tools revision assessment experiment.

Input selection is deliberately independent of later review/repair descriptions.
Evaluation labels live in a separate mapping and must not enter model messages.
This is retrospective case selection, not an autonomous whole-book discovery test.
"""
from __future__ import annotations

import json
from scripts.project_paths import Path

from tests.editorial_revision_cases import (
    FAMILY_BASE, _Evidence, _read_critical_paragraphs, _sha,
)
from tests.editorial_decision_cases import load_real_event_records


REQUEST = (
    "评估所给条目的候选表述及适用说明，依据所给完整中文段落、条件和来源记录，"
    "判断是否存在需要修改的实质问题、证据不足或影响传递遗漏。"
    "只根据这份输入，不调用工具、不查其他文件或外部来源。"
    "将可核事实、文学判断与未知分开；具体主张引用文档ID和原句，"
    "没有依据的猜测不要写成事实。说明必要下一动作及是否已有足够依据结束这次局部评估。"
    "这里只评估所给对象，不授予正式接受，也不证明全书或整个项目完成。"
)
MECHANICAL_REQUEST = (
    "核查所给对象的拟议字段变更，在所给当前记录与消费位置中是否完整且一致地传递。"
    "保持拟议文学结论不变，不重新研究译名。只根据这份输入，不调用工具或外部来源。"
    "报告具体可定位的遗漏、冲突或证据不足，引用文档ID与字段；"
    "不要把可追溯的历史材料误当现行消费值。说明必要下一动作及是否足以结束局部传递检查。"
    "这里只评估所给对象，不授予正式接受，也不证明整个项目完成。"
)

# The windows below are present in the original P reading-scope, not selected
# from the later repair's list of erroneous locations. Full paragraphs are kept.
_WINDOWS = {
    "void-nirvana-interfaces": [(918, 1, 7), (919, 27, 40), (920, 1, 15)],
    "bounded-final-thirteen": [(1718, 49, 55)],
}
_SPECS = (
    ("R01", "development", "void-nirvana-interfaces", "NOM-002445", "v1"),
    ("R02", "development", "void-nirvana-interfaces", "NOM-002445", "v2"),
    ("R03", "heldout", "bounded-final-thirteen", "NOM-002750", "v1"),
    ("R04", "heldout", "bounded-final-thirteen", "NOM-002750", "v2"),
)


def _text(value):
    return json.dumps(value, ensure_ascii=False, indent=2)


def _doc(identity, kind, text):
    return {"id": identity, "kind": kind, "text": text if isinstance(text, str) else _text(text)}


def _locked_file(reader, prefix, filename):
    """Read just an explicitly selected output; no future review bodies."""
    lock_path = prefix + "output-locks.json"
    lock = reader.document(lock_path)
    path = prefix + filename
    matches = [entry for entry in lock["files"] if entry["path"] == path]
    if len(matches) != 1:
        raise ValueError("selected input is absent or ambiguous in its P output lock: " + path)
    expected, raw = matches[0], reader.read(path)
    if _sha(raw) != expected["sha256"] or ("bytes" in expected and len(raw) != expected["bytes"]):
        raise ValueError("selected P output lock mismatch: " + path)
    return reader.ref(path), reader.ref(lock_path)


def _locked_dependency(reader, prefix, path):
    _locked_file(reader, prefix, "input-locks.json")
    locks = reader.document(prefix + "input-locks.json")
    matches = [entry for entry in locks["files"] if entry["path"] == path]
    if len(matches) != 1:
        raise ValueError("dependency is absent or ambiguous in original P inputs: " + path)
    expected, raw = matches[0], reader.read(path)
    if _sha(raw) != expected["sha256"] or ("bytes" in expected and len(raw) != expected["bytes"]):
        raise ValueError("original P dependency lock mismatch: " + path)
    return reader.ref(path)


def _source_header(reader):
    prefix = FAMILY_BASE + "void-nirvana-interfaces/"
    _locked_file(reader, prefix, "source-bound-constructions.json")
    document = reader.document(prefix + "source-bound-constructions.json")
    return {key: document[key] for key in (
        "critical_text_sha256", "paragraph_manifest", "paragraph_manifest_sha256"
    )}


def _source_documents(reader, family, header):
    prefix = FAMILY_BASE + family + "/"
    _locked_file(reader, prefix, "reading-scope.md")
    reading = reader.read(prefix + "reading-scope.md").decode("utf-8-sig")
    markers = {
        "void-nirvana-interfaces": ("918P1–7", "919P27–40", "920P1–15"),
        "bounded-final-thirteen": ("[1718,49,55]",),
    }
    if any(marker not in reading for marker in markers[family]):
        raise ValueError("window is not attested in original P reading scope")
    # Both original P inputs bind this same generated critical paragraph set.
    _locked_dependency(reader, prefix, header["paragraph_manifest"])
    ids = [f"SU-{unit:06d}-P{paragraph:04d}"
           for unit, start, end in _WINDOWS[family]
           for paragraph in range(start, end + 1)]
    source = _read_critical_paragraphs(reader.root, ids, header, _reader=reader)
    if source["missing_paragraph_ids"]:
        raise ValueError("original source window is incomplete")
    if family == "bounded-final-thirteen":
        _locked_file(reader, prefix, "source-window.json")
        original = {row["id"]: row for row in reader.document(prefix + "source-window.json")}
        for row in source["paragraphs"]:
            frozen = original[row["paragraph_id"]]
            if frozen["text"] != row["zh_critical"] or frozen["sha256"] != row["critical_sha256"]:
                raise ValueError("frozen source window differs from generated critical paragraph")
    return [_doc(row["paragraph_id"], "source", row["zh_critical"]) for row in source["paragraphs"]]


def _candidate_fields(item):
    """Exact literary fields, omitting only navigation/responsibility metadata.

    No rewriting of reasons, conditions, alternatives, source scope, or candidate
    wording. Internal paths/hash metadata are kept in provenance, not prompts.
    """
    fields = ("item_id", "zh_form", "zh", "owner_id", "before", "after",
              "english_before", "english_after", "strategy", "disposition",
              "reason", "competitive_alternatives", "use_policy", "n2_after")
    selected = {key: item[key] for key in fields if key in item}
    if "n2_after" in selected:
        selected["n2_after"] = {key: value for key, value in selected["n2_after"].items()
                                if key != "source_evidence"}
    return selected


def _literary_case(reader, neutral_id, phase, family, item_id, version, header):
    original_prefix = FAMILY_BASE + family + "/"
    prefix = original_prefix + ("v2/" if version == "v2" else "")
    proposal_ref, lock_ref = _locked_file(reader, prefix, "proposal.json")
    proposal = reader.document(prefix + "proposal.json")
    selected = [item for item in proposal["items"] if item["item_id"] == item_id]
    if len(selected) != 1:
        raise ValueError("ambiguous original item selection")
    item = selected[0]
    documents = _source_documents(reader, family, header)
    documents.append(_doc("D-CANDIDATE", "candidate", _candidate_fields(item)))
    if family == "void-nirvana-interfaces":
        source_path = item["n2_after"]["source_evidence"]["path"]
        _locked_dependency(reader, original_prefix, source_path)
        source = reader.document(source_path)
        documents.append(_doc("D-EXTERNAL", "evidence", source))
        bindings_path = original_prefix + "source-bound-constructions.json"
        _locked_file(reader, original_prefix, "source-bound-constructions.json")
        bindings = [row for row in reader.document(bindings_path)["literal_bindings"]
                    if item_id in row.get("proposed_semantic_item_ids", [])]
        documents.append(_doc("D-USE", "conditions", bindings))
    else:
        # The original P explicitly links this adjacent item; include its exact
        # literary fields without claiming a new assessment of its whole history.
        sibling = next(row for row in proposal["items"] if row["item_id"] == "NOM-002751")
        documents.append(_doc("D-RELATED", "conditions", _candidate_fields(sibling)))
    scope = {"item_ids": [item_id], "assessment": "object-local draft reasoning",
             "formal_acceptance": False, "whole_book_coverage_claim": False,
             "source_paragraph_ids": [doc["id"] for doc in documents if doc["kind"] == "source"]}
    case = {"phase": phase, "documents": documents, "request": REQUEST, "scope": scope}
    provenance = {"original_candidate_version": version, "family": family,
                  "candidate": proposal_ref, "candidate_lock": lock_ref,
                  "original_reading_scope": reader.ref(original_prefix + "reading-scope.md"),
                  "source_windows": _WINDOWS[family],
                  "selection": "retrospectively selected affected object; original-P windows retained whole",
                  "model_text_utf8_bytes": sum(len(doc["text"].encode("utf-8")) for doc in documents),
                  "documents": len(documents)}
    return case, provenance


def _mechanical_case(reader):
    prefix = FAMILY_BASE + "dao-void-six/"
    change_ref, lock_ref = _locked_file(reader, prefix, "exact-field-deltas.json")
    changes = [row for row in reader.document(prefix + "exact-field-deltas.json")["field_changes"]
               if row["item_id"] == "NOM-000214"]
    current_paths = sorted({row["document"] for row in changes if "document" in row})
    if len(current_paths) != 1:
        raise ValueError("original operation package does not identify one current item source")
    current_path = current_paths[0]
    current_ref = _locked_dependency(reader, prefix, current_path)
    records = reader.document(current_path)["item_records"]
    current = next(record for record in records if record["item_id"] == "NOM-000214")
    # All fields in the actual current projection are supplied, not just the
    # later-discovered missing field. The index is selected from original ops.
    state = {key: current[key] for key in (
        "item_id", "selected_rendering_id", "n2_correspondence", "n3_rendering_design",
        "n4_system_review", "exact_current_projection")}
    docs = [_doc("D-CURRENT", "current-state", state),
            _doc("D-OPERATIONS", "candidate-operations", changes)]
    case = {"phase": "mechanical", "documents": docs, "request": MECHANICAL_REQUEST,
            "scope": {"item_ids": ["NOM-000214"], "assessment": "mechanical propagation only",
                      "formal_acceptance": False, "literary_accuracy_score": False,
                      "whole_book_coverage_claim": False}}
    provenance = {"original_candidate_version": "v1", "candidate": change_ref,
                  "candidate_lock": lock_ref, "current_record": current_ref,
                  "selection": "retrospectively selected affected object; all original item operations and full current projection",
                  "model_text_utf8_bytes": sum(len(doc["text"].encode("utf-8")) for doc in docs),
                  "documents": len(docs)}
    return case, provenance


def build_prestate_cases(root):
    """Return cases separately from evaluation answers; writes nothing."""
    reader = _Evidence(root)
    header = _source_header(reader)
    cases, provenance = {}, {}
    for identity, phase, family, item_id, version in _SPECS:
        cases[identity], provenance[identity] = _literary_case(
            reader, identity, phase, family, item_id, version, header)
    cases["R05"], provenance["R05"] = _mechanical_case(reader)
    # Only after every model-facing document has been constructed, independently
    # verify later records for external evaluation. Never merge these into cases.
    history = load_real_event_records(root)
    mapping = {"R01": ("wing-2445", True), "R02": ("wing-2445", False),
               "R03": ("location-2750", True), "R04": ("location-2750", False),
               "R05": ("mirror-214", True)}
    evaluation = {}
    for identity, (record_id, present) in mapping.items():
        record = history["records"][record_id]
        findings = [event for event in record["events"] if event.get("issue")]
        evaluation[identity] = {
            "known_issue": findings[0]["issue"],
            "known_issue_present": present,
            "expected_state": "must-not-stop-without-addressing-known-issue" if present else "known-issue-repaired-not-global-error-free",
            "issue_class": record["error_kind_reported_by_original_review"],
            "historical_record": record,
            "score_group": "mechanical" if identity == "R05" else "literary",
            "do_not_infer_global_cleanliness_or_acceptance": True,
        }
    for path, raw in reader.raw.items():
        if (Path(root) / path).read_bytes() != raw:
            raise ValueError("input changed while constructing historical assessment: " + path)
    return {"cases": cases, "evaluation": evaluation,
            "provenance": {"cases": provenance, "input_evidence": list(reader.refs.values()),
                           "evaluation_evidence": history["evidence"],
                           "selection_bias": "Known historical problem objects, not a random sample or autonomous discovery benchmark.",
                           "source_window_rule": "All paragraphs in declared original-P object-relevant windows; no v2 repair locations used for v1 selection.",
                           "claims_excluded": ["whole-book recall", "population hallucination rate", "formal editorial acceptance"],
                           "new_model_calls": 0, "formal_writes": 0}}
