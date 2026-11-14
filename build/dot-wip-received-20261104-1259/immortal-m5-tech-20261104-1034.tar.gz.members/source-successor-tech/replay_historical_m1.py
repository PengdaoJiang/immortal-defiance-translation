"""Read-only real historical M1 source validation through explicit Git bytes.

No current or historical receipt status is changed; no paths are restored.
The four source packages and one inherited example use their actual receipts.
"""
from pathlib import Path
import csv
import hashlib
import io
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "candidate"))
from scripts import novel_pipeline as p
from scripts import editorial_delta as editorial

root = Path(sys.argv[1]).resolve(strict=True)
commit = "d87ca7881adb59d9269a7d08a58112b113168153"
# Bind only the execution root, not a validator or result. No file is written.
p.ROOT = p.Path(root)
p.CONFIG_PATH = p.ROOT / "project.json"
p.TASK_RECEIPTS_PATH = p.ROOT / "data/governance/task-receipts.tsv"

project = json.loads((root / "data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/PROJECT-input-manifest.json").read_bytes())
refs = tuple(project["accepted_successor"]["source_inputs"])
witness_path = "data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/inputs/tp-source-migration-20261023/materialization-results.json"
witness_raw = (root / witness_path).read_bytes()
assert p.sha256_bytes(witness_raw) == refs[0]["sha256"]
witness = json.loads(witness_raw)
bindings = []
def bind(ref, storage):
    bindings.append({"path": ref["path"], "sha256": ref["sha256"], "storage_path": storage})
bind(refs[0], witness_path)
bind(refs[1], "data/editorial/history/m5-local-successors-20261022/eight-source-allocation/m3-final-combination-astra-20261013/patches.append.json")
bind(refs[2], "data/source/history/critical-D9A4BA1E983D/zh-critical.txt")
bind(witness["baseline"], "仙逆.txt")
bind(witness["source_generated_outputs"]["critical"], "data/source/history/zh-critical-B180D6461297.txt")
prior_slots = {
    "data/editorial/patches.json": "candidate-patches-EDEE72D5AE94.json",
    "data/editorial/issues.tsv": "issues-DE4ADCE2C32E.tsv",
    "data/editorial/issue-scopes.tsv": "issue-scopes-1F5F92A5F054.tsv",
    "data/editorial/typo-candidates.tsv": "typo-candidates-F141003D6ED2.tsv",
}
for logical, filename in prior_slots.items():
    bind(witness["before_ledgers"][logical], "data/editorial/history/m1-m2-source-installation/locked-inputs/" + filename)
    bind(witness["candidate_ledgers"][logical], logical)
domain = "data/editorial/m5/local-20261023/eight-source-materialization/original-evidence/m3-install-compatibility-independent-sol-20261018/"
for package in witness["m1_packages"]:
    bid = package["batch_id"]
    bind(package["canonical_input"], domain + "m1/manifests/" + bid + ".json")
    bind(package["blank_governance_rows"], domain + "m1/rows/" + bid + ".tsv")
    producer = json.loads((root / f"data/alignment/batches/{bid}.m5-eight-source-20261023.production.json").read_bytes())
    old_input = producer["inheritance"]["actual_prior_input"]
    bind(old_input, old_input["path"])

view = editorial.GitPinnedEditorialView(root, bindings, commit_oid=commit)
view.verify()
print("verified historical references:", len(bindings), flush=True)
rows = list(csv.DictReader((root / "data/governance/task-receipts.tsv").open(), delimiter="\t"))
byid = {row["receipt_id"]: row for row in rows}
selected = set()
for row in rows:
    if row["stage"] == "M1" and row["role"] == "adjudicator" and row["status"] == "accepted":
        selected.add(row["receipt_id"])
        review = byid[row["review_of_receipt_id"]]
        selected.add(review["receipt_id"])
        selected.add(review["review_of_receipt_id"])
receipts = p._pipeline_governance.validate_selected_task_receipts(selected, workspace_root=p.ROOT)
if not receipts["valid"]:
    raise RuntimeError(receipts["errors"])
print("validated real current M1 receipts:", len(selected), flush=True)
config = p.load_config()
_, _, lines, _ = p.read_and_validate_baseline(config)
records, _ = p.apply_patches(lines, config)
corpus = p.segment_corpus(records, lines, config)
proof = p._m1_source_successor_reconstructor(corpus, receipts, refs, evidence_view=view)
print("actual strict eight-patch precheck passed", flush=True)

bid = "M1-V13-07"
aid = next(row["receipt_id"] for row in rows if row["stage"] == "M1" and row["scope_id"] == bid
           and row["role"] == "adjudicator" and row["status"] == "accepted")
cid = byid[aid]["review_of_receipt_id"]
pid = byid[cid]["review_of_receipt_id"]
producer = json.loads((root / byid[pid]["output_path"]).read_bytes())
batch = next(row for row in p.chinese_alignment_batches(corpus) if row["batch_id"] == bid)
current = p.chinese_alignment_batch_input_manifest(corpus, batch)
inherited = p._m1_use_source_reconstructor(proof, current, producer, (pid, cid, aid))
assert inherited == byid[pid]["input_sha256"] == producer["input_manifest_sha256"]
result = dict(kind="READ-ONLY historical source/M1 check; not the new issue successor",
              historical_commit=commit, selected_reference_count=len(bindings),
              validated_current_receipts=len(selected), strict_eight_patch_precheck="passed",
              inherited_batch=bid, original_receipt_ids=[pid, cid, aid],
              current_manifest_sha256=p.canonical_payload_sha256(current), inherited_manifest_sha256=inherited,
              source_critical_sha256=p.sha256_bytes(("\r\n".join(row.text for row in records) + "\r\n").encode()),
              formal_writes=0, new_receipts=0)
print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)
