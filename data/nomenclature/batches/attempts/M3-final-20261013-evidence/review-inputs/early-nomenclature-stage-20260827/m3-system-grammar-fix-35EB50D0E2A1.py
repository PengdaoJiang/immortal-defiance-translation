from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
JSONL = ROOT / "data/nomenclature/discovery/m3-system-rendering-production-v1.jsonl"
REPORT = ROOT / "data/nomenclature/discovery/m3-system-rendering-production-v1.md"
EXPECTED_JSONL_SHA256 = "FF3E5B781CCD9CA9E7AAD811DA46AE4FACE27C3519E4092CE460BE2A4DA805CF"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


A_ONLY = {
    "NOM-000011", "NOM-000014", "NOM-000016", "NOM-000033", "NOM-000036", "NOM-000075",
    "NOM-000080", "NOM-000094", "NOM-000112", "NOM-000388", "NOM-000409", "NOM-000503",
    "NOM-000511", "NOM-000575", "NOM-000578", "NOM-000601", "NOM-000726", "NOM-000743",
    "NOM-000830", "NOM-000936", "NOM-000952", "NOM-001050", "NOM-001051", "NOM-001130",
    "NOM-001178", "NOM-001224", "NOM-001361",
}
B_ONLY = {
    "NOM-000008", "NOM-000012", "NOM-000062", "NOM-000110", "NOM-000197", "NOM-000205",
    "NOM-000215", "NOM-000222", "NOM-000283", "NOM-000382", "NOM-000394", "NOM-000411",
    "NOM-000420", "NOM-000465", "NOM-000491", "NOM-000551", "NOM-000576", "NOM-000582",
    "NOM-000708", "NOM-000746", "NOM-000751", "NOM-000812", "NOM-000919", "NOM-001060",
    "NOM-001061", "NOM-001076", "NOM-001079", "NOM-001084", "NOM-001102", "NOM-001103",
    "NOM-001120", "NOM-001142", "NOM-001152", "NOM-001170", "NOM-001187", "NOM-001207",
    "NOM-001222", "NOM-001223", "NOM-001239", "NOM-001241", "NOM-001244", "NOM-001251",
    "NOM-001256", "NOM-001311", "NOM-001375", "NOM-001437", "NOM-001469",
}
OVERLAP = {
    "NOM-000216", "NOM-000291", "NOM-000678", "NOM-000900", "NOM-000901", "NOM-000911",
    "NOM-000913", "NOM-000935", "NOM-001019", "NOM-001090", "NOM-001110", "NOM-001150",
    "NOM-001189", "NOM-001295", "NOM-001476",
}

# These are mass/proper, already-plural, ordinal-stage, or complete-clause forms.
# Their natural controlled number is invariant at the discovery citation level.
INVARIANT = A_ONLY | {
    "NOM-000008", "NOM-000012", "NOM-000110", "NOM-000197", "NOM-000205", "NOM-000576",
    "NOM-000582", "NOM-000900", "NOM-000901", "NOM-000911", "NOM-000913", "NOM-000935",
    "NOM-001084", "NOM-001090", "NOM-001102", "NOM-001103", "NOM-001142", "NOM-001223",
    "NOM-001311", "NOM-001375", "NOM-001437", "NOM-001469",
}

HEAD_PLURALS = {
    "NOM-000062": "Dissolutions of Cultivation",
    "NOM-000215": "Arts of the Divine Way",
    "NOM-000222": "Arts of Artifact Refining",
    "NOM-000283": "Arts of Supernormal Power",
    "NOM-000382": "Domains of Insight",
    "NOM-000394": "Heavenly Ways of Rebirth",
    "NOM-000411": "Forces of Heaven and Earth",
    "NOM-000420": "Openings of the Way of Heaven",
    "NOM-000465": "Mandates of Heaven",
    "NOM-000491": "Transmissions of the Way",
    "NOM-000551": "Brands of Life",
    "NOM-000708": "Rules of Thunder",
    "NOM-000746": "Origins of Thunder",
    "NOM-000751": "Arts of Summoning Wind",
    "NOM-000812": "Arts of Calling Rain",
    "NOM-000919": "Rules of the Beginning",
    "NOM-001060": "Origins of Causality",
    "NOM-001061": "Origins of Life and Death",
    "NOM-001076": "Origins of Fire",
    "NOM-001079": "Great Heaven-Severing Methods of Devouring Spirit and Body",
    "NOM-001120": "Gates of the Void",
    "NOM-001152": "Origins of the Void",
    "NOM-001170": "Arts of the Dao of Deception",
    "NOM-001187": "Origins of Water",
    "NOM-001207": "Origins of Slaughter",
    "NOM-001222": "Undying Bodies of the Immortal Clan",
    "NOM-001239": "Seals of Causality",
    "NOM-001241": "Seals of Life and Death",
    "NOM-001244": "Thunder Tribulations of My Will",
    "NOM-001251": "Forces of the Ancient Clan",
    "NOM-001256": "Formations of Life, Death, Truth, Falsehood, and Causality",
    "NOM-000216": "Seas of Consciousness",
    "NOM-000291": "Arts of Restrictions",
    "NOM-000678": "Forces of the Rules",
    "NOM-001019": "Stars of Rules",
    "NOM-001110": "Great Formations of Seven Million Worlds and Countless Beings",
    "NOM-001150": "Origins of Restrictions",
    "NOM-001189": "Arts of Three Lives",
    "NOM-001295": "Origins of the Five Phases",
    "NOM-001476": "Scriptures of Immeasurable Calamities",
}

