def _m1_bind_source_reconstructor_issuer(precheck: Any) -> tuple[Any, Any]:
    """Bind consumption to the exact closure issued by this real precheck.

    Issuance is private to the wrapper; there is no public token or registrar
    that can authorize an arbitrary callback. Weak keys keep this invocation's
    evidence alive only while its issued reconstructor is still held.
    """
    from weakref import WeakKeyDictionary, ref
    issued: Any = WeakKeyDictionary()
    missing = object()
    def checked_precheck(corpus: Corpus, receipts: dict[str, Any], inputs: tuple[Path, Path, Path]) -> Any:
        reconstruct = precheck(corpus, receipts, inputs)
        credential = object()
        issued[reconstruct] = (ref(reconstruct), credential)
        return reconstruct, credential
    def consume(value: Any, current: dict[str, Any], producer: dict[str, Any], ids: tuple[str, str, str]) -> str:
        if not isinstance(value, tuple) or len(value) != 2 or not callable(value[0]):
            raise PipelineError("M1 source inheritance lacks actual verified source/M1 evidence")
        try:
            binding = issued.get(value[0], missing)
        except TypeError:
            binding = missing
        if binding is missing or binding[0]() is not value[0] or binding[1] is not value[1]:
            raise PipelineError("M1 source inheritance reconstructor was not issued by this real precheck")
        return value[0](current, producer, ids)
    return checked_precheck, consume


_m1_source_successor_reconstructor, _m1_use_source_reconstructor = _m1_bind_source_reconstructor_issuer(
    _m1_source_successor_reconstructor,
)
del _m1_bind_source_reconstructor_issuer
