#!/usr/bin/env python3
"""Record the actual read boundary for the local N4 draft; writes only this job."""
import csv, hashlib, json
from collections import Counter, defaultdict
from pathlib import Path

JOB=Path(__file__).resolve().parent
ROOT=Path(r".")

def read_jsonl(path):
    return [json.loads(s) for s in path.read_text(encoding="utf-8").splitlines() if s.strip()]
def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in rows),encoding="utf-8",newline="\n")

first=(JOB/"stdout.jsonl").read_text(encoding="utf-8").splitlines()[0]
event=json.loads(first)
assert event.get("type")=="thread.started" and event.get("thread_id"), "Missing real task identity in thread.started"
task_id=event["thread_id"]

anchors=read_jsonl(JOB/"anchor-reading.jsonl")
scope=read_jsonl(JOB/"scope-items.jsonl")
hits=read_jsonl(JOB/"n4-usage-map.jsonl")
longtail=read_jsonl(JOB/"long-tail-reading.jsonl")
deriv=read_jsonl(JOB/"derivation-candidates.jsonl")
body_counts=Counter()
read_context_paragraphs=set()
for row in hits:
    if row["location"]=="paragraph":
        for item_id in row["candidate_item_ids"]: body_counts[item_id]+=1
for x in longtail:
    read_context_paragraphs.add(x["paragraph_id"])
low_ids={i for i,n in body_counts.items() if n<=20}
assert len(low_ids)==42
low_spans=Counter()
for x in longtail:
    for h in x["hits_in_this_paragraph"]:
        for i in h["candidate_item_ids"]:
            if i in low_ids: low_spans[i]+=1
assert sum(low_spans.values())==289

units={}
with (ROOT/"build/manifests/source-units.jsonl").open(encoding="utf-8") as f:
    for line in f:
        if line.strip():
            x=json.loads(line); units[x["source_unit_id"]]=x
paras={}
with (ROOT/"build/manifests/paragraphs.jsonl").open(encoding="utf-8") as f:
    for line in f:
        if line.strip():
            x=json.loads(line); paras[x["paragraph_id"]]=x

read_anchors=set()
for x in anchors:
    a=x["context_anchor"]
    read_anchors.add(a)
    if "#heading" in a and x["anchored_context"].get("first_paragraph_id"):
        read_anchors.add(x["anchored_context"]["first_paragraph_id"])

anchor_decisions=[]
for x in anchors:
    a=x["context_anchor"]
    direct=[h for h in hits if h["source_anchor"]==a and x["item_id"] in h["candidate_item_ids"]]
    context_hash=None
    if "#heading" in a:
        uid=a.split("#",1)[0]
        context_hash=units.get(uid,{}).get("critical_sha256")
        pid=x["anchored_context"].get("first_paragraph_id")
        if pid and pid in paras:
            x["anchored_context"]["first_paragraph_critical_sha256"]=paras[pid].get("critical_sha256")
    elif a in paras:
        context_hash=paras[a].get("critical_sha256")
    x["reader_status"]="read: focal anchor context only; does not certify full range"
    x["reader_task_id"]=task_id
    x["read_on"]="2026-10-06"
    x["direct_maximal_registered_surface_on_anchor"]=bool(direct)
    x["direct_candidate_surfaces"]=[h["surface"] for h in direct]
    anchor_decisions.append({
        "item_id":x["item_id"],"zh_form":x["zh_form"],"context_anchor":a,
        "anchor_type":"heading" if "#heading" in a else "paragraph",
        "anchor_hash_sha256":context_hash,
        "first_paragraph_id":x["anchored_context"].get("first_paragraph_id"),
        "first_paragraph_sha256":x["anchored_context"].get("first_paragraph_critical_sha256"),
        "direct_maximal_registered_surface_on_anchor":bool(direct),
        "direct_candidate_surfaces":";".join(h["surface"] for h in direct),
        "read_on":"2026-10-06","reader_task_id":task_id,
        "reading_scope":"whole focal paragraph; heading anchors also include heading and first paragraph only",
    })
write_jsonl(JOB/"anchor-reading.jsonl",anchors)

false_空灭道={"SU-001348-P0015","SU-001448-P0055","SU-001448-P0057"}
for h in hits:
    owners=h["candidate_item_ids"]
    if "NOM-001469" in owners and h["surface"]=="空灭道" and h["source_anchor"] in false_空灭道:
        h["reader_status"]="read and excluded: substring inside the distinct longer name 叛空灭道(一族); not NOM-001469"
        h["editorial_disposition"]="excluded-unrelated-longer-compound"
    elif set(owners)&low_ids:
        h["reader_status"]="read: all current registered-surface hits in this low-volume item's exact indexed range"
    elif h["source_anchor"] in read_anchors:
        h["reader_status"]="read: focal anchor context only; full item range pending"
    else:
        h["reader_status"]="unread candidate; literal scan only"
