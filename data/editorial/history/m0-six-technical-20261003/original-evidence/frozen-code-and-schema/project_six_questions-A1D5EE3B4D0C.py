"""Mechanical six-question M1 projection; only writes fresh files beneath this job.

Reproduce with Python 3: project_six_questions.py --output-dir <fresh job subdir>.
The literary decisions and responsibility remain in the frozen P/C/A artifacts.
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path(".")
STAGE = ROOT / "build/staging/m1-source-merge-20261003-a"
PREFIX = "data/nomenclature/discovery/r1-20261003-six-source-questions."
PIPELINE_SHA = "95E807282E1CAB1A308D339A1B4E96EC34500424ED293DEABFBB92D8477C3F27"
A_LOCKS = {
    PREFIX + "adjudication.md": "D0EB43D861C9E4CFBACAF6C8B37DB9BA9913AB9B646427E656A1649A2AACB74E",
    PREFIX + "adjudication-diff.json": "C8D5B887422FEAE5C1B591C9A62BD77759F10CC82F7F65CBBDF8F8B3986B678B",
}
CHAIN = {
    "producer_task_id": "01a10160-6fc7-7db3-a970-36daeb05affb",
    "counter_reviewer_task_id": "01a10176-c17a-7722-8112-5735c22c6416",
    "adjudicator_task_id": "01a10187-442e-7c81-8e98-7db776d020b2",
}
MUTATED = ["data/editorial/patches.json", "data/editorial/issues.tsv", "data/editorial/issue-scopes.tsv"]
FIVE_P = "data/nomenclature/discovery/r1-20261003-five-n1.producer.json"
FIVE_A = "data/nomenclature/discovery/r1-20261003-five-n1.adjudication.md"
REASONS = {
    1: "仅本行空虚子校虚空子；道号及本锚称形映射，不裁其他人名。",
    2: "采用C的赵姓紫袍男子→孙姓紫袍男子，驳回P本处留疑；依据具名、同行、同次开府及宠兽回接，只将本锚有效孙姓称形接孙善。",
    3: "仅火中取粟末字校栗，保王林冒险自取元力，不套为他人冒险无所得；147P17不寒而栗来自PATCH-GLOBAL-0052的critical，不是底本栗字见证；极为苦难等周边字不动。",
    4: "完整保留第1020章 青霜？；有界不可唯一裁定结案，不认证题头正确、作者意图、青霜化身或青霖异名。",
    5: "原句不祥保留；不详是较强拟校方向但负面评价让步读法未排除；杀夺仅取得经过传闻，不证明功效有害；虚空子推测、典籍和传闻分声源，不认证灾祸功效也不无声释成确定未知。",
    6: "仅从气馁校从其内；器内能组成空间短语，但具体瓶／火山连续回指支持其内更强；保比拟，不造真实火山，不全局替换合法气馁。",
}


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def file_sha(path):
    with path.open("rb") as handle:
        h = hashlib.file_digest(handle, "sha256")
    return h.hexdigest().upper()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def create(path, data):
    path.resolve().relative_to(JOB)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(data)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        return list(reader.fieldnames), list(reader)


def append_tsv(original, header, additions):
    assert original.endswith(b"\n")
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, fieldnames=header, delimiter="\t", lineterminator="\n")
    writer.writerows(additions)
    return original + text.getvalue().encode("utf-8")


def jsonl(path):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            yield json.loads(line)


def difference(old_path, new_path, allowed_keys):
    diffs = []
    for before, after in itertools.zip_longest(jsonl(old_path), jsonl(new_path)):
        assert before is not None and after is not None, "manifest length changed"
        changed = {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}
        assert changed <= allowed_keys, (before.get("paragraph_id"), changed)
        if changed:
            diffs.append({"paragraph_id": before["paragraph_id"], "source_line": before["source_line"],
                          "before_sha256": before["critical_sha256"], "after_sha256": after["critical_sha256"],
                          "before": before["zh_critical"], "after": after["zh_critical"],
                          "patch_ids": after["patch_ids"]})
    return diffs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=JOB)
    out = parser.parse_args().output_dir.resolve()
    out.relative_to(JOB)
    candidate = out / "candidate"
    assert not candidate.exists(), "refuse to overwrite an existing candidate"
    for name in ("merge-proposal.json", "mechanical-verification.json", "pipeline-build.stdout.log", "pipeline-build.stderr.log"):
        assert not (out / name).exists(), f"refuse overwrite: {name}"
    ci = load(STAGE / "candidate-inputs.json")
    projection = load(STAGE / "source-projection-check.json")
    assert ci["added_patch_count"] == 25 and ci["added_issue_count"] == 13
    assert projection["changed_paragraphs"] == 25 and projection["exact_proposal_match"]
    assert file_sha(STAGE / "scripts/novel_pipeline.py") == PIPELINE_SHA
    for rel, sha in ci["production_prestate"].items():
        assert file_sha(ROOT / rel) == sha, f"formal prestate drift: {rel}"
    for rel, sha in ci["candidate_input_hashes"].items():
        assert file_sha(STAGE / rel) == sha, f"staging input drift: {rel}"
    for rel, sha in A_LOCKS.items():
        assert file_sha(ROOT / rel) == sha
    a = load(ROOT / (PREFIX + "adjudication-diff.json"))
    assert [d["question_number"] for d in a["decisions"]] == list(range(1, 7))
    for name, sha in a["input_locks"].items():
        assert file_sha(ROOT / (PREFIX + name)) == sha
    formal_patches = load(ROOT / MUTATED[0])
    inherited = load(STAGE / MUTATED[0])
    assert len(formal_patches["patches"]) == 370 and len(inherited["patches"]) == 395
    assert inherited["patches"][:370] == formal_patches["patches"]
    assert len([p for p in inherited["patches"] if p["status"] == "approved"]) == 383
    headers, inherited_issues = rows(STAGE / MUTATED[1])
    scope_header, inherited_scopes = rows(STAGE / MUTATED[2])
    formal_issue_header, formal_issues = rows(ROOT / MUTATED[1])
    formal_scope_header, formal_scopes = rows(ROOT / MUTATED[2])
    assert headers == formal_issue_header and scope_header == formal_scope_header
    assert inherited_issues[:len(formal_issues)] == formal_issues
    assert inherited_scopes[:len(formal_scopes)] == formal_scopes
    assert len(inherited_issues) - len(formal_issues) == 13
    assert file_sha(ROOT / "build/zh-critical.txt") == a["source_critical_sha256"]
    assert file_sha(STAGE / "build/zh-critical.txt") == projection["critical_sha256"]

    # One input replica, excluding all staging build/history output and caches.
    source_files = [STAGE / rel for rel in ("仙逆.txt", "project.json", "source-cleaning-log.md", "AGENTS.md", "README.md")]
    for directory in ("data", "docs", "scripts", "translation"):
        source_files.extend(p for p in (STAGE / directory).rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    shared_locks = {p.relative_to(STAGE).as_posix(): file_sha(p) for p in sorted(set(source_files))}
    shared_locks.update({rel: file_sha(STAGE / rel) for rel in ("candidate-inputs.json", "source-projection-check.json")})
    formal_locks = dict(ci["production_prestate"])
    formal_locks.update(A_LOCKS)
    formal_locks.update({PREFIX + name: sha for name, sha in a["input_locks"].items()})
    formal_locks.update({rel: file_sha(ROOT / rel) for rel in ("scripts/novel_pipeline.py", "scripts/pipeline_governance.py", FIVE_P, FIVE_A,
                       "build/zh-critical.txt", "build/manifests/paragraphs.jsonl", "build/manifests/source-units.jsonl", "build/manifests/volumes.jsonl", "build/manifests/paratext.jsonl")})
    baseline_lines = (STAGE / "仙逆.txt").read_bytes().decode("utf-8").split("\r\n")
    new_patches, new_issues, new_scopes, decisions = [], [], [], []
    ids = {p["patch_id"] for p in inherited["patches"]}
    issue_ids = {r["issue_id"] for r in inherited_issues}
    for d in a["decisions"]:
        number = d["question_number"]
        anchor = d["anchor"]
        scope_id = anchor.split("-P")[0].split("#")[0]
        issue_id = f"ISSUE-M1-R1-SIX-Q{number:02d}"
        assert issue_id not in issue_ids
        patch = d["patch"]
        line = patch["source_line"] if patch else d["source_line"]
        exact = patch["baseline_exact_line"] if patch else d["source_exact_line"]
        old_sha = patch["baseline_line_sha256"] if patch else d["source_line_sha256"]
        assert baseline_lines[line - 1] == exact and digest(exact.encode("utf-8")) == old_sha
        pointer = PREFIX + f"adjudication-diff.json#/decisions/{number - 1}"
        patch_id = None
        if patch:
            assert patch["baseline_sha256"] == a["baseline_sha256"] == inherited["baseline_sha256"]
            assert patch["kind"] == "replace_text" and patch["expected_occurrences"] == 1
            assert exact.count(patch["expected"]) == 1
            assert exact.replace(patch["expected"], patch["replacement"]) == patch["replacement_exact_line"]
            assert digest(patch["replacement_exact_line"].encode("utf-8")) == patch["replacement_line_sha256"]
            for prior in inherited["patches"]:
                assert prior.get("source_line") != line, "existing anchored patch intersects"
                if prior["kind"] == "replace_global":
                    assert prior["expected"] not in exact and prior["expected"] not in patch["replacement_exact_line"]
            patch_id = f"PATCH-M1-R1-SIX-L{line}"
            assert patch_id not in ids
            new_patches.append({"patch_id": patch_id, "issue_id": issue_id, "status": "approved", "kind": "replace_text",
                                "source_line": line, "expected": patch["expected"], "replacement": patch["replacement"],
                                "expected_occurrences": 1, "reason": f"仅候选实施已裁限定：{pointer}；{REASONS[number]} 当前技术任务不是新校勘或全批验收。", "depends_on": []})
        observed = patch["expected"] if patch else ("第1020章 青霜？" if number == 4 else "此界功效不祥")
        new_issues.append({"issue_id": issue_id, "severity": "high", "category": "paratext" if number == 4 else "name-form" if number in (1, 2) else "unresolved-lexical-form" if number == 5 else "lexical-form",
                           "status": "approved" if patch else "accepted", "source_location": str(line), "observed": observed,
                           "proposal": REASONS[number], "confidence": "high" if patch else "medium",
                           "evidence_or_next_action": f"已裁理由：{pointer}；adjudication.md第{number}项。受控登记由主任务落实，不新增研究待办。",
                           "notes": f"候选问题终态，非完整scope终审；主锚{anchor}。继承旧P/C/A责任及限定，不回写历史、不绑定收据。"})
        new_scopes.append({"issue_id": issue_id, "scope_id": scope_id, "relation": "repair-applied" if patch else "unresolved-source-condition",
                           "notes": f"限{anchor}；{REASONS[number]} 仅隔离候选，现行正式表与范围接受状态未改。"})
        decisions.append({"question_number": number, "anchor": anchor, "issue_id": issue_id, "patch_id": patch_id,
                          "adjudication_reason_pointer": pointer, "readable_reason_pointer": PREFIX + f"adjudication.md 第{number}项",
                          "adopted_component": d["adopted_component"], "baseline_exact_line": exact, "baseline_line_sha256": old_sha,
                          "replacement_exact_line": patch["replacement_exact_line"] if patch else None,
                          "replacement_line_sha256": patch["replacement_line_sha256"] if patch else None,
                          "disposition": d["disposition"], "consumption_limit": d.get("effective_consumption_text", d.get("consumption_limit", REASONS[number]))})

    assert len(new_patches) == 4 and len(new_issues) == len(new_scopes) == 6
    for path in source_files:
        rel = path.relative_to(STAGE).as_posix()
        if rel not in MUTATED:
            create(candidate / rel, path.read_bytes())
    (candidate / "translation").mkdir(exist_ok=True)
    final_ledger = {**inherited, "patches": inherited["patches"] + new_patches}
    create(candidate / MUTATED[0], json_bytes(final_ledger))
    create(candidate / MUTATED[1], append_tsv((STAGE / MUTATED[1]).read_bytes(), headers, new_issues))
    create(candidate / MUTATED[2], append_tsv((STAGE / MUTATED[2]).read_bytes(), scope_header, new_scopes))
    for rel, sha in shared_locks.items():
        if rel not in MUTATED and rel not in ("candidate-inputs.json", "source-projection-check.json"):
            assert file_sha(candidate / rel) == sha
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    process = subprocess.run([sys.executable, "scripts/novel_pipeline.py", "build"], cwd=candidate, env=env, capture_output=True)
    create(out / "pipeline-build.stdout.log", process.stdout)
    create(out / "pipeline-build.stderr.log", process.stderr)
    assert process.returncode == 0, process.stderr.decode("utf-8", errors="replace")

    # Compare the entire generated source; these comparisons do not judge literature.
    allowed = {"zh_critical", "critical_sha256", "patch_ids"}
    inherited_diff = difference(ROOT / "build/manifests/paragraphs.jsonl", STAGE / "build/manifests/paragraphs.jsonl", allowed)
    added_diff = difference(STAGE / "build/manifests/paragraphs.jsonl", candidate / "build/manifests/paragraphs.jsonl", allowed)
    full_diff = difference(ROOT / "build/manifests/paragraphs.jsonl", candidate / "build/manifests/paragraphs.jsonl", allowed)
    assert len(inherited_diff) == 25 and len(added_diff) == 4 and len(full_diff) == 29
    assert {x["paragraph_id"] for x in inherited_diff} == {x["paragraph_id"] for x in projection["diffs"]}
    assert {x["paragraph_id"] for x in added_diff} == {d["anchor"] for d in a["decisions"] if d["patch"]}
    assert {x["paragraph_id"] for x in full_diff} == {x["paragraph_id"] for x in inherited_diff + added_diff}
    for row in added_diff:
        d = next(d for d in a["decisions"] if d["anchor"] == row["paragraph_id"])
        assert row["before"] == d["patch"]["baseline_exact_line"] and row["after"] == d["patch"]["replacement_exact_line"]
        assert row["patch_ids"] == [next(x["patch_id"] for x in decisions if x["anchor"] == row["paragraph_id"])]
    old_lines = (STAGE / "build/zh-critical.txt").read_bytes().decode("utf-8").split("\r\n")
    new_lines = (candidate / "build/zh-critical.txt").read_bytes().decode("utf-8").split("\r\n")
    assert len(old_lines) == len(new_lines)
    assert [(b, n) for b, n in zip(old_lines, new_lines) if b != n] == [(x["before"], x["after"]) for x in added_diff]
    for rel in ("build/manifests/volumes.jsonl", "build/manifests/paratext.jsonl", "build/manifests/metadata-source.json"):
        assert file_sha(ROOT / rel) == file_sha(STAGE / rel) == file_sha(candidate / rel)
    formal_units = list(jsonl(ROOT / "build/manifests/source-units.jsonl"))
    staged_units = list(jsonl(STAGE / "build/manifests/source-units.jsonl"))
    candidate_units = list(jsonl(candidate / "build/manifests/source-units.jsonl"))
    unit_changes = []
    for old, prior, new in zip(formal_units, staged_units, candidate_units, strict=True):
        for before in (old, prior):
            changed = {k for k in before if before[k] != new[k]}
            assert changed <= {"critical_sha256", "character_count", "patch_ids"}, changed
        if prior != new:
            unit_changes.append(new["source_unit_id"])
    assert set(unit_changes) == {x["paragraph_id"].split("-P")[0] for x in added_diff}
    audit = load(candidate / "build/reports/source-audit.json")
    assert audit["structure"]["paragraphs"] == 120697 and audit["structure"]["source_units"] == 2079
    assert audit["structure"]["coverage"]["structure_signature_sha256"] == projection["source_audit"]["structure"]["coverage"]["structure_signature_sha256"]
    assert audit["structure"]["coverage"]["topology_signature_sha256"] == projection["source_audit"]["structure"]["coverage"]["topology_signature_sha256"]
    assert audit["search_index"]["valid"] and audit["patches"]["approved_patch_records"] == 387

    # Reuse standard batch partitioning from the generated manifests; no text generation here.
    sys.path.insert(0, str(candidate / "scripts"))
    spec = importlib.util.spec_from_file_location("six_candidate_pipeline", candidate / "scripts/novel_pipeline.py")
    pipeline = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = pipeline
    spec.loader.exec_module(pipeline)
    assert tuple(headers) == pipeline.ISSUE_HEADER and tuple(scope_header) == pipeline.ISSUE_SCOPE_HEADER
    pipeline.validate_patch_ledger(final_ledger, pipeline.load_config())

    def corpus_at(base):
        return pipeline.Corpus(volumes=[pipeline.Volume(**r) for r in jsonl(base / "build/manifests/volumes.jsonl")],
                               units=[pipeline.SourceUnit(**r) for r in jsonl(base / "build/manifests/source-units.jsonl")],
                               paragraphs=[pipeline.Paragraph(**r) for r in jsonl(base / "build/manifests/paragraphs.jsonl")],
                               paratext_paragraphs=[pipeline.Paragraph(**r) for r in jsonl(base / "build/manifests/paratext.jsonl")], coverage={})

    batches = pipeline.chinese_alignment_batches(corpus_at(candidate))
    assert len(batches) == 182
    assert batches == pipeline.chinese_alignment_batches(corpus_at(STAGE)) == pipeline.chinese_alignment_batches(corpus_at(ROOT))
    question_scopes = sorted({r["scope_id"] for r in new_scopes})
    changed_scopes = sorted(unit_changes)
    neighbors = sorted({f"SU-{int(s[3:]) + delta:06d}" for s in changed_scopes for delta in (-1, 0, 1)})
    direct_batches = [b["batch_id"] for b in batches if set(b["scope_ids"]) & set(question_scopes)]
    source_batches = [b["batch_id"] for b in batches if set(b["scope_ids"]) & set(changed_scopes)]
    local_batches = [b["batch_id"] for b in batches if set(b["scope_ids"]) & set(neighbors)]
    for rel, sha in formal_locks.items():
        assert file_sha(ROOT / rel) == sha, f"formal changed during projection: {rel}"
    for rel, sha in shared_locks.items():
        assert file_sha(STAGE / rel) == sha, f"shared changed during projection: {rel}"
    for path in source_files:
        rel = path.relative_to(STAGE).as_posix()
        if rel not in MUTATED:
            assert file_sha(candidate / rel) == shared_locks[rel]
    assert load(candidate / MUTATED[0])["patches"][:395] == inherited["patches"]
    for rel in MUTATED[1:]:
        assert (candidate / rel).read_bytes().startswith((STAGE / rel).read_bytes())
    output_hashes = {p.relative_to(candidate).as_posix(): file_sha(p) for p in sorted((candidate / "build").rglob("*")) if p.is_file()}
    milestones = load(candidate / "build/reports/milestones.json")
    states = {r["milestone_id"]: r["state"] for r in milestones["milestones"]}
    sun = load(ROOT / FIVE_P)["item_records"][3]
    assert sun["proposal_key"] == "N11982-C-SUN" and len(sun["wording_limits"]) == 4
    pre_note = a["decisions"][1]["effective_note_before_implementation"]
    post_note = a["decisions"][1]["effective_note_after_implementation"]
    proposal = {
        "schema_version": 1, "status": "unaccepted-technical-merge-preparation", "stage": "M1", "literary_acceptance": False,
        "literary_authority": {**CHAIN, "binding_source": "host-provided real P/C/A; original frozen A identity fields remain unchanged"},
        "technical_task_id": None, "technical_identity_binding": "host thread.started only; technical projection does not become a literary producer",
        "candidate_root": candidate.relative_to(JOB).as_posix(),
        "prevalue_locks": {"formal": formal_locks, "staging_inputs": ci["candidate_input_hashes"],
                           "candidate_inputs_sha256": shared_locks["candidate-inputs.json"], "source_projection_check_sha256": shared_locks["source-projection-check.json"],
                           "pipeline_sha256": PIPELINE_SHA},
        "patches": new_patches, "issues": new_issues, "issue_scopes": new_scopes, "decisions": decisions,
        "candidate_table_hashes": {rel: file_sha(candidate / rel) for rel in MUTATED},
        "application": {"operation": "append four patches, six issues and six issue-scopes to the inherited 25-repair candidate, never replace the formal tables with this candidate wholesale",
                        "candidate_patch_status_approved_meaning": "standard-pipeline application flag confined to isolated candidate; no formal scope approval or receipt binding",
                        "baseline_assertion": a["baseline_sha256"], "formal_patch_records_preserved": 370, "inherited_repair_records_preserved": 25,
                        "inherited_issue_records_preserved": 13, "new_patch_count": 4, "new_issue_count": 6,
                        "scope_routing_suggestions_only": {s: "unresolvable" if s in {"SU-001006", "SU-001008"} else "repaired" for s in question_scopes},
                        "scope_status_write_authorized_here": False, "receipt_registry_write_authorized_here": False},
        "impact": {"question_scopes": question_scopes, "source_changed_scopes": changed_scopes, "direct_question_batches": direct_batches,
                   "source_changed_batches": source_batches, "source_or_adjacent_input_scopes": neighbors, "source_or_adjacent_input_batches": local_batches,
                   "all_29_source_changed_scopes": sorted({x["paragraph_id"].split("-P")[0] for x in full_diff}),
                   "all_29_source_changed_batches": [b["batch_id"] for b in batches if set(b["scope_ids"]) & {x["paragraph_id"].split("-P")[0] for x in full_diff}],
                   "batch_partition_unchanged": True, "batch_count": 182,
                   "existing_global_ledger_lock_impact": "all 182 M1 batch input manifests change because three globally locked ledgers change; later dependency/receipt migration remains required, no local-scope exemption",
                   "m0": "known stale compatibility under separate review; no M0 repair or new recovery branch"},
        "sunshan_successor_suggestion": {"item_key": "N11982-C-SUN", "formal_m2_written": False, "source_progress": "candidate generated; formal patch and receipt chain not yet merged",
                                        "current_formal_note": pre_note, "after_controlled_formal_implementation_note": post_note,
                                        "apply_to": ["notes", "wording_limits"],
                                        "candidate_progress_suffix": "隔离候选已生成并通过四段精确差分核对；正式补丁及相应链尚未落实，正式定本仍为赵字。",
                                        "notes_base_sha256": digest(sun["item_record_without_stable_id"]["notes"].encode("utf-8")),
                                        "first_four_wording_limits_sha256": digest(canonical(sun["wording_limits"])),
                                        "frozen_five_n1_history_policy": "R-FIVE-02 and frozen P/C/A unchanged; new successor preserves surname/given, pronunciation, first anchor, non-elder-council limit; only this anchor changes, old Zhao is not a stable alias or new person"},
        "verification": {"pipeline_build_exit_code": process.returncode, "additional_changed_paragraphs": 4, "versus_formal_changed_paragraphs": 29,
                         "additional_unchanged_paragraphs": 120693, "versus_formal_unchanged_paragraphs": 120668,
                         "all_paragraph_ids_baseline_anchors_titles_boundaries_volumes_paratext_preserved": True,
                         "retained_question_4_and_5_no_source_change": True, "search_index_valid": True,
                         "formal_and_shared_protected_files_unchanged": True,
                         "milestone_states": states, "ready_for_full_translation": load(candidate / "build/reports/pretranslation-gate.json")["ready_for_full_translation"],
                         "full_proof_path": (out / "mechanical-verification.json").relative_to(JOB).as_posix()},
        "generated_output_hashes": output_hashes,
        "reproduction": {"script": Path(__file__).name, "script_sha256": file_sha(Path(__file__)),
                         "command": "python project_six_questions.py --output-dir <fresh subdirectory of this job>",
                         "standard_build": "python scripts/novel_pipeline.py build (cwd=candidate)",
                         "reproducibility_limit": "source text/manifests and table payload are deterministic; reports/latest/sqlite include generated time and input location/fingerprint, their listed hashes freeze this actual run"},
        "boundary": "Only six-question mechanical projection. No new literary verdict, formal merge, M2 write, gate/receipt/locked-artifact modification, delegation, M3/M4/TP5 or translation."
    }
    proof = {"schema_version": 1, "purpose": "mechanical evidence, not a new acceptance layer", "additional_diff": added_diff,
             "formal_diff": [{k:v for k,v in r.items() if k not in ("before", "after")} for r in full_diff],
             "inherited_25_diff_sha256": digest(canonical(inherited_diff)),
             "inherited_395_patch_records_sha256": digest(canonical(inherited["patches"])),
             "shared_readonly_files_count": len(shared_locks), "shared_readonly_files_manifest_sha256": digest(canonical(shared_locks)),
             "formal_protected_hashes": formal_locks, "generated_output_hashes": output_hashes,
             "new_source_changed_units": unit_changes, "all_batch_partition": batches,
             "termbase_valid": audit["termbase"]["valid"], "termbase_errors": audit["termbase"]["errors"],
             "m0_project_chain": audit["task_receipts"]["m0_project_chain"],
             "milestone_states": states, "assertions_passed": proposal["verification"]}
    create(out / "mechanical-verification.json", json_bytes(proof))
    proposal["verification"]["full_proof_sha256"] = file_sha(out / "mechanical-verification.json")
    create(out / "merge-proposal.json", json_bytes(proposal))
    print(json.dumps({"status": proposal["status"], "new_patches": 4, "new_issues": 6,
                      "additional_changed_paragraphs": 4, "versus_formal_changed_paragraphs": 29,
                      "critical_sha256": output_hashes["build/zh-critical.txt"], "batches": direct_batches,
                      "milestones": states, "proposal_sha256": file_sha(out / "merge-proposal.json")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
