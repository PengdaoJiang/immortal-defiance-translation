"""Bounded, mechanical M7 P-selection preview. Never installs a reader selection."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path, PurePosixPath
from types import SimpleNamespace as NS
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline


BASE = PurePosixPath("data/editorial/m7/reader-notes")
OUT = Path("build/m7/reader-note-assembly")
INDEX = "data/editorial/m6/technical-20261106/disaster-runtime-assets-20261111/pinned-source-index-v2.json"
INDEX_SHA = "9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca"
BASE_REV = "f4c902e75c1f226fde45d24832091b477adb6bd8"
V13_A_LOCK_SHA = "9d81c5a1ce1d63362ceb5083b2bb4faac0ed479516320c58c919a61a8842c405"
V12_A_LOCK_SHA = "9f915bb4536fc7717f55eb6eba341fc0222396c4107baf01858610f86efdb090"
ACCEPTED_SUCCESSOR_FILES = {
    "translation/en/units/SU-000920.json": "64912248f193455a2ec62dcf4e24130b2f02b65422f0983c72ed9ab489c9cb57",
    "translation/en/units/SU-001761.json": "7cf9f4b5a7a6edbb913355329a8df68cc436b0a6a3535c29490eb7e9f05c1f50",
    "translation/en/units/SU-001740.json": "7d620a578df7dfc74b4d12d7a0e672fcab08c28575354cfa81552ad27d43cab4",
}
SUCCESSOR_ONLY_EN_POINTER = {
    "translation/en/units/SU-000920.json": "/segments/32/en",
    "translation/en/units/SU-001761.json": "/segments/48/en",
    "translation/en/units/SU-001740.json": "/segments/33/en",
}
SUCCESSOR_EXPECTED_BYTES = {"translation/en/units/SU-001740.json": 18777}
VOLUME_END = ((643, "SU-000643-T0063"), (874, "SU-000874-T0057"),
              (1122, "SU-001122-T0068"))
FROZEN = {
    "v01-v05": ("producer/selection.json", "producer/output-locks.json"),
    "v06-v08": ("producer/job-01/selection.json", "producer/job-01/output-locks.json"),
    "v09": ("producer/job-01/selections.jsonl", "producer/job-01/output-locks.json"),
    "v10": ("producer/job-01/selection.json", "producer/job-01/output-locks.json"),
    "v11": ("producer/job-01/selection.json", "producer/job-01/output-locks.json"),
    "v12": ("producer/job-01/selection.json", "producer/job-01/output-locks.json"),
    "v13": ("producer/job-01/selection.json", "producer/job-01/output-locks.json"),
}


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def read(path: str) -> bytes:
    p = Path(path)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError(f"non-project path: {path}")
    return (ROOT / p).read_bytes()


def obj(path: str):
    return json.loads(read(path))


@lru_cache(maxsize=1)
def m6_target_pins():
    snapshot = obj("data/editorial/m6-bilingual-approved-snapshot.json")
    return {row["path"]: row["sha256"].lower() for row in snapshot["files"]}


def guard_target_file(path: str):
    if not path.startswith("translation/en/units/"):
        return
    current = digest(read(path))
    baseline = m6_target_pins()[path]
    if current == baseline:
        return
    if path not in ACCEPTED_SUCCESSOR_FILES or current != ACCEPTED_SUCCESSOR_FILES[path]:
        raise ValueError(f"unapproved target file drift since accepted M6: {path}")
    verify_special_field(path, "/schema_version")


@lru_cache(maxsize=3)
def special_baseline(path: str):
    result = subprocess.run(["git", "show", f"{BASE_REV}:{path}"], cwd=ROOT,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    return result.stdout, json.loads(result.stdout)


def verify_special_field(path: str, pointer: str, *, release=False):
    if path not in ACCEPTED_SUCCESSOR_FILES:
        return
    current = read(path)
    old_raw, old_doc = special_baseline(path)
    if current == old_raw:
        return
    if digest(current) != ACCEPTED_SUCCESSOR_FILES[path]:
        raise ValueError(f"successor target has unrecognized whole-file SHA: {path}")
    if path in SUCCESSOR_EXPECTED_BYTES and len(current) != SUCCESSOR_EXPECTED_BYTES[path]:
        raise ValueError(f"successor target byte length differs: {path}")
    new_doc = json.loads(current)
    old_except = json.loads(old_raw)
    changed_pointer = SUCCESSOR_ONLY_EN_POINTER[path]
    old_except["segments"][int(changed_pointer.split("/")[2])]["en"] = ptr(new_doc, changed_pointer)
    if old_except != new_doc:
        raise ValueError(f"successor changed fields beyond adjudicated en: {path}")
    if not release and ptr(new_doc, pointer) != ptr(old_doc, pointer):
        raise ValueError(f"selected host field changed across accepted successor: {path}#{pointer}")


def volume_release(target_id: str) -> str:
    n = int(target_id[3:9])
    if not 458 <= n <= 1122:
        raise ValueError(f"outside V06–V08 release scope: {target_id}")
    return next(end for upper, end in VOLUME_END if n <= upper)


def release_record(after_id: str):
    uid, number = after_id.rsplit("-T", 1)
    path = f"translation/en/units/{uid}.json"
    _, segment, _ = target(path, f"/segments/{int(number)-1}/en", after_id)
    verify_special_field(path, f"/segments/{int(number)-1}/en", release=True)
    return {"target_id": after_id, "source_ids": segment["source_paragraph_ids"],
            "en_sha256": digest(segment["en"].encode())}


def ptr(value, pointer: str):
    for key in pointer.lstrip("/").split("/"):
        key = key.replace("~1", "/").replace("~0", "~")
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def locked(selection_path: str, lock_path: str) -> None:
    raw = read(selection_path)
    lock = obj(lock_path)
    def rows(v):
        if isinstance(v, dict):
            if v.get("path") == selection_path and "sha256" in v and "bytes" in v:
                yield v
            for x in v.values():
                yield from rows(x)
        elif isinstance(v, list):
            for x in v:
                yield from rows(x)
    matches = list(rows(lock))
    if len(matches) != 1 or matches[0]["bytes"] != len(raw) or matches[0]["sha256"].lower() != digest(raw):
        raise ValueError(f"P lock does not identify exact selection: {selection_path}")


def target(path: str, pointer: str, expected_id: str | None = None):
    guard_target_file(path)
    document = obj(path)
    text = ptr(document, pointer)
    if not isinstance(text, str):
        raise ValueError(f"nontext {path}#{pointer}")
    if pointer.startswith("/segments/"):
        segment = document["segments"][int(pointer.split("/")[2])]
        if expected_id and segment["target_segment_id"] != expected_id:
            raise ValueError(f"target id drift {path}#{pointer}")
        return document, segment, text
    return document, None, text


def line_range(path: str, line1: int, start: int, end: int, *, utf16=False,
               expected=None):
    """Turn a locked line-local character/UTF-16 span into exact file UTF-8 bytes."""
    raw = read(path)
    lines = raw.splitlines(keepends=True)
    if not 1 <= line1 <= len(lines):
        raise ValueError("source line outside file")
    before = b"".join(lines[:line1-1])
    line = lines[line1-1].decode("utf-8").rstrip("\r\n")
    if utf16:
        units = line.encode("utf-16-le")
        if not 0 <= start < end <= len(units)//2:
            raise ValueError("UTF-16 span outside line")
        prefix = units[:start*2].decode("utf-16-le")
        selected = units[start*2:end*2].decode("utf-16-le")
    else:
        if not 0 <= start < end <= len(line):
            raise ValueError("character span outside line")
        prefix, selected = line[:start], line[start:end]
    span = [len(before) + len(prefix.encode()),
            len(before) + len(prefix.encode()) + len(selected.encode())]
    if expected and digest(raw[span[0]:span[1]]) != expected.lower():
        raise ValueError("line-local excerpt SHA mismatch")
    return span


def chapter_label(uid: str) -> str:
    index_raw = read(INDEX)
    if digest(index_raw) != INDEX_SHA:
        raise ValueError("pinned source index drift")
    table = json.loads(index_raw)["files"]["units"]
    r = table["ranges"][uid]
    with (ROOT / table["path"]).open("rb") as stream:
        stream.seek(r["offset"])
        raw = stream.read(r["bytes"])
    if digest(raw) != r["sha256"]:
        raise ValueError(f"source unit range drift: {uid}")
    unit = json.loads(raw)
    if unit["source_unit_id"] != uid:
        raise ValueError("source unit ID mismatch")
    first, last = unit["declared_start"], unit["declared_end"]
    number = str(first) if first == last else f"{first}\u2013{last}"
    label = f"Chapter {number}" if first == last else f"Chapters {number}"
    title = obj(f"translation/en/units/{uid}.json")["chapter_title_en"]
    return label + (f": {title.strip()}" if isinstance(title, str) and title.strip() else "")


def add_title(rows, holds, group, uid, span, *, expected=None, label="P-only",
              source_path=None, source_pointer="/notes", after_id=None):
    tid = uid + "-H"
    path = f"translation/en/units/{uid}.json"
    origin = source_path or path
    try:
        guard_target_file(path)
        raw = ptr(obj(origin), source_pointer).encode() if source_pointer else read(origin)
        note = raw[span[0]:span[1]]
        if not note or not note.decode("utf-8").strip():
            raise ValueError("empty or invalid title note slice")
        if expected and digest(note) != expected.lower():
            raise ValueError("title reader SHA mismatch")
        heading = chapter_label(uid)
        source = {"path": origin, "sha256": digest(read(origin)), "utf8_range": span}
        if source_pointer:
            source["pointer"] = source_pointer
        placement = {"target_id": tid, "source_ids": [uid],
                     "en_sha256": digest(heading.encode()), "reader_sha256": digest(note),
                     "source": source,
                     "position": "after-segment" if after_id else "chapter-end"}
        if after_id:
            placement["after"] = release_record(after_id)
        rows.append({"group": group, "status": label, "placement": placement})
    except (ValueError, KeyError, IndexError, UnicodeError, OSError) as exc:
        holds.append({"group": group, "target_id": tid, "reason": str(exc)})


def add(rows, holds, group, path, pointer, target_id, source_ids, *,
        expected_reader=None, expected_en=None, utf8_range=None, position="adjacent",
        label="P-only", source_path=None, source_pointer=None, after_id=None,
        origin_marker=True):
    try:
        doc, segment, _ = target(path, pointer, target_id if "-T" in target_id else None)
        verify_special_field(path, pointer)
        if segment is None:
            raise ValueError("heading/metadata requires verified rendered heading; not inferred here")
        en = segment["en"]
        if expected_en and digest(en.encode()) != expected_en.lower():
            raise ValueError("host en SHA mismatch")
        if not source_ids or source_ids != segment["source_paragraph_ids"]:
            raise ValueError("source paragraph binding mismatch")
        origin = source_path or path
        origin_pointer = pointer if source_pointer is None else source_pointer
        if origin_pointer:
            verify_special_field(origin, origin_pointer)
        if origin_pointer:
            field = ptr(obj(origin), origin_pointer)
            if not isinstance(field, str):
                raise ValueError("origin field is not text")
            raw = field.encode("utf-8")
        else:
            raw = read(origin)
        if utf8_range is not None:
            raw = raw[utf8_range[0]:utf8_range[1]]
        if not raw or not raw.decode("utf-8").strip():
            raise ValueError("empty reader bytes")
        if raw.decode("utf-8") in en:
            raise ValueError("reader body already embedded in en")
        reader_hash = digest(raw)
        if expected_reader and reader_hash != expected_reader.lower():
            raise ValueError("reader SHA mismatch")
        source = {"path": origin, "sha256": digest(read(origin))}
        if origin_pointer:
            source["pointer"] = origin_pointer
        if utf8_range is not None:
            source["utf8_range"] = utf8_range
        placement = {"target_id": target_id, "source_ids": source_ids,
                     "en_sha256": digest(en.encode()), "reader_sha256": reader_hash,
                     "source": source, "position": position}
        if after_id:
            if position != "after-segment" or not re.fullmatch(r"SU-\d{6}-T\d{4}", after_id):
                raise ValueError("invalid after-segment request")
            if after_id <= target_id:
                raise ValueError("release must follow original anchor")
            placement["after"] = release_record(after_id)
        if not origin_marker:
            if position != "after-segment":
                raise ValueError("unmarked origin requires after-segment")
            placement["origin_marker"] = False
        rows.append({"group": group, "status": label, "placement": placement})
    except (ValueError, KeyError, IndexError, UnicodeError, OSError) as exc:
        holds.append({"group": group, "target_id": target_id, "reason": str(exc)})


def add_composite(rows, holds, group, path, pointer, target_id, source_ids,
                  parts, texts, *, after_id=None, origin_marker=True, label="P-only"):
    try:
        _, segment, _ = target(path, pointer, target_id)
        if segment["source_paragraph_ids"] != source_ids:
            raise ValueError("composite source paragraph binding mismatch")
        if len(parts) != len(texts) or len(parts) < 2:
            raise ValueError("composite parts/text count mismatch")
        value = {"paragraphs": texts}
        placement = {"target_id": target_id, "source_ids": source_ids,
                     "en_sha256": digest(segment["en"].encode()),
                     "reader_sha256": pipeline.note_digest(value),
                     "parts": parts,
                     "position": "after-segment" if after_id else "adjacent"}
        if after_id:
            placement["after"] = release_record(after_id)
        if not origin_marker:
            if not after_id:
                raise ValueError("unmarked composite needs release anchor")
            placement["origin_marker"] = False
        if pipeline._master_external_text(placement, {}) != value:
            raise ValueError("composite reader value differs from exact parts")
        rows.append({"group": group, "status": label, "placement": placement})
    except (ValueError, KeyError, IndexError, UnicodeError, OSError) as exc:
        holds.append({"group": group, "target_id": target_id, "reason": str(exc)})


def process_opening(rows, holds):
    group = "v01-v05"
    path = str(BASE / group / "producer/selection.json")
    selection = obj(path)
    delta_path = str(BASE / group / "producer-r2/delta.json")
    delta_lock = str(BASE / group / "producer-r2/output-locks.json")
    locked(delta_path, delta_lock)
    delta = obj(delta_path)
    c2_path = str(BASE / group / "counter-r2/input-and-disposition.json")
    locked(c2_path, str(BASE / group / "counter-r2/output-locks.json"))
    c2 = obj(c2_path)
    a_path = str(BASE / group / "adjudication/job-01/disposition.json")
    locked(a_path, str(BASE / group / "adjudication/job-01/output-locks.json"))
    adjudication = obj(a_path)
    if (adjudication["status"] != "finally adjudicated for scoped local integration"
            or adjudication["literary_holds"]
            or adjudication["selection"]["sha256"] != digest(read(path))
            or adjudication["text_successor"]["sha256"] != digest(read(delta_path))
            or adjudication["sequential_disclosure"]["add_C2"]["sha256"] != digest(read(c2_path))):
        raise ValueError("opening A does not bind this exact effective P/C/C2 chain")
    if not c2["placement_disposition"]["support_all_18_existing_P2_rows"]:
        raise ValueError("opening C2 no longer supports P2 delayed rows")
    if (c2["text_disposition"]["P2_reader_sha256"] != delta["replaces"][0]["reader_sha256"]
            or c2["text_disposition"]["target_id"] != delta["replaces"][0]["target_id"]):
        raise ValueError("opening C2 text disposition does not match P2 replacement")
    replacement = {r["target_id"]: (i, r) for i, r in enumerate(delta["replaces"])}
    delay = {}
    def verify_release(d):
        after = d["after_paragraph"].replace("-P", "-T")
        uid, number = after.rsplit("-T", 1)
        _, segment, _ = target(f"translation/en/units/{uid}.json",
                               f"/segments/{int(number)-1}/en", after)
        if digest(segment["en"].encode()) != d["boundary_en_sha256"].lower():
            raise ValueError(f"opening P/C release English drift: {after}")
    for d in delta["disclosure"]["delays"]:
        verify_release(d)
        for sid in d["original_anchors"]:
            delay[sid] = d["after_paragraph"]
    extra = c2["placement_disposition"]["C2_additional_condition_for_A"]
    verify_release(extra)
    for sid in extra["original_anchors"]:
        if sid in delay:
            raise ValueError(f"opening C2 duplicate release: {sid}")
        delay[sid] = extra["after_paragraph"]
    shared_index = next(i for i, r in enumerate(selection["visible"])
                        if r["source_id"] == "SU-000360-P0052")
    shared_source = f"/visible/{shared_index}/candidate_english"
    for i, r in enumerate(selection["visible"]):
        tid, sid = r["target_id"], r["source_id"]
        if sid in ("SU-000360-P0052", "SU-000365-P0002"):
            add(rows, holds, group, r["unit"], r["en_pointer"], tid, [sid],
                expected_reader=r["reader_sha256"], expected_en=r["en_sha256"],
                position="after-segment", after_id="SU-000365-T0003",
                source_path=path, source_pointer=shared_source,
                label="P shared body + C2 two origins; A not accepted")
            continue
        choice = r["selection"]
        if choice == "complete current segment note verbatim":
            origin, op, expected = r["unit"], r["source_pointer"], r["reader_sha256"]
        elif tid in replacement:
            j, revised = replacement[tid]
            origin, op, expected = delta_path, f"/replaces/{j}/candidate_english", revised["reader_sha256"]
        elif "candidate_english" in r:
            origin, op, expected = path, f"/visible/{i}/candidate_english", r["reader_sha256"]
        elif choice == "complete English note excerpt of bound domain original":
            s = r["source"]
            try:
                if digest(read(s["path"])) != s["sha256"].lower():
                    raise ValueError("bound domain original whole-file SHA mismatch")
                span = line_range(s["path"], s["line_1based"], s["start_utf16"],
                                  s["end_utf16"], utf16=True, expected=r["reader_sha256"])
                a_span = adjudication["reader_sources"]["domain_english_utf8_ranges_by_visible_index"].get(str(i))
                if a_span != span:
                    raise ValueError("A exact domain UTF-8 range differs from mechanical conversion")
            except (ValueError, KeyError, UnicodeError, OSError) as exc:
                holds.append({"group": group, "target_id": tid, "reason": str(exc)})
                continue
            origin, op, expected = s["path"], "", r["reader_sha256"]
        else:
            holds.append({"group": group, "target_id": tid,
                          "reason": "bound excerpt has UTF-16 coordinates only; no exact UTF-8 source slice"})
            continue
        after = delay.get(sid)
        position = "after-segment" if after else "adjacent"
        add(rows, holds, group, r["unit"], r["en_pointer"], tid, [sid],
            expected_reader=expected, expected_en=r["en_sha256"],
            position=position, label="opening A adjudicated; awaiting sole formal integration",
            source_path=origin, source_pointer=op,
            utf8_range=span if choice == "complete English note excerpt of bound domain original" else None,
            after_id=after.replace("-P", "-T") if after else None)
    # Other P rows are non-note dispositions, including the two existing SU216
    # presentation objects. The master already has a separate tested style route.
    own = [r for r in rows if r["group"] == group]
    counts = adjudication["counts"]
    if (len(own) != counts["origin_references"]
            or len({r["placement"]["reader_sha256"] for r in own}) != counts["distinct_reader_texts"]
            or sum(r["placement"]["position"] == "after-segment" for r in own) != counts["delayed_origins"]
            or sum(r["placement"]["position"] == "adjacent" for r in own) != counts["adjacent_origins"]):
        raise ValueError("opening A 56/55/21/35 count contract differs from preview")


def process_v10(rows, holds):
    group = "v10"
    selection = obj(str(BASE / group / FROZEN[group][0]))
    c_path = str(BASE / group / "counter/job-01/disposition.json")
    locked(c_path, str(BASE / group / "counter/job-01/output-locks.json"))
    c = obj(c_path)
    a_path = str(BASE / group / "adjudication/job-01/disposition.json")
    locked(a_path, str(BASE / group / "adjudication/job-01/output-locks.json"))
    a = obj(a_path)
    source_path = str(BASE / group / FROZEN[group][0])
    if c["base"]["path"] != source_path or c["base"]["sha256"].lower() != digest(read(source_path)):
        raise ValueError("V10 C base does not match locked P selection")
    if (a["status"] != "final literary disposition for this scope; local integration by sole formal writer pending"
            or a["producer_selection"]["path"] != source_path
            or a["producer_selection"]["sha256"] != digest(read(source_path))
            or a["counter_disposition"]["path"] != c_path
            or a["counter_disposition"]["sha256"] != digest(read(c_path))
            or a["complete_disposition"]["holds"]):
        raise ValueError("V10 A does not bind the exact effective P/C chain")
    overrides = {}
    related = {}
    for operation in c["patch"]:
        op_path = operation["path"]
        if operation["op"] == "test":
            if ptr(selection, op_path) != operation["value"]:
                raise ValueError(f"V10 C test failed: {op_path}")
        elif operation["op"] == "replace" and re.fullmatch(r"/display_verbatim/\d+/present_after", op_path):
            overrides[int(op_path.split("/")[2])] = operation["value"]
        elif operation["op"] == "add" and op_path.endswith("/applies_to"):
            index = int(op_path.split("/")[2])
            related[index] = operation["value"]
        elif operation["op"] == "add" and op_path.startswith("/integral_explanations/"):
            pass  # Complete en remains in place; no reader-note body is created.
        elif operation["op"] == "add" and op_path == "/segments_without_notes/additional_linked_multi_paragraph_notes":
            pass  # The two owner holds above cover these link proposals.
        else:
            raise ValueError(f"unhandled V10 C operation: {operation}")
    for operation in a["adjudicator_patch"]:
        op_path = operation["path"]
        if not re.fullmatch(r"/display_verbatim/\d+/(?:paragraph_id|present_after)", op_path):
            raise ValueError(f"unhandled V10 A operation: {operation}")
        index, field = int(op_path.split("/")[2]), op_path.split("/")[3]
        actual = overrides.get(index, selection["display_verbatim"][index]["present_after"]) if field == "present_after" else selection["display_verbatim"][index][field]
        if operation["op"] == "test" and actual != operation["value"]:
            raise ValueError(f"V10 A test failed: {op_path}")
        if operation["op"] == "replace" and field == "present_after":
            overrides[index] = operation["value"]
        elif operation["op"] != "test":
            raise ValueError(f"unhandled V10 A change: {operation}")
    a_placements = a["integration"]["placements"]
    if len(a_placements) != a["counts"]["placement_rows"]:
        raise ValueError("V10 A placement count mismatch")
    if len({(p["after"]["target_id"], p["reader_sha256"]) for p in a_placements}) != a["counts"]["unique_placement_displays"]:
        raise ValueError("V10 A unique release-body count mismatch")
    for shared in a["shared_groups"]:
        destination = shared["present_after"].replace("-P", "-T")
        expected = {pid.replace("-P", "-T") for pid in shared["applies_to"]
                    if pid != shared["present_after"]}
        actual = {p["target_id"] for p in a_placements
                  if p["after"]["target_id"] == destination
                  and p["reader_sha256"] == shared["reader_sha256"]}
        if expected != actual:
            raise ValueError(f"V10 A shared-use origins mismatch: {shared['owner']}")
    by_origin = {p["target_id"]: p for p in a_placements}
    if len(by_origin) != len(a_placements):
        raise ValueError("V10 A duplicates a placement origin")
    original_owners = set()
    beginning = len(rows)
    for i, r in enumerate(selection["display_verbatim"]):
        sid = r["paragraph_id"]
        tid = sid.replace("-P", "-T")
        original_owners.add(tid)
        after = overrides.get(i, r["present_after"])
        delayed = after != sid
        position = "after-segment" if delayed else "adjacent"
        add(rows, holds, group, r["path"], r["note_pointer"], tid, [sid],
            expected_reader=r["sha256"], position=position,
            label="V10 A adjudicated; awaiting sole formal integration",
            after_id=after.replace("-P", "-T") if delayed else None)
        if i in related and rows and rows[-1]["placement"]["target_id"] == tid:
            rows[-1]["related_uses_not_reprinted"] = related[i]
        if rows[-1]["placement"]["target_id"] != tid:
            raise ValueError(f"V10 A owner could not be resolved: {tid}")
        row = rows[-1]
        if tid in by_origin:
            if row["placement"] != by_origin[tid]:
                raise ValueError(f"V10 A placement differs from resolved P/C/A owner: {tid}")
            row["recommended_outlet"] = "placements; V10 A"
        elif tid == "SU-001494-T0031":
            if after != sid or r["sha256"].lower() != by_origin["SU-001494-T0029"]["reader_sha256"]:
                raise ValueError("V10 shared 1494 body does not match A release")
            row["recommended_outlet"] = "carried once by V10 A release; no second copy"
        else:
            if after != sid:
                raise ValueError(f"V10 delayed P owner absent from A placements: {tid}")
            row["recommended_outlet"] = "segments; V10 A"
    for p in a_placements:
        if p["target_id"] not in original_owners:
            validate_placement_actual(p)
            rows.append({"group": group, "status": "V10 A shared origin; awaiting sole formal integration",
                         "placement": p, "recommended_outlet": "placements; V10 A"})
    own = rows[beginning:]
    if (sum(r["recommended_outlet"] == "segments; V10 A" for r in own) != 120
            or sum(r["recommended_outlet"] == "placements; V10 A" for r in own) != 17
            or sum(r["recommended_outlet"].startswith("carried once") for r in own) != 1):
        raise ValueError("V10 A 120/17/one-carried projection mismatch")
    seg = {}
    for row in own:
        if row["recommended_outlet"] == "segments; V10 A":
            p = row["placement"]
            note = ptr(obj(p["source"]["path"]), p["source"]["pointer"])
            uid, number = p["target_id"].rsplit("-T", 1)
            _, segment, _ = target(f"translation/en/units/{uid}.json",
                                   f"/segments/{int(number)-1}/en", p["target_id"])
            seg[p["target_id"]] = digest((segment["en"] + "\0" + note).encode())
    encoded = json.dumps(seg, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    if (len(seg) != a["integration"]["segments_count"]
            or digest(encoded) != a["integration"]["segments_canonical_sha256"]):
        raise ValueError("V10 A canonical 120-segment digest mismatch")


def process_v09(rows, holds):
    """Consume only real frozen job-02 A, not the old unfrozen job-01 draft."""
    prefix = str(BASE / "v09" / "adjudication/job-02")
    lock_path, a_path = prefix + "/output-locks.json", prefix + "/disposition.json"
    if digest(read(lock_path)) != "1132ad8936f8a9407937e163cbae513e3f32098bf744f4cd8922a01a8607a6db":
        raise ValueError("V09 job-02 root identity drift")
    locked(a_path, lock_path)
    a, lock = obj(a_path), obj(lock_path)
    if (not lock["frozen"] or lock["remaining_holds"]
            or a["evidence"]["status"] != "accepted_with_binding_conditions; uninstalled"
            or a["coverage"] != "partial"):
        raise ValueError("V09 A status/holds mismatch")
    def verify(ref):
        raw = read(ref["path"])
        if len(raw) != ref["bytes"] or digest(raw) != ref["sha256"].lower():
            raise ValueError("V09 frozen reference drift: " + ref["path"])
        return raw
    for ref in a["evidence"]["locked_roots"]:
        for member in json.loads(verify(ref))["outputs"]:
            verify(member)
    for ref in a["evidence"]["selection_sources"].values():
        verify(ref)
    if len(a["segments"]) != 247 or len(a["placements"]) != 56:
        raise ValueError("V09 247/56 contract drift")
    by_id = {p["target_id"]: p for p in a["placements"]}
    if len(by_id) != 56 or set(by_id) & set(a["segments"]):
        raise ValueError("V09 duplicate output route")
    for origin, release in (("SU-001297-T0021", "SU-002056-T0030"),
                            ("SU-001376-T0026", "SU-002055-T0031"),
                            ("SU-001339-T0012", "SU-001339-T0025"),
                            ("SU-001339-T0024", "SU-001339-T0025")):
        p = by_id[origin]
        if p["position"] != "after-segment" or p["after"]["target_id"] != release:
            raise ValueError("V09 exact A release drift: " + origin)
    if by_id["SU-001339-T0012"]["reader_sha256"] != by_id["SU-001339-T0024"]["reader_sha256"]:
        raise ValueError("V09 two-origin common body drift")
    for tid, expected in a["segments"].items():
        uid, number = tid.rsplit("-T", 1)
        path = f"translation/en/units/{uid}.json"
        pointer = f"/segments/{int(number)-1}/notes"
        _, seg, _ = target(path, pointer, tid)
        if digest((seg["en"] + "\0" + seg["notes"]).encode()) != expected:
            raise ValueError("V09 exact full-pair drift: " + tid)
        add(rows, holds, "v09", path, pointer, tid, seg["source_paragraph_ids"],
            label="V09 job-02 A adjudicated; awaiting sole formal integration")
        if not rows or rows[-1]["placement"]["target_id"] != tid:
            raise ValueError("V09 selected whole note failed mechanical conversion: " + tid)
        rows[-1]["recommended_outlet"] = "segments; V09 A"
    for p in a["placements"]:
        validate_placement_actual(p)
        rows.append({"group": "v09", "status": "V09 job-02 A adjudicated; awaiting sole formal integration",
                     "placement": p, "recommended_outlet": "placements; V09 A"})


def validate_placement_actual(p):
    tid = p["target_id"]
    if tid.endswith("-H"):
        uid = tid[:-2]
        guard_target_file(f"translation/en/units/{uid}.json")
        if (p["source_ids"] != [uid] or p["en_sha256"] != digest(chapter_label(uid).encode())
                or not (p["position"] == "chapter-end" or
                        (tid == "SU-001167-H" and p["position"] == "after-segment"
                         and p["after"]["target_id"] == "SU-001167-T0026"
                         and release_record("SU-001167-T0026") == p["after"]))):
            raise ValueError(f"A chapter-heading placement drift: {tid}")
        pipeline._master_external_text(p, {})
        return
    uid, number = tid.rsplit("-T", 1)
    path = f"translation/en/units/{uid}.json"
    _, segment, _ = target(path, f"/segments/{int(number)-1}/en", tid)
    if (segment["source_paragraph_ids"] != p["source_ids"]
            or digest(segment["en"].encode()) != p["en_sha256"]):
        raise ValueError(f"A placement origin drift: {tid}")
    pipeline._master_external_text(p, {})
    if p["position"] == "after-segment" and release_record(p["after"]["target_id"]) != p["after"]:
        raise ValueError(f"A placement release drift: {tid}")


def process_v06_v08(rows, holds):
    group = "v06-v08"
    selection_path = str(BASE / group / FROZEN[group][0])
    selection = obj(selection_path)
    for i, r in enumerate(selection["segment_notes"]):
        tid = r["target"]
        if digest(ptr(obj(r["path"]), r["pointer"]).encode()) != r["sha256"].lower():
            holds.append({"group": group, "target_id": tid,
                          "reason": "P's complete original note SHA no longer matches"})
            continue
        if r["placement"] == "indexed_apparatus_only":
            end = "SU-001122-T0068"
            if volume_release(tid) != end:
                raise ValueError(f"P unmarked apparatus outside V08: {tid}")
            original = ptr(obj(r["path"]), r["pointer"])
            original_part = {"source": {"path": r["path"], "sha256": digest(read(r["path"])),
                                        "pointer": r["pointer"]},
                             "reader_sha256": digest(original.encode())}
            if r["action"] == "reader_full_original":
                add(rows, holds, group, r["path"], r["host_en_pointer"], tid, r["source"],
                    source_path=r["path"], source_pointer=r["pointer"],
                    expected_reader=r["sha256"], position="after-segment", after_id=end,
                    origin_marker=False,
                    label="frozen P unmarked V08 apparatus candidate; C/A not accepted")
            elif r["action"] == "reader_english_and_full_original":
                english = r["reader_text"]
                english_part = {"source": {"path": selection_path,
                                           "sha256": digest(read(selection_path)),
                                           "pointer": f"/segment_notes/{i}/reader_text"},
                                "reader_sha256": digest(english.encode())}
                add_composite(rows, holds, group, r["path"], r["host_en_pointer"],
                              tid, r["source"], [english_part, original_part],
                              [english, original], after_id=end, origin_marker=False,
                              label="frozen P bilingual unmarked apparatus candidate; C/A not accepted")
            else:
                holds.append({"group": group, "target_id": tid,
                              "reason": f"unknown unmarked apparatus action {r['action']!r}"})
            continue
        if r["placement"] != "linked_volume_endnote":
            holds.append({"group": group, "target_id": tid,
                          "reason": f"unrecognized P segment placement {r['placement']!r}"})
            continue
        if r["action"] == "reader_full_original":
            source_path, source_pointer, expected = r["path"], r["pointer"], r["sha256"]
        elif r["action"] == "reader_english_and_full_original":
            source_path, source_pointer = selection_path, f"/segment_notes/{i}/reader_text"
            expected = digest(r["reader_text"].encode())
        else:
            holds.append({"group": group, "target_id": tid,
                          "reason": f"unrecognized segment action {r['action']!r}"})
            continue
        end = volume_release(tid)
        add(rows, holds, group, r["path"], r["host_en_pointer"], tid, r["source"],
            source_path=source_path, source_pointer=source_pointer,
            expected_reader=expected,
            position="adjacent" if tid == end else "after-segment",
            after_id=None if tid == end else end,
            label="frozen P volume-end candidate; C/A not accepted")
        if r["action"] == "reader_english_and_full_original" and rows[-1]["placement"]["target_id"] == tid:
            rows[-1]["full_original_retained"] = {"path": r["path"], "pointer": r["pointer"],
                                                  "sha256": r["sha256"]}
    for i, r in enumerate(selection["other_carriers"]):
        anchor = r["anchor"]
        tid = anchor["target"]
        if tid == "SU-000705 heading" and r["action"] == "reader_domain_original":
            take = r["take"][0]
            try:
                span = line_range(take["path"], take["line"], *take["chars"],
                                  expected=take["sha256"])
                add_title(rows, holds, group, "SU-000705", span,
                          expected=take["sha256"], source_path=take["path"], source_pointer="",
                          after_id=volume_release("SU-000705-T0001"),
                          label="frozen P title candidate; C/A not accepted")
            except (ValueError, KeyError, UnicodeError, OSError) as exc:
                holds.append({"group": group, "target_id": "SU-000705-H", "reason": str(exc)})
            continue
        if not re.fullmatch(r"SU-\d{6}-T\d{4}", tid):
            holds.append({"group": group, "target_id": tid,
                          "reason": "non-segment carrier requires exact rendered heading or metadata binding"})
            continue
        if r.get("reader_addendum"):
            if r["action"] != "reader_domain_original":
                holds.append({"group": group, "target_id": tid,
                              "reason": "addendum action is not original-domain selection"})
                continue
            parts, texts = [], []
            try:
                for fragment in r["take"]:
                    span = line_range(fragment["path"], fragment["line"], *fragment["chars"],
                                      expected=fragment["sha256"])
                    value = read(fragment["path"])[span[0]:span[1]].decode("utf-8")
                    parts.append({"source": {"path": fragment["path"],
                                             "sha256": digest(read(fragment["path"])),
                                             "utf8_range": span},
                                  "reader_sha256": digest(value.encode())})
                    texts.append(value)
                addendum = r["reader_addendum"]
                parts.append({"source": {"path": selection_path,
                                         "sha256": digest(read(selection_path)),
                                         "pointer": f"/other_carriers/{i}/reader_addendum"},
                              "reader_sha256": digest(addendum.encode())})
                texts.append(addendum)
                add_composite(rows, holds, group, anchor["path"], anchor["pointer"],
                              tid, anchor["source"], parts, texts,
                              after_id=volume_release(tid),
                              label="frozen P ordered-parts volume-end candidate; C/A not accepted")
                if rows and rows[-1]["placement"]["target_id"] == tid and r.get("also_attaches_to"):
                    rows[-1]["related_uses_not_reprinted"] = r["also_attaches_to"]
            except (ValueError, KeyError, IndexError, UnicodeError, OSError) as exc:
                holds.append({"group": group, "target_id": tid, "reason": str(exc)})
            continue
        if r["action"] == "reader_english_from_domain":
            if r.get("reader_addendum"):
                holds.append({"group": group, "target_id": tid,
                              "reason": "P reader text plus addendum would require unpinned byte composition"})
                continue
            source_path, source_pointer, span = selection_path, f"/other_carriers/{i}/reader_text", None
            expected = digest(r["reader_text"].encode())
        elif r["action"] == "reader_domain_original":
            if len(r["take"]) != 1:
                holds.append({"group": group, "target_id": tid,
                              "reason": "multiple source takes cannot be concatenated into a new reader body"})
                continue
            take = r["take"][0]
            try:
                span = line_range(take["path"], take["line"], *take["chars"],
                                  expected=take["sha256"])
            except (ValueError, KeyError, UnicodeError, OSError) as exc:
                holds.append({"group": group, "target_id": tid, "reason": str(exc)})
                continue
            source_path, source_pointer, expected = take["path"], "", take["sha256"]
        else:
            holds.append({"group": group, "target_id": tid,
                          "reason": f"unrecognized other carrier action {r['action']!r}"})
            continue
        end = volume_release(tid)
        add(rows, holds, group, anchor["path"], anchor["pointer"], tid, anchor["source"],
            source_path=source_path, source_pointer=source_pointer, utf8_range=span,
            expected_reader=expected, position="adjacent" if tid == end else "after-segment",
            after_id=None if tid == end else end,
            label="frozen P volume-end candidate; C/A not accepted")
        if rows and rows[-1]["placement"]["target_id"] == tid:
            if r["action"] == "reader_english_from_domain":
                rows[-1]["full_original_retained"] = r["take"]
            if r.get("also_attaches_to"):
                rows[-1]["related_uses_not_reprinted"] = r["also_attaches_to"]
    for r in selection["unit_notes"]["selections"]:
        uid = Path(r["anchor"]["path"]).stem
        field = obj(r["anchor"]["path"])["notes"]
        first, last = r["chars"]
        if not 0 <= first < last <= len(field):
            holds.append({"group": group, "target_id": uid + "-H",
                          "reason": "title character span outside original field"})
            continue
        span = [len(field[:first].encode()), len(field[:last].encode())]
        add_title(rows, holds, group, uid, span, expected=r["sha256"],
                  after_id=volume_release(uid + "-T0001"),
                  label="frozen P title candidate; C/A not accepted")
    own = [row for row in rows if row["group"] == group]
    indexed = [row for row in own if row["placement"].get("origin_marker") is False]
    composites = [row for row in own if "parts" in row["placement"]]
    if (len(indexed) != 9 or len(composites) != 5 or len(own) != 253
            or sum("full_original_retained" in row for row in own) != 25):
        raise ValueError("V06–V08 frozen P 9 unmarked / 4 addenda / original evidence projection mismatch")
    for i, r in enumerate(selection["other_carriers"]):
        if "reader_addendum" in r:
            tid = r["anchor"]["target"]
            match = [row for row in own if row["placement"]["target_id"] == tid]
            if (len(match) != 1 or len(match[0]["placement"].get("parts", [])) != len(r["take"]) + 1
                    or match[0]["placement"]["parts"][-1]["source"].get("pointer")
                    != f"/other_carriers/{i}/reader_addendum"):
                raise ValueError(f"V06–V08 complete P addendum omitted: {tid}")


def process_v11(rows, holds):
    group = "v11"
    p_path = str(BASE / group / FROZEN[group][0])
    c_path = str(BASE / group / "counter/job-01/disposition.json")
    a_path = str(BASE / group / "adjudication/job-01/disposition.json")
    locked(c_path, str(BASE / group / "counter/job-01/output-locks.json"))
    locked(a_path, str(BASE / group / "adjudication/job-01/output-locks.json"))
    selection, c, a = obj(p_path), obj(c_path), obj(a_path)
    if (a["status"] != "accepted_volume_reader_note_selection_pending_formal_installation"
            or a["inputs"]["P"]["sha256"].lower() != digest(read(p_path))
            or a["inputs"]["C"]["sha256"].lower() != digest(read(c_path))
            or a["inputs"]["producer_manifest"]["sha256"].lower() != digest(
                read(str(BASE / group / FROZEN[group][1])))
            or a["inputs"]["counter_manifest"]["sha256"].lower() != digest(
                read(str(BASE / group / "counter/job-01/output-locks.json")))):
        raise ValueError("V11 A does not bind exact P/C chain")
    selection_a = a["selection"]
    expected_groups = selection_a["expected_group_sizes"]
    if [len(block["segment_notes"]["display_full"]) for block in selection["groups"]] != expected_groups:
        raise ValueError("V11 A group-size coverage mismatch")
    overrides = c["content"]["position_overrides_and_reviewed_P_exceptions"]
    if len(overrides) != 9:
        raise ValueError("V11 C overlay must have exactly nine rows")
    overlay_by_id = {r["target_id"]: r for r in overrides}
    if len(overlay_by_id) != 9:
        raise ValueError("V11 C overlay duplicate target")
    chapter_end = set(selection_a["chapter_end_owner_ids"])
    if len(chapter_end) != 6:
        raise ValueError("V11 A chapter-end owner count mismatch")
    for owner, last in zip(selection_a["chapter_end_owner_ids"], selection_a["chapter_end_last_prose"]):
        uid = owner[:9]
        if last[:9] != uid or obj(f"translation/en/units/{uid}.json")["segments"][-1]["target_segment_id"] != last:
            raise ValueError(f"V11 A chapter-end last prose mismatch: {owner}")
    manifest_ref = a["inputs"]["unit_file_pins"]["manifest"]
    if digest(read(manifest_ref["path"])) != manifest_ref["sha256"].lower():
        raise ValueError("V11 accepted reception manifest drift")
    payloads = obj(manifest_ref["path"])["payloads"]
    seen_files = set()
    beginning = len(rows)
    for block in selection["groups"]:
        for tid in block["segment_notes"]["display_full"]:
            uid, n = tid.rsplit("-T", 1)
            index = int(n) - 1
            path = f"translation/en/units/{uid}.json"
            if path not in seen_files:
                pin = payloads[path]
                raw = read(path)
                if len(raw) != pin["bytes"] or digest(raw) != pin["sha256"].lower():
                    if (path not in ("translation/en/units/SU-001740.json",
                                     "translation/en/units/SU-001761.json")
                            or digest(raw) != ACCEPTED_SUCCESSOR_FILES[path]):
                        raise ValueError(f"V11 accepted unit-file pin drift: {path}")
                    baseline_raw, _ = special_baseline(path)
                    if (len(baseline_raw) != pin["bytes"]
                            or digest(baseline_raw) != pin["sha256"].lower()):
                        raise ValueError(f"V11 successor baseline differs from A reception pin: {path}")
                    # Exact approved whole-file successor and ONLY its named en edit.
                    # add() separately binds unchanged notes to current whole-file SHA.
                    verify_special_field(path, f"/segments/{index}/notes")
                seen_files.add(path)
            overlay = overlay_by_id.get(tid)
            position = overlay["position"] if overlay else "adjacent"
            if (position == "chapter-end") != (tid in chapter_end):
                raise ValueError(f"V11 A/C position mismatch: {tid}")
            if overlay:
                if (overlay["source_ids"] != [f"{uid}-P{n}"]
                        or overlay["source"]["path"] != path
                        or overlay["source"]["pointer"] != f"/segments/{index}/notes"
                        or overlay["source"]["sha256"].lower() != digest(read(path))):
                    raise ValueError(f"V11 C overlay origin drift: {tid}")
            add(rows, holds, group, path, f"/segments/{index}/notes", tid,
                [f"{uid}-P{n}"], position=position,
                expected_en=overlay["en_sha256"] if overlay else None,
                expected_reader=overlay["reader_sha256"] if overlay else None,
                label="V11 A adjudicated; awaiting sole formal integration")
            if rows[-1]["placement"]["target_id"] == tid:
                rows[-1]["recommended_outlet"] = "placements; V11 A" if position == "chapter-end" else "segments; V11 A"
    own = rows[beginning:]
    if (len(own) != selection_a["counts"]["owners"]
            or sum(r["recommended_outlet"] == "segments; V11 A" for r in own) != 232
            or sum(r["recommended_outlet"] == "placements; V11 A" for r in own) != 6):
        raise ValueError("V11 A 238/232/6 selection mismatch")
    dependencies = selection["absent_key_depending_on_earlier_note"]
    if (len(dependencies) != a["other_dispositions"]["shared_owner_references"]["owner_count"]
            or sum(len(d["absent_key_carriers"]) for d in dependencies)
            != a["other_dispositions"]["shared_owner_references"]["dependent_count"]):
        raise ValueError("V11 A missing-key dependency count mismatch")
    by_id = {r["placement"]["target_id"]: r for r in own}
    for pair in c["same_text_distinct_anchors"]:
        if (len(pair) != 2 or any(tid not in by_id for tid in pair)
                or by_id[pair[0]]["placement"]["reader_sha256"]
                != by_id[pair[1]]["placement"]["reader_sha256"]):
            raise ValueError(f"V11 C same-text distinct owners drift: {pair}")
    for d in dependencies:
        owner = d["required_note"]["segment"]
        row = by_id[owner]
        if row["placement"]["reader_sha256"] != d["required_note"]["sha256"].lower():
            raise ValueError(f"V11 dependent note body drift: {owner}")
        uses = []
        for child in d["absent_key_carriers"]:
            _, segment, _ = target(child["path"], child["pointer"], child["segment"])
            if "notes" in segment and segment["notes"]:
                raise ValueError(f"V11 dependent carrier gained own note: {child['segment']}")
            uses.append(child["segment"])
        row["related_uses_not_reprinted"] = uses


def process_v12(rows, holds):
    group = "v12"
    p_path = str(BASE / group / FROZEN[group][0])
    a_path = str(BASE / group / "adjudication/job-01/disposition.json")
    a_lock_path = str(BASE / group / "adjudication/job-01/output-locks.json")
    if digest(read(a_lock_path)) != V12_A_LOCK_SHA:
        raise ValueError("V12 A output lock differs from reported final adjudication")
    locked(a_path, a_lock_path)
    p, a = obj(p_path), obj(a_path)
    if (a["status"] != "final-adjudicated-selection; pending sole formal installation"
            or a["unresolved_holds"] or a["segments"]):
        raise ValueError("V12 A status/hold/segment contract mismatch")
    expected_roles = ("producer", "counter", "two-use-producer", "two-use-counter")
    if tuple(item["role"] for item in a["input_locks"]) != expected_roles:
        raise ValueError("V12 A four-input chain differs")
    for item in a["input_locks"]:
        raw = read(item["path"])
        if len(raw) != item["bytes"] or digest(raw) != item["sha256"].lower():
            raise ValueError(f"V12 A input lock drift: {item['role']}")
        upstream_lock = json.loads(raw)
        for output in upstream_lock["outputs"]:
            original = read(output["path"])
            if len(original) != output["bytes"] or digest(original) != output["sha256"].lower():
                raise ValueError(f"V12 frozen {item['role']} output drift: {output['path']}")
    p_lock = a["input_locks"][0]["path"]
    locked(p_path, p_lock)
    two_use_path = str(BASE / group / "two-use-producer/job-01/selection.json")
    two_use_lock = str(BASE / group / "two-use-producer/job-01/output-locks.json")
    locked(two_use_path, two_use_lock)
    two_use = obj(two_use_path)
    owners = {f"{uid}-T{n:04d}" for uid, unit in p["units"].items()
              for n in unit["emit_whole"]}
    owners.update(r["unit"] + "-H" for r in p["title_notes"])
    placements = a["placements"]
    if (len(owners) != 427 or len(placements) != 427
            or {r["target_id"] for r in placements} != owners):
        raise ValueError("V12 A exact 427-owner set mismatch")
    counts = {position: sum(r["position"] == position for r in placements)
              for position in ("chapter-end", "adjacent", "after-segment")}
    if counts != a["counts"] or counts != {"chapter-end": 423, "adjacent": 3, "after-segment": 1}:
        raise ValueError("V12 A 423/3/1 position count mismatch")
    titles = {r["unit"] + "-H": r for r in p["title_notes"]}
    for row in placements:
        tid = row["target_id"]
        validate_placement_actual(row)
        if tid in titles:
            original = titles[tid]
            if (row["source"]["path"] != f"translation/en/units/{original['unit']}.json"
                    or row["source"]["pointer"] != "/notes"
                    or row["source"]["utf8_range"] != original["display_line_utf8"]):
                raise ValueError(f"V12 A title original drift: {tid}")
        elif tid in ("SU-001816-T0050", "SU-001913-T0008"):
            index = 0 if tid == "SU-001816-T0050" else 1
            proposal = two_use["proposals"][index]
            reader = proposal["reader_text"].encode()
            if (row["source"]["path"] != two_use_path
                    or row["source"]["pointer"] != f"/proposals/{index}/reader_text"
                    or proposal["target_id"] != tid
                    or proposal["source_ids"] != row["source_ids"]
                    or proposal["en_sha256"].lower() != row["en_sha256"].lower()
                    or proposal["reader_utf8"]["bytes"] != len(reader)
                    or proposal["reader_utf8"]["sha256"].lower() != digest(reader)
                    or row["reader_sha256"].lower() != digest(reader)):
                raise ValueError(f"V12 A frozen two-use text drift: {tid}")
        else:
            uid, number = tid.rsplit("-T", 1)
            if (row["source"]["path"] != f"translation/en/units/{uid}.json"
                    or row["source"].get("pointer") != f"/segments/{int(number)-1}/notes"):
                raise ValueError(f"V12 A complete original note drift: {tid}")
        rows.append({"group": group, "status": "V12 A adjudicated; awaiting sole formal integration",
                     "placement": row, "recommended_outlet": "placements; V12 A"})
    by_id = {r["placement"]["target_id"]: r for r in rows if r["group"] == group}
    if len(a["shared_uses"]) != 21 or len(p["shared_note_context"]) != 21:
        raise ValueError("V12 A shared-context count mismatch")
    for use in a["shared_uses"]:
        source_context = p["shared_note_context"][use["index"]]
        if (use["note_target"] != source_context["owner"].replace("-P", "-T")
                or use["dependent"]["target_id"] != source_context["at"].replace("-P", "-T")
                or use["key"] != source_context["key"]):
            raise ValueError(f"V12 A shared-context mismatch: {use['index']}")
        tid = use["dependent"]["target_id"]
        uid, number = tid.rsplit("-T", 1)
        _, segment, _ = target(f"translation/en/units/{uid}.json",
                               f"/segments/{int(number)-1}/en", tid)
        if (segment["source_paragraph_ids"] != use["dependent"]["source_ids"]
                or digest(segment["en"].encode()) != use["dependent"]["en_sha256"]):
            raise ValueError(f"V12 dependent current en drift: {tid}")
        if (use["key"] == "absent" and "notes" in segment) or (
                use["key"] == "blank" and segment.get("notes") != ""):
            raise ValueError(f"V12 dependent note key changed: {tid}")
        by_id[use["note_target"]].setdefault("related_uses_not_reprinted", []).append(tid)
    for constraint in a["chapter_end_constraints"]:
        origin = constraint["origin"]
        last = constraint["after_last"]
        uid = origin[:9]
        if (by_id[origin]["placement"]["position"] != "chapter-end"
                or last["target_id"][:9] != uid
                or obj(f"translation/en/units/{uid}.json")["segments"][-1]["target_segment_id"] != last["target_id"]
                or release_record(last["target_id"]) != last):
            raise ValueError(f"V12 chapter-end boundary drift: {origin}")
    if [r["target_id"] for r in placements if r["position"] == "after-segment"] != ["SU-001948-T0054"]:
        raise ValueError("V12 cross-chapter release scope drift")
    for distinct in a["distinct_occurrences_with_identical_text"]:
        if len({by_id[tid]["placement"]["reader_sha256"] for tid in distinct}) != 1:
            raise ValueError(f"V12 distinct same-text owners drift: {distinct}")


def process_v13(rows, holds):
    """Consume frozen A mechanically; never promote other groups or install."""
    group = "v13"
    prefix = str(BASE / group)
    a_path = prefix + "/adjudication/job-01/disposition.json"
    a_lock = prefix + "/adjudication/job-01/output-locks.json"
    if digest(read(a_lock)) != V13_A_LOCK_SHA:
        raise ValueError("V13 A lock identity drift")
    locked(a_path, a_lock)
    a = obj(a_path)
    if a["status"] != "final_volume_reader_selection_adjudicated" or a["holds"] or a["open_reader_revisions"]:
        raise ValueError("V13 A unresolved/status mismatch")
    def verified(ref):
        raw = read(ref["path"])
        if len(raw) != ref["bytes"] or digest(raw) != ref["sha256"].lower():
            raise ValueError("V13 frozen reference drift: " + ref["path"])
        value = json.loads(raw)
        return ptr(value, ref["pointer"]) if "pointer" in ref else value
    # Direct effective manifests and their frozen outputs only, not historical replay.
    for ref in obj(a_lock)["input_manifests"]:
        manifest = verified(ref)
        for output in manifest["outputs"]:
            raw = read(output["path"])
            if len(raw) != output["bytes"] or digest(raw) != output["sha256"].lower():
                raise ValueError("V13 upstream output drift: " + output["path"])
    for ref in a["inputs"].values():
        verified(ref)
    assembly = a["assembly"]
    units = verified(assembly["base"])
    chapter_end = verified(assembly["ordinary_placement"]["chapter_end_target_ids"])
    removed = set(assembly["remove_original_field_targets"])
    if len(removed) != 5:
        raise ValueError("V13 five-return closure drift")
    placements = []
    for unit in units:
        uid, path = unit["unit"], unit["path"]
        guard_target_file(path)
        document = obj(path)
        for kind in assembly["selected_categories"]:
            for n in unit.get(kind, []):
                tid = f"{uid}-T{n:04d}"
                if tid in removed:
                    continue
                seg = document["segments"][n-1]
                placements.append({"target_id": tid, "source_ids": seg["source_paragraph_ids"],
                    "en_sha256": digest(seg["en"].encode()),
                    "reader_sha256": digest(seg["notes"].encode()),
                    "source": {"path": path, "sha256": digest(read(path)), "pointer": f"/segments/{n-1}/notes"},
                    "position": "chapter-end" if tid in chapter_end else "adjacent"})
    replacements = verified(assembly["replace_four_with_exact_rows"])
    suppressed = a["dispositions"]["suppressed_false_count"]["target_id"]
    if len(replacements) != 4 or {p["target_id"] for p in replacements} != removed - {suppressed}:
        raise ValueError("V13 four replacements and suppression do not close five returns")
    placements.extend(replacements)
    placements.extend(verified(assembly["append_title_rows"]))
    placements.extend(assembly["append_placements"])
    placements.sort(key=lambda p: p["target_id"])
    if digest(json.dumps(placements, ensure_ascii=False, separators=(",", ":")).encode()) != assembly["expanded_array_digest"]["sha256"].lower():
        raise ValueError("V13 exact expanded A array drift")
    if len(placements) != 235 or len({p["target_id"] for p in placements}) != 235 or suppressed in {p["target_id"] for p in placements}:
        raise ValueError("V13 235 distinct external owners mismatch")
    if {pos: sum(p["position"] == pos for p in placements) for pos in ("adjacent", "chapter-end")} != {"adjacent": 187, "chapter-end": 48}:
        raise ValueError("V13 positions mismatch")
    embedded = verified(a["embedded"]["selector"])
    if len(embedded) != 3:
        raise ValueError("V13 embedded count mismatch")
    for item, size in zip(embedded, a["embedded"]["full_en_bytes"]):
        path, pointer = item["en"].split("#")
        guard_target_file(path)
        raw = ptr(obj(path), pointer).encode()
        if len(raw) != size or item["keep_once_whole"]["utf8"] != [0, size] or digest(raw) != item["keep_once_whole"]["sha256"].lower():
            raise ValueError("V13 complete embedded string drift")
    for placement in placements:
        validate_placement_actual(placement)
        rows.append({"group": group, "status": "V13 A adjudicated; awaiting sole formal integration",
                     "placement": placement, "recommended_outlet": "placements; V13 A"})


def bounded_preview(rows, segments, unit_ids):
    """Use the existing exporter in memory for only explicitly requested chapters."""
    index = obj(INDEX)["files"]
    for uid in unit_ids:
        guard_target_file(f"translation/en/units/{uid}.json")
    def selected(kind):
        table = index[kind]
        out = []
        with (ROOT / table["path"]).open("rb") as stream:
            for uid in unit_ids:
                r = table["ranges"][uid]
                stream.seek(r["offset"])
                raw = stream.read(r["bytes"])
                if digest(raw) != r["sha256"]:
                    raise ValueError(f"pinned {kind} range drift: {uid}")
                out.extend(NS(**json.loads(line)) for line in raw.splitlines())
        return out
    metadata_path = "data/editorial/m5/local-20261028/metadata/input-manifest.json"
    items = obj(metadata_path)["source_metadata"]["items"]
    volumes = [NS(volume_id=i["source_id"][:-2], heading_critical=i["zh_critical"],
                  source_line=i["source_line"]) for i in items if i["kind"] == "volume-heading"]
    paratext = [NS(paragraph_id=i["source_id"], source_line=i["source_line"],
                   zh_critical=i["zh_critical"], critical_sha256=i["critical_sha256"])
                for i in items if i["kind"] == "paratext"]
    corpus = NS(units=selected("units"), paragraphs=selected("paragraphs"),
                volumes=volumes, paratext_paragraphs=paratext)
    scope = set(unit_ids)
    placed = [r["placement"] for r in rows if r["placement"]["target_id"][:9] in scope
              and not r.get("recommended_outlet", "").startswith("segments;")
              and not r.get("recommended_outlet", "").startswith("carried once")
              and (r["placement"]["position"] != "after-segment"
                   or r["placement"]["after"]["target_id"][:9] in scope)]
    selected_segments = {tid: value for tid, value in segments.items() if tid[:9] in scope}
    snap = obj("data/editorial/m6-bilingual-approved-snapshot.json")
    with patch.object(pipeline, "_read_master_selection",
                      return_value={"coverage": "partial", "segments": selected_segments,
                                    "placements": placed}):
        artifacts = pipeline.build_expected_master_artifacts(
            corpus, critical_sha256=snap["source_critical_sha256"],
            translation_snapshot=snap["translation_snapshot_sha256"], preview=True)
    return {"unit_ids": unit_ids, "included_segments": len(selected_segments),
            "included_placements": len(placed),
            "exporter_files": {p: digest(raw) for p, raw in artifacts.items()},
            "not_written": True}


def non_note_dispositions(groups):
    """Expose P's explicit no-new-body cases, not a new literary classification."""
    out = []
    def record(group, anchor, action, basis):
        out.append({"group": group, "anchor": anchor, "P_action": action, "basis": basis})
    if "v01-v05" in groups:
        p = str(BASE / "v01-v05/producer/selection.json")
        s = obj(p)
        for r in s["other"]:
            record("v01-v05", r["target_id"], r["selection"], p)
        for r in s["metadata"]["segments"]:
            record("v01-v05", r["target_id"], "metadata: no reader note", p)
    if "v06-v08" in groups:
        p = str(BASE / "v06-v08/producer/job-01/selection.json")
        s = obj(p)
        for r in s["en_already_present"]:
            record("v06-v08", r["anchor"], r["action"], p)
        record("v06-v08", "unit /notes for SU-000458..SU-001122",
               "unit production pointer internal except explicit title selection", p)
    if "v09" in groups:
        p = str(BASE / "v09/producer/job-01/selections.jsonl")
        for line in read(p).decode("utf-8").splitlines():
            r = json.loads(line)
            if r["action"] not in ("external_full", "external_title"):
                record("v09", r.get("segment") or r.get("path", "scope") + r.get("pointer", ""),
                       r["action"], p)
    if "v10" in groups:
        p = str(BASE / "v10/producer/job-01/selection.json")
        s = obj(p)
        for r in s["integral_explanations"]:
            record("v10", r["paragraph_id"], "already in complete en", p)
        c_path = str(BASE / "v10/counter/job-01/disposition.json")
        for operation in obj(c_path)["patch"]:
            if operation["op"] == "add" and operation["path"] == "/integral_explanations/-":
                record("v10", operation["value"]["paragraph_id"],
                       "C added already-in-en; accepted by A", c_path)
        for r in s["no_note_evidence"]:
            record("v10", r["path"], "no new reader body", p)
        record("v10", "META-EN-T0020", "volume heading; A selects no separate note",
               str(BASE / "v10/adjudication/job-01/disposition.json"))
    if "v11" in groups:
        p = str(BASE / "v11/producer/job-01/selection.json")
        s = obj(p)
        for r in s["explanation_already_in_prose"]:
            record("v11", r["keep"], "already in complete en", p)
        for r in s["absent_key_depending_on_earlier_note"]:
            record("v11", r["required_note"], "related absent-key use; no reprint", p)
    if "v12" in groups:
        p = str(BASE / "v12/producer/job-01/selection.json")
        s = obj(p)
        for r in s["in_prose"]:
            record("v12", r["source"], "already in complete en", p)
        for uid, unit in s["units"].items():
            for n in unit["blank"]:
                record("v12", f"{uid}-T{n:04d}", "existing empty note; no display", p)
    if "v13" in groups:
        p = str(BASE / "v13/producer/job-01/selection.json")
        s = obj(p)
        for r in s["embedded"]:
            record("v13", r["pid"], "embedded in complete en once", p)
        for r in s["withdrawn"]:
            record("v13", r["pid"], "withdrawn; no reader addition", p)
        for unit in s["units"]:
            for action in ("optional_off", "internal", "embedded_admin", "explicit_empty"):
                for n in unit.get(action, []):
                    record("v13", f"{unit['unit']}-T{n:04d}", action, p)
    return out


