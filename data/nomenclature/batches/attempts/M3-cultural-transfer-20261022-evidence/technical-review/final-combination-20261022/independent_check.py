"""Bounded read-only M3 delivery audit. No guards, transactions or copies."""
from pathlib import Path
import csv
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from collections import defaultdict

OUT = Path(__file__).resolve().parent
ROOT = next(x for x in OUT.parents if (x / "AGENTS.md").is_file())
sys.path.insert(0, str(ROOT / "scripts"))
import novel_pipeline as p

D = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/final-combination-20261022"
CD = D / "candidate-root/data"
inputs = {}
errors = []
results = {}
cache = {}

def rel(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()

def path(value):
    q = (ROOT / value).resolve()
    q.relative_to(ROOT)
    return q

def lock(q, expected=None, size=None):
    q = Path(q).resolve()
    name = rel(q)
    stat = q.stat()
    key = (name, stat.st_size, stat.st_mtime_ns)
    if key not in cache:
        h = hashlib.sha256()
        with q.open("rb") as f:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                h.update(block)
        cache[key] = h.hexdigest().upper()
    got = {"path": name, "sha256": cache[key], "bytes": stat.st_size}
    inputs[name] = got
    check(expected is None or got["sha256"] == expected, "hash", name)
    check(size is None or stat.st_size == size, "bytes", name)
    return got

def check(ok, kind, detail):
    if not ok:
        errors.append({"kind": kind, "detail": detail})
    return ok

def js(q):
    lock(q)
    return json.loads(Path(q).read_text(encoding="utf-8-sig"))

def lines(q):
    lock(q)
    return [json.loads(x) for x in Path(q).read_text(encoding="utf-8-sig").splitlines() if x.strip()]

def rows(q):
    lock(q)
    with Path(q).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items() if k != "_line_number"}
    if isinstance(value, list):
        return [clean(v) for v in value]
    return value

def bag(value):
    return sorted(json.dumps(x, ensure_ascii=False, sort_keys=True) for x in clean(value))

authored_cache = {}
def authored(q):
    q = Path(q)
    if q not in authored_cache:
        authored_cache[q] = lines(q) if q.suffix == ".jsonl" else js(q)
    return authored_cache[q]

for q in (ROOT / "AGENTS.md", ROOT / "data/governance/schema.md", ROOT / "docs/editorial/codex-governance.md",
          ROOT / "scripts/novel_pipeline.py", D / "handoff.md", D / "producer-combination.md"):
    lock(q)
lock(D / "M3-output-locks.json", "90ABE9A58EFCA8580F4E95A074AF167E543887E9DE56C078F448911F892AAAE4")
manifest = js(D / "M3-output-locks.json")
for f in manifest["files"]:
    lock(path(f["path"]), f["sha256"], f.get("bytes"))
