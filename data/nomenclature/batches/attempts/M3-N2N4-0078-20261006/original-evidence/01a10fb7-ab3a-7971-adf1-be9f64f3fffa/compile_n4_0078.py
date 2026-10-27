import collections
import csv
import json
from pathlib import Path

JOB = Path(r".\build\cli-construction\m3-first-production-20261006-a\job-04")
IDS = ["NOM-002171", "NOM-002307", "NOM-002367", "NOM-002606", "NOM-002686", "NOM-002966", "NOM-001646", "NOM-001836", "NOM-001840", "NOM-001893", "NOM-000101", "NOM-000356", "NOM-000508", "NOM-000561", "NOM-000706", "NOM-000970", "NOM-000981", "NOM-001343"]
NAMES = {
    "NOM-002171": "欧阳天", "NOM-002307": "欧阳群", "NOM-002367": "南宫寒", "NOM-002606": "上官云",
    "NOM-002686": "司马如风", "NOM-002966": "慕容卓", "NOM-001646": "东临泰", "NOM-001836": "上官墨",
    "NOM-001840": "端木极", "NOM-001893": "司马云", "NOM-000101": "司徒南", "NOM-000356": "司马云南",
    "NOM-000508": "慕容云", "NOM-000561": "欧阳华", "NOM-000706": "申公虎", "NOM-000970": "司马墨",
    "NOM-000981": "欧阳隆", "NOM-001343": "欧阳慧",
}

def read_jsonl(path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]

pages = {}
full_hits_by_item = collections.Counter()
full_pids_by_item = collections.defaultdict(set)
prefix_false = collections.Counter()
canonical_rows = read_jsonl(JOB / "surface-candidates.jsonl")
for row in canonical_rows:
    pid = row["paragraph_id"]
    page = pages.setdefault(pid, {"paragraph_id": pid, "source_unit_id": row["source_unit_id"], "zh_critical": row["zh_critical"], "scan_bases": set(), "uses": [], "screened_candidates": []})
    page["scan_bases"].add("exact-canonical-substring")
    for hit in row["hits"]:
        item = hit["item_id"]
        surface = hit["surface"]
        start = hit["start"]
        end = hit["end"]
        if item == "NOM-001893" and row["zh_critical"][start:start + 4] == "司马云南":
            prefix_false[item] += 1
            page["screened_candidates"].append({"surface": surface, "start": start, "end": end, "candidate_item_id": item, "disposition": "prefix-only substring of NOM-000356 司马云南; not a use of NOM-001893 司马云"})
            continue
        full_hits_by_item[item] += 1
        full_pids_by_item[item].add(pid)
        page["uses"].append({"surface": surface, "start": start, "end": end, "item_id": item, "use_type": "canonical-full-name", "basis": "exact full form in zh_critical; surrounding paragraph read"})

