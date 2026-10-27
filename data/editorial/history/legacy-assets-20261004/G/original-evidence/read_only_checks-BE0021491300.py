from pathlib import Path
import importlib.util, sys, json, hashlib
from unittest import mock

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
sys.path.insert(0, str(ROOT))

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    # Root-path relocation only; execute the locked candidate code without
    # rewriting it. Every pipeline read resolves to formal read-only inputs.
    module.__file__ = str(ROOT / 'scripts/novel_pipeline.py')
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def main():
    p = load('g_counter_readonly', JOB / 'candidate/novel_pipeline.py')
    protected = ['仙逆.txt', 'data/editorial/patches.json', 'data/editorial/gate.json',
                 'data/editorial/milestones.json', 'data/governance/task-receipts.tsv',
                 'data/editorial/m2-chinese-nomenclature-snapshot.json',
                 'data/editorial/m3-english-naming-snapshot.json']
    protected += ['data/termbase/' + n for n in ('entities.tsv', 'terms.tsv', 'aliases.tsv', 'relations.tsv', 'term-variants.tsv', 'candidates.tsv', 'candidate-links.tsv', 'corpus-manifest.json')]
    before = {v: sha(ROOT / v) for v in protected}
    config = p.load_config()
    raw, source, lines, stats = p.read_and_validate_baseline(config)
    records, patch_log = p.apply_patches(lines, config)
    corpus = p.segment_corpus(records, lines, config)
    critical = '\r\n'.join(v.text for v in records) + '\r\n'
    critical_hash = p.sha256_text(critical)
    audit = p.build_audit(stats, critical.encode('utf-8'), critical, corpus, patch_log)
    termbase = p.validate_termbase(config, corpus, source, lines, records)
    receipts = p.validate_task_receipts()
    alignment = p.validate_chinese_alignment(corpus)
    from scripts import m2_recovery_successor as successor
    foundation = successor.m0_external_route_compatibility(p, audit, receipts)
    expected_milestone = JOB / 'candidate/milestones-G-only.json'
    original_read = Path.read_bytes
    def overlay_read(path):
        return original_read(expected_milestone) if path.resolve() == (ROOT / 'data/editorial/milestones.json').resolve() else original_read(path)
    rejection = None
    with mock.patch.object(Path, 'read_bytes', overlay_read):
        try:
            successor.m0_external_route_compatibility(p, audit, receipts)
        except p.PipelineError as exc:
            rejection = str(exc)
    assert rejection and 'live target differs' in rejection, rejection
    result = {
        'candidate_sha256': sha(JOB / 'candidate/novel_pipeline.py'),
        'mainline_observed_sha256': sha(ROOT / 'scripts/novel_pipeline.py'),
        'source_sha256': sha(ROOT / config['source_path']),
        'critical_sha256': critical_hash,
        'termbase_report': termbase,
        'receipt_valid': receipts['valid'], 'receipt_count': receipts['receipt_count'],
        'm0_compatibility_valid': foundation['valid'],
        'm0_binding': foundation.get('binding'),
        'm1_valid': alignment['valid'], 'm1_complete_for_translation': alignment['complete_for_translation'],
        'milestone_G_only_overlay_rejected_by_current_parent': rejection,
        'protected_before': before,
        'protected_after': {v: sha(ROOT / v) for v in protected},
        'formal_build_or_merge_executed': False,
    }
    assert result['protected_before'] == result['protected_after']
    assert termbase['foundation_valid'] and len(termbase['errors']) == 1
    assert '夜无忧' in termbase['errors'][0] and 'SU-000899' in termbase['errors'][0]
    assert foundation['valid'] and alignment['valid'] and alignment['complete_for_translation']
    (JOB / 'evidence/read-only-checks.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k not in ('termbase_report','protected_before','protected_after')}, ensure_ascii=False, indent=2))

if __name__ == '__main__': main()