results["frozen_outputs"] = len(manifest["files"])
check(len(manifest["files"]) == 141, "manifest-count", len(manifest["files"]))
lock(D / "confirmed-package-index.json", "AA9A5D48795735BCDAF7B73B9BC0A59C062E31ACF4A35CDC5E2490618064DB74")
index = js(D / "confirmed-package-index.json")
qa = js(D / "finite-preparation-qa.json")
reg = rows(ROOT / "data/governance/task-receipts.tsv")
registry = {r["receipt_id"]: r for r in reg}
check(len(reg) == len(registry) == 3572, "registry-count", len(reg))
lock(ROOT / "data/governance/task-receipts.tsv", "BD9ACB1A0BCA31DE2E5709D9EA1ED989DD4F200F4BA93B7A05BF8382E07BB409")
snap = js(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
lock(p.M2_NOMENCLATURE_SNAPSHOT_PATH, "2698C00313C7FBA44CC646A846BA541380FDD22816B2DC13B24024F66DBE23CA")
tables = {n: rows(CD / "nomenclature" / (n + ".tsv")) for n in p.NOMENCLATURE_TABLE_SCHEMAS}
tb = {n: rows(CD / "termbase" / (n + ".tsv")) for n in p.TERMBASE_TABLE_SCHEMAS}
formal = {n: rows(ROOT / "data/nomenclature" / (n + ".tsv")) for n in tables}
sources = {r["source_id"]: r for r in rows(CD / "research/sources.tsv")}
owners = {r["item_id"]: r for r in tables["items"]}
formalowners = {r["item_id"]: r for r in formal["items"]}
batches = {b["batch_id"]: b["item_ids"] for b in p.m3_n2n4_batches(owners, tables["dossiers"])}
allids = set().union(*(set(v) for v in batches.values()))
check(len(batches) == 18 and len(allids) == 3355, "full-scope", [len(batches), len(allids)])

# Only pure subject functions are invoked. No acceptance proof is fabricated or reused.
subjects = {}
m2subjects = {}
for iid in sorted(allids):
    subjects[iid] = p.nomenclature_item_subject_sha256(iid, "M3", item_owners=owners, tables=tables,
        research_source_metadata=sources, termbase_tables=tb)
    m2subjects[iid] = p.nomenclature_item_subject_sha256(iid, "M2", item_owners=owners, tables=tables)
    old = p.nomenclature_item_subject_sha256(iid, "M2", item_owners=formalowners, tables=formal)
    check(old == m2subjects[iid], "M2-subject-drift", iid)

byitem = {name: defaultdict(list) for name in ("rendering-candidates", "english-precedents", "name-analysis")}
for name, group in byitem.items():
    for r in tables[name]:
        group[r["item_id"]].append(r)
rendering = {r["rendering_id"]: r for r in tables["rendering-candidates"]}
for iid in allids:
    approved = [r for r in byitem["rendering-candidates"][iid] if r["status"] == "approved"]
    check(len(approved) == 1 and bool(owners[iid]["canonical_owner_id"]), "approved-selection-owner-cardinality", iid)
newprows = rows(D / "actual-producer-receipts.tsv")
newp = {r["receipt_id"]: r for r in newprows}
check(len(newp) == len(newprows) == 15, "actual-P-count", len(newprows))
record_index = {}
package_results = []
for x in index["packages"]:
    lock(path(x["producer"]["path"]), x["producer"]["sha256"], x["producer"]["bytes"])
    doc = js(path(x["producer"]["path"]))
    check(x["producer"]["path"].endswith(".producer.confirmed.json"), "confirmed-only", x["package"])
    ids = batches[x["batch_id"]]
    recs = {r["item_id"]: r for r in doc["item_records"]}
    check(set(recs) == set(ids) and len(recs) == len(doc["item_records"]) == x["item_count"], "P-coverage", x["package"])
    record_index.update(recs)
    expected = p.canonical_payload_sha256([{"item_id": iid, "item_subject_sha256": subjects[iid]} for iid in sorted(ids)])
    check(doc["subject_sha256"] == x["subject_sha256"] == expected, "P-subject", x["package"])
    inp = js(D / "standard-prepared" / (x["batch_id"] + ".input-manifest.json"))
    expectedinp = {"schema_version": 1, "stage": "M3", "batch_id": x["batch_id"],
        "m2_snapshot_sha256": lock(p.M2_NOMENCLATURE_SNAPSHOT_PATH)["sha256"],
        "m2_chinese_projection_sha256": snap["chinese_projection_sha256"],
        "item_inputs": [{"item_id": iid, "m2_item_subject_sha256": m2subjects[iid]} for iid in sorted(ids)]}
    check(inp == expectedinp and p.canonical_payload_sha256(inp) == x["input_manifest_sha256"] == doc["input_manifest_sha256"], "P-input", x["package"])
    c = doc["current_producer_confirmation"]
    check(c.get("confirmed") is True and c.get("task_id") == index["producer_task_id"] == doc["producer_task_id"]
          and c.get("confirmed_at") == index["confirmed_at"], "P-confirmation", x["package"])
    lock(path(c["exact_unsigned_input_path"]), c["exact_unsigned_input_sha256"])
    binding = doc["final_binding_and_inheritance"]
    predecessor = binding["current_package_predecessor"]
    for oldrow in predecessor["actual_chain"]:
        check(registry.get(oldrow["receipt_id"]) == oldrow, "current-predecessor-registry", x["package"] + ":" + oldrow["receipt_id"])
    oldref = predecessor["producer"]
    lock(path(oldref["path"]), oldref["sha256"], oldref["bytes"])
    check(binding["current_M2_snapshot"]["sha256"] == expectedinp["m2_snapshot_sha256"]
          and binding["current_M2_snapshot"]["chinese_projection_sha256"] == snap["chinese_projection_sha256"], "current-M2-binding", x["package"])
    r = newp[x["producer_receipt_id"]]
    check(r["role"] == "producer" and r["stage"] == "M3" and r["status"] == "completed"
          and not r["review_of_receipt_id"] and r["scope_id"] == x["batch_id"]
          and r["task_id"] == doc["producer_task_id"] and r["output_path"] == x["formal_target_path"]
          and r["output_sha256"] == x["producer"]["sha256"] and r["input_sha256"] == x["input_manifest_sha256"],
          "actual-P-receipt", x["package"])
    check(all(rid not in registry and rid not in newp for rid in
              (x["counter_receipt_reserved"], x["adjudication_receipt_reserved"])), "no-preissued-CA", x["package"])
    for iid, rec in recs.items():
        check(rec["item_subject_sha256"] == subjects[iid] and rec["m2_item_subject_sha256"] == m2subjects[iid], "item-subject", iid)
        ex = rec["exact_current_projection"]
        check(ex["item"] == owners[iid], "item-mirror", iid)
        for field, table in (("rendering_candidates", "rendering-candidates"), ("name_analysis", "name-analysis"), ("english_precedents", "english-precedents")):
            check(bag(ex[field]) == bag(byitem[table][iid]), "table-mirror", iid + ":" + field)
        expected_sources = [sources[sid] for sid in sorted({r["source_id"] for r in byitem["english-precedents"][iid] if r["source_id"]})]
        linked = {r["source_id"]: r for r in ex["linked_sources"]}
        # Complete family sources can accompany a retained no-ENPR item. They
        # must be exact registered metadata, not invented substitute rows.
        check(all(linked.get(r["source_id"]) == r for r in expected_sources)
              and all(sources.get(sid) == row for sid, row in linked.items())
              and len(linked) == len(ex["linked_sources"]), "source-mirror", iid)
        promotion = p.m3_item_promotion_projection(iid, item_owners=owners, termbase_tables=tb)
        check(ex["promotion"] == promotion, "owner-mirror", iid)
        sel = ex["selection"]
        rid = rec["selected_rendering_id"]
        selected = rendering.get(rid, {})
        check(sel["rendering_id"] == rid == rec["n3_rendering_design"]["selected_rendering_id"]
              and selected.get("item_id") == iid and selected.get("english_form") == sel["english_main"]
              and sel["standard_owner_id"] == owners[iid]["canonical_owner_id"]
              == rec["n4_system_review"]["canonical_owner_id"], "selection-link", iid)
        check(set(rec["n3_rendering_design"]["candidate_ids"]) == {r["rendering_id"] for r in byitem["rendering-candidates"][iid]}, "candidate-id-link", iid)
    package_results.append({"package": x["package"], "items": len(ids), "subject_sha256": expected})
results["confirmed_packages"] = package_results
results["confirmed_items"] = len(record_index)

# Resolve only the old facts required by the standard unchanged-dependency
# function, through the already accepted M2 producer's exact manifest.
m2p = registry[snap["producer_receipt_id"]]
lock(path(m2p["output_path"]), m2p["output_sha256"])
m2doc = js(path(m2p["output_path"]))
lock(path(m2doc["input_manifest"]["path"]), m2doc["input_manifest"]["sha256"])
m2manifest = js(path(m2doc["input_manifest"]["path"]))
needed = {p.TASK_RECEIPTS_PATH, p.M2_NOMENCLATURE_SNAPSHOT_PATH, p.NOMENCLATURE_MANIFEST_PATH,
          p.NOMENCLATURE_DIR / "chinese-origins.tsv", p.RESEARCH_SOURCES_PATH}
originals = {}
for f in m2manifest["accepted_successor"]["predecessor_files"]:
    formalpath = path(f["formal_path"])
    lock(formalpath)  # Protection of all 24 current formal inputs, no copying.
    if formalpath in needed:
        lock(path(f["path"]), f["sha256"])
        originals[formalpath] = path(f["path"]).read_bytes()
oldregistry = {r["receipt_id"]: r for r in csv.DictReader(io.StringIO(originals[p.TASK_RECEIPTS_PATH].decode("utf-8-sig")), delimiter="\t")}
oldsnap = json.loads(originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH])
oldm2manifest = json.loads(originals[p.NOMENCLATURE_MANIFEST_PATH])
currentm2manifest = js(p.NOMENCLATURE_MANIFEST_PATH)
for m in (oldm2manifest, currentm2manifest):
    ref = m["screening_evidence"]
    lock(path(ref["path"]), ref["sha256"])
