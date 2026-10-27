import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]

FAMILIES = {
    "N2-F1-neidan-components": {
        "ids": "000029 000052 000053 000054 000055 000056 000059 000067 000072 000095 000096 000097 000110 000129 000131 000132 000148 000150 000152 000167 000177 000181 000183 000185 000193 000292 000374 000435 000438 002783 002786 002795",
        "description": "Early first-step cultivation vocabulary: qi/Breath, laying a foundation, Golden-Elixir/inner-elixir imagery, embryo, and Spirit. The sources attest neighboring Neidan or philosophical vocabulary, never this novel's ladder as a historical system.",
    },
    "N2-F2-wending-historical-idiom": {
        "ids": "000355 000419",
        "description": "Wending as a first-step summit and its local sublevel, compared with English accounts of the historical Chu ruler asking about the tripods. Historical wording and political implication do not themselves name a cultivation rank.",
    },
    "N2-F3-second-step-and-yinyang": {
        "ids": "000502 000503 000504 000505 000506 000507 000599 000609 001962 002698 002699 002930 002931 002974",
        "description": "The second-step transition, Yin/Yang intentions and local stage names, plus the three Nirvana-like tiers. Classical Yin/Yang and the Buddhist technical word nirvāṇa supply bounded component/context comparisons, not the novel's gates or ranks.",
    },
    "N2-F4-tianren-five-declines": {
        "ids": "000900 000901 000911 000913 000935 001090 001165",
        "description": "The five-decline series and one local historical metaphor for its recast stages. The Buddhist glossary directly attests the headword Five Signs of Decay; the novel's ordeal order and old five-finger designation remain local.",
    },
    "N2-F5-ancient-deity-damage-and-tribulations": {
        "ids": "000952 001283 001982 003276 003320",
        "description": "The Ancient Deity damage/tribulation sequence. It is distinct from the Tianren Five Declines and from Buddhist kalpa as a world-age; the M2 limits on flesh/bone gates and on soul division remain controlling.",
    },
    "N2-F6-late-ordeals-and-trials": {
        "ids": "001244 001245 001247 001375 001377 001389 001684 001981",
        "description": "Later local tests, tribulations, and the Tianzun trial ladder. Buddhist kalpa evidence is a negative control for time-period senses, not an English equivalent for these attacks, tests, or stage names.",
    },
    "N2-F7-third-step-void-and-heaven-path": {
        "ids": "001009 001016 001051 001054 001055 001056 001120 001468 001469 001472 001473",
        "description": "Third-step void/Nirvana wording, Empty Gate, and the Heaven-Treading path. Only the character-level roots and one identical specialist compound have external lexical parallels; the four-rung order and its capabilities are book-specific.",
    },
    "N2-F8-fire-and-zhuque-awakening": {
        "ids": "001078 003043",
        "description": "Real/void fire and Zhuque's fourth awakening. Vermilion Bird is a documented English name for 朱雀 in the Four Directional Animals tradition; the novel's awakening and fire-nature change are its own system.",
    },
    "N2-F9-other-local-systems": {
        "ids": "000151 000153 001977 002039 002110 002410 002810 002821 002865 002917 003275 003288 003302",
        "description": "Other isolated, regional, or deliberately false/boundary realm labels. The inspected specialist sources do not yield a coherent external whole-term correspondence; preserve the local distinctions and let N3 decide ordinary English morphology from context.",
    },
}

PREGADIO = "SRC-M3-PREGADIO-DICT"
SEP_RELDAO = "SRC-M3-SEP-RELDAO"
SEP_META = "SRC-M3-SEP-METAPHYSICS"
IEP_YINYANG = "SRC-M3-IEP-YINYANG"
FGS = "SRC-M3-FGS-FIVE-DECAYS"
DILA_NIRVANA = "N2E-DILA-NIRVANA"
DILA_KALPA = "N2E-DILA-KALPA"
ZUO_LEGGE = "N2E-ZUO-LEGGE"
ZUO_DURRANT = "N2E-ZUO-DURRANT-WILLIAMS"
ZHUQUE = "N2E-ZHUQUE-VANGOETHEM"

