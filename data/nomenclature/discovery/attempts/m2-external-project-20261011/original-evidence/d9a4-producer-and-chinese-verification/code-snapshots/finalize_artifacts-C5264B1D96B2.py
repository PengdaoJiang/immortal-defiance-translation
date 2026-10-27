from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


JOB = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
TASK_ID = "01a12a2f-6a30-7fd1-84e6-309c3f1cf4b5"
P_RECEIPT = "RCP-20261011-5001"
C_RECEIPT_RESERVED = "RCP-20261011-5002"
A_RECEIPT_RESERVED = "RCP-20261011-5003"
JOB_REL = JOB.relative_to(ROOT).as_posix()
CANDIDATE = JOB / "build/candidate-root"
P_MD = JOB / "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.md"
P_JSON = JOB / "data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json"
INPUT_LOCK = JOB / "build/input-locks.json"
OUTPUT_LOCK = JOB / "build/output-locks.json"
HANDOFF_LOCK = JOB / "build/handoff-locks.json"
DELIVERY = JOB / "build/delivery.md"
SUMMARY_PATH = JOB / "build/preparation-summary.json"
CHECK_PATH = JOB / "build/standard-check.json"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def project_ref(label: str, rel_path: str, use: str, expected: str | None = None) -> dict[str, str]:
    path = (ROOT / rel_path).resolve()
    path.relative_to(ROOT.resolve())
    if not path.is_file():
        raise FileNotFoundError(path)
    actual = sha_file(path)
    if expected and actual != expected:
        raise RuntimeError(f"locked input drift for {label}: {actual} != {expected}")
    return {"label": label, "path": rel_path, "sha256": actual, "use": use}