results["protected_formal_input_count"] = len(m2manifest["accepted_successor"]["predecessor_files"])

# Original inherited chains: actual registry topology, bytes, item subjects and table governance.
inherited = []
for group in qa["unchanged_actual_chains"]:
    chain = [registry[r["receipt_id"]] for r in group["chain"]]
    for wanted, actual in zip(group["chain"], chain):
        check(all(actual[k] == v for k, v in wanted.items()), "inherited-registry", actual["receipt_id"])
        lock(path(actual["output_path"]), actual["output_sha256"])
    pr, cr, ar = chain
    check(all(oldregistry.get(r["receipt_id"]) == r for r in chain), "inherited-old-current-row", group["package"])
    check(len({r["task_id"] for r in chain}) == 3 and pr["review_of_receipt_id"] == ""
          and cr["review_of_receipt_id"] == pr["receipt_id"] and ar["review_of_receipt_id"] == cr["receipt_id"]
          and cr["input_sha256"] == pr["output_sha256"] and ar["input_sha256"] == cr["output_sha256"]
          and [r["status"] for r in chain] == ["completed", "completed", "accepted"], "inherited-topology", group["package"])
    doc = js(path(pr["output_path"]))
    ids = batches[pr["scope_id"]]
    recs = {r["item_id"]: r for r in doc["item_records"]}
    expected = p.canonical_payload_sha256([{"item_id": iid, "item_subject_sha256": subjects[iid]} for iid in sorted(ids)])
    check(set(recs) == set(ids) and doc["subject_sha256"] == expected, "inherited-subject", group["package"])
    for iid, rec in recs.items():
        check(rec["item_subject_sha256"] == subjects[iid] and rec["m2_item_subject_sha256"] == m2subjects[iid], "inherited-item-subject", iid)
    ref = doc["input_manifest"]
    manifestpath = path(ref.get("formal_target_path") or ref["path"])
    lock(manifestpath, ref["sha256"])
    oldinp = js(manifestpath)
    expectedinp = {"schema_version": 1, "stage": "M3", "batch_id": pr["scope_id"],
        "m2_snapshot_sha256": hashlib.sha256(originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH]).hexdigest().upper(),
        "m2_chinese_projection_sha256": oldsnap["chinese_projection_sha256"],
        "item_inputs": [{"item_id": iid, "m2_item_subject_sha256": m2subjects[iid]} for iid in sorted(ids)]}
    check(oldinp == expectedinp and p.canonical_payload_sha256(oldinp) == pr["input_sha256"]
          == doc["input_manifest_sha256"] == ref["canonical_payload_sha256"], "inherited-manifest", group["package"])
    try:
        p._m3_verify_unchanged_m2_dependencies(originals, set(ids), tables, sources)
    except p.PipelineError as exc:
        check(False, "inherited-shared-dependencies", str(exc))
    inherited.append({"package": group["package"], "items": len(ids), "P": pr["receipt_id"], "C": cr["receipt_id"], "A": ar["receipt_id"]})
