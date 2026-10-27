from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

JOB = Path(__file__).resolve().parents[1]
BUILD = JOB / "build"
ROOT = JOB.parents[3]
OUT = BUILD / "candidate-root"

FB_JOB = ROOT / "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01"
FB_BUILD = FB_JOB / "build"
FB_CANDIDATE = FB_BUILD / "candidate-combination"
FB_LOCK = FB_CANDIDATE / "output-locks.json"
FD_REPORT = ROOT / "build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/independent-verification.md"
FJ_JOB = ROOT / "build/cli-construction/m2-d9a4-completion-state-producer-20261011-fj/job-01"
FJ_BUILD = FJ_JOB / "build"
FJ_CANDIDATE = FJ_BUILD / "candidate-root"
FJ_LOCK = FJ_BUILD / "output-locks.json"

EXPECTED_HASHES = {
    "fb_output_lock": "4AB385BBCB54784765B29C4C00BE39F5D84D14A5943E124630372B3DCA6175CB",
    "fd_independent_verification": "C46F3BACA4570845DE66ECC2C6C19CD71F66ED5C6EF793D0B17B8BA4FDBCB747",
    "fj_output_lock": "F92A5FB626FAA2545A7DE3F665712EB360FA845669E2B486BE52F4F9A72C5386",
}
DOSSIER_HEADER = [
    "dossier_id", "item_id", "stage", "research_batch_id", "dossier_path",
    "producer_receipt_id", "review_receipt_id", "adjudication_receipt_id",
    "status", "notes",
]
CHINESE_FIELDS = [
    "item_id", "zh_form", "kind", "first_source_unit", "context_anchor",
    "depth", "cultural_density", "recurrence_scope", "mistranslation_risk",
    "source_status", "alignment_issue_ids", "notes",
]
OWNER_PRESERVE_RELATIVE = [
    "owner-english-field-holds.jsonl", "owner-category-holds.tsv",
    "unallocated-owner-drafts.jsonl", "owner-id-map.tsv",
    "local-to-standard-id-map.tsv", "rendering-id-allocation.tsv",
    "rendering-linkage-after-combination.tsv",
    "owner-existing-term-field-drafts.tsv", "owner-existing-term-field-deltas.tsv",
    "pending-term-fields.tsv", "standard-field-confirmations.tsv",
    "source-representation-hold.jsonl", "single-field-holds-for-P.jsonl",
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def json_bytes(value: Any, pretty: bool = False) -> bytes:
    if pretty:
        return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames is None:
            raise ValueError(f"missing TSV header: {path}")
        return list(reader.fieldnames), list(reader)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                raise ValueError(f"blank JSONL line {line_number}: {path}")
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"JSONL row is not an object at {path}:{line_number}")
            rows.append(value)
    return rows


