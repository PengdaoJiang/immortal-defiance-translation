"""Exact-operation factoring only; no model, installation or acceptance."""
import copy
import json
from pathlib import Path
import time
import unittest

from scripts import editorial_delta as delta


class ExactOperationFactorTests(unittest.TestCase):
    def fixture(self):
        first = {"op": "replace", "pointer": "/name", "before": "Old", "after": "New",
                 "reason": {"voice": "speaker estimate", "limit": ["conditional", "not attained"]}}
        second = {**first, "before": "Different old value"}
        return [
            {"source_key_sha256": "source-one", "current_line_1_based": 8,
             "cross_asset_mirrors": [{"asset": "other", "line": 4}],
             "complete_conditions": {"operations": "unrelated nested metadata", "exception": "only reported"},
             "operations": [first, second, copy.deepcopy(first)]},
            {"source_key_sha256": "source-two", "original_task_id": "/root/fixture",
             "operations": [dict(reversed(list(first.items())))]},
        ]

    def test_exact_roundtrip_preserves_metadata_types_and_both_orders(self):
        rows = self.fixture()
        result = delta.factor_exact_operations(rows)
        self.assertEqual(len(result["operation_pool"]), 2)
        self.assertEqual(delta.expand_exact_operations(result), rows)
        self.assertEqual(result["rows"][0]["operations"][0], result["rows"][0]["operations"][2])
        self.assertNotEqual(result["rows"][0]["operations"][0], result["rows"][0]["operations"][1])
        for row, compact in zip(rows, result["rows"]):
            self.assertEqual({k: v for k, v in row.items() if k != "operations"},
                             {k: v for k, v in compact.items() if k != "operations"})
        self.assertEqual(result["status"], "candidate-only")
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])

    def test_reproducible_pool_and_no_scalar_type_coercion(self):
        rows = self.fixture()
        reordered_keys = [{key: row[key] for key in reversed(list(row))} for row in rows]
        self.assertEqual(delta._encoded(delta.factor_exact_operations(rows)),
                         delta._encoded(delta.factor_exact_operations(reordered_keys)))
        typed = [{"operations": [{"after": value} for value in [True, 1, 1.0, "1", None, []]]}]
        result = delta.factor_exact_operations(typed)
        self.assertEqual(len(result["operation_pool"]), 6)
        self.assertEqual(delta._encoded(delta.expand_exact_operations(result)), delta._encoded(typed))
        self.assertEqual(delta.expand_exact_operations(delta.factor_exact_operations([])), [])

    def test_inputs_pool_and_expanded_occurrences_do_not_share_mutable_state(self):
        rows = self.fixture()
        before = copy.deepcopy(rows)
        factored = delta.factor_exact_operations(rows)
        self.assertEqual(rows, before)
        rows[0]["complete_conditions"]["exception"] = "changed input"
        rows[0]["operations"][0]["reason"]["voice"] = "changed input"
        self.assertEqual(delta.expand_exact_operations(factored), before)
        expanded = delta.expand_exact_operations(factored)
        expanded[0]["operations"][0]["reason"]["voice"] = "changed output"
        self.assertEqual(expanded[0]["operations"][2]["reason"]["voice"], "speaker estimate")
        self.assertEqual(delta.expand_exact_operations(factored), before)

    def test_missing_corrupt_unreferenced_and_reordered_content_is_rejected(self):
        good = delta.factor_exact_operations(self.fixture())
        key = good["rows"][0]["operations"][0]
        cases = []
        bad = copy.deepcopy(good); del bad["operation_pool"][key]; cases.append(bad)
        bad = copy.deepcopy(good); bad["operation_pool"][key]["after"] = "corrupt"; cases.append(bad)
        bad = copy.deepcopy(good); bad["rows"][0]["operations"][0] = "F" * 64; cases.append(bad)
        bad = copy.deepcopy(good); bad["rows"][0]["current_line_1_based"] = 9; cases.append(bad)
        bad = copy.deepcopy(good); bad["rows"].reverse(); cases.append(bad)
        bad = copy.deepcopy(good); bad["rows"][0]["operations"] = bad["rows"][0]["operations"][1:]; cases.append(bad)
        bad = copy.deepcopy(good); extra = {"after": "unreferenced"}
        bad["operation_pool"][delta._sha(delta._encoded(extra))] = extra; cases.append(bad)
        for field in ["formal_acceptance", "publishable"]:
            bad = copy.deepcopy(good); bad[field] = True; cases.append(bad)
        for index, bad in enumerate(cases):
            with self.subTest(case=index), self.assertRaises(delta.EditorialDeltaError):
                delta.expand_exact_operations(bad)

    def test_raw_duplicate_keys_and_non_json_coercions_are_rejected(self):
        for second in ['"same"', '"different"']:
            raw = '{"operations":[{"after":"same","after":' + second + '}]}'
            with self.subTest(raw=raw), self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate JSON key"):
                delta.factor_exact_operations([raw])
        good = delta.factor_exact_operations(self.fixture())
        raw = delta._encoded(good).decode()
        raw = raw.replace('"status":"candidate-only"', '"status":"candidate-only","status":"candidate-only"')
        with self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate JSON key"):
            delta.expand_exact_operations(raw)
        for row in [{"operations": (), "other": 1}, {"operations": [], 1: "integer key"},
                    {"operations": [{"after": float("nan")}]}, {"operations": [], "tuple": (1, 2)},
                    {"operations": ["not an object"]}, {"no_operations": True}]:
            with self.subTest(row=row), self.assertRaises(delta.EditorialDeltaError):
                delta.factor_exact_operations([row])

    def test_frozen_emptiness_all_rows_roundtrip_and_measure_compact_bytes(self):
        root = Path(__file__).resolve().parents[1]
        bundle = root / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/emptiness-family"
        source = bundle / "current-use-deltas.jsonl"
        if not source.exists():
            self.skipTest("local frozen bundle is not available")
        raw = source.read_bytes()
        locks = delta._json((bundle / "output-locks.json").read_bytes())
        lock = next(entry for entry in locks["files"] if entry["path"] == source.relative_to(root).as_posix())
        self.assertEqual(delta._sha(raw), lock["sha256"])
        raw_rows = raw.splitlines()
        rows = [delta._json(line) for line in raw_rows]
        started = time.perf_counter()
        factored = delta.factor_exact_operations(raw_rows)
        factor_seconds = time.perf_counter() - started
        started = time.perf_counter()
        expanded = delta.expand_exact_operations(factored)
        expand_seconds = time.perf_counter() - started
        self.assertEqual(delta._encoded(expanded), delta._encoded(rows))
        self.assertEqual(len(rows), 1490)
        self.assertEqual(sum(len(row["operations"]) for row in rows), 10290)
        self.assertEqual(len(factored["operation_pool"]), 407)
        self.assertEqual(sum(len(row.get("cross_asset_mirrors", [])) for row in expanded), 7)
        self.assertEqual(source.read_bytes(), raw)
        print(json.dumps({"measurement": "exact-operation-factor; bytes are not tokens or model latency",
            "rows": len(rows), "operations": 10290, "unique_operations": len(factored["operation_pool"]),
            "original_jsonl_bytes": len(raw), "original_compact_json_bytes": len(delta._encoded(rows)),
            "factored_compact_json_bytes": len(delta._encoded(factored)),
            "factor_seconds": round(factor_seconds, 6), "expand_seconds": round(expand_seconds, 6)}, ensure_ascii=False))


