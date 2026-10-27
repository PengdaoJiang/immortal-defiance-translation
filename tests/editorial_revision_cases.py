"""Read-only adapters for bounded, real revision records; never publish or call models.

The graph predicts affected instances from explicit identities and dependencies.
It does not infer literary equivalence, grant acceptance, or turn file hashes
into semantic dependencies. Output locks authenticate the evidence only.
"""
from __future__ import annotations

import hashlib
import json
import re
from scripts.project_paths import Path

from scripts import editorial_delta as delta


FAMILY_BASE = "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/"
NAMES = FAMILY_BASE + "cultural-personal-names-six/"
EMPTY = FAMILY_BASE + "emptiness-family/"
NAMES_A = "build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/cultural-personal-names-six/adjudication.md"
TIMINGS = {
    "supplied-sentence": "build/editorial-latency-probe-20261019-v1/summary.json",
    "reading-sentence": "build/editorial-latency-probe-reading-20261019-v1/summary.json",
    "residual-moment": "build/editorial-roundtrip-moment-20261020-v1/summary.json",
}


def _sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def _encoded(value):
    return delta._encoded(value)


class _Evidence:
    """One analysis invocation's read cache, not a persistent project facility."""
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.raw = {}
        self.parsed = {}
        self.refs = {}

    def read(self, relative):
        path = (self.root / relative).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError("evidence escapes checkout")
        relative = path.relative_to(self.root).as_posix()
        if relative not in self.raw:
            self.raw[relative] = path.read_bytes()
        return self.raw[relative]

    def ref(self, relative):
        if relative not in self.refs:
            self.refs[relative] = {"path": Path(relative).as_posix(), "sha256": _sha(self.read(relative))}
        return dict(self.refs[relative])

    def document(self, relative):
        if relative not in self.parsed:
            self.parsed[relative] = delta._json(self.read(relative))
        return self.parsed[relative]

    def rows(self, relative):
        if relative not in self.parsed:
            self.parsed[relative] = [delta._json(line) for line in self.read(relative).splitlines() if line.strip()]
        return self.parsed[relative]

    def frozen(self, prefix):
        locks = self.document(prefix + "output-locks.json")
        for entry in locks["files"]:
            raw = self.read(entry["path"])
            if _sha(raw) != entry["sha256"] or ("bytes" in entry and len(raw) != entry["bytes"]):
                raise ValueError("frozen evidence mismatch: " + entry["path"])
        return {"verified_files": len(locks["files"]), "status": locks.get("status"),
                "evidence": self.ref(prefix + "output-locks.json")}


def _case(case_id, roots):
    return {"schema_version": 1, "id": case_id, "nodes": [], "roots": list(roots),
            "edges": [], "obligations": [], "atoms": [], "tasks": [],
            "contract": {"mode": "current-pca", "chains": []},
            "resources": {"model_slots": 3, "publish_slots": 1},
            "decision_tasks": [], "delivery_tasks": [],
            "scope_note": "Historical bounded revision experiment; no production resumption or formal acceptance.",
            "_node_ids": set(), "_edge_ids": set()}


def _node(case, identity, kind, **metadata):
    if identity not in case["_node_ids"]:
        case["_node_ids"].add(identity)
        case["nodes"].append({"id": identity, "kind": kind, **metadata})
    return identity


def _edge(case, source, target, kind, evidence, **metadata):
    value = {"from": source, "to": target, "kind": kind, "evidence": evidence, **metadata}
    key = (source, target, kind)
    if key not in case["_edge_ids"]:
        case["_edge_ids"].add(key)
        case["edges"].append(value)


def _seal(case):
    case.pop("_node_ids", None)
    case.pop("_edge_ids", None)
    return case


def _atom(case, identity, kind, value, **metadata):
    case["atoms"].append({"id": identity, "kind": kind, "sha256": _sha(_encoded(value)), **metadata})
    return identity


def _triplet(content, conditions, responsibility):
    return {"content": _sha(_encoded(content)), "conditions": _sha(_encoded(conditions)),
            "responsibility": _sha(_encoded(responsibility))}


def _read_critical_paragraphs(root, paragraph_ids, header, *, _reader=None):
    """Select declared rows from exact generated source inputs, not a SQL cache.

    The locked header pairs a paragraph manifest with a critical-text version.
    Both originals must match. A regenerated database's timestamp or binary
    layout is neither source evidence nor a prerequisite for this reader.
    """
    reader = _reader or _Evidence(root)
    manifest = header["paragraph_manifest"]
    expected_manifest = header["paragraph_manifest_sha256"]
    if reader.ref(manifest)["sha256"] != expected_manifest:
        raise ValueError("critical paragraph manifest differs from locked source header")
    critical_path = header.get("critical_text_path", "build/zh-critical.txt")
    if reader.ref(critical_path)["sha256"] != header["critical_text_sha256"]:
        raise ValueError("critical text differs from locked source header")
    wanted = set(paragraph_ids)
    if any(not isinstance(identity, str) or not re.fullmatch(r"SU-\d+-P\d+", identity)
           for identity in wanted):
        raise ValueError("invalid explicit source paragraph identity")
    selected = {}
    # The manifest is the standard paragraph projection, already content-bound
    # by the header. Return only requested rows, preserving missing as unknown.
    for raw in reader.read(manifest).splitlines():
        row = delta._json(raw)
        if not isinstance(row, dict):
            raise ValueError("critical paragraph manifest row is not an object")
        paragraph_id = row.get("paragraph_id")
        if paragraph_id not in wanted:
            continue
        text, digest = row.get("zh_critical"), row.get("critical_sha256")
        if (paragraph_id in selected or not isinstance(text, str)
                or _sha(text.encode("utf-8")) != digest):
            raise ValueError("critical paragraph content/hash mismatch: " + paragraph_id)
        selected[paragraph_id] = {"paragraph_id": paragraph_id, "zh_critical": text,
                                  "critical_sha256": digest}
    records = [selected[identity] for identity in sorted(selected)]
    missing = sorted(wanted - selected.keys())
    return {"paragraphs": records, "missing_paragraph_ids": missing,
            "critical_text_sha256": header["critical_text_sha256"], "manifest": reader.ref(manifest),
            "critical_text": reader.ref(critical_path),
            "read_mode": "read-only declared paragraph IDs from the exact generated manifest; no database"}


