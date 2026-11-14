"""One-shot read-only technical check; not an acceptance or relocation registry."""
import hashlib
import json
import os
from collections import Counter
from pathlib import Path
import sys

ROOT = Path('.')
sys.path.insert(0, str(ROOT))
from scripts import editorial_delta as d, pipeline_governance as g, novel_pipeline as p

DEST = Path('[historical staging path omitted]')
BASE = 'data/nomenclature/batches/attempts/M5-local-naming-20261025/su219-221'
COMMIT = '242df26b1efe6139c420bf3d34b7f1e602ccaccb'
C = BASE + '/english/counter-review'
P = BASE + '/english/producer'
sha = lambda raw: hashlib.sha256(raw).hexdigest().upper()
read_json = lambda name: json.loads((ROOT / name).read_bytes())
cl = read_json(C + '/input-locks.json')
co = read_json(C + '/output-locks.json')
pl = read_json(P + '/input-locks.json')
po = read_json(P + '/output-locks.json')
original_locks = {name: (ROOT / name).read_bytes() for name in (
    C + '/input-locks.json', C + '/output-locks.json', C + '/reading-scope.md',
    P + '/input-locks.json', P + '/output-locks.json')}

# Explicit subject originals selected from the current execution entry, README,
# retained role directories and tests/test_m3_recent_scope_inheritance.py.
# These are finite per-invocation bindings, not installed compatibility data.
role_roots = (
 ('build/native-construction/m4-bilingual-counter-20261018/m5-su219-221-local-chinese-20261025/', BASE + '/chinese/producer/'),
 ('build/native-construction/m3-final-four-repairs-c-20261018/m5-su219-221-local-chinese-counter-20261025/', BASE + '/chinese/counter-review/'),
 ('build/native-construction/m4-final-adjudicator-20261018/m5-su219-221-local-chinese-20261025/', BASE + '/chinese/adjudication/'),
 ('build/native-construction/m3-final-four-repairs-c-20261018/m5-su219-221-local-english-20261025/', BASE + '/english/producer/'),
)
selected_domain = {
 'build/zh-critical.txt': 'data/source/history/zh-critical-B180D6461297.txt',
 'build/manifests/paragraphs.jsonl': 'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl',
 'AGENTS.md': 'data/nomenclature/batches/attempts/M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/AGENTS-4F7C7677616F.md',
 'data/governance/schema.md': 'data/editorial/history/m1-m2-source-installation/locked-inputs/schema-1AE3ADCC9CAA.md',
 'build/cli-construction/m3-current-adjudications-consolidation-20261011-dv/job-01/candidate-delivery-v7/candidate/packages/0079/rendering-decisions.jsonl': 'data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015/evidence/current-adjudication/rendering-decisions.jsonl',
}
git_names = {
 'data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.cultural-20261022.producer.json',
 'data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023.producer.json',
 'data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.json',
 'data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.cultural-20261022.producer.json',
 'data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.json',
}

all_refs = {}
for document in (cl, pl):
    for ref in g.handoff_file_refs(document, kind='inputs'):
        if ref['path'] in all_refs:
            assert all_refs[ref['path']] == ref
        all_refs[ref['path']] = ref
bindings, git_bindings, routes = [], [], {}
for name, ref in all_refs.items():
    if name in git_names:
        git_bindings.append({'path': name, 'storage_path': name, 'sha256': ref['sha256']})
        routes[name] = {'method': 'GitPinnedEditorialView', 'commit': COMMIT, 'storage_path': name}
        continue
    target = selected_domain.get(name, name)
    for old, retained in role_roots:
        if name.startswith(old):
            target = retained + name[len(old):]
            break
    if target != name:
        p._m2_domain_original_bytes(ref, [ROOT / target])
    bindings.append({'path': name, 'storage_path': target, 'sha256': ref['sha256']})
    routes[name] = {'method': 'domain-original' if target != name else 'same-path-original', 'storage_path': target}

physical = d.PinnedEditorialView(ROOT, bindings)
history = d.GitPinnedEditorialView(ROOT, git_bindings, commit_oid=COMMIT)
def reader(name):
    if name in git_names:
        return history.read_bytes(name)
    return physical.read_bytes(name)

results = {'task_id': '/root/verify_su219_221_handoff',
           'boundary': 'Mechanical handoff identity/linkage/scope checks only; not literary reading or acceptance. No repository writes, checkout, old-build restoration, hash search, compatibility installation or helpers.',
           'git_evidence_commit': COMMIT, 'checks': {}, 'errors': []}
