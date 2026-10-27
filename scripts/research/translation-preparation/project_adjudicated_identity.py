"""Project the two locked identity decisions; never write formal tables or receipts."""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

BASE = "data/nomenclature/discovery/r1-20261004-"
LOCKS = {
    "data/nomenclature/items.tsv": "72ACEAC00A61C131B08EDC2E6A11D80F6FB79BF9706DC5CEB0732B663CC3DB7F",
    BASE + "material-kind.counter-review.md": "C61033F9E1CDFB5FEDC0725FDC53CDD47FBFEC18A60B904BC816D45874AE27B7",
    BASE + "material-kind.adjudication.md": "B9E51C03449C0CC33BAD1C719B9D9E5609DE4EF2F646D1A6BCB393995B76151A",
    BASE + "other-kind-form.counter-review.md": "B3E0AB7B20D898E402985C77D573E2AD3B340D45B9426BD6E3067A128B190DE2",
    BASE + "other-kind-form.adjudication.md": "322230770A71B299316AFE9CECF04AADB2AB89378BDF92C3D9FC53732D612FE4",
}
OUT = ROOT / "build/cli-construction/root-m2-adjudicated-identity-20261004-c"


def prepare():
    for path, digest in LOCKS.items():
        assert p.sha256_bytes((ROOT / path).read_bytes()) == digest, path
    with (ROOT / "data/nomenclature/items.tsv").open(encoding="utf-8-sig", newline="") as stream:
        formal = {row["item_id"]: row for row in csv.DictReader(stream, delimiter="\t")}
    results = []
    for batch, expected in (("material-kind", 33), ("other-kind-form", 50)):
        c_path = BASE + batch + ".counter-review.md"
        a_path = BASE + batch + ".adjudication.md"
        rows = [line for line in (ROOT / c_path).read_text(encoding="utf-8-sig").splitlines()
                if line.startswith("| NOM-")]
        assert len(rows) == expected
        for raw in rows:
            cells = [cell.strip() for cell in raw.strip("|").split("|")]
            item_id = re.match(r"NOM-\d{6}", cells[0])[0]
            old = formal[item_id]
            new = dict(old)
            if batch == "material-kind":
                new["kind"] = "artifact" if item_id in {"NOM-000267", "NOM-000568", "NOM-001129"} else "material"
                assert new["kind"] in cells[1]
                local = cells[2]
                keep = item_id in {"NOM-000568", "NOM-001129"}
                owner_cell = cells[3]
            else:
                new["zh_form"] = cells[1].split("→")[-1].strip()
                new["kind"] = cells[2].split("→")[-1].replace("维持", "").strip()
                new["context_anchor"] = cells[4]
                new["first_source_unit"] = re.match(r"SU-\d{6}", cells[4])[0]
                local = cells[5]
                keep = item_id in {"NOM-000303", "NOM-000890", "NOM-001362"}
                owner_cell = cells[6]
            assert old["canonical_owner_id"] == re.search(r"(?:ENT|TERM)-\d{4}", owner_cell)[0]
            new["canonical_owner_id"] = old["canonical_owner_id"] if keep else ""
            # Current conclusions are separate from old notes, not a rewrite of historical evidence.
            results.append({
                "item_id": item_id,
                "changes": {key: {"before": old[key], "after": new[key]} for key in old if old[key] != new[key]},
                "current_local_sense_and_limits": local,
                "counter_review_row_verbatim": raw,
                "counter_review_path": c_path,
                "adjudication_path": a_path,
                "instruction": "Apply A differences and the complete locked C; this projection does not sign a new literary chain.",
            })
    assert len({row["item_id"] for row in results}) == 83
    counts = {key: sum(key in row["changes"] for row in results)
              for key in ("kind", "zh_form", "first_source_unit", "context_anchor", "canonical_owner_id")}
    assert counts == {"kind": 76, "zh_form": 2, "first_source_unit": 1, "context_anchor": 1, "canonical_owner_id": 78}, counts
    return {"status": "mechanical projection of adjudicated differences; not formal acceptance",
            "input_locks": LOCKS, "counts": counts, "items": results}


if __name__ == "__main__":
    result = prepare()
    OUT.mkdir(parents=True, exist_ok=False)
    p.write_json(OUT / "identity-differences.json", result)
    print(json.dumps({"output": str(OUT / "identity-differences.json"), **result["counts"]}))
