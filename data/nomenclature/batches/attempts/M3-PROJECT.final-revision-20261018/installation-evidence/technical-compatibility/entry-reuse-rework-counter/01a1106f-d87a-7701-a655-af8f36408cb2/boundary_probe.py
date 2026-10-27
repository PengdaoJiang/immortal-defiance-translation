"""Two additional stat/glob boundary probes; no guard/corpus execution."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
HELPER = ROOT / 'build/cli-construction/m3-entry-reuse-technical-rework-20261006-q/job-01/m3_m2_validation_reuse.py'
spec = importlib.util.spec_from_file_location('bounded_boundary_reuse', HELPER)
reuse = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = reuse
spec.loader.exec_module(reuse)
area = HERE / 'boundary-fixtures'
area.mkdir(exist_ok=True)
path = area / 'metadata-retained.txt'
path.write_bytes(b'AAAA')
before_stat = path.stat()
rs = reuse.M3M2GuardReadSet()
with rs:
    assert path.read_bytes() == b'AAAA'
binding = rs.freeze()
path.write_bytes(b'BBBB')
os.utime(path, ns=(before_stat.st_atime_ns, before_stat.st_mtime_ns))
signature_equal = reuse._stat_signature(path) == binding.dependencies[0][1]
try:
    reuse.assert_m3_m2_guard_dependencies_unchanged(binding)
    metadata_case = {'accepted': True}
except reuse.M3M2AcceptanceReuseError as exc:
    metadata_case = {'accepted': False, 'rejection': str(exc)}
metadata_case.update(bytes_changed=True, all_signature_fields_equal=signature_equal,
    ordinary_API='same-length in-place write followed by os.utime restoring mtime; Windows ctime is unchanged here',
    classification='documented metadata-preserving boundary; not protection against all content changes')
assert metadata_case['accepted'] == signature_equal

directory = area / 'glob'
directory.mkdir(exist_ok=True)
first, second = directory / 'a.jsonl', directory / 'b.jsonl'
first.write_bytes(b'a')
if second.exists(): second.unlink()
rs = reuse.M3M2GuardReadSet()
with rs:
    list(directory.glob('*.jsonl'))
binding = rs.freeze()
directory_stat = directory.stat()
prior_sig = reuse._stat_signature(directory)
second.write_bytes(b'b')
os.utime(directory, ns=(directory_stat.st_atime_ns, directory_stat.st_mtime_ns))
try:
    reuse.assert_m3_m2_guard_dependencies_unchanged(binding)
except reuse.M3M2AcceptanceReuseError as exc:
    glob_case = {'rejected': True, 'rejection': str(exc),
        'directory_signature_equal': reuse._stat_signature(directory) == prior_sig}
else:
    raise AssertionError('new glob member must be detected')
if glob_case['directory_signature_equal']:
    assert 'a directory read' in glob_case['rejection']

source_path = ROOT / 'scripts/novel_pipeline.py'
source = source_path.read_text(encoding='utf-8')
functions = {n.name: n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)}
seen, pending = set(), ['require_m2_external_acceptance_for_m3']
while pending:
    name = pending.pop()
    if name in seen or name not in functions:
        continue
    seen.add(name)
    for node in ast.walk(functions[name]):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in functions:
            pending.append(node.func.id)
io_methods = {'open', 'read_bytes', 'read_text', 'exists', 'is_file', 'glob', 'rglob', 'iterdir',
              'is_dir', 'connect', 'ZipFile', 'stat', 'listdir', 'scandir'}
io = []
for name in sorted(seen):
    for node in ast.walk(functions[name]):
        if isinstance(node, ast.Call) and (
            isinstance(node.func, ast.Attribute) and node.func.attr in io_methods
            or isinstance(node.func, ast.Name) and node.func.id == 'open'
        ):
            io.append({'function': name, 'line': node.lineno, 'expression': ast.get_source_segment(source, node)})
result = {'metadata_preserving_content_change': metadata_case, 'glob_membership_independent_of_stat': glob_case,
    'static_pipeline_named_call_closure_count': len(seen), 'static_pipeline_io': io,
    'static_scope_note': 'Lexical closure over same-module named calls, includes conditional branches; dynamic governance/recovery calls independently read by C, not certified by this closure. No full guard executed.',
    'real_M2_guard_runs': 0, 'real_corpus_component_runs': 0,
    'inputs': [{'path': p.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest().upper()}
               for p in (HELPER, source_path)]}
(HERE / 'boundary-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'metadata_preserving_content_change': metadata_case, 'glob_membership_independent_of_stat': glob_case}))