ATTRIBUTIVES = {
    "NOM-000112": "Yellow Springs",
    "NOM-000136": "Demonic-Path",
    "NOM-000197": "Heavenly-Way",
    "NOM-000388": "Passing-Years",
    "NOM-000727": "Prohibition",
    "NOM-001015": "Apex",
    "NOM-001073": "Other-Shore",
    "NOM-001255": "Red-Dust",
    "NOM-001111": (
        "no independent attributive; use the ‘Escape Dust, Refine Thunder’ art or the art of escaping dust and refining thunder"
    ),
    "NOM-001130": (
        "no independent attributive; use the ‘Heaven Wanes, Earth Ages’ technique or the technique in which heaven wanes and earth ages"
    ),
    "NOM-001224": (
        "no independent attributive; use the ‘Nine Bends, Three Aspects’ formation or the formation of nine bends and three aspects"
    ),
    "NOM-001256": (
        "no independent attributive; retain Formation of Life, Death, Truth, Falsehood, and Causality as a noun/appositive "
        "or use formation of life, death, truth, falsehood, and causality"
    ),
}
NO_INDEPENDENT = {"NOM-001111", "NOM-001130", "NOM-001224", "NOM-001256"}


def main() -> None:
    actual = sha256(JSONL)
    if actual != EXPECTED_JSONL_SHA256:
        raise RuntimeError(f"system JSONL input drifted: expected {EXPECTED_JSONL_SHA256}, got {actual}")
    plural_ids = A_ONLY | B_ONLY | OVERLAP
    if len(A_ONLY) != 27 or len(B_ONLY) != 47 or len(OVERLAP) != 15 or len(plural_ids) != 89:
        raise RuntimeError("plural audit ID cardinality drifted")
    if len(INVARIANT) != 49 or len(HEAD_PLURALS) != 40 or set(HEAD_PLURALS) | INVARIANT != plural_ids:
        raise RuntimeError("plural replacement partition is not exact 49 + 40 = 89")
    if set(HEAD_PLURALS) & INVARIANT:
        raise RuntimeError("plural replacement partitions overlap")
    if len(ATTRIBUTIVES) != 12:
        raise RuntimeError("attributive replacement set is not exact 12")

    records = [json.loads(line) for line in JSONL.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    by_id = {row["item_id"]: row for row in records}
    missing = (plural_ids | set(ATTRIBUTIVES)) - set(by_id)
    if missing:
        raise RuntimeError(f"system grammar audit IDs missing from package: {sorted(missing)}")

    for item_id in sorted(plural_ids | set(ATTRIBUTIVES)):
        row = by_id[item_id]
        owner_forms = row["owner_profile"]["grammatical_derivatives"]
        n3_derivation = row["n3_seven_dimensional_judgment"]["derivation"]
        n3_forms = n3_derivation["forms"]
        audit = {
            "audit_id": "M3XFA-0015",
            "correction_kind": [],
            "previous_controlled_plural": owner_forms.get("controlled_plural", ""),
            "previous_attributive_form": owner_forms.get("attributive_form", ""),
        }
        notes: list[str] = []
        if item_id in plural_ids:
            corrected_plural = row["selected_english"] if item_id in INVARIANT else HEAD_PLURALS[item_id]
            owner_forms["controlled_plural"] = corrected_plural
            n3_forms["controlled_plural"] = corrected_plural
            audit["correction_kind"].append(
                "already-plural-or-invariant" if item_id in INVARIANT else "top-level-head-plural"
            )
            audit["corrected_controlled_plural"] = corrected_plural
            notes.append(
                f"Controlled number is ‘{corrected_plural}’. Never append a suffix to the complete citation string; "
                "in a HEAD-of-COMPLEMENT phrase only the true top-level head may inflect, while mass, proper, ordinal-stage, and already-plural forms remain invariant."
            )
        if item_id in ATTRIBUTIVES:
            corrected_attributive = ATTRIBUTIVES[item_id]
            owner_forms["attributive_form"] = corrected_attributive
            n3_forms["attributive_form"] = corrected_attributive
            audit["correction_kind"].append(
                "no-independent-attributive" if item_id in NO_INDEPENDENT else "natural-pre-head-attributive"
            )
            audit["corrected_attributive_form"] = corrected_attributive
            notes.append(
                f"Attributive control is ‘{corrected_attributive}’. Initial articles, commas, coordination, and complete clauses are not mechanically welded with hyphens."
            )
        correction = " ".join(notes)
        owner_forms["derivation_rule"] = correction
        n3_forms["derivation_rule"] = correction
        n3_derivation["verdict"] = "pass-corrected-head-aware"
        n3_derivation["judgment"] = correction
        row["grammar_correction_audit"] = audit
        row["focus_review"] = True
        reasons = list(row.get("focus_review_reasons") or [])
        reason = "M3XFA-0015 natural-English grammatical derivatives were rebuilt head-aware; counter must verify the item-specific form."
        if reason not in reasons:
            reasons.append(reason)
        row["focus_review_reasons"] = reasons

    payload = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in records)
    JSONL.write_text(payload, encoding="utf-8", newline="\n")
    jsonl_hash = sha256(JSONL)
    focus = sum(bool(row.get("focus_review")) for row in records)

    md = REPORT.read_text(encoding="utf-8-sig")
    md = re.sub(r"- focus review：\d+；非 focus：\d+。", f"- focus review：{focus}；非 focus：{len(records) - focus}。", md, count=1)
    md = re.sub(r"- JSONL SHA-256：`[0-9A-Fa-f]{64}`。", f"- JSONL SHA-256：`{jsonl_hash.lower()}`。", md, count=1)
    marker = "## 逐项索引"
    if marker not in md:
        raise RuntimeError("system report index marker missing")
    section = """## Natural-English grammar correction audit

The independent cross-package preflight exposed deterministic derivative corruption in the original discovery generator. The producer reread every affected selected form and replaced the visible proposal fields rather than hiding the repair only in formal synthesis.

- M3XFA-0015 plural exact set: 89 unique items = 49 mass/proper/already-plural/ordinal-or-clausal invariants + 40 genuine top-level-head plurals.
- M3XFA-0015 attributive exact set: 12 unique items = 8 natural article-free pre-head forms + 4 coordinated/clausal forms with no independent attributive.
- Plural rule: in `HEAD of COMPLEMENT`, only the actual top-level head may inflect; complements remain unchanged. Proper, mass, ordinal-stage, complete-clause, and already-plural citation forms remain invariant.
- Attributive rule: articles and commas are never welded into whole-string hyphen chains. Coordinated/clausal names use apposition, an of-genitive, or an item-specific syntactic recast.
- Traceability: each affected JSONL record now contains `grammar_correction_audit` with its previous and corrected forms; both duplicated grammar paths carry the same corrected value.

Plural A-only IDs (27): `000011, 000014, 000016, 000033, 000036, 000075, 000080, 000094, 000112, 000388, 000409, 000503, 000511, 000575, 000578, 000601, 000726, 000743, 000830, 000936, 000952, 001050, 001051, 001130, 001178, 001224, 001361`.

Plural B-only IDs (47): `000008, 000012, 000062, 000110, 000197, 000205, 000215, 000222, 000283, 000382, 000394, 000411, 000420, 000465, 000491, 000551, 000576, 000582, 000708, 000746, 000751, 000812, 000919, 001060, 001061, 001076, 001079, 001084, 001102, 001103, 001120, 001142, 001152, 001170, 001187, 001207, 001222, 001223, 001239, 001241, 001244, 001251, 001256, 001311, 001375, 001437, 001469`.

Plural A/B overlap IDs (15): `000216, 000291, 000678, 000900, 000901, 000911, 000913, 000935, 001019, 001090, 001110, 001150, 001189, 001295, 001476`.

Attributive IDs (12): `000112, 000136, 000197, 000388, 000727, 001015, 001073, 001111, 001130, 001224, 001255, 001256`.

"""
    md = md.replace(marker, section + marker, 1)
    REPORT.write_text(md, encoding="utf-8", newline="\n")
    print(json.dumps({
        "rows": len(records),
        "plural_corrected": len(plural_ids),
        "attributive_corrected": len(ATTRIBUTIVES),
        "affected_unique": len(plural_ids | set(ATTRIBUTIVES)),
        "focus_review": focus,
        "jsonl_sha256": jsonl_hash,
        "md_sha256": sha256(REPORT),
    }, indent=2))


if __name__ == "__main__":
    main()