def repo_relative(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def output_relative(path: Path) -> str:
    return path.resolve().relative_to(BUILD.resolve()).as_posix()


def locator_file_path(locator: str) -> str:
    value = locator.split("#", 1)[0]
    return value.split(":", 1)[0]


def load_lock(path: Path, expected_hash: str, label: str) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    actual_hash = sha256_file(path)
    if actual_hash != expected_hash:
        raise ValueError(f"{label} lock hash mismatch: {actual_hash} != {expected_hash}")
    lock = read_json(path)
    files = lock.get("files")
    if not isinstance(files, list):
        raise ValueError(f"{label} lock has no files list")
    by_path = {}
    for entry in files:
        rel = entry.get("path")
        if not rel or rel in by_path:
            raise ValueError(f"{label} lock has missing or duplicate path: {rel!r}")
        by_path[rel] = entry
    return lock, by_path


def verify_locked_file(candidate_root: Path, rel: str, lock_files: dict[str, dict[str, Any]], label: str) -> Path:
    entry = lock_files.get(rel)
    if entry is None:
        raise ValueError(f"{label} file is absent from its locked file list: {rel}")
    path = candidate_root / Path(rel)
    if not path.is_file():
        raise ValueError(f"{label} locked file is missing: {rel}")
    if sha256_file(path) != entry.get("sha256") or path.stat().st_size != entry.get("bytes"):
        raise ValueError(f"{label} locked file changed: {rel}")
    return path


def verify_external_link(locator: str, expected_hash: str, label: str) -> tuple[bool, str]:
    rel = locator_file_path(locator)
    if not rel or not expected_hash:
        return False, rel
    path = ROOT / Path(rel)
    if not path.is_file():
        raise ValueError(f"{label} locator file is missing: {rel}")
    actual_hash = sha256_file(path)
    if actual_hash != expected_hash.upper():
        raise ValueError(f"{label} locator hash mismatch at {rel}: {actual_hash} != {expected_hash}")
    return True, rel


def add_input(registry: dict[str, dict[str, Any]], path: Path, role: str,
              expected_hash: str | None = None, lock_ref: str | None = None) -> None:
    if not path.is_file():
        raise ValueError(f"required input is missing: {path}")
    actual_hash = sha256_file(path)
    if expected_hash and actual_hash != expected_hash.upper():
        raise ValueError(f"input hash mismatch for {path}: {actual_hash} != {expected_hash}")
    rel = repo_relative(path)
    row = registry.setdefault(rel, {
        "path": rel, "sha256": actual_hash, "bytes": path.stat().st_size,
        "roles": [], "lock_references": [],
    })
    if row["sha256"] != actual_hash:
        raise ValueError(f"same input path resolved to different bytes: {rel}")
    if role not in row["roles"]:
        row["roles"].append(role)
    if lock_ref and lock_ref not in row["lock_references"]:
        row["lock_references"].append(lock_ref)


def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def write_json(path: Path, value: Any, pretty: bool = False) -> None:
    write_bytes(path, json_bytes(value, pretty))


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    write_bytes(path, b"".join(json_bytes(row) for row in rows))


def write_tsv(path: Path, header: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=header, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            if set(row) != set(header):
                raise ValueError(f"TSV row fields differ from header for {path}")
            if any("\t" in v or "\n" in v or "\r" in v for v in row.values() if isinstance(v, str)):
                raise ValueError(f"tab/newline in TSV field for {path}")
            writer.writerow(row)


def locked_fb_input(rel: str, role: str, lock_files: dict[str, dict[str, Any]],
                    registry: dict[str, dict[str, Any]]) -> Path:
    path = verify_locked_file(FB_CANDIDATE, rel, lock_files, "FB")
    add_input(registry, path, role, lock_files[rel]["sha256"],
              f"FB candidate-combination/output-locks.json:{rel}")
    return path


def locked_fj_input(rel: str, role: str, lock_files: dict[str, dict[str, Any]],
                    registry: dict[str, dict[str, Any]]) -> Path:
    path = verify_locked_file(FJ_CANDIDATE, rel, lock_files, "FJ")
    add_input(registry, path, role, lock_files[rel]["sha256"],
              f"FJ build/output-locks.json:{rel}")
    return path


def make_candidate() -> dict[str, Any]:
    BUILD.mkdir(parents=True, exist_ok=True)
    fb_lock, fb_files = load_lock(FB_LOCK, EXPECTED_HASHES["fb_output_lock"], "FB")
    fj_lock, fj_files = load_lock(FJ_LOCK, EXPECTED_HASHES["fj_output_lock"], "FJ")
    if fj_lock.get("candidate_file_count") != 68 or len(fj_files) != 68:
        raise ValueError("FJ lock does not describe the expected 68-file candidate")

    input_registry: dict[str, dict[str, Any]] = {}
    add_input(input_registry, FB_LOCK, "FB locked candidate output manifest", EXPECTED_HASHES["fb_output_lock"])
    add_input(input_registry, FD_REPORT, "FD independent verification report reused as specified",
              EXPECTED_HASHES["fd_independent_verification"])
    add_input(input_registry, FJ_LOCK, "FJ 68-file candidate output manifest", EXPECTED_HASHES["fj_output_lock"])
    for path, role in [
        (FB_BUILD / "handoff.md", "FB handoff"),
        (FB_BUILD / "reconciliation-report.md", "FB reconciliation report"),
        (ROOT / "AGENTS.md", "repository instructions"),
        (ROOT / "data/nomenclature/schema.md", "current nomenclature schema"),
        (ROOT / "scripts/novel_pipeline.py", "current standard-library pipeline contract"),
    ]:
        add_input(input_registry, path, role)

    member_path = locked_fb_input("materialization/m3-package-membership-after-reservations.tsv", "18-package membership", fb_files, input_registry)
    dossier_path = locked_fb_input("nomenclature/dossiers.tsv", "standard dossiers.tsv base", fb_files, input_registry)
    selection_path = locked_fb_input("nomenclature/english-main-selections.tsv", "current FB main-selection surface", fb_files, input_registry)
    rendering_path = locked_fb_input("nomenclature/rendering-candidates.tsv", "selected REND candidate payloads", fb_files, input_registry)
    actual_uses_path = locked_fb_input("materialization/actual-use-payloads.jsonl", "full aggregate actual-use payload", fb_files, input_registry)
    use_counts_path = locked_fb_input("materialization/actual-use-payload-counts.tsv", "aggregate route counts", fb_files, input_registry)
    items_path = locked_fj_input("nomenclature/items.tsv", "FJ Chinese-field reference only", fj_files, input_registry)
    forms_path = locked_fj_input("nomenclature/forms.tsv", "FJ Chinese form reference only", fj_files, input_registry)

    _, membership = read_tsv(member_path)
    dossier_header, old_dossiers = read_tsv(dossier_path)
    _, selections = read_tsv(selection_path)
    _, renderings = read_tsv(rendering_path)
    _, fj_items = read_tsv(items_path)
    _, fj_forms = read_tsv(forms_path)
    _, use_route_counts = read_tsv(use_counts_path)
    if dossier_header != DOSSIER_HEADER:
        raise ValueError("FB dossiers.tsv header differs from the current schema header")
    if len(membership) != 3355 or len({r["item_id"] for r in membership}) != 3355:
        raise ValueError("FB membership is not 3355 unique items")
    if len({r["package"] for r in membership}) != 18:
        raise ValueError("FB membership does not contain exactly 18 packages")
    if len(selections) != 3355 or len({r["item_id"] for r in selections}) != 3355:
        raise ValueError("FB main-selection surface is not exactly 3355 unique items")

    member_by_id = {r["item_id"]: r for r in membership}
    selection_by_id = {r["item_id"]: r for r in selections}
    fj_item_by_id = {r["item_id"]: r for r in fj_items}
    if set(member_by_id) != set(selection_by_id) or not set(member_by_id) <= set(fj_item_by_id):
        raise ValueError("FB and FJ member ID sets do not align")
    if any(member_by_id[i]["kind"] != fj_item_by_id[i]["kind"] for i in member_by_id):
        raise ValueError("FB package kind differs from FJ Chinese item kind")

    existing_batches = {r["research_batch_id"] for r in old_dossiers if r["research_batch_id"]}
    existing_dos_ids = {r["dossier_id"] for r in old_dossiers}
    dos_numbers = []
    for row in old_dossiers:
        match = re.fullmatch(r"DOS-([0-9]{6})", row["dossier_id"])
        if not match:
            raise ValueError(f"invalid existing DOS ID: {row['dossier_id']}")
        dos_numbers.append(int(match.group(1)))
    if len(existing_dos_ids) != len(old_dossiers):
        raise ValueError("duplicate DOS IDs in FB dossiers.tsv")
    max_dos = max(dos_numbers)
    old_m3 = [r for r in old_dossiers if r["stage"] == "M3"]
    if len(old_m3) != 1526 or any(r["status"] != "superseded" for r in old_m3):
        raise ValueError("FB base does not retain 1526 superseded M3 rows")

    package_order = []
    package_members: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in membership:
        if row["package"] not in package_members:
            package_order.append(row["package"])
        package_members[row["package"]].append(row)
    package_id = {}
    for package in package_order:
        batch_id = f"M3-N2N4-20261011-{package.upper()}"
        if not re.fullmatch(r"M3-N2N4-[A-Z0-9][A-Z0-9-]{0,63}", batch_id):
            raise ValueError(f"package ID violates pipeline contract: {batch_id}")
        if batch_id in existing_batches:
            raise ValueError(f"package ID already exists in frozen FB table: {batch_id}")
        package_id[package] = batch_id

    sorted_members = sorted(membership, key=lambda r: r["item_id"])
    dos_for_item = {r["item_id"]: f"DOS-{max_dos + i:06d}" for i, r in enumerate(sorted_members, 1)}
    if len(set(dos_for_item.values())) != 3355 or set(dos_for_item.values()) & existing_dos_ids:
        raise ValueError("DOS preallocation is not unique")

    rendering_by_id = {}
    for row in renderings:
        if row["rendering_id"] in rendering_by_id:
            raise ValueError(f"duplicate REND ID: {row['rendering_id']}")
        rendering_by_id[row["rendering_id"]] = row
    if sum(bool(r["rendering_id"]) for r in selections) != 3348 or sum(not r["rendering_id"] for r in selections) != 7:
        raise ValueError("expected 3348 selected REND links and seven unlinked held expressions")
    for row in selections:
        if row["rendering_id"]:
            candidate = rendering_by_id.get(row["rendering_id"])
            if not candidate or candidate["item_id"] != row["item_id"] or candidate["english_form"] != row["english_main"]:
                raise ValueError(f"selected REND does not match current main row: {row['item_id']}")
        elif row["english_main"]:
            raise ValueError(f"unlinked expression has a current canonical main: {row['item_id']}")

    unallocated_owner_ids = {r["item_id"] for r in selections if not r["standard_owner_id"]}
    expected_unallocated = {"NOM-000929", "NOM-001934", "NOM-002134", "NOM-002989"}
    if unallocated_owner_ids != expected_unallocated:
        raise ValueError(f"four unallocated owner interfaces changed: {sorted(unallocated_owner_ids)}")
    owner_holds = read_jsonl(locked_fb_input("materialization/owner-english-field-holds.jsonl", "24 English holds preserved", fb_files, input_registry))
    owner_drafts = read_jsonl(locked_fb_input("materialization/unallocated-owner-drafts.jsonl", "four unresolved category drafts preserved", fb_files, input_registry))
    if len(owner_holds) != 24 or {r["item_id"] for r in owner_drafts} != expected_unallocated:
        raise ValueError("FB hold/category draft coverage changed")

    forms_by_item: dict[str, list[dict[str, str]]] = defaultdict(list)
    active_ids = set(member_by_id)
    for form in fj_forms:
        if form["item_id"] in active_ids:
            forms_by_item[form["item_id"]].append(form)
    if sum(map(len, forms_by_item.values())) != 550:
        raise ValueError("expected 550 FJ Chinese form rows for the active M3 members")

    p_pairs: set[tuple[str, str]] = set()
    a_pairs: set[tuple[str, str]] = set()
    p_paths: dict[str, str] = {}
    a_paths: dict[str, str] = {}
    for item_id, selection in selection_by_id.items():
        member = member_by_id[item_id]
        for locator, digest, label in [
            (selection["selection_locator"], selection["selection_source_sha256"], f"P {item_id}"),
            (selection["effective_A_path"], selection["effective_A_sha256"], f"selection A {item_id}"),
            (member["effective_package_A_path"], member["effective_package_A_sha256"], f"membership A {item_id}"),
        ]:
            if locator and digest:
                _, rel = verify_external_link(locator, digest, label)
                pair = (rel, digest.upper())
                if label.startswith("P "):
                    p_pairs.add(pair)
                    p_paths[rel] = digest.upper()
                else:
                    a_pairs.add(pair)
                    a_paths[rel] = digest.upper()
    for rel, digest in p_paths.items():
        add_input(input_registry, ROOT / rel, "FB current P source locator", digest)
    for rel, digest in a_paths.items():
        add_input(input_registry, ROOT / rel, "FB effective package/local A source", digest)

    after_by_package: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for package_dir in sorted((FB_CANDIDATE / "packages").iterdir()):
        if not package_dir.is_dir():
            continue
        package = package_dir.name
        if package not in package_id:
            raise ValueError(f"after-consumer directory has no current group: {package}")
        for source in sorted(x for x in package_dir.rglob("*") if x.is_file()):
            source_rel = source.relative_to(FB_CANDIDATE).as_posix()
            verify_locked_file(FB_CANDIDATE, source_rel, fb_files, "FB")
            add_input(input_registry, source, f"FB {package} after-consumer payload",
                      sha256_file(source), f"FB candidate-combination/output-locks.json:{source_rel}")
            target_rel = Path("packages") / package_id[package] / "after-consumer-sources" / source.relative_to(package_dir)
            write_bytes(OUT / target_rel, source.read_bytes())
            after_by_package[package].append({
                "source_path": repo_relative(source),
                "candidate_path": (Path("candidate-root") / target_rel).as_posix(),
                "sha256": sha256_file(source),
                "bytes": source.stat().st_size,
            })

    preserved_owner = []
    owner_mat = FB_CANDIDATE / "materialization"
    owner_sources = owner_mat / "owner-preparation-sources"
    owner_source_files = sorted(x for x in owner_sources.rglob("*") if x.is_file())
    preserve_sources: list[tuple[Path, str]] = []
    for rel in OWNER_PRESERVE_RELATIVE:
        source = owner_mat / rel
        if not source.is_file():
            raise ValueError(f"required owner carry source is missing: {rel}")
        preserve_sources.append((source, f"materialization/{rel}"))
    for source in owner_source_files:
        preserve_sources.append((source, f"materialization/owner-preparation-sources/{source.relative_to(owner_sources).as_posix()}"))
    for source, source_rel in preserve_sources:
        verify_locked_file(FB_CANDIDATE, source_rel, fb_files, "FB")
        add_input(input_registry, source, "FB owner hold/draft/allocation preserved unchanged",
                  sha256_file(source), f"FB candidate-combination/output-locks.json:{source_rel}")
        target_rel = Path("preserved-owner-inputs") / Path(source_rel).relative_to("materialization")
        write_bytes(OUT / target_rel, source.read_bytes())
        preserved_owner.append({
            "source_path": repo_relative(source),
            "candidate_path": (Path("candidate-root") / target_rel).as_posix(),
            "sha256": sha256_file(source),
            "bytes": source.stat().st_size,
        })

    actual_by_item: dict[str, list[dict[str, Any]]] = defaultdict(list)
    unrouted = []
    route_counts = Counter()
    unrouted_route_counts = Counter()
    aggregate_rows = association_links = multi_item_rows = cross_package_rows = 0
    seen_keys = set()
    with actual_uses_path.open("r", encoding="utf-8") as stream:
        for source_line, line in enumerate(stream, 1):
            if not line.strip():
                raise ValueError(f"blank aggregate-use line {source_line}")
            record = json.loads(line)
            aggregate_rows += 1
            route = str(record.get("route", ""))
            route_counts[route] += 1
            number = record.get("record_number")
            key = f"{route}:{number}:line-{source_line}" if number is not None else f"{route}:line-{source_line}"
            if key in seen_keys:
                raise ValueError(f"duplicate aggregate source key: {key}")
            seen_keys.add(key)
            associated = record.get("associated_item_ids") or []
            if not isinstance(associated, list):
                raise ValueError(f"associated_item_ids is not an array at line {source_line}")
            linked = []
            for item_id in [record.get("item_id") or "", *associated]:
                if item_id and item_id not in member_by_id:
                    raise ValueError(f"aggregate use points outside active 3355: {item_id}")
                if item_id and item_id not in linked:
                    linked.append(item_id)
            linked.sort()
            if len(linked) > 1:
                multi_item_rows += 1
            if len({member_by_id[i]["package"] for i in linked}) > 1:
                cross_package_rows += 1
            association_links += len(linked)
            wrapper = {
                "source_path": repo_relative(actual_uses_path),
                "source_line_1_based": source_line,
                "source_record_key": key,
                "linked_item_ids": linked,
                "source_record": record,
            }
            if not linked:
                wrapper["disposition"] = "retained-unassigned: no item_id or associated_item_ids"
                unrouted.append(wrapper)
                unrouted_route_counts[route] += 1
            else:
                for item_id in linked:
                    item_wrapper = dict(wrapper)
                    item_wrapper["association_for_member"] = item_id
                    item_wrapper["association_basis"] = "item_id" if record.get("item_id") == item_id else "associated_item_ids"
                    actual_by_item[item_id].append(item_wrapper)

    if aggregate_rows != 43723 or len(unrouted) != 6459:
        raise ValueError(f"aggregate-use coverage mismatch: rows={aggregate_rows}, unassigned={len(unrouted)}")
    if sum(route_counts.values()) != sum(int(r["record_count"]) for r in use_route_counts):
        raise ValueError("aggregate-use totals differ from FB route-count table")
    for row in use_route_counts:
        if route_counts[row["route"]] != int(row["record_count"]):
            raise ValueError(f"aggregate-use route count mismatch: {row['route']}")

    member_payloads = {}
    selection_diffs = []
    for member in sorted_members:
        item_id = member["item_id"]
        selection = selection_by_id[item_id]
        chinese = {field: fj_item_by_id[item_id][field] for field in CHINESE_FIELDS}
        if member["selected_english_main"] != selection["english_main"]:
            selection_diffs.append(item_id)
        a_refs = []
        for role, source_row, path_field, hash_field, id_field in [
            ("FB membership effective package A", member, "effective_package_A_path", "effective_package_A_sha256", "effective_package_A_id"),
            ("FB current selection effective A", selection, "effective_A_path", "effective_A_sha256", None),
        ]:
            source_path, source_hash = source_row.get(path_field, ""), source_row.get(hash_field, "")
            if source_path and source_hash:
                verified, _ = verify_external_link(source_path, source_hash, f"{role} {item_id}")
                a_refs.append({
                    "role": role, "path": source_path, "sha256": source_hash.upper(),
                    "hash_verified": verified,
                    "raw_membership_id_value": member.get(id_field, "") if id_field else None,
                })
        p_locator, p_hash = selection.get("selection_locator", ""), selection.get("selection_source_sha256", "")
        p_verified, p_file = (False, "")
        if p_locator and p_hash:
            p_verified, p_file = verify_external_link(p_locator, p_hash, f"current P selection {item_id}")
        rendering = rendering_by_id.get(selection["rendering_id"]) if selection["rendering_id"] else None
        member_payloads[item_id] = {
            "preparation_status": "mechanical M3 dossier member preparation; not accepted",
            "item_id": item_id,
            "dossier_id_preallocated": dos_for_item[item_id],
            "original_package": member["package"],
            "research_batch_id_preallocated": package_id[member["package"]],
            "fb_membership_after_reservations": member,
            "fb_current_main_selection_surface": selection,
            "current_selected_rendering_candidate": rendering,
            "m2_chinese_reference_status": "FJ candidate Chinese fields only; not a formal or accepted M2 snapshot",
            "m2_chinese_fields_from_fj_candidate": chinese,
            "m2_chinese_forms_from_fj_candidate": forms_by_item.get(item_id, []),
            "m2_prior_dossier_ids_from_fb_membership": member.get("m2_dossier_ids", ""),
            "m2_binding": {
                "status": "pending formal accepted M2 successor; FJ candidate is not the current M2 snapshot",
                "accepted_snapshot_sha256": None,
                "accepted_chinese_projection_sha256": None,
            },
            "p_source_reference": {
                "locator": p_locator, "sha256": p_hash,
                "resolved_file_path": p_file, "file_hash_verified": p_verified,
            },
            "effective_a_references": a_refs,
            "fb_local_overlay_projection": {
                "id": member.get("effective_local_overlay_id", ""),
                "kind": member.get("effective_local_overlay_kind", ""),
            },
            "owner_assignment_from_fb_current_surface": {
                "standard_owner_id": selection.get("standard_owner_id", ""),
                "field_source": "FB current english-main-selections.tsv; FJ owner pointers are not imported",
            },
            "aggregate_actual_use_records": actual_by_item.get(item_id, []),
            "source_selection_difference_note": (
                "Both FB source fields are preserved. The current main-selection surface supplies the current "
                "selection/hold/conditional expression; the membership field remains the exact grouping projection."
                if member["selected_english_main"] != selection["english_main"] else ""
            ),
            "after_consumer_source_paths": [
                row["candidate_path"] for row in after_by_package.get(member["package"], [])
            ],
        }

    table_rows = []
    membership_lines = {r["item_id"]: i + 2 for i, r in enumerate(membership)}
    for member in sorted_members:
        item_id = member["item_id"]
        batch_id = package_id[member["package"]]
        payload_path = (
            Path("build/cli-construction") / JOB.parent.name / JOB.name /
            "build/candidate-root/packages" / batch_id / "members.jsonl"
        ).as_posix()
        notes = (
            "Mechanical package/DOS preallocation only; awaiting accepted current M2 successor and real package "
            "producer, counter-review, and adjudication. dossier_path and receipt fields remain blank. "
            f"Member payload: {payload_path}."
        )
        table_rows.append({
            "dossier_id": dos_for_item[item_id], "item_id": item_id, "stage": "M3",
            "research_batch_id": batch_id, "dossier_path": "", "producer_receipt_id": "",
            "review_receipt_id": "", "adjudication_receipt_id": "", "status": "unresolved",
            "notes": notes,
        })

    old_table_bytes = dossier_path.read_bytes()
    if old_table_bytes and not old_table_bytes.endswith((b"\n", b"\r")):
        old_table_bytes += b"\n"
    appended = bytearray()
    for row in table_rows:
        values = [row[field] for field in DOSSIER_HEADER]
        if any("\t" in v or "\n" in v or "\r" in v for v in values):
            raise ValueError("invalid tab/newline in new dossier row")
        appended.extend(("\t".join(values) + "\n").encode("utf-8"))
    write_bytes(OUT / "nomenclature/dossiers.tsv", old_table_bytes + bytes(appended))

    package_map = []
    for package in package_order:
        rows = sorted(package_members[package], key=lambda r: r["item_id"])
        package_map.append({
            "original_package": package,
            "research_batch_id": package_id[package],
            "member_count": str(len(rows)),
            "first_item_id": rows[0]["item_id"],
            "last_item_id": rows[-1]["item_id"],
            "member_payload_path": f"build/cli-construction/{JOB.parent.name}/{JOB.name}/build/candidate-root/packages/{package_id[package]}/members.jsonl",
        })
    dossier_map = []
    for order, member in enumerate(sorted_members, 1):
        item_id = member["item_id"]
        selection = selection_by_id[item_id]
        dossier_map.append({
            "dossier_id": dos_for_item[item_id],
            "item_id": item_id,
            "original_package": member["package"],
            "research_batch_id": package_id[member["package"]],
            "source_membership_tsv_line": str(membership_lines[item_id]),
            "allocation_order_by_item_id": str(order),
            "current_rendering_id": selection.get("rendering_id", ""),
            "current_standard_owner_id": selection.get("standard_owner_id", ""),
            "dossier_status": "unresolved",
        })
    write_tsv(OUT / "package-id-map.tsv",
              ["original_package", "research_batch_id", "member_count", "first_item_id", "last_item_id", "member_payload_path"],
              package_map)
    write_tsv(OUT / "dossier-id-map.tsv",
              ["dossier_id", "item_id", "original_package", "research_batch_id", "source_membership_tsv_line",
               "allocation_order_by_item_id", "current_rendering_id", "current_standard_owner_id", "dossier_status"],
              dossier_map)
    for package in package_order:
        rows = sorted(package_members[package], key=lambda r: r["item_id"])
        write_jsonl(OUT / "packages" / package_id[package] / "members.jsonl",
                    [member_payloads[r["item_id"]] for r in rows])
    write_jsonl(OUT / "unrouted-actual-use-records.jsonl", unrouted)
    write_json(OUT / "preserved-owner-inputs/index.json", {
        "status": "preserved verbatim; pending proposals and holds are not applied",
        "files": preserved_owner,
    }, pretty=True)

    package_manifests = []
    for package in package_order:
        batch_id = package_id[package]
        rows = sorted(package_members[package], key=lambda r: r["item_id"])
        a_refs = {}
        for row in rows:
            for ref in member_payloads[row["item_id"]]["effective_a_references"]:
                key = (ref["path"], ref["sha256"])
                entry = a_refs.setdefault(key, {
                    "path": ref["path"], "sha256": ref["sha256"], "roles": [], "member_reference_count": 0,
                })
                if ref["role"] not in entry["roles"]:
                    entry["roles"].append(ref["role"])
                entry["member_reference_count"] += 1
        package_manifest = {
            "preparation_status": "isolated M3 package membership and payload; not a literary P/C/A dossier",
            "original_package": package,
            "research_batch_id_preallocated": batch_id,
            "member_count": len(rows),
            "current_main_selection_rows": len(rows),
            "selected_rendering_links": sum(bool(selection_by_id[r["item_id"]]["rendering_id"]) for r in rows),
            "unlinked_held_expression_rows": sum(not bool(selection_by_id[r["item_id"]]["rendering_id"]) for r in rows),
            "member_payload_path": f"packages/{batch_id}/members.jsonl",
            "after_consumer_sources": after_by_package.get(package, []),
            "effective_a_references_by_layer": sorted(a_refs.values(), key=lambda x: (x["path"], x["sha256"])),
            "aggregate_actual_use_member_associations": sum(
                len(member_payloads[r["item_id"]]["aggregate_actual_use_records"]) for r in rows
            ),
            "current_m2_binding": "pending formal accepted M2 successor; no future hash or receipt supplied",
            "package_chain": "not created; producer confirmation and distinct counter-review/adjudication remain outstanding",
        }
        write_json(OUT / "packages" / batch_id / "package-preparation.json", package_manifest, pretty=True)
        package_manifests.append(package_manifest)

    selected_links = sum(bool(r["rendering_id"]) for r in selections)
    use_summary = {
        "aggregate_source_record_rows": aggregate_rows,
        "aggregate_source_records_with_explicit_member_association": aggregate_rows - len(unrouted),
        "aggregate_source_records_without_structured_member_association": len(unrouted),
        "association_links_across_active_members": association_links,
        "source_records_with_multiple_member_associations": multi_item_rows,
        "source_records_associated_with_multiple_packages": cross_package_rows,
        "route_record_counts": dict(sorted(route_counts.items())),
        "unassigned_route_record_counts": dict(sorted(unrouted_route_counts.items())),
        "count_semantics": "aggregate source-record and association counts; not a unique-use count",
    }
    pending_path = locked_fb_input("materialization/current-version-binding-pending.json",
                                   "FB frozen M2-binding status reference", fb_files, input_registry)
    pending = read_json(pending_path)
    current_m1 = pending.get("current_M1", {})
    manifest = {
        "schema_version": 1,
        "artifact_type": "m3-package-membership-and-dossier-id-preparation",
        "preparation_status": "unaccepted isolated candidate",
        "current_m2_binding": {
            "status": "pending formal accepted M2 successor; frozen FB source states current snapshot stale",
            "accepted_snapshot_sha256": None,
            "accepted_chinese_projection_sha256": None,
            "current_installed_m1": {"label": current_m1.get("label", ""), "sha256": current_m1.get("sha256", "")},
            "fj_role": "Chinese-field reference only; its candidate root is not a formal M2 snapshot",
        },
        "package_count": len(package_order),
        "member_count": len(membership),
        "package_ids": [
            {"original_package": p, "research_batch_id": package_id[p], "member_count": len(package_members[p])}
            for p in package_order
        ],
        "dossier_table": {
            "historical_row_count_preserved": len(old_dossiers),
            "historical_m3_superseded_rows_preserved": len(old_m3),
            "new_unresolved_rows": len(table_rows),
            "new_dossier_id_first": min(dos_for_item.values()),
            "new_dossier_id_last": max(dos_for_item.values()),
            "new_dossier_fields_left_blank": ["dossier_path", "producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"],
            "new_row_status": "unresolved",
        },
        "current_fb_selection_surface": {
            "member_rows": len(selections),
            "selected_rendering_links": selected_links,
            "unlinked_held_expression_rows": len(selections) - selected_links,
            "membership_projection_selection_field_differs_on": len(selection_diffs),
            "field_priority": "preserve both; current main-selection surface supplies current selection/hold/conditions while membership-after-reservations supplies grouping and raw projection",
        },
        "preserved_constraints": {
            "english_field_holds": len(owner_holds),
            "unallocated_owner_category_interfaces": len(owner_drafts),
            "unallocated_owner_item_ids": sorted(unallocated_owner_ids),
            "owner_preparation_sources_copied_unchanged": len(owner_source_files),
            "no_new_owner_or_rendering_ids_allocated": True,
        },
        "chinese_fields": {
            "active_members_referenced": len(membership),
            "fj_item_rows_in_reference_candidate": len(fj_items),
            "active_form_rows_in_reference_candidate": sum(map(len, forms_by_item.values())),
            "fj_items_outside_fb_active_membership_not_imported": len(fj_items) - len(membership),
            "fj_forms_outside_fb_active_membership_not_imported": len(fj_forms) - sum(map(len, forms_by_item.values())),
            "included_item_fields": CHINESE_FIELDS,
            "excluded_non_chinese_owner_or_research_fields": ["research_status", "canonical_owner_id"],
        },
        "source_links": {
            "verified_unique_current_P_file_hash_pairs": len(p_pairs),
            "verified_unique_effective_A_file_hash_pairs": len(a_pairs),
            "organization_37_membership_raw_A_id_note": "The exact FB membership value is preserved; path and SHA are the verified A link. Literal value adjudication is not used as a package ID.",
        },
        "aggregate_actual_use_payload": use_summary,
        "after_consumer_file_count": sum(map(len, after_by_package.values())),
        "after_consumer_bytes": sum(x["bytes"] for files in after_by_package.values() for x in files),
        "not_created": [
            "new English research or English selection",
            "new literary P/C/A judgments",
            "future M2 snapshot or projection hash",
            "producer/reviewer/adjudicator receipt IDs",
            "formal M3 acceptance or formal table write",
        ],
    }
    write_json(OUT / "manifest.json", manifest, pretty=True)

    for row in input_registry.values():
        row["roles"].sort()
        row["lock_references"].sort()
    input_lock = {
        "schema_version": 1,
        "status": "frozen-source-reference",
        "locked_parent_inputs": {
            "FB_candidate_output_locks_sha256": EXPECTED_HASHES["fb_output_lock"],
            "FD_independent_verification_sha256_reused": EXPECTED_HASHES["fd_independent_verification"],
            "FJ_68_file_candidate_output_locks_sha256": EXPECTED_HASHES["fj_output_lock"],
        },
        "source_file_count": len(input_registry),
        "sources": [input_registry[k] for k in sorted(input_registry)],
    }
    write_json(BUILD / "input-locks.json", input_lock, pretty=True)
    write_bytes(BUILD / "handoff.md", build_handoff(manifest, use_summary, input_lock).encode("utf-8"))

    output_files = sorted(
        (p for p in BUILD.rglob("*") if p.is_file() and p != BUILD / "output-locks.json"),
        key=output_relative,
    )
    entries = [{"path": output_relative(p), "sha256": sha256_file(p), "bytes": p.stat().st_size} for p in output_files]
    tree = "".join(f'{x["path"]}\t{x["sha256"]}\t{x["bytes"]}\n' for x in entries).encode("utf-8")
    output_lock = {
        "schema_version": 1,
        "status": "locked mechanical preparation; not literary acceptance",
        "candidate_root": repo_relative(OUT),
        "file_count": len(entries),
        "files": entries,
        "candidate_tree_sha256": sha256_bytes(tree),
        "self_hash_note": "This output-locks.json is excluded from its own file list to avoid a recursive digest.",
    }
    write_json(BUILD / "output-locks.json", output_lock, pretty=True)
    return {"manifest": manifest, "output_lock": output_lock}


def build_handoff(manifest: dict[str, Any], usage: dict[str, Any], input_lock: dict[str, Any]) -> str:
    dossier = manifest["dossier_table"]
    selection = manifest["current_fb_selection_surface"]
    chinese = manifest["chinese_fields"]
    refs = manifest["source_links"]
    jobpath = f"build/cli-construction/{JOB.parent.name}/{JOB.name}/build"
    lines = [
        "# M3 18 组 dossier 与 DOS 预备交接",
        "",
        "状态：仅当前 job 的机械候选；未接受、未正式写入。输入为锁定 FB 组合、FD 独立核验报告（复用）和 FJ 中文字段参考。",
        "",
        "## 已准备",
        "",
        f"- 18 个自然分组、{manifest['member_count']} 个成员。package ID 严格按 M3-N2N4-20261011- 加原 package 大写形式生成；逐组映射见 candidate-root/package-id-map.tsv。",
        f"- 冻结 FB 的 DOS 最大值为 DOS-008008；新 ID 按 item ID 字典序唯一连续分配为 {dossier['new_dossier_id_first']} 至 {dossier['new_dossier_id_last']}，逐项映射见 candidate-root/dossier-id-map.tsv。",
        f"- candidate-root/nomenclature/dossiers.tsv 保留原 {dossier['historical_row_count_preserved']} 行（其中 {dossier['historical_m3_superseded_rows_preserved']} 条旧 M3 行均为 superseded），追加 {dossier['new_unresolved_rows']} 条标准表头 M3 成员行。新行状态 unresolved；dossier_path 及 P/C/A 收据 ID 全空。没有创建文学空模板。",
        "- 每组 members.jsonl 含 FJ 中文字段/相关中文形式、FB 当前主选表原值、选中 REND 的完整行（3348 条有链接；7 条保留原始多构式/hold 且无 REND）、基础与局部 A 路径/哈希、P 定位/哈希、既有 owner 值、M2 历史 dossier 指针和聚合实际用法完整载荷。",
        f"- FJ 候选中 3355 项均匹配 FB 成员；其中 {chinese['active_form_rows_in_reference_candidate']} 条中文形式用于这些成员。另有 {chinese['fj_items_outside_fb_active_membership_not_imported']} 个 FJ item 和 {chinese['fj_forms_outside_fb_active_membership_not_imported']} 条 form 未导入。FJ 未作为正式 M2 snapshot，未填未来 M2 hash 或新治理指针。",
        f"- 24 条英语字段 hold、4 条未定 owner 类别、FGS 与其余 owner preparation 源稿均按原字节保存在 candidate-root/preserved-owner-inputs/；没有分配 owner、修改英语字段或应用草案。",
        f"- candidate-root/packages 下复存 FB 六组 after-consumer 树的 {manifest['after_consumer_file_count']} 个文件（{manifest['after_consumer_bytes']} bytes），逐文件保留原值并列哈希。FD 独立核验按指定 hash 复用，未重做全树检查。",
        "",
        "## 实际用法载荷边界",
        "",
        f"- FB actual-use-payloads.jsonl 的 {usage['aggregate_source_record_rows']} 条是聚合源记录数，不是唯一用法数。含结构化 item 关联的 {usage['aggregate_source_records_with_explicit_member_association']} 条完整载荷按 item_id / associated_item_ids 放入对应成员；跨包关联按各成员复制。",
        f"- 另有 {usage['aggregate_source_records_without_structured_member_association']} 条没有 item_id 和 associated_item_ids，完整保存在 candidate-root/unrouted-actual-use-records.jsonl。没有从自由文本推断成员归属。各 route 计数：{json.dumps(usage['unassigned_route_record_counts'], ensure_ascii=False, sort_keys=True)}。",
        "",
        "## 来源差异与保留规则",
        "",
        f"- FB membership-after-reservations 的原始 selected_english_main 与当前 english-main-selections.tsv 有 {selection['membership_projection_selection_field_differs_on']} 项不同。输出保留两份实值：当前主选表提供当前选择/hold/条件式；成员表保留分组及原投影，不作为新选词。",
        f"- {refs['verified_unique_current_P_file_hash_pairs']} 个唯一 P 文件哈希和 {refs['verified_unique_effective_A_file_hash_pairs']} 个唯一有效 A 文件哈希按定位核对。NOM-001107、NOM-001389、NOM-002309 同时保留基础 package A 与当前局部 A；两层引用不合并。",
        "- NOM-003359–NOM-003395 的 FB membership 原始 effective_package_A_id 值照录（字段字面值 adjudication）；有效 A 使用可验证 path+SHA，逐项 P 定位来自当前 selection 表。原始字段不用于 package ID。旧 A 不代替当前新 package 的 P/C/A 链。",
        "",
        "## 根后续待绑定",
        "",
        "- 正式接受的当前 M2 successor snapshot、Chinese projection 与真实治理链；本候选两个 M2 hash 位均为 null。",
        "- 每个 package 的真实 producer 锁稿及路径、完整独立 counter-review、明确 adjudication；之后填写真实 receipt IDs 和 dossier_path。旧 A 不代签当前组合包。",
        "- 对未关联的 6,459 条聚合记录，由根按完整载荷决定其对象/实际用法去向；本交付不声称已映射。",
        "",
        "## 复现与锁",
        "",
        f"- 在仓库根执行：python -B {jobpath}/prepare_candidate.py",
        f"- 只读核对本 job 输出锁：python -B {jobpath}/prepare_candidate.py --verify",
        f"- 输入清单：{jobpath}/input-locks.json（{input_lock['source_file_count']} 个直接输入/定位文件）；输出锁在同目录。输出锁不将自身纳入哈希。",
        "",
        "这些产物是可复现机械准备，不是文学 P/C/A、正式接受或安装许可。",
        "",
    ]
    return "\n".join(lines)


def verify_output() -> None:
    lock_path = BUILD / "output-locks.json"
    if not lock_path.is_file():
        raise ValueError("output lock is missing; run generator first")
    lock = read_json(lock_path)
    entries = lock.get("files")
    if not isinstance(entries, list):
        raise ValueError("output lock has no file list")
    expected = {}
    for row in entries:
        if row["path"] in expected:
            raise ValueError(f"duplicate output-lock path: {row['path']}")
        expected[row["path"]] = row
    actual = {
        output_relative(p): p for p in BUILD.rglob("*")
        if p.is_file() and p != lock_path
    }
    if set(actual) != set(expected):
        raise ValueError(f"output file-set mismatch: missing={sorted(set(expected)-set(actual))[:5]} extra={sorted(set(actual)-set(expected))[:5]}")
    for rel, path in actual.items():
        row = expected[rel]
        if path.stat().st_size != row["bytes"] or sha256_file(path) != row["sha256"]:
            raise ValueError(f"output hash/size mismatch: {rel}")
    if len(expected) != lock.get("file_count"):
        raise ValueError("output lock file_count mismatch")
    load_lock(FB_LOCK, EXPECTED_HASHES["fb_output_lock"], "FB")
    load_lock(FJ_LOCK, EXPECTED_HASHES["fj_output_lock"], "FJ")
    if sha256_file(FD_REPORT) != EXPECTED_HASHES["fd_independent_verification"]:
        raise ValueError("FD report changed after preparation")
    print(f"verified {len(expected)} locked output files; tree {lock['candidate_tree_sha256']}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true", help="verify existing output lock without writing")
    args = parser.parse_args()
    try:
        if args.verify:
            verify_output()
        else:
            result = make_candidate()
            manifest = result["manifest"]
            print(
                f"prepared {manifest['member_count']} members in {manifest['package_count']} packages; "
                f"DOS {manifest['dossier_table']['new_dossier_id_first']}..{manifest['dossier_table']['new_dossier_id_last']}; "
                f"{result['output_lock']['file_count']} files locked"
            )
        return 0
    except Exception as exc:
        print(f"prepare_candidate: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
