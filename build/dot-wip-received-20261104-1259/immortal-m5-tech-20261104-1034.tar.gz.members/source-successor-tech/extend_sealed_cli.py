from pathlib import Path
p=Path('source-successor-tech/candidate/scripts/novel_pipeline.py');s=p.read_bytes().decode()
a=s.index('def _m1_bind_source_reconstructor_issuer(');b=s.index('def _m1_source_input_references',a)
new='''def _m1_preserved_source_precheck(corpus: Corpus, receipts: dict[str, Any]) -> Any:
    if __package__:
        from . import source_preserved_successor as preserved
    else:
        import source_preserved_successor as preserved
    return preserved._verified_reconstructor(corpus, receipts)


def _m1_bind_source_reconstructor_issuer(historical_precheck: Any, preserved_precheck: Any) -> tuple[Any, Any, Any, Any]:
    """Seal only these two complete prechecks, with no registration escape hatch."""
    from weakref import WeakKeyDictionary, ref
    issued: Any = WeakKeyDictionary()
    missing = object()
    def issue(reconstruct, prior_registry=None):
        credential = object()
        issued[reconstruct] = (ref(reconstruct), credential, prior_registry)
        return reconstruct, credential
    def checked_historical(corpus: Corpus, receipts: dict[str, Any], inputs: tuple[Any, Any, Any], *, evidence_view: Any = None, _locked_ledgers: dict[str, bytes] | None = None) -> Any:
        return issue(historical_precheck(corpus, receipts, inputs, evidence_view=evidence_view, _locked_ledgers=_locked_ledgers))
    def checked_preserved(corpus: Corpus, receipts: dict[str, Any]) -> Any:
        reconstruct, prior_registry = preserved_precheck(corpus, receipts)
        return issue(reconstruct, prior_registry)
    def binding(value):
        if not isinstance(value, tuple) or len(value) != 2 or not callable(value[0]):
            raise PipelineError("M1 source inheritance lacks actual verified source/M1 evidence")
        try:
            found = issued.get(value[0], missing)
        except TypeError:
            found = missing
        if found is missing or found[0]() is not value[0] or found[1] is not value[1]:
            raise PipelineError("M1 source inheritance reconstructor was not issued by this real precheck")
        return found
    def consume(value: Any, current: dict[str, Any], producer: dict[str, Any], ids: tuple[str, str, str]) -> str:
        binding(value)
        return value[0](current, producer, ids)
    def consume_registry(value: Any) -> tuple[bytes, str]:
        found = binding(value)
        if found[2] is None:
            raise PipelineError("M1 historical source proof cannot authorize a preserved-source registry transition")
        return found[2]()
    return checked_historical, checked_preserved, consume, consume_registry


(_m1_source_successor_reconstructor, _m1_preserved_source_reconstructor,
 _m1_use_source_reconstructor, _m1_use_preserved_source_registry) = _m1_bind_source_reconstructor_issuer(
    _m1_source_successor_reconstructor, _m1_preserved_source_precheck,
)
del _m1_bind_source_reconstructor_issuer, _m1_preserved_source_precheck


'''.replace('\n','\r\n')
s=s[:a]+new+s[b:]
a=s.index('def _m1_alignment_reconstructor(');b=s.index('def _is_timezone_aware_iso8601',a)
new='''def _m1_has_registered_preserved_source(receipts: dict[str, Any]) -> bool:
    ids = [row["receipt_id"] for row in receipts.get("by_id", {}).values()
           if row.get("stage") == "M1" and row.get("scope_id") == "M1-V13-07"
           and row.get("role") == "adjudicator" and row.get("status") == "accepted"]
    if len(ids) != 1:
        return False
    review = receipts["by_id"].get(receipts["by_id"][ids[0]]["review_of_receipt_id"], {})
    producer = receipts["by_id"].get(review.get("review_of_receipt_id"), {})
    if not producer:
        return False
    raw = _m2_locked_reference({"path": producer["output_path"], "sha256": producer["output_sha256"]})
    return "source_preserved_successor" in load_json(raw)


def _m1_current_scope_receipts(corpus: Corpus) -> dict[str, Any]:
    """Validate all registry structure and actual current M1 chain outputs.

    Unrelated stale M2/M3 output bytes are not an M1 consumption dependency.
    Every actual M1 output and inherited source dependency is still checked.
    """
    raw = TASK_RECEIPTS_PATH.read_bytes()
    values = list(csv.reader(io.StringIO(raw.decode("utf-8")), delimiter="\\t"))
    if not values or tuple(values[0]) != TASK_RECEIPT_HEADER or any(len(r) != len(TASK_RECEIPT_HEADER) for r in values[1:]):
        raise PipelineError("M1 cannot select outputs from a malformed receipt registry")
    rows = [dict(zip(TASK_RECEIPT_HEADER, r, strict=True)) for r in values[1:]]
    selected = {row["receipt_id"] for row in rows if row["stage"] == "M1"
                and row["role"] == "adjudicator" and row["status"] == "accepted"}
    report = _pipeline_governance.validate_selected_task_receipts(selected, workspace_root=ROOT, include_review_ancestors=True)
    expected = {batch["batch_id"] for batch in chinese_alignment_batches(corpus)}
    actual = [row["scope_id"] for row in report.get("by_id", {}).values()
              if row.get("stage") == "M1" and row.get("role") == "adjudicator" and row.get("status") == "accepted"]
    if set(actual) != expected or len(actual) != len(expected):
        report["valid"] = False
        report["errors"].append("M1 current accepted chains must cover each canonical batch exactly once")
    if TASK_RECEIPTS_PATH.read_bytes() != raw:
        raise PipelineError("M1 registry changed during selected output validation")
    return report


def _m1_alignment_reconstructor(corpus: Corpus, receipts: dict[str, Any],
    source_inputs: tuple[Path, Path, Path] | None = None) -> Any:
    if _m1_has_registered_preserved_source(receipts):
        # The new precheck internally composes the actual eight-patch precheck.
        # It is not an OR alternative that can omit the source predecessor.
        return _m1_preserved_source_reconstructor(corpus, receipts)
    if source_inputs is not None:
        return _m1_source_successor_reconstructor(corpus, receipts, source_inputs)
    if __package__:
        from . import source_preserved_successor as preserved
    else:
        import source_preserved_successor as preserved
    view, refs = preserved._load_exact_source_history()
    return _m1_source_successor_reconstructor(corpus, receipts, refs, evidence_view=view)


'''.replace('\n','\r\n')
s=s[:a]+new+s[b:]
for func,following in [('validate_chinese_alignment','def '),('assemble_m1_alignment_ledger','def command_m1_assemble')]:
 a=s.index('def '+func+'(');b=s.index(following,a+5) if following=='def ' else s.index(following,a)
 piece=s[a:b];assert 'receipts = validate_task_receipts()' in piece
 piece=piece.replace('receipts = validate_task_receipts()','receipts = _m1_current_scope_receipts(corpus)',1)
 s=s[:a]+piece+s[b:]
p.write_bytes(s.encode())
p=Path('source-successor-tech/candidate/scripts/source_preserved_successor.py');s=p.read_text();s=s.replace('from . import novel_pipeline as p','''if __package__:
    from . import novel_pipeline as p
else:
    import sys
    from pathlib import Path
    main = sys.modules.get("__main__")
    if (getattr(main, "__file__", None)
            and Path(main.__file__).resolve() == Path(__file__).with_name("novel_pipeline.py").resolve()):
        p = main
    else:
        import novel_pipeline as p''',1)
s=s.replace('    from . import editorial_delta as editorial\n    root = p.ROOT','    if __package__:\n        from . import editorial_delta as editorial\n    else:\n        import editorial_delta as editorial\n    root = p.ROOT',1);p.write_text(s)