write_jsonl(JOB/"n4-usage-map.jsonl",hits)

variant_reviewed={"unregistered_second_step_full","unregistered_nine_turn_karmic_tribulation","first_loss_two_tribulations_variant","unregistered_fire_illusory_domain"}
reviewed_variant_rows=[x for x in deriv if x["candidate_type"] in variant_reviewed]
for x in deriv:
    if x["candidate_type"] in variant_reviewed:
        x["review_status"]="read: full local context; likely same named use, pass form decision to package P/N3; no table edit"
    elif x["candidate_type"]=="step_ordinal" and any(
        y["source_anchor"]==x["source_anchor"] and y["span_start"]<=x["span_start"] and y["span_end"]>=x["span_end"]
        for y in reviewed_variant_rows
    ):
        x["review_status"]="read as part of explicit 修道第二步 variant; general ordinal candidate not otherwise adjudicated"
    else:
        x["review_status"]="unread candidate; do not automatically assign to a realm"
    if x["candidate_type"]=="step_ordinal":
        enclosing=[h["surface"] for h in hits if h["location"]=="paragraph" and h["source_anchor"]==x["source_anchor"] and h["span_start"]<=x["span_start"] and h["span_end"]>=x["span_end"]]
        x["registered_container_surfaces"]=enclosing
        if enclosing:
            x["surface_relation_note"]="ordinal token occurs inside registered longer surface; not an additional standalone surface"
        else:
            x["surface_relation_note"]="bare ordinal token; ambiguous procedural/realm use until read"
write_jsonl(JOB/"derivation-candidates.jsonl",deriv)

with (JOB/"anchor-review-log.tsv").open("w",encoding="utf-8",newline="") as f:
    cols=list(anchor_decisions[0])
    w=csv.DictWriter(f,fieldnames=cols,delimiter="\t",lineterminator="\n");w.writeheader();w.writerows(anchor_decisions)

surfaces=defaultdict(set)
forms=list(csv.DictReader((ROOT/"data/nomenclature/forms.tsv").open(encoding="utf-8-sig",newline=""),delimiter="\t"))
for x in scope: surfaces[x["item_id"]].add(x["zh_form"])
for x in forms:
    if x["item_id"] in surfaces: surfaces[x["item_id"]].add(x["zh_form"])
read_exact=Counter()
meta_exact=Counter()
paras_per=defaultdict(set)
for h in hits:
    for i in h["candidate_item_ids"]:
        if h["location"]=="paragraph":
            paras_per[i].add(h["source_anchor"])
            if i in low_ids or h["source_anchor"] in read_anchors: read_exact[i]+=1
        else:
            if i in low_ids or h["source_anchor"] in read_anchors: meta_exact[i]+=1

with (JOB/"reading-status.tsv").open("w",encoding="utf-8",newline="") as f:
    cols=["item_id","zh_form","context_anchor","canonical_and_registered_surface_count","body_literal_candidate_count","body_candidate_paragraph_count","metadata_literal_candidate_count","body_candidate_hits_read","metadata_candidate_hits_read","reading_scope_status","selected_m2_claim_ids"]
    w=csv.DictWriter(f,fieldnames=cols,delimiter="\t",lineterminator="\n");w.writeheader()
    for x in scope:
        i=x["item_id"]
        meta_total=sum(1 for h in hits if i in h["candidate_item_ids"] and h["location"]!="paragraph")
        w.writerow({
            "item_id":i,"zh_form":x["zh_form"],"context_anchor":x["context_anchor"],
            "canonical_and_registered_surface_count":len(surfaces[i]),
            "body_literal_candidate_count":body_counts[i],"body_candidate_paragraph_count":len(paras_per[i]),
            "metadata_literal_candidate_count":meta_total,
            "body_candidate_hits_read":read_exact[i],"metadata_candidate_hits_read":meta_exact[i],
            "reading_scope_status":"all current registered literal candidates read; productive unregistered derivations still open" if i in low_ids else "focal anchor only; remaining exact candidates and derivations unread",
            "selected_m2_claim_ids":";".join(x["required_claim_ids"]),
        })

full_range_headings=sum(1 for h in hits if h["location"]!="paragraph" and set(h["candidate_item_ids"])&low_ids)
print(json.dumps({"task_id_from_thread.started":task_id,"anchor_items_read":len(anchors),"full_current_registered_range_item_count":len(low_ids),"full_range_body_candidate_hits_read":sum(low_spans.values()),"full_range_body_paragraphs_read":len(read_context_paragraphs),"full_range_heading_candidates_read":full_range_headings,"m2_claims_attached":sum(len(x['required_claim_ids']) for x in scope),"derivation_candidate_rows":len(deriv)},ensure_ascii=False,indent=2))
