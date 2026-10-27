"""Diagnostic only: compare the standard pipeline's staged source projection.

This does not substitute for run_build, create a formal critical text, or accept
any literary artifact. The known legacy termbase build failure stays visible.
"""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROJECT = Path('.')
assert HERE == PROJECT / 'build/staging/m1-source-merge-20261003-a'
sys.path.insert(0, str(HERE / 'scripts'))
import novel_pipeline as p
assert p.ROOT == HERE

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]

state = p.load_json(HERE / 'candidate-inputs.json')
for path, lock in state['production_prestate'].items():
    assert sha(PROJECT / path) == lock, path
for path, lock in state['candidate_input_hashes'].items():
    assert sha(HERE / path) == lock, path
proposal_path = PROJECT / 'build/cli-construction/resume-sol-20261003-a/job-04/merge-proposal.json'
assert sha(proposal_path) == state['source_proposal_sha256']
ops = p.load_json(proposal_path)['exact_line_operations']
config = p.load_config()
p.validate_baseline_manifest(config)
_, _, lines, stats = p.read_and_validate_baseline(config)
records, patch_log = p.apply_patches(lines, config)
corpus = p.segment_corpus(records, lines, config)
critical = '\r\n'.join(r.text for r in records) + '\r\n'
old_critical = (PROJECT / 'build/zh-critical.txt').read_bytes().decode('utf-8')
assert hashlib.sha256(old_critical.encode()).hexdigest().upper() == 'AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46'
old_physical, new_physical = old_critical.splitlines(), critical.splitlines()
assert len(old_physical) == len(new_physical)
physical_diffs = [(i + 1, a, b) for i, (a, b) in enumerate(zip(old_physical, new_physical)) if a != b]
assert len(physical_diffs) == 25
old_paras = jsonl(PROJECT / 'build/manifests/paragraphs.jsonl')
new_paras = [asdict(x) for x in corpus.paragraphs]
assert len(old_paras) == len(new_paras)
expected = {x['paragraph_id']: x for x in ops}
diffs = []
for old, new in zip(old_paras, new_paras):
    for key in ('paragraph_id', 'source_unit_id', 'ordinal', 'source_line', 'zh_diplomatic', 'diplomatic_sha256'):
        assert old[key] == new[key], (old['paragraph_id'], key)
    if old['zh_critical'] != new['zh_critical']:
        op = expected[old['paragraph_id']]
        assert old['critical_sha256'] == op['before_sha256']
        assert new['critical_sha256'] == op['after_sha256']
        assert old['zh_critical'] == op['patch_template']['expected']
        assert new['zh_critical'] == op['patch_template']['replacement'][0]
        assert set(old['patch_ids']).issubset(new['patch_ids'])
        diffs.append({'paragraph_id': old['paragraph_id'], 'source_line': old['source_line'],
                      'before': old['zh_critical'], 'after': new['zh_critical'],
                      'before_sha256': old['critical_sha256'], 'after_sha256': new['critical_sha256'],
                      'authority_group': op['authority_group']})
    else:
        assert old == new, old['paragraph_id']
assert {x['paragraph_id'] for x in diffs} == set(expected)
old_units = jsonl(PROJECT / 'build/manifests/source-units.jsonl')
assert len(old_units) == len(corpus.units) == 2079
changed_units = []
for old, unit in zip(old_units, corpus.units):
    new = asdict(unit)
    if old != new:
        changed_keys = {k for k in old if old[k] != new[k]}
        assert changed_keys.issubset({'critical_sha256', 'character_count', 'patch_ids'}), (unit.source_unit_id, changed_keys)
        changed_units.append(unit.source_unit_id)
assert set(changed_units) == {x['scope_id'] for x in ops}
assert jsonl(PROJECT / 'build/manifests/paratext.jsonl') == [asdict(x) for x in corpus.paratext_paragraphs]
assert jsonl(PROJECT / 'build/manifests/volumes.jsonl') == [asdict(x) for x in corpus.volumes]
audit = p.build_audit(stats, critical.encode(), critical, corpus, patch_log)
for path, lock in state['production_prestate'].items():
    assert sha(PROJECT / path) == lock, path
report = {'status': 'diagnostic source projection only; standard build remains blocked by historical termbase',
          'literary_acceptance': False, 'production_unchanged': True,
          'baseline_sha256': stats['sha256'], 'critical_sha256': audit['critical']['sha256'],
          'changed_paragraphs': len(diffs), 'changed_source_units': changed_units,
          'unchanged_paragraphs': len(new_paras) - len(diffs),
          'all_paragraph_ids_and_baseline_anchors_unchanged': True,
          'all_titles_volumes_paratext_unchanged': True,
          'exact_proposal_match': True, 'source_audit': audit, 'diffs': diffs}
p.write_json(HERE / 'source-projection-check.json', report)
print(json.dumps({k: report[k] for k in ('status', 'production_unchanged', 'critical_sha256', 'changed_paragraphs', 'changed_source_units', 'unchanged_paragraphs')}, ensure_ascii=False))
