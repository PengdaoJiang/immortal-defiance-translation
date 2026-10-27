"""Real locked-case adapter tests; never call a model or modify literary inputs."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tests import editorial_revision_cases as cases
from tests.editorial_revision_model import solve_case


ROOT = Path(__file__).resolve().parents[1]


class CriticalSourceFixtureTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="revision-source-fixture-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "build").mkdir()
        self.manifest = self.root / "build/paragraphs.jsonl"
        self.text = "完整源段；不扩展邻段。"
        self.row = {"paragraph_id": "SU-000001-P0001", "zh_critical": self.text,
                    "critical_sha256": cases._sha(self.text.encode())}
        self.manifest.write_text(json.dumps(self.row, ensure_ascii=False) + "\n", encoding="utf-8")
        self.critical = self.root / "build/zh-critical.txt"
        self.critical.write_text(self.text + "\n", encoding="utf-8")
        self.header = {"paragraph_manifest": "build/paragraphs.jsonl",
                       "paragraph_manifest_sha256": cases._sha(self.manifest.read_bytes()),
                       "critical_text_sha256": cases._sha(self.critical.read_bytes())}

    def test_reads_only_declared_source_and_keeps_missing_unknown(self):
        result = cases._read_critical_paragraphs(self.root, ["SU-000001-P0001", "SU-000001-P0002"], self.header)
        self.assertEqual([row["paragraph_id"] for row in result["paragraphs"]], ["SU-000001-P0001"])
        self.assertEqual(result["paragraphs"][0]["zh_critical"], "完整源段；不扩展邻段。")
        self.assertEqual(result["missing_paragraph_ids"], ["SU-000001-P0002"])
        self.assertFalse((self.root / "build/corpus.sqlite3").exists())
        self.assertNotIn("database_path", result)

    def test_rejects_source_text_drift(self):
        self.critical.write_text("different source", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "critical text differs"):
            cases._read_critical_paragraphs(self.root, ["SU-000001-P0001"], self.header)

    def test_rejects_paragraph_hash_or_manifest_drift(self):
        self.row["zh_critical"] = "changed"
        self.manifest.write_text(json.dumps(self.row) + "\n", encoding="utf-8")
        self.header["paragraph_manifest_sha256"] = cases._sha(self.manifest.read_bytes())
        with self.assertRaisesRegex(ValueError, "content/hash mismatch"):
            cases._read_critical_paragraphs(self.root, ["SU-000001-P0001"], self.header)
        self.manifest.write_bytes(b"changed manifest")
        with self.assertRaisesRegex(ValueError, "manifest differs"):
            cases._read_critical_paragraphs(self.root, ["SU-000001-P0001"], self.header)

    def test_duplicate_identity_and_invalid_request_are_rejected(self):
        self.manifest.write_text((json.dumps(self.row) + "\n") * 2, encoding="utf-8")
        self.header["paragraph_manifest_sha256"] = cases._sha(self.manifest.read_bytes())
        with self.assertRaisesRegex(ValueError, "content/hash mismatch"):
            cases._read_critical_paragraphs(self.root, ["SU-000001-P0001"], self.header)
        with self.assertRaisesRegex(ValueError, "invalid explicit"):
            cases._read_critical_paragraphs(self.root, ["unbounded"], self.header)

    def test_old_database_cannot_override_locked_source(self):
        (self.root / "build/corpus.sqlite3").write_bytes(b"obsolete database, never opened")
        result = cases._read_critical_paragraphs(self.root, ["SU-000001-P0001"], self.header)
        self.assertEqual(result["paragraphs"][0]["zh_critical"], self.text)

    def test_domain_source_locations_work_without_build(self):
        domain = self.root / "data/source/history"
        domain.mkdir(parents=True)
        self.manifest.replace(domain / "paragraphs.jsonl")
        self.critical.replace(domain / "critical.txt")
        (self.root / "build").rmdir()
        self.header.update(paragraph_manifest="data/source/history/paragraphs.jsonl",
                           critical_text_path="data/source/history/critical.txt")
        result = cases._read_critical_paragraphs(self.root, ["SU-000001-P0001"], self.header)
        self.assertEqual(result["paragraphs"][0]["zh_critical"], self.text)
        self.assertFalse((self.root / "build").exists())


def reachable(case):
    """Independent small graph walk, not the adapter's predicted-key list."""
    successors = {}
    for edge in case["edges"]:
        if edge["kind"] != "history":
            successors.setdefault(edge["from"], set()).add(edge["to"])
    found, pending = set(case["roots"]), list(case["roots"])
    while pending:
        for target in successors.get(pending.pop(), ()):
            if target not in found:
                found.add(target)
                pending.append(target)
    return found


