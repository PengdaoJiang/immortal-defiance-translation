"""Offline runner boundary tests. Real model/CLI execution is forbidden."""
from contextlib import redirect_stderr
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from unittest import mock

from tests import editorial_subspace_experiment as experiment


def fixture_case():
    return {
        "phase": "heldout-private-marker",
        "evaluation": {"known_issue": "private-answer-marker"},
        "provenance": {"future_report": "private-future-path-marker"},
        "request": "Evaluate the supplied local candidate.",
        "scope": {"item_ids": ["NOM-TEST"], "formal_acceptance": False},
        "documents": [
            {"id": "D-SOURCE", "kind": "source", "text": "原文的完整句子。"},
            {"id": "D-CANDIDATE", "kind": "candidate", "text": "A complete supplied candidate."},
        ],
    }


def response(dimensions):
    return {"assessments": [{
        "dimension": dimension, "disposition": "supported",
        "reason": "Supported under the supplied local conditions.",
        "evidence": [{"document_id": "D-SOURCE", "quote": "原文的完整句子。"}],
        "affected_document_ids": ["D-CANDIDATE"], "next_action": "No additional local change.",
    } for dimension in dimensions], "stop_recommendation": "ready"}


def compact_response(dimensions):
    inline = response(dimensions)
    rows = []
    for assessment in inline["assessments"]:
        rows.append({key: value for key, value in assessment.items() if key != "evidence"}
                    | {"evidence_ids": ["E1"]})
    return {"evidence": [{"id": "E1", "document_id": "D-SOURCE", "quote": "原文的完整句子。"}],
            "assessments": rows, "stop_recommendation": inline["stop_recommendation"]}


def event_bytes(extra=()):
    events = [
        {"type": "thread.started", "thread_id": "019fffff-aaaa-7bbb-8ccc-123456789abc"},
        {"type": "item.completed", "item": {"type": "agent_message", "text": "result"}},
        *extra,
        {"type": "turn.completed", "usage": {"input_tokens": 23, "output_tokens": 17}},
    ]
    return b"\n".join(json.dumps(event).encode("utf-8") for event in events) + b"\n"


class SubspaceExperimentHarnessTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="editorial-subspace-harness-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.exe = self.root / "codex.exe"
        self.packet = experiment.model_packet(fixture_case())
        patcher = mock.patch.object(experiment.subprocess, "run", side_effect=AssertionError("real CLI forbidden"))
        self.cli = patcher.start()
        self.addCleanup(patcher.stop)

    def successful_cli(self, dimensions=experiment.DIMENSIONS, *, extra_events=(), compact=False):
        def complete(command, **kwargs):
            result_path = Path(command[command.index("--output-last-message") + 1])
            payload = compact_response(dimensions) if compact else response(dimensions)
            result_path.write_bytes(experiment.encoded(payload))
            return subprocess.CompletedProcess(command, 0, event_bytes(extra_events), b"")
        return complete

    def test_packet_whitelists_only_model_fields(self):
        self.assertEqual(set(self.packet), {"request", "scope", "documents"})
        rendered = experiment.make_prompt(self.packet, "complete", "v1").decode("utf-8")
        for private in ("heldout-private-marker", "private-answer-marker", "private-future-path-marker"):
            self.assertNotIn(private, rendered)
        self.assertIn("原文的完整句子。", rendered)
        self.cli.assert_not_called()

    def test_packet_rejects_missing_or_labelled_documents(self):
        for value in ({"request": "x", "scope": {}},
                      {"request": "x", "scope": {}, "documents": []},
                      {"request": "x", "scope": {}, "documents": [
                          {"id": "D", "kind": "source", "text": "x", "expected_answer": "private"}]}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                experiment.model_packet(value)
        self.cli.assert_not_called()

    def test_each_prompt_assigns_exact_dimensions_and_same_full_packet(self):
        for variant in ("v1", "v2"):
            for view in ("complete", *experiment.DIMENSIONS):
                with self.subTest(variant=variant, view=view):
                    prompt = experiment.make_prompt(self.packet, view, variant).decode("utf-8")
                    instructions, raw_packet = prompt.split("\n材料：\n", 1)
                    self.assertEqual(json.loads(raw_packet), self.packet)
                    self.assertIn("每维恰好给一项整体assessment", instructions)
                    expected = experiment.DIMENSIONS if view == "complete" else (view,)
                    for dimension in experiment.DIMENSIONS:
                        self.assertEqual(instructions.count(dimension + ": "), int(dimension in expected))
                    self.assertIn("不是正式交付许可", instructions)
        self.cli.assert_not_called()

    def test_prompt_versions_change_judgment_guidance_not_source_packet(self):
        old = experiment.make_prompt(self.packet, "complete", "v1").decode()
        new = experiment.make_prompt(self.packet, "complete", "v2").decode()
        self.assertNotEqual(old, new)
        self.assertNotIn("不要求候选胜过其他译法", old)
        self.assertIn("不要求候选胜过其他译法", new)
        self.assertIn("每项以evidence([{document_id,quote}])", old)
        self.assertNotIn("evidence_ids", old)
        self.assertIn("顶层evidence为共享引文表", new)
        self.assertIn("evidence_ids", new)
        self.assertIn("不列只读源文或书外证据", new)
        self.assertEqual(old.split("\n材料：\n", 1)[1], new.split("\n材料：\n", 1)[1])
        for view, version in (("voting", "v1"), ("complete", "v3")):
            with self.assertRaises(ValueError):
                experiment.make_prompt(self.packet, view, version)
        self.cli.assert_not_called()

    def test_success_archives_actual_events_and_does_not_claim_verified_profile(self):
        self.cli.side_effect = self.successful_cli()
        output = self.root / "success"
        stage = experiment.run_call(self.exe, output, self.packet, "complete", "v1", timeout=37)
        self.cli.assert_called_once()
        self.assertEqual(stage["status"], "completed")
        self.assertEqual(stage["result"], response(experiment.DIMENSIONS))
        self.assertEqual(stage["usage"], [{"input_tokens": 23, "output_tokens": 17}])
        self.assertEqual(stage["requested_model"], "gpt-6-astra")
        self.assertEqual(stage["requested_effort"], "xhigh")
        self.assertEqual(stage["requested_service_tier"], "default")
        self.assertFalse(stage["effective_profile_verified"])
        self.assertFalse(stage["formal_acceptance"])
        self.assertEqual(stage["output_contract"], "inline-evidence-v1")
        self.assertEqual(stage, json.loads((output / "call-summary.json").read_bytes()))
        self.assertEqual((output / "call.stdout.jsonl").read_bytes(), event_bytes())
        self.assertEqual(stage["prompt_sha256"], experiment.sha((output / "input.txt").read_bytes()))
        self.assertEqual(self.cli.call_args.kwargs["timeout"], 37)

    def test_environment_and_command_disable_keys_history_and_tools(self):
        captured = {}
        success = self.successful_cli(("source_meaning",), compact=True)

        def check(command, **kwargs):
            captured.update(command=command, env=kwargs["env"], cwd=kwargs["cwd"])
            self.assertTrue(Path(kwargs["cwd"]).is_dir())
            self.assertNotEqual(Path(kwargs["cwd"]), experiment.ROOT)
            return success(command, **kwargs)

        self.cli.side_effect = check
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "do-not-forward-A", "CODEX_API_KEY": "do-not-forward-B", "SUBSPACE_TEST_MARKER": "keep"}):
            stage = experiment.run_call(self.exe, self.root / "environment", self.packet, "source_meaning", "v2")
        self.assertEqual(stage["status"], "completed")
        self.assertNotIn("OPENAI_API_KEY", captured["env"])
        self.assertNotIn("CODEX_API_KEY", captured["env"])
        self.assertEqual(captured["env"]["SUBSPACE_TEST_MARKER"], "keep")
        command = captured["command"]
        for arg in ("--ignore-user-config", "--ephemeral", "--no-daemon", "--output-schema", "agents.enabled=false",
                    'web_search="disabled"', 'model_reasoning_effort="xhigh"', 'service_tier="default"',
                    "features.shell_tool=false", "features.apps=false", "features.multi_agent=false",
                    "features.memories=false", "features.code_mode.enabled=false"):
            self.assertIn(arg, command)
        self.assertEqual(command[command.index("--model") + 1], "gpt-6-astra")
        self.assertEqual(command[command.index("--sandbox") + 1], "read-only")
        self.assertNotIn("resume", command)
        self.assertNotIn("ultrafast", " ".join(command).lower())
        self.assertFalse(Path(captured["cwd"]).exists())
        self.cli.assert_called_once()

    def test_v2_shared_evidence_expands_but_original_output_is_preserved(self):
        self.cli.side_effect = self.successful_cli(compact=True)
        output = self.root / "compact-success"
        stage = experiment.run_call(self.exe, output, self.packet, "complete", "v2")
        self.cli.assert_called_once()
        self.assertEqual(stage["status"], "completed")
        self.assertEqual(stage["output_contract"], "shared-evidence-v2")
        self.assertEqual(stage["result"], response(experiment.DIMENSIONS))
        raw = (output / "result.json").read_bytes()
        self.assertEqual(json.loads(raw), compact_response(experiment.DIMENSIONS))
        self.assertEqual(stage["output_sha256"], experiment.sha(raw))
        schema = json.loads((output / "schema.json").read_bytes())
        self.assertIn("evidence", schema["properties"])
        assessment_properties = schema["properties"]["assessments"]["items"]["properties"]
        self.assertIn("evidence_ids", assessment_properties)
        self.assertNotIn("evidence", assessment_properties)
        self.assertFalse(stage["formal_acceptance"])

    def test_v2_readonly_source_and_evidence_targets_fail_without_retry(self):
        for index, kind in enumerate(("source", "evidence")):
            with self.subTest(kind=kind):
                self.cli.reset_mock()
                packet = experiment.model_packet(fixture_case())
                packet["documents"].append({"id": "D-READONLY", "kind": kind, "text": "只读材料。"})
                payload = compact_response(("source_meaning",))
                payload["assessments"][0]["affected_document_ids"] = ["D-READONLY"]

                def invalid_target(command, **kwargs):
                    output_path = Path(command[command.index("--output-last-message") + 1])
                    output_path.write_bytes(experiment.encoded(payload))
                    return subprocess.CompletedProcess(command, 0, event_bytes(), b"")

                self.cli.side_effect = invalid_target
                output = self.root / f"readonly-target-{index}"
                stage = experiment.run_call(self.exe, output, packet, "source_meaning", "v2")
                self.cli.assert_called_once()
                self.assertEqual(stage["status"], "failed")
                self.assertTrue(any("read-only evidence" in error for error in stage["errors"]))
                self.assertEqual(json.loads((output / "result.json").read_bytes()), payload)

    def test_v2_inline_payload_cannot_silently_bypass_compact_contract(self):
        self.cli.side_effect = self.successful_cli()
        stage = experiment.run_call(self.exe, self.root / "wrong-v2-contract", self.packet, "complete", "v2")
        self.cli.assert_called_once()
        self.assertEqual(stage["status"], "failed")
        self.assertEqual(stage["output_contract"], "shared-evidence-v2")
        self.assertTrue(stage["errors"])

    def test_nonzero_failure_retained_without_retry(self):
        self.cli.return_value = subprocess.CompletedProcess([], 2, event_bytes(), b"explicit failure")
        self.cli.side_effect = None
        output = self.root / "failure"
        stage = experiment.run_call(self.exe, output, self.packet, "complete", "v1")
        self.cli.assert_called_once()
        self.assertEqual(stage["status"], "failed")
        self.assertEqual(stage["exit_code"], 2)
        self.assertNotIn("result", stage)
        self.assertEqual((output / "call.stderr.log").read_bytes(), b"explicit failure")
        self.assertTrue(stage["errors"])

    def test_timeout_keeps_partial_bytes_without_retry_or_false_success(self):
        partial = b'{"type":"thread.started","thread_id":"partial-id"}\n{"type":'
        self.cli.side_effect = subprocess.TimeoutExpired(["never-run"], 1, output=partial, stderr=b"partial stderr")
        output = self.root / "timeout"
        stage = experiment.run_call(self.exe, output, self.packet, "complete", "v1", timeout=1)
        self.cli.assert_called_once()
        self.assertEqual(stage["status"], "failed")
        self.assertIn("timeout; no retry", stage["errors"])
        self.assertIsNone(stage["exit_code"])
        self.assertEqual((output / "call.stdout.jsonl").read_bytes(), partial)
        self.assertEqual((output / "call.stderr.log").read_bytes(), b"partial stderr")
        self.assertNotIn("result", stage)

    def test_tool_use_invalidates_otherwise_successful_call(self):
        tool = {"type": "item.completed", "item": {"type": "command_execution", "command": "forbidden"}}
        self.cli.side_effect = self.successful_cli(extra_events=(tool,))
        stage = experiment.run_call(self.exe, self.root / "tool", self.packet, "complete", "v1")
        self.cli.assert_called_once()
        self.assertEqual(stage["status"], "failed")
        self.assertEqual(stage["tool_events"], [tool])
        self.assertNotIn("result", stage)

    def test_missing_duplicate_or_wrong_assigned_dimension_fails_without_retry(self):
        examples = (("complete", ("source_meaning", "rendering")),
                    ("complete", (*experiment.DIMENSIONS, "source_meaning")),
                    ("source_meaning", ("rendering",)))
        for index, (view, dimensions) in enumerate(examples):
            with self.subTest(view=view, dimensions=dimensions):
                self.cli.reset_mock()
                self.cli.side_effect = self.successful_cli(dimensions)
                stage = experiment.run_call(self.exe, self.root / f"coverage-{index}", self.packet, view, "v1")
                self.cli.assert_called_once()
                self.assertEqual(stage["status"], "failed")
                self.assertTrue(any("exactly its assigned dimensions" in error for error in stage["errors"]))

    def test_missing_parallel_lane_is_not_ready_and_no_replacement_call(self):
        def simulated(exe, output, packet, view, variant):
            if view == "rendering":
                return {"view": view, "status": "failed", "prompt_bytes": 10, "errors": ["timeout"]}
            return {"view": view, "status": "completed", "prompt_bytes": 10, "result": response((view,))}

        with mock.patch.object(experiment, "run_call", side_effect=simulated) as run:
            result = experiment.run_arm(self.exe, self.root / "missing-lane", self.packet, "parallel", "v1")
        self.assertEqual(run.call_count, 3)
        self.assertFalse(result["calls_complete"])
        self.assertEqual(result["input_bytes"], 30)
        self.assertEqual(result["fusion"]["missing_dimensions"], ["rendering"])
        self.assertEqual(result["fusion"]["fused_stop_recommendation"], "need_evidence")
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publication"])
        self.cli.assert_not_called()

    def test_parallel_lanes_actually_overlap_and_each_is_assigned_once(self):
        barrier = threading.Barrier(3)

        def simulated(exe, output, packet, view, variant):
            barrier.wait(timeout=3)
            return {"view": view, "status": "completed", "prompt_bytes": 10, "result": response((view,))}

        with mock.patch.object(experiment, "run_call", side_effect=simulated) as run:
            result = experiment.run_arm(self.exe, self.root / "parallel", self.packet, "parallel", "v2")
        self.assertEqual(run.call_count, 3)
        self.assertEqual({call.args[3] for call in run.call_args_list}, set(experiment.DIMENSIONS))
        self.assertTrue(result["calls_complete"])
        self.assertEqual(result["fusion"]["fused_stop_recommendation"], "ready")
        self.assertEqual(len(result["fusion"]["unique_evidence"]), 1)
        self.assertFalse(result["fusion"]["formal_acceptance"])
        self.cli.assert_not_called()

    def test_complete_arm_uses_one_call_and_same_fusion(self):
        simulated = {"view": "complete", "status": "completed", "prompt_bytes": 11,
                     "result": response(experiment.DIMENSIONS)}
        with mock.patch.object(experiment, "run_call", return_value=simulated) as run:
            result = experiment.run_arm(self.exe, self.root / "single", self.packet, "complete", "v1")
        run.assert_called_once()
        self.assertEqual(run.call_args.args[3], "complete")
        self.assertTrue(result["calls_complete"])
        self.assertEqual(result["input_bytes"], 11)
        self.assertEqual(result["fusion"]["fused_stop_recommendation"], "ready")
        self.assertFalse(result["fusion"]["formal_acceptance"])
        self.cli.assert_not_called()

    def test_cli_requires_explicit_execute(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as failure:
            experiment.main(["--exe", str(self.exe), "--output", str(self.root / "not-created"),
                             "--phase", "heldout", "--variant", "v1"])
        self.assertNotEqual(failure.exception.code, 0)
        self.assertFalse((self.root / "not-created").exists())
        self.cli.assert_not_called()


if __name__ == "__main__":
    unittest.main()
