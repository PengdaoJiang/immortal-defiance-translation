from pathlib import Path
p=Path('source-successor-tech/candidate/scripts/novel_pipeline.py');s=p.read_bytes().decode()
old='''def validate_patch_ledger(\r\n    patch_doc: dict[str, Any], config: dict[str, Any]\r\n) -> list[dict[str, Any]]:\r\n'''
new=old+'''    issues_path = ROOT / "data" / "editorial" / "issues.tsv"\r\n    try:\r\n        issue_raw = issues_path.read_bytes()\r\n    except FileNotFoundError as exc:\r\n        raise PipelineError(f"Issue ledger is missing: {issues_path}") from exc\r\n    return _validate_patch_ledger_with_issues(patch_doc, config, issue_raw)\r\n\r\n\r\ndef _validate_patch_ledger_with_issues(\r\n    patch_doc: dict[str, Any], config: dict[str, Any], issue_raw: bytes,\r\n) -> list[dict[str, Any]]:\r\n    """Run the unchanged patch checks against explicitly read issue bytes."""\r\n'''
assert old in s;s=s.replace(old,new,1)
old='''    issues_path = ROOT / "data" / "editorial" / "issues.tsv"\r\n    try:\r\n        with issues_path.open("r", encoding="utf-8", newline="") as handle:\r\n            raw_issue_rows = list(csv.reader(handle, delimiter="\\t"))\r\n    except FileNotFoundError as exc:\r\n        raise PipelineError(f"Issue ledger is missing: {issues_path}") from exc\r\n'''
new='''    if not isinstance(issue_raw, bytes):\r\n        raise PipelineError("Explicit issue input must be bytes")\r\n    raw_issue_rows = list(csv.reader(io.StringIO(issue_raw.decode("utf-8"), newline=""), delimiter="\\t"))\r\n'''
assert old in s;s=s.replace(old,new,1)
s=s.replace('return _apply_patch_document(original_lines, config, load_json(ROOT / config["patches_path"]))','return _apply_patch_document(original_lines, config, load_json(ROOT / config["patches_path"]),\r\n                                 (ROOT / "data/editorial/issues.tsv").read_bytes())',1)
s=s.replace('original_lines: list[str], config: dict[str, Any], patch_doc: dict[str, Any],\r\n)', 'original_lines: list[str], config: dict[str, Any], patch_doc: dict[str, Any], issue_raw: bytes,\r\n)',1)
a=s.index('def _apply_patch_document(');b=s.index('def ',a+5)
piece=s[a:b].replace('approved = validate_patch_ledger(patch_doc, config)','approved = _validate_patch_ledger_with_issues(patch_doc, config, issue_raw)',1);s=s[:a]+piece+s[b:]
s=s.replace('records, _ = _apply_patch_document(original_lines, config, read_json(ref))','records, _ = _apply_patch_document(original_lines, config, read_json(ref),\r\n                                                read_locked(witness[key]["data/editorial/issues.tsv"]))',1)
p.write_bytes(s.encode())
