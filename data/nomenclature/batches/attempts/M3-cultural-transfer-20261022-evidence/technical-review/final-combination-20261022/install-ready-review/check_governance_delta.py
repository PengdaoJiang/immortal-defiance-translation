"""One bounded governance-difference audit; no transaction or literary QA."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import csv
import hashlib
import json
import sys

OUT = Path(__file__).resolve().parent
ROOT = next(q for q in OUT.parents if (q / "AGENTS.md").is_file())
sys.path.insert(0, str(ROOT / "scripts"))
import novel_pipeline as p
D = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/final-combination-20261022"
I = D / "install-ready"
BASE = D / "candidate-root/data"
READY = I / "data"
PREVIOUS = OUT.parent
inputs = {}
errors = []
result = {}

def rel(q):
    return Path(q).resolve().relative_to(ROOT).as_posix()

def at(s):
    q = (ROOT / s).resolve()
    q.relative_to(ROOT)
    return q

def check(ok, kind, value):
    if not ok:
        errors.append({"check": kind, "detail": value})

def lock(q, expected=None, size=None):
    q = Path(q)
    h = hashlib.sha256()
    with q.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    got = {"path": rel(q), "sha256": h.hexdigest().upper(), "bytes": q.stat().st_size}
    inputs[got["path"]] = got
    check(expected is None or got["sha256"] == expected, "exact-hash", rel(q))
    check(size is None or got["bytes"] == size, "exact-size", rel(q))
    return got

def js(q):
    lock(q)
    return json.loads(Path(q).read_text(encoding="utf-8-sig"))

def rows(q):
    lock(q)
    with Path(q).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

lock(I / "handoff.md", "9C93991696DB7AC592666929FA99EED8525AA386C13AF276FE49951FAF1447D0")
lock(I / "output-locks.json", "EAA84250A512B4C716B0272367BD0580743D1A9315604E8B0AE73379B28245B8")
for f in js(I / "output-locks.json")["files"]:
    lock(at(f["path"]), f["sha256"], f.get("bytes"))
lock(PREVIOUS / "review.md", "A6654EA50ED3E2DBF7DA612C9F0AEAA06737E32FF746FC438593C896E7F12783")
lock(PREVIOUS / "output-locks.json", "A3B1FF83C9B19B71A8D5A37F11ABDD4CB54A5D98640624E530B04BB1946956E3")
lock(ROOT / "scripts/novel_pipeline.py", "A1B9CDA33925A2D355154077A97B12AC9397BE6619C80F8179F3BBCBA459BCA4")
lock(D / "M3-output-locks.json", "90ABE9A58EFCA8580F4E95A074AF167E543887E9DE56C078F448911F892AAAE4")
frozen_files = {f["path"]: f for f in js(D / "M3-output-locks.json")["files"]}
lock(D / "confirmed-package-index.json", "AA9A5D48795735BCDAF7B73B9BC0A59C062E31ACF4A35CDC5E2490618064DB74")
frozen_packages = {b["batch_id"]: b for b in js(D / "confirmed-package-index.json")["packages"]}
bindings = js(I / "accepted-package-bindings.json")["packages"]
new = {x["batch_id"]: x for x in bindings if x["mode"] == "accepted exact cultural successor"}
inherited = {x["batch_id"]: x for x in bindings if x["batch_id"] not in new}
check(len(new) == 15 and len(inherited) == 3 and sum(x["item_count"] for x in new.values()) == 3042,
      "exact-package-scope", [len(new), len(inherited)])
transition = js(I / "registry-transition.json")
supplied = []
for f in transition["appended_source_files"]:
    lock(at(f["path"]), f["sha256"], f["bytes"])
    supplied.extend(rows(at(f["path"])))
supplied_by_id = {r["receipt_id"]: r for r in supplied}
check(len(supplied) == len(supplied_by_id) == 45, "actual-supplement-count", len(supplied))

# Only the delta tables are parsed. The other thirteen are byte comparisons.
suffixes = ["nomenclature/manifest.json", "nomenclature/n0-inventory-coverage.tsv", "research/sources.tsv"]
suffixes += ["nomenclature/" + n + ".tsv" for n in p.NOMENCLATURE_TABLE_SCHEMAS]
suffixes += ["termbase/" + n + ".tsv" for n in p.TERMBASE_TABLE_SCHEMAS]
identical = []
for suffix in suffixes:
    before = lock(BASE / suffix)
    after = lock(READY / suffix)
    frozen = frozen_files[rel(BASE / suffix)]
    check(before == frozen, "inherited-exact-frozen-base", suffix)
    if suffix not in {"nomenclature/dossiers.tsv", "nomenclature/rendering-candidates.tsv"}:
        check(before["sha256"] == after["sha256"] and before["bytes"] == after["bytes"], "unchanged-required-file", suffix)
        identical.append(suffix)
check(len(suffixes) == 15 and len(identical) == 13, "file-count", len(suffixes))
result["byte_identical_files"] = identical

old_dos = rows(BASE / "nomenclature/dossiers.tsv")
new_dos = rows(READY / "nomenclature/dossiers.tsv")
check([r["dossier_id"] for r in old_dos] == [r["dossier_id"] for r in new_dos], "DOS-row-order", "all rows")
dos_count = 0
dos_fields = Counter()
affected_ids = set()
for before, after in zip(old_dos, new_dos):
    fields = {k for k in before if before[k] != after[k]}
    active_new = before["stage"] == "M3" and before["status"] != "superseded" and before["research_batch_id"] in new
    if active_new:
        affected_ids.add(before["item_id"])
        chain = new[before["research_batch_id"]]["chain"]
        expected = {"dossier_path": chain[0]["output_path"], "producer_receipt_id": chain[0]["receipt_id"],
                    "review_receipt_id": chain[1]["receipt_id"], "adjudication_receipt_id": chain[2]["receipt_id"]}
        check(fields == set(expected) and all(after[k] == v for k, v in expected.items()), "DOS-exact-governance", before["dossier_id"])
        dos_count += bool(fields)
        dos_fields.update(fields)
    else:
        check(not fields, "DOS-other-row-preservation", before["dossier_id"])
check(dos_count == len(affected_ids) == 3042, "DOS-count", [dos_count, len(affected_ids)])
result["DOS_changed_rows"] = dos_count
result["DOS_changed_fields"] = dict(dos_fields)
membership = {r["item_id"]: r["research_batch_id"] for r in new_dos if r["stage"] == "M3" and r["status"] != "superseded"}
old_rend = rows(BASE / "nomenclature/rendering-candidates.tsv")
new_rend = rows(READY / "nomenclature/rendering-candidates.tsv")
check([r["rendering_id"] for r in old_rend] == [r["rendering_id"] for r in new_rend], "REND-row-order", "all rows")
rend_count = 0
for before, after in zip(old_rend, new_rend):
    fields = {k for k in before if before[k] != after[k]}
    if before["status"] == "approved" and before["item_id"] in affected_ids:
        chain = new[membership[before["item_id"]]]["chain"]
        check(fields == {"review_receipt_id"} and after["review_receipt_id"] == chain[1]["receipt_id"], "REND-current-C", before["rendering_id"])
        rend_count += bool(fields)
    else:
        check(not fields, "REND-other-row-preservation", before["rendering_id"])
check(rend_count == 3042, "REND-count", rend_count)
result["REND_changed_rows"] = rend_count
check("review_receipt_id" in p.SUBJECT_EXCLUDED_KEYS, "existing-subject-exclusion", "review_receipt_id")

official = rows(p.TASK_RECEIPTS_PATH)
lock(p.TASK_RECEIPTS_PATH, "BD9ACB1A0BCA31DE2E5709D9EA1ED989DD4F200F4BA93B7A05BF8382E07BB409")
candidate = rows(READY / "successor-registry.tsv")
lock(READY / "successor-registry.tsv", "4948485E27E42577CBA9386A602B1B85A4EFCC1AE73DCEB9386456A45F1006E0")
old_by_id = {r["receipt_id"]: r for r in official}
new_by_id = {r["receipt_id"]: r for r in candidate}
check(len(official) == 3572 and len(candidate) == len(new_by_id) == 3617, "registry-count", [len(official), len(candidate)])
prefix, incoming = candidate[:len(official)], candidate[len(official):]
check([r["receipt_id"] for r in prefix] == [r["receipt_id"] for r in official], "registry-prefix-order", "all rows")
check(len(incoming) == 45 and {r["receipt_id"]: r for r in incoming} == supplied_by_id, "exact-real-appended-rows", "45 actual supplement rows")
check([r["created_at"] for r in incoming] == sorted(r["created_at"] for r in incoming), "incoming-creation-order", "45 rows")
expected_closed = set()
for scope, b in new.items():
    a = [r for r in official if r["stage"] == "M3" and r["scope_id"] == scope and r["role"] == "adjudicator" and r["status"] == "accepted"]
    check(len(a) == 1, "one-current-predecessor", scope)
    c = old_by_id[a[0]["review_of_receipt_id"]]
    pr = old_by_id[c["review_of_receipt_id"]]
    ids = {pr["receipt_id"], c["receipt_id"], a[0]["receipt_id"]}
    check(ids == set(b["predecessor_chain_ids"]), "actual-predecessor-IDs", scope)
    expected_closed.update(ids)
changed = set()
for before, after in zip(official, prefix):
    fields = {k for k in before if before[k] != after[k]}
    rid = before["receipt_id"]
    if fields:
        changed.add(rid)
        check(fields == {"status", "notes"} and rid in expected_closed and after["status"] == "superseded"
              and after["notes"].startswith(before["notes"]) and bool(after["notes"].strip()), "old-chain-lifecycle-only", rid)
check(changed == expected_closed and len(changed) == 45, "exact-45-closure", len(changed))
for b in bindings:
    chain = b["chain"]
    check(len(chain) == 3 and [r["role"] for r in chain] == ["producer", "counter-reviewer", "adjudicator"]
          and len({r["task_id"] for r in chain}) == 3
          and [r["status"] for r in chain] == ["completed", "completed", "accepted"], "distinct-actual-chain", b["batch_id"])
    pr, c, a = chain
    check(not pr["review_of_receipt_id"] and c["review_of_receipt_id"] == pr["receipt_id"] and a["review_of_receipt_id"] == c["receipt_id"]
          and c["input_sha256"] == pr["output_sha256"] and a["input_sha256"] == c["output_sha256"], "chain-edges", b["batch_id"])
    check(all(new_by_id.get(r["receipt_id"]) == r for r in chain), "binding-registry-row", b["batch_id"])
    if b["batch_id"] in inherited:
        check(all(old_by_id.get(r["receipt_id"]) == r for r in chain), "inherited-chain-unchanged", b["batch_id"])
        continue
    frozen = frozen_packages[b["batch_id"]]
    check(pr["output_sha256"] == frozen["producer"]["sha256"] and pr["output_path"] == frozen["formal_target_path"]
          and pr["receipt_id"] == frozen["producer_receipt_id"] and b["subject_sha256"] == frozen["subject_sha256"]
          and b["input_manifest_sha256"] == frozen["input_manifest_sha256"], "same-previously-confirmed-P", b["batch_id"])
    check([r["task_id"] for r in chain] == ["/root/m3_final_combination_astra", "/root/m4_bilingual_counter_astra", "/root/m3_final_places_wanglin_a_20261018"], "exact-actual-actors", b["batch_id"])
    docs = []
    for r in chain:
        check(r["output_path"].startswith(("data/", "docs/")), "formal-artifact-reference", r["output_path"])
        lock(at(r["output_path"]), r["output_sha256"])
        doc = js(at(r["output_path"]))
        check(doc["batch_id"] == b["batch_id"] and doc["subject_sha256"] == b["subject_sha256"], "exact-signed-subject", r["receipt_id"])
        check(doc.get("task_id", doc.get("producer_task_id")) == r["task_id"], "artifact-actual-actor", r["receipt_id"])
        check(doc["context_policy"] == r["context_policy"], "actual-context-policy", r["receipt_id"])
        docs.append(doc)
    check(docs[0]["input_manifest_sha256"] == b["input_manifest_sha256"] == pr["input_sha256"], "retained-input-binding", b["batch_id"])
    check(docs[1]["producer_receipt_id"] == pr["receipt_id"] and docs[1]["producer_output_sha256"] == pr["output_sha256"]
          and docs[2]["producer_receipt_id"] == pr["receipt_id"] and docs[2]["review_receipt_id"] == c["receipt_id"]
          and docs[2]["review_output_sha256"] == c["output_sha256"] and docs[2]["disposition"] == "accepted", "actual-current-C-A-binding", b["batch_id"])
    check(docs[1]["status"] == "completed" and docs[2]["status"] == "accepted"
          and docs[1]["producer_input_manifest_sha256"] == docs[2]["producer_input_manifest_sha256"] == b["input_manifest_sha256"], "C-A-state-and-input", b["batch_id"])

# Reuse the existing pure lifecycle check, not a substitute for transaction QA.
controls = [js(q) for q in (p.M3_NAMING_SNAPSHOT_PATH, p.PILOT_APPROVAL_PATH, p.STYLE_FREEZE_PATH)]
try:
    _, standard_incoming, scopes = p._prepare_m3_successor_registry(READY / "successor-registry.tsv",
        registry_path=p.TASK_RECEIPTS_PATH, snapshot=controls[0], pilot=controls[1], style=controls[2], after_m2_successor=True)
    check(len(standard_incoming) == 45 and scopes == set(new), "standard-pure-lifecycle-result", "exact scopes")
    result["standard_pure_lifecycle_passed"] = True
except p.PipelineError as exc:
    check(False, "standard-pure-lifecycle", str(exc))
    result["standard_pure_lifecycle_passed"] = False

alock = ROOT / "build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/final-combination-20261022/output-locks.json"
areport = alock.parent / "adjudication.md"
lock(alock, "2223BF51B2D1EEC4975280D82347948113ED86A8B4C22BA842C1C9F9497A5F19")
lock(areport, "108DDE98FE9806C3ACA13DE6F66EF2086D5D10AA914D284FBD38CBDEC007B0F5")
result.update({"new_actual_chains": len(new), "inherited_chains": len(inherited), "actual_new_output_references_checked": 45,
    "registry_before": len(official), "registry_after": len(candidate), "old_rows_closed": len(changed),
    "actual_appended_rows": len(incoming), "guards_assemble_full_QA_or_Git_run": 0, "formal_writes": 0})
drift = []
for f in list(inputs.values()):
    if lock(at(f["path"])) != f:
        drift.append(f["path"])
check(not drift, "direct-input-drift", drift)
result.update({"direct_input_drift": drift, "errors": errors, "error_count": len(errors),
               "completed_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
(OUT / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(OUT / "input-locks.json").write_text(json.dumps({"files": sorted(inputs.values(), key=lambda f: f["path"])}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