results["inherited"] = inherited

# Explicit archive rows only; preserve original immutable identities, never materialize a tree.
destinations = {}
archive_results = []
for name, expectedcount in (("literary-evidence", 299), ("current-asset", 28), ("confirmed-standard", 34)):
    mapping = js(D / (name + "-archive-mapping.json"))
    check(len(mapping["files"]) == expectedcount, "archive-count", name)
    stats = {"map": name, "rows": len(mapping["files"]), "missing_targets": 0, "same_hash_reuse": 0, "conflicts": []}
    for f in mapping["files"]:
        lock(path(f["candidate_local_path"]), f["sha256"], f["bytes"])
        dst = path(f["formal_target_path"])
        check(f["formal_target_path"].startswith(("data/", "docs/")), "archive-target-domain", f["formal_target_path"])
        old = destinations.setdefault(f["formal_target_path"], f["sha256"])
        check(old == f["sha256"], "archive-duplicate-conflict", f["formal_target_path"])
        if dst.exists():
            if lock(dst)["sha256"] == f["sha256"]:
                stats["same_hash_reuse"] += 1
            else:
                stats["conflicts"].append(f["formal_target_path"])
                check(False, "archive-existing-conflict", f["formal_target_path"])
        else:
            stats["missing_targets"] += 1
    archive_results.append(stats)
check(len(destinations) == 360, "archive-unique", len(destinations))
results["archives"] = archive_results
results["archive_unique_targets"] = len(destinations)