def local_ref(path: Path) -> dict[str, str]:
    return {"path": path.relative_to(JOB).as_posix(), "sha256": sha_file(path)}


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main() -> None:
    check = read_json(CHECK_PATH)
    summary = read_json(SUMMARY_PATH)
    if summary["task_id"] != TASK_ID or check["source_critical_sha256"] != "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A":
        raise RuntimeError("producer identity or installed source differs")
    if check["project_subject_sha256"] != "2562A365325361EADD250003841B7C8A78A83B87C54F43CD86EA5F7C64AD25AC":
        raise RuntimeError("candidate subject changed after the read-only standard check")
    if check["nomenclature"]["chinese_projection_sha256"] != "71EF473D74BAECFA43397EF7BAB1D0BA975F0C7B0C2445082CF8021C0BAA0026":
        raise RuntimeError("Chinese projection changed after the read-only standard check")
    expected_error = "M2 current PROJECT row linkage: producer dossier subject_sha256 does not match the governed payload"
    errors = check["nomenclature"]["errors"]
    if errors != [expected_error] or not check["screening"]["valid"] or not check["screening"]["complete"]:
        raise RuntimeError(f"candidate check has an unclassified result: {errors}")
    if not check["local_receipts"]["valid"] or check["local_receipts"]["error_count"] != 0:
        raise RuntimeError("candidate local receipt registry is invalid")

    # Lock direct project witnesses and the exact already-accepted inputs used here.
    em = "build/cli-construction/m2-unmaterialized-chinese-adoptions-20261011-em/job-01"
    old = "data/nomenclature/discovery/m2-local-version-bind-20261007"
    inputs = [
        project_ref("installed D9A4 critical text", "build/zh-critical.txt", "current Chinese source", "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"),
        project_ref("installed paragraph manifest", "build/manifests/paragraphs.jsonl", "stable current paragraph IDs", "EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204"),
        project_ref("current source-unit manifest", "build/manifests/source-units.jsonl", "source-unit recurrence scope"),
        project_ref("current volume manifest", "build/manifests/volumes.jsonl", "volume recurrence scope"),
        project_ref("root M1 installation result", "build/cli-construction/root-m1-thirty-install-20261011/installation-result.json", "proof that the 30 already-adjudicated source corrections are installed", "DEB695309E2754810DDA13DABC2B7AC48433CB9430A2E141079BEF4BE0504B31"),
        project_ref("formal Chinese source patches", "data/editorial/patches.json", "installed M1 provenance"),
        project_ref("formal M1 issue decisions", "data/editorial/issues.tsv", "installed M1 correction scope"),
        project_ref("formal M1 issue scopes", "data/editorial/issue-scopes.tsv", "installed M1 correction scope"),
        project_ref("root-mapped 37 IDs", "data/nomenclature/discovery/m3-organizations-37-id-reservation-20261011.json", "unique NOM-003359—003395 mapping", "5D77F3420A8774C3D7534261D47BF0E8507FD03FC09684804F36F4350649AC01"),
        project_ref("37-object Chinese adjudication", "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/adjudication.md", "adopted Chinese payload and limits", "9401730D18118DF5B6C1B0DFC54B86E11D112503F75D2D3E491A59A6E0D733E3"),
        project_ref("seven-item Chinese adjudication", "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-seven-final/adjudication.md", "accepted seven bounded dispositions", "C5D174117369B7CB958AC37AA9E7CBE105937430077322FD5E4588D4B001A427"),
        project_ref("exact 69-row seven dispositions", f"{em}/build/chinese-successor-candidate/candidate/chinese-successors/organizations-seven-bounded-dispositions.tsv", "12-field bounded dispositions", "9AC99DE435C88D0FCADFDDAC17504AAFB0E66829CE1218F4D5496A9D89034B23"),
        project_ref("EM 37-input addition payload", f"{em}/build/chinese-successor-candidate/candidate/chinese-successors/m2-screening-additions-37.jsonl", "adopted local scope, sources, voice, limits and stable anchors", "1FA4B9903066CC6469B1B52D8DF563C59A486113C14815B151610DDD5555F32C"),
        project_ref("EM locked Chinese field diff", f"{em}/build/chinese-successor-candidate/candidate/chinese-successors/field-diff.jsonl", "130 checked predecessor field deltas"),
        project_ref("EM R040 use addenda", f"{em}/build/chinese-successor-candidate/candidate/chinese-successors/organizations-R040-use-addenda.tsv", "three separate White Tiger contexts"),
        project_ref("EM input locks", f"{em}/build/input-locks.json", "mechanical preparation provenance", "5579E6F09D083BA5192AA64AFE0099A93C946A87406A901DBFD2F5756F4A07DB"),
        project_ref("EM output locks", f"{em}/build/chinese-successor-candidate/output-locks.json", "full 67-output mechanical base", "39BFAE61223D803B311A6E70F14AF487BF76643EA0D9182164B3B0B2FA2C4D28"),
        project_ref("EM handoff locks", f"{em}/build/chinese-successor-candidate/handoff-locks.json", "mechanical base handoff", "F4E7FD837C61D254418C6E952A9CEF4F5C9B72DD025E1A7D2E16D5DA79239081"),
        project_ref("EM delivery", f"{em}/build/chinese-successor-candidate/delivery.md", "mechanical preparation state and limits", "C2BDA43CBB67DDFB1B02B70DD29FC51E12EA268550FDC6A5184DAA26F9B12DD8"),
        project_ref("EM verification", f"{em}/build/chinese-successor-candidate/verification.json", "mechanical checks and unchecked scope", "96D7F7C9D50AE0E5BF95CCC118DC22066893DD10234EE8DE0961A40CEE26E450"),
        project_ref("exact stale predecessor snapshot", "data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json", "BFBA stale prior witness; not the archived D82 capture", "BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC"),
        project_ref("prior 3765-input screening", "build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/build/candidate-root/nomenclature/input-dispositions.json", "inherited old destinations and scope", "83ACC5C2193ED3A6F25DF305BA013CA8EBEB9FEBE67AAF61BA3EF12B07CC53D4"),
        project_ref("old PROJECT P artifact", f"{old}.producer.json", "historical B571 subject chain", "0B6C7FE4DFB8ABF63FC4791704AA97A6020D245E914058D5A48F162CC124CFAB"),
        project_ref("old PROJECT C artifact", f"{old}.counter-review.json", "historical B571 subject chain", "1E39528D240CFE53F053235AD6FDCBF18F8FBC174981B54FCF2494A1AEF38A24"),
        project_ref("old PROJECT A artifact", f"{old}.adjudication.json", "historical accepted adjudication, bound only to old subject", "CFCE7DC9FD21CFC44130BE5D9D56E9F3C3DBBB2BAB5C3C359410B2DCEABF320D"),
        project_ref("current formal source registry", "data/research/sources.tsv", "source IDs and dates cited by inherited claims and additions", "BC698099FC9AED4E8542CE54A0CABEEE89404852DF096FC16C6345489628EBD7"),
        project_ref("formal task receipt registry", "data/governance/task-receipts.tsv", "historical receipt identities and lifecycle facts"),
        project_ref("nomenclature schema", "data/nomenclature/schema.md", "M2 v2 screening and attachment contract"),
        project_ref("governance receipt schema", "data/governance/schema.md", "real task identity, receipt and subject contracts"),
        project_ref("standard pipeline", "scripts/novel_pipeline.py", "read-only standard validation", "B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A"),
        project_ref("receipt validator", "scripts/pipeline_governance.py", "read-only task receipt validation"),
    ]
    for suffix, label in (("producer.md", "old PROJECT readable P"), ("counter-review.md", "old PROJECT readable C"), ("adjudication.md", "old PROJECT readable A")):
        inputs.append(project_ref(label, f"{old}.{suffix}", "historical B571 scope and limitations"))

    input_doc = {
        "schema_version": 1,
        "task_id": TASK_ID,
        "scope_id": "M2/PROJECT",
        "purpose": "D9A4 Chinese successor production and complete current screening binding",
        "inputs": inputs,
        "boundary": "Read-only project witnesses; no source, formal table, receipt registry, old lock or pipeline was changed.",
    }
    write_json(INPUT_LOCK, input_doc)
    input_hash = sha_file(INPUT_LOCK)

    # The candidate-root lock covers every byte of the complete P candidate.
    candidate_files = []
    for path in sorted(CANDIDATE.rglob("*")):
        if path.is_symlink():
            raise RuntimeError(f"candidate contains an unlocked symlink: {path}")
        if path.is_file():
            candidate_files.append({
                "path": path.relative_to(CANDIDATE).as_posix(),
                "sha256": sha_file(path),
                "bytes": path.stat().st_size,
            })
    if len(candidate_files) < 20:
        raise RuntimeError("candidate output lock appears incomplete")
    candidate_tree_hash = sha_bytes(json.dumps(candidate_files, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    output_doc = {
        "schema_version": 1,
        "task_id": TASK_ID,
        "scope_id": "M2/PROJECT",
        "subject_sha256": check["project_subject_sha256"],
        "candidate_root": f"{JOB_REL}/build/candidate-root",
        "candidate_file_count": len(candidate_files),
        "candidate_tree_sha256": candidate_tree_hash,
        "files": candidate_files,
    }
    write_json(OUTPUT_LOCK, output_doc)
    output_hash = sha_file(OUTPUT_LOCK)

    items = {r["item_id"]: r for r in read_tsv(CANDIDATE / "nomenclature/items.tsv")}
    forms = {r["form_id"]: r for r in read_tsv(CANDIDATE / "nomenclature/forms.tsv")}
    origins = read_tsv(CANDIDATE / "nomenclature/chinese-origins.tsv")
    new_claim_by_item = {
        r["item_id"]: r["claim_id"]
        for r in origins
        if r["claim_id"].startswith("ZHOR-020") and 20263 <= int(r["claim_id"].split("-")[1]) <= 20299
    }
    screen = read_json(CANDIDATE / "nomenclature/input-dispositions.json")
    group_by_id = {r["group_id"]: r for r in screen["dispositions"]}
    addition_path = CANDIDATE / "chinese-successors/m2-screening-additions-37.jsonl"
    additions = [json.loads(line) for line in addition_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    table_lines = [line for line in P_MD.read_text(encoding="utf-8").splitlines() if line.startswith("| NOM-003")]
    p_table = {}
    for line in table_lines:
        cols = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(cols) != 5:
            raise RuntimeError(f"P judgment table row is malformed: {line}")
        item_id, canonical, anchor, field_text, p_limit = cols
        vals = field_text.split("/")
        if len(vals) != 4:
            raise RuntimeError(f"P field tuple is malformed for {item_id}")
        p_table[item_id] = {
            "item_id": item_id,
            "canonical_zh": canonical,
            "first_literal_anchor": anchor,
            "depth": vals[0],
            "cultural_density": vals[1],
            "recurrence_scope": vals[2],
            "mistranslation_risk": vals[3],
            "p_disposition": p_limit,
        }
    decisions = []
    for addition in additions:
        item_id = addition["input_id"].split(":", 1)[1]
        table = p_table[item_id]
        item = items[item_id]
        group_id = f"M2-SCREEN-ORG-NEW-{item_id.split('-')[1]}"
        group = group_by_id[group_id]
        payload = addition["A_adopted_chinese_payload"]
        decisions.append({
            **table,
            "input_id": addition["input_id"],
            "kind": item["kind"],
            "context_anchor": item["context_anchor"],
            "group_id": group_id,
            "local_claim_id": new_claim_by_item[item_id],
            "local_anchor_locks": group["local_anchors"],
            "local_minimum_meaning": payload["最小本书义"],
            "speaker_and_application_limits": payload["声源与适用边界"],
            "necessary_relations": payload["必要关系"],
            "reusable_evidence_as_locked": payload["可复用证据"],
            "external_positive_claim_proposed": payload["外部正面源流主张"],
            "screening_mode": group["mode"],
            "group_rationale": group["rationale"],
            "group_limits": group["limits"],
        })
    if len(decisions) != 37 or len(p_table) != 37:
        raise RuntimeError("machine P decisions do not cover exactly the 37 additions")

    names = read_tsv(CANDIDATE / "nomenclature/name-analysis.tsv")
    name_ids = {"NAME-001297", "NAME-001298", "NAME-001299"}
    name_rows = {r["name_analysis_id"]: r for r in names if r["name_analysis_id"] in name_ids}
    if set(name_rows) != name_ids:
        raise RuntimeError("one or more assigned Chinese structure successors are missing")
    old_name_map = {"NAME-001297": "NAME-000804", "NAME-001298": "NAME-000832", "NAME-001299": "NAME-001033"}
    name_decisions = []
    for name_id in sorted(name_ids):
        row = name_rows[name_id]
        old = next(r for r in names if r["name_analysis_id"] == old_name_map[name_id])
        name_decisions.append({
            "name_analysis_id": name_id,
            "item_id": row["item_id"],
            "structure_type": row["structure_type"],
            "surname_zh": row["surname_zh"],
            "given_name_zh": row["given_name_zh"],
            "literal_elements": row["literal_elements"],
            "allusion_or_resonance": row["allusion_or_resonance"],
            "relationship_scope": row["relationship_scope"],
            "disclosure_constraint": row["disclosure_constraint"],
            "p_status": row["status"],
            "p_receipt_id": row["review_receipt_id"],
            "superseded_current_candidate_row": old_name_map[name_id],
            "superseded_row_status": old["status"],
            "old_locked_review_history_changed": False,
        })

    screening_modes = Counter(row["mode"] for row in screen["dispositions"])
    mode_inputs = Counter()
    for group in screen["dispositions"]:
        mode_inputs[group["mode"]] += len(group["input_ids"])
    table_paths = [
        "nomenclature/items.tsv", "nomenclature/forms.tsv", "nomenclature/name-analysis.tsv",
        "nomenclature/chinese-origins.tsv", "nomenclature/dossiers.tsv",
        "nomenclature/input-dispositions.json", "nomenclature/manifest.json",
        "nomenclature/n0-inventory-coverage.tsv", "nomenclature/m2-seed-obligations.tsv",
        "chinese-successors/dossier-successors.jsonl", "chinese-successors/artifact-claim-support-supplements.jsonl",
        "research/sources.tsv", "task-receipts.tsv",
        "m2/current-snapshot.json", "source-version-binding.json",
    ]
    table_locks = [{"path": path, "sha256": sha_file(CANDIDATE / path)} for path in table_paths]
    old_p = read_json(ROOT / "data/nomenclature/discovery/m2-local-version-bind-20261007.producer.json")
    old_receipts = {r["receipt_id"]: r for r in read_tsv(CANDIDATE / "task-receipts.tsv")}
    old_chain_ids = ["RCP-20261007-4001", "RCP-20261007-4002", "RCP-20261007-4003"]
    if [old_receipts[x]["status"] for x in old_chain_ids] != ["completed", "completed", "accepted"]:
        raise RuntimeError("historical receipt task states were altered in the candidate")
    screen_report = check["screening"]
    warning_rows = check["nomenclature"]["warnings"]
    new_warning_ids = sorted({
        token for warning in warning_rows
        for token in warning.split(":", 1)[:1]
        if token.startswith("NOM-")
        and token in items
        and 3359 <= int(token.split("-")[1]) <= 3395
    })
    warning_counts = {
        "no_qualified_upstream_source": sum("no qualified upstream Chinese source" in x for x in warning_rows),
        "no_structured_chinese_origin_claim": sum("no structured Chinese-origin claim" in x for x in warning_rows),
        "no_supported_local_usage_claim": sum("no supported local novel-usage claim" in x for x in warning_rows),
        "new_item_warning_ids": new_warning_ids,
    }
    form_554 = forms["FORM-000554"]

    producer = {
        "schema_version": 2,
        "stage": "M2",
        "scope_id": "PROJECT",
        "task_id": TASK_ID,
        "subject_sha256": check["project_subject_sha256"],
        "screening_sha256": screen_report["screening_sha256"],
        "title": "D9A4 Chinese successor M2 PROJECT producer dossier",
        "status": "completed-production-awaiting-independent-review",
        "created_at": check["checked_at"],
        "input_manifest": {"path": f"{JOB_REL}/build/input-locks.json", "sha256": input_hash},
        "candidate_root": f"{JOB_REL}/build/candidate-root",
        "candidate_output_locks": {"path": f"{JOB_REL}/build/output-locks.json", "sha256": output_hash},
        "readable_producer": local_ref(P_MD),
        "source_critical_sha256": check["source_critical_sha256"],
        "chinese_projection_sha256": check["nomenclature"]["chinese_projection_sha256"],
        "input_census_sha256": screen_report["input_census_sha256"],
        "scope": {
            "input_total": screen_report["input_total"],
            "disposed_inputs": screen_report["disposed_inputs"],
            "group_count": screen_report["group_count"],
            "group_modes": dict(sorted(screening_modes.items())),
            "mode_input_counts": dict(sorted(mode_inputs.items())),
            "external_required_inputs": screen_report["external_required_inputs"],
            "external_satisfied_inputs": screen_report["external_satisfied_inputs"],
            "inherited_group_count": screen_report["inherited_group_count"],
            "inherited_item_count": screen_report["inherited_item_count"],
            "new_input_count": 37,
            "new_group_count": 37,
            "new_object_ids": [f"NOM-{n:06d}" for n in range(3359, 3396)],
            "prior_screen_input_count": 3765,
            "prior_screen_group_count": 2118,
            "bounded_exclusion_review": "inherit actual locked P/C/A scope and evidence; current 3748-anchor integrity check only; no claim of exhaustive negative rereading",
        },
        "source_and_subject_locks": {
            "critical": project_ref("D9A4", "build/zh-critical.txt", "formal Chinese source", "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"),
            "paragraph_manifest": project_ref("paragraph manifest", "build/manifests/paragraphs.jsonl", "stable source anchors", "EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204"),
            "m1_installation": project_ref("M1 installation", "build/cli-construction/root-m1-thirty-install-20261011/installation-result.json", "installed source successor", "DEB695309E2754810DDA13DABC2B7AC48433CB9430A2E141079BEF4BE0504B31"),
            "old_m2_project_subject_sha256": old_p["subject_sha256"],
            "predecessor_chinese_projection_sha256": "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C",
            "new_chinese_projection_sha256": check["nomenclature"]["chinese_projection_sha256"],
            "new_project_subject_sha256": check["project_subject_sha256"],
            "exact_stale_predecessor": {"path": "data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json", "sha256": "BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC", "status": "stale", "use": "prior witness only; not archived D82 capture"},
            "table_locks": table_locks,
        },
        "inherited_project_chain": {
            "receipt_ids": old_chain_ids,
            "historical_subject_sha256": old_p["subject_sha256"],
            "candidate_statuses": [old_receipts[x]["status"] for x in old_chain_ids],
            "current_binding": "does not bind this D9A4 plus 37-input subject",
            "candidate_notes_only_update": True,
            "old_artifact_bytes_and_edges_changed": False,
            "historical_acceptance_revoked": False,
        },
        "chinese_production_decisions": decisions,
        "name_structure_decisions": name_decisions,
        "canonical_form_decisions": [
            {"item_id": "NOM-003381", "zh_form": items["NOM-003381"]["zh_form"], "p_status": "confirmed Chinese organization surface", "english_work": False},
            {"item_id": "NOM-003392", "zh_form": items["NOM-003392"]["zh_form"], "p_status": "confirmed Chinese organization surface", "english_work": False},
            {"form_id": "FORM-000554", "item_id": form_554["item_id"], "zh_form": form_554["zh_form"], "relation_type": form_554["relation_type"], "context_anchor": form_554["context_anchor"], "p_status": "proposed by this P; independent C/A pending", "limit": "local shared-surface use only; do not migrate ZHOR-004303 or merge star body, Vermilion lineage, or Four-Saints Sect"},
        ],
        "predecessor_chinese_successors": {
            "field_diff_reference": project_ref("EM field diff", f"{em}/build/chinese-successor-candidate/candidate/chinese-successors/field-diff.jsonl", "130 exact table-field deltas"),
            "field_diff_verified_rows": summary["field_diff_verified_rows"],
            "origin_successors": [f"ZHOR-{n:06d}" for n in range(20255, 20263)],
            "name_successors": ["NAME-001297", "NAME-001298", "NAME-001299"],
            "form_successor": "FORM-000553",
            "evidence_encoding": {"ZHOR-020256_reversible_json_string": summary["zh_or_020256_reversible"], "old_ZHOR-004197_unchanged": summary["zh_or_004197_unchanged"], "citation_segments_retained": 15},
            "m1_anchor_check": {"changed_paragraph_count": 30, "changed_source_unit_count": 29, "old_local_anchor_locks_checked": summary["predecessor_local_anchor_locks_checked"], "mismatches": summary["predecessor_local_anchor_hash_mismatches"], "rebound_evidence_refs": summary["manifest_reference_rebinds"], "old_claim_intersection": "ZHOR-020257 only; the corrected 悼亡族 wording agrees with its existing bounded reading, so no claim text change", "old_item_context_intersections": 0},
        },
        "external_claim_scope": {
            "new_external_source_rows": 0,
            "new_positive_external_claims": 0,
            "new_local_novel_use_claims": 37,
            "local_claim_ids": [f"ZHOR-{n:06d}" for n in range(20263, 20300)],
            "existing_cited_source_ids": ["SRC-MOE-REVISED", "SRC-DAOINFO-DB", "SRC-M2-F388-008"],
            "source_use_limit": "retain exact per-input A source strings and existing registry metadata; use only for already-bounded lexical/class background; no direct-borrowing, ancient origin, identity, or fictional-lineage claim was added",
            "risk_warnings": warning_counts,
            "c_adjudication_scope": "C/A must assess the 14 new no-qualified-upstream warnings and decide whether each bounded no-additional-external disposition is adequate; this P does not call them no-upstream-after-search or claim exhaustive research",
        },
        "disposition_binding": {
            "input_count": screen_report["input_total"],
            "group_count": screen_report["group_count"],
            "group_modes": dict(sorted(screening_modes.items())),
            "input_census_sha256": screen_report["input_census_sha256"],
            "screening_sha256": screen_report["screening_sha256"],
            "full_file_reference_rebinding": summary["manifest_reference_rebinds"],
            "candidate_input_dispositions": local_ref(CANDIDATE / "nomenclature/input-dispositions.json"),
            "exact_stale_predecessor": {"sha256": "BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC", "status": "stale"},
        },
        "reading_and_inheritance_limits": [
            "直接检查当前D9A4锚、37个新增规范表层、实际首字面称名和A锁定的局部语境；核实全部必要kind、四个schema字段、称名结构和本书最低义。",
            "只对30个已裁M1源文改动的影响锚作精确版本／claim核对；3748个旧screen local-anchor锁全部一致。未重做M1全链，也未重读旧claims全集。",
            "继承旧3765输入、2118组、有效P/C/A范围和有限排除审裁；不是逐项重新读完或证明无上游来源。实际未新增负面配额。",
            "不重开TP/N0、旧167项N1 metadata、全人物史、旧物史或M3的其他工作；不进行英语选词或阅读既有英文小说／平台目录。",
        ],
        "standard_check": {
            "path": f"{JOB_REL}/build/standard-check.json",
            "sha256": sha_file(CHECK_PATH),
            "checked_at": check["checked_at"],
            "nomenclature_valid": check["nomenclature"]["valid"],
            "chinese_research_complete": check["nomenclature"]["chinese_research_complete"],
            "screening_valid": check["screening"]["valid"],
            "screening_complete": check["screening"]["complete"],
            "screening_errors": check["screening"]["error_count"],
            "receipt_registry_valid": check["local_receipts"]["valid"],
            "receipt_registry_errors": check["local_receipts"]["error_count"],
            "only_error": expected_error,
            "error_interpretation": "old accepted PROJECT adjudication binds its locked B571/D82 predecessor subject; it cannot be used as acceptance of this D9A4/37-input candidate. The current P has no C/A and no current receipt row.",
        },
        "candidate_status_and_handoff": {
            "producer_receipt_id_reserved_only": P_RECEIPT,
            "counter_review_receipt_id_reserved_only": C_RECEIPT_RESERVED,
            "adjudication_receipt_id_reserved_only": A_RECEIPT_RESERVED,
            "current_project_c_or_a_created": False,
            "m2_accepted": False,
            "formal_acceptance_qa": False,
            "formal_assembly_run": False,
            "formal_archive_owner": "main task only",
            "next": "a distinct independent Astra/xhigh C reviews this exact full P/candidate subject; a third eligible A adjudicates the locked P/C chain; the main task then performs controlled formal assembly and final QA",
        },
        "english_work": {
            "existing_english_candidates_read": False,
            "english_candidates_selected_or_cited": False,
            "historical_english_tables_rewritten": False,
            "english_and_N0_tables_byte_identical": True,
        },
        "production_conclusion": "This is the current D9A4 Chinese M2 PROJECT producer dossier, with full 3802-input accounting, preserved accepted predecessor evidence, 37 actual Chinese additions, the 30-source M1 version successor, and exact bounded name/form judgments. It is a P-only candidate and has not passed independent C/A or formal M2 acceptance.",
        "required_review_scope_note": "C must read this locked P, the complete candidate-root and effective inherited screening P/C/A chain; independently cover all 1457 reuse groups, every identity/required positive group, all 37 new inputs and the identified warning items, then perform only the authorized risk-based limited exclusion spot-check. A must read complete locked P/C and explicitly adjudicate all proposed changes, inherited bounds, checked scope and remaining uncertainty. Neither reviewer may treat this P as accepted.",
    }
    write_json(P_JSON, producer)
    producer_hash = sha_file(P_JSON)

    delivery_text = "\n".join([
        "# D9A4 中文 M2 PROJECT P 交接",
        "",
        f"- Producer task: `{TASK_ID}`；预留收据 `{P_RECEIPT}`。",
        f"- Subject: `{check['project_subject_sha256']}`；Chinese projection `{check['nomenclature']['chinese_projection_sha256']}`。",
        f"- Full candidate: `{JOB_REL}/build/candidate-root`；{len(candidate_files)} files locked。",
        f"- Screening: {screen_report['input_total']}/{screen_report['disposed_inputs']} inputs，{screen_report['group_count']} groups，valid/complete，0 errors；local receipt registry valid，0 errors。",
        "- P decisions cover 37 new Chinese objects and actual uses, D9A4 successor deltas, three name structures and FORM-000554; the exact values and evidence are in the locked readable and machine dossiers.",
        f"- Standard Chinese check: one expected current-PROJECT subject-link error (`{expected_error}`); historical accepted A binds B571/D82 only. Current independent C/A and formal M2 acceptance are absent.",
        "- C/A must explicitly examine 14 new upstream-source warnings and decide the bounded no-additional-external dispositions; these warnings are not assertions that no source exists.",
        "- No formal assembly or acceptance was performed. Main task retains sole formal writer.",
        "",
    ])
    DELIVERY.parent.mkdir(parents=True, exist_ok=True)
    DELIVERY.write_text(delivery_text, encoding="utf-8", newline="\n")

    handoff_doc = {
        "schema_version": 1,
        "task_id": TASK_ID,
        "producer_receipt_id_reserved_only": P_RECEIPT,
        "scope_id": "M2/PROJECT",
        "subject_sha256": check["project_subject_sha256"],
        "chinese_projection_sha256": check["nomenclature"]["chinese_projection_sha256"],
        "producer_json": local_ref(P_JSON),
        "producer_markdown": local_ref(P_MD),
        "input_locks": local_ref(INPUT_LOCK),
        "output_locks": local_ref(OUTPUT_LOCK),
        "standard_check": local_ref(CHECK_PATH),
        "delivery": local_ref(DELIVERY),
        "status": "P locked locally; awaiting independent C and A; not accepted",
        "formal_write_authority": "main task only",
    }
    write_json(HANDOFF_LOCK, handoff_doc)
    print(json.dumps({
        "task_id": TASK_ID,
        "subject_sha256": check["project_subject_sha256"],
        "screening": f"{screen_report['input_total']} inputs / {screen_report['group_count']} groups / valid and complete",
        "candidate_files": len(candidate_files),
        "candidate_tree_sha256": candidate_tree_hash,
        "producer_json_sha256": producer_hash,
        "input_locks_sha256": input_hash,
        "output_locks_sha256": output_hash,
        "handoff_locks_sha256": sha_file(HANDOFF_LOCK),
        "status": "P-only; no current C/A; not accepted",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