def suffix(item_id):
    return item_id.removeprefix("NOM-")

family_for = {}
for family_id, family in FAMILIES.items():
    for num in family["ids"].split():
        item_id = "NOM-" + num
        if item_id in family_for:
            raise ValueError(f"duplicate family membership: {item_id}")
        family_for[item_id] = family_id

items = list(csv.DictReader((JOB / "selected-realm-items.tsv").open(encoding="utf-8-sig", newline=""), delimiter="\t"))
links = {row["item_id"]: row for row in (json.loads(line) for line in (JOB / "m2-selected-item-links.jsonl").open(encoding="utf-8"))}
contexts = {row["anchor"]: row for row in (json.loads(line) for line in (JOB / "selected-realm-contexts-unique.jsonl").open(encoding="utf-8"))}
form_contexts = [json.loads(line) for line in (JOB / "selected-realm-form-contexts.jsonl").open(encoding="utf-8")]
forms_by_item = defaultdict(list)
for row in form_contexts:
    text = row.get("zh_critical", row.get("title_critical", ""))
    forms_by_item[row["item_id"]].append({
        "form_id": row["form_id"],
        "zh_form": row["zh_form"],
        "relation_type": row["relation_type"],
        "context_anchor": row["anchor"],
        "context_text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    })

def evidence(item_id, family_id):
    n = suffix(item_id)
    if family_id == "N2-F1-neidan-components":
        if n in {"000052", "000053", "000110", "002783", "002786", "002795"}:
            return ("component-only", [PREGADIO, SEP_RELDAO, SEP_META],
                    "Qi is rendered in specialist sources as qi/vital energy and, in particular Neidan terminology, Breath; the local item is a defined cultivation stage/process or one of its numbered levels.",
                    "The sources support a lexical/conceptual component only, not a professional English stage name, fixed hierarchy, magical-energy ontology, or exact level count.")
        if n in {"000054", "000067", "000131", "000132", "000148"}:
            return ("process-analogy-only", [PREGADIO, SEP_RELDAO],
                    "Foundation language belongs to general cultivation/Neidan process descriptions. The inspected sample has no exact match for Foundation Establishment; the novel's named transition and its early/middle/late subdivisions are local.",
                    "Do not present a general foundation metaphor as a directly attested whole-term rank. The sample is partial, so its no-match is scoped to that sample.")
        if n in {"000055", "000056", "000129", "000181", "000183", "000185"}:
            return ("related-component-only", [PREGADIO, SEP_RELDAO],
                    "Pregadio directly attests Golden Elixir for jindan 金丹 and discusses the Neidan/Golden-Elixir tradition. The listed novel items are the book's jie-dan stage, subdivisions, or a deliberately false-dan boundary.",
                    "Golden Elixir is not a direct whole-term correspondence for 结丹 as a rank; Elixir Formation and Golden-Elixir Formation were not found in the inspected sample. False Dan must not imply an attained Golden Elixir.")
        if n in {"000029", "000072", "000095", "000096", "000150", "000152", "000167", "000374", "000435", "000438"}:
            return ("embryo-imagery-only", [PREGADIO, SEP_RELDAO],
                    "Specialist Neidan sources use embryo imagery, including the English embryo vocabulary and the conception/gestation/delivery model. This is a neighboring image for Yuan Ying/Yingbian terms, not their whole book-specific sense.",
                    "No independent fictional Yuan Ying rank, body-core, mutant embryo, or stage sequence is directly attested by these sources. The inspected sample has no exact match for Nascent Soul.")
        if n in {"000059", "000097", "000177", "000193", "000292"}:
            return ("component-only", [PREGADIO, SEP_RELDAO],
                    "Spirit/shen is one member of the Neidan triad Essence, Breath, and Spirit and appears in transformation vocabulary. The local item is the named Huashen realm or its subdivision.",
                    "Spirit is a component term, not a direct English counterpart for 化神 as this novel's realm; do not infer deification or import a Neidan rank ladder.")
    if family_id == "N2-F2-wending-historical-idiom":
        return ("historical-descriptive-analogy", [ZUO_LEGGE, ZUO_DURRANT],
                "Professional English accounts of the Zuo Zhuan episode describe the Chu ruler as asking about the tripods' size and weight. The novel instead names its first-step summit and the corresponding early/middle/late stage.",
                "The historical action and its political implication do not provide an attested English name for this cultivation realm. No canonical rendering is selected here.")
    if family_id == "N2-F3-second-step-and-yinyang":
        if n in {"000599", "000609"}:
            return ("negative-control-only", [IEP_YINYANG, SEP_META],
                    "Scholarly English accounts describe varied Yin/Yang uses, commonly involving correlated or interacting processes. M2 explicitly separates these fictional stage labels from medical deficiency/substance readings.",
                    "These sources do not attest the paired realm names or a medical diagnosis; preserve the local ordering and avoid clinical or fixed-material readings.")
        if n in {"001962", "002930", "002931"}:
            return ("conceptual-component-only", [IEP_YINYANG, SEP_META],
                    "Yin and Yang have a professional English vocabulary and are described across traditions through interaction, waxing/waning, and correlated processes. In-book evidence supplies these two intentional gates and their order.",
                    "The source does not support an external two-stage cultivation path, gendered hierarchy, or a void/substance gate; those are excluded by the selected M2 limits.")
        if n in {"000502", "000503", "000504", "000505", "000506", "000507"}:
            return ("character-root-only", [DILA_NIRVANA],
                    "Buddhist glossaries map the complete term 涅槃 to nirvāṇa. The local names share the 涅 graph but form the novel's three second-step tiers and their hierarchy.",
                    "The glossary does not attest 碎涅/净涅/窥涅 as Buddhist stages, a liberation sequence, or an English term for this cultivation system.")
        return ("local-system-only", [],
                "The English word Step is only a transparent structural option; the first/second/third-step categories, transition conditions, and order are established by the Chinese book and selected M2 limits.",
                "No external source in this bounded batch defines this novel's numbered Dao-cultivation steps. English capitalization and exact phrasing remain for N3.")
    if family_id == "N2-F4-tianren-five-declines":
        if n == "001165":
            return ("local-metaphor-only", [FGS],
                    "M2 identifies 破空五指 as an in-world historical nickname: the five declines are likened to fingers. The Buddhist glossary's Five Signs of Decay entry is a contrast for the referent, not an attestation of this nickname.",
                    "Do not label 五指 as an ancient Buddhist name, a hand technique, or an independently attested English tradition.")
        return ("traditional-headword-adapted", [FGS],
                "The Fo Guang Shan bilingual glossary directly gives 五衰相現 as Five Signs of Decay and lists the traditional signs. This novel's 天人五衰 instead names an ordered series of five realm-threatening ordeals, with local ordinal members.",
                "The entry supports the traditional headword only; it does not directly attest the full phrase Five Signs of Decay of Devas, the novel's ordered gates, symptoms, effects, or immunity rules. SEP Religious Daoism contains no five-decay entry.")
    if family_id == "N2-F5-ancient-deity-damage-and-tribulations":
        if n == "001283":
            return ("component-only-local-mechanism", [PREGADIO, SEP_RELDAO, DILA_KALPA],
                    "M2 retains bounded Daoist soul-component vocabulary but not an external version of this book's three rounds of splitting and rejoining. English Spirit is a component term; the procedure remains local.",
                    "Do not equate the three-splitting ordeal with a traditional initiation, Neidan procedure, or Buddhist kalpa. No whole-term professional counterpart is attested here.")
        return ("local-ordeal; kalpa-negative-control", [DILA_KALPA],
                "Buddhist lexicographic sources attest kalpa chiefly as an eon/world-age or cosmic time cycle. The selected M2 adjudication defines these Ancient Deity items as local damage/ordeal gates and withdraws inherited traditional-tribulation analogies for flesh and bone.",
                "Kalpa is not supported as an English counterpart for these gates. Preserve flesh and bone separately and retain the source's uncertainty; no restoration rule or broader traditional classification is inferred.")
    if family_id == "N2-F6-late-ordeals-and-trials":
        if n == "001684":
            return ("local-ordeal; kalpa-negative-control", [DILA_KALPA],
                    "M2 keeps the novel's nine-turn karma-fire trial distinct from world-age/kalpa and from an external-alchemy process; the listed English Buddhist sources only establish the time-period false friend.",
                    "Do not use Buddhist kalpa or Neidan nine-turn vocabulary as a whole-term equivalence. The accepted local agency, order, and mechanism remain book-specific.")
        if n in {"001245", "001247"}:
            return ("local-test-only", [DILA_KALPA],
                    "These are locally defined Heavenly-Tribulation tests (illusion/recognition and confrontation with a copied self). The Buddhist calendar-duration sense of kalpa is a lexical negative control only.",
                    "No source supports assigning these tests to doctrinal Buddhist meditation, no-self doctrine, or psychology.")
        if n == "001389":
            return ("local-trial-hierarchy-only", [],
                    "The item is a local Xian clan trial/level ladder; no external whole-term English system was established in the consulted sources.",
                    "Do not conflate the graph 涅 with Buddhist Nirvana or the ladder with the second-/third-step realm sequence.")
        return ("local-ordeal; kalpa-negative-control", [DILA_KALPA],
                "The Buddhist glossary sources attest kalpa as a long world-age/time-period in their selected entries. These book-defined thunder, soul, breath-count, or Xuan ordeals are events/gates, not such duration units.",
                "Do not force kalpa as the English headword for 劫 here; keep each local mechanism, count, speaker, and transition distinct.")
    if family_id == "N2-F7-third-step-void-and-heaven-path":
        if n == "001056":
            return ("same-form-different-scope", [PREGADIO],
                    "Pregadio's specialist index lists Empty Mystery, kong xuan 空玄. This is a genuine same-form bilingual precedent in a Neidan reference work; the novel uses 空玄 as the third member of a local four-realm series.",
                    "The dictionary index does not identify the novel's realm, attest its rank/capabilities, or establish borrowing. Its English phrase is not approved as the novel rendering.")
        if n == "001055":
            return ("character-root-only", [DILA_NIRVANA],
                    "The Buddhist glossary maps the complete 涅槃 to nirvāṇa; this local realm contains 涅 in 空涅 and is explicitly not an ordinary Nirvana description in its item notes.",
                    "No Buddhist stage, release-from-rebirth meaning, or equivalent realm is attested by the complete-term dictionary entry.")
        if n == "001051":
            return ("character-roots-only", [DILA_NIRVANA, DILA_KALPA],
                    "The Chinese phrase contains graphs found in Buddhist technical vocabulary 涅槃 and 劫, but Buddhist term entries attest nirvāṇa and kalpa as complete lexical items with their own senses. This book's four local third-step realms are defined in the source text.",
                    "No external four-stage Nirvana/kalpa system is evidenced; do not compose one from character-level resemblances.")
        if n == "001054":
            return ("negative-control-only", [DILA_KALPA],
                    "Buddhist sources use kalpa for eon/world-age senses; the local 空劫 is the named final realm of the third-step four-realm series.",
                    "No world-age, empty-kalpa process, or Buddhist cosmic cycle is attested as this realm's sense.")
        return ("local-system-only", [],
                "The local four-realm order, Empty Gate manifestation, Heaven-Treading path, and half-step status are supplied by the Chinese text. No external full-system English correspondence was found in the consulted sources.",
                "Nirvana/emptiness/Dao roots are not imported as doctrinal definitions; the descriptive English route is left for N3.")
    if family_id == "N2-F8-fire-and-zhuque-awakening":
        if n == "003043":
            return ("parent-name-attested; awakening-local", [ZHUQUE],
                    "Peer-reviewed English scholarship calls 朱雀 the Vermilion Bird in the Four Directional Animals and associates it with the south. The book's fourth awakening, fire transition, and source mechanics are local.",
                    "The source attests the parent mythic name only; it does not attest four awakenings or equate the novel's fire nature with a traditional constellation function.")
        return ("local-fire-state-only", [],
                "The Chinese text defines 虚火 as a specialized state approached after real fire reaches its limit; no external technical English equivalent was required or established in this bounded source set.",
                "Do not map 虚 to Neidan emptiness/fullness or the stage to a medical/fire theory without item-specific evidence.")
    return ("local-system-only", [],
            "The selected Chinese item definition and its actual source context define this label; the consulted specialist English sources do not establish a matching outside realm or hierarchy.",
            "No claim is made that no external source exists. No forced historical, religious, genre, or professional equivalent is entered; N3 may choose a context-sensitive ordinary-English construction.")

context_hashes = {}
for anchor, row in contexts.items():
    value = row.get("zh_critical", row.get("title_critical", ""))
    context_hashes[anchor] = hashlib.sha256(value.encode("utf-8")).hexdigest()
form_context_hashes = {}
for row in form_contexts:
    value = row.get("zh_critical", row.get("title_critical", ""))
    form_context_hashes[(row["item_id"], row["form_id"])] = hashlib.sha256(value.encode("utf-8")).hexdigest()

records = []
for item in items:
    item_id = item["item_id"]
    if item_id not in family_for:
        raise ValueError(f"selected item has no N2 family: {item_id}")
    link = links[item_id]
    family_id = family_for[item_id]
    relation, sources, basis, limits = evidence(item_id, family_id)
    selected_member_records = [record for group in link["groups"] for record in group.get("selected_member_records", [])]
    records.append({
        "item_id": item_id,
        "zh_form": item["zh_form"],
        "kind": item["kind"],
        "first_source_unit": item["first_source_unit"],
        "context_anchor": item["context_anchor"],
        "context_text_sha256": context_hashes[item["context_anchor"]],
        "depth": item["depth"],
        "cultural_density": item["cultural_density"],
        "recurrence_scope": item["recurrence_scope"],
        "mistranslation_risk": item["mistranslation_risk"],
        "local_scope_summary": item["notes"].split("；", 1)[0],
        "m2_selection": {
            "groups": [{
                "group_id": group["group_id"],
                "mode": group["mode"],
                "input_ids": group["input_ids"],
                "required_claim_ids": group["required_claim_ids"],
                "selected_limits": group["limits"],
            } for group in link["groups"]],
            "selected_m2_source_ids": sorted({source_id for record in selected_member_records for source_id in record.get("source_ids", [])}),
            "selected_m2_local_anchor_hashes": sorted({
                f'{anchor["anchor"]}:{anchor["sha256"]}'
                for record in selected_member_records for anchor in record.get("local_anchors", [])
            }),
        },
        "n2": {
            "family_id": family_id,
            "family_description": FAMILIES[family_id]["description"],
            "evidence_relation": relation,
            "english_source_ids": sources,
            "basis": basis,
            "limits": limits,
            "canonical_rendering": None,
            "next_stage": "N3 decides the rendering after comparing full book usage; this row does not approve an ENPR or REND.",
        },
        "current_surface_forms": [{
            **row,
            "context_text_sha256": form_context_hashes[(item_id, row["form_id"])],
        } for row in forms_by_item.get(item_id, [])],
    })

selected_ids = {row["item_id"] for row in items}
if selected_ids != set(family_for):
    raise ValueError(f"family membership mismatch; unmapped={sorted(selected_ids-set(family_for))}, extraneous={sorted(set(family_for)-selected_ids)}")
if set(links) != selected_ids:
    raise ValueError("M2 item-link scope differs from the exact selected item list")
if set(record["item_id"] for record in records) != selected_ids or len(records) != 94:
    raise ValueError("expected exactly one map row for each of the 94 selected items")

with (JOB / "item-family-map.jsonl").open("w", encoding="utf-8", newline="") as stream:
    for record in records:
        stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")

scope_path = JOB / "scope.json"
scope = json.loads(scope_path.read_text(encoding="utf-8"))
claim_ids = sorted({claim for link in links.values() for group in link["groups"] for claim in group["required_claim_ids"]})
accepted_nomenclature = ROOT / "build/cli-construction/root-m2-project-pca-receipted-20261004-t/nomenclature"
with (accepted_nomenclature / "chinese-origins.tsv").open(encoding="utf-8-sig", newline="") as stream:
    accepted_claim_rows = list(csv.DictReader(stream, delimiter="\t"))
accepted_claims = {row["claim_id"]: row for row in accepted_claim_rows}
missing_claim_ids = sorted(set(claim_ids) - set(accepted_claims))
unsupported_claim_statuses = {claim_id: accepted_claims[claim_id].get("status") for claim_id in claim_ids
                             if claim_id in accepted_claims and accepted_claims[claim_id].get("status") != "supported"}
if missing_claim_ids or unsupported_claim_statuses:
    raise ValueError(f"selected M2 claim validation failed: missing={missing_claim_ids}, unsupported={unsupported_claim_statuses}")
item_context_rows = [json.loads(line) for line in (JOB / "selected-realm-contexts-unique.jsonl").open(encoding="utf-8")]
item_anchors = {row["anchor"] for row in item_context_rows}
form_anchors = {row["anchor"] for row in form_contexts}
scope["accepted_m2_evidence_used"] = {
    "snapshot_sha256": "104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B",
    "chinese_projection_sha256": "56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247",
    "accepted_candidate_path": "build/cli-construction/root-m2-project-pca-receipted-20261004-t/nomenclature",
    "accepted_input_dispositions_path": "build/cli-construction/root-m2-project-pca-receipted-20261004-t/nomenclature/input-dispositions.json",
    "input_dispositions_sha256": "F7D0D2DB4D4141A8189C909598767CDDB975546F1747D20E899E42CA7D9B02CC",
    "accepted_chinese_origins_path": "build/cli-construction/root-m2-project-pca-receipted-20261004-t/nomenclature/chinese-origins.tsv",
    "chinese_origins_sha256": "950897BCE5CE873C9B4621FD5A6AB0A9310327FCB1329171D4F23D761446E41F",
    "distinct_required_claim_ids_in_target": len(claim_ids),
    "required_claim_ids_checked_present_in_accepted_chinese_origins": len(claim_ids),
    "required_claim_ids_with_supported_status": len(claim_ids),
    "unresolved_required_claim_ids": [],
}
scope["direct_read_scope"] = {
    "item_unique_anchors": len(item_anchors),
    "item_paragraph_texts": sum(row["kind"] == "paragraph" for row in item_context_rows),
    "item_headings": sum(row["kind"] == "heading" for row in item_context_rows),
    "form_records": len(form_contexts),
    "form_unique_anchors": len(form_anchors),
    "form_context_anchors_overlapping_item_anchors": len(item_anchors & form_anchors),
    "combined_unique_anchors": len(item_anchors | form_anchors),
    "missing_item_or_form_anchors": [],
    "paragraph_manifest_sha256": hashlib.sha256((ROOT / "build/manifests/paragraphs.jsonl").read_bytes()).hexdigest().upper(),
    "source_units_manifest_sha256": hashlib.sha256((ROOT / "build/manifests/source-units.jsonl").read_bytes()).hexdigest().upper(),
}
scope["n2_family_counts"] = {family_id: len(family["ids"].split()) for family_id, family in FAMILIES.items()}
scope["n2_map_sha256"] = hashlib.sha256((JOB / "item-family-map.jsonl").read_bytes()).hexdigest().upper()
scope_path.write_text(json.dumps(scope, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print(json.dumps({
    "item_rows": len(records),
    "family_counts": scope["n2_family_counts"],
    "distinct_required_claim_ids": len(claim_ids),
    "supported_required_claim_ids": len(claim_ids),
    "combined_unique_context_anchors": len(item_anchors | form_anchors),
    "item_family_map_sha256": scope["n2_map_sha256"],
}, ensure_ascii=False, indent=2))
