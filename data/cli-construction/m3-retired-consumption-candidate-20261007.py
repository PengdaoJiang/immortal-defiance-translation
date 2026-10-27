"""Stage the two independently adopted retirement payloads; never install them."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import shutil
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build/cli-construction/root-m3-retired-consumption-candidate-20261007-am"
Z = "build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01/"
AE = "build/cli-construction/m3-retired-terms-consumption-rework-20261007-ae/job-01/"
CODE = "build/cli-construction/m3-retired-entities-consumption-rework-counter-20261007-ad/job-01/isolated/scripts/novel_pipeline.py"
LOCKS = {
    "scripts/novel_pipeline.py": "B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A",
    CODE: "3F246EB0983FD0F6D19B76A4A1421CE757FF9C27051F367E0D24B2697AAFAFFF",
    "data/nomenclature/discovery/m3-retired-entities-consumption-20261007.adjudication.md": "1F30D25EF68F4C141DA9ADA9BBA9C7C636F54C1D25276A8478771E18CCAD6819",
    "data/nomenclature/discovery/m3-retired-terms-consumption-20261007.adjudication.md": "4C364DF8A88DE2268931940238EE6883A2D8309B46F4A6A9D8BB7F9690D70F9B",
    Z + "candidate-entities.tsv": "4DE21D7192E517FD3C8AEEC767EDEFE0C8EE08D23796FF699801A6C05893FC1F",
    Z + "candidate-english-precedents.tsv": "6407B0FD189303874FE8E8DEAEE17BC8A6DB5251306EB88EEF033D23E064E387",
    AE + "terms-status-candidate.tsv": "7CCA4E3D7BD2B484B726FD0A204C765C1D52E60B8962F108E8ED04AD83A6F9DB",
    AE + "enpr-status-candidate.tsv": "FEA3236499F26FD4E855EE9762367D1D312B617A651658CF4B60AFD7CEC611BA",
    "data/termbase/entities.tsv": "2B40215F0696C129ACE97D48DB10D18AC3531831A876B0A27C5F050958D2DA0E",
    "data/termbase/terms.tsv": "83FBCAF2FC37692FD85215C7A607EC9A983FD60CD2721F92E01130F8772D2BB6",
    "data/termbase/aliases.tsv": "543E5BF264E7CFE2F80B1BE546418E0097766133A4DFAC98DD4B1691F6C201EC",
    "data/termbase/relations.tsv": "8138E6C5E42E50F6AD658FC99F3219FB942DC1DA5EFAEB403011C723AEAD8F90",
    "data/termbase/term-variants.tsv": "52F0AFDFD6CBC8615416F8F3DBE50CC2BF298D06DC2C797B2974ABD1B0482FA7",
    "data/nomenclature/english-precedents.tsv": "B66591E90649C03F2C84DC4CFB71D2BE6BE654D16989A7A172FD982DD846B424",
    "data/nomenclature/items.tsv": "79EAC255A448A7C89413F83FFC1D2EAD75B05B4D21AA9602951AA2F04ED317E6",
    "data/nomenclature/forms.tsv": "6BE89A7A945582D473DE83CB9AD2C20D8635F38B2AA625EADBC357097390283D",
    "data/editorial/patches.json": "7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA",
    "data/editorial/gate.json": "B50893B2EFD37E9CFE76699E270628609B9B6BC85C6208EA632C2B705B325C78",
    "data/editorial/m2-chinese-nomenclature-snapshot.json": "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA",
    "data/governance/task-receipts.tsv": "5DCE6C7B54644F84F6F428B317549E92C8652B0158B233AC29C53A74366C8FC9",
    "build/zh-critical.txt": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
    "仙逆.txt": "0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def check_inputs() -> None:
    for name, expected in LOCKS.items():
        assert digest(ROOT / name) == expected, f"Input drift: {name}"


def overlay(base: str, payloads: list[str], dest: Path, ids: set[str], fields: set[str]):
    """Preserve unchanged source lines byte-for-byte, with only approved row overlays."""
    original = (ROOT / base).read_bytes()
    lines = original.splitlines(keepends=True)
    header = lines[0].decode("utf-8-sig").rstrip("\r\n").split("\t")
    replacements = {}
    for name in payloads:
        payload = (ROOT / name).read_bytes().splitlines()
        assert payload[0].decode("utf-8-sig").split("\t") == header
        for line in payload[1:]:
            values = next(csv.reader([line.decode("utf-8")], delimiter="\t"))
            assert len(values) == len(header)
            assert values[0] not in replacements
            replacements[values[0]] = (line, dict(zip(header, values)))
    assert set(replacements) == ids
    differences, result = {}, [lines[0]]
    for line in lines[1:]:
        values = next(csv.reader([line.decode("utf-8").rstrip("\r\n")], delimiter="\t"))
        if values[0] not in replacements:
            result.append(line)
            continue
        new_line, after = replacements[values[0]]
        before = dict(zip(header, values))
        delta = {k: {"before": before[k], "after": after[k]} for k in header if before[k] != after[k]}
        assert set(delta) == fields, (values[0], delta)
        assert after["status"] == "deprecated"
        assert before["status"] == ("verified" if header[0] == "precedent_id" else "approved")
        differences[values[0]] = delta
        ending = b"\r\n" if line.endswith(b"\r\n") else b"\n" if line.endswith(b"\n") else b""
        result.append(new_line + ending)
    assert set(differences) == ids
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(b"".join(result))
    return differences


def main() -> None:
    check_inputs()
    assert not OUT.exists(), "Frozen candidate directory cannot be overwritten or rerun"
    OUT.mkdir(parents=True)
    candidate = OUT / "candidate"
    term_dir = candidate / "termbase"
    term_dir.mkdir(parents=True)
    differences = {
        "entities": overlay("data/termbase/entities.tsv", [Z + "candidate-entities.tsv"], term_dir / "entities.tsv",
            {"ENT-0237", "ENT-0272", "ENT-0348", "ENT-0491", "ENT-0501"}, {"status", "description"}),
        "terms": overlay("data/termbase/terms.tsv", [AE + "terms-status-candidate.tsv"], term_dir / "terms.tsv",
            {f"TERM-{n:04}" for n in (110, 158, 159, 160, 188, 195, 345, 431, 516, 531, 569, 621, 628, 647)}, {"status"}),
        "english-precedents": overlay("data/nomenclature/english-precedents.tsv",
            [Z + "candidate-english-precedents.tsv", AE + "enpr-status-candidate.tsv"], candidate / "nomenclature/english-precedents.tsv",
            {f"ENPR-{n:06}" for n in (358, 359, 360, 752, 948, 1229)}, {"status"}),
    }
    for name in ("aliases", "relations", "term-variants"):
        shutil.copyfile(ROOT / f"data/termbase/{name}.tsv", term_dir / f"{name}.tsv")
    code_path = OUT / "scripts/novel_pipeline.py"
    code_path.parent.mkdir()
    shutil.copyfile(ROOT / CODE, code_path)
    assert digest(code_path) == LOCKS[CODE]
    # Bind the approved unchanged candidate to the root input paths, exactly as
    # the independent C did; only termbase_dir is the combined candidate.
    sys.path.insert(0, str(ROOT / "scripts"))
    module = types.ModuleType("retirement_combination_standard_pipeline")
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[module.__name__] = module
    exec(compile(code_path.read_bytes(), str(code_path), "exec"), module.__dict__)
    config = module.load_config()
    _, diplomatic, lines, _ = module.read_and_validate_baseline(config)
    records, _ = module.apply_patches(lines, config)
    corpus = module.segment_corpus(records, lines, config)
    assert module.sha256_text("\r\n".join(row.text for row in records) + "\r\n") == LOCKS["build/zh-critical.txt"]
    report = module.validate_termbase(config, corpus, diplomatic, lines, records, termbase_dir=term_dir)
    assert report["valid"] and not report["errors"], report["errors"]
    assert (report["current_canonical_records"], report["historical_canonical_records"], report["canonical_owners"]) == (1484, 19, 1503)
    # Both independent reviews already ran the unmodified complete ENPR branch
    # on their disjoint rows. Here check the combined canonical table contract;
    # the eventual full M3 transaction retains its full nomenclature QA.
    errors = []
    enpr = module._load_nomenclature_table("english-precedents", errors, nomenclature_dir=candidate / "nomenclature")
    module._unique_nomenclature_ids(enpr, table_name="english-precedents", id_field="precedent_id", pattern=r"ENPR-\d{6}", errors=errors)
    assert not errors, errors
    assert all(row["status"] == "deprecated" for row in enpr if row["precedent_id"] in differences["english-precedents"])
    check_inputs()
    result = {
        "status": "combined adopted retirement candidate; not installed or formally accepted",
        "adjudications": [name for name in LOCKS if name.endswith("adjudication.md")],
        "input_locks": LOCKS,
        "exact_differences": differences,
        "termbase": report,
        "combined_enpr_schema_errors": errors,
        "combined_enpr_branch": "inherited from independent ad and ai tests of six disjoint actual rows; no full English QA claim",
        "m2_projection": "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C",
        "m2_projection_mode": "accepted binding inherited; no Chinese projection inputs or algorithm modified",
        "root_inputs_unchanged": True,
        "formal_m3_assembly": False,
        "receipt_or_subject_created": False,
        "output_locks": {p.relative_to(OUT).as_posix(): digest(p) for p in sorted(OUT.rglob("*")) if p.is_file()},
    }
    (OUT / "combination-result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "strict_termbase_valid": report["valid"], "historical_canonical_records": 19,
        "enpr_retired": 6, "result_sha256": digest(OUT / "combination-result.json"), "root_inputs_unchanged": True}, ensure_ascii=False))


if __name__ == "__main__":
    main()
