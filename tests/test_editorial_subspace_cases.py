import copy
import json
import unittest
from pathlib import Path

from tests import editorial_subspace_cases as cases


ROOT = Path(__file__).resolve().parents[1]


class RealPrestateCasesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = cases.build_prestate_cases(ROOT)

    def test_five_cases_and_external_evaluation(self):
        self.assertEqual(set(self.bundle["cases"]), {"R01", "R02", "R03", "R04", "R05"})
        for key, case in self.bundle["cases"].items():
            self.assertEqual(set(case), {"phase", "documents", "request", "scope"})
            for document in case["documents"]:
                self.assertEqual(set(document), {"id", "kind", "text"})
            self.assertNotIn("known_issue", json.dumps(case))
            self.assertFalse(case["scope"]["formal_acceptance"])
            self.assertIn(key, self.bundle["evaluation"])

    def test_same_request_and_blinded_pair_format(self):
        for key in ("R01", "R02", "R03", "R04"):
            self.assertEqual(self.bundle["cases"][key]["request"], cases.REQUEST)
        for left, right in (("R01", "R02"), ("R03", "R04")):
            old, new = (self.bundle["cases"][key] for key in (left, right))
            self.assertEqual(old["scope"], new["scope"])
            self.assertEqual([(d["id"], d["kind"]) for d in old["documents"]],
                             [(d["id"], d["kind"]) for d in new["documents"]])
            self.assertEqual([d for d in old["documents"] if d["kind"] == "source"],
                             [d for d in new["documents"] if d["kind"] == "source"])

    def test_before_after_content_and_no_future_reports(self):
        texts = {key: json.dumps(case, ensure_ascii=False) for key, case in self.bundle["cases"].items()}
        self.assertIn("two wingbeats", texts["R01"])
        self.assertNotIn("two wings detaching in succession", texts["R01"])
        self.assertNotIn("two wingbeats", texts["R02"])
        self.assertIn("two wings detaching in succession", texts["R02"])
        self.assertIn("七彩道人说应是昆虚所为", texts["R03"])
        self.assertNotIn("七彩道人关于第三魂应在昆虚", texts["R03"])
        self.assertIn("七彩道人关于第三魂应在昆虚", texts["R04"])
        self.assertNotIn("七彩道人说应是昆虚所为", texts["R04"])
        for key in ("R01", "R02", "R03", "R04"):
            for forbidden in ("exact-repair-deltas", "counter-review.md", "adjudication.md", "C-F13-01", "v2/", "prior_C_missed"):
                self.assertNotIn(forbidden, texts[key])

    def test_original_complete_source_windows_are_retained(self):
        self.assertEqual(len(self.bundle["cases"]["R01"]["scope"]["source_paragraph_ids"]), 36)
        self.assertEqual(len(self.bundle["cases"]["R03"]["scope"]["source_paragraph_ids"]), 7)
        original = json.loads((ROOT / cases.FAMILY_BASE / "bounded-final-thirteen/source-window.json").read_text(encoding="utf-8-sig"))
        original_by_id = {row["id"]: row["text"] for row in original}
        for key in ("R01", "R03"):
            for doc in self.bundle["cases"][key]["documents"]:
                if doc["kind"] == "source":
                    self.assertTrue(doc["text"])
                    if key == "R03":
                        self.assertEqual(doc["text"], original_by_id[doc["id"]])
        self.assertIn("retrospectively", self.bundle["provenance"]["cases"]["R01"]["selection"])

    def test_mechanical_case_not_literary_accuracy_and_not_answer_only_field(self):
        case = self.bundle["cases"]["R05"]
        self.assertEqual(case["phase"], "mechanical")
        self.assertFalse(case["scope"]["literary_accuracy_score"])
        current = json.loads(case["documents"][0]["text"])
        self.assertIn("rendering_candidates", current["exact_current_projection"])
        self.assertGreater(len(current["exact_current_projection"]["english_precedents"]), 1)
        operations = json.loads(case["documents"][1]["text"])
        self.assertEqual(len(operations), 5)
        self.assertFalse(any(row.get("pointer", "").endswith("english_precedents/0/risks") for row in operations))

    def test_v1_builder_does_not_read_v2_or_reviews(self):
        for family, item in (("void-nirvana-interfaces", "NOM-002445"),
                             ("bounded-final-thirteen", "NOM-002750")):
            reader = cases._Evidence(ROOT)
            header = cases._source_header(reader)
            cases._literary_case(reader, "X", "development", family, item, "v1", header)
            for path in reader.raw:
                self.assertNotIn("/v2/", path)
                self.assertNotIn("m4-bilingual-counter", path)
                self.assertNotIn("m4-final-adjudicator", path)

    def test_selected_output_hash_tamper_rejected(self):
        reader = cases._Evidence(ROOT)
        prefix = cases.FAMILY_BASE + "void-nirvana-interfaces/"
        path = prefix + "proposal.json"
        reader.raw[path] = b"{}"
        with self.assertRaisesRegex(ValueError, "lock mismatch"):
            cases._locked_file(reader, prefix, "proposal.json")

    def test_evaluation_mutation_cannot_change_model_cases(self):
        before = json.dumps(self.bundle["cases"], sort_keys=True, ensure_ascii=False)
        modified = copy.deepcopy(self.bundle)
        modified["evaluation"]["R01"]["known_issue"] = "different hypothetical scorer label"
        self.assertEqual(before, json.dumps(modified["cases"], sort_keys=True, ensure_ascii=False))

    def test_recomputation_is_identical_and_paths_are_relative(self):
        second = cases.build_prestate_cases(ROOT)
        self.assertEqual(self.bundle, second)
        for ref in self.bundle["provenance"]["input_evidence"]:
            self.assertFalse(Path(ref["path"]).is_absolute())
        self.assertEqual(self.bundle["provenance"]["formal_writes"], 0)


if __name__ == "__main__":
    unittest.main()
