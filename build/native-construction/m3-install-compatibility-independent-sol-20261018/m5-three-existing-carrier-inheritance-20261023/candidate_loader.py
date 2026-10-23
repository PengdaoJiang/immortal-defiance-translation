"""Build the bounded inheritance compatibility delta in memory, never edit production."""
from pathlib import Path
import difflib
import hashlib
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
EXPECTED_BASE = "2F1E4756C3CF095283610E34351C9CCAAA9DA281B48956A213B8D82DBBDA2F48"

def candidate_text():
    raw = (ROOT / "scripts/novel_pipeline.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == EXPECTED_BASE, "formal code base changed"
    before = raw.decode("utf-8-sig").replace("\r\n", "\n")
    text = before
    replacements = [
        ("    receipts: dict[str, Any], receipt_path: Path | None,\n) -> dict[str, Any]:\n    \"\"\"Resolve one explicitly adopted prior P, not an identity allowlist.",
         "    receipts: dict[str, Any], receipt_path: Path | None,\n    *, _seen: frozenset[str] = frozenset(),\n) -> dict[str, Any]:\n    \"\"\"Resolve one explicitly adopted prior P, not an identity allowlist."),
        ('    confirmations = [producer.get(key) for key in (\n',
         '    inherited = producer.get("final_binding_and_inheritance")\n'
         '    if isinstance(inherited, dict) and "actual_package_predecessor" in inherited:\n'
         '        return _m3_locked_package_predecessor_context(\n'
         '            producer, producer_receipt, receipts, receipt_path,\n'
         '            _seen | {producer_receipt.get("output_path", "")},\n'
         '        )\n'
         '    confirmations = [producer.get(key) for key in (\n'),
        ('    if (not isinstance(prior, dict) or declared_author != context["author"]\n',
         '    if context.get("package_predecessor"):\n'
         '        if (not isinstance(prior, dict) or record != prior\n'
         '                or record.get("item_id") in context["changed_item_ids"]):\n'
         '            raise PipelineError("inherited package carrier requires the exact unchanged predecessor item")\n'
         '        if declared_author != context["author"]:\n'
         '            if "prior_context" not in context:\n'
         '                raise PipelineError("inherited package carrier has no locked prior author chain")\n'
         '            return _m3_inherited_item_carrier_author(context["prior_context"], prior, field_path, declared_author)\n'
         '    if (not isinstance(prior, dict) or declared_author != context["author"]\n'),
        ('            if (value.get("item_subject_sha256") != item_subjects[item_id]\n',
         '            if role == "review" and (not isinstance(reason, str) or not reason.strip()):\n'
         '                reason = _m3_package_inherited_review_reason(\n'
         '                    producer, review, value, item_id, inherited_context,\n'
         '                )\n'
         '            if (value.get("item_subject_sha256") != item_subjects[item_id]\n'),
    ]
    for old, new in replacements:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    helper = (HERE / "package_predecessor_helper.py").read_text(encoding="utf-8")
    marker = "def _m3_locked_inherited_item_context("
    assert text.count(marker) == 1
    text = text.replace(marker, helper + "\n\n" + marker)
    return before, text

def load_candidate():
    sys.path.insert(0, str(ROOT / "scripts"))
    module = types.ModuleType("private_carrier_candidate")
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    sys.modules[module.__name__] = module
    exec(compile(candidate_text()[1], module.__file__, "exec"), module.__dict__)
    return module

if __name__ == "__main__":
    before, after = candidate_text()
    diff = "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "candidate.patch").write_text(diff, encoding="utf-8", newline="\n")
    print("candidate LF SHA256", hashlib.sha256(after.encode()).hexdigest().upper())
    print("patch SHA256", hashlib.sha256(diff.encode()).hexdigest().upper())
