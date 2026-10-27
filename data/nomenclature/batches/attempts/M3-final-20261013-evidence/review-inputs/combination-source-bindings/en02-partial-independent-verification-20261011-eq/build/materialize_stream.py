#!/usr/bin/env python3
"""Reproduce this job's unaccepted, local M3 materialization handoff."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


JOB = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[5]
OUT = JOB / "build" / "candidate-delivery"
ED = REPO / "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery"

ED_LOCKS = {
    "handoff.md": "894274D28EA482D7E913612A67C625B6E81847A75F97CC269A033915B9F077B9",
    "candidate/materialization/m3-materialization-manifest.json": "059E932C53F1F4C5F43774BFA235548605A26CF9B7401DA0DAFEB4A98E55AB79",
    "candidate/nomenclature/english-selection-projection.tsv": "F8F680D8C9FB65E39BD5D89375E04FF237600A9524007A3FF7A505014B7776D5",
    "candidate/materialization/rendering-linkage-gaps.tsv": "FC4FEFFE381AA965991FB3183C14D39777FDF8AC941B192836A6AF69BFAA0165",
    "candidate/materialization/m3-package-membership.tsv": "1B61C8E7FDDCD1922AAC6F1DE98C6A3FB83B113519A2AA45867886E3C4CF1666",
    "candidate/materialization/effective-use-source-index.tsv": "9325BDE92A2E944B20AA149B62574BD866556FED0C88BC49229532B8FDB2B1E1",
    "candidate/nomenclature/items.tsv": "CB4540217A62EA2FC632602619643B775C4381CCBECC457B26E104F5A76256B9",
    "candidate/nomenclature/forms.tsv": "6BE89A7A945582D473DE83CB9AD2C20D8635F38B2AA625EADBC357097390283D",
    "candidate/nomenclature/rendering-candidates.tsv": "82EC250CAA28727764997B880D973E83F902B597E3AFA460846B4A67664FBAF9",
    "candidate/nomenclature/english-precedents.tsv": "75A742C88995326138DA1CA64BC38BA4BBd50bdbcf3664fa74af0318c4930f18".upper(),
    "candidate/materialization/english-precedent-source-bindings.tsv": "4A9BECd0A807CA9CE557F5990683E68E4A4A553790968704A745F4A1491BB725".upper(),
    "candidate/materialization/explicit-n2-source-bindings.tsv": "71E8F654F9CE46795F90839E37DCB4EFA4AD82DF7C0B846BF9B60648A13EC01A",
    "candidate/termbase/terms.tsv": None,
    "candidate/materialization/0079-actual-use-projection.jsonl": "AD67E1718906C2A17756696645D5A47DEB49CDF0F3C4D7E5B1E725DBFA505926",
    "candidate/materialization/0079-rendering-id-map.tsv": "521A7AD54EA357DDC8463F61AB213AB78C670AAF9B78BB46D78DADACA604E450",
    "candidate/materialization/0079-owner-id-map.tsv": "C1D1ABBB9EF0DE322C7CD48D29D296D70BB5495EE7552615FD08493590FC1F2C",
    "candidate/packages/0079/effective-items.jsonl": "0106BBA2C49E647DA816B91A837BDDEC145994C4C15797AE7739CEF41FE9BC51",
    "candidate/packages/0079/effective-ap-projections.jsonl": "60C3C5E1F822F59C6E87030067AC6B836175D21496ECBF965BBA500B7CF74230",
    "candidate/packages/0079/rendering-decisions.jsonl": "A44FE5B20F8C103ED07868CEB5F2C73B477662A560C46C8488598C07EF999597",
    "candidate/packages/0079/proposed-rendering-rows.jsonl": "B9AFD3BFCB78B3FF75C5AC53820A350D0C1100A95BFF5D25978397DE0711B1F3",
    "candidate/packages/0079/proposed-owner-mappings.tsv": "43DAF3B00CB903CC19D27CD585B7C9FCF187053E40A8AB95BD1C95F4DC698F23",
}

# Locked P/A source files needed to reproduce the assigned four package streams
# and the specifically named late after-value overlays.
SOURCE_LOCKS = {
    "data/nomenclature/batches/attempts/M3-species-20261007-complete/adjudication.md": "0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163",
    "data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-inherited.md": "51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984",
    "data/nomenclature/batches/attempts/M3-species-20261007-complete/counter-review.md": "22856D944FEF458D0A556DECB885F96486E06B5E94A029DE3AE1321655D7FE1A",
    "data/nomenclature/batches/attempts/M3-species-20261007-local-final/adjudication.md": "39A761F00AD77B82E449544431B4520BB09AC6323BD489CA5D709D688E1DDE7A",
    "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/species-production.md": "255F004B32CFEE16D723A1C519B2563B5FA4DAC5A4479F22C7F098F5AF9A32E7",
    "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/naming-decisions-final.md": "F900FFF6F16BAD9AB62E6704F70FDA6BA412D1BD3E40E478A51DF4BBFF9958E8",
    "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/use-map.jsonl": "B257E4CAB52A81BCF2A615E355164194EA0832CAF9EE5A5FE089042F0F5FD5CF",
    "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/supplement-use-map.jsonl": "CAC0AAB11197FA4B099172457FFFCA6D1C50CA1C7A1E417E08C72E27FA3182E8",
    "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/context-use-map.jsonl": "5C09E930418CF702543D4E4E863621CF99FF026032E0778AC981F8B367D2AE4B",
    "build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02/species-production.md": "0675DAA0D930A61DE68C9A5A44572EE26EA183FA0EECF186445315A24001674A",
    "build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02/use-map.jsonl": "995A23B3A08C94F1EC8424823656F019C5E2BA980D8A50F26A676F5903899FDD",
    "build/cli-construction/m3-four-local-closures-20261007-bq/job-04/literary-delta.json": "163DE3191E5AEB82B43B754D75FA4FC2DBC7AF9838C7FEA5FD671528B5523572",
    "build/cli-construction/m3-four-local-closures-20261007-bq/job-04/producer.md": "9B92B8F02CEBE99968AF2EDF43DEE0482820F22200BEDA5068F169D70DCA8862",
    "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/adjudication.md": "EE41A1A0801614C8FC8BD24418438E0DDC6FF74037C39421050DAD884F79C9FD",
    "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/producer-inherited.md": "F35FCD4EBC0F38B5C35CC8CBA3C3E227B3B21CFF455596BAB977A848B81F2412",
    "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01/producer.md": "F35FCD4EBC0F38B5C35CC8CBA3C3E227B3B21CFF455596BAB977A848B81F2412",
    "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/producer-continuation.md": "FF1676B5E246CAF82DBC198D16F3F83872D0CBC91B3CF613ED7DE26B7D984186",
    "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-item-review.md": "73330B1089772B430F86BEB0947B820F7971C6B85E7BEE4F1DFB3D21855D850B",
    "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-use-review.md": "BEC7E7E59F88A13FF4894DA81B160786C3545B97EE6677F2EC8A7A7FA13A66D2",
    "data/nomenclature/batches/attempts/M3-abilities-20261007-local-final/adjudication.md": "AEEAB83D4FCF0EDCB16D3381183BE2B7602DEC6E2118184F288D508EE68763C5",
    "build/cli-construction/m3-abilities-local-producer-20261007-bn/job-01/precise-delta.json": "00E6FE0EACA2373CEDFF43DA587689CC2AE12D6B0260356D13D696260DC24751",
    "data/nomenclature/batches/attempts/M3-artifacts-20261007-complete/adjudication.md": "B97E6888523DBF6D60B1280D069FF2EB9371D8CF78C63A47F2FB42FD632A560B",
    "build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03/artifact-naming.md": "E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7",
    "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03/artifact-naming.md": "5340299ABAFFC96D408DBE7A81149DBD263840F7388CC7208210BC7E0FEC53F6",
    "data/nomenclature/batches/attempts/M3-artifacts-20261007-local-final/adjudication.md": "2BBB1153F4F90F1C04DF3EB8B3B84398D6D74D6361275B64B81ADE3E1B080F99",
    "data/nomenclature/batches/attempts/M3-artifacts-20261007-local-final/producer.md": "D71E7E9F53CDEE618B050CCB59EBC37AD107EC6E2FECCDA1AE97B1A974F0E409",
    "build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-01/local-delta.json": "31C246EE7205B49DD10401FD7ED20BE952132131BC34D20E3B7EAEAD1C211CDF",
    "build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-01/revision.md": "D71E7E9F53CDEE618B050CCB59EBC37AD107EC6E2FECCDA1AE97B1A974F0E409",
    "data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/adjudication.md": "66A59021EB6C4E111836AAA862177DC67C7C3CA134B1F9F61E593E7A1E698CBC",
    "data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/adjudication.md": "1DDB0EC4B60A58C8B3E47358CCA166E4CC6EC60A75F04C177ED6DC69AAC6A7A5",
    "data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/adoption-index.json": "B98C76C919EED00CC2F1217E3D2DF2623BF9A0DB38A203E98E74592564468E07",
    "data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/use-adjudication.md": "DCD5C522F56C744D842326B5CCC559B709BF918B6F4B1B29980A757F34950BFC",
    "data/nomenclature/batches/attempts/M3-consciousness-spirit-two-spans-20261011-final/adjudication.md": "BB799F11924CA61BEF0E8D8182DDD5E27943EA69FF4DC8AF88B8158695DFA3B2",
    "data/nomenclature/batches/attempts/M3-consciousness-spirit-two-spans-20261011-final/adoption-index.json": "02AD9E563DD632BA9F39F0E790A6FDC916EAA2EBCB839DB72E58B44B07B066F9",
    "data/nomenclature/batches/attempts/M3-consciousness-spirit-two-spans-20261011-final/use-adjudication.md": "F97255714E0D6706C9E26DAB811664DFAFB4FB6145EB30661F5E4416187247D3",
    "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/adjudication.md": "1D628F8BD114426832066E40439756D0E3EDA4F3DE556D0C74C76AB5266C43DB",
    "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/disposition-index.json": "444B3E1833CB2F279BEA3BB72B8372CEFC22B7D49E4B84B04C84A810308A9A43",
    "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/C-decisions.json": "7C4261557497D111DF78CD86FA6E996AB229E626866696C3008DEFECC6F57FC1",
    "build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01/precise-operations.json": "C1BEF5DC4EEC53052FCF22F9015134101CB574F5E29A505CD3F88528353C79AF",
    "build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01/successor-spec.json": "B16BA999D2CB94F461415E49C27B8016422307364882C1A64DFEBD0EF560BFAD",
    "build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01/affected-uses.jsonl": "F680509603A3E5AD4B796AFF9B004D46DAB875D45DC39DB741FDD2C808CCE2E7",
}

KEEP_COPIES = {
    "species-package-A": "data/nomenclature/batches/attempts/M3-species-20261007-complete/adjudication.md",
    "species-local-A": "data/nomenclature/batches/attempts/M3-species-20261007-local-final/adjudication.md",
    "species-inherited-selections": "data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-inherited.md",
    "species-inherited-counter-review": "data/nomenclature/batches/attempts/M3-species-20261007-complete/counter-review.md",
    "species-final-P-analysis": "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/species-production.md",
    "species-final-P-decisions": "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/naming-decisions-final.md",
    "species-old-P-analysis": "build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02/species-production.md",
    "species-local-A-delta": "build/cli-construction/m3-four-local-closures-20261007-bq/job-04/literary-delta.json",
    "species-local-P-after": "build/cli-construction/m3-four-local-closures-20261007-bq/job-04/producer.md",
    "abilities-package-A": "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/adjudication.md",
    "abilities-inherited-P-analysis": "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/producer-inherited.md",
    "abilities-original-source-P": "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01/producer.md",
    "abilities-final-P-analysis": "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/producer-continuation.md",
    "abilities-C-item-review": "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-item-review.md",
    "abilities-C-use-review": "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-use-review.md",
    "abilities-local-A": "data/nomenclature/batches/attempts/M3-abilities-20261007-local-final/adjudication.md",
    "abilities-local-A-delta": "build/cli-construction/m3-abilities-local-producer-20261007-bn/job-01/precise-delta.json",
    "artifacts-package-A": "data/nomenclature/batches/attempts/M3-artifacts-20261007-complete/adjudication.md",
    "artifacts-original-P": "build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03/artifact-naming.md",
    "artifacts-final-P": "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03/artifact-naming.md",
    "artifacts-local-A": "data/nomenclature/batches/attempts/M3-artifacts-20261007-local-final/adjudication.md",
    "artifacts-local-form-P": "data/nomenclature/batches/attempts/M3-artifacts-20261007-local-final/producer.md",
    "artifacts-local-A-delta": "build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-01/local-delta.json",
    "artifacts-local-P-after": "build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-01/revision.md",
    "0079-package-A": "data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/adjudication.md",
    "spirit-interfaces-A": "data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/adjudication.md",
    "spirit-interfaces-A-index": "data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/adoption-index.json",
    "spirit-interfaces-use-A": "data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/use-adjudication.md",
    "consciousness-spirit-A": "data/nomenclature/batches/attempts/M3-consciousness-spirit-two-spans-20261011-final/adjudication.md",
    "consciousness-spirit-A-index": "data/nomenclature/batches/attempts/M3-consciousness-spirit-two-spans-20261011-final/adoption-index.json",
    "consciousness-spirit-use-A": "data/nomenclature/batches/attempts/M3-consciousness-spirit-two-spans-20261011-final/use-adjudication.md",
    "realms-two-roots-A": "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/adjudication.md",
    "realms-two-roots-A-index": "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/disposition-index.json",
    "realms-two-roots-C-dispositions": "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/C-decisions.json",
    "realms-two-roots-P-operations": "build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01/precise-operations.json",
    "realms-two-roots-P-projection": "build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01/successor-spec.json",
    "realms-two-roots-P-affected-uses": "build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01/affected-uses.jsonl",
}

TARGET_PACKAGES = {"species", "abilities", "artifacts", "0079"}
EXPECTED_PACKAGE_COUNTS = {"species": 106, "abilities": 171, "artifacts": 316, "0079": 94}
EXPECTED_GAP_COUNTS = {"species": 99, "abilities": 167, "artifacts": 282}

INPUTS: dict[str, dict[str, Any]] = {}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_text(text: str) -> str:
    return sha_bytes(text.encode("utf-8"))


def digest(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def register_input(rel: str, expected: str | None = None, role: str = "locked input") -> Path:
    path = REPO / rel
    if not path.is_file():
        raise FileNotFoundError(path)
    actual = digest(path)
    if expected and actual != expected.upper():
        raise ValueError(f"input hash mismatch: {rel}: expected {expected}, got {actual}")
    previous = INPUTS.get(rel)
    if previous and previous["sha256"] != actual:
        raise ValueError(f"inconsistent repeated input lock: {rel}")
    INPUTS[rel] = {"path": rel.replace("\\", "/"), "sha256": actual, "bytes": path.stat().st_size, "role": role}
    return path


def register_ed(rel: str) -> Path:
    expected = ED_LOCKS.get(rel)
    full = ED / rel
    if not full.is_file():
        raise FileNotFoundError(full)
    actual = digest(full)
    if expected and actual != expected.upper():
        raise ValueError(f"ED lock mismatch: {rel}: expected {expected}, got {actual}")
    rp = full.relative_to(REPO).as_posix()
    INPUTS[rp] = {"path": rp, "sha256": actual, "bytes": full.stat().st_size, "role": "frozen ED v7 candidate input"}
    return full


def safe_output(rel: str) -> Path:
    p = OUT / rel
    p.resolve().relative_to(OUT.resolve())
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def write_bytes(rel: str, data: bytes) -> Path:
    p = safe_output(rel)
    p.write_bytes(data)
    return p


def write_json(rel: str, obj: Any) -> Path:
    data = (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    return write_bytes(rel, data)


def write_jsonl(rel: str, rows: list[dict[str, Any]]) -> Path:
    payload = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for row in rows)
    return write_bytes(rel, payload.encode("utf-8"))


def write_tsv(rel: str, fields: list[str], rows: list[dict[str, Any]]) -> Path:
    p = safe_output(rel)
    with p.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return p


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line]


def register_source_locks() -> None:
    for rel, expected in SOURCE_LOCKS.items():
        register_input(rel, expected, "locked M3 P/C/A or exact overlay source")


def keep_source_payloads() -> dict[str, str]:
    copied: dict[str, str] = {}
    for alias, rel in KEEP_COPIES.items():
        src = REPO / rel
        expected = SOURCE_LOCKS[rel]
        register_input(rel, expected, "copied P/C/A payload")
        dest_rel = f"candidate/source-payloads/{alias}/{src.name}"
        write_bytes(dest_rel, src.read_bytes())
        copied[alias] = dest_rel
    return copied


def apply_late_shared_root_carriers(spirit_idx: dict[str, Any], conscience_idx: dict[str, Any]) -> list[dict[str, Any]]:
    """Apply the two late shared-root A chains to exact, job-local P carrier copies."""
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for operation in spirit_idx["operations"]:
        p = operation["exact_P_operation"]
        groups[p["source_path"]].append({
            "stream": "spirit-shared-root",
            "A_path": KEEP_COPIES["spirit-interfaces-A"],
            "A_sha256": SOURCE_LOCKS[KEEP_COPIES["spirit-interfaces-A"]],
            "A_operation_id": operation["op_id"],
            "P_operation": p,
            "old_key": "old",
            "new_key": "new",
            "start_key": "span_start_utf8_byte_0based",
            "end_key": "span_end_utf8_byte_0based",
        })
    for operation in conscience_idx["adopted_operations"]:
        p = operation["producer_operation"]
        groups[p["source_path"]].append({
            "stream": "consciousness-spirit",
            "A_path": KEEP_COPIES["consciousness-spirit-A"],
            "A_sha256": SOURCE_LOCKS[KEEP_COPIES["consciousness-spirit-A"]],
            "A_operation_id": operation["op_id"],
            "P_operation": p,
            "old_key": "old_english",
            "new_key": "new_english",
            "start_key": "old_english_span_start_utf8_byte_0based",
            "end_key": "old_english_span_end_utf8_byte_0based",
        })

    records: list[dict[str, Any]] = []
    for source_rel, operations in groups.items():
        expected_source_hashes = {op["P_operation"]["source_sha256"] for op in operations}
        if len(expected_source_hashes) != 1:
            raise ValueError(f"conflicting locked P source hashes for shared carrier: {source_rel}")
        expected_hash = next(iter(expected_source_hashes))
        src = register_input(source_rel, expected_hash, "exact P source for late shared-root A carrier application")
        original = src.read_bytes()
        lines = original.splitlines()
        spans: list[tuple[int, int, bytes, bytes, dict[str, Any]]] = []
        for spec in operations:
            p = spec["P_operation"]
            line_number = int(p["line_1based"])
            if line_number < 1 or line_number > len(lines):
                raise ValueError(f"shared-root source line out of range: {source_rel}:{line_number}")
            line = lines[line_number - 1]
            line_hash = sha_bytes(line)
            if line_hash != p["source_line_sha256_utf8_no_eol"] or line.decode("utf-8") != p["source_line_exact"]:
                raise ValueError(f"shared-root exact source line mismatch: {source_rel}:{line_number}")
            start, end = int(p[spec["start_key"]]), int(p[spec["end_key"]])
            old = p[spec["old_key"]].encode("utf-8")
            new = p[spec["new_key"]].encode("utf-8")
            if start < 0 or end < start or original[start:end] != old:
                raise ValueError(f"shared-root exact byte span mismatch: {source_rel}:{line_number}:{spec['A_operation_id']}")
            if original.count(b"\n", 0, start) + 1 != line_number or original.count(b"\n", 0, end) + 1 not in (line_number, line_number + 1):
                raise ValueError(f"shared-root byte span is outside its locked source line: {source_rel}:{line_number}")
            spans.append((start, end, old, new, spec))
        spans.sort(key=lambda x: x[0])
        if any(spans[i][1] > spans[i + 1][0] for i in range(len(spans) - 1)):
            raise ValueError(f"overlapping late shared-root spans in {source_rel}")
        after = bytearray(original)
        for start, end, old, new, _spec in reversed(spans):
            if after[start:end] != old:
                raise ValueError(f"shared-root span changed before local application: {source_rel}:{start}")
            after[start:end] = new
        stream_names = sorted({op["stream"] for op in operations})
        stream_tag = "-".join(stream_names)
        source_name = Path(source_rel)
        output_name = f"{source_name.stem}-{expected_hash[:10].lower()}{source_name.suffix}"
        output_rel = f"candidate/source-payloads/{stream_tag}-after-A/{output_name}"
        write_bytes(output_rel, bytes(after))
        for start, end, old, new, spec in spans:
            records.append({
                "stream": spec["stream"],
                "record_type": "exact-A-after-carrier-span-applied",
                "A_path": spec["A_path"],
                "A_sha256": spec["A_sha256"],
                "A_operation_id": spec["A_operation_id"],
                "P_source_path": source_rel,
                "P_source_sha256": expected_hash,
                "P_line_1based": spec["P_operation"]["line_1based"],
                "P_line_sha256_utf8_no_eol": spec["P_operation"]["source_line_sha256_utf8_no_eol"],
                "span_start_utf8_byte_0based": start,
                "span_end_utf8_byte_0based": end,
                "old_after_source": old.decode("utf-8"),
                "new_after_A": new.decode("utf-8"),
                "materialized_source_payload": output_rel,
            })
    return records


def source_line(rel: str, line_value: str, item_id: str, expected_value: str) -> tuple[str, int | str | None]:
    path = REPO / rel
    raw = path.read_text(encoding="utf-8-sig").splitlines()
    try:
        n = int(line_value)
    except (TypeError, ValueError):
        # JSONL locators in this route use 1-based source lines. If a future
        # source names an operation instead, keep the exact source record.
        if path.suffix == ".json":
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            matches = [
                (i, op) for i, op in enumerate(data.get("operations", []))
                if op.get("selector", {}).get("item_id") == item_id
                and op.get("field") == "/producer_choice"
                and op.get("new") == expected_value
            ]
            if len(matches) == 1:
                i, op = matches[0]
                return json.dumps(op, ensure_ascii=False, sort_keys=True), f"#/operations/{i}"
            if len(matches) > 1:
                raise ValueError(f"ambiguous exact producer operation for {item_id} in {rel}")
        if path.suffix == ".jsonl":
            for i, line in enumerate(raw, 1):
                try:
                    value = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if value.get("item_id") == item_id:
                    return line, i
        return "", None
    if n < 1 or n > len(raw):
        raise ValueError(f"source line outside file: {rel}:{n}")
    return raw[n - 1], n


def exact_line_hash(text: str) -> str:
    return sha_bytes(text.encode("utf-8"))


def markdown_row_cells(line: str) -> list[str]:
    if not line.startswith("|"):
        return []
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def resolve_pointer(obj: Any, pointer: str) -> tuple[Any, str | int]:
    parts = [p.replace("~1", "/").replace("~0", "~") for p in pointer.split("/")[1:]]
    if not parts:
        raise ValueError(f"empty pointer: {pointer}")
    current = obj
    for part in parts[:-1]:
        current = current[int(part)] if isinstance(current, list) else current[part]
    final: str | int = int(parts[-1]) if isinstance(current, list) else parts[-1]
    return current, final


def get_pointer(obj: Any, pointer: str) -> Any:
    parent, key = resolve_pointer(obj, pointer)
    try:
        return parent[key]
    except (KeyError, IndexError, TypeError):
        return None


def set_pointer(obj: Any, pointer: str, value: Any) -> None:
    parent, key = resolve_pointer(obj, pointer)
    if isinstance(parent, list):
        if key == len(parent):
            parent.append(value)
        else:
            parent[key] = value
    else:
        parent[key] = value


def parse_review_fields(line: str) -> dict[str, str]:
    # Preserve source clauses verbatim. This is structure extraction only;
    # it does not convert a producer's literary categories into a new judgment.
    labels = ["义", "位", "声", "形", "域", "误"]
    found: dict[str, str] = {}
    for i, label in enumerate(labels):
        marker = label + ("：" if label in line else ":")
        start = line.find(marker)
        if start < 0:
            continue
        start += len(marker)
        end = len(line)
        for next_label in labels[i + 1:]:
            for sep in (next_label + "：", next_label + ":"):
                pos = line.find(sep, start)
                if pos >= 0:
                    end = min(end, pos)
        # Markdown table pipes delimit cells, and semicolons are internal prose.
        segment = line[start:end].strip().strip("| ")
        found[label] = segment
    return found


def verify_ed_base() -> dict[str, Path]:
    result = {}
    for rel in ED_LOCKS:
        result[rel] = register_ed(rel)
    # These small ED documents are additional required projections.
    for rel in [
        "candidate/materialization/single-field-limits.tsv",
        "candidate/materialization/0079-actual-use-projection.jsonl",
        "candidate/materialization/0079-rendering-id-map.tsv",
        "candidate/materialization/0079-owner-id-map.tsv",
        "candidate/packages/0079/rendering-decisions.jsonl",
        "candidate/packages/0079/proposed-rendering-rows.jsonl",
        "candidate/packages/0079/proposed-owner-mappings.tsv",
    ]:
        result[rel] = register_ed(rel)
    return result


def main() -> None:
    expected_out = (JOB / "build" / "candidate-delivery").resolve()
    if OUT.resolve() != expected_out or expected_out.parent != (JOB / "build").resolve():
        raise ValueError(f"refusing to rebuild outside this job's candidate-delivery: {OUT}")
    ed_paths = verify_ed_base()
    register_source_locks()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)

    selections = read_tsv(ed_paths["candidate/nomenclature/english-selection-projection.tsv"])
    gaps = read_tsv(ed_paths["candidate/materialization/rendering-linkage-gaps.tsv"])
    membership = read_tsv(ed_paths["candidate/materialization/m3-package-membership.tsv"])
    effective_use_index = read_tsv(ed_paths["candidate/materialization/effective-use-source-index.tsv"])
    items = read_tsv(ed_paths["candidate/nomenclature/items.tsv"])
    forms = read_tsv(ed_paths["candidate/nomenclature/forms.tsv"])
    renderings = read_tsv(ed_paths["candidate/nomenclature/rendering-candidates.tsv"])
    terms = read_tsv(register_ed("candidate/termbase/terms.tsv"))
    enpr = read_tsv(ed_paths["candidate/materialization/english-precedent-source-bindings.tsv"])
    n2_bindings = read_tsv(ed_paths["candidate/materialization/explicit-n2-source-bindings.tsv"])

    selected = [r for r in selections if r["package"] in TARGET_PACKAGES]
    selected_by_id = {r["item_id"]: r for r in selected}
    if len(selected) != 687 or len(selected_by_id) != len(selected):
        raise ValueError(f"selected scope count/uniqueness mismatch: {len(selected)} rows, {len(selected_by_id)} ids")
    if Counter(r["package"] for r in selected) != Counter(EXPECTED_PACKAGE_COUNTS):
        raise ValueError(f"package membership mismatch: {Counter(r['package'] for r in selected)}")
    member_by_id = {r["item_id"]: r for r in membership if r["package"] in TARGET_PACKAGES}
    use_by_id = {r["item_id"]: r for r in effective_use_index if r["package"] in TARGET_PACKAGES}
    if set(member_by_id) != set(selected_by_id) or set(use_by_id) != set(selected_by_id):
        raise ValueError("ED membership or effective-use index does not exactly cover selected targets")

    # Verify every listed producer selection and adjudicator payload against its
    # exact source bytes and exact line before creating a local after-value.
    quote_by_id: dict[str, dict[str, Any]] = {}
    for row in selected:
        rel = row["source_path"].replace("\\", "/")
        src = register_input(rel, row["source_sha256"], "exact selected English P/C/A locator")
        text, actual_line = source_line(rel, row["source_line"], row["item_id"], row["english_main"])
        if not text:
            raise ValueError(f"could not resolve exact source line for {row['item_id']}: {row['source_locator']}")
        if row["english_main"].casefold() not in text.casefold():
            # A small set of structured JSON projections stores an equivalent
            # JSON-escaped value. Do not accept a line that lacks the exact value.
            try:
                decoded = json.loads(text)
            except json.JSONDecodeError:
                decoded = {}
            if row["english_main"] not in json.dumps(decoded, ensure_ascii=False):
                raise ValueError(f"selected English is absent from locked source line: {row['source_locator']}")
        a = member_by_id[row["item_id"]]
        apath = a["effective_package_A_path"].replace("\\", "/")
        register_input(apath, a["effective_package_A_sha256"], "effective M3 adjudication")
        quote_by_id[row["item_id"]] = {
            "path": rel,
            "sha256": row["source_sha256"].upper(),
            "line": actual_line,
            "locator": f"{rel}:{actual_line}" if isinstance(actual_line, int) else f"{rel}{actual_line}" if isinstance(actual_line, str) and actual_line.startswith("#/") else row["source_locator"],
            "projection_locator": row["source_locator"],
            "text": text,
            "A_id": a["effective_package_A_id"],
            "A_path": apath,
            "A_sha256": a["effective_package_A_sha256"].upper(),
        }

    # Ability C rows link back to the precise inherited P table row. Retain both
    # literal rows so no category/test is reconstructed from a name string.
    ability_lines: dict[str, dict[str, Any]] = {}
    counter_rel = "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-item-review.md"
    producer_rel = "data/nomenclature/batches/attempts/M3-abilities-20261007-complete/producer-inherited.md"
    counter_lines = (REPO / counter_rel).read_text(encoding="utf-8-sig").splitlines()
    producer_lines = (REPO / producer_rel).read_text(encoding="utf-8-sig").splitlines()
    for row in selected:
        if row["package"] != "abilities":
            continue
        c_line = quote_by_id[row["item_id"]]["text"]
        cells = markdown_row_cells(c_line)
        p_text = ""
        p_line_no: int | None = None
        if len(cells) >= 4:
            m = re.search(r"\b(\d{3,})\b", cells[3])
            if m:
                candidate_line = int(m.group(1))
                if 1 <= candidate_line <= len(producer_lines):
                    p_text, p_line_no = producer_lines[candidate_line - 1], candidate_line
        ability_lines[row["item_id"]] = {
            "counter_review_source": counter_rel,
            "counter_review_line": quote_by_id[row["item_id"]]["line"],
            "counter_review_text": c_line,
            "P_source": producer_rel if p_line_no else "",
            "P_sha256": SOURCE_LOCKS[producer_rel] if p_line_no else "",
            "P_line": p_line_no,
            "P_text": p_text,
            "P_link_checked": bool(p_text),
        }

    # Apply the one effective A main-form replacement to the local candidate
    # projection. The frozen ED row stays intact and is explicitly recorded.
    artifact_delta_rel = "build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-01/local-delta.json"
    artifact_delta = json.loads((REPO / artifact_delta_rel).read_text(encoding="utf-8"))
    overrides: dict[str, dict[str, Any]] = {}
    for op in artifact_delta["operations"]:
        iid = op.get("item_id")
        if not iid or iid not in selected_by_id:
            continue
        old_match = re.search(r"\*\*(.*?)\*\*", op.get("old", ""))
        new_match = re.search(r"\*\*(.*?)\*\*", op.get("new", ""))
        if old_match and new_match:
            base_value = selected_by_id[iid]["english_main"]
            if old_match.group(1) != base_value:
                raise ValueError(f"local A old value does not match ED for {iid}: {old_match.group(1)} != {base_value}")
            overrides[iid] = {"old": old_match.group(1), "new": new_match.group(1), "operation": op}

    gaps_target = [r for r in gaps if r["item_id"] in selected_by_id and selected_by_id[r["item_id"]]["package"] != "0079"]
    gap_counts = Counter(selected_by_id[r["item_id"]]["package"] for r in gaps_target)
    if gap_counts != Counter(EXPECTED_GAP_COUNTS) or len(gaps_target) != 548:
        raise ValueError(f"rendering-linkage gap scope mismatch: {gap_counts}")
    gap_by_id = {r["item_id"]: r for r in gaps_target}
    if len(gap_by_id) != len(gaps_target):
        raise ValueError("duplicate target linkage gaps")

    renders_by_id: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in renderings:
        if r["item_id"] in selected_by_id:
            renders_by_id[r["item_id"]].append(r)
    items_by_id = {r["item_id"]: r for r in items}
    terms_by_id = {r["term_id"]: r for r in terms}
    forms_target = [r for r in forms if r["item_id"] in selected_by_id]
    enpr_target = [r for r in enpr if r["item_id"] in selected_by_id]
    n2_target = [r for r in n2_bindings if r["item_id"] in selected_by_id]
    enpr_by_item: dict[str, list[dict[str, str]]] = defaultdict(list)
    n2_by_item: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in enpr_target:
        enpr_by_item[r["item_id"]].append(r)
    for r in n2_target:
        n2_by_item[r["item_id"]].append(r)

    # ED's prior 0079 number map is inherited as a locked allocation. This job
    # creates no REND/TERM identifiers and uses explicit local refs for new rows.
    rmap = read_tsv(ed_paths["candidate/materialization/0079-rendering-id-map.tsv"])
    omap = read_tsv(ed_paths["candidate/materialization/0079-owner-id-map.tsv"])
    rmap_by_item = {r["item_id"]: r for r in rmap}
    omap_by_item = {r["item_id"]: r for r in omap}
    if len(rmap) != 94 or len(omap) != 28:
        raise ValueError(f"0079 inherited ID maps changed: REND={len(rmap)}, TERM={len(omap)}")
    owner_rows: list[dict[str, Any]] = []
    precedent_index: list[dict[str, Any]] = []
    main_rows: list[dict[str, Any]] = []
    rendering_additions: list[dict[str, Any]] = []
    linkage_rows: list[dict[str, Any]] = []

    for row in selected:
        iid, pkg = row["item_id"], row["package"]
        quote = quote_by_id[iid]
        after = overrides.get(iid, {}).get("new", row["english_main"])
        local_ref = ""
        inherited_rend_id = ""
        if iid in gap_by_id and pkg != "0079":
            local_ref = f"LOCAL-EN-JOB02-{pkg.upper()}-{iid}"
        elif pkg == "0079":
            m = rmap_by_item[iid]
            local_ref = m["local_candidate_key"]
            inherited_rend_id = m["rendering_id"]

        effective_source = quote
        if iid in overrides:
            op = overrides[iid]["operation"]
            effective_source = {
                "path": artifact_delta_rel,
                "sha256": SOURCE_LOCKS[artifact_delta_rel],
                "line": "operations:" + str(op.get("operation_id", "")),
                "locator": f"{artifact_delta_rel}#/operations/{op.get('operation_id', '')}",
                "text": json.dumps(op, ensure_ascii=False, sort_keys=True),
                "A_id": "M3-artifacts-20261007-local-final",
                "A_path": "data/nomenclature/batches/attempts/M3-artifacts-20261007-local-final/adjudication.md",
                "A_sha256": SOURCE_LOCKS["data/nomenclature/batches/attempts/M3-artifacts-20261007-local-final/adjudication.md"],
            }

        main_rows.append({
            "item_id": iid,
            "package": pkg,
            "english_main_before_ED_local_overlay": row["english_main"],
            "english_main_after_locked_A": after,
            "local_rendering_ref": local_ref,
            "inherited_ED_rendering_id": inherited_rend_id,
            "selection_source_path": quote["path"],
            "selection_source_sha256": quote["sha256"],
            "selection_source_line": quote["line"],
            "selection_source_locator": quote["locator"],
            "selection_projection_locator": quote["projection_locator"],
            "effective_value_source_path": effective_source["path"],
            "effective_value_source_sha256": effective_source["sha256"],
            "effective_value_source_locator": effective_source["locator"],
            "effective_A_id": effective_source["A_id"],
            "effective_A_path": effective_source["A_path"],
            "effective_A_sha256": effective_source["A_sha256"],
            "package_chain_A_id": member_by_id[iid]["effective_package_A_id"],
            "package_chain_A_path": member_by_id[iid]["effective_package_A_path"],
            "package_chain_A_sha256": member_by_id[iid]["effective_package_A_sha256"],
        })

        item = items_by_id[iid]
        owner = item.get("canonical_owner_id", "")
        owner_map = omap_by_item.get(iid) if pkg == "0079" else None
        owner_rows.append({
            "item_id": iid,
            "package": pkg,
            "local_owner_ref": f"LOCAL-OWNER-ED79-{iid}" if owner_map else "",
            "current_M2_owner_id": owner,
            "current_owner_row_in_ED_terms": "true" if owner and owner in terms_by_id else "false" if owner else "",
            "inherited_0079_proposed_owner_id": owner_map["proposed_owner_id"] if owner_map else "",
            "inherited_0079_candidate_owner_id": owner_map["candidate_owner_id"] if owner_map else "",
            "owner_mapping_source_path": "candidate/materialization/0079-owner-id-map.tsv" if owner_map else "",
            "owner_mapping_source_sha256": ED_LOCKS["candidate/materialization/0079-owner-id-map.tsv"] if owner_map else "",
            "definition_or_scope": next((x["definition_or_scope"] for x in read_tsv(ed_paths["candidate/packages/0079/proposed-owner-mappings.tsv"]) if x["item_id"] == iid), "") if owner_map else "",
            "disposition": "inherit exact existing owner value" if owner else "no owner value in ED row; no identity inferred",
        })

        enpr_rows = enpr_by_item.get(iid, [])
        n2_rows = n2_by_item.get(iid, [])
        precedent_index.append({
            "item_id": iid,
            "package": pkg,
            "existing_ENPR_ids": ";".join(x["precedent_id"] for x in enpr_rows),
            "existing_ENPR_statuses": ";".join(x["status"] for x in enpr_rows),
            "existing_ENPR_row_count": str(len(enpr_rows)),
            "explicit_N2_source_ids": ";".join(sorted({x["source_id"] for x in n2_rows})),
            "explicit_N2_binding_row_count": str(len(n2_rows)),
            "M2_dossier_ids": member_by_id[iid]["m2_dossier_ids"],
            "disposition": "exact inherited links only; no new ENPR id or external claim",
        })

        exact_rows = [x for x in renders_by_id[iid] if x["english_form"] == after]
        if iid in gap_by_id:
            local_ref = f"LOCAL-EN-JOB02-{pkg.upper()}-{iid}"
            row_doc: dict[str, Any] = {
                "local_rendering_ref": local_ref,
                "item_id": iid,
                "package": pkg,
                "english_form_after": after,
                "operation": "add local rendering row; do not edit or reactivate any rejected row",
                "existing_exact_rows": [
                    {"rendering_id": x["rendering_id"], "status": x["status"], "english_form": x["english_form"]}
                    for x in exact_rows
                ],
                "selected_value_locator": effective_source["locator"],
                "selected_value_source_path": effective_source["path"],
                "selected_value_source_sha256": effective_source["sha256"],
                "selected_value_source_text": effective_source["text"],
                "effective_A_id": effective_source["A_id"],
                "effective_A_path": effective_source["A_path"],
                "effective_A_sha256": effective_source["A_sha256"],
                "current_item_owner_id": owner,
            }
            if pkg == "abilities":
                row_doc["producer_and_counter_rows"] = ability_lines[iid]
            else:
                row_doc["producer_or_adopted_analysis_fields"] = parse_review_fields(effective_source["text"])
            rendering_additions.append(row_doc)

        linkage_rows.append({
            "item_id": iid,
            "package": pkg,
            "english_main_after_locked_A": after,
            "linkage_gap_in_ED": "true" if iid in gap_by_id else "false",
            "existing_exact_rendering_ids": ";".join(x["rendering_id"] for x in exact_rows),
            "existing_exact_rendering_statuses": ";".join(x["status"] for x in exact_rows),
            "local_rendering_ref": local_ref,
            "inherited_ED_0079_rendering_id": inherited_rend_id,
            "effective_value_locator": effective_source["locator"],
        })

    # Store full existing precedent rows, forms, and owner references unchanged.
    write_tsv("candidate/nomenclature/selected-main-values.tsv", list(main_rows[0]), main_rows)
    write_jsonl("candidate/nomenclature/rendering-additions.jsonl", rendering_additions)
    write_tsv("candidate/nomenclature/rendering-linkage.tsv", list(linkage_rows[0]), linkage_rows)
    write_tsv("candidate/nomenclature/form-source-projection.tsv", list(forms_target[0]), forms_target)
    write_tsv("candidate/termbase/owner-projection.tsv", list(owner_rows[0]), owner_rows)
    write_tsv("candidate/nomenclature/precedent-item-index.tsv", list(precedent_index[0]), precedent_index)
    write_tsv("candidate/nomenclature/english-precedent-records.tsv", list(enpr_target[0]), enpr_target)
    write_tsv("candidate/nomenclature/explicit-n2-source-bindings.tsv", list(n2_target[0]), n2_target)

    # Copy full exact P/A after-value material rather than reducing it to paths.
    payload_copies = keep_source_payloads()
    write_tsv("candidate/nomenclature/0079-inherited-rendering-id-map.tsv", list(rmap[0]), rmap)
    write_tsv("candidate/termbase/0079-inherited-owner-id-map.tsv", list(omap[0]), omap)
    write_tsv("candidate/packages/0079/owner-proposals.tsv", list(read_tsv(ed_paths["candidate/packages/0079/proposed-owner-mappings.tsv"])[0]), read_tsv(ed_paths["candidate/packages/0079/proposed-owner-mappings.tsv"]))
    for rel, out_rel in [
        ("candidate/packages/0079/effective-items.jsonl", "candidate/packages/0079/effective-items-before-late-A.jsonl"),
        ("candidate/packages/0079/effective-ap-projections.jsonl", "candidate/packages/0079/effective-ap-projections-before-late-A.jsonl"),
        ("candidate/packages/0079/rendering-decisions.jsonl", "candidate/packages/0079/rendering-decisions-before-late-A.jsonl"),
        ("candidate/packages/0079/proposed-rendering-rows.jsonl", "candidate/packages/0079/proposed-rendering-rows-before-late-A.jsonl"),
    ]:
        write_bytes(out_rel, ed_paths[rel].read_bytes())

    # Filter old/current species use maps by the selected species owner set.
    species_ids = {r["item_id"] for r in selected if r["package"] == "species"}
    species_use_payload: list[dict[str, Any]] = []
    for rel in [
        "build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02/use-map.jsonl",
        "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/use-map.jsonl",
    ]:
        rows = read_jsonl(REPO / rel)
        for raw in rows:
            ids = set(raw.get("item_ids", [])) & species_ids
            if ids:
                species_use_payload.append({"source_path": rel, "source_sha256": SOURCE_LOCKS[rel], "source_record": raw})
    write_jsonl("candidate/use-payload/species-linked-use-map-records.jsonl", species_use_payload)
    # The two current package-wide supplements have no item-id field; copy each
    # intact under its locked P/A source and preserve its original scope/status.
    for alias, rel in [
        ("species-supplement-use-map.jsonl", "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/supplement-use-map.jsonl"),
        ("species-context-use-map.jsonl", "build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/context-use-map.jsonl"),
    ]:
        write_bytes(f"candidate/use-payload/{alias}", (REPO / rel).read_bytes())

    # Apply the exact final M3 realms A to a local 0079 candidate copy. Each P
    # operation is joined to its A disposition, source old/new bytes are checked,
    # and only that exact field is changed in this job's generated copy.
    realms_a_rel = "data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final/disposition-index.json"
    realms_p_rel = "build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01/precise-operations.json"
    realms_proj_rel = "build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01/successor-spec.json"
    realms_use_rel = "build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01/affected-uses.jsonl"
    realms_a = json.loads((REPO / realms_a_rel).read_text(encoding="utf-8"))
    realms_p = json.loads((REPO / realms_p_rel).read_text(encoding="utf-8"))
    realms_projection = json.loads((REPO / realms_proj_rel).read_text(encoding="utf-8"))
    realms_use_lines = (REPO / realms_use_rel).read_text(encoding="utf-8").splitlines()
    p_ops = realms_p["operations"]
    p_mirrors = realms_p["projection_addresses"]
    p_uses = [json.loads(x) for x in realms_use_lines]
    if (len(realms_a["operations"]), len(realms_a["projection_addresses"]), len(realms_a["uses"])) != (32, 25, 81):
        raise ValueError("realms A scope counts changed")
    if (len(p_ops), len(p_mirrors), len(p_uses)) != (32, 25, 81):
        raise ValueError("realms P scope counts changed")

    def pointer_index(ptr: str) -> int:
        match = re.fullmatch(r"/(?:operations|projection_addresses)/(\d+)", ptr)
        if not match:
            raise ValueError(f"unexpected realms pointer: {ptr}")
        return int(match.group(1))

    realm_after_records: list[dict[str, Any]] = []
    op_by_item: dict[str, list[dict[str, Any]]] = defaultdict(list)
    operation_source_lines: dict[str, list[str]] = {}
    operation_source_docs: dict[tuple[str, int], dict[str, Any]] = {}
    operation_source_output: dict[str, str] = {}
    applied_source_operations = 0
    json_mirror_copies: dict[str, dict[str, Any]] = {}
    text_mirror_edits: dict[str, list[tuple[int, str, str]]] = defaultdict(list)
    mirror_output_by_source: dict[str, str] = {}
    for arow in realms_a["operations"]:
        pop = p_ops[pointer_index(arow["P_pointer"])]
        if pop.get("new") is None or arow.get("new_utf8_sha256") != sha_text(pop["new"]):
            raise ValueError(f"realm P/A new-value mismatch at op {arow.get('operation')}")
        if pop.get("old") is not None and pop.get("old_utf8_sha256") != sha_text(pop["old"]):
            raise ValueError(f"realm old-value hash mismatch at op {arow.get('operation')}")
        source_rel = pop["path"]
        source = register_input(source_rel, pop["file_sha256"], "locked P source for an adjudicated canonical operation")
        if source_rel not in operation_source_lines:
            operation_source_lines[source_rel] = source.read_bytes().decode("utf-8").splitlines(keepends=True)
        line_no = int(pop["line_number"])
        if line_no < 1 or line_no > len(operation_source_lines[source_rel]):
            raise ValueError(f"realm canonical operation line outside locked P source: {source_rel}:{line_no}")
        doc_key = (source_rel, line_no)
        source_doc = operation_source_docs.get(doc_key)
        if source_doc is None:
            raw_source_line = operation_source_lines[source_rel][line_no - 1]
            source_doc = json.loads(raw_source_line.removesuffix("\n").removesuffix("\r"))
            operation_source_docs[doc_key] = source_doc
        selector = pop.get("selector", {})
        if selector.get("item_id") and source_doc.get("item_id") != selector["item_id"]:
            raise ValueError(f"realm item operation selector mismatch at {source_rel}:{line_no}")
        if selector.get("record") == "routing_manifest":
            if source_doc.get("record") != "routing_manifest":
                raise ValueError(f"realm route-manifest selector mismatch at {source_rel}:{line_no}")
            field_parts = pop["field"].split("/")
            exception_index = int(field_parts[2]) if len(field_parts) > 3 and field_parts[1] == "local_exceptions" else -1
            exceptions = source_doc.get("local_exceptions", [])
            if exception_index < 0 or exception_index >= len(exceptions) or exceptions[exception_index].get("filter_ordinal") != selector.get("filter_ordinal"):
                raise ValueError(f"realm route filter selector mismatch at {source_rel}:{line_no}")
        if selector.get("overlay_id") and source_doc.get("overlay_id") != selector["overlay_id"]:
            raise ValueError(f"realm overlay selector mismatch at {source_rel}:{line_no}")
        current_source_value = get_pointer(source_doc, pop["field"])
        if current_source_value != pop.get("old"):
            raise ValueError(f"realm P source old value mismatch at {source_rel}:{line_no} {pop['field']}")
        set_pointer(source_doc, pop["field"], pop["new"])
        applied_source_operations += 1
        item_id = pop.get("selector", {}).get("item_id")
        record = {"record_type": "canonical-operation", "A_disposition": arow["disposition"], "A_reason_ref": arow.get("A_reason_ref", ""), "A_record": arow, "P_after_operation": pop}
        realm_after_records.append(record)
        if item_id:
            op_by_item[item_id].append(pop)

    for source_rel, source_lines in operation_source_lines.items():
        changed_lines = sorted((line_no, doc) for (path, line_no), doc in operation_source_docs.items() if path == source_rel)
        for line_no, doc in changed_lines:
            original = source_lines[line_no - 1]
            eol = "\r\n" if original.endswith("\r\n") else "\n" if original.endswith("\n") else ""
            source_lines[line_no - 1] = json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + eol
        basename = Path(source_rel).name
        out_name = Path(source_rel).stem + "-after-realms-A" + Path(source_rel).suffix
        out_rel = f"candidate/packages/0079/realms-source-after-A/{out_name}"
        write_bytes(out_rel, "".join(source_lines).encode("utf-8"))
        operation_source_output[source_rel] = out_rel
    if applied_source_operations != 32:
        raise ValueError(f"not all 32 exact canonical operations landed in local P-source copies: {applied_source_operations}")
    for rec in realm_after_records:
        if rec.get("record_type") == "canonical-operation":
            rec["job_local_P_source_copy"] = operation_source_output[rec["P_after_operation"]["path"]]

    for arow in realms_a["projection_addresses"]:
        pm = p_mirrors[pointer_index(arow["P_pointer"])]
        if pm.get("of_operation") != arow.get("of_operation"):
            raise ValueError(f"realm projection mirror points to a different operation: {arow.get('projection_address')}")
        if arow.get("destination_path") != pm.get("path"):
            raise ValueError(f"realm projection A/P destination mismatch: {arow.get('projection_address')}")
        mirror_source = register_input(pm["path"], pm["file_sha256"], "exact source for an adjudicated projection mirror")
        if "new" in pm:
            if arow.get("field") != pm.get("field"):
                raise ValueError(f"realm JSON mirror field differs between A and P: {arow.get('projection_address')}")
            copy_doc = json_mirror_copies.get(pm["path"])
            if copy_doc is None:
                copy_doc = json.loads(mirror_source.read_text(encoding="utf-8-sig"))
                json_mirror_copies[pm["path"]] = copy_doc
            selector_id = pm.get("selector", {}).get("item_id")
            if not selector_id:
                op_number = int(pm["of_operation"])
                canonical = next((op for op in p_ops if int(op.get("operation", 0)) == op_number), None)
                selector_id = canonical.get("selector", {}).get("item_id") if canonical else None
            field_parts = pm["field"].split("/")
            target_record = get_pointer(copy_doc, "/item_records/" + field_parts[2]) if len(field_parts) > 2 and field_parts[1] == "item_records" else None
            if not isinstance(target_record, dict) or target_record.get("item_id") != selector_id:
                raise ValueError(f"realm JSON mirror selector does not resolve to its item: {arow.get('projection_address')}")
            current = get_pointer(copy_doc, pm["field"])
            if current != pm.get("old"):
                raise ValueError(f"realm JSON mirror old value mismatch: {arow.get('projection_address')}: {current!r}")
            set_pointer(copy_doc, pm["field"], pm["new"])
            realm_after_records.append({
                "record_type": "projection-mirror",
                "A_disposition": arow["disposition"],
                "A_rule": arow.get("rule", ""),
                "A_record": arow,
                "P_source_path": pm["path"],
                "P_source_sha256": pm["file_sha256"],
                "P_before_value": pm["old"],
                "P_after_value": pm["new"],
                "P_after_projection": pm,
            })
        else:
            after_line = pm.get("new_line")
            old_line = pm.get("old_line")
            if not isinstance(after_line, str) or not isinstance(old_line, str):
                raise ValueError(f"realm projection mirror lacks exact old/new line: {arow.get('projection_address')}")
            if pm.get("new_line_utf8_sha256", "").upper() != exact_line_hash(after_line):
                raise ValueError(f"realm projection after-line hash mismatch: {arow.get('projection_address')}")
            if pm.get("old_line_utf8_sha256", "").upper() != exact_line_hash(old_line):
                raise ValueError(f"realm projection before-line hash mismatch: {arow.get('projection_address')}")
            line_no = int(pm["line_number"])
            if arow.get("line_number") != line_no:
                raise ValueError(f"realm projection A/P line number mismatch: {arow.get('projection_address')}")
            source_lines = mirror_source.read_text(encoding="utf-8-sig").splitlines()
            if line_no < 1 or line_no > len(source_lines) or source_lines[line_no - 1] != old_line:
                raise ValueError(f"realm projection source row does not match the locked old line: {arow.get('projection_address')}")
            text_mirror_edits[pm["path"]].append((line_no, old_line, after_line))
            realm_after_records.append({
                "record_type": "projection-mirror",
                "A_disposition": arow["disposition"],
                "A_rule": arow.get("rule", ""),
                "A_record": arow,
                "P_source_path": pm["path"],
                "P_source_sha256": pm["file_sha256"],
                "P_line_number": line_no,
                "P_before_line": old_line,
                "P_after_line": after_line,
                "P_after_line_sha256": exact_line_hash(after_line),
                "P_after_projection": pm,
            })

    for source_rel, doc in json_mirror_copies.items():
        stem = Path(source_rel).stem
        out_rel = f"candidate/packages/0079/projection-mirrors/{stem}-after-realms-A.json"
        write_json(out_rel, doc)
        mirror_output_by_source[source_rel] = out_rel
    for source_rel, edits in text_mirror_edits.items():
        source = register_input(source_rel)
        raw_lines = source.read_bytes().decode("utf-8").splitlines(keepends=True)
        for line_no, old_line, new_line in edits:
            old_with_eol = raw_lines[line_no - 1]
            if old_with_eol.removesuffix("\n").removesuffix("\r") != old_line:
                raise ValueError(f"realm local mirror source changed before copy: {source_rel}:{line_no}")
            eol = "\r\n" if old_with_eol.endswith("\r\n") else "\n" if old_with_eol.endswith("\n") else ""
            raw_lines[line_no - 1] = new_line + eol
        stem = Path(source_rel).stem
        suffix = Path(source_rel).suffix
        out_rel = f"candidate/packages/0079/projection-mirrors/{stem}-after-realms-A{suffix}"
        write_bytes(out_rel, "".join(raw_lines).encode("utf-8"))
        mirror_output_by_source[source_rel] = out_rel
    for rec in realm_after_records:
        if rec.get("record_type") == "projection-mirror":
            rec["job_local_projection_copy"] = mirror_output_by_source[rec["P_source_path"]]

    actual_use_base = read_jsonl(ed_paths["candidate/materialization/0079-actual-use-projection.jsonl"])
    actual_use_by_index = {(int(r["source_record_index"]), r["item_id"]): r for r in actual_use_base}
    if len(actual_use_base) != 9666 or len(actual_use_by_index) != 9666:
        raise ValueError("0079 actual-use projection is not 9,666 unique records")

    use_after_by_source: dict[tuple[int, str], dict[str, Any]] = {}
    overlay_use_after_by_index: dict[tuple[int, str], dict[str, Any]] = {}
    route_reason_after: list[dict[str, Any]] = []
    for arow in realms_a["uses"]:
        line_no = int(arow["P_jsonl_line"])
        if line_no < 1 or line_no > len(p_uses):
            raise ValueError(f"realm use pointer out of range: {line_no}")
        raw_line = realms_use_lines[line_no - 1]
        puse = p_uses[line_no - 1]
        if exact_line_hash(raw_line) != arow["P_record_utf8_sha256"].upper():
            raise ValueError(f"realm P use-record lock mismatch at JSONL line {line_no}")
        base_assignment = puse.get("base_assignment")
        if base_assignment:
            base_line = int(base_assignment.get("line_number", 0))
            key = (base_line, puse.get("item_id", ""))
            if not base_line or not key[1] or key in use_after_by_source:
                raise ValueError(f"realm base-use join key invalid/duplicate: {key}")
            merged = {
                "record_type": "actual-use-after",
                "A_disposition": arow["disposition"],
                "A_limits": arow.get("limits", ""),
                "A_reason_ref": arow.get("A_reason_ref", ""),
                "A_record": arow,
                "P_after_use": puse,
                "P_after_use_line_sha256": exact_line_hash(raw_line),
                "base_source_record_index": base_line,
                "item_id": puse.get("item_id"),
                "anchor": puse.get("anchor"),
                "surface": base_assignment.get("surface", ""),
                "english_after": puse.get("new_selected_name"),
                "english_unit_after": puse.get("english_unit"),
                "preserve_conditions": puse.get("preserve"),
            }
            use_after_by_source[key] = merged
            realm_after_records.append(merged)
        elif puse.get("record") == "literary_use_overlay":
            targets = puse.get("target_item_ids", [])
            span = tuple(puse.get("source_span", []))
            matches = [
                r for r in actual_use_base
                if r.get("item_id") in targets
                and r.get("exact_use_record", {}).get("source_anchor") == puse.get("source_anchor")
                and (r.get("exact_use_record", {}).get("span_start"), r.get("exact_use_record", {}).get("span_end")) == span
                and r.get("exact_use_record", {}).get("surface") == puse.get("source_surface")
            ]
            if len(matches) != 1:
                raise ValueError(f"realm literary-use overlay does not resolve to one exact current use: {arow.get('selector')}: {len(matches)}")
            base = matches[0]
            key = (int(base["source_record_index"]), base["item_id"])
            if key in overlay_use_after_by_index:
                raise ValueError(f"duplicate realm literary-use overlay join: {key}")
            merged = {
                "record_type": "actual-use-overlay-after",
                "A_disposition": arow["disposition"],
                "A_limits": arow.get("limits", ""),
                "A_reason_ref": arow.get("A_reason_ref", ""),
                "A_record": arow,
                "P_after_use": puse,
                "P_after_use_line_sha256": exact_line_hash(raw_line),
                "base_source_record_index": key[0],
                "item_id": key[1],
                "anchor": puse["source_anchor"],
                "surface": puse["source_surface"],
                "english_after": None,
                "english_unit_after": puse.get("english_unit"),
                "preserve_conditions": puse.get("preserve", []),
                "effective_base_use_record": base,
            }
            overlay_use_after_by_index[key] = merged
            realm_after_records.append(merged)
        elif puse.get("base_route"):
            # A explicitly changes the inherited route's reason while retaining
            # the route/ordinal. No English unit is stated for these eight rows.
            merged = {
                "record_type": "inherited-route-reason-after",
            "A_disposition": arow["disposition"],
            "A_limits": arow.get("limits", ""),
            "A_reason_ref": arow.get("A_reason_ref", ""),
            "A_record": arow,
            "P_after_use": puse,
            "P_after_use_line_sha256": exact_line_hash(raw_line),
                "base_route_after": puse["base_route"],
                "reason_after": puse.get("reason"),
                "english_route_disposition": "inherit exact route and ordinal; P/A state no English-unit replacement",
            }
            route_reason_after.append(merged)
            realm_after_records.append(merged)
        else:
            raise ValueError(f"unclassified realms A use record: {arow.get('selector')}")

    # Materialize the exact 20 item-field operations into copies of ED's 94-item and
    # AP projections. Values masked in ED are checked against their old-value
    # digest before they are inserted; unrelated masks remain unchanged.
    base_items_79 = read_jsonl(ed_paths["candidate/packages/0079/effective-items.jsonl"])
    base_ap_79 = read_jsonl(ed_paths["candidate/packages/0079/effective-ap-projections.jsonl"])
    if len(base_items_79) != 94 or len(base_ap_79) != 94:
        raise ValueError("0079 effective projection row count changed")
    item_rows = {x["item_id"]: json.loads(json.dumps(x, ensure_ascii=False)) for x in base_items_79}
    ap_rows = {x["item_id"]: json.loads(json.dumps(x, ensure_ascii=False)) for x in base_ap_79}
    applied_by_item: dict[str, list[dict[str, Any]]] = defaultdict(list)
    retained_form_values_applied: list[dict[str, Any]] = []
    for arow in realms_a["operations"]:
        pop = p_ops[pointer_index(arow["P_pointer"])]
        iid = pop.get("selector", {}).get("item_id")
        if iid not in item_rows:
            continue
        pointer = pop["field"]
        current = get_pointer(item_rows[iid]["current_literary_record"], pointer)
        cleared_masks: list[str] = []
        if current == pop.get("new"):
            pass
        elif current is not None:
            if current != pop.get("old"):
                raise ValueError(f"realm old/current conflict for {iid} {pointer}: {current!r}")
            set_pointer(item_rows[iid]["current_literary_record"], pointer, pop["new"])
        else:
            old_hash = sha_text(pop.get("old", ""))
            if pointer == "/producer_choice":
                rendering = item_rows[iid].get("current_rendering_decision", {})
                ap_reference = ap_rows.get(iid, {}).get("ap_baseline_projection_reference", {})
                held_hashes = [
                    value.upper() for value in [
                        rendering.get("held_BA_english_form_sha256"),
                        ap_reference.get("selected_english_sha256"),
                    ] if value
                ]
                if held_hashes and any(value != old_hash for value in held_hashes):
                    raise ValueError(f"realm producer-choice held-value witness conflicts for {iid}: {held_hashes}")
            set_pointer(item_rows[iid]["current_literary_record"], pointer, pop["new"])
        mask_field = None
        if pointer == "/producer_choice":
            mask_field = "producer_choice"
        elif pointer == "/use_policy":
            mask_field = "use_policy"
        elif pointer == "/n3_local_function":
            mask_field = "n3_local_function"
        else:
            form_match = re.fullmatch(r"/current_forms/(\d+)/producer_choice", pointer)
            if form_match:
                form_index = int(form_match.group(1))
                forms_now = item_rows[iid]["current_literary_record"].get("current_forms", [])
                if form_index >= len(forms_now):
                    raise ValueError(f"realm form index out of range for {iid}: {pointer}")
                mask_field = f"current_forms[{forms_now[form_index].get('form_id', '')}]"
        if mask_field:
            masks = item_rows[iid].get("pending_field_masks", [])
            cleared_masks = [m.get("field", "") for m in masks if m.get("field") == mask_field]
            if cleared_masks:
                item_rows[iid]["pending_field_masks"] = [m for m in masks if m.get("field") != mask_field]
        applied = {"operation": pop.get("operation"), "field": pointer, "old": pop.get("old"), "new": pop.get("new"), "A_disposition": arow["disposition"], "A_reason_ref": arow.get("A_reason_ref", "")}
        if cleared_masks:
            applied["cleared_superseded_pending_field_masks"] = cleared_masks
        applied_by_item[iid].append(applied)

        if pointer == "/producer_choice":
            rendering = item_rows[iid].get("current_rendering_decision")
            if isinstance(rendering, dict):
                rendering["english_form"] = pop["new"]
                rendering["status"] = "unaccepted local A after value; no global rendering ID assigned"

        if iid in ap_rows:
            ap_rec = ap_rows[iid]
            cur_ap = ap_rec.get("current_literary_record")
            if cur_ap is not None:
                ap_current = get_pointer(cur_ap, pointer)
                if ap_current == pop.get("old"):
                    set_pointer(cur_ap, pointer, pop["new"])
                elif ap_current not in (None, pop.get("new")):
                    raise ValueError(f"realm AP projection conflict for {iid} {pointer}: {ap_current!r}")
                elif ap_current is None:
                    set_pointer(cur_ap, pointer, pop["new"])
            if pointer == "/producer_choice":
                ap_rec["selected_english"] = pop["new"]
                if isinstance(ap_rec.get("A_rendering_decision"), dict):
                    ap_rec["A_rendering_decision"]["selected_english"] = pop["new"]
                    ap_rec["A_rendering_decision"]["status"] = "unaccepted local A after value; no global rendering ID assigned"
            ap_rec.setdefault("applied_local_A_after_values", []).append(applied)

    for arow in realms_a["uses"]:
        retained = arow.get("retain")
        if not retained or not retained.get("form_id"):
            continue
        item_id = retained["selector"]["item_id"]
        form_id = retained["form_id"]
        item_record = item_rows[item_id]["current_literary_record"]
        matches = [i for i, form in enumerate(item_record.get("current_forms", [])) if form.get("form_id") == form_id]
        if len(matches) != 1:
            raise ValueError(f"A-retained FORM value does not resolve to one current item form: {item_id} {form_id}")
        pointer = retained["field"]
        current = get_pointer(item_record, pointer)
        if current not in (None, retained["value"]):
            raise ValueError(f"A-retained FORM value conflicts with current value: {form_id} {current!r}")
        set_pointer(item_record, pointer, retained["value"])
        mask_field = f"current_forms[{form_id}]"
        masks = item_rows[item_id].get("pending_field_masks", [])
        cleared = [m.get("field", "") for m in masks if m.get("field") == mask_field]
        if cleared:
            item_rows[item_id]["pending_field_masks"] = [m for m in masks if m.get("field") != mask_field]
        source_rel = retained["source_path"]
        source = register_input(source_rel, retained["source_sha256"], "exact source for an A-retained FORM value")
        p_text, p_line = source_line(source_rel, str(retained["source_line"]), item_id, retained["value"])
        if retained["value"] not in p_text:
            raise ValueError(f"A-retained FORM value is absent from its exact P source line: {form_id}")
        applied = {
            "record_type": "inherited-form-after-value",
            "form_id": form_id,
            "field": pointer,
            "english_after_as_written": retained["value"],
            "A_disposition": arow["disposition"],
            "A_record": arow,
            "P_source_path": source_rel,
            "P_source_sha256": digest(source),
            "P_source_line": p_line,
            "P_source_text": p_text,
        }
        if cleared:
            applied["cleared_superseded_pending_field_masks"] = cleared
        if item_id in ap_rows and ap_rows[item_id].get("current_literary_record") is not None:
            ap_record = ap_rows[item_id]["current_literary_record"]
            ap_form_matches = [i for i, form in enumerate(ap_record.get("current_forms", [])) if form.get("form_id") == form_id]
            if len(ap_form_matches) != 1:
                raise ValueError(f"A-retained FORM value does not resolve to one AP projection form: {item_id} {form_id}")
            set_pointer(ap_record, pointer, retained["value"])
        retained_form_values_applied.append(applied)

    if sum(len(v) for v in applied_by_item.values()) != 20:
        raise ValueError(f"not all 20 late-A item-field operations landed in the local copy: {sum(map(len, applied_by_item.values()))}")
    if len(retained_form_values_applied) != 2:
        raise ValueError(f"late A did not preserve both explicit inherited FORM values: {len(retained_form_values_applied)}")
    write_jsonl("candidate/packages/0079/effective-items-after-realms-A.jsonl", [item_rows[x["item_id"]] for x in base_items_79])
    write_jsonl("candidate/packages/0079/effective-ap-projections-after-realms-A.jsonl", [ap_rows[x["item_id"]] for x in base_ap_79])

    # Join and apply the 81 exact use after-values to a full local 9,666-use
    # projection, preserving every source context and reader-status field.
    full_use_after: list[dict[str, Any]] = []
    joined_base_uses: set[tuple[int, str]] = set()
    joined_overlay_uses: set[tuple[int, str]] = set()
    for raw in actual_use_base:
        outrow = json.loads(json.dumps(raw, ensure_ascii=False))
        key = (int(raw["source_record_index"]), raw["item_id"])
        late = use_after_by_source.get(key)
        if late:
            if late["english_after"] is not None:
                outrow["selected_english_main"] = late["english_after"]
            joined_base_uses.add(key)
        overlay = overlay_use_after_by_index.get(key)
        if overlay:
            joined_overlay_uses.add(key)
        full_use_after.append(outrow)
    if joined_base_uses != set(use_after_by_source):
        missing = sorted(set(use_after_by_source) - joined_base_uses)
        raise ValueError(f"late-A base-use joins incomplete: {len(joined_base_uses)}/{len(use_after_by_source)}, missing={missing[:5]}")
    if joined_overlay_uses != set(overlay_use_after_by_index):
        missing = sorted(set(overlay_use_after_by_index) - joined_overlay_uses)
        raise ValueError(f"late-A overlay-use joins incomplete: {len(joined_overlay_uses)}/{len(overlay_use_after_by_index)}, missing={missing[:5]}")
    if (len(use_after_by_source), len(overlay_use_after_by_index), len(route_reason_after)) != (69, 4, 8):
        raise ValueError(f"realm A use classes changed: {len(use_after_by_source)}/{len(overlay_use_after_by_index)}/{len(route_reason_after)}")
    write_jsonl("candidate/packages/0079/actual-use-after-realms-A.jsonl", full_use_after)

    # This file retains the exact local adjudications as machine-readable source
    # after-values. It is a candidate supplement, not a receipt or acceptance.
    write_jsonl("candidate/materialization/realms-A-after-operations-mirrors-uses.jsonl", realm_after_records)

    # Preserve the species and abilities local-A actual after-values as their
    # exact locked operations, including their item/form-specific limits.
    species_delta = json.loads((REPO / "build/cli-construction/m3-four-local-closures-20261007-bq/job-04/literary-delta.json").read_text(encoding="utf-8"))
    abilities_delta = json.loads((REPO / "build/cli-construction/m3-abilities-local-producer-20261007-bn/job-01/precise-delta.json").read_text(encoding="utf-8"))
    artifacts_delta = artifact_delta
    local_after: list[dict[str, Any]] = []
    for change in species_delta.get("changes", []):
        local_after.append({"stream": "species", "record_type": "exact-local-A-change", "A_path": KEEP_COPIES["species-local-A"], "A_sha256": SOURCE_LOCKS[KEEP_COPIES["species-local-A"]], "P_delta_path": "build/cli-construction/m3-four-local-closures-20261007-bq/job-04/literary-delta.json", "P_delta_sha256": SOURCE_LOCKS["build/cli-construction/m3-four-local-closures-20261007-bq/job-04/literary-delta.json"], "payload": change})
    for use in species_delta.get("usage_bindings", []):
        local_after.append({"stream": "species", "record_type": "actual-use-after", "A_path": KEEP_COPIES["species-local-A"], "A_sha256": SOURCE_LOCKS[KEEP_COPIES["species-local-A"]], "payload": use})
    for op in abilities_delta.get("operations", []):
        local_after.append({"stream": "abilities", "record_type": "exact-local-A-change", "A_path": KEEP_COPIES["abilities-local-A"], "A_sha256": SOURCE_LOCKS[KEEP_COPIES["abilities-local-A"]], "P_delta_path": "build/cli-construction/m3-abilities-local-producer-20261007-bn/job-01/precise-delta.json", "P_delta_sha256": SOURCE_LOCKS["build/cli-construction/m3-abilities-local-producer-20261007-bn/job-01/precise-delta.json"], "payload": op})
    for use in abilities_delta.get("uses", []):
        local_after.append({"stream": "abilities", "record_type": "actual-use-after", "A_path": KEEP_COPIES["abilities-local-A"], "A_sha256": SOURCE_LOCKS[KEEP_COPIES["abilities-local-A"]], "payload": use})
    for op in artifacts_delta.get("operations", []):
        local_after.append({"stream": "artifacts", "record_type": "exact-local-A-change", "A_path": KEEP_COPIES["artifacts-local-A"], "A_sha256": SOURCE_LOCKS[KEEP_COPIES["artifacts-local-A"]], "P_delta_path": "build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-01/local-delta.json", "P_delta_sha256": SOURCE_LOCKS["build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-01/local-delta.json"], "payload": op})
    spirit_idx = json.loads((REPO / "data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/adoption-index.json").read_text(encoding="utf-8"))
    spirit_use_path = REPO / KEEP_COPIES["spirit-interfaces-use-A"]
    spirit_use_lines = spirit_use_path.read_text(encoding="utf-8-sig").splitlines()
    for op in spirit_idx["operations"]:
        p_operation = op["exact_P_operation"]
        chapters = re.findall(r"(\d{3,4}):", p_operation.get("zh_anchor_windows", ""))
        a_lines = [
            {"line": n, "text": line}
            for n, line in enumerate(spirit_use_lines, 1)
            if line.startswith("|") and any(re.search(r"\b" + chapter + r"P", line) for chapter in chapters)
        ]
        if not a_lines:
            raise ValueError(f"spirit-interface exact after operation has no attached A use limits: {op.get('op_id')}")
        local_after.append({"stream": "spirit-shared-root", "record_type": "adopted-exact-after-operation", "A_path": KEEP_COPIES["spirit-interfaces-A"], "A_sha256": SOURCE_LOCKS[KEEP_COPIES["spirit-interfaces-A"]], "A_disposition": op.get("A_disposition"), "A_use_adjudication_path": KEEP_COPIES["spirit-interfaces-use-A"], "A_use_adjudication_sha256": SOURCE_LOCKS[KEEP_COPIES["spirit-interfaces-use-A"]], "A_use_adjudication_lines": a_lines, "payload": op})
    for inherited in spirit_idx["inheritance"]:
        local_after.append({"stream": "spirit-shared-root", "record_type": "bounded-exact-inheritance", "A_path": KEEP_COPIES["spirit-interfaces-A"], "A_sha256": SOURCE_LOCKS[KEEP_COPIES["spirit-interfaces-A"]], "A_disposition": inherited.get("A_disposition"), "payload": inherited})
    conscience_idx = json.loads((REPO / "data/nomenclature/batches/attempts/M3-consciousness-spirit-two-spans-20261011-final/adoption-index.json").read_text(encoding="utf-8"))
    conscience_use_path = REPO / KEEP_COPIES["consciousness-spirit-use-A"]
    conscience_use_lines = conscience_use_path.read_text(encoding="utf-8-sig").splitlines()
    conscience_A_lines: dict[str, dict[str, Any]] = {}
    for use in conscience_idx["use_dispositions"]:
        uid = use["id"]
        matches = [(n, line) for n, line in enumerate(conscience_use_lines, 1) if re.match(r"^\|\s*" + re.escape(uid) + r"[；;]", line)]
        if len(matches) != 1:
            raise ValueError(f"consciousness-spirit A use disposition lacks one exact readable A row: {uid}")
        conscience_A_lines[uid] = {"line": matches[0][0], "text": matches[0][1]}
    for op in conscience_idx["adopted_operations"]:
        use_ids = op.get("producer_operation", {}).get("use_review_ids", [])
        local_after.append({"stream": "consciousness-spirit", "record_type": "adopted-exact-after-operation", "A_path": KEEP_COPIES["consciousness-spirit-A"], "A_sha256": SOURCE_LOCKS[KEEP_COPIES["consciousness-spirit-A"]], "A_disposition": op.get("disposition"), "A_use_adjudication_path": KEEP_COPIES["consciousness-spirit-use-A"], "A_use_adjudication_sha256": SOURCE_LOCKS[KEEP_COPIES["consciousness-spirit-use-A"]], "A_use_adjudication_lines": [{"use_id": uid, **conscience_A_lines[uid]} for uid in use_ids], "payload": op})
    for use in conscience_idx["use_dispositions"]:
        uid = use["id"]
        local_after.append({"stream": "consciousness-spirit", "record_type": "bounded-use-disposition", "A_path": KEEP_COPIES["consciousness-spirit-A"], "A_sha256": SOURCE_LOCKS[KEEP_COPIES["consciousness-spirit-A"]], "A_use_adjudication_path": KEEP_COPIES["consciousness-spirit-use-A"], "A_use_adjudication_sha256": SOURCE_LOCKS[KEEP_COPIES["consciousness-spirit-use-A"]], "A_use_adjudication_line": conscience_A_lines[uid], "payload": use})
    local_after.extend(apply_late_shared_root_carriers(spirit_idx, conscience_idx))
    local_after.extend(realm_after_records)

    # Materialize only form values that are explicit in the locked P/A after
    # chain. Existing FORM IDs are references from ED, never allocated here.
    form_rows_by_id = {r["form_id"]: r for r in forms_target}
    form_after_records: list[dict[str, Any]] = []
    for arow in realms_a["operations"]:
        pop = p_ops[pointer_index(arow["P_pointer"])]
        match = re.fullmatch(r"/current_forms/(\d+)/producer_choice", pop.get("field", ""))
        if not match:
            continue
        item_id = pop["selector"]["item_id"]
        form_index = int(match.group(1))
        form_id = item_rows[item_id]["current_literary_record"]["current_forms"][form_index]["form_id"]
        form = form_rows_by_id.get(form_id)
        if not form or form["item_id"] != item_id:
            raise ValueError(f"realm form operation has no exact existing FORM row: {item_id} {form_id}")
        form_after_records.append({
            "local_form_after_ref": f"LOCAL-FORM-JOB02-{form_id}",
            "form_id": form_id,
            "item_id": item_id,
            "zh_form": form["zh_form"],
            "english_after_as_written": pop["new"],
            "disposition": "exact locked local A after-value; no global FORM allocation",
            "P_source_path": pop["path"],
            "P_source_sha256": pop["file_sha256"],
            "P_source_line": pop["line_number"],
            "P_field": pop["field"],
            "P_after_operation": pop,
            "A_path": KEEP_COPIES["realms-two-roots-A"],
            "A_sha256": SOURCE_LOCKS[KEEP_COPIES["realms-two-roots-A"]],
            "A_disposition": arow["disposition"],
        })

    for arow in realms_a["uses"]:
        retained = arow.get("retain")
        if not retained or not retained.get("form_id"):
            continue
        form_id = retained["form_id"]
        form = form_rows_by_id.get(form_id)
        if not form or form["item_id"] != retained.get("selector", {}).get("item_id"):
            raise ValueError(f"realm inherited form retention has no exact FORM row: {form_id}")
        source_rel = retained["source_path"]
        source = register_input(source_rel, retained["source_sha256"], "exact source for an A-retained FORM value")
        source_line_text, source_line_no = source_line(source_rel, str(retained["source_line"]), retained["selector"]["item_id"], retained["value"])
        if retained["value"] not in source_line_text:
            raise ValueError(f"retained FORM value is absent from its exact P source line: {form_id}")
        form_after_records.append({
            "local_form_after_ref": f"LOCAL-FORM-JOB02-{form_id}",
            "form_id": form_id,
            "item_id": form["item_id"],
            "zh_form": form["zh_form"],
            "english_after_as_written": retained["value"],
            "disposition": "inherit exact existing form value explicitly retained by the locked A",
            "P_source_path": source_rel,
            "P_source_sha256": digest(source),
            "P_source_line": source_line_no,
            "P_source_text": source_line_text,
            "P_retained_value_record": retained,
            "A_path": KEEP_COPIES["realms-two-roots-A"],
            "A_sha256": SOURCE_LOCKS[KEEP_COPIES["realms-two-roots-A"]],
            "A_disposition": arow["disposition"],
        })

    for change in species_delta.get("changes", []):
        if "form" not in change.get("id", "").casefold():
            continue
        row_text = change.get("new_exact", "")
        cells = markdown_row_cells(row_text)
        number = re.match(r"\s*(\d{6})\s+(.+?)\s*$", cells[0]) if len(cells) >= 2 else None
        if not number:
            raise ValueError(f"species local FORM after-value is not a precise row: {change.get('id')}")
        form_id = "FORM-" + number.group(1)
        form = form_rows_by_id.get(form_id)
        if not form or form["zh_form"] != number.group(2).strip():
            raise ValueError(f"species local FORM row does not match ED's exact form identity: {form_id}")
        target = change.get("target", {})
        source_rel = target.get("path", "")
        source = register_input(source_rel, target.get("sha256"), "exact P form row for a species local A after-value")
        p_line_text, p_line_no = source_line(source_rel, str(target.get("line", "")), form["item_id"], cells[1])
        if change.get("old_exact") not in p_line_text:
            raise ValueError(f"species local FORM delta old row differs from the exact P target line: {form_id}")
        form_after_records.append({
            "local_form_after_ref": f"LOCAL-FORM-JOB02-{form_id}",
            "form_id": form_id,
            "item_id": form["item_id"],
            "zh_form": form["zh_form"],
            "english_after_as_written": cells[1],
            "disposition": "exact species local A/P form after-value; no global FORM allocation",
            "P_source_path": source_rel,
            "P_source_sha256": digest(source),
            "P_source_line": p_line_no,
            "P_source_text": p_line_text,
            "P_delta_path": "build/cli-construction/m3-four-local-closures-20261007-bq/job-04/literary-delta.json",
            "P_delta_sha256": SOURCE_LOCKS["build/cli-construction/m3-four-local-closures-20261007-bq/job-04/literary-delta.json"],
            "P_delta_operation": change,
            "A_path": KEEP_COPIES["species-local-A"],
            "A_sha256": SOURCE_LOCKS[KEEP_COPIES["species-local-A"]],
        })

    for op in abilities_delta.get("operations", []):
        if op.get("id") != "R1-form":
            continue
        cells = markdown_row_cells(op.get("new", ""))
        number = re.match(r"\s*(\d{6})\s*$", cells[0]) if len(cells) >= 3 else None
        if not number:
            raise ValueError("abilities R1-form after-value is not a precise table row")
        form_id = "FORM-" + number.group(1)
        form = form_rows_by_id.get(form_id)
        if not form or form["item_id"] != "NOM-002330" or cells[1] != form["zh_form"]:
            raise ValueError(f"abilities local FORM row does not match ED identity: {form_id}")
        original_rel = op["input_path"]
        original = register_input(original_rel, op["input_sha256"], "exact original P source for the local abilities FORM correction")
        original_text, original_line = source_line(original_rel, str(op["line_at_locked_input"]), form["item_id"], "")
        form_after_records.append({
            "local_form_after_ref": f"LOCAL-FORM-JOB02-{form_id}",
            "form_id": form_id,
            "item_id": form["item_id"],
            "zh_form": form["zh_form"],
            "english_after_as_written": cells[2].split("；", 1)[0].strip(),
            "disposition": "exact abilities local A/P form after-value; preserve operation conditions",
            "P_source_path": original_rel,
            "P_source_sha256": digest(original),
            "P_source_line": original_line,
            "P_source_text": original_text,
            "P_delta_path": "build/cli-construction/m3-abilities-local-producer-20261007-bn/job-01/precise-delta.json",
            "P_delta_sha256": SOURCE_LOCKS["build/cli-construction/m3-abilities-local-producer-20261007-bn/job-01/precise-delta.json"],
            "P_delta_operation": op,
            "A_path": KEEP_COPIES["abilities-local-A"],
            "A_sha256": SOURCE_LOCKS[KEEP_COPIES["abilities-local-A"]],
        })

    artifact_form_rel = KEEP_COPIES["artifacts-local-form-P"]
    artifact_form_source = REPO / artifact_form_rel
    artifact_form_lines = artifact_form_source.read_text(encoding="utf-8-sig").splitlines()
    for form_id in ["FORM-000402", "FORM-000407", "FORM-000502"]:
        form = form_rows_by_id.get(form_id)
        if not form:
            raise ValueError(f"artifact local FORM ID is absent from ED: {form_id}")
        matches = [(i, line) for i, line in enumerate(artifact_form_lines, 1) if form_id in line]
        if len(matches) != 1:
            raise ValueError(f"artifact local FORM source line is not unique: {form_id}")
        line_no, line_text = matches[0]
        english_forms = re.findall(r"\*\*(.*?)\*\*", line_text)
        if not english_forms:
            raise ValueError(f"artifact local FORM source line has no exact English construction: {form_id}")
        form_after_records.append({
            "local_form_after_ref": f"LOCAL-FORM-JOB02-{form_id}",
            "form_id": form_id,
            "item_id": form["item_id"],
            "zh_form": form["zh_form"],
            "english_forms_as_written": english_forms,
            "disposition": "retain exact bounded P constructions under the locked local A; no new canonical choice",
            "P_source_path": artifact_form_rel,
            "P_source_sha256": digest(artifact_form_source),
            "P_source_line": line_no,
            "P_source_text": line_text,
            "A_path": KEEP_COPIES["artifacts-local-A"],
            "A_sha256": SOURCE_LOCKS[KEEP_COPIES["artifacts-local-A"]],
        })
    if len(form_after_records) != 9 or len({r["form_id"] for r in form_after_records}) != 9:
        raise ValueError(f"explicit local FORM after-value set changed: {len(form_after_records)} rows / {len({r['form_id'] for r in form_after_records})} unique IDs")
    write_jsonl("candidate/nomenclature/form-after-values.jsonl", form_after_records)

    write_jsonl("candidate/materialization/local-A-after-values.jsonl", local_after)

    # Targeted deterministic checks: scope, exact citations, all 0079 after joins,
    # no new official identifier allocation, and preservation of input statuses.
    if len(rendering_additions) != 548:
        raise ValueError(f"local rendering refs not complete: {len(rendering_additions)}")
    if any(not r["local_rendering_ref"].startswith("LOCAL-EN-JOB02-") for r in rendering_additions):
        raise ValueError("a global REND identifier was emitted for an unfinished row")
    if len(forms_target) != 170:
        raise ValueError(f"selected FORM row count differs from locked base: {len(forms_target)}")
    if len(n2_target) != 201:
        raise ValueError(f"0079 explicit N2 bindings differ from locked base: {len(n2_target)}")
    if len(read_jsonl(OUT / "candidate/packages/0079/actual-use-after-realms-A.jsonl")) != 9666:
        raise ValueError("actual-use-after output row count changed")

    # Local source locator and output locks. The output lock covers handoff and
    # all generated material except the lock file itself.
    input_lock_doc = {
        "stage": "M3 English mechanical partial preparation",
        "status": "unaccepted local candidate handoff",
        "construction_base": "ED v7 candidate-delivery locked bytes",
        "inputs": [INPUTS[k] for k in sorted(INPUTS)],
        "scope": {"active_main_values": 687, "by_package": EXPECTED_PACKAGE_COUNTS, "rendering_gaps": 548, "by_gap_package": EXPECTED_GAP_COUNTS},
        "no_new_global_ids": True,
        "no_receipts_or_acceptance_written": True,
    }
    write_json("input-locks.json", input_lock_doc)

    missing_enpr = sum(1 for r in precedent_index if not r["existing_ENPR_ids"])
    missing_owner = sum(1 for r in owner_rows if not r["current_M2_owner_id"] and not r["inherited_0079_candidate_owner_id"])
    source_maps_old = sum(1 for x in species_use_payload if x["source_path"].endswith("ac/job-02/use-map.jsonl"))
    source_maps_new = len(species_use_payload) - source_maps_old
    handoff = f"""# Job 02 partial English materialization handoff

