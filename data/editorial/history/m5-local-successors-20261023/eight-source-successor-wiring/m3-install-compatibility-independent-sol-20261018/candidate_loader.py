"""Reconstruct the exact current-base private delta, without copying a source tree."""
from pathlib import Path
import ast
import difflib
import hashlib
import sys
import types

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
BASE = "1FE6718045DB56B89AFBC4A75BAE386A8780EC3CC2C035CB2FB68EF20375F94C"
PRIOR = HERE.parent / "m5-four-source-install-readiness-20261022/implementation-candidate/source_delta_helpers.py"

def candidate_source():
    raw = (ROOT / "scripts/novel_pipeline.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE, "formal base changed"
    before = raw.decode("utf-8-sig").replace("\r\n", "\n")
    assert hashlib.sha256(before.encode()).hexdigest().upper() == "F02E5BBC8C9220C90A73B5067CA598633F99DE08ACB1AC66CBEA25819AE084E5"
    helpers = PRIOR.read_text(encoding="utf-8")
    old = '    if (header != {key: value for key, value in after.items() if key != "patches"}\n            or header != {key: value for key, value in reviewed.items() if key != "patches"}):'
    new = '    reviewed_header = {key: value for key, value in reviewed.items() if key != "patches"}\n    if (header != {key: value for key, value in after.items() if key != "patches"}\n            or not {"schema_version", "baseline_sha256", "application_model"} <= reviewed_header.keys()\n            or any(key not in header or value != header[key] for key, value in reviewed_header.items())):'
    assert helpers.count(old) == 1
    helpers = helpers.replace(old, new)
    helpers += "\n\n" + (HERE / "m1_source_helper.py").read_text(encoding="utf-8")
    marker = "def _is_timezone_aware_iso8601(value: Any) -> bool:\n"
    assert before.count(marker) == 1
    after = before.replace(marker, helpers.rstrip() + "\n\n\n" + marker)
    tree = ast.parse(after)
    replacements = {}
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef): continue
        text = ast.get_source_segment(after, node)
        if node.name == "validate_m1_alignment_batch_artifacts":
            text = text.replace("    subject_sha256: str,\n) -> list[str]:", "    subject_sha256: str,\n    _input_reconstructor: Any = None,\n) -> list[str]:")
            text = text.replace('        input_manifest_sha256 = chinese_alignment_batch_input_manifest_sha256(\n            corpus, batch\n        )',
                '        input_manifest = chinese_alignment_batch_input_manifest(corpus, batch)\n        input_manifest_sha256 = canonical_payload_sha256(input_manifest)')
            marker2 = '        producer_input = producer.get("input_manifest_sha256")\n'
            assert text.count(marker2) == 1
            text = text.replace(marker2, marker2 + '        if producer_input != input_manifest_sha256 and _input_reconstructor is not None:\n'
                '            try:\n'
                '                if (not isinstance(_input_reconstructor, tuple) or len(_input_reconstructor) != 2\n'
                '                        or _input_reconstructor[1] is not _M1_SOURCE_RECONSTRUCTOR_CAPABILITY\n'
                '                        or not callable(_input_reconstructor[0])):\n'
                '                    raise PipelineError("M1 source inheritance lacks actual verified source/M1 evidence")\n'
                '                input_manifest_sha256 = _input_reconstructor[0](input_manifest, producer,\n'
                '                    (producer_receipt_id, review_receipt_id, adjudication_receipt_id))\n'
                '            except (PipelineError, OSError, ValueError) as exc:\n'
                '                errors.append(f"M1 exact source inheritance rejected: {exc}")\n')
        elif node.name in {"validate_chinese_alignment", "assemble_m1_alignment_ledger"}:
            marker2 = "    status_path: Path = CHINESE_REVIEW_STATUS_PATH," if node.name == "validate_chinese_alignment" else "    output_path: Path = CHINESE_REVIEW_STATUS_PATH,"
            assert text.count(marker2) == 1
            text = text.replace(marker2, marker2 + "\n    source_inputs: tuple[Path, Path, Path] | None = None,")
            marker2 = '    scopes = chinese_alignment_scopes(corpus)\n' if node.name == "validate_chinese_alignment" else '    by_id = receipts["by_id"]\n'
            assert text.count(marker2) == 1
            text = text.replace(marker2, '    input_reconstructor = (_m1_source_successor_reconstructor(corpus, receipts, source_inputs)\n'
                '                           if source_inputs is not None else None)\n' + marker2)
            marker2 = "                    subject_sha256=subject_sha256,\n" if node.name == "validate_chinese_alignment" else "                    subject_sha256=subject_sha256,\n"
            # Both functions have one chain call and one artifact call. Restrict
            # the addition to the existing artifact invocation, not chain QA.
            start = text.index("validate_m1_alignment_batch_artifacts(")
            end = text.index("subject_sha256=subject_sha256,", start) + len("subject_sha256=subject_sha256,")
            text = text[:end] + "\n                    _input_reconstructor=input_reconstructor," + text[end:]
            if node.name == "assemble_m1_alignment_ledger":
                text = text.replace("validate_chinese_alignment(corpus, status_path=temporary_path)",
                    "validate_chinese_alignment(corpus, status_path=temporary_path, source_inputs=source_inputs)")
        else: continue
        replacements[ast.get_source_segment(after, node)] = text
    for old, new in replacements.items():
        assert after.count(old) == 1
        after = after.replace(old, new)
    compile(after, "private-m1-source-successor", "exec")
    return before, after

def load_candidate():
    sys.path.insert(0, str(ROOT / "scripts"))
    module = types.ModuleType("private_eight_source_successor")
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[module.__name__] = module
    exec(compile(candidate_source()[1], module.__file__, "exec"), module.__dict__)
    return module

if __name__ == "__main__":
    before, after = candidate_source()
    patch = "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "candidate.patch").write_text(patch, encoding="utf-8", newline="\n")
    print("candidate LF", hashlib.sha256(after.encode()).hexdigest().upper())
    print("patch", hashlib.sha256(patch.encode()).hexdigest().upper())