short_rows = read_jsonl(JOB / "shortform-candidates.jsonl")
short_hits_by_item = collections.Counter()
outside_short = collections.Counter()
for row in short_rows:
    pid, term, pos = row["paragraph_id"], row["term"], row["offset"]
    page = pages.setdefault(pid, {"paragraph_id": pid, "source_unit_id": row["source_unit_id"], "zh_critical": row["zh_critical"], "scan_bases": set(), "uses": [], "screened_candidates": []})
    page["scan_bases"].add("targeted-current-short-form-or-title")
    end = pos + len(term)
    item = None
    use_type = ""
    basis = ""
    if term == "司徒":
        item, use_type, basis = "NOM-000101", "surname-only-reference", "target-specific short reference; all 126 occurrences read in context"
    elif term == "南宫":
        if pid == "SU-000848-P0022":
            item, use_type, basis = "NOM-002367", "surname-only-vocative-before-full-name", "speaker self-addresses as 南宫 before later self-introduction at SU-000849-P0034"
        else:
            basis = "南宫家/clan or family-list reference, not an individual name use"
    elif term == "欧阳道友":
        if pid == "SU-000381-P0036":
            item, use_type, basis = "NOM-002171", "surname-plus-fellow-daoist-address", "the addressee is 欧阳天, already self-introduced at SU-000381-P0034"
        elif pid in ("SU-001157-P0051", "SU-001157-P0061"):
            item, use_type, basis = "NOM-000981", "surname-plus-fellow-daoist-address", "local exchange identifies the addressee as 欧阳隆"
        else:
            basis = "earlier 欧阳老者 in a distinct sect-line scene; excluded from all 18 current items"
    elif term == "上官老弟":
        item, use_type, basis = "NOM-002606", "surname-plus-younger-brother-address", "辛海 addresses 上官云 immediately after the full-name introduction"
    elif term == "司马道友":
        item, use_type = "NOM-000356", "surname-plus-fellow-daoist-address"
        basis = "same Haoran Sect congratulatory visit as the explicit 司马云南 introduction at SU-000209-P0081; SU-000210-P0017 remains paragraph-locally implicit"
    elif term == "司马老儿":
        item, use_type, basis = "NOM-000356", "surname-plus-derisive-address", "宋青 addresses the Haoran Sect leader in the same visit where 司马云南 is identified"
    elif term == "司马掌门":
        item, use_type, basis = "NOM-000356", "office-plus-surname-address", "arrival announcement; the next local introduction identifies the leader as 司马云南"
    elif term == "司马":
        if pid == "SU-001146-P0057":
            item, use_type, basis = "NOM-000970", "surname-plus-senior-brother-address", "same immediate scene as the explicit 司马墨 jade-slip mention at SU-001146-P0054"
        elif pid == "SU-001255-P0031":
            item, use_type, basis = "NOM-000970", "surname-plus-senior-brother-reference", "Li Qianmei explicitly recalls the same search for 司马师兄's relic and jade slip"
        else:
            if row["zh_critical"][pos:pos + 4] in ("司马令牌",):
                basis = "surname element in a token name; not a personal-name use"
            elif pid in ("SU-000367-P0050", "SU-000367-P0052", "SU-000367-P0054", "SU-000367-P0057", "SU-000368-P0010", "SU-000368-P0012", "SU-000368-P0024", "SU-000368-P0025", "SU-000368-P0055"):
                basis = "unnamed炼魂宗 elder/person referred to only as 司马; current name-analysis for NOM-001893 explicitly excludes this later referent from 司马云"
            elif pid.startswith("SU-000409-") or pid.startswith("SU-000411-") or pid.startswith("SU-000412-"):
                basis = "尸阴宗司马长老 scene; outside this 18-item set and not assigned by surname string"
            elif pid == "SU-001263-P0012":
                basis = "historical surname-only example; source does not supply enough local identification to assign it to NOM-000970"
            elif pid == "SU-001412-P0063":
                basis = "direct address to the on-scene 司墨子; treated as an identity interface only, not merged with NOM-000970"
            elif "司马炎" in row["zh_critical"]:
                basis = "substring of the separate full personal name 司马炎; outside current batch"
            else:
                basis = "surname-only or surname-family interface outside current 18 items; no owner assigned by string alone"
    elif term == "慕容兄":
        item, use_type, basis = "NOM-002966", "surname-plus-elder-brother-address", "all uses belong to the 墨门慕容卓 scene at SU-000618–000620"
    elif term == "慕容道友":
        if pid in ("SU-000430-P0041", "SU-000430-P0043"):
            item, use_type, basis = "NOM-000508", "surname-plus-fellow-daoist-address", "body follows the chapter-heading anchor and self-introduction of 慕容云"
        elif pid == "SU-000619-P0022":
            item, use_type, basis = "NOM-002966", "surname-plus-fellow-daoist-address", "explicitly addresses 慕容卓 in the local scene"
        else:
            basis = "SU-001916-P0059 addresses the white-haired elder; no given name here and no assignment to either in-scope Murong item"
    elif term == "八极魔君":
        item, use_type, basis = "NOM-001840", "registered-title-surface", "FORM-000201; title remains separate from 端木极"
    elif term == "黑衣魔君":
        item, use_type, basis = "NOM-001836", "item-noted-title-surface", "current item notes identify the title; no separate forms.tsv row"
    if item:
        short_hits_by_item[item] += 1
        page["uses"].append({"surface": term, "start": pos, "end": end, "item_id": item, "use_type": use_type, "basis": basis})
    else:
        outside_short[term] += 1
        page["screened_candidates"].append({"surface": term, "start": pos, "end": end, "candidate_item_id": None, "disposition": basis})

