"""Root-only exact source/M1 installation through the existing standard pipeline."""
from pathlib import Path
from dataclasses import asdict
from datetime import datetime, timezone
import json
import sys

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'project.json').is_file())
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

HERE = Path(__file__).resolve().parent
OUT = HERE / 'm5-eight-source-install-20261023-attempt2'
MAT = ROOT / 'build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-materialization-20261023'
COMB = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023'
M1 = ROOT / 'build/native-construction/m3-install-compatibility-independent-sol-20261018/m5-eight-source-m2m3-transaction-20261023/integration-candidate/m1-poststate-v4'

def read(path, expected):
    raw = path.read_bytes()
    assert p.sha256_bytes(raw) == expected, str(path)
    return raw

def main():
    assert not OUT.exists(), 'Never overwrite an attempted or completed installation record'
    OUT.mkdir()
    read(ROOT / 'scripts/novel_pipeline.py', 'F0F12B52053EA11B1453FEB38F471AC7B766D4EF7C23A8648D6EEF45FE62F970')
    witness = json.loads(read(MAT / 'materialization-results.json', '7163AB9BF552EE499A9BA764C36D33DF0EB9F2DF638D2CC3CC6DD60F7D713D72'))
    manifest = json.loads(read(COMB / 'm2-project/PROJECT-input-manifest.json', '7B60FBAF1B96327DA8C61B2FF20F1B6CA7631A10CEA21755F8427AB9E2A0D672'))
    read(ROOT / witness['baseline']['path'], witness['baseline']['sha256'])
    payloads = {}
    before = {}
    for logical, ref in witness['candidate_ledgers'].items():
        target = ROOT / logical
        before[logical] = p.sha256_bytes(read(target, witness['before_ledgers'][logical]['sha256']))
        payloads[target] = read(ROOT / ref['path'], ref['sha256'])
    controls = [
        ('data/governance/task-receipts.tsv', COMB / 'physical-m2/proposed-post-M1-registry.tsv', '4EC3FA60925C7C06F7607B86AF2A1879728A72C1AE98D8FD765153F0AE39B2B1', 'C70E2E1959A47F7BB1AA6BB18633A561555E875A40FF27E8FBADCDBA5E0D9517'),
        ('data/alignment/zh-review.tsv', M1 / 'zh-review.tsv', '7A9D2398CF220A2AA824D7E89E63B2F478F7C6E8439A26B688850EBA1791B466', 'A3BA1062D2D94031A264F63C85BEA4F00C2FE2609D17D7CFDBE3B997A5B8F7AD'),
        ('data/editorial/gate.json', M1 / 'gate.proposed.json', 'DFD422A94DA97FA21B53BDA9FE1EC52957BC76010FB786F6D5DAE905475DF6B5', '27408AD641EAEC4A0711C6BAD07173F989DD19A98B939A212B9247673AEF447F'),
    ]
    for logical, candidate, old_hash, new_hash in controls:
        before[logical] = p.sha256_bytes(read(ROOT / logical, old_hash))
        payloads[ROOT / logical] = read(candidate, new_hash)
    # Exact generated source, using the same patcher/segmenter/JSONL writer as run_build.
    config = p.load_config()
    _, _, lines, _ = p.read_and_validate_baseline(config)
    # Bind the standard patcher's physical ledger root, not its checks or results.
    # This one process has no concurrent reader; restore before any formal action.
    original_root = p.ROOT
    try:
        p.ROOT = MAT / 'candidate-root'
        records, _ = p.apply_patches(lines, config)
    finally:
        p.ROOT = original_root
    corpus = p.segment_corpus(records, lines, config)
    critical = ('\r\n'.join(r.text for r in records) + '\r\n').encode('utf-8')
    assert p.sha256_bytes(critical) == witness['after_critical_sha256']
    assert critical == read(ROOT / witness['source_generated_outputs']['critical']['path'], witness['after_critical_sha256'])
    p.write_jsonl(OUT / 'paragraphs.jsonl', (asdict(x) for x in corpus.paragraphs))
    p.write_jsonl(OUT / 'source-units.jsonl', (asdict(x) for x in corpus.units))
    units_ref = witness['source_generated_outputs']['units']
    assert (OUT / 'source-units.jsonl').read_bytes() == read(ROOT / units_ref['path'], units_ref['sha256'])
    generated = [
        ('build/zh-critical.txt', critical, witness['before_critical_sha256']),
        ('build/manifests/source-units.jsonl', (OUT / 'source-units.jsonl').read_bytes(), 'EA5035101542553EB03324434E023E7B57A21A11868B577740519E84A03FAB64'),
        ('build/manifests/paragraphs.jsonl', (OUT / 'paragraphs.jsonl').read_bytes(), 'EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204'),
    ]
    for logical, raw, old_hash in generated:
        before[logical] = p.sha256_bytes(read(ROOT / logical, old_hash))
        payloads[ROOT / logical] = raw
    # Unchanged members of the signed post-M1 24-set must already match.
    predecessors = manifest['accepted_successor']['predecessor_files']
    assert len(predecessors) == 24
    for ref in predecessors:
        path = ROOT / ref['formal_path']
        assert p.sha256_bytes(payloads[path] if path in payloads else path.read_bytes()) == ref['sha256'], ref['formal_path']
    source_inputs = tuple(ROOT / ref['path'] for ref in manifest['accepted_successor']['source_inputs'])
    actual = {}
    def verify():
        # Read-only callback: all mutated targets are already inside the rollback set.
        *_, current, current_hash = p._current_corpus_for_assembly()
        assert current_hash == witness['after_critical_sha256']
        report = p.validate_chinese_alignment(current, source_inputs=source_inputs)
        assert report['valid'] and report['complete_for_translation'], report['errors'][:10]
        for ref in predecessors:
            read(ROOT / ref['formal_path'], ref['sha256'])
        read(ROOT / witness['baseline']['path'], witness['baseline']['sha256'])
        qa = p.validate_translation_units(current, pilot_entry_authorized=True, formal_entry_authorized=True)
        assert qa['valid'] and not qa['errors'] and not qa['warnings'], qa
        actual['M1'] = {k: v for k, v in report.items() if k != 'scopes'}
        actual['translation_units'] = qa
    try:
        print('Atomic source/M1 installation: 10 exact targets; explicit true source inputs', flush=True)
        p._atomic_replace_file_set(payloads, verify=verify)
    except Exception as exc:
        restored = all(p.sha256_bytes((ROOT / path).read_bytes()) == sha for path, sha in before.items())
        p.write_json(OUT / 'failed-attempt.json', {'error': str(exc), 'rollback_all_targets_verified': restored})
        raise
    result = {
        'task_id': '01a0b8cd-4168-7bb2-a7fd-afa33b150d85',
        'installed_at': datetime.now(timezone.utc).isoformat(),
        'source_changes_installed': 8,
        'source_critical_sha256': witness['after_critical_sha256'],
        'receipt_ids': [f'RCP-20261023-{n}' for n in range(7601, 7613)],
        'before': before,
        'after': {path.relative_to(ROOT).as_posix(): p.sha256_bytes(raw) for path, raw in payloads.items()},
        'standard_M1_explicit_source_inputs': actual['M1'],
        'translation_unit_QA': actual['translation_units'],
        'exact_post_M1_predecessor_files_verified': 24,
        'baseline_unchanged': True,
        'M2_M3_M4_new_source_acceptance': False,
        'new_translation_approval': False,
        'remaining': 'True M2 PROJECT C/A and standard cross-source transaction; two affected M3 bindings and scoped downstream closeout. Ordinary M1 locator requires the actual new M2 PROJECT snapshot.',
    }
    p.write_json(OUT / 'result.json', result)
    print(json.dumps({'source_changes_installed': 8, 'M1_valid': actual['M1']['valid'], 'M1_complete': actual['M1']['complete_for_translation'], 'translation_valid': actual['translation_units']['valid'], 'result': (OUT / 'result.json').relative_to(ROOT).as_posix()}, ensure_ascii=False), flush=True)

if __name__ == '__main__':
    main()