checks = results['checks']
checks['english_C_outputs'] = g.verify_handoff_files(co, kind='outputs', workspace_root=ROOT, domain_directory=Path(C))
checks['english_C_inputs'] = g.verify_handoff_files(cl, kind='inputs', workspace_root=ROOT, byte_reader=reader)
checks['english_P_outputs'] = g.verify_handoff_files(po, kind='outputs', workspace_root=ROOT, domain_directory=Path(P))
checks['english_P_inputs'] = g.verify_handoff_files(pl, kind='inputs', workspace_root=ROOT, byte_reader=reader)
for role in ('producer', 'counter-review', 'adjudication'):
    folder = BASE + '/chinese/' + role
    checks['chinese_' + role + '_outputs'] = g.verify_handoff_files(read_json(folder + '/output-locks.json'), kind='outputs', workspace_root=ROOT, domain_directory=Path(folder))

# The exact four signed P output edges are contained in the C's input lock.
ci = {r['path']: r for r in g.handoff_file_refs(cl, kind='inputs')}
pi = {r['path']: r for r in g.handoff_file_refs(pl, kind='inputs')}
p_outputs = g.handoff_file_refs(po, kind='outputs')
assert all(ci[r['path']] == r for r in p_outputs)
po_name = next(n for n in ci if n.startswith(role_roots[-1][0]) and n.endswith('/output-locks.json'))
assert sha((ROOT / P / 'output-locks.json').read_bytes()) == ci[po_name]['sha256']
assert cl['task_id'] == co['task_id']
assert pl['task_id'] == po['task_id'] == cl['producer_task_id'] == co['producer_task_id']
assert g.is_canonical_codex_task_id(pl['task_id']) and g.is_canonical_codex_task_id(cl['task_id'])
assert pl['task_id'] != cl['task_id']
checks['P_to_C_edges'] = {'status': 'pass', 'producer_outputs_locked_by_C': 4,
                         'producer_output_lock_locked_by_C': 1, 'distinct_canonical_task_ids': [pl['task_id'], cl['task_id']]}

source_rows = [json.loads(line) for line in reader('build/manifests/paragraphs.jsonl').splitlines()]
source_index = {r['paragraph_id']: r for r in source_rows}
assert len(source_index) == len(source_rows)
expected_ids = [f'SU-000219-P{i:04d}' for i in (*range(1,9),*range(58,65),*range(79,89))]
expected_ids += [f'SU-000221-P{i:04d}' for i in range(79,90)]
assert [r['paragraph_id'] for r in cl['source_paragraphs']] == expected_ids
source_fields = ('paragraph_id', 'source_unit_id', 'source_line', 'critical_sha256')
for ref in cl['source_paragraphs']:
    row = source_index[ref['paragraph_id']]
    assert {k: row[k] for k in source_fields} == ref
    assert sha(row['zh_critical'].encode('utf-8')) == ref['critical_sha256']

proposals = [json.loads(line) for line in (ROOT / P / 'english-proposals.jsonl').read_bytes().splitlines()]
uses = [use for record in proposals for use in record['actual_uses']]
assert len(proposals) == 3 and len(uses) == 5
assert len({u['paragraph_id'] for u in uses}) == 5
assert [u['paragraph_id'] for u in uses] == co['scope'] == [r['paragraph_id'] for r in cl['scope']]
assert pl['source_paragraphs'] == cl['scope']
for use in uses:
    original = source_index[use['paragraph_id']]
    assert all(use[k] == original[k] for k in source_fields)
    assert use['zh_critical'] == original['zh_critical']
    assert isinstance(use['target_en'], str) and use['target_en'].strip()
    locked = next(r for r in cl['scope'] if r['paragraph_id'] == use['paragraph_id'])
    assert use['use_role'] == locked['use_role']
assert Counter(u['use_role'] for u in uses) == {'named-use': 4, 'mechanism-companion': 1}
checks['scope_source_and_carrier_identity'] = {
 'status': 'pass', 'proposal_records': 3, 'complete_nonempty_target_carriers': 5,
 'named_uses': 4, 'mechanism_companions': 1, 'C_declared_source_paragraphs': 36,
 'ranges': ['SU219 P1-8','SU219 P58-64','SU219 P79-88','SU221 P79-89'],
 'C_output_scope_equals_C_input_scope_equals_P_carrier_ids': True,
 'all_36_source_anchors_match_exact_manifest': True,
 'all_5_target_source_strings_match_exact_manifest': True,
 'note': 'Source-line is the preserved baseline anchor, not a direct line offset into patched critical text. No literary reasoning performed.'}

