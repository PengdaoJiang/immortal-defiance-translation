"""Build a narrow candidate patch in memory; never edit production or install data."""
from __future__ import annotations

import difflib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "scripts/novel_pipeline.py"

HELPER = '''def _m3_candidate_file_bindings(bindings: Sequence[dict[str, str]]):
    """Resolve all fifteen logical inputs explicitly, without copies or fallback.

    This is only a physical input adapter. It does not publish an effective
    version, change a literary subject, or waive any existing assembly check.
    """
    if __package__:
        from . import editorial_delta as editorial
    else:
        import editorial_delta as editorial
    expected = {"data/nomenclature/manifest.json",
                "data/nomenclature/n0-inventory-coverage.tsv",
                "data/research/sources.tsv"}
    expected.update(f"data/nomenclature/{name}.tsv" for name in NOMENCLATURE_TABLE_SCHEMAS)
    expected.update(f"data/termbase/{name}.tsv" for name in TERMBASE_TABLE_SCHEMAS)
    try:
        view = editorial.PinnedEditorialView(ROOT, bindings)
        if set(view.paths) != expected:
            raise PipelineError("M3 bindings must declare the complete exact candidate file set")
        paths = {editorial._relative(row["path"]).as_posix(): editorial._inside(ROOT, row["storage_path"])
                 for row in bindings}
        view.verify()
    except editorial.EditorialDeltaError as exc:
        raise PipelineError(f"Invalid M3 candidate bindings: {exc}") from exc
    return view, paths


'''


