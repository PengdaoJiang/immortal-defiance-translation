"""Historical M7 previews use the archived M6 targets, not today's prose."""
import hashlib
import html
import json
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from scripts import novel_pipeline as pipeline
from scripts.read_master_chapter import lookup_master_note, render_master_chapter


ROOT = Path(__file__).resolve().parents[1]
IDS = ("SU-000417", "SU-000457", "SU-001999")
INDEX = "data/editorial/m6/technical-20261106/disaster-runtime-assets-20261111/pinned-source-index-v2.json"
METADATA = "data/editorial/m5/local-20261028/metadata/input-manifest.json"
NOTE_FILE = "data/editorial/m5/local-20261028/v05-455-457/production-notes.md"
TITLE_FILE = "translation/en/units/SU-001999.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def frozen_markdown_fragment(fragment):
    raw = (ROOT / fragment["path"]).read_bytes()
    lines = raw.splitlines(keepends=True)
    line_no, (a, b) = fragment["line"] - 1, fragment["chars"]
    line = lines[line_no].decode()
    base = sum(map(len, lines[:line_no]))
    span = [base + len(line[:n].encode()) for n in (a, b)]
    text = line[a:b]
    if sha(text.encode()) != fragment["sha256"]:
        raise AssertionError(f"fragment differs from frozen P: {fragment}")
    ref = {"path": fragment["path"], "sha256": sha(raw), "utf8_range": span}
    return {"source": ref, "reader_sha256": fragment["sha256"]}, text


