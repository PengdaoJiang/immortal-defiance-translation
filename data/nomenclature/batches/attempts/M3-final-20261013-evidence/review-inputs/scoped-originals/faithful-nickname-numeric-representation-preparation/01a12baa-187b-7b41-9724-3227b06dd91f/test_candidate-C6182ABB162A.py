import importlib.util
import inspect
import os
from pathlib import Path
import sys
import unittest

candidate_path = Path(os.environ["NOVEL_PIPELINE_CANDIDATE"]).resolve()
spec = importlib.util.spec_from_file_location("novel_pipeline_candidate_under_test", candidate_path)
if spec is None or spec.loader is None:
    raise RuntimeError(f"cannot import candidate module at {candidate_path}")
pipeline = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pipeline
spec.loader.exec_module(pipeline)


class NicknameAndNumericRepresentationTests(unittest.TestCase):
    def test_neutral_entity_category_is_routed_only_from_nickname_and_alias(self):
        self.assertIn("named-individual", pipeline.ENTITY_CATEGORIES)
        for kind in ("nickname", "alias"):
            self.assertIn(
                "named-individual",
                pipeline.NOMENCLATURE_KIND_TO_OWNER_CATEGORIES[kind],
            )
        self.assertNotIn(
            "named-individual",
            pipeline.NOMENCLATURE_KIND_TO_OWNER_CATEGORIES["person-name"],
        )
        self.assertNotIn(
            "named-individual",
            pipeline.NOMENCLATURE_KIND_TO_OWNER_CATEGORIES["title"],
        )

    def test_title_to_power_title_is_already_a_legal_term_route(self):
        self.assertIn("power-title", pipeline.TERM_CATEGORIES)
        self.assertIn("power-title", pipeline.NOMENCLATURE_KIND_TO_OWNER_CATEGORIES["title"])

    def test_existing_english_script_check_is_unchanged(self):
        check = pipeline._is_english_script_form
        self.assertTrue(check("Little Violet"))
        self.assertTrue(check("No. 4876"))
        self.assertTrue(check("Élan"))
        self.assertFalse(check("4876"))
        self.assertFalse(check("Little Violet 紫"))
        self.assertFalse(check("小紫"))

    def test_numeric_title_form_requires_exact_ascii_digit_identity(self):
        supported = pipeline._is_supported_numeric_title_name
        item = {"kind": "title", "zh_form": "4876"}
        self.assertTrue(supported("4876", item))
        self.assertTrue(supported("123", {"kind": "title", "zh_form": "123"}))

        for value in (
            "No. 4876",
            "04876",
            "4876 ",
            " 4876",
            "4,876",
            "4876号",
            "四八七六",
            "４８７６",
            "",
        ):
            with self.subTest(value=value):
                self.assertFalse(supported(value, item))

    def test_numeric_form_requires_a_real_title_item_with_matching_chinese_form(self):
        supported = pipeline._is_supported_numeric_title_name
        for item in (
            None,
            {},
            {"kind": "nickname", "zh_form": "4876"},
            {"kind": "alias", "zh_form": "4876"},
            {"kind": "measure", "zh_form": "4876"},
            {"kind": "title", "zh_form": "四八七六"},
            {"kind": "title", "zh_form": "4876 "},
        ):
            with self.subTest(item=item):
                self.assertFalse(supported("4876", item))

    def test_exception_is_bound_to_item_lookup_and_keeps_existing_qa(self):
        source = inspect.getsource(pipeline.validate_nomenclature)
        self.assertIn(
            '_is_supported_numeric_title_name(row["english_form"], item)',
            source,
        )
        self.assertIn('item = item_owners.get(row["item_id"])', source)
        self.assertIn("validate_task_receipts", source)
        self.assertIn("validate_task_receipt_role", source)
        self.assertIn(
            "rendering review receipt is not the item's exact M3 package reviewer",
            source,
        )
        self.assertIn(
            "approved name rendering requires exactly one approved name analysis",
            source,
        )
        self.assertIn("approved rendering requires {field_name}", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