scope_text = (ROOT / C / 'reading-scope.md').read_text()
assert cl['task_id'] in scope_text
assert len(cl['external_sources']) == len(pl['external_sources']) == 5
assert all(r['url'] in scope_text for r in cl['external_sources'])
assert {r['url'] for r in cl['external_sources']} == {r['url'] for r in pl['external_sources']}
assert '32' in scope_text and '36' in scope_text
assert all(co['limited_checks'][k] == v for k,v in cl['limited_checks'].items())
assert co['limited_checks']['direct_input_files'] == len(ci) == 32
assert co['limited_checks']['producer_inputs'] == len(pi) == 36
assert co['limited_checks']['producer_outputs'] == len(p_outputs) == 4
assert co['limited_checks']['records'] == len(proposals)
assert co['limited_checks']['complete_target_carriers'] == len(uses)
assert co['limited_checks']['new_complete_source_paragraphs'] == len(expected_ids)
inherited = pl['inherited_reading_scope']
assert inherited['path'] in pi and inherited['source_identity_manifest'] in pi
assert inherited['sha256'] == pi[inherited['path']]['sha256']
assert inherited['manifest_sha256'] == pi[inherited['source_identity_manifest']]['sha256']
cn_source = json.loads(reader(inherited['source_identity_manifest']))
assert len(cn_source['source_paragraphs']) == inherited['paragraphs'] == 49
checks['reading_scope_declaration'] = {
 'status': 'pass-declaration-to-lock-consistency-only',
 'frozen_file_identity': sha((ROOT / C / 'reading-scope.md').read_bytes()),
 'declared_owner': cl['task_id'], 'external_source_records': 5,
 'P_inherited_CN_C_source_manifest': {'paragraphs': 49, 'exact_locked_scope_and_manifest_edges': True},
 'limits': 'C declares 36 source paragraphs and selected historical records, not all package prose or entire SU219/221. External pages were not re-visited here. This check does not establish the helper/new A has performed C literary reading.'}

# Give exact selectors for existing historical originals, without copying them.
selected_items = {'ORGANIZATIONS': ('NOM-000071','NOM-000083','NOM-000165','NOM-000166'),
                  'TECHNIQUES': ('NOM-002112',), 'PERSONS': ('NOM-002050',),
                  '0079': ('NOM-000095',), 'PLACES': ('NOM-000032',)}
historical_selectors = []
for name in sorted(git_names):
    family = next(f for f in selected_items if f'-{f}.' in name)
    document = json.loads(history.read_bytes(name))
    selections = []
    for item in selected_items[family]:
        matches = [(i,r) for i,r in enumerate(document['item_records']) if r['item_id'] == item]
        assert len(matches) == 1
        i,r = matches[0]
        assert all(k in r for k in ('n3_rendering_design','n4_system_review','effective_inherited_literary_chain'))
        selections.append({'item_id': item, 'whole_record_json_pointer': f'/item_records/{i}'})
    historical_selectors.append({'path': name, 'commit': COMMIT,
        'sha256': ci[name]['sha256'], 'bytes': ci[name]['bytes'], 'selections': selections})
checks['historical_declared_record_selectors'] = {'status': 'pass-availability-only', 'files': 5, 'item_records': 8}

physical.verify()
history.verify()
assert original_locks == {name:(ROOT/name).read_bytes() for name in original_locks}
checks['selected_files_stable_and_readers_reverified'] = {'status':'pass'}
results['input_read_evidence'] = {}
for label, refs in (('C', ci), ('P', pi)):
    rows = [{'logical_path': name, 'sha256': ref['sha256'], 'bytes': ref.get('bytes'),
             **routes[name], 'status': 'pass'} for name,ref in refs.items()]
    results['input_read_evidence'][label] = rows
    results['checks'][f'{label}_input_method_counts'] = dict(Counter(row['method'] for row in rows))
results['historical_original_selectors_for_next_A'] = historical_selectors
results['status'] = 'pass-technical-handoff-only-awaiting-distinct-English-A'
(DEST/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':results['status'], 'checks':results['checks'], 'report':str(DEST/'results.json')},ensure_ascii=False,indent=2))