class RealMasterDomainWitness(unittest.TestCase):
    def setUp(self):
        archive = zipfile.ZipFile(pipeline.M6_TARGET_ARCHIVE_PATH)
        self.addCleanup(archive.close)
        self.targets = zipfile.Path(archive)
        source_path = pipeline._master_note_domain_path

        def historical_source(name):
            if name.startswith("translation/en/"):
                return self.targets / name
            return source_path(name)

        for attribute, value in (
            ("TRANSLATION_DIR", self.targets / "translation/en/units"),
            ("METADATA_TRANSLATION_PATH", self.targets / "translation/en/metadata.json"),
            ("_master_note_domain_path", historical_source),
        ):
            redirect = patch.object(pipeline, attribute, value)
            redirect.start()
            self.addCleanup(redirect.stop)

    def corpus(self, ids=IDS):
        # Reuse the accepted range index. No source rebuild or whole-book scan.
        raw = (ROOT / INDEX).read_bytes()
        self.assertEqual(sha(raw), "9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca")
        index = json.loads(raw)["files"]
        def selected(kind):
            rows = []
            table = index[kind]
            with (ROOT / table["path"]).open("rb") as stream:
                for uid in ids:
                    region = table["ranges"][uid]
                    stream.seek(region["offset"])
                    chunk = stream.read(region["bytes"])
                    self.assertEqual(sha(chunk), region["sha256"])
                    rows.extend(NS(**json.loads(line)) for line in chunk.splitlines())
            return rows
        metadata = json.loads((ROOT / METADATA).read_bytes())["source_metadata"]["items"]
        volumes = [NS(volume_id=i["source_id"][:-2], heading_critical=i["zh_critical"],
                      source_line=i["source_line"]) for i in metadata if i["kind"] == "volume-heading"]
        paratext = [NS(paragraph_id=i["source_id"], source_line=i["source_line"],
                       zh_critical=i["zh_critical"], critical_sha256=i["critical_sha256"])
                    for i in metadata if i["kind"] == "paratext"]
        return NS(units=selected("units"), paragraphs=selected("paragraphs"),
                  volumes=volumes, paratext_paragraphs=paratext)

    def test_real_missing_keys_and_mixed_unit_title_without_touching_originals(self):
        originals = {uid: (pipeline.TRANSLATION_DIR / (uid + ".json")).read_bytes() for uid in IDS}
        original_417 = json.loads(originals["SU-000417"])["segments"][57]
        original_457 = json.loads(originals["SU-000457"])["segments"][19]
        self.assertEqual(original_417["target_segment_id"], "SU-000417-T0058")
        self.assertEqual(original_457["target_segment_id"], "SU-000457-T0020")
        self.assertNotIn("notes", original_417)
        self.assertNotIn("notes", original_457)
        required = (ROOT / NOTE_FILE).read_bytes()[19341:19850].decode("utf-8")
        title_source = json.loads(originals["SU-001999"])["notes"]
        private_line, title_note = title_source.split("\n", 1)
        self.assertTrue(private_line.startswith("Production record pending: "))
        self.assertTrue(title_note.startswith("Title note: "))
        snap = json.loads((ROOT / "data/editorial/m6-bilingual-approved-snapshot.json").read_bytes())
        # The SU1999 suffix and chapter-end placement here are test inputs, not a ruling.
        placements = [
            {"target_id": "SU-000457-T0020", "source_ids": ["SU-000457-P0020"],
             "en_sha256": "be83345f31436c6b780624416bd9ed2e8f9ed575a343fd2d6ce3fb8af6bb73a9",
             "reader_sha256": "d1ca0ff9dc669525af2ef8698d9e611c8b90edf197c5fde01c90b5e8fd78f0ac",
             "source": {"path": NOTE_FILE, "sha256": "1e926468fcd25a9532497715af20233c9fab3d41689574a8995efd749c17d96b",
                        "utf8_range": [19341,19850]}, "position": "adjacent"},
            {"target_id": "SU-001999-H", "source_ids": ["SU-001999"],
             "en_sha256": "fb35199709f186cb3e7fca1f070c8d832f7f67888db1adcffc7ec427f3125e3e",
             "reader_sha256": "530a0e03e59acbc50635d9d6154d37aed22adf92bef2e4484aaae41b889a66d4",
             "source": {"path": TITLE_FILE, "sha256": "ea91236abba000de2ad2785d4ec04ef913c043e871b790b2e77d4492ecaf5883",
                        "pointer": "/notes", "utf8_range": [95,420]}, "position": "chapter-end"},
        ]
        with patch.object(pipeline, "_read_master_selection",
                          return_value={"coverage":"partial", "segments":{}, "placements":placements}):
            artifacts = pipeline.build_expected_master_artifacts(
                self.corpus(), critical_sha256=snap["source_critical_sha256"],
                translation_snapshot=snap["translation_snapshot_sha256"], preview=True)
        plain = artifacts["build/master/immortal-defiance.en.txt"].decode("utf-8")
        lines = artifacts["build/master/immortal-defiance.bilingual.jsonl"].splitlines()
        rows = {r["target_segment_id"]:r for r in map(json.loads, lines)}
        absent = rows["SU-000417-T0058"]
        self.assertEqual(absent["en"], original_417["en"])
        self.assertTrue({"reader_note","reader_notes","chapter_end_reader_notes"}.isdisjoint(absent))
        target = rows["SU-000457-T0020"]
        self.assertEqual(target["en"], original_457["en"])
        self.assertEqual(target["reader_note"], required)
        self.assertEqual(plain.count(required), 1)
        self.assertLess(plain.index(original_457["en"]), plain.index(required))
        html_457 = html.unescape(render_master_chapter(lines, "SU-000457").decode())
        self.assertEqual(html_457.count(required), 1)
        chapter = rows["SU-001999-H"]
        self.assertTrue(chapter["en"].startswith("Chapter 2008: "))
        self.assertEqual(chapter["chapter_end_reader_notes"], [title_note])
        self.assertNotIn("reader_note", chapter)
        final_prose = json.loads(originals["SU-001999"])["segments"][-1]["en"]
        for output in (plain, html.unescape(render_master_chapter(lines, "SU-001999").decode())):
            self.assertEqual(output.count(title_note), 1)
            self.assertGreater(output.index(title_note), output.index(final_prose))
            self.assertNotIn(private_line, output)
        self.assertNotIn(private_line, artifacts["build/master/immortal-defiance.bilingual.jsonl"].decode())
        for uid, raw in originals.items():
            self.assertEqual((pipeline.TRANSLATION_DIR / (uid + ".json")).read_bytes(), raw)

    def test_exact_paragraph_disclosure_in_one_and_across_chapters(self):
        # These placements are actual P/P2 *proposals*. Exercise the readers with
        # them in memory, without changing the M7 selection or treating them as A.
        opening = "data/editorial/m7/reader-notes/v01-v05/producer/selection.json"
        v05 = "data/editorial/m5/local-20261028/v05-423-430/production-notes.md"
        v12 = "translation/en/units/SU-001948.json"
        cases = [
            ("SU-000426-T0052", "SU-000426-T0054",
             {"path": v05, "sha256": "fc67dc7bc3d9b3911d6a19beea26a5ab8d41961a1239d051bc5e1cfc288feff9",
              "utf8_range": [27508, 28064]},
             "40361d6ff6b3c75bd38fa81e35854bca8b7283eb49d65163b612b1bb396e9b8d"),
            ("SU-000436-T0005", "SU-001908-T0018",
             {"path": opening, "sha256": "3a2521a034095fddb87bcfc75c60838404436fa2818c414b8d93656718bd0280",
              "pointer": "/visible/50/candidate_english"},
             "a44c5badc778f0ef4447a8fa5c596f6dc75866e18ef93e0633e6087d73356963"),
            ("SU-001948-T0054", "SU-001949-T0023",
             {"path": v12, "sha256": "694755a3fc453f51939da098f94037815aeeabaa3a42576e77195ef27b734198",
              "pointer": "/segments/53/notes"},
             "122bf465600cf0d229324329cbcfb607951fcbe0d48db0c7f750f2277f9d9bdb"),
        ]
        units = sorted({tid[:9] for a, b, *_ in cases for tid in (a, b)})
        snap = json.loads((ROOT / "data/editorial/m6-bilingual-approved-snapshot.json").read_bytes())
        locked = {r["path"]: r["sha256"].lower() for r in snap["files"]}
        prose = {}
        for unit in units:
            relative = "translation/en/units/" + unit + ".json"
            raw = (self.targets / relative).read_bytes()
            self.assertEqual(sha(raw), locked[relative])
            prose.update((s["target_segment_id"], s) for s in json.loads(raw)["segments"])

        def anchor(tid):
            s = prose[tid]
            return {"target_id": tid, "source_ids": s["source_paragraph_ids"],
                    "en_sha256": sha(s["en"].encode())}

        placements = [dict(anchor(a), source=ref, reader_sha256=pin,
                           position="after-segment", after=anchor(b)) for a, b, ref, pin in cases]
        corpus = self.corpus(units)
        with patch.object(pipeline, "_read_master_selection",
                          return_value={"coverage":"partial", "segments":{}, "placements":placements}):
            result = pipeline.build_expected_master_artifacts(
                corpus, critical_sha256=snap["source_critical_sha256"],
                translation_snapshot=snap["translation_snapshot_sha256"], preview=True)
        text = result["build/master/immortal-defiance.en.txt"].decode()
        lines = result["build/master/immortal-defiance.bilingual.jsonl"].splitlines()
        rows = {r["target_segment_id"]: r for r in map(json.loads, lines)}
        for a, b, _, pin in cases:
            with self.subTest(origin=a, release=b):
                early, late = rows[a], rows[b]
                self.assertEqual(early["en"], prose[a]["en"])
                self.assertEqual(late["en"], prose[b]["en"])
                self.assertEqual(early["reader_note_refs"], [{"after_target_id": b,
                    "after_source_ids": late["source_ids"], "reader_sha256": pin}])
                self.assertTrue({"reader_note", "reader_notes", "chapter_end_reader_notes",
                                 "released_reader_notes"}.isdisjoint(early))
                release, = late["released_reader_notes"]
                note = release["text"]
                self.assertEqual(sha(note.encode()), pin)
                self.assertEqual(release["reader_sha256"], pin)
                self.assertEqual(release["origins"], [{"target_id": a, "source_ids": early["source_ids"]}])
                self.assertNotIn(note, json.dumps(early, ensure_ascii=False))
                following = prose[b[:11] + str(int(b[-4:]) + 1).zfill(4)]["en"]
                for rendered in (text, html.unescape(render_master_chapter(lines, b[:9]).decode())):
                    self.assertEqual(rendered.count(note), 1)
                    self.assertLess(rendered.index(late["en"]), rendered.index(note))
                    self.assertLess(rendered.index(note), rendered.index(following))
                if a[:9] != b[:9]:
                    self.assertNotIn(note, html.unescape(render_master_chapter(lines, a[:9]).decode()))

    def test_frozen_v06_v08_composite_and_unmarked_apparatus_preview(self):
        # Frozen P proposals, never a new literary A or an installed selection.
        folder = "data/editorial/m7/reader-notes/v06-v08/producer/job-01"
        selection = folder + "/selection.json"
        lock_raw = (ROOT / folder / "output-locks.json").read_bytes()
        self.assertEqual(sha(lock_raw), "c2656d736345deefbf74432882f946e2527864f878f7561bc6a96a59cefe2e96")
        p_pin = next(x["sha256"] for x in json.loads(lock_raw)["files"] if x["path"] == selection)
        raw = (ROOT / selection).read_bytes()
        self.assertEqual(sha(raw), p_pin)
        producer = json.loads(raw)
        indexed = [(i, x) for i, x in enumerate(producer["segment_notes"])
                   if x["placement"] == "indexed_apparatus_only"]
        externals = [(i, x) for i, x in enumerate(producer["other_carriers"]) if "reader_addendum" in x]
        self.assertEqual([x["target"] for _, x in indexed], [
            "SU-000923-T0009", "SU-000923-T0019", "SU-000924-T0057", "SU-000927-T0042",
            "SU-000929-T0041", "SU-000959-T0037", "SU-000961-T0046", "SU-000962-T0076", "SU-000979-T0004"])
        self.assertEqual([(x["anchor"]["target"], len(x["take"])) for _, x in externals], [
            ("SU-000572-T0071", 1), ("SU-000573-T0036", 1), ("SU-000574-T0052", 2), ("SU-000753-T0015", 1)])
        end = "SU-001122-T0068"
        units = sorted({tid[:9] for tid in [end, *(x["target"] for _, x in indexed),
                                           *(x["anchor"]["target"] for _, x in externals)]})
        snap = json.loads((ROOT / "data/editorial/m6-bilingual-approved-snapshot.json").read_bytes())
        locked = {x["path"]: x["sha256"].lower() for x in snap["files"]}
        prose = {}
        for uid in units:
            path = "translation/en/units/" + uid + ".json"
            raw = (self.targets / path).read_bytes()
            self.assertEqual(sha(raw), locked[path])
            segments = json.loads(raw)["segments"]
            if uid == end[:9]:
                self.assertEqual(segments[-1]["target_segment_id"], end)
            prose.update((s["target_segment_id"], s) for s in segments)

        def anchor(tid):
            s = prose[tid]
            return dict(target_id=tid, source_ids=s["source_paragraph_ids"], en_sha256=sha(s["en"].encode()))

        def literal(ref, value):
            return {"source": ref, "reader_sha256": sha(value.encode())}

        def composite(parts, texts):
            return dict(parts=parts, reader_sha256=sha(json.dumps(texts, ensure_ascii=False,
                                                                  separators=(",", ":")).encode()))

        placements, expected = [], {}
        for i, x in indexed:
            tid = x["target"]
            text = prose[tid]["notes"]
            original = literal(dict(path=x["path"], sha256=locked[x["path"]], pointer=x["pointer"]), text)
            self.assertEqual(original["reader_sha256"], x["sha256"])
            expected[tid] = text
            note = original
            if x["action"] == "reader_english_and_full_original":
                english = x["reader_text"]
                p_ref = dict(path=selection, sha256=p_pin, pointer=f"/segment_notes/{i}/reader_text")
                note = composite([literal(p_ref, english), original], [english, text])
                expected[tid] = {"paragraphs": [english, text]}
            placements.append(dict(anchor(tid), **note, position="after-segment", after=anchor(end), origin_marker=False))

        for i, x in externals:
            tid = x["anchor"]["target"]
            parts, texts = [], []
            for fragment in x["take"]:
                part, value = frozen_markdown_fragment(fragment)
                parts.append(part)
                texts.append(value)
            texts.append(x["reader_addendum"])
            parts.append(literal(dict(path=selection, sha256=p_pin,
                                      pointer=f"/other_carriers/{i}/reader_addendum"), texts[-1]))
            # Adjacent is a local transport witness for the composite, not an approved P/A position.
            placements.append(dict(anchor(tid), **composite(parts, texts), position="adjacent"))
            expected[tid] = {"paragraphs": texts}

        with patch.object(pipeline, "_read_master_selection",
                          return_value={"coverage":"partial", "segments":{}, "placements":placements}):
            result = pipeline.build_expected_master_artifacts(
                self.corpus(units), critical_sha256=snap["source_critical_sha256"],
                translation_snapshot=snap["translation_snapshot_sha256"], preview=True)
        plain = result["build/master/immortal-defiance.en.txt"].decode()
        lines = result["build/master/immortal-defiance.bilingual.jsonl"].splitlines()
        rows = {r["target_segment_id"]: r for r in map(json.loads, lines)}
        pages = {uid: html.unescape(render_master_chapter(lines, uid).decode()) for uid in units}
        releases = rows[end]["released_reader_notes"]
        self.assertEqual([r["origins"] for r in releases], [
            [{"target_id": x["target"], "source_ids": x["source"]}] for _, x in indexed])
        self.assertFalse(any("released_reader_notes" in r for t, r in rows.items() if t != end))
        self.assertNotIn("[Reader note after ", plain)
        self.assertNotIn("Reader note follows", "".join(pages.values()))
        self.assertNotIn("--lookup-note", "".join(pages.values()))
        def paragraphs(note):
            return [note] if isinstance(note, str) else note["paragraphs"]

        tail_order = [prose[end]["en"]]
        for (_, x), release in zip(indexed, releases):
            tid = x["target"]
            with self.subTest(unmarked_origin=tid):
                self.assertEqual(release["text"], expected[tid])
                self.assertEqual(rows[tid]["en"], prose[tid]["en"])
                self.assertTrue({"reader_note", "reader_notes", "chapter_end_reader_notes"}.isdisjoint(rows[tid]))
                lookup = html.unescape(lookup_master_note(lines, tid, release["reader_sha256"]).decode())
                for value in paragraphs(expected[tid]):
                    self.assertNotIn(value, pages[tid[:9]])
                    self.assertEqual(lookup.count(value), 1)
                    tail_order.append(value)
        for page in [plain, pages[end[:9]]]:
            offsets = [page.index(value) for value in tail_order]
            self.assertEqual(offsets, sorted(offsets))
            for value in tail_order[1:]:
                self.assertEqual(page.count(value), 1)
        for _, x in externals:
            tid = x["anchor"]["target"]
            with self.subTest(external_composite=tid):
                self.assertEqual(rows[tid]["reader_note"], expected[tid])
                for page in (plain, pages[tid[:9]]):
                    texts = expected[tid]["paragraphs"]
                    offsets = [page.index(v) for v in [prose[tid]["en"], *texts]]
                    self.assertEqual(offsets, sorted(offsets))
                    for v in texts:
                        self.assertEqual(page.count(v), 1)

    def test_frozen_counter_reader_english_and_explicit_original(self):
        from scripts.read_master_chapter import lookup_master_original
        base = "data/editorial/m7/reader-notes/v06-v08"

        def pinned_json(ref):
            raw = (ROOT / ref["path"]).read_bytes()
            self.assertEqual((len(raw), sha(raw)), (ref["bytes"], ref["sha256"]))
            return json.loads(raw)

        raw = (ROOT / base / "counter/job-01/output-locks.json").read_bytes()
        self.assertEqual(sha(raw), "fc6f9ce8882de7e4b87bc4db415783b87eb1b7cf0497484dbe49951ad5f2b648")
        lock = json.loads(raw)
        counter = pinned_json(next(f for f in lock["files"] if f["path"].endswith("/disposition.json")))
        self.assertEqual(counter["review_of"], lock["reviewed_manifest"])
        p_lock = pinned_json(counter["review_of"])
        self.assertNotEqual(p_lock["task_id"], lock["task_id"])
        self.assertEqual(counter["task_id"], lock["task_id"])
        self.assertIn(counter["selection"], p_lock["files"])
        producer = pinned_json(counter["selection"])
        access = counter["original_access"]
        seg = "segment_notes"
        other = "other_carriers"
        separate = [(seg, i) for i in access["separate_reader_version_segment_indices"]]
        domain = [(other, i) for i in access["separate_reader_version_domain_original_indices"]]
        private = [(other, i) for i in access["domain_evidence_only_indices"]]
        self.assertEqual((len(separate), len(domain), len(private)), (13, 3, 10))
        self.assertTrue(set(domain).isdisjoint(private))
        # No A is implied. C explicitly flags SU474T43's proposed English for repair.
        self.assertEqual([(counter[k][i]["anchor"], counter[k][i]["issue"]) for k, i in separate + domain
                          if counter[k][i]["reader_text"] == "revise"], [("SU-000474-T0043", "unsettled-correspondence")])
        coords = separate + domain + private
        ends = counter["endpoints"]
        units = sorted({counter[k][i]["anchor"][:9] for k, i in coords} | {x["target_id"][:9] for x in ends.values()})
        snap = json.loads((ROOT / "data/editorial/m6-bilingual-approved-snapshot.json").read_bytes())
        locked = {r["path"]: r["sha256"].lower() for r in snap["files"]}
        prose = {}
        for uid in units:
            path = "translation/en/units/" + uid + ".json"
            raw = (self.targets / path).read_bytes()
            self.assertEqual(sha(raw), locked[path])
            segments = json.loads(raw)["segments"]
            for end in ends.values():
                if end["target_id"][:9] == uid:
                    self.assertEqual(segments[-1]["target_segment_id"], end["target_id"])
            prose.update((s["target_segment_id"], s) for s in segments)

        places, originals, evidence, cases = [], {}, {}, {}
        for k, i in coords:
            item, action = producer[k][i], counter[k][i]
            tid, ptr = action["anchor"], f"/{k}/{i}"
            self.assertEqual(action["p"], ptr)
            self.assertEqual(item["target"] if k == seg else item["anchor"]["target"], tid)
            english = item["reader_text"]
            end = ends[action["after"]]
            place = dict(target_id=tid, source_ids=prose[tid]["source_paragraph_ids"],
                         en_sha256=sha(prose[tid]["en"].encode()), reader_sha256=sha(english.encode()),
                         source=dict(path=counter["selection"]["path"], sha256=counter["selection"]["sha256"],
                                     pointer=ptr + "/reader_text"), position="after-segment", after=end)
            if action["reader_access"] == "appendix_lookup_only":
                place["origin_marker"] = False
                self.assertEqual(tid, "SU-000979-T0004")
            else:
                self.assertEqual(action["reader_access"], "neutral_origin_then_release")
            if k == seg:
                original = prose[tid]["notes"]
                pin = sha(original.encode())
                self.assertEqual(pin, item["sha256"])
                place["original"] = dict(reader_sha256=pin, source=dict(path=item["path"], sha256=locked[item["path"]],
                                                                      pointer=item["pointer"]))
                originals[tid] = original
            elif (k, i) in domain:
                self.assertTrue(item["publish_original_alongside"])
                fragment, = item["take"]
                place["original"], originals[tid] = frozen_markdown_fragment(fragment)
            else:
                self.assertFalse(item["publish_original_alongside"])
                evidence[tid] = [frozen_markdown_fragment(f)[1] for f in item["take"]]
            places.append(place)
            cases[tid] = (end["target_id"], english, place["reader_sha256"])

        self.assertEqual(len(originals["SU-001122-T0024"].encode()), 684)
        multiline = originals["SU-001015-T0005"].encode()
        self.assertEqual((len(multiline), multiline.index(b"\n\n"), len(multiline[556:])), (1505, 554, 949))
        with patch.object(pipeline, "_read_master_selection",
                          return_value={"coverage":"partial", "segments":{}, "placements":places}):
            result = pipeline.build_expected_master_artifacts(
                self.corpus(units), critical_sha256=snap["source_critical_sha256"],
                translation_snapshot=snap["translation_snapshot_sha256"], preview=True)
        lines = result["build/master/immortal-defiance.bilingual.jsonl"].splitlines()
        rows = {r["target_segment_id"]: r for r in map(json.loads, lines)}
        plain = result["build/master/immortal-defiance.en.txt"].decode()
        pages = {x["target_id"]:html.unescape(render_master_chapter(lines, x["target_id"][:9]).decode())
                 for x in ends.values()}
        self.assertEqual(plain.count("--lookup-original TARGET_ID"), 1)
        guide = plain.index("--lookup-original TARGET_ID")
        self.assertGreater(guide, plain.rindex("[Original: "))
        self.assertEqual(plain.count("[Original: "), 16)
        self.assertNotIn("Reader note follows", render_master_chapter(lines, "SU-000979").decode())
        for tid, (end, english, pin) in cases.items():
            with self.subTest(origin=tid):
                release, = [r for r in rows[end]["released_reader_notes"] if r["reader_sha256"] == pin]
                self.assertEqual(release["text"], english)
                entry, = [o for o in release["origins"] if o["target_id"] == tid]
                ref, = [r for r in rows[tid]["reader_note_refs"] if r["reader_sha256"] == pin]
                self.assertEqual(entry["source_ids"], prose[tid]["source_paragraph_ids"])
                self.assertEqual(ref.get("origin_marker", True), tid != "SU-000979-T0004")
                for rendered in (plain, pages[end]):
                    self.assertEqual(rendered.count(english), 1)
                    self.assertGreater(rendered.index(english), rendered.index(prose[end]["en"]))
                if tid in originals:
                    original = originals[tid]
                    digest = sha(original.encode())
                    self.assertEqual((entry["original_sha256"], ref["original_sha256"]), (digest, digest))
                    self.assertEqual(release["originals"][digest], original)
                    self.assertEqual(plain.count(f"[Original: {tid}]"), 1)
                    self.assertEqual(lookup_master_original(lines, tid, pin), original.encode())
                    self.assertEqual(lookup_master_original(lines, tid), original.encode())
                    # Full texts, not isolated Chinese phrases that may be quoted legitimately.
                    for rendered in (plain, pages[end], html.unescape(lookup_master_note(lines, tid, pin).decode())):
                        self.assertNotIn(original, rendered)
                else:
                    self.assertNotIn("original_sha256", ref)
                    self.assertNotIn("original_sha256", entry)
                    self.assertFalse(release.get("originals"))
                    self.assertNotIn(f"[Original: {tid}]", plain)
                    with self.assertRaises(ValueError):
                        lookup_master_original(lines, tid, pin)
                    for source_only in evidence[tid]:
                        self.assertNotIn(source_only, plain)
                        self.assertNotIn(source_only, pages[end])
                        self.assertNotIn(source_only, json.dumps(release, ensure_ascii=False))
