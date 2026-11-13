"""Deterministic candidate construction only; never imports/executes pipeline."""
import ast
import pathlib
ROOT=pathlib.Path(__file__).resolve().parents[6]
raw=(ROOT/'scripts/novel_pipeline.py').read_bytes().decode()
lines=raw.splitlines(keepends=True)
tree=ast.parse(raw)
changes={}
def block(name):
 n=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name==name)
 return n,''.join(lines[n.lineno-1:n.end_lineno]).replace('\r\n','\n')
def save(n,s):changes[n.lineno-1]=(n.end_lineno,s)
# Exact original metadata predicates, only acquisition accepts captured object.
n,s=block('validate_metadata_translation')
s=s.replace('    formal_entry_authorized: bool = True,\n','    formal_entry_authorized: bool = True,\n    captured_document: dict[str, Any] | None = None,\n',1)
s=s.replace('    if not translation_path.exists():','    if captured_document is None and not translation_path.exists():',1)
s=s.replace('    document = load_json(translation_path)','    document = captured_document if captured_document is not None else load_json(translation_path)',1)
save(n,s)
# Exact original package predicates, without a second all-target read.
n,s=block('validate_translation_work_packages')
s=s.replace('    m5_historical: bool = False,\n','    m5_historical: bool = False,\n    captured_documents: dict[str, dict[str, Any]] | None = None,\n    captured_metadata: dict[str, Any] | None = None,\n',1)
start=s.index('    target_documents: dict[str, dict[str, Any]] = {}\n');end=s.index('    receipts = _validate_document_receipts(document)',start)
old=s[start:end]
s=s[:start]+'''    if captured_documents is not None:
        target_documents = captured_documents
        metadata_document = captured_metadata
    else:
'''+''.join('    '+line if line.strip() else line for line in old.splitlines(keepends=True))+s[end:]
save(n,s)
# Original issue ledger predicates unchanged after extracting known IDs.
n,s=block('validate_translation_issues')
s=s.replace('    metadata_path: Path = METADATA_TRANSLATION_PATH,\n','    metadata_path: Path = METADATA_TRANSLATION_PATH,\n    captured_documents: dict[str, dict[str, Any]] | None = None,\n    captured_metadata: dict[str, Any] | None = None,\n',1)
start=s.index('    known_target_segments: set[str] = set()\n');end=s.index('    try:\n        with issues_path.open(',start)
old=s[start:end]
s=s[:start]+'''    if captured_documents is not None:
        known_target_segments = {
            segment["target_segment_id"]
            for document in captured_documents.values()
            for segment in document.get("segments", [])
            if isinstance(segment, dict) and isinstance(segment.get("target_segment_id"), str)
        }
        known_metadata_segments = {
            segment["target_segment_id"]
            for segment in (captured_metadata or {}).get("segments", [])
            if isinstance(segment, dict) and isinstance(segment.get("target_segment_id"), str)
        }
    else:
'''+''.join('    '+line if line.strip() else line for line in old.splitlines(keepends=True))+s[end:]
save(n,s)
# Current snapshot branch accepts already captured exact entries. Historical
# semantics remain default for other callers; new bounded evaluator must choose
# current mode intentionally, thereby retaining exact final current matching.
n,s=block('validate_target_stage_snapshot')
s=s.replace('    volume_plan: dict[str, Any] | None = None,\n','    volume_plan: dict[str, Any] | None = None,\n    captured_entries: list[dict[str, str]] | None = None,\n',1)
s=s.replace('            current_entries = _target_tree_entries(corpus)','            current_entries = (captured_entries if captured_entries is not None\n                               else _target_tree_entries(corpus))',1)
save(n,s)
# Dispatcher candidate refuses hidden heavy fallback for either M6 entry.
n,s=block('_command_bounded_m6_status')
s='''def _command_bounded_m6_status(args: argparse.Namespace) -> int:
    try:
        from scripts import m6_final_reuse
    except ModuleNotFoundError:
        import m6_final_reuse
    return m6_final_reuse.command_status(sys.modules[__name__], args)
'''
save(n,s)
n,s=block('command_milestones');s=s.replace('return _command_bounded_m6_status()','return _command_bounded_m6_status(args)');save(n,s)
n,s=block('command_freeze_stage');s=s.replace('    stage = args.stage.upper()\n','''    stage = args.stage.upper()
    if stage == "M6":
        if getattr(args, "m3_evidence_commit", None) is not None:
            raise PipelineError("M6 reuse cannot fall back to global source preparation")
        try:
            from scripts import m6_final_reuse
        except ModuleNotFoundError:
            import m6_final_reuse
        return m6_final_reuse.command_freeze(sys.modules[__name__], args)
''',1);save(n,s)
# Add arguments only to the existing command parsers.
n,s=block('main') if any(isinstance(x,ast.FunctionDef) and x.name=='main' for x in tree.body) else (None,None)
# Parser actually lives in build_parser; find the unique function owning calls.
for node in tree.body:
 if isinstance(node,ast.FunctionDef):
  body=''.join(lines[node.lineno-1:node.end_lineno]).replace('\r\n','\n')
  if '    milestones.set_defaults(func=command_milestones)' in body:
   s=body
   for parser in ('milestones','freeze_stage'):
    marker=f'    {parser}.set_defaults('
    i=s.index(marker)
    s=s[:i]+f'    {parser}.add_argument("--m6-reuse-input", type=Path, default=None)\n    {parser}.add_argument("--m6-reuse-input-sha256", default=None)\n'+s[i:]
   save(node,s);break
else:raise AssertionError('parser not found')
out=[];i=0
while i<len(lines):
 if i in changes:
  end,s=changes[i];out.append(s);out.append('\n' if not s.endswith('\n') else '');i=end
 else:out.append(lines[i]);i+=1
candidate=''.join(out);ast.parse(candidate)
pathlib.Path(__file__).with_name('novel_pipeline.py').write_bytes(candidate.encode())
print('candidate generated; modified functions',len(changes),'bytes',len(candidate.encode()))
