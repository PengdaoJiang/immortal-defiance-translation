"""Reproduce only the installed observer/verified Path-alias interaction.

This does not simulate literary acceptance or run a guard. It exercises the
same Path.open alias operation used by the already-proven real ten-file context.
"""
import hashlib
import json
from pathlib import Path
from unittest import mock
from diagnose import P, ROOT, HERE, READS, read, save

def main():
    read(ROOT / "scripts/novel_pipeline.py")
    read(ROOT / "scripts/m3_m2_validation_reuse.py")
    enumeration = json.loads(read(HERE.parent / "m5-eight-source-m2-generated-evidence-20261023/enumeration.json"))
    physical = {row["logical_path"]: row for row in enumeration["actual_existing_old_physical_witnesses"]}
    classes = {row["path"]: row for row in enumeration["generated_source_classes"]}
    original_open = Path.open
    results = []
    for logical in ("build/manifests/paragraphs.jsonl", "build/manifests/source-units.jsonl"):
        target = (ROOT / logical).resolve()
        source = (ROOT / physical[logical]["path"]).resolve()
        before = read(target)
        old = read(source)
        assert hashlib.sha256(before).hexdigest().upper() == classes[logical]["current_sha256"]
        assert hashlib.sha256(old).hexdigest().upper() == classes[logical]["signed_sha256"]
        def read_old(path, mode="r", buffering=-1, encoding=None, errors=None, newline=None):
            if path.resolve() == target:
                assert mode in {"r", "rt", "rb"}
                return original_open(source, mode, buffering=buffering, encoding=encoding, errors=errors, newline=newline)
            return original_open(path, mode, buffering=buffering, encoding=encoding, errors=errors, newline=newline)
        result = dict(logical=logical, physical=source.relative_to(ROOT).as_posix(),
            expected_old_sha256=classes[logical]["signed_sha256"],
            actual_live_sha256=classes[logical]["current_sha256"],
            exact_signed_alias_without_observer=False)
        with mock.patch.object(Path, "open", read_old):
            assert target.read_bytes() == old
            result["exact_signed_alias_without_observer"] = True
            try:
                with P.M3M2GuardReadSet():
                    target.read_bytes()
            except P.M3M2AcceptanceReuseError as exc:
                result.update(observer_rejected=True, error=str(exc))
            else:
                raise AssertionError("expected the installed observer's exact alias/stat conflict")
            assert Path.open is read_old
            assert target.read_bytes() == old
        assert Path.open is original_open
        assert target.read_bytes() == before
        result["exception_restored_alias_and_live_reads"] = True
        results.append(result)
    save("observer-subresults.json", dict(scope="exact installed observer plus actual old-metadata aliases; no full guard or acceptance simulation", results=results))
    save("observer-direct-inputs.json", dict(schema_version=1, files=list(READS.values())))
    print(json.dumps(results, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
