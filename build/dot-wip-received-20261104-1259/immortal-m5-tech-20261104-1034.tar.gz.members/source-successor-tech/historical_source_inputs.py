"""Exact old source originals, for task-local read-only reproduction only."""
import json
from pathlib import Path

def load_exact_source_history(root, editorial):
    root=Path(root).resolve(strict=True)
    commit="d87ca7881adb59d9269a7d08a58112b113168153"
    project = json.loads((root / "data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/PROJECT-input-manifest.json").read_bytes())
    refs = tuple(project["accepted_successor"]["source_inputs"])
    witness_path = "data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/inputs/tp-source-migration-20261023/materialization-results.json"
    witness_raw = (root / witness_path).read_bytes()
    assert __import__("hashlib").sha256(witness_raw).hexdigest().upper() == refs[0]["sha256"]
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
    return view, refs
