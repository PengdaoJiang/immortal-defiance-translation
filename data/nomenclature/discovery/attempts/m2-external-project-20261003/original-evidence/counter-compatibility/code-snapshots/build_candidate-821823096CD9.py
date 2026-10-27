"""Generate minimal candidate code and patches, without changing project files."""
import ast
import difflib
import hashlib
import re
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent

def replace_once(text, old, new):
    assert text.count(old) == 1, (text.count(old), old[:100])
    return text.replace(old, new, 1)

def diff(relative, before, after):
    patch = ''.join(difflib.unified_diff(before.splitlines(keepends=True), after.splitlines(keepends=True), fromfile='a/'+relative, tofile='b/'+relative))
    (JOB / (Path(relative).name+'.patch')).write_text(patch, encoding='utf-8', newline='\n')

def main():
    evidence = JOB / 'M2-RECOVERY-M1-SOURCE-SUCCESSOR-20261003.json'
    digest = hashlib.sha256(evidence.read_bytes()).hexdigest().upper()
    name = 'scripts/m2_recovery_successor.py'
    before = (ROOT / name).read_text(encoding='utf-8')
    after = replace_once(before, 'transition: dict[str, Any]) -> bytes:', 'transition: dict[str, Any], *, expected_count: int = 3,\n                           expected_stage: str | None = None) -> bytes:')
    after = replace_once(after, 'if len(changes) != 3 or len(appended) != 3:', 'if (len(changes) != expected_count or len(transition["lifecycle_changes"]) != expected_count\n        or len(appended) != expected_count):')
    after = replace_once(after, 'raise ValueError("successor must describe exactly three lifecycle and three appended rows")', 'raise ValueError("successor must describe exactly three lifecycle and three appended rows"\n                         if expected_count == 3 else "successor must describe exactly 546 lifecycle and appended rows")')
    after = after.replace('rows[-3:]', 'rows[-expected_count:]').replace('len(rows) - 3', 'len(rows) - expected_count').replace('lines[1:-3], rows[:-3]', 'lines[1:-expected_count], rows[:-expected_count]')
    after = replace_once(after, '    seen: set[str] = set()', '    if expected_stage is not None and any(row["stage"] != expected_stage for row in appended):\n        raise ValueError("successor appended stage differs")\n    seen: set[str] = set()')
    after = replace_once(after, '        if change:\n            seen.add', '        if change:\n            if expected_stage is not None and row["stage"] != expected_stage:\n                raise ValueError("successor lifecycle stage differs")\n            seen.add')
    after = replace_once(after, 'def composite_authority(p: Any, path: Any, receipts: dict[str, Any], gate: dict[str, Any]) -> dict[str, Any]:', 'def _route_authority(p: Any, path: Any, receipts: dict[str, Any], gate: dict[str, Any],\n                     *, boundary: dict[str, bytes] | None = None) -> dict[str, Any]:')
    after = replace_once(after, '        raw = actual.read_bytes()\n        if current[key]', '        raw = boundary[key] if boundary is not None else actual.read_bytes()\n        if current[key]')
    after = replace_once(after, 'restore_registry_bytes(p.TASK_RECEIPTS_PATH.read_bytes(), successor["registry_transition"])', 'restore_registry_bytes(boundary["task_receipts"] if boundary is not None else p.TASK_RECEIPTS_PATH.read_bytes(), successor["registry_transition"])')
    after = replace_once(after, '\n\nif __name__ == "__main__":', '\n\n'+(JOB/'post_m1_functions.txt').read_text(encoding='utf-8')+'\n\nif __name__ == "__main__":')
    after = replace_once(after, '"""Validate the bounded M0 transition over the immutable M2 continuation.', '"""Validate bounded M0 and accepted M1 source deltas over immutable M2 history.')
    after = replace_once(after, 'accidental_prewrite_recovery_manifest=pipeline.M2_RECOVERY_ROUTE_SUCCESSOR_PATH,', 'accidental_prewrite_recovery_manifest=pipeline.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH,')
    after = replace_once(after, '"m1_relock_pending": True', '"m1_relock_pending": False')
    (JOB/'candidate').mkdir(exist_ok=True)
    (JOB/'candidate/m2_recovery_successor.py').write_text(after, encoding='utf-8', newline='\n')
    diff(name, before, after)
    name = 'scripts/novel_pipeline.py'
    before = (ROOT / name).read_text(encoding='utf-8')
    after = replace_once(before, 'M0_OPERATIONAL_COMPATIBILITY_PATH = (', f'M2_RECOVERY_M1_SOURCE_SUCCESSOR_ID = "M2-RECOVERY-M1-SOURCE-SUCCESSOR-20261003"\nM2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH = (\n    ROOT / "data/governance/incidents" / f"{{M2_RECOVERY_M1_SOURCE_SUCCESSOR_ID}}.json"\n)\nM2_RECOVERY_M1_SOURCE_SUCCESSOR_SHA256 = "{digest}"\nM0_OPERATIONAL_COMPATIBILITY_PATH = (')
    after = replace_once(after, '        M2_RECOVERY_ROUTE_SUCCESSOR_PATH,\n        ROOT / "docs/workflow/m0-operational-compatibility-20261003.md",', '        M2_RECOVERY_ROUTE_SUCCESSOR_PATH,\n        M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH,\n        ROOT / "docs/workflow/m0-operational-compatibility-20261003.md",')
    after = replace_once(after, '    if resolved_path not in {\n        M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH.resolve(),\n        M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve(),\n    }:', '    post_m1 = resolved_path == M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH.resolve()\n    if resolved_path not in {\n        M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH.resolve(),\n        M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve(),\n        M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH.resolve(),\n    }:')
    after = replace_once(after, '    if resolved_path == M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve():', '    if post_m1 or resolved_path == M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve():')
    after = replace_once(after, '        != "data/editorial/m1-m2-cross-stage-repair.adjudication.md"', '        != ("build/cli-construction/root-m1-merge-20261003-a/merge-plan.json"\n            if post_m1 else "data/editorial/m1-m2-cross-stage-repair.adjudication.md")')
    after = replace_once(after, '        != ["full_text_alignment_completed"]\n        or decisions.get("full_text_alignment_completed") is not True\n        or locks["states"].get("full_text_alignment_completed") != "drifted"', '        != ([] if post_m1 else ["full_text_alignment_completed"])\n        or decisions.get("full_text_alignment_completed") is not True\n        or locks["states"].get("full_text_alignment_completed") != ("verified" if post_m1 else "drifted")')
    after = replace_once(after, 'or len(accepted_chains) != 14:', 'or len(accepted_chains) != (182 if post_m1 else 14):')
    after = replace_once(after, '        or len(stale_ids) != 42\n        or len(set(stale_ids)) != 42', '        or len(stale_ids) != (546 if post_m1 else 42)\n        or len(set(stale_ids)) != (546 if post_m1 else 42)')
    after = replace_once(after, '                M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve(),\n            }', '                M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve(),\n                M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH.resolve(),\n            }')
    after = replace_once(after, '        if unexpected_drift or drifted_active_locks != [\n            "full_text_alignment_completed"\n        ]:', '        post_m1 = accidental_prewrite_recovery_manifest.resolve() == M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH.resolve()\n        expected_drift = [] if post_m1 else ["full_text_alignment_completed"]\n        if unexpected_drift or drifted_active_locks != expected_drift:')
    after = replace_once(after, '"M2 accidental-prewrite continuation permits only the exact active M1 lock drift; actual: "', '("M2 post-M1 successor requires verified active locks; actual: " if post_m1 else\n                 "M2 accidental-prewrite continuation permits only the exact active M1 lock drift; actual: ")')
    after = replace_once(after, '    gate_document = json.loads(json.dumps(current_gate, ensure_ascii=False))\n    if continuation is not None:', '    if resolved_prestate["incident_manifest_path"] == M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH.resolve():\n        recovery_locks.extend([\n            {"path": M2_RECOVERY_ROUTE_SUCCESSOR_PATH.relative_to(ROOT).as_posix(),\n             "sha256": M2_RECOVERY_ROUTE_SUCCESSOR_SHA256},\n            {"path": M0_OPERATIONAL_COMPATIBILITY_PATH.relative_to(ROOT).as_posix(),\n             "sha256": M0_OPERATIONAL_COMPATIBILITY_SHA256},\n            {"path": M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH.relative_to(ROOT).as_posix(),\n             "sha256": M2_RECOVERY_M1_SOURCE_SUCCESSOR_SHA256},\n        ])\n\n    gate_document = json.loads(json.dumps(current_gate, ensure_ascii=False))\n    if continuation is not None:')
    diff(name, before, after)
    name = 'tests/test_milestones.py'
    before = (ROOT/name).read_text(encoding='utf-8')
    addition = '''    def test_post_m1_m2_recovery_keeps_stage_acceptance_separate(self) -> None:
        gate = pipeline.load_json(pipeline.GATE_PATH)
        registry_before = pipeline.TASK_RECEIPTS_PATH.read_bytes()
        report = pipeline.validate_nomenclature(self.corpus, self.critical_sha256)
        state = pipeline._resolve_m2_repair_prestate(
            report, self.critical_sha256, corpus=self.corpus,
            accidental_prewrite_recovery_manifest=pipeline.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH,
        )
        self.assertFalse(report['valid'])
        self.assertFalse(state['decisions']['chinese_nomenclature_research_completed'])
        self.assertEqual(state['locks']['states']['full_text_alignment_completed'], 'verified')
        self.assertEqual(state['gate'], gate)
        self.assertEqual(pipeline.TASK_RECEIPTS_PATH.read_bytes(), registry_before)
        self.assertEqual(len(state['continuation']['m1_relock_authority']['accepted_batch_chains']), 182)
        self.assertEqual(state['continuation']['frozen_recovery_plan']['new_receipt_count'], 921)
        self.assertEqual(pipeline.load_json(pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH)['status'], 'stale')

'''
    after = replace_once(before, '    def _approved_pilot_fixture', addition+'    def _approved_pilot_fixture')
    diff(name, before, after)
    name = 'tests/test_m2_recovery_successor.py'
    before = (ROOT/name).read_text(encoding='utf-8')
    after = replace_once(before, 'import copy\nimport unittest', 'import copy\nimport unittest\nfrom pathlib import Path')
    after = replace_once(after, '        cls.raw = pipeline.TASK_RECEIPTS_PATH.read_bytes()', '''        # Exercise the exact historical M0 transition using the accepted M1
        # merge's byte-locked predecessor, not the live post-M1 registry.
        before_root = pipeline.ROOT / "build/cli-construction/root-m1-merge-20261003-a/before"
        cls.raw = (before_root / "data/governance/task-receipts.tsv").read_bytes()
        cls.gate_raw = (before_root / "data/editorial/gate.json").read_bytes()
        assert pipeline.sha256_bytes(cls.raw) == cls.successor["current_governance_prestate"]["task_receipts"]["sha256"]
        assert pipeline.sha256_bytes(cls.gate_raw) == cls.successor["current_governance_prestate"]["gate"]["sha256"]''')
    after = replace_once(after, '        cls.gate = pipeline.load_json(pipeline.GATE_PATH)', '        cls.gate = __import__("json").loads(cls.gate_raw)')
    after = replace_once(after, '''        return composite_authority(
            pipeline, self.path,
            self.receipts if receipts is None else receipts,
            self.gate if gate is None else gate,
        )''', '''        real_read = Path.read_bytes
        def historical_read(path):
            if path == pipeline.TASK_RECEIPTS_PATH:
                return self.raw
            if path == pipeline.GATE_PATH:
                return self.gate_raw
            return real_read(path)
        with mock.patch.object(Path, "read_bytes", historical_read):
            return composite_authority(
                pipeline, self.path,
                self.receipts if receipts is None else receipts,
                self.gate if gate is None else gate,
            )''')
    diff(name, before, after)
    # Package portable negative tests for controlled adoption under tests/.
    text = (JOB/'run_tests.py').read_text(encoding='utf-8')
    tree = ast.parse(text)
    source_class = next(node for node in tree.body if isinstance(node,ast.ClassDef) and node.name=='SourceSuccessorTests')
    source_class.body = [node for node in source_class.body if not isinstance(node,ast.FunctionDef) or node.name not in {'test_pipeline_whole_stage_requirements_are_unchanged','test_new_assemble_route_retains_all_successor_and_compatibility_locks'}]
    portable = ast.unparse(source_class)
    portable = re.sub(r'\bp\b', 'pipeline', portable)
    portable = re.sub(r'\bs\.', 'successor_tools.', portable)
    portable = portable.replace("JOB / 'unknown.json'", "ROOT / 'unknown.json'")
    header = '''"""Bounded accepted M1 source compatibility; no M2 literary acceptance."""
import copy
import unittest
from pathlib import Path
from unittest import mock
from scripts import novel_pipeline as pipeline
from scripts import m2_recovery_successor as successor_tools
ROOT = pipeline.ROOT

'''
    (JOB/'candidate/test_m2_m1_source_successor.py').write_text(header+portable+'\n',encoding='utf-8',newline='\n')
    print('Candidate evidence sha256:', digest)

if __name__ == '__main__':
    main()