This local candidate is not formal M3 acceptance and writes no receipt. It consumes the locked ED v7 delivery and preserves the exact existing P/C/A chain. No new REND, ENPR, TERM, FORM, ENT, NAME, ALIAS, or TERMVAR ID was allocated.

## Frozen base and checked scope

- ED handoff SHA-256: `{ED_LOCKS['handoff.md']}`.
- ED manifest SHA-256: `{ED_LOCKS['candidate/materialization/m3-materialization-manifest.json']}`.
- Selection and gap inputs are locked in `input-locks.json`; the candidate reports 687 selected values (106 species, 171 abilities, 316 artifacts, 94 in package 0079).
- The three unfinished REND-link sets are 99 species, 167 abilities, and 282 artifacts (548 total). Four of these already have exact-form REND rows with `rejected` status; those old rows remain unchanged and each gets a separate local reference key. The other 544 had no exact rendering row.
- 0079's existing 84 proposed REND rows, 28 term-owner mappings, 94 item decisions, and 9,666 actual-use records are inherited from ED and copied/linked exactly. The existing ED ID maps are reused as locked references; this job allocates none.
- All 687 main values were checked against their exact locked selection source line and effective A file. The sole later main-form replacement found in this route is artifact NOM-001107: the local A after-value is `Mirror of Deadly Thunder`; the superseded ED value `Thunder-Slaying Mirror` remains visible as history in the local source payload.

