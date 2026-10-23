"""Independent exact metadata-alias/observer increment; no acceptance fixture."""
from pathlib import Path
import ast
import hashlib
import importlib.util
import json
import sys
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())
AUTHOR = ROOT / "build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-m2-guard-read-domain-20261023"
SPEC = importlib.util.spec_from_file_location("independent_guard_loader", AUTHOR / "candidate_loader.py")
LOADER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LOADER)
P = LOADER.load_candidate()
OLD = ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/candidate-build/manifests"
FILES = [(ROOT / "build/manifests" / name, OLD / name) for name in ("paragraphs.jsonl", "source-units.jsonl")]
READS = {}
def read(path):
    raw = path.read_bytes()
    READS[path.relative_to(ROOT).as_posix()] = dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))
    return raw
def save(name, data):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
def main():
    # Only isolate the changed read branch: this two-binding fixture is NOT a
    # claimed ten-file proof, accepted chain, M1/M2 guard, or source permission.
    bindings = dict(FILES)
    watched = []
    expected = {}
    for logical, physical in FILES:
        expected[logical] = read(physical)
        for path in (logical, physical):
            raw = read(path)
            watched.append(dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper()))
        assert read(logical) != expected[logical]
    before, candidate = LOADER.source()
    a = {n.name: n for n in ast.parse(before).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    b = {n.name: n for n in ast.parse(candidate).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    assert set(a) == set(b)
    assert [name for name in a if ast.dump(a[name]) != ast.dump(b[name])] == ["_m2_source_predecessor_reads"]
    saved = (Path.open, Path.exists, Path.is_file, Path.glob)
    fixture = (bindings, None, "fixture-not-a-proof", (), {}, watched)
    rejected = []
    def reject(label, operation, error):
        try: operation()
        except error as exc: rejected.append(dict(case=label, error=str(exc)))
        else: raise AssertionError("not rejected: " + label)
    old_node = a["_m2_source_predecessor_reads"]
    old_function = compile(ast.Module(body=[old_node], type_ignores=[]), "exact_before_context", "exec")
    env = dict(P.__dict__)
    exec(old_function, env, env)
    baseline = env["_m2_source_predecessor_reads"]
    # The old function's globals must share the same fixture for this isolated
    # branch test; this is not a fabricated validator or permission result.
    env["_m2_source_old_read_bindings"] = lambda *args, **kwargs: fixture
    R = sys.modules[P.M3M2GuardReadSet.__module__]
    for logical, physical in FILES:
        with baseline(None, "fixture", {}, {}, candidate_root=ROOT, originals={}):
            def old_observer_read():
                with R.M3M2GuardReadSet(): logical.read_bytes()
            reject("before-real-alias:" + logical.name, old_observer_read, R.M3M2AcceptanceReuseError)
    with mock.patch.object(P, "_m2_source_old_read_bindings", return_value=fixture):
        try:
            with P._m2_source_predecessor_reads(None, "fixture", {}, {}, candidate_root=ROOT, originals={}):
                with R.M3M2GuardReadSet() as observer:
                    for logical, physical in FILES:
                        assert logical.read_bytes() == expected[logical]
                        reject("write:" + logical.name, lambda logical=logical: logical.open("wb"), P.PipelineError)
                binding = observer.freeze()
                keys = {path for path, signature in binding.dependencies}
                expected_keys = {R._path_key(path) for pair in FILES for path in pair}
                assert expected_keys.issubset(keys), (expected_keys, keys)
                real_signature = R._stat_signature
                for key in sorted(expected_keys):
                    def missing(path, key=key):
                        return None if R._path_key(path) == key else real_signature(path)
                    with mock.patch.object(R, "_stat_signature", missing):
                        reject("dependency-drift:" + key, lambda: R.assert_m3_m2_guard_dependencies_unchanged(binding), R.M3M2AcceptanceReuseError)
                raise RuntimeError("intentional independent context exception")
        except RuntimeError as exc:
            assert str(exc) == "intentional independent context exception"
    assert saved == (Path.open, Path.exists, Path.is_file, Path.glob)
    for ref in watched: P._m2_locked_reference(ref)
    for logical, physical in FILES: assert read(logical) != expected[logical]
    result = dict(scope="Isolated read-branch fixture using exact four actual metadata files; not source proof or guard acceptance", baseline_alias_rejections=2, fixed_alias_reads=2, both_logical_and_physical_monitored=True, writes_rejected=2, four_endpoint_drift_rejections=4, forced_exception_restored=True, other_functions_AST_equal=True, candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(), negatives=rejected)
    save("alias-results.json", result)
    save("alias-inputs.json", dict(files=list(READS.values())))
    print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)
if __name__ == "__main__": main()
