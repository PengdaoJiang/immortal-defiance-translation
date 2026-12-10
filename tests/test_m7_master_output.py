"""Narrow export checks, not editorial approval."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch

from scripts import novel_pipeline as p
from scripts.read_master_chapter import render_master_metadata


class MasterOutput(unittest.TestCase):
    def setUp(self):
        self.en = "A small wound."
        self.note = "The source also admits another reading."
        self.key = "SU-000001-T0001"
        digest = hashlib.sha256((self.en + "\0" + self.note).encode()).hexdigest()
        self.selection = {"coverage": "partial", "segments": {self.key: digest}}
        self.unit = {"segments": [
            {"target_segment_id": self.key, "source_paragraph_ids": ["p1"],
             "en": self.en, "notes": self.note},
            {"target_segment_id": "SU-000001-T0002", "source_paragraph_ids": ["p2"],
             "en": "See [1].\n\n[1] A source note.", "notes": "Internal review only."}]}
        self.corpus = NS(paragraphs=[NS(paragraph_id=i, zh_critical=i) for i in ("p1","p2")],
                         units=[NS(source_unit_id="SU-000001", volume_id="V01",
                                   declared_start=1, declared_end=1, heading_critical="第一章")],
                         volumes=[NS(volume_id="V01")])
        def load(path):
            if path.name == "reader-notes.json":
                return self.selection
            if path == p.METADATA_TRANSLATION_PATH:
                return {"segments": [{"target_segment_id": "META-EN-T0001", "source_ids": ["V01-H"], "en": "Volume One"}]}
            if path.name == "SU-000001.json":
                return self.unit
            self.fail(str(path))
        self.addCleanup(patch.stopall)
        patch.object(p, "_read_master_selection", side_effect=lambda: self.selection).start()
        patch.object(p, "load_json", load).start()
        patch.object(p, "build_metadata_source", return_value={"items": [
            {"source_id":"V01-H", "kind":"volume-heading", "zh_critical":"卷一"}]}).start()

    def render(self, preview=True, artifact_dir="build/master"):
        return p.build_expected_master_artifacts(self.corpus, critical_sha256="src",
                                                 translation_snapshot="target", preview=preview,
                                                 artifact_dir=artifact_dir)

    def test_current_prose_revision_reaches_both_reader_files_and_their_manifest(self):
        directory = "translation/en/master"
        updated = "The wound had healed."
        segment = self.unit["segments"][1]  # Not a selected reader-note anchor.
        original = self.render(artifact_dir=directory)
        segment["en"] = updated
        rendered = self.render(artifact_dir=directory)
        manifest_name = f"{directory}/manifest.json"
        manifest = json.loads(rendered[manifest_name])
        paths = [entry["path"] for entry in manifest["files"]]
        self.assertEqual(paths, [f"{directory}/immortal-defiance.en.txt",
                                 f"{directory}/immortal-defiance.bilingual.jsonl"])
        self.assertEqual(set(rendered), {*paths, manifest_name})
        self.assertIn(updated, rendered[paths[0]].decode())
        self.assertEqual(json.loads(rendered[paths[1]].splitlines()[-1])["en"], updated)
        for entry in manifest["files"]:
            self.assertEqual(entry["sha256"].lower(), hashlib.sha256(rendered[entry["path"]]).hexdigest())
        self.assertTrue(all(rendered[name] != original[name] for name in rendered))

    def test_pass_exact_selected_and_embedded_notes_not_internal(self):
        out = self.render()
        text = out["build/master/immortal-defiance.en.txt"].decode()
        rows = [json.loads(line) for line in out["build/master/immortal-defiance.bilingual.jsonl"].splitlines()]
        self.assertEqual(rows[-2]["en"], self.en)
        self.assertEqual(rows[-2]["reader_note"], self.note)
        self.assertNotIn("reader_note", rows[-1])
        self.assertEqual(text.count(self.note), 1)
        self.assertEqual(text.count("[1] A source note."), 1)
        self.assertNotIn("Internal review only.", repr(out))

    def test_no_stale_pair_and_no_dangling_selection(self):
        self.unit["segments"][0]["notes"] += " Changed."
        with self.assertRaisesRegex(p.PipelineError, "stale"):
            self.render()
        self.unit["segments"][0]["notes"] = self.note
        self.selection["coverage"] = "whole-book"
        self.selection["segments"]["SU-000099-T0001"] = "a"*64
        with self.assertRaisesRegex(p.PipelineError, "every selected"):
            self.render(preview=False)

    def test_partial_refused_before_build(self):
        with patch.object(p, "run_build", side_effect=AssertionError("heavy build started")):
            with self.assertRaisesRegex(p.PipelineError, "partial"):
                p.command_master(NS(full_stage=True))

    def origin(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patch.object(p, "ROOT", Path(tmp.name)).start()
        path = p.ROOT / "data/editorial/m7/exact.json"
        path.parent.mkdir(parents=True)
        note = "Readers only: 灯."
        raw = json.dumps({"a/b": ["Internal.\n" + note]}, ensure_ascii=False).encode()
        path.write_bytes(raw)
        sha = lambda data: hashlib.sha256(data).hexdigest()
        place = {"target_id": self.key, "source_ids": ["p1"],
                 "en_sha256": sha(self.en.encode()), "position": "adjacent",
                 "reader_sha256": sha(note.encode()), "source": {
                     "path": path.relative_to(p.ROOT).as_posix(), "sha256": sha(raw),
                     "pointer": "/a~1b/0", "utf8_range": [10,10+len(note.encode())]}}
        self.selection["placements"] = [place]
        return place, note, path

    def test_multiple_notes_same_anchor_and_same_note_at_two_anchors(self):
        place, note, _ = self.origin()
        s = self.unit["segments"][1]
        self.selection["placements"].append(dict(place, target_id=s["target_segment_id"],
            source_ids=s["source_paragraph_ids"], en_sha256=hashlib.sha256(s["en"].encode()).hexdigest()))
        out = self.render()
        rows = list(map(json.loads, out["build/master/immortal-defiance.bilingual.jsonl"].splitlines()))
        self.assertEqual(rows[-2]["reader_notes"], [self.note, note])
        self.assertEqual(rows[-1]["reader_note"], note)
        self.assertEqual(out["build/master/immortal-defiance.en.txt"].decode().count(note), 2)
        self.assertNotIn(b"Internal.", repr(out).encode())

    def test_anchor_missing_drift_unsafe_origin_and_duplicate(self):
        place, _, path = self.origin()
        for field, value in (("source_ids", ["p2"]), ("en_sha256", "0"*64),
                             ("target_id", "SU-000001-T0088"), ("reader_sha256", "f"*64)):
            with self.subTest(field=field), patch.dict(place, {field: value}), self.assertRaises(p.PipelineError):
                self.render()
        for field, value in (("path", "../notes.txt"), ("pointer", "/missing"), ("sha256", "0"*64),
                             ("utf8_range", [11, 9999])):
            with self.subTest(field=field), patch.dict(place["source"], {field:value}), self.assertRaises(p.PipelineError):
                self.render()
        self.selection["placements"].append(dict(place, position="chapter-end"))
        with self.assertRaisesRegex(p.PipelineError, "duplicate"):
            self.render()
        self.selection["placements"].pop()
        path.unlink()
        with self.assertRaisesRegex(p.PipelineError, "cannot read selected"):
            self.render()

    def test_current_unit_note_depends_on_its_excerpt_not_unrelated_prose(self):
        place, note, _ = self.origin()
        relative = "translation/en/units/SU-000001.json"
        carrier = p.ROOT / relative
        carrier.parent.mkdir(parents=True)
        place["source"] = {"path": relative, "pointer": "/segments/0/notes"}
        for prose in ("Before.", "After."):
            carrier.write_text(json.dumps({"segments": [{"notes": note}, {"en": prose}]}), encoding="utf-8")
            current = self.render(artifact_dir="translation/en/master")
            self.assertIn(note, current["translation/en/master/immortal-defiance.en.txt"].decode())
        carrier.write_text(json.dumps({"segments": [{"notes": "Changed note."}]}), encoding="utf-8")
        with self.assertRaisesRegex(p.PipelineError, "reader-note text drift"):
            self.render(artifact_dir="translation/en/master")

    def test_misplaced_delayed_meta_and_duplicate_selection_keys(self):
        place, _, _ = self.origin()
        with patch.dict(place, {"target_id":"META-EN-T0001", "position":"chapter-end"}), self.assertRaises(p.PipelineError):
            self.render()
        with self.assertRaisesRegex(p.PipelineError, "duplicate"):
            json.loads('{"k":1,"k":2}', object_pairs_hook=p._unique_master_keys)

    def test_volume_heading_not_chapter_heading(self):
        place, note, _ = self.origin()
        place.update(target_id="META-EN-T0001", source_ids=["V01-H"],
                     en_sha256=hashlib.sha256(b"Volume One").hexdigest())
        out = self.render()
        plain = out["build/master/immortal-defiance.en.txt"].decode()
        self.assertIn("Volume One\n\nReader note: " + note + "\n\nChapter 1", plain)
        lines = out["build/master/immortal-defiance.bilingual.jsonl"].splitlines()
        self.assertEqual(json.loads(lines[0])["reader_note"], note)
        self.assertNotIn("reader_note", json.loads(lines[1]))
        self.assertIn(note, render_master_metadata(lines).decode())

    def disclosure(self):
        place, note, _ = self.origin()
        uid = "SU-000001"
        for index, (paragraph, segment) in enumerate(zip(self.corpus.paragraphs, self.unit["segments"]), 1):
            paragraph.paragraph_id = f"{uid}-P{index:04}"
            paragraph.source_unit_id = uid
            segment["source_paragraph_ids"] = [paragraph.paragraph_id]
        origin, release = self.unit["segments"]
        place.update(position="after-segment", source_ids=origin["source_paragraph_ids"],
                     after={"target_id":release["target_segment_id"], "source_ids":release["source_paragraph_ids"],
                            "en_sha256":hashlib.sha256(release["en"].encode()).hexdigest()})
        return place, note, release

    def test_after_segment_rejects_release_drift_missing_and_self(self):
        place, _, _ = self.disclosure()
        for change, expected_error in (
            ({"source_ids":["SU-000001-P0001"]}, "release source/English drift"),
            ({"en_sha256":"a"*64}, "release source/English drift"),
            ({"target_id":"SU-000001-T0099"}, "missing reader-note release"),
            ({"target_id":self.key}, "invalid reader-note release anchor"),
            ({"target_id":"SU-000001-H"}, "invalid reader-note release anchor"),
            ({"target_id":"SU-000002-T0001","source_ids":["SU-000002-P0001"]}, "both endpoints"),
        ):
            with self.subTest(change=change), patch.dict(place["after"], change), self.assertRaisesRegex(
                    p.PipelineError, expected_error):
                self.render()
        # Release in selected chapter with its origin in an omitted one also fails.
        with patch.dict(place, target_id="SU-000002-T0001", source_ids=["SU-000002-P0001"]), self.assertRaisesRegex(
                p.PipelineError, "both endpoints"):
            self.render()

    def test_composite_checks_each_origin_bytes_and_order(self):
        place, note, path = self.origin()
        self.selection["segments"] = {}
        ref = place.pop("source")
        first = {"source":dict(ref, utf8_range=[0,9]), "reader_sha256":hashlib.sha256(b"Internal.").hexdigest()}
        second = {"source":ref, "reader_sha256":place["reader_sha256"]}
        parts = [first, second]
        values = ["Internal.", note]
        place.update(parts=parts, reader_sha256=hashlib.sha256(
            json.dumps(values, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest())
        out = self.render()
        rows = list(map(json.loads, out["build/master/immortal-defiance.bilingual.jsonl"].splitlines()))
        self.assertEqual(rows[-2]["reader_note"], {"paragraphs":values})
        for change in ({"parts":parts[::-1]}, {"parts":[first]}, {"source":ref},
                       {"parts":[first, dict(second, reader_sha256="0"*64)]},
                       {"parts":[first, dict(second, source=dict(ref, sha256="1"*64))]},
                       {"parts":[first, dict(second, source=dict(ref, path="../foreign.json"))]},
                       {"origin_marker":False}):
            with self.subTest(change=change), patch.dict(place, change), self.assertRaises(p.PipelineError):
                self.render()

    def test_silent_origin_flag_cannot_be_ambiguous(self):
        place, _, _ = self.disclosure()
        for value in (True, "false", 0, None):
            with self.subTest(value=value), patch.dict(place, origin_marker=value), self.assertRaises(p.PipelineError):
                self.render()

    def test_original_is_opt_in_exact_and_not_another_default_note(self):
        place, note, release = self.disclosure()
        path = p.ROOT / "data/editorial/m7/original.txt"
        raw = " 原注\r\n保留空行\n\n及尾空格 ".encode()
        path.write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()
        source = {"path":path.relative_to(p.ROOT).as_posix(), "sha256":digest}
        binding = {"source":source, "reader_sha256":digest}
        place.update(original=binding, origin_marker=False)
        self.assertEqual(list(p._master_placement_inputs(place)), [place,binding])
        out = self.render()
        plain = out["build/master/immortal-defiance.en.txt"].decode()
        rows = list(map(json.loads, out["build/master/immortal-defiance.bilingual.jsonl"].splitlines()))
        self.assertNotIn(raw.decode(), plain)
        self.assertNotIn(raw.decode(), str(rows[-2]))
        self.assertNotIn(place["reader_sha256"], plain)
        self.assertIn(f"[Original: {self.key}]", plain)
        self.assertEqual(rows[-1]["released_reader_notes"][0]["originals"], {digest:raw.decode()})
        directory = "translation/en/master"
        current = self.render(artifact_dir=directory)
        current_plain = current[f"{directory}/immortal-defiance.en.txt"].decode()
        self.assertNotIn("build/master/", current_plain)
        self.assertIn("python scripts/read_master_chapter.py translation/en/master/immortal-defiance.bilingual.jsonl "
                      "--lookup-original TARGET_ID", current_plain)
        for change in ({"reader_sha256":"9"*64}, {"source":dict(source, sha256="9"*64)},
                       {"source":dict(source, path="../outside.txt")}, {"extra":True}):
            with self.subTest(change=change), patch.dict(binding,change), self.assertRaises(p.PipelineError):
                self.render()
        with patch.dict(place, original={"source":place["source"],"reader_sha256":place["reader_sha256"]}), \
                self.assertRaisesRegex(p.PipelineError, "original embedded"):
            self.render()
        # Re-selecting the original as a second public note must not bypass lookup-only placement.
        self.selection["placements"].append(dict(target_id=self.key, source_ids=place["source_ids"],
                en_sha256=place["en_sha256"], position="adjacent", **binding))
        with self.assertRaisesRegex(p.PipelineError, "original embedded"):
            self.render()
        self.selection["placements"][-1].update(place["after"])
        with self.assertRaisesRegex(p.PipelineError, "original embedded"):
            self.render()
        self.selection["placements"].pop()
        with patch.dict(place, position="adjacent"), self.assertRaises(p.PipelineError):
            self.render()
        path.unlink()
        with self.assertRaisesRegex(p.PipelineError, "cannot read selected"):
            self.render()

    def test_after_segment_checks_actual_reading_order(self):
        place, _, _ = self.disclosure()
        self.unit["segments"].reverse()  # Labels still increase from origin to release, but not the prose.
        with self.assertRaisesRegex(p.PipelineError, "precedes origin"):
            self.render()
        self.unit["segments"].reverse()
        # Metadata records are serialized first in JSONL. This volume title is read
        # after chapter 1 in the book, so it cannot release a note in chapter 1.
        source = {"items":[{"source_id":f"V{i:02}-H", "kind":"volume-heading", "zh_critical":"卷"}
                           for i in (1, 2)]}
        metadata = {"segments":[{"target_segment_id":f"META-EN-T{i:04}", "source_ids":[f"V{i:02}-H"],
                                 "en":f"Volume {i}"} for i in (1, 2)]}
        self.corpus.volumes.append(NS(volume_id="V02"))
        place.update(target_id="META-EN-T0002", source_ids=["V02-H"],
                     en_sha256=hashlib.sha256(b"Volume 2").hexdigest())
        current_load = p.load_json
        with patch.object(p, "build_metadata_source", return_value=source), patch.object(
            p, "load_json", side_effect=lambda path: metadata if path == p.METADATA_TRANSLATION_PATH else current_load(path)
        ), self.assertRaisesRegex(p.PipelineError, "precedes origin"):
            self.render()

    def test_after_segment_groups_two_origins_at_one_disclosure(self):
        place, note, release = self.disclosure()
        other = dict(place, target_id="SU-000001-H", source_ids=["SU-000001"],
                     en_sha256=hashlib.sha256(b"Chapter 1").hexdigest())
        self.selection["placements"].append(other)
        out = self.render()
        text = out["build/master/immortal-defiance.en.txt"].decode()
        rows = {r["target_segment_id"]:r for r in map(json.loads,
                out["build/master/immortal-defiance.bilingual.jsonl"].splitlines())}
        self.assertEqual(text.count(note), 1)
        self.assertGreater(text.index(note), text.index(release["en"]))
        for x in (place,other):
            origin = rows[x["target_id"]]
            self.assertNotIn(note, json.dumps(origin, ensure_ascii=False))
            self.assertEqual(origin["reader_note_refs"], [{
                "after_target_id":release["target_segment_id"], "after_source_ids":release["source_paragraph_ids"],
                "reader_sha256":x["reader_sha256"]}])
        entries = rows[release["target_segment_id"]]["released_reader_notes"]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["text"], note)
        self.assertCountEqual(entries[0]["origins"], [
            {"target_id":x["target_id"],"source_ids":x["source_ids"]} for x in (place,other)])

    def test_after_segment_rejects_embedded_or_local_duplicate_at_release(self):
        place, note, release = self.disclosure()
        en_with_note = release["en"] + "\n" + note
        with patch.dict(release, en=en_with_note), patch.dict(place["after"],
                en_sha256=hashlib.sha256(en_with_note.encode()).hexdigest()), self.assertRaisesRegex(
                p.PipelineError, "duplicate or already embedded release"):
            self.render()
        local = dict(place, **place["after"], position="adjacent")
        del local["after"]
        self.selection["placements"].append(local)
        with self.assertRaisesRegex(p.PipelineError, "duplicate or already embedded release"):
            self.render()