def selection_projection(rows):
    """Map exact effective A rows, leaving unadjudicated groups provisional."""
    segments, placements = {}, []
    for row in rows:
        p = row["placement"]
        source = p.get("source")
        route = row.get("recommended_outlet")
        if route == "carried once by V10 A release; no second copy":
            continue
        if route in ("segments; V09 A", "segments; V10 A", "segments; V11 A"):
            uid, number = p["target_id"].rsplit("-T", 1)
            segment = obj(f"translation/en/units/{uid}.json")["segments"][int(number)-1]
            note = ptr(obj(source["path"]), source["pointer"])
            segments[p["target_id"]] = digest((segment["en"] + "\0" + note).encode())
            continue
        if route in ("placements; V09 A", "placements; V10 A", "placements; V11 A", "placements; V12 A", "placements; V13 A"):
            validate_placement_actual(p)
            placements.append(p)
            continue
        if (row["group"] == "v01-v05" and source is not None and p["position"] == "adjacent"
                and source["path"] == f"translation/en/units/{p['target_id'][:9]}.json"
                and source.get("pointer", "").endswith("/notes")
                and "utf8_range" not in source):
            target_path = source["path"]
            index = int(source["pointer"].split("/")[2])
            segment = obj(target_path)["segments"][index]
            segments[p["target_id"]] = digest(
                (segment["en"] + "\0" + segment["notes"]).encode("utf-8"))
            row["recommended_outlet"] = "segments; opening A"
        else:
            placements.append(p)
            row["recommended_outlet"] = "placements; provisional except opening A"
    if any(r["group"] == "v01-v05" for r in rows) and sum(
            r["recommended_outlet"] == "segments; opening A" for r in rows) != 26:
        raise ValueError("opening A requires exactly 26 adjacent whole segment notes")
    if any(r["group"] == "v10" for r in rows) and sum(
            r["recommended_outlet"] == "segments; V10 A" for r in rows) != 120:
        raise ValueError("V10 A requires exactly 120 segment-pair hashes")
    if any(r["group"] == "v11" for r in rows) and sum(
            r["recommended_outlet"] == "segments; V11 A" for r in rows) != 232:
        raise ValueError("V11 A requires exactly 232 segment-pair hashes")
    return segments, placements


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    available = [g for g, (_, lock) in FROZEN.items() if (ROOT / BASE / g / lock).is_file()]
    parser.add_argument("--groups", nargs="+", choices=sorted(FROZEN), default=available)
    parser.add_argument("--preview-unit", action="append", default=[],
                        help="one SU-xxxxxx chapter; repeat for both ends of a delayed note")
    parser.add_argument("--out", type=Path, default=OUT / "partial.json")
    args = parser.parse_args()
    rows, holds = [], []
    for group in args.groups:
        selection, lock = FROZEN[group]
        locked(str(BASE / group / selection), str(BASE / group / lock))
        {"v01-v05": process_opening, "v06-v08": process_v06_v08,
         "v09": process_v09, "v10": process_v10,
         "v11": process_v11, "v12": process_v12, "v13": process_v13}[group](rows, holds)
    # Compare the candidate against the actual exporter reader and source-byte contract.
    segments, placements = selection_projection(rows)
    with patch.object(pipeline, "_read_master_selection",
                      return_value={"coverage": "partial", "segments": segments, "placements": placements}):
        _, grouped = pipeline._master_reader_notes(preview=True)
        cache = {}
        for group_rows in grouped.values():
            for placement in group_rows:
                pipeline._master_external_text(placement, cache)
    result = {"coverage": "partial", "status": "mechanical assembly only; listed A scopes verified, other scopes await effective C/A; not formally installed",
              "groups": args.groups, "rows": rows, "holds": holds,
              "adjudicated_groups_not_installed": [g for g in ("v01-v05", "v09", "v10", "v11", "v12", "v13") if g in args.groups],
              "non_note_dispositions": non_note_dispositions(args.groups),
              "responsibility_holds": [g for g in ("v06-v08",) if g in args.groups],
              "late_groups": {g: {"selection": str(BASE / g / p),
                                  "reason": "no P output lock observed; excluded from frozen preview"}
                              for g, (p, lock) in FROZEN.items() if not (ROOT / BASE / g / lock).is_file()},
              "existing_formal_selection_sha256": digest(read("data/editorial/m7/reader-notes.json")),
              "existing_segments_preserved_count": len(obj("data/editorial/m7/reader-notes.json")["segments"]),
              "adjudicated_segments_only": segments,
              "candidate_placements_only": placements}
    if args.preview_unit:
        if any(not re.fullmatch(r"SU-\d{6}", uid) for uid in args.preview_unit):
            parser.error("--preview-unit requires SU-xxxxxx")
        result["bounded_exporter_preview"] = bounded_preview(rows, segments, args.preview_unit)
    out = args.out if args.out.is_absolute() else ROOT / args.out
    if not out.is_relative_to(ROOT / "build"):
        parser.error("--out must stay in build/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"partial assembly: {len(segments)} A segments, {len(placements)} candidate placements, "
          f"{len(holds)} precise holds; {out}")


if __name__ == "__main__":
    main()
