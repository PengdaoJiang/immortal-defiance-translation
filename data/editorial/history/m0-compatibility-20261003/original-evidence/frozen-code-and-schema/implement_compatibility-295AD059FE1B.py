"""Apply a fixed candidate only inside this new isolated root; emit a reviewable diff."""
from pathlib import Path
import ast
import difflib
import hashlib
import inspect
import json
import sys

JOB = Path(__file__).resolve().parent
ROOT = JOB / 'isolated'
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()
def put_new(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as out:
        out.write(raw)
def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
def replace_once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

config = p.load_config()
raw, source_text, lines, stats = p.read_and_validate_baseline(config)
records, patch_log = p.apply_patches(lines, config)
corpus = p.segment_corpus(records, lines, config)
critical_text = '\r\n'.join(row.text for row in records) + '\r\n'
audit = p.build_audit(stats, critical_text.encode('utf-8'), critical_text, corpus, patch_log)
capture_source = inspect.getsource(p.m0_foundation_subject_sha256)
capture_source = capture_source.replace('def m0_foundation_subject_sha256(', 'def capture_payload(', 1)
capture_source = replace_once(capture_source, 'return canonical_payload_sha256(payload)', 'return payload')
namespace = dict(p.__dict__)
exec(capture_source, namespace)
payload = namespace['capture_payload'](audit)
assert p.canonical_payload_sha256(payload) == 'EA9B798DD1FDF8255B6945F080F1BD1FEA99157CB3E7247FEBB5EFEB4482B9AC'
prior = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
receipts = p.validate_task_receipts()
before = p.resolve_accepted_receipt_scope(receipts, stage='M0', scope_id='PROJECT', subject_sha256=p.m0_foundation_subject_sha256(audit))
put_new(JOB / 'before-m0.json', json_bytes({'current_subject_sha256': p.m0_foundation_subject_sha256(audit), 'm0_chain': before, 'receipt_registry_valid': receipts['valid']}))
basis_path = Path('docs/workflow/m0-operational-compatibility-20261003.md')
manifest_path = Path('data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json')
basis_raw = (JOB / 'technical-basis.candidate.md').read_bytes()
put_new(ROOT / basis_path, basis_raw)
current_paths = ('data/governance/schema.md', 'docs/workflow/route-revision-20260919.md', 'AGENTS.md', basis_path.as_posix())
deltas = [{
    'path': row['path'], 'historical_sha256': row['sha256'],
    'current_sha256': sha((ROOT / row['path']).read_bytes()), 'historical_bytes_recovered': False,
    'scope': ('真实 CLI UUID 精确语法及身份来源；原路径身份、原三任务／载荷合同不变。' if row['path'].endswith('schema.md') else
              '现行 M2 职责收敛与施工承接；不改底本／语言／用途／最终阶段 DAG 或文学责任。')
} for row in prior['m0_authority']['locked_files'] if row['path'] in current_paths[:2]]
evidence = {
    'schema_version': 1, 'compatibility_id': 'M0-OPERATIONAL-COMPATIBILITY-20261003',
    'artifact_type': 'fixed-operational-compatibility-evidence',
    'formal_acceptance': False, 'new_literary_acceptance': False,
    'identity_source': '宿主本次 thread.started；不使用 owner 或继承环境 ID，不借旧作者签本依据。',
    'prepared_by_task_id': None,
    'predecessor': {'path': p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH.relative_to(ROOT).as_posix(), 'sha256': p.M2_RECOVERY_ROUTE_SUCCESSOR_SHA256},
    'continuation': {'path': p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH.relative_to(ROOT).as_posix(), 'sha256': p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256},
    'incident': {'path': p.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH.relative_to(ROOT).as_posix(), 'sha256': p.M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256},
    'current_files': [{'path': rel, 'sha256': sha((ROOT / rel).read_bytes())} for rel in current_paths],
    'known_operational_deltas': deltas,
    'foundation': {
        'current_subject_sha256': p.canonical_payload_sha256(payload),
        'accepted_historical_subject_sha256': prior['m0_authority']['subject_sha256'],
        'stable_projection_sha256': p.canonical_payload_sha256({key: value for key, value in payload.items() if key != 'receipt_contract_sha256'}),
        'current_payload': payload,
        'digest_attribution_limit': '仅 receipt_contract 摘要代回可复现旧 subject；未恢复旧 schema／route 字节，不能声称原作者重审当前 subject。',
    },
    'technical_inputs': [{
        'path': rel, 'sha256': sha((Path('.') / rel).read_bytes()), 'read_date': '2026-10-03'
    } for rel in (
        'build/cli-construction/resume-m1-technical-review-20261003-a/job-01/technical-review.md',
        'build/cli-construction/resume-sol-20261003-a/job-04/recovery-successor.proposal.json')],
    'authority': '本次根 AGENTS 与短任务明确授权必要兼容；主任务单写入，本文不新增文学批准层。',
    'exclusions': ['未来任意 schema／route 变动', '基线／拓扑／用途／语言／来源政策／文学责任原则变动',
                   'M1 收据尾段及 182 包迁移', '尚在审的六问', 'M2／M3 或严格 termbase／gate 豁免'],
}
evidence_raw = json_bytes(evidence)
put_new(ROOT / manifest_path, evidence_raw)
put_new(JOB / 'M0-OPERATIONAL-COMPATIBILITY-20261003.candidate.json', evidence_raw)
pipeline_path = ROOT / 'scripts/novel_pipeline.py'
successor_path = ROOT / 'scripts/m2_recovery_successor.py'
original_pipeline = pipeline_path.read_text(encoding='utf-8')
original_successor = successor_path.read_text(encoding='utf-8')
new_pipeline = replace_once(original_pipeline, 'def m0_foundation_subject_sha256(audit: dict[str, Any]) -> str:',
                            'def m0_foundation_payload(audit: dict[str, Any]) -> dict[str, Any]:')
new_pipeline = replace_once(new_pipeline, '    return canonical_payload_sha256(payload)\n\n\ndef audit_markdown',
    '''    return payload


def m0_foundation_subject_sha256(audit: dict[str, Any]) -> str:
    return canonical_payload_sha256(m0_foundation_payload(audit))


def resolve_m0_foundation_chain(audit: dict[str, Any], receipts: dict[str, Any]) -> dict[str, Any]:
    """Keep ordinary subject resolution; inherit only one fixed technical delta."""
    subject = m0_foundation_subject_sha256(audit)
    current = resolve_accepted_receipt_scope(
        receipts, stage="M0", scope_id="PROJECT", subject_sha256=subject,
    )
    if current["valid"]:
        return current
    try:
        try:
            from scripts.m2_recovery_successor import m0_operational_compatibility
        except ModuleNotFoundError:
            from m2_recovery_successor import m0_operational_compatibility
        return m0_operational_compatibility(sys.modules[__name__], audit, receipts)
    except (PipelineError, OSError, KeyError, ValueError) as exc:
        return {**current, "errors": [*current["errors"], str(exc)]}


def audit_markdown''')
new_pipeline = replace_once(new_pipeline, 'M3_CONSOLIDATED_RECEIPTS_PATH = (',
    f'''M0_OPERATIONAL_COMPATIBILITY_PATH = (
    ROOT / "data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json"
)
M0_OPERATIONAL_COMPATIBILITY_SHA256 = "{sha(evidence_raw)}"
M3_CONSOLIDATED_RECEIPTS_PATH = (''')
new_pipeline = replace_once(new_pipeline, '        ROOT / "data" / "governance" / "schema.md",',
    '''        ROOT / "data" / "governance" / "schema.md",
        Path(__file__).with_name("m2_recovery_successor.py").resolve(),
        M0_OPERATIONAL_COMPATIBILITY_PATH,
        ROOT / "docs/workflow/m0-operational-compatibility-20261003.md",
        ROOT / "docs/workflow/route-revision-20260919.md",
        ROOT / "AGENTS.md",''')
new_pipeline = replace_once(new_pipeline,
    '''        "m0_project_chain": resolve_accepted_receipt_scope(
            task_receipts,
            stage="M0",
            scope_id="PROJECT",
            subject_sha256=foundation_subject_sha256,
        ),''', '''        "m0_project_chain": resolve_m0_foundation_chain(audit, task_receipts),''')
functions = (JOB / 'm0_compatibility_functions.py').read_text(encoding='utf-8')
new_successor = replace_once(original_successor, '\ndef composite_authority(', '\n' + functions + '\n\ndef composite_authority(')
new_successor = replace_once(new_successor,
    '    for locked in authority["locked_files"]:\n', '    operational_drift = False\n    for locked in authority["locked_files"]:\n')
new_successor = replace_once(new_successor,
    '''            raise p.PipelineError(f"M2 recovery successor M0 evidence has drifted: {locked['path']}")
    if not receipts.get("valid"):''',
    '''            if locked["path"] in {"data/governance/schema.md", "docs/workflow/route-revision-20260919.md"}:
                operational_drift = True
            else:
                raise p.PipelineError(f"M2 recovery successor M0 evidence has drifted: {locked['path']}")
    if not receipts.get("valid"):''')
# Validate legacy chain first so its existing rejection messages stay unchanged.
new_successor = replace_once(new_successor, '    actual_old_locks = gate["artifact_locks"]["full_text_alignment_completed"]',
    '''    if operational_drift:
        m0_operational_compatibility(p, None, receipts)
    actual_old_locks = gate["artifact_locks"]["full_text_alignment_completed"]''')
for value in (new_pipeline, new_successor):
    ast.parse(value)
# Mutate only copies this script created, not prior job or shared files.
pipeline_path.write_text(new_pipeline, encoding='utf-8', newline='\r\n')
successor_path.write_text(new_successor, encoding='utf-8', newline='\r\n')
pieces = []
for rel, old, new in (
    ('scripts/novel_pipeline.py', original_pipeline, new_pipeline),
    ('scripts/m2_recovery_successor.py', original_successor, new_successor),
    (manifest_path.as_posix(), '', evidence_raw.decode('utf-8')),
    (basis_path.as_posix(), '', basis_raw.decode('utf-8')),
):
    pieces.extend(difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                  fromfile='a/' + rel if old else '/dev/null', tofile='b/' + rel))
put_new(JOB / 'minimal.patch', ''.join(pieces).encode('utf-8'))
put_new(JOB / 'implementation-locks.json', json_bytes({
    'patch_base_pipeline': '95E807282E1CAB1A308D339A1B4E96EC34500424ED293DEABFBB92D8477C3F27',
    'pipeline_sha256': sha(pipeline_path.read_bytes()), 'successor_sha256': sha(successor_path.read_bytes()),
    'fixed_evidence_sha256': sha(evidence_raw), 'fixed_basis_sha256': sha(basis_raw),
    'minimal_patch_sha256': sha((JOB / 'minimal.patch').read_bytes()),
}))
print(json.dumps({'historical_chain': before, 'fixed_evidence_sha256': sha(evidence_raw), 'patch': str(JOB / 'minimal.patch')}))