# Exact new records and original-author association are retained, not promoted in status.
sourcemap = js(D / "new-source-application.json")["source_id_map"]
for name, table, key, count in (("rendering", "rendering-candidates", "rendering_id", 35), ("english-precedent", "english-precedents", "precedent_id", 39)):
    records = lines(D / ("new-" + name + "-records.jsonl"))
    current = {r[key]: r for r in tables[table]}
    old = {r[key]: r for r in formal[table]}
    check(len(records) == count and len(current.keys() - old.keys()) == count, "new-record-count", name)
    for entry in records:
        row = entry["table_record"]
        check(current.get(row[key]) == row and row[key] not in old, "new-table-record", row[key])
        original = entry.get("original_authored_record", entry.get("original_author_record"))
        if name == "rendering":
            check(isinstance(original, dict) and original.get("item_id") == row["item_id"]
                  and original.get("english_form") == row["english_form"], "original-author-row", row[key])
            srcpath = original["source_path"]
            author = original["producer_task_id"]
        else:
            srcpath = entry["source_path"]
            author = entry["actual_literary_producer"]
        source = authored(path(srcpath))
        check(author in ("/root/m3_final_combination_astra", "/root/m3_final_four_repairs_c_20261018"), "original-author-identity", row[key])
        if name == "rendering":
            if isinstance(source, list):
                source_item = next(r for r in source if r["item_id"] == row["item_id"])
                source_candidate = source_item["after"]["candidate"] if "after" in source_item else source_item
            elif "items" in source:
                source_item = next(r for r in source["items"] if r["item_id"] == row["item_id"])
                source_candidate = source_item["proposed_rendering"]
                check(source["producer_task_id"] == author, "original-author-source", row[key])
            else:
                source_candidate = next(r for r in source["new_rendering_records"] if r["item_id"] == row["item_id"])
                check(source["producer_task_id"] == author, "original-author-source", row[key])
            check(all(original.get(k) == v for k, v in source_candidate.items()), "original-REND-payload", row[key])
        if name == "english-precedent":
            if isinstance(source, list):
                item = next(r for r in source if r["item_id"] == row["item_id"])
                source_n2 = item["n2"]
                check(original == source_n2 or isinstance(source_n2, list) and original in source_n2, "original-N2-payload", row[key])
                check(row["source_id"] == sourcemap[original["source_reference"]]
                      and row["locator"] == original["locator"] and entry["local_key"].startswith(row["item_id"] + "::"), "original-N2-source-binding", row[key])
            else:
                check(source["producer_task_id"] == author, "original-author-source", row[key])
                candidates = source.get("new_english_precedents", [])
                if "items" in source:
                    candidates = [r["proposed_english_precedent"] for r in source["items"]]
                check(original in candidates and original["item_id"] == row["item_id"]
                      and original["english_form"] == row["english_form"], "original-N2-payload", row[key])
                check(row["source_id"] in {sourcemap[k] for k in original["source_local_keys"]}, "original-N2-source-binding", row[key])
    results["new_" + name] = count
newsource = lines(D / "new-source-records.jsonl")
oldsrc = rows(ROOT / "data/research/sources.tsv")
check(len(newsource) == 21 and len(sources) - len(oldsrc) == 21, "new-source-count", len(newsource))
for r in oldsrc:
    check(sources.get(r["source_id"]) == r, "old-source-preserved", r["source_id"])
for entry in newsource:
    check(sources.get(entry["source_id"]) == entry["normalized_record"], "source-normalized-row", entry["source_id"])
    src = authored(path(entry["source_path"]))
    candidates = src if isinstance(src, list) else src["sources"]
    check(entry["original_author_record"] in candidates, "source-original-record", entry["source_id"])
results["new_sources"] = len(newsource)

