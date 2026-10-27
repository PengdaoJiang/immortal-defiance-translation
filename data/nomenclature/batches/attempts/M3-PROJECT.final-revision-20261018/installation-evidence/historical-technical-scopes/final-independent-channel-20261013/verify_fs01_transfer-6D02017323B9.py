from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
FS01_BUILD = ROOT / "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build"
CAND = FS01_BUILD / "candidate-combination"
FS01_OUTER_LOCK = FS01_BUILD / "output-locks.json"
FS01_CAND_LOCK = CAND / "output-locks.json"
FN_ROOT = ROOT / "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn"
FN01_BUILD = FN_ROOT / "job-01/build"
FN01_CAND = FN01_BUILD / "candidate-root"
FN02_BUILD = FN_ROOT / "job-02/build"
FN03_BUILD = FN_ROOT / "job-03/build"
FB_CAND = ROOT / "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination"
FB_PAYLOADS = FB_CAND / "materialization/actual-use-payloads.jsonl"
FORMAL = ROOT / "data/nomenclature"

EXPECTED_OUTER_LOCK_SHA = "83EBDBDE582E6DBED405C5043C088D36056CB94A9CB4C81851EB24A043BD91EE"
EXPECTED_CAND_LOCK_SHA = "A51D3C849C3670B37E3AB725FCA1532E5BE13B086E76AB5B9D0E74FCB2182911"
EXPECTED_FN01_RAW_SHA = "4BCE6C217EC05913D3A1959CB9E458BEDD8630B0C98839593CBF1C91426AABD5"
EXPECTED_FN02_DELTA_SHA = "80BA2F5B1C0A8DA42EC818F455C7E737412F81360965E8B2563277AF36AB32D5"
EXPECTED_FN03_PAYLOAD_SHA = "49DA7D99B7ACC55E07023A4AD28AD748AD3C61769B4CC8327A492B8E62BBD1A2"

_inputs: dict[str, dict[str, Any]] = {}
_checks: dict[str, Any] = {}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def canonical_sha(value: Any) -> str:
    return sha_bytes(canonical_bytes(value))


def read_bytes(path: Path) -> bytes:
    resolved = path.resolve()
    data = resolved.read_bytes()
    try:
        rel = resolved.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        rel = resolved.as_posix()
    _inputs[rel] = {"path": rel, "sha256": sha_bytes(data), "bytes": len(data)}
    return data


def read_json(path: Path) -> Any:
    return json.loads(read_bytes(path).decode("utf-8"))


def jsonl_lines(path: Path) -> tuple[list[dict[str, Any]], list[bytes]]:
    raw = read_bytes(path)
    lines = raw.splitlines(keepends=True)
    rows: list[dict[str, Any]] = []
    data_lines: list[bytes] = []
    for line_number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        value = json.loads(line.decode("utf-8"))
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{line_number}: expected JSON object")
        rows.append(value)
        data_lines.append(line)
    return rows, data_lines


def tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    data = read_bytes(path)
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), delimiter="\t"))
    if not rows and b"\t" not in data:
        raise ValueError(f"Missing TSV header or tab separator: {path}")
    header = list(rows[0]) if rows else data.decode("utf-8-sig").splitlines()[0].split("\t")
    return header, rows


def output_lock_entry(lock: dict[str, Any], rel_path: str) -> dict[str, Any]:
    matches = [entry for entry in lock.get("files", []) if entry.get("path") == rel_path]
    if len(matches) != 1:
        raise ValueError(f"Expected one output-lock entry for {rel_path}; found {len(matches)}")
    return matches[0]


def assert_locked_file(path: Path, entry: dict[str, Any], label: str) -> None:
    data = read_bytes(path)
    actual_sha = sha_bytes(data)
    if actual_sha != str(entry.get("sha256", "")).upper() or len(data) != entry.get("bytes"):
        raise ValueError(f"{label}: bytes/hash disagree with frozen output lock")


def mapping_rows(rows: list[dict[str, str]], key: str, label: str) -> dict[str, dict[str, str]]:
    mapped = {row[key]: row for row in rows}
    if len(mapped) != len(rows):
        raise ValueError(f"Duplicate {key} in {label}")
    return mapped


def route_package(source_path: str, payload: dict[str, Any]) -> tuple[str, str]:
    if source_path.endswith("daomo-title-use-after.jsonl"):
        return "titles", "locked source path daomo-title-use-after"
    if source_path.endswith("inherited-effective-use-payloads.jsonl"):
        package = payload.get("package", "")
        allowed = {"persons", "titles", "organizations", "places", "species", "other", "measures", "wanglin", "0078", "0079", "0080", "allusions", "abilities", "techniques", "artifacts", "materials", "formations", "culture"}
        if package not in allowed:
            raise ValueError(f"Invalid inherited shared package key: {package!r}")
        return package, "exact shared inherited review document package key"
    if source_path.endswith(("organizations-37-use-after.jsonl", "organizations-37-use-units-after.jsonl")):
        return "organizations", "locked organizations 37-use source path"
    if source_path.endswith("title-inherited-delta-use-after.jsonl"):
        return "titles", "locked title inherited-delta source path"
    if source_path.endswith("local-A-after-values.jsonl"):
        stream = payload.get("stream", "")
        if stream in {"species", "abilities"}:
            return stream, "exact local-A stream selector"
        if stream in {"spirit-shared-root", "consciousness-spirit"}:
            return "shared", "exact cross-package local-A stream selector; retain item links only when structured"
        if not stream:
            target = (payload.get("job_local_P_source_copy", "")
                      or payload.get("job_local_projection_copy", "")
                      or (payload.get("P_after_operation") or {}).get("path", ""))
            if "candidate/packages/0079/" in target or "derived-use-routing.jsonl" in target:
                return "0079", "exact job-local P source-copy path under package 0079"
            if payload.get("record_type") == "inherited-route-reason-after" and isinstance(payload.get("base_route_after"), dict):
                return "0079", "exact inherited route selector for package 0079 derived-use after consumer"
        raise ValueError(f"Unexpected local-A stream or target selector: {stream!r}")
    if source_path.endswith(("realms-A-after-operations-mirrors-uses.jsonl", "derived-use-routing-after-realms-A.jsonl")):
        return "0079", "locked realm after-consumer source path"
    if source_path.endswith(("species-context-use-map.jsonl", "species-supplement-use-map.jsonl")):
        return "species", "locked species context/supplement source path"
    if source_path.endswith("other-local-afters.jsonl"):
        return "other", "locked EN03 local-after source path"
    if source_path.endswith("03FC14881462-nie-use-bindings.json"):
        return "places", "locked place NIE use binding source path"
    if source_path.endswith("wanglin/uses.jsonl"):
        return "wanglin", "locked Wanglin use source path"
    if source_path.endswith(("measures/base-map-overrides.jsonl", "measures/prose-overrides.jsonl")):
        return "measures", "locked measures policy/override source path"
    raise ValueError(f"No exact source-path route rule: {source_path}")


