def _m2_source_generated_metadata(
    old_corpus: Corpus, corpus: Corpus, old_critical_path: Path,
) -> list[dict[str, str]]:
    """Check exactly the two standard metadata projections; write nothing."""
    def projection(path: Path, records: Any) -> str:
        path = path.resolve()
        if not path.is_relative_to(ROOT.resolve()) or not path.is_file():
            raise PipelineError("M2 generated-source witness path is missing or outside the workspace")
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for record in records:
                # Exact existing write_jsonl(asdict(record)) format, streamed
                # against the original file instead of copying an 80MB tree.
                expected = (json.dumps(asdict(record), ensure_ascii=False) + "\n").encode("utf-8")
                if handle.readline() != expected:
                    raise PipelineError("M2 generated-source witness is not its exact standard corpus projection: " + path.relative_to(ROOT).as_posix())
                digest.update(expected)
            if handle.read(1):
                raise PipelineError("M2 generated-source witness has extra projection rows")
        return digest.hexdigest().upper()
    result = []
    for logical, attribute in (("build/manifests/paragraphs.jsonl", "paragraphs"),
                               ("build/manifests/source-units.jsonl", "units")):
        # This is the known standard build layout rooted at the signed old
        # critical; no directory search or arbitrary sibling alias is accepted.
        old_path = old_critical_path.parent / Path(logical).relative_to("build")
        old_sha = projection(old_path, getattr(old_corpus, attribute))
        current_sha = projection(ROOT / logical, getattr(corpus, attribute))
        result.append({"logical": logical, "path": old_path.relative_to(ROOT).as_posix(),
            "sha256": old_sha, "current_sha256": current_sha})
    return result
