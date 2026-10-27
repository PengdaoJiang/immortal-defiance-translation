import hashlib
import json
import time
from unittest import mock
from review_support import ROOT, JOB, P_JOB, install_write_guard, load_pipeline

install_write_guard()
p = load_pipeline(JOB / 'candidate/after/novel_pipeline.py', 'review_actual_candidate')
before = load_pipeline(ROOT / 'scripts/novel_pipeline.py', 'review_actual_before')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

paths = {ROOT / 'scripts/novel_pipeline.py', ROOT / 'AGENTS.md', ROOT / '仙逆.txt', ROOT / 'source-cleaning-log.md', ROOT / 'data/editorial/patches.json', p.TASK_RECEIPTS_PATH, p.M2_NOMENCLATURE_SNAPSHOT_PATH, p.GATE_PATH, p.RESEARCH_SOURCES_PATH}
paths.update(p.NOMENCLATURE_DIR.glob('*.tsv'))
paths.update(p.NOMENCLATURE_DIR.glob('*.json'))
paths.update(p.TERMBASE_DIR.glob('*.*'))
paths.update(P_JOB / name for name in ['diagnosis.md','candidate.patch','candidate/before/novel_pipeline.py','candidate/after/novel_pipeline.py','test_stage_view_diagnostic.py'])
locks_before = {str(path): digest(path) for path in sorted(paths)}
assert locks_before[str(p.M2_NOMENCLATURE_SNAPSHOT_PATH)] == '104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B'
assert locks_before[str(ROOT / 'scripts/novel_pipeline.py')] == '65A396810D91DA96EEA6533D3044BE4FEBDBF4741CA45C7E0E412A9B2C7D0084'
started = time.monotonic()
print('Actual formal read-only verification started', flush=True)
current = p._current_corpus_for_assembly()
corpus, critical = current[-2:]
with mock.patch.object(p, '_current_corpus_for_assembly', return_value=current):
    chinese = p.require_m2_external_acceptance_for_m3(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
snapshot = p.validate_m2_nomenclature_snapshot(chinese, critical)
print('Actual M0/M1/M2 entry and Chinese snapshot passed', flush=True)
full = p.validate_nomenclature(corpus, critical)
full_snapshot = p.validate_m2_nomenclature_snapshot(full, critical)
print('Actual full-stage report checked; values only, no candidate prose emitted', flush=True)
probe = JOB / 'test-work/actual-empty-m3-candidate'
probe.mkdir(parents=True, exist_ok=True)
assembly = {}
for label, module in [('root', before), ('revised', p)]:
    with mock.patch.object(module, '_current_corpus_for_assembly', return_value=current):
        try:
            module.assemble_m3_naming_system(probe)
        except module.PipelineError as exc:
            assembly[label] = str(exc)
        else:
            raise AssertionError('Empty candidate must never pass')
assert 'current accepted M2 snapshot' in assembly['root'], assembly
assert 'missing its frozen N0 census' in assembly['revised'], assembly
assert chinese['valid'] and chinese['chinese_research_complete'] and snapshot['complete']
assert chinese['chinese_projection_sha256'] == '56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247'
assert full['chinese_projection_sha256'] == chinese['chinese_projection_sha256']
locks_after = {str(path): digest(path) for path in sorted(paths)}
assert locks_before == locks_after
result = {
    'scope': 'Actual formal M0/M1/M2 and full nomenclature validation, in memory; actual M3 assembly prelude with deliberately absent N0 candidate. No complete candidate assembly, no run_build, no writes to repository artifacts.',
    'critical_sha256': critical,
    'chinese': {k: chinese[k] for k in ['valid','chinese_research_complete','chinese_projection_sha256','item_count','active_item_count']},
    'snapshot': snapshot,
    'full': {k: full[k] for k in ['valid','chinese_research_complete','english_naming_complete','canonical_promotion_complete']},
    'full_error_count': len(full['errors']),
    'full_error_table_mentions': {name: sum(name in error for error in full['errors']) for name in ['english-precedents','rendering-candidates','dossiers','name-analysis']},
    'full_snapshot': full_snapshot,
    'assembly_prelude': assembly,
    'protected_locks_before': locks_before,
    'protected_locks_after': locks_after,
    'unchanged': True,
    'elapsed_seconds': round(time.monotonic()-started, 2),
}
(JOB / 'verification-actual.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps({k: result[k] for k in ['chinese','full','full_error_count','assembly_prelude','unchanged','elapsed_seconds']}, ensure_ascii=False), flush=True)
