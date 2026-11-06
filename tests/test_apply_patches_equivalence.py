"""Differential check against the frozen per-record algorithm, including errors."""
from dataclasses import asdict
import random
import types
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from tests import reference_apply_patches as reference


class ApplyPatchesEquivalenceTests(unittest.TestCase):
    def outcome(self, function, lines, patches):
        with mock.patch.object(p, "load_json", return_value={}), \
                mock.patch.object(p, "validate_patch_ledger", return_value=patches):
            try:
                records, log = function(lines, {"patches_path": "unused.json"})
                return "success", [asdict(record) for record in records], log
            except p.PipelineError as exc:
                return "error", str(exc)

    def compare(self, lines, patches):
        old = types.FunctionType(reference.reference_apply_patches.__code__, vars(p))
        expected = self.outcome(old, lines, patches)
        global_only = types.FunctionType(reference.global_count_reference_apply_patches.__code__, vars(p))
        self.assertEqual(expected, self.outcome(global_only, lines, patches))
        line_anchor = types.FunctionType(reference.line_anchor_reference_apply_patches.__code__, vars(p))
        self.assertEqual(expected, self.outcome(line_anchor, lines, patches))
        self.assertEqual(expected, self.outcome(p.apply_patches, lines, patches))
        return expected

    def global_patch(self, identifier, expected, replacement, count=1, dependencies=()):
        return {"patch_id": identifier, "kind": "replace_global", "expected": expected,
                "replacement": replacement, "expected_occurrences": count,
                "reason": "differential fixture", "depends_on": list(dependencies)}

    def test_nonoverlapping_counts_and_cross_record_boundaries(self):
        for lines, expected, count in ((["aaaa"], "aa", 2), (["aaa", "aaa"], "aa", 2),
                                       (["ab", "cd"], "bc", 1), (["a", "a"], "aa", 1),
                                       (["", "aaa", ""], "a", 3)):
            with self.subTest(lines=lines, expected=expected):
                outcome = self.compare(lines, [self.global_patch("G1", expected, "z", count)])
                if expected in ("bc",) or lines == ["a", "a"]:
                    self.assertEqual("error", outcome[0])

    def test_separator_inside_replacements_and_ordered_dependencies(self):
        self.compare(["a", "x"], [self.global_patch("G1", "a", "x\0x"),
                     self.global_patch("G2", "x", "z", 3, ["G1"])])
        self.compare(["a", "x"], [self.global_patch("G1", "a", "x\0x"),
                     self.global_patch("G2", "x", "z", 3)])
        self.compare(["abc"], [self.global_patch("G1", "a", "ab"),
                     self.global_patch("G2", "abb", "z", 1, ["G1"])])
        self.compare(["abc"], [self.global_patch("G1", "a", "z", 1, ["missing"])])

    def test_expected_separator_and_unicode_are_exact_not_normalized(self):
        for value in ("\0", "\x01", "\x02", "\x03", "\x1f", "\uffff", "王林", "🙂", "e\u0301", "é", "a\nb", "a\rb"):
            with self.subTest(value=value):
                self.compare([value, "prefix" + value + "suffix"],
                             [self.global_patch("G1", value, "replacement", 2)])
        self.compare(["e\u0301"], [self.global_patch("G1", "é", "x")])

    def test_no_safe_separator_uses_original_counts(self):
        value = "\0\x01\x02\x03\x1f\uffff"
        patches = [self.global_patch("G1", value, "z")]
        records = [p.LineRecord(1, value, value)]
        self.assertIsNone(p._global_patch_count_text(records, patches))
        self.compare([value], patches)

    def test_line_patch_splits_anchor_errors_and_provenance_remain_equal(self):
        split = {"patch_id": "L1", "kind": "replace_line", "source_line": 1,
                 "expected": "a", "replacement": ["x", "x"], "reason": "split"}
        self.compare(["a", "x"], [split, self.global_patch("G1", "x", "y", 3, ["L1"])])
        self.compare(["a", "x"], [split, {"patch_id": "L2", "kind": "replace_text", "source_line": 1,
                     "expected": "x", "replacement": "y", "reason": "ambiguous split", "expected_occurrences": 1}])
        self.compare(["a"], [{**split, "expected": "wrong"}])
        self.compare(["a"], [])

    def test_seeded_random_mixed_phrases_and_failure_counts(self):
        rng = random.Random(20261105)
        alphabet = "aab王🙂\0\x01"
        for case in range(250):
            lines = ["".join(rng.choices(alphabet, k=rng.randrange(0, 15))) for _ in range(rng.randrange(1, 7))]
            current, patches = list(lines), []
            for index in range(rng.randrange(1, 7)):
                expected = "".join(rng.choices(alphabet, k=rng.randrange(1, 4)))
                replacement = "".join(rng.choices(alphabet, k=rng.randrange(1, 5)))
                count = sum(line.count(expected) for line in current)
                dependencies = [patches[-1]["patch_id"]] if patches and rng.choice([True, False]) else []
                patch = self.global_patch(f"G{index}", expected, replacement,
                                          max(1, count + (case % 17 == 0)), dependencies)
                patches.append(patch)
                current = [line.replace(expected, replacement) for line in current]
            with self.subTest(case=case):
                self.compare(lines, patches)

    def test_out_of_order_anchors_preserve_physical_positions_and_split_provenance(self):
        def split(identifier, line, expected, values):
            return {"patch_id": identifier, "kind": "replace_line", "source_line": line,
                    "expected": expected, "replacement": values, "reason": "position fixture"}
        patches = [split("L4", 4, "delta", ["D1", "D2"]),
                   split("L1", 1, "alpha", ["A1", "A2"]),
                   split("L3", 3, "gamma", ["G"]),
                   split("L2", 2, "beta", ["B"]),
                   self.global_patch("G1", "D", "E", 2)]
        result = self.compare(["alpha", "beta", "gamma", "delta"], patches)
        self.assertEqual(["A1", "A2", "B", "G", "E1", "E2"], [row["text"] for row in result[1]])
        self.assertEqual([1, 1, 2, 3, 4, 4], [row["source_line"] for row in result[1]])
        self.assertEqual([0, 1, 0, 0, 0, 1], [row["split_part"] for row in result[1]])
        self.assertEqual(["L4", "G1"], result[1][-1]["patch_ids"])
        for line in (-1, 0, 3):
            error = self.compare(["alpha", "beta"], [split("L1", 1, "alpha", ["A", "B", "C"]),
                                 split("bad", line, "x", ["Y"])])
            self.assertIn(f"expected one record for source line {line}, got 0", error[1])

    def test_repeated_single_split_anchor_and_raw_identity_errors_match(self):
        split = {"patch_id": "L1", "kind": "replace_line", "source_line": 1,
                 "expected": "a", "replacement": ["x"], "reason": "single split"}
        text = {"patch_id": "L2", "kind": "replace_text", "source_line": 1,
                "expected": "x", "replacement": "y", "expected_occurrences": 1, "reason": "followup"}
        result = self.compare(["a"], [split, text])
        self.assertEqual("a", result[1][0]["raw"])
        self.assertEqual("y", result[1][0]["text"])
        self.assertEqual(["L1", "L2"], result[1][0]["patch_ids"])
        self.compare(["a"], [split, {**split, "patch_id": "L2", "expected": "x"}])
        self.compare(["a"], [split, {**split, "patch_id": "L2"}])
        self.compare(["a"], [{**split, "replacement": []}, text])
        self.compare(["a"], [{**split, "replacement": ["x", "y"]}, text])

    def test_seeded_random_line_groups_then_global_layer(self):
        rng = random.Random(20261106)
        alphabet = "aab王🙂"
        for case in range(300):
            lines = ["".join(rng.choices(alphabet, k=rng.randrange(1, 9)))
                     for _ in range(rng.randrange(1, 13))]
            groups, patches = [[line] for line in lines], []
            order = list(range(1, len(lines) + 1))
            rng.shuffle(order)
            for line in order[:rng.randrange(1, len(lines) + 1)]:
                current = groups[line - 1][0]
                if rng.choice([True, False]):
                    replacement = ["".join(rng.choices(alphabet, k=rng.randrange(1, 6)))
                                   for _ in range(rng.randrange(0, 4))]
                    patches.append({"patch_id": f"L{line}", "kind": "replace_line", "source_line": line,
                                    "expected": current, "replacement": replacement, "reason": "random split"})
                    groups[line - 1] = replacement
                else:
                    expected = rng.choice(current)
                    replacement = rng.choice(alphabet)
                    patches.append({"patch_id": f"L{line}", "kind": "replace_text", "source_line": line,
                                    "expected": expected, "replacement": replacement,
                                    "expected_occurrences": current.count(expected), "reason": "random text"})
                    groups[line - 1] = [current.replace(expected, replacement)]
            count = sum(text.count("a") for group in groups for text in group)
            if count:
                patches.append(self.global_patch("G1", "a", "Z", count))
            if case % 3 == 0:
                line = rng.choice(order)
                patches.append({"patch_id": "repeat", "kind": "replace_text", "source_line": line,
                                "expected": "a", "replacement": "z", "expected_occurrences": 1,
                                "reason": "repeated anchor before global phase"})
            with self.subTest(case=case):
                self.compare(lines, patches)

    def test_hit_separator_excludes_source_expected_and_replacement(self):
        records = [p.LineRecord(1, "a\0b", "a\0b"), p.LineRecord(2, "c", "c")]
        text, view = p._global_patch_hit_view(records, [self.global_patch("G1", "a", "x")])
        self.assertEqual("a\0b\x01c", text)
        self.assertIsNotNone(view)
        records = [p.LineRecord(1, "a", "a"), p.LineRecord(2, "b", "b")]
        text, view = p._global_patch_hit_view(records, [self.global_patch("G1", "a", "\0")])
        self.assertEqual("a\x01b", text)
        self.assertIsNotNone(view)
        controls = "\0\x01\x02\x03\x1f\uffff"
        for lines, replacement in ((["a" + controls, "b"], "x"), (["a", "b"], controls)):
            records = [p.LineRecord(i, value, value) for i, value in enumerate(lines, 1)]
            patches = [self.global_patch("G1", "a", replacement)]
            self.assertIsNone(p._global_patch_hit_view(records, patches)[1])
            self.compare(lines, patches)

    def test_hit_rows_use_nonoverlapping_counts_and_skip_only_nonmatching_records(self):
        lines = ["aaa", "aaaaa", "a"]
        records = [p.LineRecord(i, value, value) for i, value in enumerate(lines, 1)]
        patches = [self.global_patch("G1", "aa", "z", 3)]
        text, view = p._global_patch_hit_view(records, patches)
        self.assertEqual([0, 1], p._global_patch_hit_rows(records, text, "aa", 3, view))
        self.assertIsNone(p._global_patch_hit_rows(records, text, "aa", 4, view))
        self.compare(lines, patches)

    def test_hit_offsets_refresh_after_every_length_changing_patch(self):
        patches = [self.global_patch("G1", "a", "long🙂"),
                   self.global_patch("G2", "b", "BB", 4),
                   self.global_patch("G3", "BB", "中x", 4, ["G2"]),
                   self.global_patch("G4", "中", "!", 5, ["G3"])]
        result = self.compare(["ab", "中", "bbb"], patches)
        self.assertEqual(["long🙂!x", "!", "!x!x!x"], [row["text"] for row in result[1]])

    def test_uncertain_hit_mapping_and_update_failure_fall_back_to_real_records(self):
        lines = ["aaa", "b", "aa"]
        patches = [self.global_patch("G1", "aa", "zz", 2),
                   self.global_patch("G2", "zz", "c", 2, ["G1"])]
        original_view = p._global_patch_hit_view
        def corrupt_view(*args):
            text, view = original_view(*args)
            view["ends"] = [999999] * len(args[0])
            return text, view
        with mock.patch.object(p, "_global_patch_hit_view", side_effect=corrupt_view):
            self.compare(lines, patches)
        with mock.patch.object(p, "_global_patch_hit_rows", return_value=None):
            self.compare(lines, patches)
        with mock.patch.object(p, "_update_global_patch_hit_view", return_value=False):
            self.compare(lines, patches)

    def test_seeded_successful_chains_refresh_hit_offsets_repeatedly(self):
        rng = random.Random(20261108)
        alphabet = "aab王🙂\0\x01\x02"
        for case in range(500):
            lines = ["".join(rng.choices(alphabet, k=rng.randrange(1, 18)))
                     for _ in range(rng.randrange(1, 9))]
            current, patches = list(lines), []
            for index in range(rng.randrange(2, 11)):
                line = rng.choice(current)
                start = rng.randrange(len(line))
                expected = line[start:start + rng.randrange(1, min(4, len(line) - start) + 1)]
                replacement = "".join(rng.choices(alphabet, k=rng.randrange(1, 7)))
                if replacement == expected:
                    replacement += "Z"
                count = sum(value.count(expected) for value in current)
                dependencies = [patches[-1]["patch_id"]] if patches else []
                patches.append(self.global_patch(f"G{index}", expected, replacement, count, dependencies))
                current = [value.replace(expected, replacement) for value in current]
            with self.subTest(case=case):
                result = self.compare(lines, patches)
                self.assertEqual("success", result[0])
                self.assertEqual(current, [row["text"] for row in result[1]])

    def test_search_code_lock_includes_new_counting_helper(self):
        source = p.Path(p.__file__).read_text(encoding="utf-8")
        modified = source.replace('return separator.join(record.text for record in records)',
                                  'return separator.join(record.raw for record in records)', 1)
        self.assertNotEqual(p._corpus_search_code_fingerprint(source), p._corpus_search_code_fingerprint(modified))
