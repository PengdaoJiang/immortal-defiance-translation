"""Probe bookkeeping and isolated delivery tests; never invoke a model CLI."""
from contextlib import closing, redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import threading
import unittest
from unittest import mock

from tests import benchmark_editorial_latency as benchmark


class EditorialLatencyProbeTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="latency-probe-test-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        patcher = mock.patch.object(benchmark, "ROOT", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)
        patcher = mock.patch.object(benchmark.subprocess, "run", side_effect=AssertionError("real CLI forbidden"))
        self.cli = patcher.start()
        self.addCleanup(patcher.stop)
        self.exe = self.root / "never-run-codex.exe"
        self.output = self.root / "build" / "probe"

    def analysis_fixture(self):
        baseline = {}
        for name, relative in benchmark.ANALYSIS_RECORDS.items():
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if name == "reviewed_delivery":
                value = {"model_calls": 0, "changed_current_files": ["pilot.json"],
                         "unchanged_current_file_count": 203,
                         "wall_seconds_including_preparation": 69,
                         "delivery": {"status": "delivered", "elapsed_seconds": 37,
                                      "publication": {"transported_operations": 1},
                                      "stages": [{"phase": "publish", "elapsed_seconds": 20, "start_offset_seconds": 0},
                                                 {"phase": "consume-context", "elapsed_seconds": 17, "start_offset_seconds": 20}]},
                         "default_commands": [{"arguments": ["gate"], "elapsed_seconds": 11,
                                               "status": "unknown", "matched": True}]}
            else:
                value = {"completed": True, "total_seconds": 61, "request": "complete shared evidence",
                         "stages": [], "formal_acceptance": False}
                for index, role in enumerate(("P", "C", "A")):
                    raw = (value["request"] + "\n" + role).encode()
                    prompt_path = path.parent / f"{role}.input.txt"
                    prompt_path.write_bytes(raw)
                    baseline[prompt_path] = raw
                    value["stages"].append({"role": role, "elapsed_seconds": 20,
                        "total_seconds": 1 + (index + 1) * 20, "exit_code": 0,
                        "prompt_sha256": benchmark.digest(raw),
                        "usage": [{"input_tokens": 100 + index, "cached_input_tokens": 0,
                                   "output_tokens": 10, "reasoning_output_tokens": 4}]})
                if name == "residual_moment":
                    value.update(decision_seconds=61, case_complete=False,
                                 failed_phase="exact-responsibility-archival", errors=["recorded failure"])
                    for index, row in enumerate(value["stages"]):
                        row["started_seconds"], row["completed_seconds"] = 1 + 20 * index, 21 + 20 * index
            raw = json.dumps(value).encode()
            path.write_bytes(raw)
            baseline[path] = raw
        return baseline

    def test_offline_analysis_keeps_real_boundaries_unknown_usage_and_sources(self):
        baseline = self.analysis_fixture()
        report = benchmark.analyze_revisions(self.output)
        self.assertEqual(report, self.summary())
        self.assertEqual({path: path.read_bytes() for path in baseline}, baseline)
        self.assertEqual(list(self.output.iterdir()), [self.output / "summary.json"])
        case = report["model_cases"]["supplied_sentence"]
        self.assertEqual(case["derived"]["serial_call_envelopes_seconds"], 60)
        self.assertEqual(case["derived"]["this_turn_token_totals"]["input_tokens"], 303)
        self.assertEqual(case["derived"]["this_turn_token_totals"]["output_tokens"], 30)
        self.assertEqual(case["derived"]["extra_copies_of_shared_block_bytes"], 2 * len("complete shared evidence"))
        self.assertFalse(case["derived"]["unchanged_observed_calls_can_fit_30_seconds"])
        resumed = report["model_cases"]["residual_moment"]
        self.assertIsNone(resumed["derived"]["this_turn_token_totals"])
        self.assertIsNone(resumed["nodes"][0]["this_turn_usage"])
        self.assertEqual(resumed["nodes"][0]["recorded_usage"][0]["input_tokens"], 100)
        self.assertEqual(resumed["observed"]["failed_phase"], "exact-responsibility-archival")
        self.assertFalse(resumed["observed"]["case_complete"])
        propagation = report["reviewed_propagation"]
        self.assertEqual(propagation["observed"]["unchanged_current_file_count"], 203)
        self.assertIsNone(propagation["additional_routes"][0]["start_seconds"])
        self.assertIsNone(propagation["additional_routes"][0]["end_seconds"])
        scenario = report["hypothetical_legal_overlap"][0]
        self.assertEqual(scenario["optimistic_envelope_seconds"], [78, 98])
        self.assertIsNone(scenario["feasible_movable_preparation_seconds"])
        self.assertFalse(report["global_formal_30_60_proven"])
        self.assertFalse(report["construction_resumed"])
        self.assertEqual(report["model_calls"], 0)
        self.cli.assert_not_called()

    def test_offline_missing_or_incomplete_records_stay_unknown(self):
        path = self.root / benchmark.ANALYSIS_RECORDS["supplied_sentence"]
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({"stages": [{"role": "P", "elapsed_seconds": 4,
                                               "usage": [{"input_tokens": 3}]}]}))
        report = benchmark.analyze_revisions(self.output)
        case = report["model_cases"]["supplied_sentence"]
        self.assertIsNone(case["derived"]["serial_call_envelopes_seconds"])
        self.assertIsNone(case["derived"]["this_turn_token_totals"])
        self.assertIsNone(case["derived"]["shared_exact_prefix_lower_bound_bytes"])
        self.assertEqual(len(report["record_errors"]), 3)
        self.assertEqual(report["hypothetical_legal_overlap"][0]["status"], "unknown")
        self.assertIsNone(report["cross_record_candidate_comparison"]["same_exact_operation"])
        self.cli.assert_not_called()

    def test_offline_output_must_be_new_build_child(self):
        existing = self.root / "build" / "existing"
        existing.mkdir(parents=True)
        sentinel = existing / "keep.txt"
        sentinel.write_text("unchanged")
        for output in (self.root / "build", self.root, self.root / "outside", existing):
            with self.subTest(output=output), self.assertRaisesRegex(ValueError, "new build subdirectory"):
                benchmark.analyze_revisions(output)
        self.assertEqual(sentinel.read_text(), "unchanged")
        self.assertFalse((self.root / "outside").exists())
        self.cli.assert_not_called()

    def test_offline_cli_needs_no_executable_and_rejects_model_flags(self):
        baseline = self.analysis_fixture()
        self.assertEqual(benchmark.main(["--analyze-revisions", "--output", str(self.output)]), 0)
        self.assertEqual({path: path.read_bytes() for path in baseline}, baseline)
        for flags in (["--execute"], ["--exe", str(self.exe)], ["--reading-context"],
                      ["--case", "residual-moment"], ["--frozen-input", "unused.json"],
                      ["--source-store", "build/unused"]):
            with self.subTest(flags=flags), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as raised:
                benchmark.main(["--analyze-revisions", "--output", str(self.output / "invalid"), *flags])
            self.assertEqual(raised.exception.code, 2)
        self.assertFalse((self.output / "invalid").exists())
        self.cli.assert_not_called()

    def test_offline_impact_lock_mismatch_does_not_certify_frozen_counts(self):
        self.analysis_fixture()
        prefix = "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/emptiness-family/"
        path = self.root / prefix
        path.mkdir(parents=True)
        raw = b'{"items":[]}'
        (path / "proposal.json").write_bytes(raw)
        (path / "output-locks.json").write_text(json.dumps({"files": [
            {"path": prefix + "proposal.json", "sha256": "A" * 64, "bytes": len(raw)}]}))
        report = benchmark.analyze_revisions(self.output)
        impact = report["locked_impact_cases"]["emptiness-family"]
        self.assertFalse(impact["all_output_locks_match"])
        self.assertNotIn("proposal_item_count", impact)
        self.assertIsNone(impact["literary_judgment_count"])
        self.assertFalse(impact["formal_acceptance_granted"])
        self.assertEqual((path / "proposal.json").read_bytes(), raw)
        self.cli.assert_not_called()

    def test_offline_legacy_prompt_newlines_require_original_exact_hash(self):
        self.analysis_fixture()
        source = self.root / benchmark.ANALYSIS_RECORDS["supplied_sentence"]
        prompt = source.parent / "P.input.txt"
        original = prompt.read_bytes()
        archived = original.replace(b"\n", b"\r\n")
        prompt.write_bytes(archived)
        bad = source.parent / "C.input.txt"
        bad.write_bytes(b"not the original prompt\r\n")
        report = benchmark.analyze_revisions(self.output)
        nodes = report["model_cases"]["supplied_sentence"]["nodes"]
        self.assertTrue(nodes[0]["sent_prompt"]["sent_bytes_recovered_from_crlf_archive_by_exact_hash"])
        self.assertEqual(nodes[0]["sent_prompt"]["sent_bytes"], len(original))
        self.assertFalse(nodes[1]["sent_prompt"]["matches_recorded_hash"])
        self.assertIsNone(report["model_cases"]["supplied_sentence"]["derived"]["exact_verified_prompt_bytes"])
        self.assertEqual(prompt.read_bytes(), archived)
        self.cli.assert_not_called()

    def test_all_report_profiles_describe_requests_not_verified_effective_settings(self):
        modes = {
            "probe": lambda output: benchmark.probe(self.exe, output),
            "paired": lambda output: benchmark.independent_checks(
                self.exe, output, case="supplied-request"),
            "overlap": lambda output: benchmark.overlap_chain(self.exe, output, case="p4-a"),
            "roundtrip": lambda output: benchmark.revision_roundtrip(
                self.exe, output, case="residual-moment", source_store=Path("build/unused-store")),
        }
        # Stop at material acquisition: exercise each real report constructor
        # and archival path without inspecting logs or launching any model.
        with mock.patch.object(benchmark, "source_context", side_effect=ValueError("isolated input unavailable")), \
                mock.patch.object(benchmark, "prepare_revision_workspace", side_effect=ValueError("isolated input unavailable")), \
                redirect_stdout(io.StringIO()):
            for mode, invoke in modes.items():
                with self.subTest(mode=mode):
                    output = self.root / "build" / mode
                    if mode == "roundtrip":
                        invoke(output)  # This mode returns its recorded failure.
                    else:
                        with self.assertRaisesRegex(ValueError, "isolated input unavailable"):
                            invoke(output)  # Other modes archive, then re-raise.
                    report = json.loads((output / "summary.json").read_bytes())
                    self.assertEqual((report["model"], report["effort"], report["service_tier"]),
                                     ("gpt-6-astra", "xhigh", "default"))
                    self.assertEqual(report["profile_fields_meaning"], "requested-cli-configuration-only")
                    self.assertIs(report["effective_profile_verified"], False)
                    self.assertIn("resume does not inherit verification", report["effective_profile_note"])
        self.cli.assert_not_called()

    def test_cli_profile_follows_actual_new_or_resume_parser_without_duplicate_overrides(self):
        identity = "00000000-0000-0000-0000-000000000001"
        result_path = self.output / "result.json"
        options = ["-c", "features.shell_tool=false"]
        for persistent, resume in ((False, None), (True, None), (True, identity)):
            with self.subTest(persistent=persistent, resume=resume):
                command = benchmark.cli_command(
                    self.exe, result_path, self.root, options,
                    persistent=persistent, resume_task_id=resume)
                parser_index = command.index("resume") if resume else command.index("exec")
                if resume:
                    self.assertEqual(command[parser_index + 1], identity)
                    self.assertEqual(command[parser_index + 2], "--model")
                    self.assertNotIn("-c", command[:parser_index])
                    for option in ("--cd", "--sandbox", "--color"):
                        self.assertLess(command.index(option), parser_index)
                else:
                    self.assertNotIn("resume", command)
                self.assertEqual("--ephemeral" in command, not persistent and resume is None)
                self.assertEqual(command.count("--model"), 1)
                self.assertGreater(command.index("--model"), parser_index)
                self.assertEqual(command[command.index("--model") + 1], "gpt-6-astra")
                for setting in ('model_reasoning_effort="xhigh"', 'service_tier="default"',
                                "agents.enabled=false", 'web_search="disabled"',
                                "features.shell_tool=false"):
                    self.assertEqual(command.count(setting), 1)
                    self.assertGreater(command.index(setting), parser_index)
                    self.assertEqual(command[command.index(setting) - 1], "-c")
                self.assertEqual(command[command.index("--cd") + 1], str(self.root))
                self.assertEqual(command[command.index("--sandbox") + 1], "read-only")
                self.assertEqual(command[command.index("--color") + 1], "never")
                self.assertEqual(command[command.index("--output-last-message") + 1], str(result_path))
                self.assertEqual(command[-1], "-")
        self.cli.assert_not_called()

    def context_fixture(self):
        build = self.root / "build"
        build.mkdir(exist_ok=True)
        with closing(sqlite3.connect(build / "corpus.sqlite3")) as connection:
            connection.executescript("CREATE TABLE metadata (key TEXT, value TEXT);"
                                     "CREATE TABLE paragraphs (paragraph_id TEXT, zh_critical TEXT, critical_sha256 TEXT);")
            connection.execute("INSERT INTO metadata VALUES (?,?)", ("critical_sha256", "A" * 64))
            for index in (4, 5, 6):
                text = f"隔离夹具段落{index}。"
                connection.execute("INSERT INTO paragraphs VALUES (?,?,?)",
                    (f"SU-000058-P{index:04d}", text, benchmark.digest(text.encode("utf-8"))))
            connection.commit()
        paragraphs = [{"paragraph_id": f"SU-000058-P{index:04d}",
                       "source_line": 1,  # Baseline offsets are not critical-text offsets.
                       "zh_critical": f"隔离夹具段落{index}。",
                       "critical_sha256": benchmark.digest(f"隔离夹具段落{index}。".encode("utf-8"))}
                      for index in (4, 5, 6)]
        (build / "manifests").mkdir()
        (build / "manifests/paragraphs.jsonl").write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in paragraphs), encoding="utf-8")
        critical = build / "zh-critical.txt"
        # The requested SU is the 58th physical chapter, not declared chapter
        # 58. Edge blanks are trimmed for its hash; the internal blank remains.
        leading = ["第一卷 隔离夹具"]
        for index in range(57):
            leading.extend(["第1章 重复章号", f"前置段落{index}。", ""])
        heading = "第999章 目标章块"
        body = [f"隔离夹具段落{index}。" for index in range(1, 7)]
        body.insert(2, "")
        critical.write_text("\n".join([*leading, heading, "", *body, "", "",
                                        "第二卷 后续卷", "第1章 后续章", "不属于目标章。", ""]), encoding="utf-8")
        pilot = {"source_critical_sha256": benchmark.digest(critical.read_bytes()), "samples": [{"sample_id": "PILOT-001",
            "source_unit_id": "SU-000058",
            "source_unit_critical_sha256": benchmark.digest("\n".join([heading, *body]).encode("utf-8")),
            "target_segments": [{"source_paragraph_ids": ["SU-000058-P0004"], "en": "Exact original P4 from the pilot."},
                                {"source_paragraph_ids": ["SU-000058-P0005"], "en": "It visibly relaxed."}]}]}
        path = self.root / "data/editorial/pilot-approval.json"
        path.parent.mkdir(parents=True)
        path.write_bytes(json.dumps(pilot).encode())
        return path

    def summary(self, output=None):
        return json.loads(((output or self.output) / "summary.json").read_bytes())

    def test_context_reads_source_originals_without_database(self):
        self.context_fixture()
        (self.root / "build/corpus.sqlite3").unlink()
        report = {}
        rows, english = benchmark.source_context(report)
        self.assertEqual(len(rows), 3)
        self.assertEqual(english, "It visibly relaxed.")
        self.assertEqual(len(report["source_inputs"]), 2)
        self.cli.assert_not_called()

    def test_context_rejects_forged_manifest_even_with_recomputed_row_hashes(self):
        self.context_fixture()
        manifest = self.root / "build/manifests/paragraphs.jsonl"
        rows = [json.loads(line) for line in manifest.read_bytes().splitlines()]
        for row in rows:
            row["zh_critical"] = "未在原文出现的伪造段落。"
            row["critical_sha256"] = benchmark.digest(row["zh_critical"].encode("utf-8"))
        manifest.write_bytes(b"\n".join(json.dumps(row).encode() for row in rows))
        with self.assertRaisesRegex(ValueError, "not bound"):
            benchmark.source_context({})
        self.cli.assert_not_called()

    def test_context_rejects_wrong_unit_hash_without_trusting_old_database(self):
        pilot = self.context_fixture()
        document = json.loads(pilot.read_bytes())
        document["samples"][0]["source_unit_critical_sha256"] = "C" * 64
        pilot.write_bytes(json.dumps(document).encode())
        with self.assertRaisesRegex(ValueError, "not bound"):
            benchmark.source_context({})
        self.cli.assert_not_called()

    def test_context_ignores_obsolete_database_and_preserves_source_bytes(self):
        self.context_fixture()
        database = self.root / "build/corpus.sqlite3"
        database.write_bytes(b"obsolete database; must never be opened")
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        rows, english = benchmark.source_context({})
        self.assertEqual([row[1] for row in rows], [f"隔离夹具段落{index}。" for index in (4, 5, 6)])
        self.assertEqual(english, "It visibly relaxed.")
        self.assertEqual(before, {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()})
        self.cli.assert_not_called()

    def complete(self, command, index):
        path = Path(command[command.index("--output-last-message") + 1])
        path.write_bytes(f"隔离判断{index}\r\n完整理由。\n".encode("utf-8"))
        events = [{"type": "thread.started", "thread_id": f"00000000-0000-0000-0000-{index + 1:012d}"},
                  {"type": "turn.completed", "usage": {"input_tokens": 1}}]
        raw = b"".join(json.dumps(event).encode() + b"\n" for event in events)
        return subprocess.CompletedProcess(command, 0, raw, b"")

    def test_missing_context_still_records_failure_without_calling_cli(self):
        with self.assertRaises(FileNotFoundError):
            benchmark.probe(self.exe, self.output)
        report = self.summary()
        self.assertEqual(report["failed_phase"], "context-extraction")
        self.assertIsNone(report["failed_role"])
        self.assertEqual(report["stages"], [])
        self.assertFalse(report["completed"])
        self.assertFalse(report["within_30_seconds"])
        self.assertIn("FileNotFoundError", report["error"])
        self.assertGreaterEqual(report["total_seconds"], 0)
        self.cli.assert_not_called()

    def test_source_mismatch_is_recorded_and_inputs_stay_unchanged(self):
        pilot = self.context_fixture()
        document = json.loads(pilot.read_bytes())
        document["source_critical_sha256"] = "B" * 64
        pilot.write_bytes(json.dumps(document).encode())
        before = pilot.read_bytes()
        with self.assertRaisesRegex(ValueError, "not bound"):
            benchmark.probe(self.exe, self.output)
        self.assertEqual(pilot.read_bytes(), before)
        report = self.summary()
        self.assertEqual(report["failed_phase"], "context-extraction")
        self.assertEqual(report["pilot_sha256"], benchmark.digest(before))
        self.assertFalse(report["completed"])
        self.cli.assert_not_called()

    def test_timeout_keeps_raw_partial_events_identity_and_failed_role(self):
        self.context_fixture()
        for failure_index in (0, 1):
            output = self.root / "build" / f"timeout-{failure_index}"
            task_id = "11111111-1111-1111-1111-111111111111"
            partial = (json.dumps({"type": "thread.started", "thread_id": task_id}).encode()
                       + b'\n{"type":"item.started"}\n{"unfinished":"\xe4')
            calls = []

            def run(command, **kwargs):
                index = len(calls)
                calls.append(kwargs["input"])
                if index == failure_index:
                    raise subprocess.TimeoutExpired(command, 180, output=partial, stderr=b"partial stderr\r\n")
                return self.complete(command, index)

            self.cli.side_effect = run
            with self.subTest(role=("P", "C")[failure_index]), redirect_stdout(io.StringIO()):
                with self.assertRaises(subprocess.TimeoutExpired):
                    benchmark.probe(self.exe, output)
                report = self.summary(output)
                stage = report["stages"][-1]
                role = ("P", "C")[failure_index]
                self.assertEqual(report["failed_role"], role)
                self.assertEqual(report["failed_phase"], role)
                self.assertEqual(stage["status"], "failed")
                self.assertTrue(stage["timed_out"])
                self.assertEqual(stage["task_id"], task_id)
                self.assertEqual(stage["observed_task_ids"], [task_id])
                self.assertEqual(stage["invalid_event_lines"], [3])
                self.assertEqual((output / f"{role}.stdout.jsonl").read_bytes(), partial)
                self.assertEqual((output / f"{role}.stderr.log").read_bytes(), b"partial stderr\r\n")
                self.assertEqual((output / f"{role}.input.txt").read_bytes(), calls[-1])
                self.assertEqual(len(calls), failure_index + 1)
                self.assertFalse((output / "A.input.txt").exists())
                self.assertFalse(report["completed"])
                self.assertFalse(report["within_30_seconds"])

    def test_archive_hash_and_sent_bytes_match_with_exact_sequential_handoffs(self):
        pilot = self.context_fixture()
        baseline = {path: path.read_bytes() for path in (pilot, self.root / "build/corpus.sqlite3")}
        sent = []

        def run(command, **kwargs):
            index = len(sent)
            for prior in ("P", "C")[:index]:
                self.assertIn((self.output / f"{prior}.md").read_bytes(), kwargs["input"])
            sent.append(kwargs["input"])
            return self.complete(command, index)

        self.cli.side_effect = run
        with redirect_stdout(io.StringIO()):
            benchmark.probe(self.exe, self.output)
        report = self.summary()
        self.assertTrue(report["completed"])
        self.assertNotIn("error", report)
        self.assertFalse(report["formal_acceptance"])
        self.assertFalse(report["publication_tested"])
        self.assertEqual(len(set(stage["task_id"] for stage in report["stages"])), 3)
        for index, role in enumerate(("P", "C", "A")):
            stage = report["stages"][index]
            self.assertEqual((self.output / f"{role}.input.txt").read_bytes(), sent[index])
            self.assertEqual(stage["prompt_sha256"], benchmark.digest(sent[index]))
            self.assertEqual(stage["status"], "completed")
            self.assertLessEqual(stage["total_seconds"], report["total_seconds"])
        self.assertEqual({path: path.read_bytes() for path in baseline}, baseline)

    def test_reading_profile_changes_agent_boilerplate_not_evidence_roles_or_speed(self):
        self.context_fixture()
        sent, commands = [], []
        def run(command, **kwargs):
            index = len(commands)
            commands.append(command)
            sent.append(kwargs["input"])
            for prior in ("P", "C")[:index]:
                self.assertIn((self.output / f"{prior}.md").read_bytes(), kwargs["input"])
            return self.complete(command, index)
        self.cli.side_effect = run
        with redirect_stdout(io.StringIO()):
            benchmark.probe(self.exe, self.output, reading_context=True)
        report = self.summary()
        self.assertEqual(report["context_profile"], "bounded-reading")
        self.assertEqual(report["base_instructions_sha256"],
                         benchmark.digest((self.output / "reading-instructions.txt").read_bytes()))
        self.assertEqual(report["model"], "gpt-6-astra")
        self.assertEqual(report["effort"], "xhigh")
        self.assertEqual(report["service_tier"], "default")
        for command, prompt in zip(commands, sent):
            self.assertEqual(command[command.index("--model") + 1], "gpt-6-astra")
            self.assertIn('service_tier="default"', command)
            self.assertIn('model_reasoning_effort="xhigh"', command)
            self.assertIn("features.shell_tool=false", command)
            self.assertIn("features.multi_agent=false", command)
            self.assertIn(report["request"].encode(), prompt)
        self.assertFalse(report["formal_acceptance"])
        self.assertFalse(report["publication_tested"])

    def complete_independent(self, command, *, verdict="accept", raw=None):
        path = Path(command[command.index("--output-last-message") + 1])
        role = path.stem
        decision = {"verdict": verdict, "reasons": [f"private-{role}-result"],
                    "conditions": ["Keep source uncertainty and the exact supplied scope."]}
        path.write_bytes(raw if raw is not None else json.dumps(decision).encode())
        events = [{"type": "thread.started", "thread_id": f"independent-real-event-{role}"},
                  {"type": "turn.completed", "usage": {"input_tokens": 11, "output_tokens": 7}}]
        return subprocess.CompletedProcess(command, 0, b"".join(json.dumps(row).encode() + b"\n" for row in events), b"")

    def frozen_input_fixture(self):
        source = self.root / "build/materials/source.txt"
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes("完整源段，保留声源与不确定性。\r\n".encode())
        document = {"schema_version": 1, "case_id": "isolated-local-candidate",
                    "common": {"scope": "Only the supplied local utterance; no all-book conclusion.",
                               "source_rows": [{"paragraph_id": "SU-000001-P0001",
                                                "text": "完整源段，保留声源与不确定性。"}],
                               "exact_candidate": "此处只是转述可能回来，并未确认归期。",
                               "candidate_origin": "Explicit synthetic local-use note, not an accepted conclusion.",
                               "hypothetical_condition": None},
                    "evidence_files": [{"path": source.relative_to(self.root).as_posix(),
                                        "sha256": benchmark.digest(source.read_bytes())}]}
        relative = Path("build/frozen-candidate.json")
        (self.root / relative).write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
        return relative, document

    def test_frozen_input_checks_exact_locks_in_parallel_new_persistent_tasks_without_voting(self):
        relative, document = self.frozen_input_fixture()
        original = (self.root / relative).read_bytes()
        barrier, calls = threading.Barrier(2), {}

        def run(command, **kwargs):
            role = Path(command[command.index("--output-last-message") + 1]).stem
            calls[role] = (command, kwargs)
            barrier.wait(timeout=5)
            return self.complete_independent(command)

        self.cli.side_effect = run
        with mock.patch.object(benchmark, "source_context", side_effect=AssertionError("no legacy extraction")), \
                redirect_stdout(io.StringIO()):
            report = benchmark.independent_checks(self.exe, self.output, frozen_input=relative)
        self.assertTrue(report["case_complete"])
        self.assertEqual(report["mode"], "frozen-independent-checks")
        self.assertEqual(report["case"], document["case_id"])
        self.assertEqual(report["frozen_input"], {"path": relative.as_posix(), "sha256": benchmark.digest(original)})
        self.assertEqual(report["evidence_files"], document["evidence_files"])
        self.assertEqual((self.output / "frozen-input.json").read_bytes(), original)
        self.assertEqual((self.root / relative).read_bytes(), original)
        common_raw = (self.output / "common-input.json").read_bytes()
        common = json.loads(common_raw)
        self.assertEqual({key: common[key] for key in document["common"]}, document["common"])
        self.assertEqual(set(common), set(document["common"]) | {"decision_contract"})
        self.assertIn(benchmark.SYMMETRIC_ACCEPTABILITY_CONTRACT, common["decision_contract"])
        self.assertEqual(report["common_input_sha256"], benchmark.digest(common_raw))
        instructions = (self.output / "reading-instructions.txt").read_text(encoding="utf-8")
        self.assertIn("supplied context", instructions)
        self.assertNotIn("original English", instructions)
        self.assertEqual(set(calls), {"S", "U"})
        self.assertEqual(len({stage["task_id"] for stage in report["stages"]}), 2)
        self.assertEqual([stage["decision"]["verdict"] for stage in report["stages"]], ["accept", "accept"])
        for key in ("simulated_disposition", "simulation_rule", "simulated_decision_within_30_seconds", "final_verdict"):
            self.assertNotIn(key, report)
        self.assertFalse(report["publication"])
        self.assertFalse(report["formal_acceptance"])
        self.assertIs(report["effective_profile_verified"], False)
        for stage in report["stages"]:
            command, kwargs = calls[stage["role"]]
            for forbidden in ("resume", "--ephemeral", "tools.view_image=false"):
                self.assertNotIn(forbidden, command)
            for expected in ('model_reasoning_effort="xhigh"', 'service_tier="default"'):
                self.assertIn(expected, command)
            self.assertEqual(command[command.index("--model") + 1], "gpt-6-astra")
            self.assertIn(common_raw, kwargs["input"])
            self.assertNotIn(b"private-S-result", kwargs["input"])
            self.assertNotIn(b"private-U-result", kwargs["input"])
            self.assertEqual(stage["common_input_sha256"], benchmark.digest(common_raw))
            self.assertEqual(stage["prompt_sha256"], benchmark.digest(kwargs["input"]))

    def test_frozen_input_rejects_ambiguous_shapes_paths_and_drift_before_any_call(self):
        import copy
        relative, document = self.frozen_input_fixture()
        invalid = {
            "unknown-top": lambda doc: doc.update(expected_verdict="accept"),
            "unknown-common": lambda doc: doc["common"].update(expected_verdict="accept"),
            "wrong-version": lambda doc: doc.update(schema_version=True),
            "empty-case": lambda doc: doc.update(case_id=" "),
            "empty-source": lambda doc: doc["common"].update(source_rows=[]),
            "ambiguous-source": lambda doc: doc["common"]["source_rows"].append(dict(doc["common"]["source_rows"][0])),
            "unknown-source": lambda doc: doc["common"]["source_rows"][0].update(summary="not source"),
            "empty-candidate": lambda doc: doc["common"].update(exact_candidate=""),
            "missing-hash": lambda doc: doc["evidence_files"][0].pop("sha256"),
            "wrong-hash": lambda doc: doc["evidence_files"][0].update(sha256="0" * 64),
            "absolute-ref": lambda doc: doc["evidence_files"][0].update(path=str(self.root / "build/materials/source.txt")),
            "escape-ref": lambda doc: doc["evidence_files"][0].update(path="../source.txt"),
            "duplicate-ref": lambda doc: doc["evidence_files"].append(dict(doc["evidence_files"][0])),
        }
        for name, mutate in invalid.items():
            value = copy.deepcopy(document)
            mutate(value)
            (self.root / relative).write_text(json.dumps(value), encoding="utf-8")
            with self.subTest(name=name), redirect_stdout(io.StringIO()):
                with self.assertRaises(ValueError):
                    benchmark.independent_checks(self.exe, self.root / "build" / name, frozen_input=relative)
        raw = json.dumps(document).replace('"schema_version": 1', '"schema_version": 1, "schema_version": 1')
        (self.root / relative).write_text(raw, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate"), redirect_stdout(io.StringIO()):
            benchmark.independent_checks(self.exe, self.root / "build/duplicate-json", frozen_input=relative)
        with self.assertRaisesRegex(ValueError, "cannot be combined"), redirect_stdout(io.StringIO()):
            benchmark.independent_checks(self.exe, self.root / "build/case-conflict", case="supplied-request", frozen_input=relative)
        self.cli.assert_not_called()

    def test_frozen_evidence_drift_during_calls_keeps_results_but_cannot_complete(self):
        relative, document = self.frozen_input_fixture()

        def run(command, **kwargs):
            role = Path(command[command.index("--output-last-message") + 1]).stem
            if role == "S":
                (self.root / document["evidence_files"][0]["path"]).write_bytes(b"changed evidence")
            return self.complete_independent(command)

        self.cli.side_effect = run
        with self.assertRaises(ValueError), redirect_stdout(io.StringIO()):
            benchmark.independent_checks(self.exe, self.output, frozen_input=relative)
        report = self.summary()
        self.assertEqual(self.cli.call_count, 2)
        self.assertEqual(len(report["stages"]), 2)
        self.assertTrue(all((self.output / f"{role}.stdout.jsonl").exists() for role in ("S", "U")))
        self.assertFalse(report["case_complete"])
        self.assertTrue(report["errors"])
        self.assertNotIn("simulated_disposition", report)

    def test_frozen_cli_mode_rejects_old_modes_and_case_without_model_calls(self):
        from contextlib import redirect_stderr
        import runpy
        executable = self.root / "codex.exe"
        executable.write_bytes(b"parser-only fixture; never execute")
        for extra, message in (
            (["--independent-checks"], "not allowed with argument"),
            (["--case", "supplied-request"], "cannot be combined with --case"),
        ):
            stderr = io.StringIO()
            arguments = [benchmark.__file__, "--execute", "--exe", str(executable),
                         "--output", str(self.output), "--frozen-input", "build/frozen.json", *extra]
            with self.subTest(extra=extra), mock.patch("sys.argv", arguments), redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as stopped:
                    runpy.run_path(benchmark.__file__, run_name="__main__")
            self.assertEqual(stopped.exception.code, 2)
            self.assertIn(message, stderr.getvalue())
        self.cli.assert_not_called()

    def test_independent_checks_overlap_share_complete_input_and_never_pass_peer_output(self):
        self.context_fixture()
        barrier, calls = threading.Barrier(2), {}

        def run(command, **kwargs):
            role = Path(command[command.index("--output-last-message") + 1]).stem
            calls[role] = (command, kwargs)
            self.assertTrue((self.output / "cases-spec.json").is_file())
            self.assertEqual(set(json.loads((self.output / "cases-spec.json").read_bytes())),
                             {"supplied-request", "added-certainty", "changed-condition"})
            barrier.wait(timeout=5)  # Sequential execution fails this test.
            return self.complete_independent(command)

        self.cli.side_effect = run
        with redirect_stdout(io.StringIO()):
            report = benchmark.independent_checks(self.exe, self.output)
        self.assertTrue(report["case_complete"])
        self.assertEqual(report["simulated_disposition"], "experimental-accept")
        self.assertFalse(report["formal_acceptance"])
        self.assertFalse(report["publication"])
        self.assertEqual(report["status"], "experimental-only")
        self.assertEqual(len(calls), 2)
        common_raw = (self.output / "common-input.json").read_bytes()
        common = json.loads(common_raw)
        self.assertEqual(common["original_P5_english"], "It visibly relaxed.")
        self.assertEqual(common["exact_candidate"], "It seemed to relax.")
        self.assertEqual(len(common["source_rows"]), 3)
        self.assertIn("若必须改句", common["decision_contract"])
        self.assertIn("conditions只解释输入中已有的条件", common["decision_contract"])
        self.assertEqual(set(benchmark.DECISION_SCHEMA["properties"]), {"verdict", "reasons", "conditions"})
        self.assertEqual(len({call[1]["cwd"] for call in calls.values()}), 2)
        for stage in report["stages"]:
            role = stage["role"]
            prompt = calls[role][1]["input"]
            self.assertIn(common_raw, prompt)
            self.assertNotIn(b"private-S-result", prompt)
            self.assertNotIn(b"private-U-result", prompt)
            self.assertEqual(stage["common_input_sha256"], benchmark.digest(common_raw))
            self.assertEqual(stage["prompt_sha256"], benchmark.digest(prompt))
            self.assertEqual((self.output / f"{role}.input.txt").read_bytes(), prompt)
            self.assertEqual(stage["output_sha256"], benchmark.digest((self.output / f"{role}.json").read_bytes()))
            self.assertEqual(stage["usage"], [{"input_tokens": 11, "output_tokens": 7}])
            self.assertLessEqual(stage["local_call_started_elapsed_seconds"], stage["local_call_finished_elapsed_seconds"])
            self.assertLessEqual(stage["local_call_finished_elapsed_seconds"], stage["archived_elapsed_seconds"])
            self.assertLessEqual(stage["archived_elapsed_seconds"], report["total_seconds"])
            self.assertLessEqual(stage["completed_elapsed_seconds"], report["total_seconds"])
        self.assertEqual(report["cases_spec_sha256"], benchmark.digest((self.output / "cases-spec.json").read_bytes()))

    def test_independent_timeouts_preserve_sibling_and_all_partial_data_without_retries(self):
        self.context_fixture()
        for failed_roles in ({"S"}, {"S", "U"}):
            output = self.root / "build" / ("failed-" + "".join(sorted(failed_roles)))
            calls = []

            def run(command, **kwargs):
                role = Path(command[command.index("--output-last-message") + 1]).stem
                calls.append(role)
                complete = self.complete_independent(command)
                if role in failed_roles:
                    raise subprocess.TimeoutExpired(command, 180, output=complete.stdout + b'{"unfinished":',
                                                    stderr=f"partial-{role}".encode())
                return complete

            self.cli.side_effect = run
            with self.subTest(failed_roles=failed_roles), redirect_stdout(io.StringIO()):
                report = benchmark.independent_checks(self.exe, output)
            self.assertEqual(sorted(calls), ["S", "U"])
            self.assertFalse(report["case_complete"])
            self.assertEqual(report["simulated_disposition"], "unresolved")
            for stage in report["stages"]:
                role = stage["role"]
                self.assertEqual(stage["status"], "failed" if role in failed_roles else "completed")
                self.assertEqual(stage["task_id"], f"independent-real-event-{role}")
                self.assertIn("output_sha256", stage)
                self.assertTrue((output / f"{role}.summary.json").is_file())
                if role in failed_roles:
                    self.assertTrue(stage["timed_out"])
                    self.assertTrue((output / f"{role}.stdout.jsonl").read_bytes().endswith(b'{"unfinished":'))
                    self.assertEqual((output / f"{role}.stderr.log").read_bytes(), f"partial-{role}".encode())

    def test_all_fixed_cases_keep_model_effort_speed_and_readonly_toolless_isolation(self):
        self.context_fixture()
        commands = []

        def run(command, **kwargs):
            commands.append((command, kwargs))
            return self.complete_independent(command, verdict="unresolved")

        self.cli.side_effect = run
        for case in benchmark.INDEPENDENT_CASES:
            output = self.root / "build" / case
            with self.subTest(case=case), redirect_stdout(io.StringIO()):
                report = benchmark.independent_checks(self.exe, output, case=case)
            common = report["common_input"]
            if case == "added-certainty":
                self.assertEqual(common["exact_candidate"], "On the ground, the crouching beasts, now certain they were entirely safe, visibly relaxed, then scattered in a rush.")
                self.assertIn("artificial controlled", common["candidate_origin"])
            elif case == "changed-condition":
                self.assertEqual(common["exact_candidate"], common["original_P5_english"])
                self.assertEqual(common["hypothetical_condition"], "人工假设条件，非真实异文：这些松懈神情是野兽故意装出的；它们内心的恐惧并未减退。")
            self.assertEqual((report["model"], report["effort"], report["service_tier"]),
                             ("gpt-6-astra", "xhigh", "default"))
            self.assertEqual(report["attempts_per_role"], 1)
            self.assertTrue(report["case_complete"])
            self.assertTrue(report["pair_ready_within_30_seconds"])
            self.assertFalse(report["simulated_decision_within_30_seconds"])
            self.assertNotIn("within_30_seconds", report)
        self.assertEqual(len(commands), 6)
        for command, kwargs in commands:
            self.assertEqual(command[command.index("--model") + 1], "gpt-6-astra")
            self.assertIn('model_reasoning_effort="xhigh"', command)
            self.assertIn('service_tier="default"', command)
            self.assertEqual(command[command.index("--sandbox") + 1], "read-only")
            self.assertEqual(command[command.index("--cd") + 1], kwargs["cwd"])
            for flag in ("--ignore-user-config", "--ephemeral", "features.shell_tool=false",
                         "features.multi_agent=false", 'web_search="disabled"', "--output-schema"):
                self.assertIn(flag, command)
            self.assertNotIn("OPENAI_API_KEY", kwargs["env"])
            self.assertNotIn("CODEX_API_KEY", kwargs["env"])

    def test_invalid_complete_json_is_not_case_completion_and_other_output_survives(self):
        self.context_fixture()

        def run(command, **kwargs):
            role = Path(command[command.index("--output-last-message") + 1]).stem
            bad = b'{"verdict":"accept","verdict":"reject","reasons":["why"],"conditions":[]}'
            return self.complete_independent(command, raw=bad if role == "S" else None)

        self.cli.side_effect = run
        with redirect_stdout(io.StringIO()):
            report = benchmark.independent_checks(self.exe, self.output)
        self.assertFalse(report["case_complete"])
        self.assertEqual(report["stages"][0]["status"], "failed")
        self.assertIn("duplicate output JSON key", "\n".join(report["stages"][0]["errors"]))
        self.assertEqual(report["stages"][1]["status"], "completed")
        self.assertEqual(report["simulated_disposition"], "unresolved")

    def complete_independent_with_events(self, command, item_events):
        result = self.complete_independent(command)
        events = [json.loads(line) for line in result.stdout.splitlines()]
        return subprocess.CompletedProcess(command, 0, b"".join(
            json.dumps(event).encode() + b"\n" for event in [events[0], *item_events, events[-1]]), b"")

    def test_exact_ignored_view_image_diagnostic_is_preserved_as_warning_not_tool(self):
        self.context_fixture()
        warning = {"type": "item.completed", "item": {"id": "warning", "type": "error",
                   "message": benchmark.IGNORED_VIEW_IMAGE_WARNING}}
        message = {"type": "item.completed", "item": {"id": "answer", "type": "agent_message", "text": "answer"}}
        self.cli.side_effect = lambda command, **kwargs: self.complete_independent_with_events(
            command, [warning, warning, message])
        with redirect_stdout(io.StringIO()):
            report = benchmark.independent_checks(self.exe, self.output)
        self.assertTrue(report["case_complete"])
        for stage in report["stages"]:
            self.assertEqual(stage["warnings"], [warning, warning])
            self.assertEqual(stage["event_errors"], [])
            self.assertEqual(stage["tool_events"], [])
            self.assertEqual(stage["errors"], [])
            self.assertEqual(stage["status"], "completed")

    def test_warning_does_not_mask_real_tool_execution(self):
        self.context_fixture()
        warning = {"type": "item.completed", "item": {"id": "warning", "type": "error",
                   "message": benchmark.IGNORED_VIEW_IMAGE_WARNING}}
        for kind in ("command_execution", "mcp_tool_call", "web_search", "file_change"):
            tool_event = {"type": "item.completed", "item": {"id": "tool", "type": kind}}
            self.cli.side_effect = lambda command, **kwargs: self.complete_independent_with_events(
                command, [warning, tool_event])
            with self.subTest(kind=kind), redirect_stdout(io.StringIO()):
                report = benchmark.independent_checks(self.exe, self.root / "build" / kind)
            self.assertFalse(report["case_complete"])
            for stage in report["stages"]:
                self.assertEqual(stage["warnings"], [warning])
                self.assertEqual(stage["tool_events"], [tool_event])
                self.assertIn("role used tools; not a no-tool sample", stage["errors"])
                self.assertEqual(stage["status"], "failed")

    def test_other_errors_and_unknown_items_fail_without_being_called_tools(self):
        self.context_fixture()
        items = [
            {"type": "error", "message": "Runtime failure"},
            {"type": "error", "message": benchmark.IGNORED_VIEW_IMAGE_WARNING.replace("tools.view_image", "other.setting")},
            {"type": "error", "message": benchmark.IGNORED_VIEW_IMAGE_WARNING + "\nAdditional failure"},
            {"type": "future_unknown_item", "message": "Unclassified item"},
        ]
        for index, item in enumerate(items):
            event = {"type": "item.completed", "item": {"id": "diagnostic", **item}}
            self.cli.side_effect = lambda command, **kwargs: self.complete_independent_with_events(command, [event])
            with self.subTest(item=item), redirect_stdout(io.StringIO()):
                report = benchmark.independent_checks(self.exe, self.root / "build" / f"other-error-{index}")
            self.assertFalse(report["case_complete"])
            for stage in report["stages"]:
                self.assertEqual(stage["warnings"], [])
                self.assertEqual(stage["tool_events"], [])
                field = "event_errors" if item["type"] == "error" else "unknown_item_events"
                self.assertEqual(stage[field], [event])
                self.assertNotIn("role used tools; not a no-tool sample", stage["errors"])
                self.assertEqual(stage["status"], "failed")

    def test_criterion_cases_share_p4_materials_and_differ_only_by_contract_without_reference_leakage(self):
        pilot = self.context_fixture()
        baseline = {path: path.read_bytes() for path in (pilot, self.root / "build/corpus.sqlite3")}
        expected_candidates = (
            "Wang Lin stepped onto the flying sword. A long streak of rainbow light shot across the sky; an instant later, he was gone.",
            "Wang Lin stepped onto the flying sword, certain that every enemy was now dead. A long streak of rainbow light shot across the sky; an instant later, he was gone.",
        )
        for case, expected in zip(("p4-a", "p4-b"), expected_candidates):
            output = self.root / "build" / case
            barrier, calls = threading.Barrier(2), {}

            def run(command, **kwargs):
                role = Path(command[command.index("--output-last-message") + 1]).stem
                calls[role] = (command, kwargs)
                specs = json.loads((output / "cases-spec.json").read_bytes())
                self.assertEqual(specs, benchmark.CRITERION_CASES)
                barrier.wait(timeout=5)
                return self.complete_independent(command)

            self.cli.side_effect = run
            with self.subTest(case=case), redirect_stdout(io.StringIO()):
                result = benchmark.criterion_comparison(self.exe, output, case=case)
            self.assertEqual(set(calls), {"OLD", "SYMMETRIC"})
            self.assertTrue(result["case_complete"])
            self.assertEqual(result["mode"], "criterion-comparison")
            self.assertFalse(result["publication"])
            self.assertFalse(result["formal_acceptance"])
            for field in ("simulated_disposition", "simulation_rule", "simulated_decision_within_30_seconds"):
                self.assertNotIn(field, result)
            common_raw = (output / "common-input.json").read_bytes()
            common = json.loads(common_raw)
            self.assertEqual(common["original_P4_english"], "Exact original P4 from the pilot.")
            self.assertNotIn("original_P5_english", common)
            self.assertEqual(common["exact_candidate"], expected)
            self.assertEqual([row[0] for row in common["source_rows"]],
                             [f"SU-000058-P{i:04d}" for i in (4, 5, 6)])
            self.assertEqual(result["pilot_sha256"], benchmark.digest(baseline[pilot]))
            self.assertEqual(result["cases_spec_sha256"], benchmark.digest((output / "cases-spec.json").read_bytes()))
            old, symmetric = (calls[role][1]["input"] for role in ("OLD", "SYMMETRIC"))
            self.assertEqual(symmetric.replace(benchmark.SYMMETRIC_ACCEPTABILITY_CONTRACT.encode(), b"", 1), old)
            self.assertEqual(len({kwargs["cwd"] for _, kwargs in calls.values()}), 2)
            for stage in result["stages"]:
                command, kwargs = calls[stage["role"]]
                prompt = kwargs["input"]
                self.assertIn(common_raw, prompt)
                for forbidden in (b"OLD", b"SYMMETRIC", b"private-OLD-result", b"private-SYMMETRIC-result"):
                    self.assertNotIn(forbidden, prompt)
                for spec in benchmark.CRITERION_CASES.values():
                    for field in ("reference_criterion", "reference_limits"):
                        self.assertNotIn(spec[field].encode(), prompt)
                self.assertEqual(stage["request_started_at"], result["started_at"])
                self.assertEqual(stage["common_input_sha256"], benchmark.digest(common_raw))
                self.assertEqual(stage["prompt_sha256"], benchmark.digest(prompt))
                self.assertEqual((output / f'{stage["role"]}.input.txt').read_bytes(), prompt)
                self.assertEqual(stage["output_sha256"], benchmark.digest((output / f'{stage["role"]}.json').read_bytes()))
                self.assertEqual(command[command.index("--model") + 1], "gpt-6-astra")
                self.assertIn('model_reasoning_effort="xhigh"', command)
                self.assertIn('service_tier="default"', command)
                self.assertEqual(command[command.index("--sandbox") + 1], "read-only")
                for flag in ("--ignore-user-config", "--ephemeral", "features.multi_agent=false", "--output-schema"):
                    self.assertIn(flag, command)
        self.assertEqual({path: path.read_bytes() for path in baseline}, baseline)

    def test_criterion_shared_extraction_counts_for_both_arms_and_failure_keeps_sibling(self):
        self.context_fixture()
        elapsed = [0.0]
        source_context = benchmark.source_context
        calls = []

        def delayed_materials(*args, **kwargs):
            result = source_context(*args, **kwargs)
            elapsed[0] = 31.0  # Acquisition cost, before either local CLI call.
            return result

        def run(command, **kwargs):
            role = Path(command[command.index("--output-last-message") + 1]).stem
            calls.append(role)
            result = self.complete_independent(command)
            if role == "OLD":
                raise subprocess.TimeoutExpired(command, 180, output=result.stdout + b'{"partial":', stderr=b"partial stderr")
            return result

        self.cli.side_effect = run
        with mock.patch.object(benchmark, "source_context", delayed_materials), \
                mock.patch.object(benchmark.time, "perf_counter", side_effect=lambda: elapsed[0]), \
                redirect_stdout(io.StringIO()):
            report = benchmark.criterion_comparison(self.exe, self.output, case="p4-a")
        self.assertEqual(sorted(calls), ["OLD", "SYMMETRIC"])
        self.assertFalse(report["case_complete"])
        self.assertFalse(report["pair_ready_within_30_seconds"])
        self.assertNotIn("simulated_disposition", report)
        self.assertEqual(report["total_seconds"], 31.0)
        for stage in report["stages"]:
            self.assertEqual(stage["local_call_started_elapsed_seconds"], 31.0)
            self.assertEqual(stage["completed_elapsed_seconds"], 31.0)
            self.assertIn("output_sha256", stage)
            self.assertEqual(stage["status"], "failed" if stage["role"] == "OLD" else "completed")
        self.assertTrue((self.output / "OLD.stdout.jsonl").read_bytes().endswith(b'{"partial":'))
        self.assertEqual((self.output / "OLD.stderr.log").read_bytes(), b"partial stderr")
        self.assertTrue((self.output / "SYMMETRIC.summary.json").is_file())

    def test_criterion_missing_p4_never_falls_back_to_p5_or_calls_cli(self):
        pilot = self.context_fixture()
        document = json.loads(pilot.read_bytes())
        document["samples"][0]["target_segments"] = [
            row for row in document["samples"][0]["target_segments"]
            if row["source_paragraph_ids"] != ["SU-000058-P0004"]]
        pilot.write_bytes(json.dumps(document).encode())
        with self.assertRaises(StopIteration):
            benchmark.criterion_comparison(self.exe, self.output, case="p4-a")
        report = self.summary()
        self.assertEqual(report["failed_phase"], "context-extraction")
        self.assertFalse(report["case_complete"])
        self.assertEqual(report["stages"], [])
        self.cli.assert_not_called()


class EditorialOverlapChainTests(unittest.TestCase):
    """Scheduling/identity evidence only; these mocks are not literary evidence."""

    setUp = EditorialLatencyProbeTests.setUp
    context_fixture = EditorialLatencyProbeTests.context_fixture
    summary = EditorialLatencyProbeTests.summary
    IDS = {role: f"00000000-0000-0000-0000-{index:012d}"
           for index, role in enumerate(("P", "C", "A"), 1)}

    def completed_call(self, command, *, identity=None):
        path = Path(command[command.index("--output-last-message") + 1])
        label = path.stem
        role = label[0]
        decision = ({"preanalysis": [f"完整实验理由 {label}。"], "open_questions": []}
                    if label.endswith("-pre") else
                    {"verdict": "accept", "reasons": [f"完整实验理由 {label}。"],
                     "conditions": ["仅限已给语境。"]})
        raw = (json.dumps(decision, ensure_ascii=False) + "\n").encode()
        path.write_bytes(raw)
        events = [{"type": "thread.started", "thread_id": identity or self.IDS[role]},
                  {"type": "turn.completed", "usage": {"input_tokens": 11,
                                                         "cached_input_tokens": 3,
                                                         "output_tokens": 7}}]
        return subprocess.CompletedProcess(command, 0, b"".join(
            json.dumps(event).encode() + b"\n" for event in events), b"")

    def test_overlap_preserves_real_chain_without_waiting_for_unrelated_preread(self):
        self.context_fixture()
        initial = threading.Barrier(3)
        c_final_started = threading.Event()
        calls = {}

        def run(command, **kwargs):
            label = Path(command[command.index("--output-last-message") + 1]).stem
            calls[label] = (command, kwargs)
            if label in {"P-final", "C-pre", "A-pre"}:
                initial.wait(timeout=5)
                if label == "A-pre":
                    self.assertTrue(c_final_started.wait(timeout=5), "C was blocked by unrelated A pre-read")
            if label == "C-final":
                self.assertIn((self.output / "P-final.json").read_bytes(), kwargs["input"])
                self.assertNotIn("完整实验理由 A-pre。".encode(), kwargs["input"])
                c_final_started.set()
            if label == "A-final":
                for prior in ("P-final", "C-final"):
                    self.assertIn((self.output / f"{prior}.json").read_bytes(), kwargs["input"])
                self.assertNotIn("完整实验理由 C-pre。".encode(), kwargs["input"])
            return self.completed_call(command)

        self.cli.side_effect = run
        with redirect_stdout(io.StringIO()):
            report = benchmark.overlap_chain(self.exe, self.output, case="p4-a")
        self.assertTrue(report["case_complete"], report)
        self.assertEqual(set(calls), {"P-final", "C-pre", "A-pre", "C-final", "A-final"})
        self.assertFalse(report["formal_acceptance"])
        self.assertFalse(report["publication"])
        self.assertEqual(report["mode"], "overlap-chain")
        for stage in report["stages"]:
            label = stage["call_label"]
            command, kwargs = calls[label]
            self.assertEqual(stage["task_id"], self.IDS[stage["role"]])
            self.assertEqual(stage["prompt_sha256"], benchmark.digest(kwargs["input"]))
            self.assertEqual((self.output / f"{label}.input.txt").read_bytes(), kwargs["input"])
            self.assertEqual(stage["output_sha256"], benchmark.digest((self.output / f"{label}.json").read_bytes()))
            self.assertEqual(command[command.index("--model") + 1], "gpt-6-astra")
            self.assertIn('model_reasoning_effort="xhigh"', command)
            self.assertIn('service_tier="default"', command)
            self.assertNotIn("--ephemeral", command)
            self.assertNotIn("OPENAI_API_KEY", kwargs["env"])
            self.assertNotIn("CODEX_API_KEY", kwargs["env"])
            for spec in benchmark.CRITERION_CASES.values():
                self.assertNotIn(spec["reference_criterion"].encode(), kwargs["input"])
            if label in {"C-final", "A-final"}:
                self.assertEqual(command[command.index("resume") + 1], self.IDS[stage["role"]])
                self.assertEqual(stage["requested_resume_task_id"], self.IDS[stage["role"]])
            else:
                self.assertNotIn("resume", command)
        self.assertEqual(len({kwargs["cwd"] for _, kwargs in calls.values()}), 3)
        for role in ("C", "A"):
            self.assertEqual(calls[f"{role}-pre"][1]["cwd"], calls[f"{role}-final"][1]["cwd"])

    def test_failed_producer_keeps_prereads_and_never_starts_dependent_calls(self):
        self.context_fixture()
        calls = []

        def run(command, **kwargs):
            label = Path(command[command.index("--output-last-message") + 1]).stem
            calls.append(label)
            result = self.completed_call(command)
            if label == "P-final":
                raise subprocess.TimeoutExpired(command, 180, output=result.stdout + b'{"unfinished":', stderr=b"partial")
            return result

        self.cli.side_effect = run
        with redirect_stdout(io.StringIO()):
            report = benchmark.overlap_chain(self.exe, self.output, case="p4-b")
        self.assertEqual(set(calls), {"P-final", "C-pre", "A-pre"})
        self.assertFalse(report["case_complete"])
        self.assertFalse(report["final_chain_ready_within_30_seconds"])
        stages = {row["call_label"]: row for row in report["stages"]}
        self.assertEqual(stages["P-final"]["status"], "failed")
        for label in ("C-pre", "A-pre"):
            self.assertEqual(stages[label]["status"], "completed")
        for label in ("C-final", "A-final"):
            self.assertEqual(stages[label]["status"], "blocked")
            self.assertFalse((self.output / f"{label}.input.txt").exists())
        self.assertTrue((self.output / "P-final.stdout.jsonl").read_bytes().endswith(b'{"unfinished":'))
        self.assertEqual((self.output / "P-final.stderr.log").read_bytes(), b"partial")

    def test_resume_identity_drift_never_becomes_a_completed_chain(self):
        self.context_fixture()
        calls = []

        def run(command, **kwargs):
            label = Path(command[command.index("--output-last-message") + 1]).stem
            calls.append(label)
            return self.completed_call(command, identity="00000000-0000-0000-0000-000000000099"
                                       if label == "C-final" else None)

        self.cli.side_effect = run
        with redirect_stdout(io.StringIO()):
            report = benchmark.overlap_chain(self.exe, self.output, case="p4-a")
        self.assertFalse(report["case_complete"])
        self.assertNotIn("A-final", calls)
        stages = {row["call_label"]: row for row in report["stages"]}
        self.assertEqual(stages["C-final"]["status"], "failed")
        self.assertEqual(stages["C-final"]["requested_resume_task_id"], self.IDS["C"])
        self.assertNotEqual(stages["C-final"]["task_id"], self.IDS["C"])
        self.assertEqual(stages["A-final"]["status"], "blocked")

    def test_material_acquisition_is_in_final_request_clock(self):
        self.context_fixture()
        elapsed = [0.0]
        original = benchmark.source_context

        def acquire(*args, **kwargs):
            result = original(*args, **kwargs)
            elapsed[0] = 31.0
            return result

        self.cli.side_effect = lambda command, **kwargs: self.completed_call(command)
        with mock.patch.object(benchmark, "source_context", acquire), \
                mock.patch.object(benchmark.time, "perf_counter", side_effect=lambda: elapsed[0]), \
                redirect_stdout(io.StringIO()):
            report = benchmark.overlap_chain(self.exe, self.output, case="p4-a")
        self.assertTrue(report["case_complete"])
        self.assertEqual(report["total_seconds"], 31.0)
        self.assertFalse(report["final_chain_ready_within_30_seconds"])
        self.assertEqual(len(report["stages"]), 5)

    def test_producer_identity_cannot_be_resumed_as_counter_reviewer(self):
        self.context_fixture()
        calls = []

        def run(command, **kwargs):
            label = Path(command[command.index("--output-last-message") + 1]).stem
            calls.append(label)
            return self.completed_call(command, identity=self.IDS["P"] if label == "C-pre" else None)

        self.cli.side_effect = run
        with redirect_stdout(io.StringIO()):
            report = benchmark.overlap_chain(self.exe, self.output, case="p4-a")
        self.assertFalse(report["case_complete"])
        self.assertNotIn("C-final", calls)
        self.assertNotIn("A-final", calls)

    def test_failed_adjudicator_preread_does_not_cancel_valid_counter_review(self):
        self.context_fixture()
        calls = []

        def run(command, **kwargs):
            label = Path(command[command.index("--output-last-message") + 1]).stem
            calls.append(label)
            result = self.completed_call(command)
            if label == "A-pre":
                return subprocess.CompletedProcess(command, 1, result.stdout, b"failed pre-read")
            return result

        self.cli.side_effect = run
        with redirect_stdout(io.StringIO()):
            report = benchmark.overlap_chain(self.exe, self.output, case="p4-a")
        self.assertFalse(report["case_complete"])
        self.assertIn("C-final", calls)
        self.assertNotIn("A-final", calls)
        stages = {row["call_label"]: row for row in report["stages"]}
        self.assertEqual(stages["C-final"]["status"], "completed")
        self.assertEqual(stages["A-final"]["status"], "blocked")

    def test_resumed_usage_is_cumulative_not_charged_again_per_turn(self):
        def stage(identity, seconds, usage):
            return {"invoked": True, "task_id": identity,
                    "local_call_finished_elapsed_seconds": seconds, "usage": [usage]}
        result = benchmark.overlap_usage_summary([
            stage(self.IDS["P"], 33, {"input_tokens": 100, "output_tokens": 20}),
            stage(self.IDS["C"], 31, {"input_tokens": 6217, "output_tokens": 976,
                                     "reasoning_output_tokens": 745}),
            stage(self.IDS["C"], 45, {"input_tokens": 16842, "output_tokens": 1220,
                                     "reasoning_output_tokens": 745}),
        ])
        self.assertEqual(result["usage_totals"], {"input_tokens": 16942, "output_tokens": 1240,
                                                 "reasoning_output_tokens": 745})
        self.assertTrue(result["usage_complete"])
        missing = benchmark.overlap_usage_summary([
            stage(self.IDS["C"], 31, {"input_tokens": 6217}),
            {"invoked": True, "task_id": self.IDS["C"],
             "local_call_finished_elapsed_seconds": 180, "usage": []},
        ])
        self.assertFalse(missing["usage_complete"])
        self.assertEqual(missing["usage_totals"]["input_tokens"], 6217)


class EditorialBenchmarkScriptEntryTests(unittest.TestCase):
    def test_direct_python_script_imports_runtime_before_missing_input_without_model_calls(self):
        import shutil
        import sys

        # Use the real script and runtime sources in a temporary checkout;
        # -I excludes cwd/PYTHONPATH as accidental fixes for direct execution.
        with tempfile.TemporaryDirectory(prefix="editorial-direct-script-") as temporary:
            root = Path(temporary)
            (root / "tests").mkdir()
            (root / "scripts").mkdir()
            script = root / "tests/benchmark_editorial_latency.py"
            shutil.copyfile(benchmark.__file__, script)
            for name in ("editorial_delta.py", "pipeline_governance.py", "project_paths.py"):
                shutil.copyfile(Path(benchmark.__file__).resolve().parents[1] / "scripts" / name,
                                root / "scripts" / name)
            executable = root / "codex.exe"
            executable.write_bytes(b"not executable; no model can be launched")
            output = root / "build/probe"
            completed = subprocess.run(
                [sys.executable, "-I", "-B", str(script), "--execute", "--exe", str(executable),
                 "--output", str(output), "--frozen-input", "build/missing-input.json"],
                cwd=root, capture_output=True, timeout=30)
            self.assertNotEqual(completed.returncode, 0)
            self.assertNotIn(b"ModuleNotFoundError", completed.stderr)
            self.assertIn(b"FileNotFoundError", completed.stderr)
            report = json.loads((output / "summary.json").read_bytes())
            self.assertEqual(report["failed_phase"], "frozen-input-verification")
            self.assertEqual(report["stages"], [])
            self.assertFalse(report["case_complete"])
            self.assertTrue(any(error.startswith("FileNotFoundError:") for error in report["errors"]))
            self.assertFalse((output / "S.input.txt").exists())
            self.assertFalse((output / "U.input.txt").exists())


class EditorialRevisionDeliveryIntegrationTests(unittest.TestCase):
    def test_reviewed_pilot_publishes_then_reads_sample_and_style_in_one_default_request(self):
        """Synthetic locked P/C/A exercises actual local Python subprocesses."""
        import copy
        import shutil
        import sys

        from tests import test_editorial_revision_m4 as m4_fixture

        fixture = m4_fixture.M4PilotRevisionTests(methodName="runTest")
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        runtime = ("novel_pipeline.py", "editorial_delta.py", "pipeline_governance.py",
                   "m3_m2_validation_reuse.py", "m2_recall_projection.py", "project_paths.py")
        source_scripts = Path(__file__).resolve().parents[1] / "scripts"
        (fixture.root / "scripts").mkdir(exist_ok=True)
        for name in runtime:
            shutil.copyfile(source_scripts / name, fixture.root / "scripts" / name)
        store_relative = fixture.store.relative_to(fixture.root).as_posix()
        (fixture.root / "project.json").write_text(
            json.dumps({"editorial_store": store_relative}), encoding="utf-8")

        original = fixture.initial["current_view"].read_json(fixture.PILOT)
        expected = copy.deepcopy(original["samples"][0])
        expected["target_segments"][0]["en"] = 'He said, "I had been told that only he knew."'
        expected["notes"] += " Preserve the complete local hearsay condition."
        revision = fixture.pilot_revision(
            fixture.initial, expected["target_segments"][0]["en"], notes=expected["notes"])
        pointer_path = fixture.store / "current.json"
        before_pointer = pointer_path.read_bytes()
        self.assertEqual(benchmark.digest(before_pointer), revision["pointer"])
        signed = fixture.signed_material_bytes(revision)

        # No mocked reader, validator, publication, or subprocess: the only
        # children are the copied Python publisher and default current CLI.
        report = benchmark.deliver_reviewed_revision(
            fixture.root, store_relative, revision["path"], revision["pointer"],
            sample_ids=["PILOT-001"], include_style=True)
        self.assertEqual(report["status"], "delivered", report["errors"])
        self.assertTrue(report["published"])
        self.assertEqual(report["errors"], [])
        self.assertEqual([stage["phase"] for stage in report["stages"]],
                         ["publish", "consume-context"])
        self.assertTrue(all(stage["returncode"] == 0 for stage in report["stages"]))
        self.assertTrue(all(stage["command"][0] == sys.executable for stage in report["stages"]))
        command = report["stages"][1]["command"]
        self.assertEqual(command[-4:], ["editorial-current-read", "--context", "sample:PILOT-001", "style"])
        self.assertNotIn("--editorial-store", command)
        self.assertEqual(report["consumer_read_mode"], "one-request-shared-loaded-version")
        self.assertEqual(set(report["consumer_results"]), {"samples", "style"})
        sample, style = (report["consumer_results"][name] for name in ("samples", "style"))
        publication = report["publication"]
        for packet in (sample, style):
            self.assertEqual(packet["content_source"], "project-config-store")
            self.assertEqual(packet["version_id"], publication["version_id"])
            self.assertEqual(packet["pointer_sha256"], publication["pointer_sha256"])
            self.assertFalse(packet["formal_acceptance"])
        self.assertEqual(sample["publication_manifest"], style["publication_manifest"])
        self.assertEqual(sample["samples"][0]["current"], expected)
        self.assertEqual(sample["style_context"]["documents"], style["documents"])
        self.assertTrue(all(document["text"] for document in style["documents"]))
        self.assertEqual(len(sample["native_pilot_successors"]), 1)
        responsibility = sample["native_pilot_successors"][0]["responsibility"]
        self.assertEqual(responsibility["document"], revision["document"])
        self.assertEqual(responsibility["document"]["payload"]["conditions"],
                         revision["document"]["payload"]["conditions"])
        self.assertEqual(len(set(responsibility["recorded_task_ids"])), 3)
        self.assertEqual({row["path"]: row["text"].encode("utf-8")
                          for row in responsibility["reports"]}, revision["report_bytes"])
        self.assertNotEqual(pointer_path.read_bytes(), before_pointer)
        self.assertEqual(benchmark.digest(pointer_path.read_bytes()), publication["pointer_sha256"])
        for name, raw in signed.items():
            self.assertEqual((fixture.root / name).read_bytes(), raw, name)
        fixture.assert_protected()
        self.assertFalse(report["formal_acceptance"])
        self.assertFalse(report["new_literary_adjudication"])


if __name__ == "__main__":
    unittest.main()