STRUCTURED_ID_KEYS = {
    "item_id", "item_ids", "candidate_item_ids", "target_item_ids", "to", "targets", "layer_target",
    "conditional_target_item_id", "lexical_parent_id", "original_to", "output_priority_item",
    "retained_distinct_items", "scope_items", "item_interface", "reserved_item_id", "items",
}
ITEM_RE = re.compile(r"NOM-\d{6}")


def structured_item_ids(value: Any) -> set[str]:
    found: set[str] = set()

    def visit(node: Any, parent_key: str = "") -> None:
        if isinstance(node, dict):
            for key, child in node.items():
                visit(child, key)
        elif isinstance(node, list):
            for child in node:
                visit(child, parent_key)
        elif isinstance(node, str) and parent_key in STRUCTURED_ID_KEYS:
            found.update(ITEM_RE.findall(node))

    visit(value)
    return found


def expected_link(source: dict[str, Any], payload: dict[str, Any], local_map: dict[str, dict[str, str]],
                  form_to_item: dict[str, str], nie_index: dict[tuple[Any, ...], list[dict[str, Any]]],
                  realm_rows: list[dict[str, Any]]) -> tuple[set[str], str, str]:
    source_path = source["source_path"]
    key = source.get("source_record_key", "")
    exact_ref = ""
    link_basis = "structured fields only; no English-string matching"

    if source_path.endswith("organizations-37-use-after.jsonl"):
        p_use = payload.get("P_use") or {}
        if p_use.get("disposition") == "proposed-object-use":
            raw_keys = str(p_use.get("local_key", payload.get("local_key", "")))
            keys = [part.strip() for part in raw_keys.split(";") if part.strip()]
            if not keys:
                raise ValueError(f"Organization proposed-object-use lacks local key: {key}")
            linked: set[str] = set()
            for local_key in keys:
                mapped = local_map.get(local_key)
                if not mapped or mapped.get("key_type") != "reserved-nomenclature-item" or mapped.get("package") != "organizations":
                    raise ValueError(f"Organization local key does not map to an organization NOM: {local_key}")
                linked.add(mapped["standard_id"])
            return linked, "exact local_key -> reserved standard item ID mapping", exact_ref
        return set(), "explicit bounded/excluded source disposition; no object link", exact_ref

    if source_path.endswith("03FC14881462-nie-use-bindings.json"):
        five_key = (payload["source_file"], str(payload["line_1_based"]), payload["source_anchor"], tuple(payload["span"]), payload["surface"])
        matches = nie_index.get(five_key, [])
        ids = {str(row.get("item_id", "")) for row in matches}
        if len(matches) != 1 or len(ids) != 1 or "" in ids:
            raise ValueError(f"NIE key not unique at source record {key}: {len(matches)} rows, {ids}")
        exact_ref = "candidate-root/packages/M3-N2N4-20261011-PLACES/after-consumer-sources/nie-trial-uses-after-combination.jsonl"
        return ids, "five-field exact source/line/anchor/span/surface join", exact_ref

    if source_path.endswith("other-local-afters.jsonl"):
        after_line = payload.get("after_line", "")
        nom = re.match(r"^\s*(?:\|\s*)?(NOM-\d{6})(?=\s*(?:\||\t))", after_line)
        form = re.match(r"^\s*(?:\|\s*)?(FORM-\d{6})(?=\s*(?:\||\t))", after_line)
        if nom:
            return {nom.group(1)}, "exact structured NOM row key at start of locked after_line", exact_ref
        if form:
            form_id = form.group(1)
            if form_id not in form_to_item:
                raise ValueError(f"EN03 structured FORM key absent from current forms: {form_id}")
            return {form_to_item[form_id]}, "exact structured FORM row key mapped by current forms.tsv", exact_ref
        if source.get("item_id") or source.get("associated_item_ids"):
            raise ValueError(f"EN03 unkeyed after_line has source-declared item associations: {key}")
        return set(), "aggregate/narrative after_line has no structured individual item key", exact_ref

    if source_path.endswith("local-A-after-values.jsonl") and payload.get("record_type") == "inherited-route-reason-after":
        base_route = payload.get("base_route_after")
        if not isinstance(base_route, dict) or not base_route:
            raise ValueError(f"Inherited route-reason record lacks base_route_after: {key}")
        matches = [row for row in realm_rows[1:] if all(row.get(k) == v for k, v in base_route.items())]
        if len(matches) != 1:
            raise ValueError(f"Inherited route-reason key not unique in 0079 after source: {key}; matches={len(matches)}")
        exact_ref = "packages/M3-N2N4-20261011-0079/after-consumer-sources/derived-use-routing-after-realms-A.jsonl#" + json.dumps(base_route, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        if matches[0].get("r") == "X":
            return set(), "exact base_route_after match; route code X has no target item", exact_ref
        targets = matches[0].get("to")
        if not isinstance(targets, list) or not targets or any(not isinstance(x, str) or not re.fullmatch(r"NOM-\d{6}", x) for x in targets):
            raise ValueError(f"Exact 0079 route row has no structured NOM target: {key}")
        return set(targets), "exact base_route_after match; item IDs copied only from matched row's to field", exact_ref

    return structured_item_ids(payload), link_basis, exact_ref


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    outer_lock = read_json(FS01_OUTER_LOCK)
    cand_lock = read_json(FS01_CAND_LOCK)
    if sha_bytes(read_bytes(FS01_OUTER_LOCK)) != EXPECTED_OUTER_LOCK_SHA:
        raise ValueError("FS01 outer output-lock file SHA changed from supplied frozen value")
    if sha_bytes(read_bytes(FS01_CAND_LOCK)) != EXPECTED_CAND_LOCK_SHA:
        raise ValueError("FS01 candidate output-lock file SHA changed from supplied frozen value")
    if outer_lock.get("file_count") != 618:
        raise ValueError(f"Unexpected FS01 outer output count: {outer_lock.get('file_count')}")
    # The manifests deliberately do not self-lock; their own file hashes are supplied above.
    fs01_input_locks = read_json(FS01_BUILD / "input-locks.json")
    assert_locked_file(FS01_BUILD / "input-locks.json", output_lock_entry(outer_lock, "input-locks.json"), "FS01 input-lock manifest")

    fn01_lock = read_json(FN01_BUILD / "output-locks.json")
    fn01_raw_rel = "candidate-root/unrouted-actual-use-records.jsonl"
    fn01_raw_entry = output_lock_entry(fn01_lock, fn01_raw_rel)
    if fn01_raw_entry.get("sha256") != EXPECTED_FN01_RAW_SHA:
        raise ValueError("FN01 unrouted source lock differs from frozen supplied SHA")
    fn01_raw_path = FN01_BUILD / fn01_raw_rel
    fn01_raw_bytes = read_bytes(fn01_raw_path)
    fs01_unrouted_path = CAND / "materialization/unrouted-actual-use-records.jsonl"
    fs01_unrouted_bytes = read_bytes(fs01_unrouted_path)
    if fn01_raw_bytes != fs01_unrouted_bytes:
        raise ValueError("FS01 unrouted records are not byte-identical to FN01 frozen source")
    assert_locked_file(fn01_raw_path, fn01_raw_entry, "FN01 raw unrouted records")
    assert_locked_file(fs01_unrouted_path, output_lock_entry(cand_lock, "materialization/unrouted-actual-use-records.jsonl"), "FS01 raw unrouted copy")

    raw_rows, _ = jsonl_lines(fs01_unrouted_path)
    route_path = CAND / "materialization/actual-use-routing-index.jsonl"
    route_rows, _ = jsonl_lines(route_path)
    assert_locked_file(route_path, output_lock_entry(cand_lock, "materialization/actual-use-routing-index.jsonl"), "FS01 route index")
    if len(raw_rows) != 6459 or len(route_rows) != 6459:
        raise ValueError(f"Expected 6,459 raw and route-index rows; got {len(raw_rows)} and {len(route_rows)}")
    if len({row.get("source_record_key") for row in raw_rows}) != len(raw_rows):
        raise ValueError("Duplicate source_record_key in raw unrouted records")

    fb_rows, fb_lines = jsonl_lines(FB_PAYLOADS)
    if len(fb_rows) != 43723:
        raise ValueError(f"Unexpected FB actual-use payload row count: {len(fb_rows)}")
    fn01_source_lock = read_json(FN01_BUILD / "input-locks.json")
    declared_fb_lock = fn01_source_lock["locked_parent_inputs"]["FB_candidate_output_locks_sha256"]
    fb_lock_bytes = read_bytes(FB_CAND / "output-locks.json")
    if sha_bytes(fb_lock_bytes) != declared_fb_lock:
        raise ValueError("FB output lock is not the exact parent lock declared by FN01")
    fb_lock = json.loads(fb_lock_bytes.decode("utf-8"))
    assert_locked_file(FB_PAYLOADS, output_lock_entry(fb_lock, "materialization/actual-use-payloads.jsonl"), "FB actual-use aggregate")

    formal_lock_by_path = {row["path"]: row["sha256"].upper() for row in fs01_input_locks.get("formal_m2_tables", [])}
    for name in ("items.tsv", "forms.tsv", "chinese-origins.tsv", "name-analysis.tsv"):
        if formal_lock_by_path.get("data/nomenclature/" + name) != sha_bytes(read_bytes(FORMAL / name)):
            raise ValueError(f"Current formal M2 table does not match FS01's locked input: {name}")

    raw_by_key = {row["source_record_key"]: row for row in raw_rows}
    route_by_key = {row["source_record_key"]: row for row in route_rows}
    if len(route_by_key) != len(route_rows) or set(raw_by_key) != set(route_by_key):
        raise ValueError("Raw route input and routing index do not have the same unique source_record_key set")
    sidecar: list[dict[str, Any]] = []
    source_hashes: dict[str, str] = {}
    for row in raw_rows:
        source_line = row.get("source_line_1_based")
        if not isinstance(source_line, int) or source_line < 1 or source_line > len(fb_rows):
            raise ValueError(f"Invalid FB source line for {row.get('source_record_key')}: {source_line}")
        fb_record = fb_rows[source_line - 1]
        if row.get("source_path") != FB_PAYLOADS.relative_to(ROOT).as_posix() or row.get("source_record") != fb_record:
            raise ValueError(f"Unrouted source record does not exactly match its FB aggregate line: {row.get('source_record_key')}")
        sidecar.append({
            "source_record_key": row["source_record_key"],
            "fb_actual_use_payloads_line_1_based": source_line,
            "raw_fb_line_with_terminator_sha256": sha_bytes(fb_lines[source_line - 1]),
            "canonical_source_record_sha256": canonical_sha(fb_record),
            "source_path": fb_record["source_path"],
            "source_sha256": fb_record["source_sha256"],
            "source_record_number": fb_record["record_number"],
            "route": fb_record["route"],
            "route_index_source_payload_sha256": route_by_key[row["source_record_key"]].get("source_payload_sha256", ""),
        })
        src = fb_record["source_path"]
        src_sha = str(fb_record["source_sha256"]).upper()
        prior = source_hashes.setdefault(src, src_sha)
        if prior != src_sha:
            raise ValueError(f"Conflicting origin source hash values for {src}")
    if len(source_hashes) != 15:
        raise ValueError(f"Expected 15 exact source files behind the 6,459 records; got {len(source_hashes)}")

    # The originating files are limited to the exact 15 paths cited in these records.
    source_file_hashes: dict[str, str] = {}
    source_record_sets: dict[str, tuple[list[dict[str, Any]], list[bytes] | None]] = {}
    for source_path, expected_sha in source_hashes.items():
        source_file = ROOT / Path(source_path)
        source_bytes = read_bytes(source_file)
        actual_sha = sha_bytes(source_bytes)
        if actual_sha != expected_sha:
            raise ValueError(f"Origin source file hash mismatch: {source_path}")
        source_file_hashes[source_path] = actual_sha
        if source_path.lower().endswith(".jsonl"):
            raw_origin_lines = source_bytes.splitlines(keepends=True)
            nonblank_lines = [line for line in raw_origin_lines if line.strip()]
            origin_rows = [json.loads(line.decode("utf-8")) for line in nonblank_lines]
            if not all(isinstance(row, dict) for row in origin_rows):
                raise ValueError(f"Origin JSONL contains non-object records: {source_path}")
            source_record_sets[source_path] = (origin_rows, nonblank_lines)
        elif source_path.lower().endswith(".json"):
            origin_data = json.loads(source_bytes.decode("utf-8"))
            if not isinstance(origin_data, list) or not all(isinstance(row, dict) for row in origin_data):
                raise ValueError(f"Origin JSON source is not a record array: {source_path}")
            source_record_sets[source_path] = (origin_data, None)
        else:
            raise ValueError(f"Unexpected origin source format: {source_path}")

    sidecar_by_key = {row["source_record_key"]: row for row in sidecar}
    for raw in raw_rows:
        source = raw["source_record"]
        source_path = source["source_path"]
        record_number = source["record_number"]
        origin_rows, raw_origin_lines = source_record_sets[source_path]
        if not isinstance(record_number, int) or record_number < 1 or record_number > len(origin_rows):
            raise ValueError(f"Invalid origin source record number for {raw['source_record_key']}: {record_number}")
        origin_record = origin_rows[record_number - 1]
        if origin_record != source.get("payload", {}):
            raise ValueError(f"Origin source record differs from the frozen FB payload at {source_path} record {record_number}")
        origin_record_sha = canonical_sha(origin_record)
        routed_payload_sha = route_by_key[raw["source_record_key"]].get("source_payload_sha256", "")
        if origin_record_sha != routed_payload_sha:
            raise ValueError(f"Origin record hash and route-index payload hash differ for {raw['source_record_key']}")
        line_sha = sha_bytes(raw_origin_lines[record_number - 1]) if raw_origin_lines is not None else ""
        sidecar_by_key[raw["source_record_key"]]["raw_origin_source_line_sha256"] = line_sha
        sidecar_by_key[raw["source_record_key"]]["origin_source_record_sha256"] = origin_record_sha

    _, local_rows = tsv(FN01_CAND / "preserved-owner-inputs/local-to-standard-id-map.tsv")
    local_map = mapping_rows([row for row in local_rows if row.get("local_key")], "local_key", "FN01 local-to-standard-ID map")
    _, fs01_local_rows = tsv(CAND / "materialization/local-to-standard-id-map.tsv")
    if fs01_local_rows != local_rows:
        raise ValueError("FS01 local-to-standard map is not an exact row copy of the FN01 source map")

    _, formal_forms = tsv(FORMAL / "forms.tsv")
    form_to_item = {row["form_id"]: row["item_id"] for row in formal_forms}
    if len(form_to_item) != len(formal_forms):
        raise ValueError("Duplicate FORM ID in formal current forms table")
    _, membership_rows = tsv(CAND / "materialization/m3-package-membership-after-reservations.tsv")
    membership = mapping_rows(membership_rows, "item_id", "post-reservation package membership")

    nie_rel = "packages/M3-N2N4-20261011-PLACES/after-consumer-sources/nie-trial-uses-after-combination.jsonl"
    nie_after_path = CAND / "candidate-root" / nie_rel
    nie_after_source = FN01_CAND / nie_rel
    nie_after_source_bytes = read_bytes(nie_after_source)
    if read_bytes(nie_after_path) != nie_after_source_bytes:
        raise ValueError("FS01 copied NIE after-consumer file differs from frozen FN01 source")
    assert_locked_file(nie_after_source, output_lock_entry(fn01_lock, "candidate-root/" + nie_rel), "FN01 NIE after-consumer source")
    nie_after, _ = jsonl_lines(nie_after_path)
    nie_index: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for row in nie_after:
        binding = row["source_use_record"]["exact_P_binding"]
        key = (binding["upstream_source_file"], str(binding["upstream_line_1_based"]), binding["source_anchor"], tuple(binding["upstream_span"]), binding["upstream_surface"])
        nie_index.setdefault(key, []).append(row)

    realm_rel = "packages/M3-N2N4-20261011-0079/after-consumer-sources/derived-use-routing-after-realms-A.jsonl"
    realm_path = CAND / "candidate-root" / realm_rel
    realm_source = FN01_CAND / realm_rel
    realm_source_bytes = read_bytes(realm_source)
    if read_bytes(realm_path) != realm_source_bytes:
        raise ValueError("FS01 copied 0079 after-consumer routing file differs from frozen FN01 source")
    assert_locked_file(realm_source, output_lock_entry(fn01_lock, "candidate-root/" + realm_rel), "FN01 0079 after-consumer routing source")
    realm_rows, _ = jsonl_lines(realm_path)
    if len(realm_rows) != 1638 or not realm_rows or realm_rows[0].get("record") != "routing_manifest":
        raise ValueError("0079 after-consumer route input has unexpected shape")

    linked_rows = 0
    linked_id_occurrences = 0
    cross_count = 0
    package_counts: Counter[str] = Counter()
    package_linked: Counter[str] = Counter()
    class_counts: Counter[str] = Counter()
    methods: Counter[str] = Counter()
    nie_checked = 0
    route_source_hashes: dict[str, str] = {}
    for physical_index, raw in enumerate(raw_rows, 1):
        key = raw["source_record_key"]
        source = raw["source_record"]
        payload = source.get("payload", {})
        index = route_by_key[key]
        if route_rows[physical_index - 1].get("source_record_key") != key:
            raise ValueError(f"Routing-index physical row order diverges from the frozen raw stream at {key}")
        package, basis = route_package(source["source_path"], payload)
        if index.get("unrouted_file_line_1_based") != raw.get("source_line_1_based"):
            raise ValueError(f"Source line mismatch at route index for {key}")
        for index_field, source_field in (("source_path", "source_path"), ("source_sha256", "source_sha256"), ("source_record_number", "record_number"), ("route", "route")):
            if index.get(index_field) != source.get(source_field):
                raise ValueError(f"Route index {index_field} mismatch for {key}")
        if index.get("source_payload_sha256") != canonical_sha(payload):
            raise ValueError(f"Canonical payload hash mismatch for {key}")
        if index.get("package") != package or index.get("package_route_basis") != basis:
            raise ValueError(f"Package route/basis mismatch for {key}")

        expected_ids, method, exact_ref = expected_link(source, payload, local_map, form_to_item, nie_index, realm_rows)
        actual_ids = set(index.get("linked_item_ids", []))
        if actual_ids != expected_ids:
            raise ValueError(f"Structured/exact-key link mismatch for {key}: expected {sorted(expected_ids)}, got {sorted(actual_ids)}")
        if index.get("exact_after_consumer_ref", "") != exact_ref:
            raise ValueError(f"Exact after-consumer reference mismatch for {key}")
        invalid_ids = sorted(item_id for item_id in actual_ids if item_id not in membership)
        if invalid_ids:
            raise ValueError(f"Routed IDs absent from post-reservation active membership for {key}: {invalid_ids}")
        expected_cross = sorted(item_id for item_id in actual_ids if membership[item_id]["package"] != package)
        if index.get("cross_package_item_ids", []) != expected_cross:
            raise ValueError(f"Cross-package link list mismatch for {key}")
        if not index.get("disposition_class") or not index.get("binding_evidence"):
            raise ValueError(f"Missing explicit route disposition/evidence for {key}")
        if index.get("full_source_record_retained_at") != "materialization/unrouted-actual-use-records.jsonl":
            raise ValueError(f"Full-source retention pointer mismatch for {key}")

        package_counts[package] += 1
        class_counts[index["disposition_class"]] += 1
        methods[method] += 1
        if actual_ids:
            linked_rows += 1
            linked_id_occurrences += len(actual_ids)
            package_linked[package] += 1
        if expected_cross:
            cross_count += 1
        if source["source_path"].endswith("03FC14881462-nie-use-bindings.json"):
            nie_checked += 1
        route_source_hashes[source["source_path"]] = source["source_sha256"]

    if linked_rows != 2012:
        raise ValueError(f"Expected 2,012 item-linked rows, got {linked_rows}")
    unlinked_rows = len(raw_rows) - linked_rows
    if unlinked_rows != 4447:
        raise ValueError(f"Expected 4,447 unlinked package/shared/excluded/other rows, got {unlinked_rows}")
    if nie_checked != 175:
        raise ValueError(f"Expected 175 NIE exact joins, got {nie_checked}")

    _, route_summary = tsv(CAND / "materialization/actual-use-route-summary.tsv")
    summary_map = mapping_rows(route_summary, "package", "actual-use route summary")
    expected_summary = {
        package: {
            "package": package,
            "record_count": str(count),
            "item_linked_record_count": str(package_linked[package]),
            "unlinked_record_count": str(count - package_linked[package]),
        }
        for package, count in package_counts.items()
    }
    if summary_map != expected_summary:
        raise ValueError("Package route summary does not equal row-by-row recomputation")
    _, class_summary = tsv(CAND / "materialization/actual-use-route-class-summary.tsv")
    expected_classes = [{"disposition_class": name, "record_count": str(count)} for name, count in sorted(class_counts.items())]
    if class_summary != expected_classes:
        raise ValueError("Disposition-class summary does not equal row-by-row route index counts")

    # Exact NIE source-file/line/anchor/span/surface joins and resulting item IDs.
    nie_index_rows = [row for row in route_rows if row["source_path"].endswith("03FC14881462-nie-use-bindings.json")]
    if len(nie_index_rows) != 175:
        raise ValueError(f"Expected 175 NIE route-index rows, got {len(nie_index_rows)}")

    # Frozen NAME proposals remain separate from the formal Chinese layer.
    _, fb_names = tsv(FB_CAND / "nomenclature/name-analysis.tsv")
    assert_locked_file(FB_CAND / "nomenclature/name-analysis.tsv", output_lock_entry(fb_lock, "nomenclature/name-analysis.tsv"), "FB NAME candidate table")
    _, current_names = tsv(FORMAL / "name-analysis.tsv")
    fb_name_map = mapping_rows(fb_names, "name_analysis_id", "FB NAME candidate table")
    current_name_map = mapping_rows(current_names, "name_analysis_id", "formal NAME table")
    expected_overlay = []
    for name_id, old in sorted(fb_name_map.items()):
        current = current_name_map.get(name_id)
        if not current:
            continue
        changed = any(old.get(field, "") and old.get(field, "") != current.get(field, "") for field in ("pinyin_form", "recommended_strategy"))
        if changed:
            expected_overlay.append({
                "overlay_status": "carried M3 candidate proposal; not a current M2 field and not accepted",
                "name_analysis_id": name_id,
                "item_id": old["item_id"],
                "base_candidate_row_sha256": canonical_sha(old),
                "current_formal_row_sha256": canonical_sha(current),
                "pinyin_form": old.get("pinyin_form", ""),
                "recommended_strategy": old.get("recommended_strategy", ""),
                "candidate_status": old.get("status", ""),
                "candidate_notes": old.get("notes", ""),
            })
    overlay_rows, _ = jsonl_lines(CAND / "materialization/m3-name-proposal-overlay.jsonl")
    if len(expected_overlay) != 270 or overlay_rows != expected_overlay:
        raise ValueError(f"NAME proposal overlay mismatch: expected recomputed 270, received {len(overlay_rows)}")
    chinese_tables = ["forms.tsv", "chinese-origins.tsv", "name-analysis.tsv"]
    for name in chinese_tables:
        if read_bytes(CAND / "nomenclature" / name) != read_bytes(FORMAL / name):
            raise ValueError(f"Candidate formal Chinese-layer table is not byte-identical to current formal M2: {name}")
    _, formal_items = tsv(FORMAL / "items.tsv")
    _, candidate_items = tsv(CAND / "nomenclature/items.tsv")
    m2_fields = ["item_id", "zh_form", "kind", "first_source_unit", "context_anchor", "depth", "cultural_density", "recurrence_scope", "mistranslation_risk", "source_status", "alignment_issue_ids", "notes"]
    formal_item_map = mapping_rows(formal_items, "item_id", "formal M2 items")
    candidate_item_map = mapping_rows(candidate_items, "item_id", "candidate items")
    if set(formal_item_map) != set(candidate_item_map) or any(
        any(candidate_item_map[item_id].get(field, "") != formal_item_map[item_id].get(field, "") for field in m2_fields)
        for item_id in formal_item_map
    ):
        raise ValueError("Candidate items table's M2 Chinese fields differ from current formal values")

    # Reuse the previous independent FN02 report; check only the 30 after values as actually carried by FS01.
    fs02_report = ROOT / "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-02/build/fn02-verification/REPORT.md"
    fs02_locks = ROOT / "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-02/build/fn02-verification/locks.json"
    fs02_report_bytes = read_bytes(fs02_report)
    fs02_lock_data = read_json(fs02_locks)
    fs02_report_entry = [entry for entry in fs02_lock_data.get("outputs", []) if entry.get("path") == "build/fn02-verification/REPORT.md"]
    if len(fs02_report_entry) != 1 or fs02_report_entry[0].get("sha256", "").upper() != sha_bytes(fs02_report_bytes):
        raise ValueError("Reused FN02 independent report does not match its lock")
    fn02_delta_source = FN02_BUILD / "localized-after-delta.jsonl"
    fn02_delta_source_bytes = read_bytes(fn02_delta_source)
    if sha_bytes(fn02_delta_source_bytes) != EXPECTED_FN02_DELTA_SHA:
        raise ValueError("FN02 localized after-delta source hash differs from reused independent lock")
    fs02_delta_entry = [entry for entry in fs02_lock_data.get("inputs", []) if entry.get("role") == "FN02 locked output" and entry.get("path") == "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-02/build/localized-after-delta.jsonl"]
    if len(fs02_delta_entry) != 1 or fs02_delta_entry[0].get("sha256", "").upper() != EXPECTED_FN02_DELTA_SHA:
        raise ValueError("Reused FN02 independent lock does not pin the exact delta source")
    fn02_provenance_path = CAND / "provenance/fn02-localized-after-delta.jsonl"
    if read_bytes(fn02_provenance_path) != fn02_delta_source_bytes:
        raise ValueError("FS01 did not preserve FN02 localized after-delta source bytes")
    fn02_deltas, _ = jsonl_lines(fn02_provenance_path)
    if len(fn02_deltas) != 30 or len({row["item_id"] for row in fn02_deltas}) != 30:
        raise ValueError("FS01 FN02 after-delta copy does not contain 30 unique item afters")
    _, applied_rows = tsv(CAND / "materialization/fn02-localized-delta-application.tsv")
    applied = mapping_rows(applied_rows, "item_id", "FS01 FN02 application table")
    _, selection_rows = tsv(CAND / "nomenclature/english-main-selections.tsv")
    selection_by_key = {(row["item_id"], row["rendering_id"]): row for row in selection_rows}
    selection_json, _ = jsonl_lines(CAND / "materialization/english-main-selections.jsonl")
    selection_json_by_id = mapping_rows(selection_json, "item_id", "FS01 JSON selections")
    selection_source_json, _ = jsonl_lines(CAND / "materialization/english-main-selections-with-source-payloads.jsonl")
    source_json_by_id = mapping_rows(selection_source_json, "item_id", "FS01 source-payload selections")
    conditionals, _ = jsonl_lines(CAND / "materialization/conditional-forms-and-local-limits.jsonl")
    conditional_by_id = mapping_rows(conditionals, "item_id", "FS01 conditional form records")
    renders_by_id = {row["rendering_id"]: row for row in tsv(CAND / "nomenclature/rendering-candidates.tsv")[1]}
    linkage_rows = tsv(CAND / "materialization/rendering-linkage-after-combination.tsv")[1]
    linkage_by_id = mapping_rows(linkage_rows, "item_id", "FS01 rendering linkage")
    enpr_delta_items: set[str] = set()
    for delta in fn02_deltas:
        item_id = delta["item_id"]
        carrier = delta["carrier"]["key"]
        carrier_key = (carrier["item_id"], carrier.get("rendering_id") or "")
        selected = selection_by_key.get(carrier_key)
        if selected is None and delta.get("delta_kind") == "conditional-only" and not delta.get("after", {}).get("english_main", ""):
            selected = selection_by_key.get((item_id, ""))
        if selected is None:
            raise ValueError(f"FN02 carrier not found in FS01 selection TSV: {carrier_key}")
        after = delta["after"]
        forms = after.get("conditional_forms", [])
        form_values = [row["form"] for row in forms]
        expected_main = after.get("english_main", "")
        expected_raw = after.get("raw_selected_expression", "")
        expected_limit = after.get("conditional_limit", "")
        if selected.get("english_main", "") != expected_main or selected.get("raw_selected_expression", "") != expected_raw or selected.get("conditional_limit", "") != expected_limit:
            raise ValueError(f"FS01 selection TSV does not carry exact FN02 after on {item_id}")
        if selected.get("conditional_constructions", "") != "; ".join(form_values):
            raise ValueError(f"FS01 selection TSV conditional forms differ from FN02 after on {item_id}")
        for materialized in (selection_json_by_id[item_id], source_json_by_id[item_id]):
            if materialized.get("english_main", "") != expected_main or materialized.get("raw_selected_expression", "") != expected_raw:
                raise ValueError(f"FS01 selection JSON does not carry exact FN02 main/raw after on {item_id}")
            if materialized.get("conditional_constructions", []) != form_values:
                raise ValueError(f"FS01 selection JSON conditional forms differ from FN02 after on {item_id}")
            if materialized.get("conditional_form_conditions", []) != forms:
                raise ValueError(f"FS01 selection JSON conditional conditions differ from FN02 after on {item_id}")
            if materialized.get("conditional_limit", "") != expected_limit:
                raise ValueError(f"FS01 selection JSON conditional limit differs from FN02 after on {item_id}")
        cond = conditional_by_id[item_id]
        if cond.get("english_main_lexeme", "") != expected_main or cond.get("raw_P_expression", "") != expected_raw:
            raise ValueError(f"FS01 conditional ledger main/raw after differs on {item_id}")
        if cond.get("conditional_forms", []) != forms or cond.get("local_limit", "") != expected_limit:
            raise ValueError(f"FS01 conditional ledger conditions/limit differ on {item_id}")
        app = applied.get(item_id)
        if not app or app.get("after_values_installed_on_current_candidate") != "true" or app.get("before_values_matched") != "true":
            raise ValueError(f"FS01 FN02 application ledger does not mark exact before/after install on {item_id}")
        if delta.get("delta_kind") == "conditional-only" and not expected_main:
            if app.get("prior_rendering_id", "") != (carrier.get("rendering_id") or "") or app.get("rendering_id"):
                raise ValueError(f"FS01 conditional-only delta changed more than the active rendering link for {item_id}")
        if int(app.get("conditional_form_count", "-1")) != len(forms):
            raise ValueError(f"FS01 FN02 conditional form count mismatch on {item_id}")
        if expected_main and selected.get("rendering_id"):
            rend = renders_by_id.get(selected["rendering_id"])
            if not rend or rend.get("item_id") != item_id or rend.get("english_form") != expected_main:
                raise ValueError(f"Selected rendering form does not follow exact FN02 after for {item_id}")
        if item_id == "NOM-002732":
            if selected.get("english_main") or selected.get("rendering_id"):
                raise ValueError("NOM-002732 after did not remain conditional-only without a selected REND")
            link = linkage_by_id[item_id]
            if link.get("rendering_id") or link.get("candidate_rendering_ids") != "REND-006384" or "conditional-only after value" not in link.get("linkage_status", ""):
                raise ValueError("NOM-002732 active REND detachment/history pointer differs")
            history = renders_by_id.get("REND-006384")
            fb_history = {row["rendering_id"]: row for row in tsv(FB_CAND / "nomenclature/rendering-candidates.tsv")[1]}.get("REND-006384")
            if not history or history.get("status") != "proposed" or history != fb_history:
                raise ValueError("NOM-002732 historic REND-006384 is not unchanged proposed history")
        enpr_delta_items.add(item_id)
    if set(applied) != {row["item_id"] for row in fn02_deltas}:
        raise ValueError("FS01 FN02 application ledger item IDs differ from the 30 locked delta IDs")

    # ENPR rows are carried from the exact frozen FN03 payload with only ID substitution.
    fn03_source_path = FN03_BUILD / "enpr-local-payload.tsv"
    fn03_source_bytes = read_bytes(fn03_source_path)
    if sha_bytes(fn03_source_bytes) != EXPECTED_FN03_PAYLOAD_SHA:
        raise ValueError("FN03 local ENPR payload SHA differs from supplied frozen value")
    fn03_lock_path = FN03_BUILD / "output-locks.json"
    fn03_lock_bytes = read_bytes(fn03_lock_path)
    if sha_bytes(fn03_lock_bytes) != "C3655145C01BA2041E0659FA8989AC99D00C98AE899491CC2265E40277AA0CC3":
        raise ValueError("FN03 output-lock manifest SHA differs from the supplied frozen lock")
    fn03_lock = json.loads(fn03_lock_bytes.decode("utf-8"))
    assert_locked_file(fn03_source_path, output_lock_entry(fn03_lock, "enpr-local-payload.tsv"), "FN03 local ENPR source")
    fn03_copy = CAND / "provenance/fn03-enpr-local-payload.tsv"
    if read_bytes(fn03_copy) != fn03_source_bytes:
        raise ValueError("FS01 FN03 provenance payload is not byte-identical to frozen source")
    if read_bytes(CAND / "provenance/fn03-output-locks.json") != fn03_lock_bytes:
        raise ValueError("FS01 FN03 output-lock provenance is not byte-identical to frozen source lock")
    fn03_fields, fn03_rows = tsv(fn03_source_path)
    map_fields, enpr_map_rows = tsv(CAND / "materialization/enpr-local-id-map.tsv")
    if len(fn03_rows) != 21 or len(enpr_map_rows) != 21:
        raise ValueError("Expected exactly 21 ENPR source rows and one-to-one ID mappings")
    enpr_map = mapping_rows(enpr_map_rows, "local_precedent_id", "ENPR local ID map")
    candidate_enpr_fields, candidate_enpr_rows = tsv(CAND / "nomenclature/english-precedents.tsv")
    fb_enpr_fields, fb_enpr_rows = tsv(FB_CAND / "nomenclature/english-precedents.tsv")
    assert_locked_file(FB_CAND / "nomenclature/english-precedents.tsv", output_lock_entry(fb_lock, "nomenclature/english-precedents.tsv"), "FB ENPR base")
    if fn03_fields != candidate_enpr_fields or fb_enpr_fields != candidate_enpr_fields:
        raise ValueError("ENPR table headers changed across source, FB base, and FS01 candidate")
    if candidate_enpr_rows[:len(fb_enpr_rows)] != fb_enpr_rows or len(candidate_enpr_rows) != len(fb_enpr_rows) + 21:
        raise ValueError("FS01 did not retain the full FB ENPR base before appending the 21 FN03 rows")
    expected_enpr_ids = [f"ENPR-{number:06d}" for number in range(2741, 2762)]
    enpr_tail = candidate_enpr_rows[len(fb_enpr_rows):]
    if [row["precedent_id"] for row in enpr_tail] != expected_enpr_ids:
        raise ValueError("FN03 ENPR IDs are not exactly ENPR-002741 through ENPR-002761")
    enpr_verified = 0
    for source_row, candidate_row, id_row in zip(fn03_rows, enpr_tail, enpr_map_rows, strict=True):
        local_id = source_row["precedent_id"]
        expected_standard = id_row["standard_precedent_id"]
        if id_row["local_precedent_id"] != local_id or id_row["item_id"] != source_row["item_id"]:
            raise ValueError(f"FN03 ENPR map does not preserve source key/item for {local_id}")
        if id_row["source_row_sha256"] != canonical_sha(source_row):
            raise ValueError(f"FN03 ENPR map source-row hash mismatch for {local_id}")
        expected_row = dict(source_row)
        expected_row["precedent_id"] = expected_standard
        if candidate_row != expected_row:
            raise ValueError(f"FS01 ENPR row differs from exact FN03 payload apart from assigned ID: {local_id}")
        enpr_verified += 1

    # The current main-selection table retains exactly seven inherited blanks plus the 2732 detachment.
    _, fb_selection_rows = tsv(FB_CAND / "nomenclature/english-main-selections.tsv")
    assert_locked_file(FB_CAND / "nomenclature/english-main-selections.tsv", output_lock_entry(fb_lock, "nomenclature/english-main-selections.tsv"), "FB selection base")
    fb_blank = {row["item_id"] for row in fb_selection_rows if not row.get("rendering_id")}
    selection_blank = {row["item_id"] for row in selection_rows if not row.get("rendering_id")}
    expected_eight = {"NOM-000030", "NOM-000175", "NOM-000322", "NOM-001327", "NOM-001996", "NOM-002732", "NOM-003296", "NOM-003297"}
    if len(fb_blank) != 7 or fb_blank - selection_blank or selection_blank != expected_eight or selection_blank - fb_blank != {"NOM-002732"}:
        raise ValueError(f"Unexpected no-REND set: FB={sorted(fb_blank)}, FS01={sorted(selection_blank)}")
    if "NOM-002732" in enpr_delta_items and "NOM-002732" not in selection_json_by_id:
        raise ValueError("NOM-002732 delta row is missing from current selection projection")

    # Every inspected FS01 candidate file must agree with both frozen manifests.
    candidate_prefix = CAND.resolve().relative_to(ROOT.resolve()).as_posix() + "/"
    for locked_path in list(_inputs):
        if not locked_path.startswith(candidate_prefix):
            continue
        rel_path = locked_path[len(candidate_prefix):]
        if rel_path == "output-locks.json":
            continue
        candidate_path = CAND / Path(rel_path)
        inner_entry = output_lock_entry(cand_lock, rel_path)
        outer_entry = output_lock_entry(outer_lock, "candidate-combination/" + rel_path)
        assert_locked_file(candidate_path, inner_entry, "FS01 candidate scoped file " + rel_path)
        if (inner_entry.get("sha256"), inner_entry.get("bytes")) != (outer_entry.get("sha256"), outer_entry.get("bytes")):
            raise ValueError(f"Outer and candidate locks disagree for candidate file {rel_path}")

    _checks.update({
        "scope": "FS01 candidate-combination transfer mechanics only; no literary acceptance",
        "frozen_lock_hashes": {"outer_output_locks_sha256": EXPECTED_OUTER_LOCK_SHA, "candidate_output_locks_sha256": EXPECTED_CAND_LOCK_SHA},
        "unrouted_raw_records": {"count": 6459, "candidate_bytes_identical_to_FN01": True, "same_unique_keys": True},
        "source_lineage": {"exact_FB_aggregate_line_joins": len(sidecar), "exact_origin_records_joined_by_source_record_number": len(raw_rows), "origin_source_files_hash_checked": len(source_file_hashes), "route_index_record_fields_and_canonical_payload_hashes_checked": 6459},
        "actual_use_routing": {"index_rows": len(route_rows), "item_linked_rows": linked_rows, "unlinked_package_shared_excluded_or_other_rows": unlinked_rows, "linked_item_id_occurrences": linked_id_occurrences, "cross_package_linked_rows": cross_count, "structured_or_exact_key_route_basis_counts_including_no-link_rows": dict(methods), "source_files": len(route_source_hashes)},
        "NIE": {"exact_five_field_source_to_after_consumer_joins": nie_checked},
        "NAME_and_formal_Chinese_layer": {"proposal_overlay_rows_recomputed": len(overlay_rows), "forms_origins_name_analysis_exact_formal_copies": len(chinese_tables), "candidate_item_rows_with_all_M2_fields_equal_formal": len(candidate_item_map)},
        "FN02": {"locked_after_rows_reused_from_prior_independent_report": len(fn02_deltas), "current_selection_and_conditional_after_rows_checked": len(fn02_deltas), "additional_rendering_state_change": "NOM-002732 current REND link detached; prior REND-006384 remains byte-value-identical proposed history"},
        "FN03_ENPR": {"exact_source_rows_with_ID_only_substitution": enpr_verified, "assigned_ID_range": "ENPR-002741–ENPR-002761", "source_status_and_date_fields_preserved": True},
        "no_REND": {"FB_inherited_blank_rows": len(fb_blank), "FS01_blank_rows": len(selection_blank), "single_additional_detachment": "NOM-002732", "historic_REND_006384_status": "proposed and unchanged from FB"},
        "not_checked": ["literary appropriateness or acceptance of English forms", "whole 3,355-member M3 QA", "formal candidate installation", "the in-progress subsequent native final candidate"],
    })

    with (OUT / "source-record-line-hashes.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for row in sidecar:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")

    input_locks = {"schema_version": 1, "status": "exact scoped FS01 transfer audit inputs; no acceptance", "files": sorted(_inputs.values(), key=lambda row: row["path"])}
    (OUT / "input-locks.json").write_text(json.dumps(input_locks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (OUT / "mechanical-checks.json").write_text(json.dumps(_checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    report = f"""# FS01 transfer verification (independent mechanical scope)

Status: scoped transfer checks passed. This report is not a literary acceptance, M3 receipt, or whole-project QA.

## Frozen scope and result

- FS01 task identity: `01a1330a-b992-7250-bba3-a493a41dc162`; the outer lock and candidate-combination lock match the supplied frozen SHA-256 values (`{EXPECTED_OUTER_LOCK_SHA}` and `{EXPECTED_CAND_LOCK_SHA}`). The outer manifest declares 618 outputs; this audit rechecks only the listed directly relevant files.
- All 6,459 FN01 unrouted records are byte-identical in FS01. The route index has one unique key for every row and carries the exact originating source path, file hash, record number, route, FB aggregate line, and canonical payload hash. The sidecar records raw FB line hashes, line-addressable origin JSONL hashes, and canonical source-record hashes.
- Each of the 6,459 source records matches both its original line in the locked FB `actual-use-payloads.jsonl` aggregate and its `record_number` row in the exact origin file; all 15 origin-file hashes match the values repeated in those records. No English string was used to infer an item link.
- Recomputed routing: 2,012 rows have item links supported by structured source fields, exact local-key mapping, exact structured NOM/FORM line keys, or exact joins; 4,447 remain package-level/shared/excluded/other with their retained disposition and evidence. Per-package and disposition summaries agree with their row-level counts.
- All 175 NIE bindings uniquely join to the copied after-consumer data using the complete source file, line, anchor, span, and surface key; the linked item and precise after-consumer reference match.

## Named transfer checks

- The 270 NAME proposal-overlay rows recompute exactly from the FB candidate and current formal NAME rows. The candidate `forms.tsv`, `chinese-origins.tsv`, and `name-analysis.tsv` are byte-identical to formal current tables; all M2 fields in each candidate item row equal the current formal values.
- The 30 locked FN02 after records match the FS01 selection and conditional projections exactly. The earlier independent FN02 report and its lock are reused; before-value review and literary choices are not repeated here. NOM-002732 has no active main-to-REND link, while REND-006384 remains proposed history identical to the FB row.
- FN03's 21 rows are preserved exactly in provenance and appended to ENPR with only IDs changed to ENPR-002741–ENPR-002761. The one-to-one map hashes each exact source row; status and source-date fields are unchanged.
- There are eight no-REND main-selection rows: the seven inherited blanks plus NOM-002732's conditional-only detachment. REND-006384 remains in the candidate history as proposed.

## Boundaries

This is a deterministic transfer audit only. It does not choose or approve English wording, reassess P/C/A reasoning, install a formal candidate, or certify full 3,355-member M3 QA. The previously reported mixed candidate-nomenclature/formal-termbase validation diagnostic is outside this bounded transfer check and is not treated here as an M2 failure. The subsequent native final candidate was not inspected.

Reproduction: run `python verify_fs01_transfer.py` from this directory. `mechanical-checks.json`, `input-locks.json`, and `source-record-line-hashes.jsonl` provide the detailed machine-readable result and exact evidence.
"""
    (OUT / "REPORT.md").write_text(report, encoding="utf-8", newline="\n")

    output_files = [OUT / "verify_fs01_transfer.py", OUT / "REPORT.md", OUT / "input-locks.json", OUT / "mechanical-checks.json", OUT / "source-record-line-hashes.jsonl"]
    output_lock = {
        "schema_version": 1,
        "status": "scoped independent transfer-verification artifacts; no acceptance",
        "files": [
            {"path": file.name, "sha256": sha_bytes(file.read_bytes()), "bytes": file.stat().st_size}
            for file in sorted(output_files, key=lambda item: item.name)
        ],
    }
    (OUT / "output-locks.json").write_text(json.dumps(output_lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": "passed_scoped_transfer_checks", "output_dir": OUT.as_posix(), "checks": _checks}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