class ExactUseErrataPlanTests(unittest.TestCase):
    def fixture(self):
        asset = "build/fixture/current-uses.jsonl"
        rows, assignments = [], []
        after = {"name": "New", "conditions": ["speaker estimate", {"exception": None}], "certain": False}
        value_ref = delta._sha(delta._encoded(after))
        for index, before in enumerate(("Old", "Different old"), start=1):
            source = delta._sha(str(index).encode())
            record = {"association": {"source_key_sha256": source},
                      "raw_source": {"raw_record_sha256": delta._sha(b"source"), "full_zh": "完整原段"},
                      "current_projection": {"value": before, "other": "unchanged"}}
            lock = {"current_asset": asset, "current_asset_sha256": delta._sha(b"caller-verified asset"),
                    "source_key_sha256": source, "record_sha256": delta._sha(delta._encoded(record))}
            rows.append({**lock, "record": record, "current_line_1_based": index})
            metadata = {"current_asset": asset, "source_key_sha256": source,
                        "current_line_1_based": index, "raw_record_sha256": record["raw_source"]["raw_record_sha256"],
                        "complete_conditions": {"scope": "only this utterance", "unknown": None},
                        "origin": {"path": "build/fixture/locked-proposal.json", "sha256": delta._sha(b"proposal")}}
            assignments.append({"binding": lock, "row": metadata, "operations": [
                {"pointer": "/current_projection/value", "op": "replace", "after_ref": value_ref,
                 "reason": {"voice": "reported speech", "limits": ["not narrator certainty"]}}], "unresolved": []})
        return rows, {value_ref: after}, assignments

    def test_shared_value_and_real_before_compile_to_exact_original_operations(self):
        rows, pool, assignments = self.fixture()
        originals = copy.deepcopy((rows, pool, assignments))
        result = delta.plan_exact_use_errata(rows, pool, assignments)
        expanded = delta.expand_exact_operations(result["factored"])
        expected = []
        for current, assignment in zip(rows, assignments):
            operation = {key: value for key, value in assignment["operations"][0].items() if key != "after_ref"}
            operation.update(before=current["record"]["current_projection"]["value"], after=next(iter(pool.values())))
            expected.append({**assignment["row"], "operations": [operation]})
        self.assertEqual(delta._encoded(expanded), delta._encoded(expected))
        self.assertEqual((rows, pool, assignments), originals)
        self.assertEqual(len(pool), 1)
        self.assertNotEqual(expanded[0]["operations"][0]["before"], expanded[1]["operations"][0]["before"])
        self.assertEqual(result["status"], "candidate-only")
        self.assertTrue(result["all_assignments_resolved"])
        for field in ("formal_acceptance", "publishable", "asset_bytes_verified", "applicability_proven"):
            self.assertFalse(result[field], field)

    def test_absent_add_preserves_original_operation_shape_without_invented_flag(self):
        rows, pool, assignments = self.fixture()
        target = assignments[0]["operations"][0]
        target.update(pointer="/current_projection/missing", op="add", expected_before=None)
        result = delta.plan_exact_use_errata(rows, pool, assignments[:1])
        operation = delta.expand_exact_operations(result["factored"])[0]["operations"][0]
        self.assertIsNone(operation["before"])
        self.assertNotIn("before_is_absent", operation)
        self.assertNotIn("expected_before", operation)
        self.assertNotIn("missing", rows[0]["record"]["current_projection"])
        target["pointer"] = "/current_projection/value"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "absent object key"):
            delta.plan_exact_use_errata(rows, pool, assignments[:1])

    def test_unknown_material_is_retained_not_reported_as_no_change(self):
        rows, pool, assignments = self.fixture()
        unresolved = [{"condition": {"voice": None, "alternatives": [True, False]},
                       "source_window": ["完整原文", "相邻段"], "reason": "not decided", "origin": assignments[0]["row"]["origin"]}]
        assignments[0].update(operations=[], unresolved=unresolved)
        result = delta.plan_exact_use_errata(rows, pool, assignments)
        self.assertFalse(result["all_assignments_resolved"])
        self.assertEqual(result["unresolved"], [{key: assignments[0][key] for key in ("binding", "row", "unresolved")}])
        self.assertEqual(delta.expand_exact_operations(result["factored"])[0]["operations"], [])
        self.assertEqual(len(delta.expand_exact_operations(result["factored"])[1]["operations"]), 1)
        assignments[0]["unresolved"][0]["source_window"].clear()
        self.assertEqual(result["unresolved"][0]["unresolved"][0]["source_window"], ["完整原文", "相邻段"])

    def test_scope_hash_and_locator_drift_fail_closed(self):
        def changed_binding(rows, pool, assignments):
            assignments[0]["binding"]["record_sha256"] = "0" * 64
        def changed_record(rows, pool, assignments):
            rows[0]["record"]["current_projection"]["value"] = "drift"
        def changed_identity(rows, pool, assignments):
            rows[0]["record"]["association"]["source_key_sha256"] = "0" * 64
            rows[0]["record_sha256"] = delta._sha(delta._encoded(rows[0]["record"]))
        def changed_asset(rows, pool, assignments):
            assignments[0]["binding"] = {**assignments[0]["binding"], "current_asset": "build/other.jsonl"}
        def changed_asset_hash(rows, pool, assignments):
            assignments[0]["binding"] = {**assignments[0]["binding"], "current_asset_sha256": "0" * 64}
        def changed_line(rows, pool, assignments):
            assignments[0]["row"]["current_line_1_based"] = 99
        def changed_provenance(rows, pool, assignments):
            assignments[0]["row"]["raw_record_sha256"] = "0" * 64
        def missing_provenance(rows, pool, assignments):
            rows[0]["record"]["raw_source"] = None
            rows[0]["record_sha256"] = delta._sha(delta._encoded(rows[0]["record"]))
            assignments[0]["binding"]["record_sha256"] = rows[0]["record_sha256"]
        for change in (changed_binding, changed_record, changed_identity, changed_asset, changed_asset_hash,
                       changed_line, changed_provenance, missing_provenance):
            with self.subTest(change=change.__name__):
                args = self.fixture()
                change(*args)
                with self.assertRaises(delta.EditorialDeltaError):
                    delta.plan_exact_use_errata(*args)

    def test_optional_before_assertion_is_exact_and_each_operation_uses_baseline(self):
        rows, pool, assignments = self.fixture()
        assignments[0]["operations"][0]["expected_before"] = "Old"
        delta.plan_exact_use_errata(rows, pool, assignments)
        assignments[0]["operations"][0]["expected_before"] = next(iter(pool.values()))
        with self.assertRaisesRegex(delta.EditorialDeltaError, "expected before"):
            delta.plan_exact_use_errata(rows, pool, assignments)
        assignments[0]["operations"][0].pop("expected_before")
        assignments[0]["operations"].append({"pointer": "/current_projection/value/name", "op": "replace",
                                           "after_ref": next(iter(pool))})
        with self.assertRaisesRegex(delta.EditorialDeltaError, "does not uniquely locate"):
            delta.plan_exact_use_errata(rows, pool, assignments)

    def test_conflicting_and_ancestor_targets_reject_identical_occurrences_remain(self):
        rows, pool, assignments = self.fixture()
        assignments[0]["operations"] *= 2
        good = delta.plan_exact_use_errata(rows, pool, assignments[:1])
        self.assertEqual(len(delta.expand_exact_operations(good["factored"])[0]["operations"]), 2)
        self.assertEqual(len(good["factored"]["operation_pool"]), 1)
        other = copy.deepcopy(assignments[0])
        ref = delta._sha(delta._encoded("Conflicting")); pool[ref] = "Conflicting"
        other["operations"] = [{**other["operations"][0], "after_ref": ref}]
        with self.assertRaisesRegex(delta.EditorialDeltaError, "conflicting"):
            delta.plan_exact_use_errata(rows, pool, [assignments[0], other])
        other["operations"][0]["pointer"] = "/current_projection"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "ancestor"):
            delta.plan_exact_use_errata(rows, pool, [assignments[0], other])

    def test_pool_corruption_ambiguity_and_unsafe_target_reject(self):
        rows, pool, assignments = self.fixture()
        ref = next(iter(pool))
        with self.assertRaisesRegex(delta.EditorialDeltaError, "hash mismatch"):
            delta.plan_exact_use_errata(rows, {ref: "corrupt"}, assignments)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "missing locked value"):
            delta.plan_exact_use_errata(rows, {}, assignments)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate JSON key"):
            delta.plan_exact_use_errata(rows, '{"' + ref + '":null,"' + ref + '":null}', assignments)
        assignments[0]["binding"]["current_asset"] = "../escape.jsonl"
        with self.assertRaisesRegex(delta.EditorialDeltaError, "unsafe path"):
            delta.plan_exact_use_errata(rows, pool, assignments)

    def test_returned_occurrences_do_not_alias_inputs_or_each_other(self):
        rows, pool, assignments = self.fixture()
        result = delta.plan_exact_use_errata(rows, pool, assignments)
        before = delta.expand_exact_operations(result["factored"])
        pool[next(iter(pool))]["conditions"].clear()
        assignments[0]["operations"][0]["reason"].clear()
        self.assertEqual(delta.expand_exact_operations(result["factored"]), before)
        expanded = delta.expand_exact_operations(result["factored"])
        expanded[0]["operations"][0]["after"]["conditions"].clear()
        self.assertTrue(expanded[1]["operations"][0]["after"]["conditions"])
        self.assertEqual(delta.expand_exact_operations(result["factored"]), before)


if __name__ == "__main__":
    unittest.main()