# Preserve the explicit in-scene boundary between 司马墨 and 司墨子 without
# treating every later use of 司墨子 as a name use by an in-scope item.
for pid in ("SU-001410-P0028", "SU-001410-P0030"):
    page = pages[pid]
    text = page["zh_critical"]
    start = 0
    while True:
        pos = text.find("司墨子", start)
        if pos < 0:
            break
        page["screened_candidates"].append({"surface": "司墨子", "start": pos, "end": pos + 3, "candidate_item_id": None, "disposition": "explicit contrast with 司马墨 in this exchange; preserve the narrative identity boundary, do not import as alias or merge conclusion"})
        start = pos + 1

for page in pages.values():
    page["scan_bases"] = sorted(page["scan_bases"])
    page["uses"].sort(key=lambda x: (x["start"], x["end"], x["item_id"]))
    page["screened_candidates"].sort(key=lambda x: (x["start"], x["end"], x["candidate_item_id"] or ""))

with (JOB / "use-mapping.jsonl").open("w", encoding="utf-8", newline="\n") as f:
    for pid in sorted(pages):
        f.write(json.dumps(pages[pid], ensure_ascii=False, separators=(",", ":")) + "\n")

with (JOB / "use-reading-log.tsv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["source_kind", "source_id", "source_unit_id", "canonical_candidate_hits", "short_form_candidate_hits", "confirmed_uses", "screened_candidates", "read_status", "mapping_reference"])
    for pid in sorted(pages):
        page = pages[pid]
        c = sum(1 for h in next((x["hits"] for x in canonical_rows if x["paragraph_id"] == pid), []) )
        s = sum(1 for x in short_rows if x["paragraph_id"] == pid)
        w.writerow(["paragraph", pid, page["source_unit_id"], c, s, len(page["uses"]), len(page["screened_candidates"]), "full zh_critical paragraph read and classified", "use-mapping.jsonl#" + pid])

source_units_path = Path(r".\build\manifests\source-units.jsonl")
wanted = {"SU-000343", "SU-000404", "SU-000409", "SU-000430", "SU-000660", "SU-000872", "SU-001182", "SU-002061"}
titles = []
with source_units_path.open(encoding="utf-8") as f:
    for line in f:
        obj = json.loads(line)
        if obj["source_unit_id"] in wanted:
            title = obj["title_zh"]
            matched = [item for item, name in NAMES.items() if name in title]
            titles.append({"source_kind": "chapter-heading", "source_unit_id": obj["source_unit_id"], "declared_chapter": obj["declared_start"], "title_zh": title, "heading_critical": obj["heading_critical"], "item_ids": matched, "critical_sha256": obj["critical_sha256"], "source_anchor_sha256": obj["source_anchor_sha256"]})
titles.sort(key=lambda x: x["source_unit_id"])
with (JOB / "title-mapping.jsonl").open("w", encoding="utf-8", newline="\n") as f:
    for row in titles:
        f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")

with (JOB / "use-reading-log.tsv").open("a", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    for row in titles:
        w.writerow(["chapter-heading", row["source_unit_id"] + "#heading", row["source_unit_id"], 0, 0, len(row["item_ids"]), 0, "metadata title read and matched", "title-mapping.jsonl#" + row["source_unit_id"]])

explicit_simozi_mentions = sum(1 for page in pages.values() for candidate in page["screened_candidates"] if candidate["surface"] == "司墨子")
summary = {
    "package_id": "M3-N2N4-0078",
    "task_id": "01a10fb7-ab3a-7971-adf1-be9f64f3fffa",
    "scope_item_ids": IDS,
    "confirmed_full_form_hits": dict(full_hits_by_item),
    "confirmed_full_form_paragraph_counts": {item: len(full_pids_by_item[item]) for item in IDS},
    "false_prefix_candidate_hits": dict(prefix_false),
    "short_form_or_title_hits_by_item": dict(short_hits_by_item),
    "unassigned_or_nonpersonal_short_candidates": dict(outside_short),
    "direct_candidate_paragraphs_read": len(canonical_rows),
    "paragraphs_in_combined_mapping": len(pages),
    "short_form_candidate_occurrences_read": len(short_rows),
    "chapter_headings_read": len(titles),
    "confirmed_exact_full_name_hits_total": sum(full_hits_by_item.values()),
    "confirmed_short_form_or_title_hits_total": sum(short_hits_by_item.values()),
    "explicit_司墨子_interface_mentions_in司马墨_context": explicit_simozi_mentions,
}
(JOB / "coverage-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