def candidate_source() -> tuple[str, str]:
    before = SOURCE.read_text(encoding="utf-8")
    after = before

    def change(old: str, new: str) -> None:
        nonlocal after
        if after.count(old) != 1:
            raise AssertionError(f"candidate patch anchor is not unique: {old[:100]!r}")
        after = after.replace(old, new, 1)

    change('''    _m2_successor_candidate: bool = False,
) -> dict[str, Any]:
    """Validate Chinese provenance research separately from English naming."""
''', '''    _m2_successor_candidate: bool = False,
    current_view: Any | None = None,
) -> dict[str, Any]:
    """Validate provenance; an explicit view supplies only the logical TSV tables.

    Manifest, research-source and coverage paths remain explicit inputs. The
    assembly owner verifies the complete pinned set before and after use.
    """
    if current_view is not None and _m2_successor_candidate:
        raise PipelineError("M3 table bindings cannot be used for an M2 source successor")
''')
    change('''            name, errors, nomenclature_dir=effective_nomenclature_dir
''', '''            name, errors, nomenclature_dir=effective_nomenclature_dir,
            **({"current_view": current_view} if current_view is not None else {}),
''')
    change('''            if rows and sha256_bytes((effective_nomenclature_dir / f"{name}.tsv").read_bytes()) != history_hashes[name]:
''', '''            table_bytes = (current_view.read_bytes(f"data/nomenclature/{name}.tsv")
                           if current_view is not None else
                           (effective_nomenclature_dir / f"{name}.tsv").read_bytes()) if rows else b""
            if rows and sha256_bytes(table_bytes) != history_hashes[name]:
''')
    change('''            effective_termbase_dir, table_name, errors
''', '''            effective_termbase_dir, table_name, errors,
            **({"current_view": current_view} if current_view is not None else {}),
''')
    change('''def assemble_m3_naming_system(
''', HELPER + '''def assemble_m3_naming_system(
''')
    change('''    successor_registry_path: Path | None = None,
    registry_path: Path = TASK_RECEIPTS_PATH,
) -> dict[str, Any]:
''', '''    successor_registry_path: Path | None = None,
    registry_path: Path = TASK_RECEIPTS_PATH,
    candidate_bindings: Sequence[dict[str, str]] | None = None,
) -> dict[str, Any]:
''')
    change('''    The candidate is a full-file transaction.  Its M2 Chinese projection and
''', '''    The logical candidate remains a complete file transaction. Explicit
    bindings can reuse exact existing inputs; only different target bytes are
    physically replaced. No unchanged input is inferred from the live tree.
    Its M2 Chinese projection and
''')
    change('''    candidate_nomenclature_dir = root / "nomenclature"
    candidate_termbase_dir = root / "termbase"
    candidate_sources_path = root / "research" / "sources.tsv"
    candidate_receipts = (
''', '''    candidate_view, bound_paths = (None, {}) if candidate_bindings is None else _m3_candidate_file_bindings(candidate_bindings)

    def candidate_file(logical: str) -> Path:
        return bound_paths[logical] if candidate_view is not None else root / logical.removeprefix("data/")

    def candidate_bytes(logical: str) -> bytes:
        return candidate_view.read_bytes(logical) if candidate_view is not None else candidate_file(logical).read_bytes()

    view_options = {"current_view": candidate_view} if candidate_view is not None else {}
    candidate_nomenclature_dir = root / "nomenclature"
    candidate_termbase_dir = root / "termbase"
    candidate_sources_path = candidate_file("data/research/sources.tsv")
    candidate_receipts = (
''')
    # Restrict same-looking anchors to the assembly section, leaving M2 code alone.
    start = after.index("def assemble_m3_naming_system(")
    end = after.index("\ndef _preflight_m3_project_receipts", start)
    body = after[start:end]

    def body_change(old: str, new: str) -> None:
        nonlocal body
        if body.count(old) != 1:
            raise AssertionError(f"assembly patch anchor is not unique: {old[:100]!r}")
        body = body.replace(old, new, 1)

    body_change('''    root = candidate_root.resolve()
''', '''    if __package__:
        from . import editorial_delta as editorial
    else:
        import editorial_delta as editorial
    if editorial._ACTIVE_READ_SCOPE.get() is not None:
        raise PipelineError("cannot assemble M3 inside a deferred read-only scope")
    root = candidate_root.resolve()
''')
    body_change('''    candidate_manifest_path = candidate_nomenclature_dir / "manifest.json"
    candidate_coverage_path = candidate_nomenclature_dir / "n0-inventory-coverage.tsv"
''', '''    candidate_manifest_path = candidate_file("data/nomenclature/manifest.json")
    candidate_coverage_path = candidate_file("data/nomenclature/n0-inventory-coverage.tsv")
''')
    body_change('''        candidate_paths.extend(candidate_nomenclature_dir / f"{name}.tsv" for name in NOMENCLATURE_TABLE_SCHEMAS)
        candidate_paths.extend(candidate_termbase_dir / f"{name}.tsv" for name in TERMBASE_TABLE_SCHEMAS)
''', '''        candidate_paths.extend(candidate_file(f"data/nomenclature/{name}.tsv") for name in NOMENCLATURE_TABLE_SCHEMAS)
        candidate_paths.extend(candidate_file(f"data/termbase/{name}.tsv") for name in TERMBASE_TABLE_SCHEMAS)
''')
    body_change('''                name, table_errors, nomenclature_dir=candidate_nomenclature_dir
''', '''                name, table_errors, nomenclature_dir=candidate_nomenclature_dir,
                **view_options,
''')
    body_change('''            termbase_dir=candidate_termbase_dir,
        )
''', '''            termbase_dir=candidate_termbase_dir,
            **view_options,
        )
''')
    body_change('''            m2_snapshot_path=M2_NOMENCLATURE_SNAPSHOT_PATH,
        )
''', '''            m2_snapshot_path=M2_NOMENCLATURE_SNAPSHOT_PATH,
            **view_options,
        )
''')
    body_change('''            NOMENCLATURE_MANIFEST_PATH: candidate_manifest_path.read_bytes(),
            RESEARCH_SOURCES_PATH: candidate_sources_path.read_bytes(),
''', '''            NOMENCLATURE_MANIFEST_PATH: candidate_bytes("data/nomenclature/manifest.json"),
            RESEARCH_SOURCES_PATH: candidate_bytes("data/research/sources.tsv"),
''')
    body_change('''            payloads[NOMENCLATURE_DIR / f"{table_name}.tsv"] = (
                candidate_nomenclature_dir / f"{table_name}.tsv"
            ).read_bytes()
''', '''            payloads[NOMENCLATURE_DIR / f"{table_name}.tsv"] = candidate_bytes(
                f"data/nomenclature/{table_name}.tsv"
            )
''')
    body_change('''            payloads[TERMBASE_DIR / f"{table_name}.tsv"] = (
                candidate_termbase_dir / f"{table_name}.tsv"
            ).read_bytes()
''', '''            payloads[TERMBASE_DIR / f"{table_name}.tsv"] = candidate_bytes(
                f"data/termbase/{table_name}.tsv"
            )
''')
    body_change('''        post_write: dict[str, Any] = {}
''', '''        if candidate_view is not None:
            candidate_view.verify()
        # Keep the logical full-file contract, but do not rewrite identical bytes.
        inherited_payloads = {path: raw for path, raw in payloads.items()
                              if path.exists() and path.read_bytes() == raw}
        payloads = {path: raw for path, raw in payloads.items() if path not in inherited_payloads}
        post_write: dict[str, Any] = {}
''')
    body_change('''        def verify_formal_projection() -> None:
            final_report = validate_nomenclature(
''', '''        def verify_formal_projection() -> None:
            if candidate_view is not None:
                candidate_view.verify()
            if any(path.read_bytes() != raw for path, raw in inherited_payloads.items()):
                raise PipelineError("M3 unchanged formal input changed during installation")
            final_report = validate_nomenclature(
''')
    after = after[:start] + body + after[end:]
    change('''        successor_registry_path=args.successor_registry,
    )
''', '''        successor_registry_path=args.successor_registry,
        **({"candidate_bindings": load_json(args.candidate_bindings)["bindings"]}
           if getattr(args, "candidate_bindings", None) is not None else {}),
    )
''')
    change('''    m3_assemble.set_defaults(func=command_m3_assemble)
''', '''    m3_assemble.add_argument(
        "--candidate-bindings", type=Path, default=None,
        help="existing locked JSON containing the complete path/storage_path/sha256 bindings; no fallback",
    )
    m3_assemble.set_defaults(func=command_m3_assemble)
''')
    return before, after


