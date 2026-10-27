"""Reproducible mechanical association/projection; no literary decisions or receipts."""
from __future__ import annotations
import argparse
import copy
import csv
import hashlib
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HOME = Path(__file__).resolve().parent
TASK = "/root/m3_final_combination_astra"
OLD = ROOT / "build/native-construction/m3-final-single-combination-20261013"
V2 = OLD / "candidate-v2-culture-species/composed-output-final"
FS = ROOT / "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination"
CULTURE = ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013"

def sha_bytes(raw): return hashlib.sha256(raw).hexdigest().upper()
def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1048576), b""): h.update(b)
    return h.hexdigest().upper()
def js(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def jl(p): return [json.loads(x) for x in p.read_text(encoding="utf-8-sig").splitlines() if x.strip()]
def tsv(p):
    with p.open(encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f, delimiter="\t"))
def save(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
def savejl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
def rel(p): return p.relative_to(ROOT).as_posix()
def verify(lock, digest):
    assert sha(lock) == digest, str(lock)
    d = js(lock)
    seen = []
    for r in d.get("files", []) + d.get("components", []) + d.get("addendum_sources", []):
        p = next((p for p in (ROOT/r["path"], lock.parent/r["path"], lock.parent/Path(r["path"]).name) if p.is_file()), None)
        assert p is not None and sha(p) == r["sha256"].upper(), r
        if "bytes" in r: assert p.stat().st_size == r["bytes"], r
        seen.append({"path": rel(p), "sha256": sha(p), "bytes": p.stat().st_size})
    return {"path": rel(lock), "sha256": digest, "files": seen}
def key(r): return (r["route"], r["source_path"], r["source_sha256"], int(r.get("record_number", r.get("source_record_number"))))
def pointer(obj, ptr):
    parts = [p.replace("~1", "/").replace("~0", "~") for p in ptr.split("/")[1:]]
    for p in parts[:-1]: obj = obj[int(p)] if isinstance(obj, list) else obj[p]
    last = int(parts[-1]) if isinstance(obj, list) else parts[-1]
    return obj, last

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--output", default="use-association-v1"); args=ap.parse_args()
    out = HOME/args.output
    if out.exists(): raise SystemExit("Output exists; use a new version, never overwrite frozen output")
    locks = [verify(V2/"output-locks.json", "E56B1D733DE9950AB2EE10BA929390CF499A7577C26AB60CCE30737CF9AD1125"), verify(CULTURE/"supplement-bundle-lock.json", "42C514F24727BC03A9D9E617C2E00982A1970B047369157ED3F98FDDA40FDEFE")]
    # The exact supplemental file is itself a component of the bundle lock.
    delta_file = CULTURE/"current-use-head-projection-deltas.jsonl"
    supp = verify(CULTURE/"output-locks.json", sha(CULTURE/"output-locks.json"))
    assert any(r["path"] == rel(delta_file) for r in supp["files"])
    locks.append(supp)
    raw_file = V2/"candidate-root/materialization/actual-use-payloads.jsonl"
    raw_lines = raw_file.read_bytes().splitlines()
    rows = [json.loads(line) for line in raw_lines]
    assert len(rows) == 43723
    membership = tsv(V2/"candidate-root/materialization/m3-package-membership-after-reservations.tsv")
    package_by_item = {r["item_id"]:r["package"] for r in membership}
    packages = set(package_by_item.values()); assert len(packages) == 18 and len(package_by_item)==3355
    raw_by_key = defaultdict(list)
    for n,r in enumerate(rows, 1): raw_by_key[key(r)].append(n)
    duplicates = {str(k):v for k,v in raw_by_key.items() if len(v)>1}
    route_file = V2/"candidate-root/materialization/actual-use-routing-index.jsonl"
    routes = jl(route_file); assert len(routes)==6459
    routes_by_key = {}
    for r in routes:
        k=key(r)
        assert k in raw_by_key and k not in routes_by_key, r
        routes_by_key[k]=r
    wrappers = jl(V2/"candidate-root/materialization/unrouted-actual-use-records.jsonl")
    for r in wrappers:
        n = int(r["source_line_1_based"])
        assert rows[n-1] == r["source_record"]
        assert routes_by_key[key(rows[n-1])]["source_record_key"]==r["source_record_key"]
    current = copy.deepcopy(rows)
    delta_log=[]
    deltas=jl(delta_file); assert len(deltas)==106
    for d in deltas:
        n=d["line_1_based"]; raw=rows[n-1]
        assert sha_bytes(raw_lines[n-1])==d["record_sha256"], (n,"raw line digest")
        assert raw["route"]==d["route"] and raw["record_number"]==d["record_number"]
        o,k=pointer(current[n-1], d["json_pointer"])
        assert o[k]==d["before"], (n,d["json_pointer"],o[k],d["before"])
        o[k]=d["after"]
        delta_log.append({"delta_source_path":rel(delta_file),"delta_source_sha256":sha(delta_file),"delta_source_record_number":len(delta_log)+1,**d})
    index=[]; package_index=defaultdict(list); item_counts=Counter(); direct_count=0; routed_count=0
    for n,r in enumerate(rows,1):
        k=key(r); route=routes_by_key.get(k)
        direct_ids=set(r.get("associated_item_ids", []))|({r["item_id"]} if r.get("item_id") else set())
        assert direct_ids <= set(package_by_item), (n,direct_ids-set(package_by_item))
        linked=set(route.get("linked_item_ids",[]))|set(route.get("cross_package_item_ids",[])) if route else set()
        assert linked <= set(package_by_item), (n,linked-set(package_by_item))
        assert bool(direct_ids) != bool(route), (n,"record must have direct association or exact existing route")
        direct_count += bool(direct_ids); routed_count += bool(route)
        ids=sorted(direct_ids|linked)
        package_names={package_by_item[i] for i in ids}
        if route:
            assert route["package"] in packages|{"shared"}
            package_names.add(route["package"])
        assert package_names
        stable=sha_bytes(json.dumps(k,ensure_ascii=False,separators=(",", ":")).encode("utf-8"))
        record={"aggregate_line_1_based":n,"source_key_sha256":stable,"source_tuple":list(k),"raw_record_sha256":sha_bytes(raw_lines[n-1]),"raw_record_path":"raw/actual-use-payloads.jsonl","current_record_path":"current/actual-use-payloads.jsonl","direct_item_ids":sorted(direct_ids),"routing_item_ids":sorted(linked),"linked_item_ids":ids,"packages":sorted(package_names),"original_routing":route,"association_rule":"existing structural IDs plus exact locked routing only; no English-string matching"}
        index.append(record)
        for i in ids:item_counts[i]+=1
        for p in package_names:package_index[p].append(record)
    assert direct_count==37264 and routed_count==6459
    out.mkdir(parents=True)
    for src in (raw_file,route_file,V2/"candidate-root/materialization/unrouted-actual-use-records.jsonl"):
        dst=out/"raw"/src.name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);assert sha(dst)==sha(src)
    savejl(out/"current/actual-use-payloads.jsonl",current)
    savejl(out/"applied-current-projection-deltas.jsonl",delta_log)
    savejl(out/"source-association-index.jsonl",index)
    for p,recs in package_index.items():savejl(out/"packages"/p/"actual-use-index.jsonl",recs)
    save(out/"input-locks.json",{"mechanical_task_id":TASK,"locks":locks,"script_sha256":sha(Path(__file__))})
    report={"status":"mechanical association and culture current projection only; further same-P locked projection deltas not yet consumed","aggregate_source_record_count":len(rows),"direct_structural_association_records":direct_count,"existing_exact_routing_records":routed_count,"routed_without_item_ids":sum(not r["linked_item_ids"] for r in index if r["original_routing"]),"unique_source_tuples":len(raw_by_key),"duplicate_source_tuples":duplicates,"applied_current_projection_deltas":len(deltas),"modified_aggregate_records":len({d["line_1_based"] for d in deltas}),"raw_byte_identity":True,"package_record_counts":{p:len(x) for p,x in sorted(package_index.items())},"items_with_structural_uses":len(item_counts),"use_counts_are_aggregate_records_not_unique_textual_occurrences":True,"shared_records_are_retained_without_invented_item_links":True,"no_acceptance_or_receipts":True}
    save(out/"qa.json",report)
    save(out/"output-locks.json",{"mechanical_task_id":TASK,"files":[{"path":rel(p),"sha256":sha(p),"bytes":p.stat().st_size} for p in sorted(out.rglob("*")) if p.is_file()]})
    print(json.dumps({"path":rel(out),"output_lock_sha256":sha(out/"output-locks.json"),"qa":report},ensure_ascii=False))

if __name__=="__main__":main()