## Prepared payloads

- `candidate/nomenclature/selected-main-values.tsv` carries the exact main after-value, producer locator, and effective A for every target item.
- `candidate/nomenclature/rendering-additions.jsonl` carries 548 unnumbered local REND references, exact selected values, source lines, and exact A/P analysis. It does not fabricate the absent schema strategy/review fields.
- `candidate/nomenclature/english-precedent-records.tsv` and `explicit-n2-source-bindings.tsv` carry existing exact source links; the per-item index reports {missing_enpr} items without an ENPR row in ED. This means “no row in this candidate,” not “no English precedent exists.” No external research or negative claim was added.
- `candidate/termbase/owner-projection.tsv` preserves existing owner IDs and all 28 inherited 0079 owner projections. {missing_owner} rows still have no owner value in the current projection; no owner identity was inferred.
- `candidate/nomenclature/form-source-projection.tsv` preserves all 170 existing target FORM rows. `candidate/nomenclature/form-after-values.jsonl` carries nine exact existing-form after-values from locked local P/A sources: FORM-000021, FORM-000388, FORM-000402/407/502, FORM-000522/523, and inherited FORM-000530/531. FORM-000407 keeps both its main-name and context-bound short construction; the artifact forms retain their precise P limits. Other form rows receive no English form inferred from a main name.
- The species map slice contains {source_maps_old} inherited rows from the earlier locked map and {source_maps_new} rows from the direct P map. The complete direct-P supplement and context maps are copied intact. Their original per-record coverage flags remain unchanged; they are not upgraded to full-book occurrence acceptance.
- `candidate/materialization/local-A-after-values.jsonl` carries local after-values from the species, abilities, artifacts, spirit-interface, consciousness-spirit, and realms A chains.
- The realms A delivery is applied to job-local copies: 20 item-field operations in `effective-items-after-realms-A.jsonl` and the matching AP projection; all 32 source operations are also applied to local P-source copies (the 8 route reasons and 4 exact R06 English units are applied to `derived-use-routing-after-realms-A.jsonl`). The 25 exact projection mirrors are applied to local copies of their JSON/text projections. All 81 A use dispositions retain their complete P after-record and A limits: 69 base assignments join by exact source line/item, four R06 English-unit overlays join by exact anchor/span/item, and eight reason-only rows preserve their route/ordinal unchanged without inventing an English phrase. The full 9,666-row use projection preserves other reader-status fields. The 383P77 “结期” unit remains bounded-unresolved. The existing 1126P51 FORM530/531 Ordeal forms and 9/7/1 gift distinction are retained as in the locked A payload; 元神 is not turned into a hierarchy.
- NOM-000952 has no single item-level `use_policy` after-value in the locked A operations; its 13 exact use dispositions are present individually. Its `use_policy` field remains absent with the input pending marker visible, and no generic policy was inferred. FORM530/531 after-values are applied from their explicit A retention records. The 383P77 “结期” unit remains bounded-unresolved; the 9/7/1 gift distinction is retained from the locked A payload, and 元神 is not turned into a hierarchy.
- The spirit-interface A contributes seven exact operations and ten bounded inheritances. The consciousness-spirit A contributes two exact operations and all 19 use dispositions. Their nine exact after-spans are applied to separate job-local copies of the P carrier files; each after record retains the exact A operation, source and line hashes, byte span, and resulting copy path. The original P files remain copied unchanged. The 1478 and 1628 spans remain English literary-carrier notes, not new M2 notes.

