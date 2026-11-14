from pathlib import Path
root=Path(__file__).resolve().parent/'perf-prototype/scripts'
f=root/'novel_pipeline.py';s=f.read_bytes().decode()
nl='\r\n'
# Keep the public interface and put the entire read-only verification inside one existing owner-bound scope.
start=s.index('def validate_chinese_alignment(')
body=s.index('    """Validate the coverage ledger',start)
head=s[start:body]
wrapper=head+'''    if __package__:
        from . import editorial_delta as editorial
    else:
        import editorial_delta as editorial
    with editorial._editorial_read_scope(_NativePath(ROOT)):
        return _validate_chinese_alignment_readonly(corpus, status_path=status_path, source_inputs=source_inputs)


'''.replace('\n',nl)
s=s[:start]+wrapper+s[start:].replace('def validate_chinese_alignment(', 'def _validate_chinese_alignment_readonly(',1)
start=s.index('def assemble_m1_alignment_ledger(')
body=s.index('    receipts = _m1_current_scope_receipts(corpus)',start)
text_end=s.index('    staging_dir = ROOT / "build" / "staging"',body)
head=s[start:body]
helper=head.replace('def assemble_m1_alignment_ledger(', 'def _prepare_m1_alignment_text(').replace(') -> dict[str, Any]:', ') -> str:')
helper+=s[body:text_end]+'    return candidate_text'+nl+nl+nl
wrapper=head+'''    if __package__:
        from . import editorial_delta as editorial
    else:
        import editorial_delta as editorial
    # No temporary or final output exists before the complete read set is
    # independently rechecked at the successful exit of this scope.
    with editorial._editorial_read_scope(_NativePath(ROOT)):
        candidate_text = _prepare_m1_alignment_text(corpus, output_path=output_path, source_inputs=source_inputs)
'''.replace('\n',nl)
s=s[:start]+helper+wrapper+s[text_end:]
f.write_bytes(s.encode())
f=root/'source_preserved_successor.py';s=f.read_text()
a=s.index('    def verify_readset():');b=s.index('    verify_readset()\n    def reconstruct',a)
s=s[:a]+'''    if __package__:
        from . import editorial_delta as editorial
    else:
        import editorial_delta as editorial
    # Capture exact observed bytes, not caller-provided approval. The view is
    # immutable and purpose-local; conflicting declarations fail closed.
    bindings = {}
    def watch(path, digest):
        if path in bindings and bindings[path] != digest:
            _fail("conflicting live input locks: " + path)
        bindings[path] = digest
    for path, raw in current_ledgers.items():
        watch(path, p.sha256_bytes(raw))
    watch("data/governance/task-receipts.tsv", p.sha256_bytes(current_registry_raw))
    watch("data/alignment/zh-review.tsv", p.sha256_bytes(current_alignment_raw))
    for ref in [*refs.values(), *current_output_refs, *old_output_refs.values(), *dossier_refs]:
        watch(ref["path"], ref["sha256"])
    watch(p._NativePath(p.CONFIG_PATH).relative_to(bound_root).as_posix(), p.sha256_bytes(config_raw))
    for path, name in ((config["source_path"], "baseline"),
            ("data/source/history/zh-critical-B180D6461297.txt", "critical"),
            ("data/source/history/paragraphs-BFB1F7BD9B4C.jsonl", "paragraphs"),
            ("data/source/history/source-units-8E0A7047DCB2.jsonl", "source_units")):
        watch(path, p.sha256_bytes(source[name]))
    live_view = editorial.PinnedEditorialView(bound_root, [
        {"path": path, "storage_path": path, "sha256": digest}
        for path, digest in bindings.items()])
    # Initial physical read is mandatory, even if a caller never consumes an
    # individual binding. A read-only scope coalesces repeated checks only until
    # its uncached final verification; standalone use rereads on every verify.
    for path in live_view.paths:
        live_view.read_bytes(path)
    def verify_readset():
        if p._NativePath(p.ROOT).resolve(strict=True) != bound_root:
            _fail("proof consumer changed its project root")
        live_view.verify()
        historical_evidence_view.verify()
''' +s[b:]
f.write_text(s)