def patch_text() -> str:
    before, after = candidate_source()
    return "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                     fromfile="a/scripts/novel_pipeline.py",
                                     tofile="b/scripts/novel_pipeline.py"))


def production_test_source() -> str:
    source = (Path(__file__).parent / "test_m3_reference_inputs.py").read_text(encoding="utf-8")
    source = source.replace('HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[1]',
                            'ROOT = Path(__file__).resolve().parents[1]\nHERE = ROOT / "build/test-m3-reference-inputs"\nHERE.mkdir(parents=True, exist_ok=True)')
    source = source.replace('from scripts import novel_pipeline as live\n', '')
    start = source.index('from m3_reference_input_candidate import candidate_source')
    end = source.index('\ndef logical_paths()', start)
    source = source[:start] + 'from scripts import novel_pipeline as p\n\n' + source[end:]
    # The real current-candidate witness belongs to this cleanup check, not to
    # portable unit tests (that production draft may move or finish later).
    start = source.index('    def test_real_fifteen_file_candidate_uses_exact_unchanged_inputs(')
    end = source.index('\n\nif __name__', start)
    source = source[:start] + source[end:]
    return source


def complete_patch() -> str:
    tests = production_test_source()
    return patch_text() + ''.join(difflib.unified_diff([], tests.splitlines(True),
                            fromfile='/dev/null', tofile='b/tests/test_m3_reference_inputs.py'))


if __name__ == "__main__":
    print(complete_patch(), end="")
