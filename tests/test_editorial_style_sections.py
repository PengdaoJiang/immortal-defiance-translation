"""Exact reading selection, not semantic compression or literary acceptance."""
import copy
import json
from pathlib import Path
import unittest

from scripts import novel_pipeline as pipeline


class StyleSectionSelectionTests(unittest.TestCase):
    def style(self, text=None):
        texts = {
            "docs/guide.md": text if text is not None else (
                "# Guide\r\n总则与共同条件。\r\n\r\n"
                "## Voice\r\n保留声源。\r\n### Exception\r\n完整例外。\r\n"
                "```text\r\n## Not a heading\r\n```\r\n"
                "## Naming\r\n未变的命名条件。\r\n"),
            "docs/taste.md": "# Taste\n完整导言。\n## Preference\n偏好未失效。\n",
        }
        return {"kind": "current-style-reading", "version_id": "unchanged",
                "formal_acceptance": False,
                "historical_control": {"responsibility": ["complete P", "complete C", "complete A"]},
                "documents": [{"path": path, "text": body, "sha256": pipeline.sha256_bytes(body.encode()),
                               "bytes": len(body.encode()), "native_revisions": [{"condition": "not a universal rule"}]}
                              for path, body in texts.items()]}

    def test_exact_chinese_crlf_children_fence_and_complete_metadata(self):
        original = self.style()
        unchanged = copy.deepcopy(original)
        result = pipeline.select_current_style_sections(original, [["docs/guide.md", "## Voice"]])
        self.assertEqual(original, unchanged)
        self.assertEqual(result["historical_control"], original["historical_control"])
        self.assertEqual(result["version_id"], original["version_id"])
        self.assertFalse(result["formal_acceptance"])
        for before, after in zip(original["documents"], result["documents"]):
            self.assertNotIn("text", after)
            for field in ("path", "sha256", "bytes", "native_revisions"):
                self.assertEqual(after[field], before[field])
            raw = before["text"].encode()
            spans = [after["preamble"], *after["selected_sections"], *after["omitted_sections"]]
            cursor = 0
            for section in sorted(spans, key=lambda row: row["start_byte"]):
                self.assertEqual(section["start_byte"], cursor)
                exact = raw[section["start_byte"]:section["end_byte"]]
                self.assertEqual(section["sha256"], pipeline.sha256_bytes(exact))
                if "text" in section:
                    self.assertEqual(section["text"].encode(), exact)
                cursor = section["end_byte"]
            self.assertEqual(cursor, len(raw))
        selected = result["documents"][0]["selected_sections"]
        self.assertEqual(len(selected), 1)
        self.assertIn("### Exception\r\n完整例外。", selected[0]["text"])
        self.assertIn("## Not a heading", selected[0]["text"])
        self.assertEqual(result["documents"][1]["selected_sections"], [])
        self.assertEqual(result["documents"][1]["omitted_sections"][0]["heading"], "## Preference")
        selected[0]["text"] = "caller mutation"
        self.assertEqual(original, unchanged)

    def test_selection_order_does_not_reorder_prose_and_all_sections_restore_text(self):
        source = self.style()
        result = pipeline.select_current_style_sections(source,
            [["docs/guide.md", "## Naming"], ["docs/guide.md", "## Voice"]])
        doc = result["documents"][0]
        self.assertEqual(doc["omitted_sections"], [])
        self.assertEqual(doc["preamble"]["text"] + "".join(row["text"] for row in doc["selected_sections"]),
                         source["documents"][0]["text"])

    def test_higher_heading_ends_section_and_its_intro_is_always_preserved(self):
        source = self.style("# One\nIntro\n## First\nA\n# Two\nNew general condition\n## Second\nB\n")
        doc = pipeline.select_current_style_sections(source, [["docs/guide.md", "## First"]])["documents"][0]
        self.assertEqual(doc["selected_sections"][0]["text"], "## First\nA\n")
        self.assertEqual(doc["additional_preambles"][0]["text"], "# Two\nNew general condition\n")
        self.assertEqual(doc["omitted_sections"][0]["heading"], "## Second")

    def test_unknown_duplicate_fenced_or_non_h2_selection_rejects(self):
        cases = [[], "not a selection", [["docs/absent.md", "## Voice"]],
                 [["docs/guide.md", "## Missing"]], [["docs/guide.md", "### Exception"]],
                 [["docs/guide.md", "## Not a heading"]], [["docs/guide.md", "# Guide"]],
                 [["docs/guide.md", "## Voice"]] * 2, [["docs/guide.md"]]]
        for selection in cases:
            with self.subTest(selection=selection), self.assertRaises(pipeline.PipelineError):
                pipeline.select_current_style_sections(self.style(), selection)
        with self.assertRaisesRegex(pipeline.PipelineError, "ambiguous"):
            pipeline.select_current_style_sections(self.style("## Repeat\nOne\n## Repeat\nTwo\n"),
                                                   [["docs/guide.md", "## Repeat"]])

    def test_source_identity_is_checked_and_excerpt_cannot_be_reused_as_full_document(self):
        for field, value in (("text", "changed"), ("sha256", "0" * 64), ("bytes", 0)):
            source = self.style()
            source["documents"][0][field] = value
            with self.subTest(field=field), self.assertRaises(pipeline.PipelineError):
                pipeline.select_current_style_sections(source, [["docs/guide.md", "## Voice"]])
        selected = pipeline.select_current_style_sections(self.style(), [["docs/guide.md", "## Voice"]])
        with self.assertRaisesRegex(pipeline.PipelineError, "complete effective text"):
            pipeline.select_current_style_sections(selected, [["docs/guide.md", "## Voice"]])

    def test_tilde_fences_and_empty_heading_like_examples_do_not_split_sections(self):
        source = self.style("# Guide\n## First\n~~~example\n## Fake\n~~~\n## \nBody\n## Last\nEnd\n")
        doc = pipeline.select_current_style_sections(source, [["docs/guide.md", "## First"]])["documents"][0]
        self.assertEqual([row["heading"] for row in doc["omitted_sections"]], ["## Last"])
        self.assertIn("## Fake", doc["selected_sections"][0]["text"])

    def test_locked_real_input_preserves_all_source_reports_and_relevant_complete_sections(self):
        experiment = Path(__file__).resolve().parents[1] / "build/editorial-roundtrip-moment-20261020-v1"
        source = experiment / "workspace/data/editorial/revisions/roundtrip/common-input.json"
        if not source.exists():
            self.skipTest("original local experiment is not available")
        raw = source.read_bytes()
        summary = json.loads((experiment / "summary.json").read_bytes())
        self.assertEqual(pipeline.sha256_bytes(raw), summary["common_input_sha256"])
        common = json.loads(raw)
        headings = {
            "docs/editorial/translation-style-guide.md": ["从什么出发，哪些事不能悄悄改变",
                "叙述、动作与思想的句子", "注释及阅读方式"],
            "docs/editorial/taste-profile.md": ["核心追求", "我倾向怎样的声音",
                "有用的竞争，而非稻草人反例", "保留和不迁移的偏好"],
        }
        selected = pipeline.select_current_style_sections({"documents": common["effective_style_documents"]},
            [[path, "## " + heading] for path, titles in headings.items() for heading in titles])
        reduced = copy.deepcopy(common)
        reduced["effective_style_documents"] = selected["documents"]
        for key in common:
            if key != "effective_style_documents":
                self.assertEqual(common[key], reduced[key], key)
        self.assertEqual(len(reduced["source_paragraphs"]), 8)
        self.assertEqual(len(reduced["prior_complete_reports"]), 3)
        body_bytes = 0
        for original, document in zip(common["effective_style_documents"], selected["documents"]):
            for key in original:
                if key != "text":
                    self.assertEqual(original[key], document[key], key)
            original_bytes = original["text"].encode()
            for section in [document["preamble"], *document["selected_sections"]]:
                self.assertEqual(section["text"].encode(), original_bytes[section["start_byte"]:section["end_byte"]])
                body_bytes += len(section["text"].encode())
        self.assertEqual(body_bytes, 9728)
        self.assertEqual(source.read_bytes(), raw)
        size = lambda value: len(json.dumps(value, ensure_ascii=False).encode())
        self.assertLess(size(reduced), size(common))
        print(json.dumps({"measurement": "locked-context-reading-selection; bytes are not tokens or latency",
                          "full_common_bytes": size(common), "selected_common_bytes": size(reduced),
                          "style_body_bytes": body_bytes, "source_paragraphs_retained": 8,
                          "complete_prior_reports_retained": 3, "model_calls": 0}))


if __name__ == "__main__":
    unittest.main()