## Remaining preparation and version limits

- The 548 local REND references are ready for the single final assembler to combine with the official candidate schema and coordinate the shared ID outlet. They are not official rendering rows: any strategy or review field absent from the exact P/A payload remains for source-backed extraction, not inference from the main English string.
- Existing ENPR coverage is incomplete in this candidate, as counted above; resolving it would require exact previously adjudicated linkage or new authorized research, so this job only carries current bindings.
- Form rows are preserved with all current distinctions. A form-to-English rendering relation that the source/schema does not expressly encode remains unassigned here; no canonicalized compound or global form was invented.
- These English P/A sources retain their recorded B571/D82B witness dependencies. The current ED source candidate is D9A4 and current M2 is stale; this handoff does not rebind old P/A testimony to a future accepted M1/M2 successor.
- Artifact Chinese notes remain with the Chinese-successor stream. No Chinese payload, formal table, historic lock, receipt, or pipeline was edited. No standard full validation was used as an acceptance gate; the check here is targeted hash, scope, after-value, and join verification only.

## Reproduction and verification

From this job directory, run `python build/materialize_stream.py`. The script verifies all input locks before writing only under this job's `build/candidate-delivery/`. It checks selected source lines, 687-item scope, 548 gap coverage, 170 FORM rows, the 0079 84/28/9,666 input counts, all 32 exact source operations, all 25 exact projection mirrors, 69 base-use joins, four overlay joins, eight unchanged-route reason after-values, and local-only rendering references. `handoff-locks.json` locks the generated files and this script; no literature-review or acceptance claim is made.
"""
    write_bytes("handoff.md", handoff.encode("utf-8"))

    output_files = []
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name != "handoff-locks.json":
            output_files.append({"path": path.relative_to(OUT).as_posix(), "bytes": path.stat().st_size, "sha256": digest(path)})
    script_rel = Path(__file__).resolve().relative_to(REPO).as_posix()
    script_hash = digest(Path(__file__).resolve())
    lock_doc = {
        "status": "unaccepted local candidate handoff",
        "job_scope": "job-02 only",
        "reproducer": {"path": script_rel, "sha256": script_hash, "bytes": Path(__file__).resolve().stat().st_size},
        "input_locks_path": "input-locks.json",
        "input_locks_sha256": digest(OUT / "input-locks.json"),
        "output_files": output_files,
        "formal_acceptance": False,
        "formal_receipts_written": False,
    }
    write_json("handoff-locks.json", lock_doc)

    print(json.dumps({
        "output": str(OUT),
        "selected": len(selected),
        "rendering_additions": len(rendering_additions),
        "forms": len(forms_target),
        "explicit_form_after_values": len(form_after_records),
        "precedent_rows": len(enpr_target),
        "explicit_n2_rows": len(n2_target),
        "species_use_evidence_rows": len(species_use_payload),
        "realms_A_operations_mirrors_uses": [len(realms_a["operations"]), len(realms_a["projection_addresses"]), len(realms_a["uses"])],
        "0079_actual_use_after_rows": len(joined_base_uses) + len(joined_overlay_uses),
        "0079_route_reason_after_rows": len(route_reason_after),
        "realms_source_operations_applied": applied_source_operations,
        "missing_ENPR_items": missing_enpr,
        "missing_owner_items": missing_owner,
        "output_files_locked": len(output_files),
        "handoff_lock_sha256": digest(OUT / "handoff-locks.json"),
    }, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
