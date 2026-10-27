"""Construct a private exact diff; no production or full-source copy is written."""
from pathlib import Path
import ast
import difflib
import hashlib

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
BASE = "48367CC45EF2C0ED2BEE80F7941EFE227FEE3E3414433AD82245657FB903B546"

def candidate_source():
    raw = (ROOT / "scripts/novel_pipeline.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE
    before = raw.decode().replace("\r\n", "\n")
    after = before
    def replace(old, new, function=None):
        nonlocal after
        start = after.index("def " + function + "(") if function else 0
        end = after.find("\ndef ", start + 1) if function else -1
        if end < 0:
            end = len(after)
        body = after[start:end]
        assert body.count(old) == 1, old[:100]
        after = after[:start] + body.replace(old, new, 1) + after[end:]
    replace("    after_m2_successor: bool = False,\n) -> tuple[str, list[dict[str, str]], set[str]]:",
            "    after_m2_successor: bool = False,\n    preserved_m4_scopes: frozenset[str] = frozenset(),\n) -> tuple[str, list[dict[str, str]], set[str]]:")
    replace('    if candidate_path.resolve() == registry_path.resolve():\n',
            '    if (preserved_m4_scopes and (after_m2_successor or preserved_m4_scopes != frozenset({"PROJECT-M4-PILOT", "PROJECT-M4-STYLE"}))):\n        raise PipelineError("M4 inheritance requires the verified connected pilot/style scope")\n    if candidate_path.resolve() == registry_path.resolve():\n', '_prepare_m3_successor_registry')
    replace('        required_closed.update(chain)\n',
            '        if scope not in preserved_m4_scopes:\n            required_closed.update(chain)\n')
    replace('def _m3_successor_control_payloads(\n    originals: dict[Path, bytes],\n)',
            'def _m3_successor_control_payloads(\n    originals: dict[Path, bytes],\n    *, preserved_m4_scopes: frozenset[str] = frozenset(),\n)')
    replace('    """Archive exact controls and invalidate dependencies in the same transaction."""\n    payloads: dict[Path, bytes] = {}\n',
            '    """Archive exact controls; retain only verified unaffected M4 evidence."""\n    if preserved_m4_scopes and preserved_m4_scopes != frozenset({"PROJECT-M4-PILOT", "PROJECT-M4-STYLE"}):\n        raise PipelineError("M4 inheritance cannot bypass M3 PROJECT invalidation")\n    payloads: dict[Path, bytes] = {}\n')
    replace('    for path in (M3_NAMING_SNAPSHOT_PATH, PILOT_APPROVAL_PATH, STYLE_FREEZE_PATH):\n',
            '    for path in (M3_NAMING_SNAPSHOT_PATH, PILOT_APPROVAL_PATH, STYLE_FREEZE_PATH):\n        scope = {PILOT_APPROVAL_PATH: "PROJECT-M4-PILOT", STYLE_FREEZE_PATH: "PROJECT-M4-STYLE"}.get(path)\n        if scope in preserved_m4_scopes:\n            continue\n', '_m3_successor_control_payloads')
    replace('        gate["editorial_decisions"][decision] = False\n    payloads[GATE_PATH]',
            '        scope = {"pilot_translation_approved": "PROJECT-M4-PILOT", "style_guide_frozen": "PROJECT-M4-STYLE"}.get(decision)\n        if scope not in preserved_m4_scopes:\n            gate["editorial_decisions"][decision] = False\n    payloads[GATE_PATH]', '_m3_successor_control_payloads')
    replace('    changed_scopes: set[str] | None = None\n',
            '    changed_scopes: set[str] | None = None\n    preserved_m4_scopes: frozenset[str] = frozenset()\n')
    replace('        combined_text, candidate_receipt_rows, changed_scopes = _prepare_m3_successor_registry(\n',
            '        if not after_m2_successor:\n            preserved_m4_scopes, m4_inputs = _m3_unaffected_m4_inputs(\n                root, successor_registry_path, successor_originals, corpus, critical_sha256,\n                candidate_file=candidate_file, official_registry_path=registry_path)\n            successor_inputs.update(m4_inputs)\n        combined_text, candidate_receipt_rows, changed_scopes = _prepare_m3_successor_registry(\n')
    replace('            after_m2_successor=after_m2_successor,\n',
            '            after_m2_successor=after_m2_successor, preserved_m4_scopes=preserved_m4_scopes,\n')
    replace('                payloads.update(_m3_successor_control_payloads(successor_originals))\n',
            '                payloads.update(_m3_successor_control_payloads(\n                    successor_originals, preserved_m4_scopes=preserved_m4_scopes))\n')
    helper = (HERE / "m4_inheritance_helper.py").read_text(encoding="utf-8")
    replace('def _prepare_m3_successor_registry(\n', helper.rstrip() + '\n\n\ndef _prepare_m3_successor_registry(\n')
    compile(after, "private-m3-m4-candidate.py", "exec")
    return before, after

if __name__ == "__main__":
    before, after = candidate_source()
    patch = ''.join(difflib.unified_diff(before.splitlines(keepends=True), after.splitlines(keepends=True),
                     fromfile='a/scripts/novel_pipeline.py', tofile='b/scripts/novel_pipeline.py'))
    (HERE / "candidate.patch").write_text(patch, encoding="utf-8", newline="\n")
    print(hashlib.sha256(after.encode()).hexdigest().upper())