wrappers = lines(D / "current-item-records.jsonl")
check(len(wrappers) == 83 and sum(x["literary_scope_item"] for x in wrappers) == 81, "current-record-count", len(wrappers))
mirror_diffs = []
assetmap = js(D / "current-asset-archive-mapping.json")["files"]
relocations = {r["predecessor_asset_path"]: r["formal_target_path"] for r in assetmap}
literarymap = js(D / "literary-evidence-archive-mapping.json")["files"]
literaryreloc = {r["candidate_local_path"]: r for r in literarymap}
assetreloc = {r["candidate_local_path"]: r for r in assetmap}
for wrapper in wrappers:
    iid = wrapper["item_id"]
    current = record_index[iid]
    before = wrapper["current_record"]
    # Compare only this finite current-use object under the declared 28 exact
    # path relocations; no historical tree or technical leaf copying.
    relocated = json.dumps(before.get("actual_uses"), ensure_ascii=False, sort_keys=True)
    for oldpath, newpath in relocations.items():
        relocated = relocated.replace(json.dumps(oldpath), json.dumps(newpath))
    canonical_current = dict(current.get("actual_uses", {}))
    for field, declaredmap in (("current_cultural_policy", literaryreloc), ("astral_current_use_asset", assetreloc)):
        policy = canonical_current.get(field)
        if isinstance(policy, dict) and "candidate_local_path" in policy:
            f = declaredmap.get(policy["candidate_local_path"], {})
            check(policy.get("path") == f.get("formal_target_path") and policy.get("sha256") == f.get("sha256"), "current-policy-archive-binding", iid + ":" + field)
            canonical_current[field] = {k: v for k, v in policy.items() if k != "candidate_local_path"}
            canonical_current[field]["path"] = policy["candidate_local_path"]
    check(json.loads(relocated) == canonical_current, "current-use-relocation", iid)
    diffs = [k for k in ("selected_rendering_id", "n2_correspondence", "n3_rendering_design", "n4_system_review") if before.get(k) != current.get(k)]
    if diffs:
        mirror_diffs.append({"item_id": iid, "fields": diffs})
results["current_wrapper_comparison_differences"] = mirror_diffs

# All DOS fields for unchanged three packages remain byte-value identical.
old_dos = {r["dossier_id"]: r for r in formal["dossiers"]}
inheritids = {iid for g in inherited for iid in batches["M3-N2N4-20261011-" + g["package"]]}
for r in tables["dossiers"]:
    if r["item_id"] in inheritids:
        check(old_dos.get(r["dossier_id"]) == r, "inherited-DOS-unchanged", r["dossier_id"])
results["install_ready_exists"] = (D / "install-ready/data").exists()
results["successor_registry_exists"] = (D / "install-ready/data/successor-registry.tsv").exists()
results["unsigned_CA_rows_in_P_supplement"] = sum(r["role"] != "producer" for r in newprows)
results["missing_new_REND_review_receipts"] = sum(not r["table_record"]["review_receipt_id"] for r in lines(D / "new-rendering-records.jsonl"))
results["guards_or_transactions_executed"] = 0
results["candidate_root_layout"] = {"root": rel(CD), "all_15_required_inputs_present": all((CD / suffix).is_file() for suffix in
    ["nomenclature/manifest.json", "nomenclature/n0-inventory-coverage.tsv", "research/sources.tsv"]
    + ["nomenclature/" + n + ".tsv" for n in tables] + ["termbase/" + n + ".tsv" for n in tb])}
lock(CD / "nomenclature/manifest.json")
check((CD / "nomenclature/n0-inventory-coverage.tsv").read_bytes() == p.N0_INVENTORY_COVERAGE_PATH.read_bytes(), "legacy-N0-byte-preservation", "coverage")
lock(p.N0_INVENTORY_COVERAGE_PATH)
for control in (p.M3_NAMING_SNAPSHOT_PATH, p.PILOT_APPROVAL_PATH, p.STYLE_FREEZE_PATH):
    doc = js(control)
    check(doc["status"] == "stale", "expected-post-M2-control", rel(control))
    ids = [doc[k] for k in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
    check(len({registry[rid]["status"] for rid in ids}) == 1
          and all(registry[rid]["status"] in ("stale", "superseded") for rid in ids), "already-closed-control-chain", rel(control))

# Recheck actually used bytes; parallel M5/status/continuation is deliberately not an M3 dependency.
initial = list(inputs.values())
drift = []
for f in initial:
    now = lock(path(f["path"]))
    if now != f:
        drift.append({"before": f, "after": now})
results["used_input_drift"] = drift
check(not drift, "used-input-drift", drift)
results["errors"] = errors
results["error_count"] = len(errors)
results["audit_completed_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
results["limits"] = ["Technical byte/subject/linkage audit, not literary adjudication or stage acceptance.",
    "No m3-assemble, M2 guard/transaction, full repository validation, Git, formal writes or recursive history expansion.",
    "Only explicit archive rows were read; no copying or new signing of inherited files.",
    "No future actual C/A generated; current state is a producer candidate, not install-ready."]
for name, value in (("results.json", results), ("input-locks.json", {"files": sorted(inputs.values(), key=lambda x: x["path"])})):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"error_count": len(errors), "errors": errors[:12], "counts": {k: v for k, v in results.items() if k in ("frozen_outputs", "confirmed_items", "archive_unique_targets", "archives", "inherited", "current_wrapper_comparison_differences")}}, ensure_ascii=False, indent=2))