def _explicit_anchors(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key in {"paragraph_id", "source_anchor", "anchor"} and isinstance(child, str) and re.fullmatch(r"SU-\d+-P\d+", child):
                yield child
            yield from _explicit_anchors(child)
    elif isinstance(value, list):
        for child in value:
            yield from _explicit_anchors(child)


def _mechanical_tasks(case, atoms, representations, evidence):
    case["tasks"] = [
        {"id": "prepare", "kind": "mechanical", "depends_on": [], "requires": atoms,
         "representations": representations, "duration": {"kind": "unknown", "evidence": evidence}},
        {"id": "publish", "kind": "publish", "depends_on": [
            {"task": "prepare", "kind": "information", "evidence": evidence}],
         "requires": [], "representations": [{"id": "no-model-payload", "covers": [], "bytes": 0, "evidence": evidence}],
         "duration": {"kind": "unknown", "evidence": evidence}}]
    case["delivery_tasks"] = ["publish"]


def _mechanical_routes(case, evidence):
    """Only route already represented obligations; never create literary approval."""
    covered = {row["node"] for row in case["obligations"]}
    for node in case["nodes"]:
        if node["id"] not in covered:
            case["obligations"].append({"id": "route:" + node["id"], "node": node["id"],
                "mode": "propagate", "evidence": evidence, "tasks": ["publish"]})


def build_names_case(root, *, _reader=None):
    """Exact historical 1122 scope, not a fresh judgment of 95 occurrences."""
    reader = _reader or _Evidence(root)
    locks = reader.frozen(NAMES)
    proposal_ref, use_ref, a_ref = (reader.ref(NAMES + "proposal.json"),
                                   reader.ref(NAMES + "actual-use-successors.jsonl"), reader.ref(NAMES_A))
    proposal = next(row for row in reader.document(NAMES + "proposal.json")["items"] if row["item_id"] == "NOM-001122")
    uses = [row for row in reader.rows(NAMES + "actual-use-successors.jsonl") if row["item_id"] == "NOM-001122"]
    case = _case("names-1122", ["item:NOM-001122"])
    _node(case, "item:NOM-001122", "item", item_id="NOM-001122")
    _node(case, "consumer:names", "current-consumer")
    required = [_atom(case, "candidate:1122", "candidate", proposal)]
    for row in uses:
        uid = _node(case, "use:" + row["local_use_key"], "use", item_id=row["item_id"],
                    paragraph_id=row["source_paragraph_id"], span=row["span_zero_based_half_open"],
                    conditions_sha256=_sha(_encoded(row["voice_and_conditions"])), source_ref=use_ref)
        pid = _node(case, "paragraph:" + row["source_paragraph_id"], "paragraph")
        _edge(case, "item:NOM-001122", uid, "semantic", [proposal_ref, use_ref])
        _edge(case, uid, pid, "projection", [use_ref])
        _edge(case, uid, "consumer:names", "projection", [use_ref])
        state = _triplet(row, row["voice_and_conditions"], a_ref)
        case["obligations"].append({"id": "inherit:" + uid, "node": uid, "mode": "inherit",
            "evidence": [use_ref, a_ref], "baseline": state, "current": dict(state), "tasks": ["publish"]})
        required.extend([_atom(case, "candidate:" + uid, "candidate", row),
                         _atom(case, "condition:" + uid, "condition", row["voice_and_conditions"])])
    carriers = []
    for name in ("exact-field-deltas.jsonl", "current-carrier-deltas.jsonl", "proposed-renderings.jsonl"):
        ref = reader.ref(NAMES + name)
        selected = [row for row in reader.rows(NAMES + name) if row.get("item_id") == "NOM-001122"]
        for index, row in enumerate(selected):
            fid = _node(case, "field:" + name + ":" + str(index), "field", target=row.get("document", row.get("asset", row.get("table"))),
                        pointer=row.get("pointer"), exact_record_sha256=_sha(_encoded(row)), source_ref=ref)
            _edge(case, "item:NOM-001122", fid, "projection", [proposal_ref, ref])
            _edge(case, fid, "consumer:names", "projection", [ref])
            required.append(_atom(case, "candidate:" + fid, "candidate", row))
        carriers.extend(selected)
    payload = {"proposal": proposal, "actual_uses": uses, "field_and_carrier_changes": carriers}
    _mechanical_tasks(case, required, [{"id": "raw-1122-complete-scope", "covers": required,
                                     "bytes": len(_encoded(payload)), "evidence": [proposal_ref, use_ref, a_ref]}], [use_ref, a_ref])
    # Historical acceptance is not a measurement of today's applicability
    # check. The existing preparation/consistency task remains an unknown clock.
    case["decision_tasks"] = ["prepare"]
    readlocks = reader.document(NAMES + "source-read-locks.json")
    allowed = {row["paragraph_id"]: row["critical_sha256"] for row in readlocks["records"]}
    mismatches = [row["local_use_key"] for row in uses if allowed.get(row["source_paragraph_id"]) != row["critical_text_sha256"]]
    case["validation"] = {"output_locks": locks, "use_count": len(uses),
        "unique_paragraph_count": len({row["source_paragraph_id"] for row in uses}),
        "source_read_lock_mismatches": mismatches,
        "target_oracle": "record-internal only: no independent complete 95-target list found",
        "historical_adjudication_ref": a_ref, "new_acceptance_granted": False,
        "reuse_requires_exact_current_applicability": True}
    case["unknown_boundaries"] = ["This historical scope does not prove all-book discovery or current acceptance.",
                                  "Historical A text corroborates the scope; the complete acceptance chain is not revalidated here."]
    _mechanical_routes(case, [use_ref, a_ref])
    return _seal(case)


def _base_emptiness(reader):
    """Predict membership from frozen PRE-state inputs, without inspecting deltas."""
    proposal = reader.document(EMPTY + "proposal.json")
    roots = {row["item_id"] for row in proposal["items"]}
    inputs = reader.document(EMPTY + "input-locks.json")
    assets = [entry for entry in inputs["files"] if entry["path"].endswith("/actual-use-current.jsonl")]
    owners, occurrences, source_records = {}, {}, {}
    for entry in assets:
        asset = entry["path"]
        if _sha(reader.read(asset)) != entry["sha256"]:
            raise ValueError("prestate input lock mismatch: " + asset)
        for index, row in enumerate(reader.rows(asset), 1):
            association, projection = row.get("association", {}), row.get("current_projection", {})
            item_ids = (set(association.get("direct_item_ids", [])) |
                        set(association.get("linked_item_ids", [])) | {projection.get("item_id")}) & roots
            if not item_ids:
                continue
            key = association["source_key_sha256"]
            owners.setdefault(key, set()).update(item_ids)
            occurrences.setdefault(key, []).append({"asset": asset, "line": index, "item_ids": sorted(item_ids)})
            source_records[(asset, index)] = row
    return proposal, roots, owners, occurrences, source_records, [reader.ref(entry["path"]) for entry in assets]


def build_emptiness_case(root, root_item_ids=None, *, _reader=None):
    """Compile a selected root set from independent prestate associations.

    The held-out current-use delta membership is inspected only after the
    prediction. Its actual after-values are then legitimate candidate input,
    never the source of the prediction being tested.
    """
    reader = _reader or _Evidence(root)
    freeze = reader.frozen(EMPTY)
    proposal, all_roots, owners, occurrences, baseline_records, baseline_refs = _base_emptiness(reader)
    selected_roots = all_roots if root_item_ids is None else set(root_item_ids)
    if not selected_roots or not selected_roots <= all_roots:
        raise ValueError("roots must be a nonempty subset of the frozen thirteen-item scope")
    predicted_all = set(owners)
    predicted_selected = {key for key, item_ids in owners.items() if item_ids & selected_roots}
    # This is the held-out target oracle. It did not choose the baseline assets
    # (those came from input-locks) or construct the owner relation above.
    oracle = reader.rows(EMPTY + "current-use-deltas.jsonl")
    by_key = {row["source_key_sha256"]: row for row in oracle}
    if len(by_key) != len(oracle):
        raise ValueError("historical target oracle contains duplicate logical source keys")
    target_keys = set(by_key)
    tuple_index, local_index = {}, {}

    def exact_bindings(value):
        if isinstance(value, dict):
            anchor = value.get("paragraph_id", value.get("source_anchor", value.get("anchor")))
            span = value.get("source_span", value.get("consumed_span", value.get("span")))
            if span is None and "span_start" in value and "span_end" in value:
                span = [value["span_start"], value["span_end"]]
            if isinstance(anchor, str) and re.fullmatch(r"SU-\d+-P\d+", anchor) and isinstance(span, list) and len(span) == 2 and all(type(x) is int for x in span):
                yield (anchor, *span)
            for child in value.values():
                yield from exact_bindings(child)
        elif isinstance(value, list):
            for child in value:
                yield from exact_bindings(child)

    for record in baseline_records.values():
        key = record["association"]["source_key_sha256"]
        for binding in exact_bindings(record.get("current_projection", {}).get("payload", {})):
            tuple_index.setdefault(binding, set()).add(key)
    for key, row in by_key.items():
        for operation in row["operations"]:
            after = operation.get("after")
            consumer = after.get("consumer") if isinstance(after, dict) else None
            if isinstance(consumer, dict) and isinstance(consumer.get("local_binding_key"), str):
                local_index.setdefault(consumer["local_binding_key"], set()).add(key)
    oracle_ref = reader.ref(EMPTY + "current-use-deltas.jsonl")
    proposal_ref = reader.ref(EMPTY + "proposal.json")
    suffix = "all" if selected_roots == all_roots else "+".join(sorted(selected_roots))
    case = _case("emptiness-" + suffix, ["item:" + item for item in sorted(selected_roots)])
    case["contract"] = {"mode": "research-hypothesis", "reason": "Frozen P has no new independent C/A; no identities or acceptance invented.", "chains": []}
    for item in sorted(all_roots):
        _node(case, "item:" + item, "item", item_id=item)
        case["obligations"].append({"id": "root-judgment:" + item, "node": "item:" + item,
                                   "mode": "unresolved", "evidence": [proposal_ref], "tasks": ["publish"]})
    _node(case, "consumer:current-uses", "current-consumer")
    required, context_rows, placement_errors = [], [], []
    selected_items = [row for row in proposal["items"] if row["item_id"] in selected_roots]
    for row in selected_items:
        required.append(_atom(case, "candidate:" + row["item_id"], "candidate", row))
    for key in sorted(predicted_all):
        uid = _node(case, "use:" + key, "use", source_key=key, explicit_prestate_roots=sorted(owners[key]))
        for item in sorted(owners[key]):
            _edge(case, "item:" + item, uid, "semantic", baseline_refs,
                  meaning="explicit structural dependency, not automatic same-sense ownership")
        if key not in by_key:
            unknown = _node(case, "unknown:no-successor:" + key, "unknown")
            _edge(case, uid, unknown, "unknown", baseline_refs)
            continue
        change = by_key[key]
        asset, line = change["current_asset"], change["current_line_1_based"]
        old = baseline_records.get((asset, line))
        if old is None or old["association"].get("source_key_sha256") != key or old["association"].get("raw_record_sha256") != change["raw_record_sha256"]:
            placement_errors.append(key)
            continue
        payload = old.get("current_projection", {}).get("payload", {})
        exact = payload.get("exact_use_record", {})
        conditions = {"prestate_payload": payload, "explicit_scope_roles": old.get("current_scope_roles", []),
                      "unchanged_fields": change.get("unchanged", [])}
        paragraph = exact.get("paragraph_id", exact.get("source_anchor"))
        if paragraph:
            pid = _node(case, "paragraph:" + paragraph, "paragraph")
            _edge(case, uid, pid, "projection", [reader.ref(asset)])
        current = _node(case, "carrier:" + key, "current-carrier", asset=asset, line=line,
                        span=[exact.get("span_start"), exact.get("span_end")], paragraph_id=paragraph,
                        conditions_sha256=_sha(_encoded(conditions)), evidence=oracle_ref)
        _edge(case, uid, current, "projection", [oracle_ref])
        _edge(case, current, "consumer:current-uses", "projection", [oracle_ref])
        for index, operation in enumerate(change["operations"]):
            opid = _node(case, f"operation:{key}:{index}", "field", pointer=operation["pointer"],
                         operation_identity=_sha(_encoded(operation)))
            _edge(case, uid, opid, "projection", [oracle_ref])
            _edge(case, opid, current, "projection", [oracle_ref])
        for index, mirror in enumerate(change.get("cross_asset_mirrors", [])):
            mid = _node(case, f"mirror:{key}:{index}", "current-mirror", exact_binding=mirror)
            _edge(case, current, mid, "projection", [oracle_ref])
            _edge(case, mid, "consumer:current-uses", "projection", [oracle_ref])
        case["obligations"].append({"id": "new-judgment:" + key, "node": uid,
                                   "mode": "unresolved", "evidence": [proposal_ref, oracle_ref], "tasks": ["publish"]})
        if key in predicted_selected:
            context_rows.append({**change, "bound_prestate": old, "exact_instance_conditions": conditions})
            required.extend([_atom(case, "candidate:" + uid, "candidate", change),
                             _atom(case, "source:" + uid, "source", old),
                             _atom(case, "condition:" + uid, "condition", conditions)])
    # Item-owned table/producer-field changes are explicit, separate from use
    # membership. They are not used to predict the held-out 1490 instances.
    field_doc = reader.document(EMPTY + "exact-field-deltas.json")
    field_ref = reader.ref(EMPTY + "exact-field-deltas.json")
    selected_fields = []
    for index, row in enumerate(field_doc["field_changes"]):
        fid = _node(case, "item-field:" + str(index), "field", item_id=row["item_id"],
                    target=row.get("document", row.get("table")), pointer=row.get("pointer"),
                    row_key=row.get("row_key"), field=row.get("field"), record_sha256=_sha(_encoded(row)),
                    source_ref=field_ref, source_index=index)
        _edge(case, "item:" + row["item_id"], fid, "projection", [field_ref])
        _edge(case, fid, "consumer:current-uses", "projection", [field_ref])
        case["obligations"].append({"id": "field-judgment:" + str(index), "node": fid,
                                   "mode": "unresolved", "evidence": [field_ref], "tasks": ["publish"]})
        if row["item_id"] in selected_roots:
            selected_fields.append(row)
            required.append(_atom(case, "candidate:" + fid, "candidate", row))
    selected_renderings = []
    for index, row in enumerate(field_doc["new_rendering_records"]):
        item = row.get("item_id")
        rid = _node(case, "rendering:" + str(index), "rendering", item_id=item,
                    record_sha256=_sha(_encoded(row)), source_ref=field_ref, source_index=index)
        if item in all_roots:
            _edge(case, "item:" + item, rid, "projection", [field_ref])
            if item in selected_roots:
                selected_renderings.append(row)
                required.append(_atom(case, "candidate:" + rid, "candidate", row))
    # Carrier bindings with absent structural selectors remain explicit unknown
    # boundaries; an English-string match cannot assign an owner automatically.
    carrier_ref = reader.ref(EMPTY + "current-carrier-deltas.json")
    carriers, unresolved_carriers = [], []
    for index, row in enumerate(reader.document(EMPTY + "current-carrier-deltas.json")["records"]):
        selector = row.get("selector") or {}
        item = selector.get("item_id")
        if item is None and row["asset"].endswith("/original-P-current-source-bindings.json"):
            prefix_match = re.match(r"^/bindings/(\d+)/", row["operations"][0]["pointer"])
            if prefix_match:
                expected = next(entry["sha256"] for entry in reader.document(EMPTY + "input-locks.json")["files"] if entry["path"] == row["asset"])
                if reader.ref(row["asset"])["sha256"] != expected:
                    raise ValueError("carrier binding prestate differs from input lock")
                item = reader.document(row["asset"])["bindings"][int(prefix_match[1])].get("item_id")
        cid = _node(case, "item-carrier:" + str(index), "current-carrier", asset=row["asset"],
                    selector=selector, record_sha256=_sha(_encoded(row)), source_ref=carrier_ref, source_index=index)
        if item in all_roots:
            _edge(case, "item:" + item, cid, "projection", [carrier_ref])
            if item in selected_roots:
                carriers.append(row)
                required.append(_atom(case, "candidate:" + cid, "candidate", row))
        else:
            unresolved_carriers.append({"index": index, "asset": row["asset"], "reason": "no explicit item selector in this record"})
            for root_id in all_roots:
                _edge(case, "item:" + root_id, cid, "unknown", [carrier_ref],
                      meaning="bounded family carrier without exact owner; retained as unresolved, not assigned by English similarity")
            carriers.append(row)
            required.append(_atom(case, "candidate:" + cid, "candidate", row))
    # Keep all source-bound constructions intact as bounded evidence. A simple
    # local key is not assumed to be the same as a source_key_sha256; missing
    # exact joins are reported, not silently upgraded to semantic equivalence.
    constructions = reader.document(EMPTY + "source-bound-constructions.json")
    construction_ref = reader.ref(EMPTY + "source-bound-constructions.json")
    selected_constructions, unmapped_constructions, exact_joined_constructions = [], [], []
    for group in ("literal_bindings", "derived_constructions", "additional_exact_constructions", "new_emptiness_grade_units"):
        for index, row in enumerate(constructions[group]):
            keys = {row.get("source_key_sha256"), row.get("derived_source_key")} - {None}
            linked = keys & predicted_all
            join_candidates = local_index.get(row.get("local_binding_key"), set())
            if not linked and len(join_candidates) == 1:
                linked = set(join_candidates)
                exact_joined_constructions.append({"group": group, "index": index, "basis": "unique frozen consumer.local_binding_key", "source_keys": sorted(linked)})
            span = row.get("source_span", row.get("span"))
            tuple_candidates = tuple_index.get((row.get("anchor"), *span), set()) if isinstance(span, list) and len(span) == 2 else set()
            if not linked and len(tuple_candidates) == 1:
                linked = set(tuple_candidates)
                exact_joined_constructions.append({"group": group, "index": index, "basis": "unique exact prestate paragraph/span tuple", "source_keys": sorted(linked)})
            explicit = set(row.get("proposed_semantic_item_ids", [])) | set(row.get("semantic_interface_item_ids", [])) | set(row.get("preserve_original_target_ids", []))
            cid = _node(case, f"construction:{group}:{index}", "construction",
                        anchor=row.get("anchor"), span=row.get("source_span", row.get("span")),
                        local_binding_key=row.get("local_binding_key"), source_ref=construction_ref,
                        source_group=group, source_index=index, record_sha256=_sha(_encoded(row)))
            for key in sorted(linked):
                _edge(case, "use:" + key, cid, "projection", [construction_ref, oracle_ref, *baseline_refs])
            for item in sorted(explicit & all_roots):
                _edge(case, "item:" + item, cid, "semantic", [construction_ref])
            if linked & predicted_selected or explicit & selected_roots:
                selected_constructions.append({"group": group, "record": row})
                required.append(_atom(case, "condition:" + cid, "condition", row))
            elif not linked and not explicit:
                unmapped_constructions.append({"group": group, "index": index, "local_binding_key": row.get("local_binding_key")})
                for root_id in all_roots:
                    _edge(case, "item:" + root_id, cid, "unknown", [construction_ref],
                          meaning="bounded construction retained; exact root attribution is not machine-resolvable")
                selected_constructions.append({"group": group, "record": row})
                required.append(_atom(case, "condition:" + cid, "condition", row))
    factored = delta.factor_exact_operations(context_rows)
    if _encoded(delta.expand_exact_operations(factored)) != _encoded(context_rows):
        raise ValueError("factored context changed complete source/condition/span bindings")
    producer_raw = reader.read(EMPTY + "producer.md")
    producer_ref = reader.ref(EMPTY + "producer.md")
    prior_p = "report:existing-P"
    case["atoms"].append({"id": prior_p, "kind": "prior-report", "sha256": _sha(producer_raw)})
    required.append(prior_p)
    # These two complete locked documents are dependencies of the frozen P,
    # not optional context selected by lexical overlap. A narrower dependency
    # has not been established, so every subset retains both whole documents.
    source_window = reader.document(EMPTY + "source-window.json")
    source_window_ref = reader.ref(EMPTY + "source-window.json")
    professional_sources = reader.document(EMPTY + "professional-sources.json")
    professional_ref = reader.ref(EMPTY + "professional-sources.json")
    required.extend([
        _atom(case, "source:frozen-source-window", "source", source_window),
        _atom(case, "source:frozen-professional-sources", "source", professional_sources),
    ])
    if (source_window["critical_text_sha256"] != constructions["critical_text_sha256"] or
            source_window["paragraph_manifest"] != {"path": constructions["paragraph_manifest"],
                                                    "sha256": constructions["paragraph_manifest_sha256"]}):
        raise ValueError("frozen source window and construction source identities differ")
    closure_paragraph_ids = set(_explicit_anchors(context_rows)) | set(_explicit_anchors(selected_constructions))
    window_paragraph_ids = set(_explicit_anchors(source_window))
    paragraph_ids = closure_paragraph_ids | window_paragraph_ids
    full_source = _read_critical_paragraphs(root, paragraph_ids, constructions, _reader=reader)
    current_paragraphs = {row["paragraph_id"]: row for row in full_source["paragraphs"]}
    for paragraph in source_window["paragraphs"]:
        current = current_paragraphs.get(paragraph["paragraph_id"])
        if current is not None and any(paragraph[field] != current[field] for field in ("zh_critical", "critical_sha256")):
            raise ValueError("frozen source window differs from bound critical paragraph: " + paragraph["paragraph_id"])
    for paragraph in full_source["paragraphs"]:
        required.append(_atom(case, "source:paragraph:" + paragraph["paragraph_id"], "source", paragraph))
    for paragraph_id in full_source["missing_paragraph_ids"]:
        missing_id = _node(case, "unknown:critical-source:" + paragraph_id, "unknown", paragraph_id=paragraph_id)
        for root_id in selected_roots:
            _edge(case, "item:" + root_id, missing_id, "unknown", [full_source["manifest"]])
    common = {"items": selected_items, "fields": selected_fields, "renderings": selected_renderings,
              "complete_producer_report": producer_raw.decode("utf-8"),
              "complete_frozen_source_window": source_window,
              "complete_frozen_professional_sources": professional_sources,
              "full_current_critical_source": full_source,
              "old_payload_source_note": "Old payload context/snippets remain historical conditions and routing evidence, never a substitute for the current full critical paragraphs above.",
              "carriers": carriers, "source_bound_constructions": selected_constructions}
    raw_bundle, factored_bundle = {**common, "uses": context_rows}, {**common, "uses": factored}
    representations = [{"id": "raw-exact-instance-context", "covers": required, "bytes": len(_encoded(raw_bundle)),
                        "evidence": [oracle_ref, proposal_ref, source_window_ref, professional_ref]},
                       {"id": "factored-exact-instance-context", "covers": required, "bytes": len(_encoded(factored_bundle)),
                        "evidence": [oracle_ref, proposal_ref, source_window_ref, professional_ref]}]
    _mechanical_tasks(case, required, representations, [oracle_ref, proposal_ref])
    request_roots = sorted(selected_roots)
    request_atom = _atom(case, "request:selected-roots", "other", request_roots)
    extraction = {"id": "resolve-context", "kind": "mechanical", "depends_on": [],
                  "requires": [request_atom], "representations": [{"id": "request-roots", "covers": [request_atom], "bytes": len(_encoded(request_roots)),
                                                         "evidence": [proposal_ref]}],
                  "duration": {"kind": "unknown", "evidence": [proposal_ref, source_window_ref, professional_ref]},
                  "scope": "Post-request evidence retrieval, exact root closure and lossless context compilation; not assumed complete before request time zero."}
    context_dependency = {"task": "resolve-context", "kind": "information", "evidence": [proposal_ref, oracle_ref]}
    case["tasks"].insert(0, extraction)
    next(task for task in case["tasks"] if task["id"] == "prepare")["depends_on"].append(context_dependency)
    for role in ("C", "A"):
        case["atoms"].append({"id": "report:pending-" + role, "kind": "prior-report", "sha256": None,
                              "symbolic": True, "produced_by": "pending-" + role})
    pending_c = {"id": "pending-C", "kind": "model", "role": "C", "depends_on": [context_dependency],
                 "requires": required, "representations": representations,
                 "duration": {"kind": "unknown", "evidence": [producer_ref]},
                 "planning_only": True, "identity": None}
    a_requires = required + ["report:pending-C"]
    pending_a = {"id": "pending-A", "kind": "model", "role": "A", "depends_on": [
                    {"task": "pending-C", "kind": "information", "evidence": [producer_ref]}],
                 "requires": a_requires,
                 "representations": [{**rep, "id": rep["id"] + "-plus-future-C", "covers": a_requires,
                                       "unknown_bytes": ["report:pending-C"]} for rep in representations],
                 "duration": {"kind": "unknown", "evidence": [producer_ref]},
                 "planning_only": True, "identity": None}
    case["tasks"].extend([pending_c, pending_a])
    publication = next(task for task in case["tasks"] if task["id"] == "publish")
    publication["depends_on"].append({"task": "pending-A", "kind": "contract", "evidence": [producer_ref]})
    publication["requires"] = [prior_p, "report:pending-C", "report:pending-A"]
    publication["representations"] = [{"id": "future-actual-chain", "covers": publication["requires"],
        "bytes": len(producer_raw), "unknown_bytes": ["report:pending-C", "report:pending-A"], "evidence": [producer_ref]}]
    case["decision_tasks"] = ["pending-A"]
    case["unknown_boundaries"] = ["New P candidate has no C/A; mechanical preparation is not permission to publish.",
        "Structural linkage is a candidate dependency, not proof of lexical ownership or literary equivalence.",
        "Root subset representations are independently recompiled from predicted closure; times remain unknown."]
    case["validation"] = {"output_locks": freeze, "prediction_inputs": baseline_refs,
        "held_out_target_oracle": oracle_ref, "predicted_all_logical_use_count": len(predicted_all),
        "oracle_logical_use_count": len(target_keys), "missing_targets": sorted(target_keys - predicted_all),
        "spurious_targets": sorted(predicted_all - target_keys), "placement_errors": placement_errors,
        "selected_roots": sorted(selected_roots), "selected_logical_use_keys": sorted(predicted_selected),
        "selected_logical_use_count": len(predicted_selected),
        "selected_operation_count": sum(len(row["operations"]) for row in context_rows),
        "selected_mirror_count": sum(len(row.get("cross_asset_mirrors", [])) for row in context_rows),
        "unattributed_carriers": unresolved_carriers, "unmapped_constructions": unmapped_constructions,
        "exact_joined_constructions": exact_joined_constructions,
        "unmapped_full_context_retained_in_every_possible_subset": True,
        "shared_frozen_context": {"source_window": source_window_ref,
                                  "source_window_paragraph_count": len(source_window["paragraphs"]),
                                  "professional_sources": professional_ref,
                                  "professional_source_count": len(professional_sources["sources"]),
                                  "retained_complete_in_all_subsets": True,
                                  "source_window_extra_to_closure_count": len(window_paragraph_ids - closure_paragraph_ids)},
        "current_source": {"paragraph_count": len(full_source["paragraphs"]), "requested_paragraph_count": len(paragraph_ids),
                           "missing_paragraph_ids": full_source["missing_paragraph_ids"], "critical_text_sha256": full_source["critical_text_sha256"],
                           "manifest": full_source["manifest"], "no_neighbor_or_whole_book_literary_read": True},
        "raw_bytes": representations[0]["bytes"], "factored_bytes": representations[1]["bytes"],
        "clock_origin_includes_request_after_context_resolution": True,
        "factoring_exact_roundtrip": True, "full_1490_oracle_validates_membership_not_new_after_values_or_CA": True,
        "new_acceptance_granted": False}
    _mechanical_routes(case, [oracle_ref, proposal_ref])
    return _seal(case)


def build_timing_cases(root, *, _reader=None):
    """Actual request clocks; fresh representation timings are never fabricated."""
    reader = _reader or _Evidence(root)
    result = {}
    for name, relative in TIMINGS.items():
        report = reader.document(relative)
        ref = reader.ref(relative)
        source_dir = Path(relative).parent
        resumed = name == "residual-moment"
        stages = {row["role"]: row for row in report["stages"]}
        case = _case("timing-" + name, ["change:exact-sentence"])
        _node(case, "change:exact-sentence", "sentence", exact_change=report.get("exact_change"))
        nodes, durations, role_prompts, reports = {}, {}, {}, {}
        for role in ("P", "C", "A"):
            stage = stages[role]
            start = stage["started_seconds"] if resumed else stage["total_seconds"] - stage["elapsed_seconds"]
            end = stage["completed_seconds"] if resumed else stage["total_seconds"]
            nodes[role], durations[role] = (start, end), end - start
            prompt_ref = (source_dir / f"{role}.input.txt").as_posix()
            raw = reader.read(prompt_ref)
            if _sha(raw) != stage["prompt_sha256"]:
                raw = raw.replace(b"\r\n", b"\n")
            if _sha(raw) != stage["prompt_sha256"]:
                raise ValueError("recorded exact prompt unavailable: " + prompt_ref)
            role_prompts[role] = raw
            output_ref = ((source_dir / "workspace" / stage["output_path"]).as_posix()
                          if resumed else (source_dir / f"{role}.md").as_posix())
            report_raw = reader.read(output_ref)
            if _sha(report_raw) != stage["output_sha256"]:
                report_raw = report_raw.replace(b"\r\n", b"\n")
            if _sha(report_raw) != stage["output_sha256"]:
                raise ValueError("recorded complete role report unavailable: " + output_ref)
            for prior_raw in reports.values():
                if prior_raw not in raw:
                    raise ValueError("actual prior complete report missing from later locked prompt")
            reports[role] = report_raw
            case["atoms"].append({"id": "input:" + role, "kind": "source", "sha256": _sha(raw)})
            case["atoms"].append({"id": "report:" + role, "kind": "prior-report",
                                  "sha256": stage["output_sha256"], "produced_by": role})
        setup_duration = nodes["P"][0]
        decision = report.get("decision_seconds", report["total_seconds"])
        bookkeeping = decision - setup_duration - sum(durations.values())
        if min(setup_duration, bookkeeping, *durations.values()) < -1e-6:
            raise ValueError("historical clock intervals are inconsistent")
        zero_rep = {"id": "no-model-payload", "covers": [], "bytes": 0, "evidence": [ref]}
        case["tasks"].append({"id": "extract", "kind": "mechanical", "depends_on": [], "requires": [],
                              "representations": [zero_rep], "duration": {"kind": "observed", "seconds": setup_duration,
                                  "representation_id": "no-model-payload", "evidence": [ref]}})
        for index, role in enumerate(("P", "C", "A")):
            previous = ("P", "C", "A")[:index]
            required = ["input:" + role, *["report:" + value for value in previous]]
            dependencies = [{"task": value, "kind": "information", "evidence": [ref]} for value in previous]
            if not previous:
                dependencies = [{"task": "extract", "kind": "information", "evidence": [ref]}]
            representation = "observed-prompt-" + role
            case["tasks"].append({"id": role, "kind": "model", "role": role,
                "identity": stages[role]["task_id"], "depends_on": dependencies, "requires": required,
                "representations": [{"id": representation, "covers": required, "bytes": len(role_prompts[role]),
                                     "evidence": [reader.ref((source_dir / f"{role}.input.txt").as_posix())]}],
                "duration": {"kind": "observed", "seconds": durations[role], "representation_id": representation,
                             "evidence": [ref]},
                "recorded_usage": stages[role].get("usage"),
                "usage_semantics": "resumed cumulative totals; current-turn delta unknown" if resumed else "recorded ephemeral turn",
                "requested_model": report.get("model"), "requested_effort": report.get("effort"),
                "effective_profile_verified": False})
        case["tasks"].append({"id": "record-decision", "kind": "mechanical", "depends_on": [
            {"task": "A", "kind": "information", "evidence": [ref]}], "requires": [], "representations": [zero_rep],
            "duration": {"kind": "observed", "seconds": max(0, bookkeeping), "evidence": [ref],
                         "representation_id": "no-model-payload"},
            "clock_note": "Sum of observed between-call and final-report gaps, not pure computation or a fabricated model latency."})
        case["tasks"].append({"id": "delivery-unobserved", "kind": "publish", "depends_on": [
            {"task": "record-decision", "kind": "contract", "evidence": [ref]}],
            "requires": [], "representations": [zero_rep], "duration": {"kind": "unknown", "evidence": [ref]}})
        case["contract"]["chains"] = [{"producer": "P", "counter": "C", "adjudicator": "A"}]
        case["obligations"] = [{"id": "new-exact-sentence-judgment", "node": "change:exact-sentence", "mode": "judge",
                                "evidence": [ref], "tasks": ["delivery-unobserved"]}]
        case["decision_tasks"], case["delivery_tasks"] = ["record-decision"], ["delivery-unobserved"]
        case["validation"] = {"source": ref, "exact_decision_clock_seconds": decision,
            "timing_boundary": report.get("timing_boundary", "function entry before supplied-context extraction; no delivery tested"),
            "failed_phase": report.get("failed_phase"), "errors": report.get("errors", []),
            "actual_total_seconds": report["total_seconds"], "publication_tested": report.get("publication_tested", False),
            "original_extraction_seconds": report.get("extraction_complete_seconds"),
            "original_isolation_seconds": report.get("isolation", {}).get("elapsed_seconds"),
            "new_representation_runtime": None, "formal_acceptance": False}
        case["validation"]["actual_prior_report_bytes_present_in_later_prompts"] = True
        case["unknown_boundaries"] = ["Times belong to the original request and exact prompt representation only.",
            "Requested profile is not verified effective profile; no extrapolation across representations.",
            "No full-project delivery was observed; moment failed at responsibility archival."]
        result[case["id"]] = _seal(case)
    return result


def build_real_cases(root):
    reader = _Evidence(root)
    names = build_names_case(root, _reader=reader)
    cases = [names, build_emptiness_case(root, _reader=reader),
             build_emptiness_case(root, ["NOM-000825"], _reader=reader),
             build_emptiness_case(root, ["NOM-001054", "NOM-001120"], _reader=reader)]
    cases.extend(build_timing_cases(root, _reader=reader).values())
    for path, raw in reader.raw.items():
        if (reader.root / path).read_bytes() != raw:
            raise ValueError("evidence changed during analysis: " + path)
    return {"cases": {case["id"]: case for case in cases},
            "validation": {case["id"]: case["validation"] for case in cases},
            "evidence": [reader.ref(path) for path in sorted(reader.raw)]}