@unittest.skipUnless((ROOT / cases.EMPTY / "output-locks.json").is_file(), "requires existing frozen real experiment records")
class RealRevisionCasesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch("subprocess.run", side_effect=AssertionError("model/CLI execution forbidden")) as process:
            cls.built = cases.build_real_cases(ROOT)
            process.assert_not_called()
        cls.cases = cls.built["cases"]

    def test_twenty_five_output_locks_and_names_scope_are_preserved(self):
        names, empty = self.cases["names-1122"], self.cases["emptiness-all"]
        self.assertEqual(names["validation"]["output_locks"]["verified_files"] +
                         empty["validation"]["output_locks"]["verified_files"], 25)
        affected = reachable(names)
        self.assertEqual(sum(node.startswith("use:") for node in affected), 95)
        self.assertEqual(sum(node.startswith("paragraph:") for node in affected), 90)
        self.assertEqual(names["validation"]["source_read_lock_mismatches"], [])
        self.assertIn("record-internal only", names["validation"]["target_oracle"])
        self.assertEqual(sum(atom["id"].startswith("candidate:field:") for atom in names["atoms"]), 14)
        self.assertFalse(names["validation"]["new_acceptance_granted"])

    def test_prestate_prediction_matches_held_out_1490_targets(self):
        case = self.cases["emptiness-all"]
        validation = case["validation"]
        self.assertEqual(validation["predicted_all_logical_use_count"], 1490)
        self.assertEqual(validation["oracle_logical_use_count"], 1490)
        self.assertEqual(validation["missing_targets"], [])
        self.assertEqual(validation["spurious_targets"], [])
        self.assertEqual(validation["placement_errors"], [])
        affected = reachable(case)
        self.assertEqual(sum(node.startswith("use:") for node in affected), 1490)
        self.assertEqual(sum(node.startswith("operation:") for node in affected), 10290)
        self.assertEqual(sum(node.startswith("mirror:") for node in affected), 7)
        self.assertTrue(validation["factoring_exact_roundtrip"])

    def test_held_out_oracle_perturbation_does_not_rewrite_prediction(self):
        reader = cases._Evidence(ROOT)
        oracle_path = cases.EMPTY + "current-use-deltas.jsonl"
        original = reader.rows(oracle_path)
        dropped = original[0]["source_key_sha256"]
        # Test-only oracle perturbation. Raw locked bytes are never changed;
        # the independent input association graph must still predict the key.
        reader.parsed[oracle_path] = original[1:]
        case = cases.build_emptiness_case(ROOT, _reader=reader)
        self.assertEqual(case["validation"]["predicted_all_logical_use_count"], 1490)
        self.assertEqual(case["validation"]["oracle_logical_use_count"], 1489)
        self.assertEqual(case["validation"]["spurious_targets"], [dropped])
        self.assertIn("use:" + dropped, reachable(case))
        self.assertIn("unknown:no-successor:" + dropped, reachable(case))

    def test_root_subsets_change_real_closure_context_and_model_input(self):
        full = self.cases["emptiness-all"]
        low = self.cases["emptiness-NOM-000825"]
        shared = self.cases["emptiness-NOM-001054+NOM-001120"]
        for case, expected in ((full, 1490), (low, 2), (shared, 831)):
            with self.subTest(case=case["id"]):
                self.assertEqual(sum(node.startswith("use:") for node in reachable(case)), expected)
                self.assertEqual(case["validation"]["selected_logical_use_count"], expected)
                candidate_atoms = {atom["id"] for atom in case["atoms"] if atom["id"].startswith("candidate:use:")}
                self.assertEqual(len(candidate_atoms), expected)
                self.assertEqual(case["validation"]["current_source"]["missing_paragraph_ids"], [])
                self.assertGreater(case["validation"]["current_source"]["paragraph_count"], 0)
                plan = solve_case(case)
                self.assertIn("resolve-context", plan["active_tasks"])
                self.assertIn("pending-C", plan["active_tasks"])
                self.assertIn("pending-A", plan["active_tasks"])
                self.assertFalse(plan["end_to_end_slo_proven"])
                self.assertTrue(all(row["target_status"] == "blocked-scope" for row in plan["frontier"]))
                self.assertTrue(all(row["model_input_bytes"] is None for row in plan["frontier"]))
                self.assertTrue(all(row["model_input_unknown_bytes"].get("report:pending-C") == 1 for row in plan["frontier"]))
        self.assertLess(low["validation"]["raw_bytes"], shared["validation"]["raw_bytes"])
        self.assertLess(shared["validation"]["raw_bytes"], full["validation"]["raw_bytes"])
        self.assertLess(shared["validation"]["factored_bytes"], shared["validation"]["raw_bytes"])

    def test_complete_frozen_window_sources_and_request_time_are_consumed(self):
        reader = cases._Evidence(ROOT)
        window = reader.document(cases.EMPTY + "source-window.json")
        professional = reader.document(cases.EMPTY + "professional-sources.json")
        encoded, bundles = cases._encoded, []

        def inspect_encoded(value):
            if isinstance(value, dict) and "uses" in value and "complete_producer_report" in value:
                bundles.append(value)
            return encoded(value)

        with mock.patch.object(cases, "_encoded", side_effect=inspect_encoded):
            low = cases.build_emptiness_case(ROOT, ["NOM-000825"], _reader=reader)
        self.assertEqual(len(bundles), 2)
        for bundle in bundles:
            self.assertEqual(bundle["complete_frozen_source_window"], window)
            self.assertEqual(bundle["complete_frozen_professional_sources"], professional)
            current = {row["paragraph_id"]: row for row in bundle["full_current_critical_source"]["paragraphs"]}
            for row in window["paragraphs"]:
                self.assertEqual(current[row["paragraph_id"]], row)
            self.assertTrue(all(row["actual_access"] for row in professional["sources"]))
        self.assertEqual(low["validation"]["raw_bytes"], len(encoded(bundles[0])))
        self.assertEqual(low["validation"]["factored_bytes"], len(encoded(bundles[1])))
        for case_id in ("emptiness-all", "emptiness-NOM-000825", "emptiness-NOM-001054+NOM-001120"):
            case = self.cases[case_id]
            shared = case["validation"]["shared_frozen_context"]
            self.assertEqual(shared["source_window_paragraph_count"], 87)
            self.assertEqual(shared["professional_source_count"], 2)
            atoms = {row["id"]: row for row in case["atoms"]}
            self.assertEqual(atoms["source:frozen-source-window"]["sha256"], cases._sha(encoded(window)))
            self.assertEqual(atoms["source:frozen-professional-sources"]["sha256"], cases._sha(encoded(professional)))
            tasks = {task["id"]: task for task in case["tasks"]}
            self.assertEqual(tasks["resolve-context"]["duration"]["kind"], "unknown")
            for task_id in ("prepare", "pending-C"):
                self.assertIn("resolve-context", {item["task"] for item in tasks[task_id]["depends_on"]})
            for task_id in ("prepare", "pending-C", "pending-A"):
                for representation in tasks[task_id]["representations"]:
                    self.assertIn("source:frozen-source-window", representation["covers"])
                    self.assertIn("source:frozen-professional-sources", representation["covers"])

    def test_condition_change_cannot_inherit_old_adjudication(self):
        altered = copy.deepcopy(self.cases["names-1122"])
        inherit = next(row for row in altered["obligations"] if row["mode"] == "inherit")
        inherit["current"]["conditions"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "changed content/conditions/responsibility"):
            solve_case(altered)
        original = solve_case(self.cases["names-1122"])
        self.assertEqual(len(original["obligations"]["inherited"]), 95)
        self.assertIsNone(original["frontier"][0]["decision"]["seconds"])

    def test_unattributed_material_is_not_lost_from_subset_context(self):
        for case in (self.cases["emptiness-all"], self.cases["emptiness-NOM-000825"]):
            self.assertTrue(case["validation"]["unmapped_full_context_retained_in_every_possible_subset"])
            unknown_targets = {edge["to"] for edge in case["edges"] if edge["kind"] == "unknown"}
            atoms = {atom["id"] for atom in case["atoms"]}
            for node in unknown_targets:
                if node.startswith("construction:"):
                    self.assertIn("condition:" + node, atoms)
                elif node.startswith("item-carrier:"):
                    self.assertIn("candidate:" + node, atoms)
            self.assertTrue(all(task.get("identity") is None for task in case["tasks"] if task["kind"] == "model"))
            self.assertEqual(case["contract"]["mode"], "research-hypothesis")

    def test_real_clock_cases_reproduce_exact_decision_not_invent_delivery(self):
        for name in cases.TIMINGS:
            case = self.cases["timing-" + name]
            answer = solve_case(case)
            with self.subTest(case=name):
                self.assertTrue(answer["search"]["complete"])
                for frontier in answer["frontier"]:
                    self.assertAlmostEqual(frontier["decision"]["seconds"], case["validation"]["exact_decision_clock_seconds"], places=6)
                    self.assertIsNone(frontier["delivery"]["seconds"])
                self.assertFalse(answer["end_to_end_slo_proven"])
        moment = self.cases["timing-residual-moment"]
        self.assertEqual(moment["validation"]["failed_phase"], "exact-responsibility-archival")
        self.assertFalse(moment["validation"]["publication_tested"])
        self.assertTrue(all("current-turn delta unknown" in task["usage_semantics"] for task in moment["tasks"] if task["kind"] == "model"))

    def test_no_literary_input_or_evidence_bytes_are_changed(self):
        for entry in self.built["evidence"]:
            raw = (ROOT / entry["path"]).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest().upper(), entry["sha256"])
            self.assertFalse(Path(entry["path"]).is_absolute())
        for case in self.cases.values():
            self.assertFalse(any(name.startswith("_") for name in case))

    def test_root_subset_must_stay_in_known_thirteen_item_scope(self):
        with self.assertRaisesRegex(ValueError, "nonempty subset"):
            cases.build_emptiness_case(ROOT, [])
        with self.assertRaisesRegex(ValueError, "nonempty subset"):
            cases.build_emptiness_case(ROOT, ["NOM-NOT-IN-CASE"])


if __name__ == "__main__":
    unittest.main()
