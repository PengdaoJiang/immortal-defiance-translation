"""Same-original-P bounded FORM/MEAS/SEP materialization; no guard or signature.

The Chinese eight-operation draft is inherited from the separately prepared
formal-M2-only candidate. This combined English candidate is NOT an M2 input.
"""
import copy
import json
import shutil
from collections import defaultdict
from pathlib import Path

from prepare_use_association import sha, sha_bytes, js, jl, tsv, save, savejl, rel, verify, pointer
from compose_scoped_candidate import load_table, write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model

ROOT = Path(__file__).resolve().parents[3]
W = Path(__file__).resolve().parent
TASK = '/root/m3_final_combination_astra'
AUTHOR = '/root/m3_p_places_materials'
P = ROOT / 'build/native-construction/m3-p-places-materials-20261013'
PRE = W / 'all-scopes-v26'
OUT = W / 'all-scopes-v27'
PREP = W / 'prepared-formations-measures-v29'
AR = W / 'evidence-archive-v33'
TARGET = 'data/nomenclature/batches/attempts/M3-final-20261013-evidence'
NARROW = W / 'canglong-2146-m2-narrow-v1'
BUNDLES = {
    'formations-two-repairs-20261015': '6E1D3A98C6FD403F253DD6339DDDCB06F101A21BDB9D532A2E9FBDC08C22FB6F',
    'measures-six-repairs-20261015': 'EC70F875B8B158C14A1BD793EC48D99BB97ABB845F2D6ACA2E13631779C29AB0',
    'sep-two-consumer-return-20261015': 'C1B3EA725934653833E25DC59CD11CA05D340CF9E7FCAB22A8BA5999AFB57786',
}
FP = P / 'formations-two-repairs-20261015'
MP = P / 'measures-six-repairs-20261015'
SP = P / 'sep-two-consumer-return-20261015'
OLD = {
    'formations': P / 'final-standard-formations-v17-20261013/producer.json',
    'measures': P / 'final-standard-measures-v18-20261013/producer.json',
}
OLDHASH = {'formations': 'BED54E49331BD493A2F63D85CA5301C39C11FA4B17D7DEE57E418282382E947C',
           'measures': 'DC70CAECE8A5DC4F023F88FB7BD0570E475C8DE5BA36F0B4A5C2D50647E4C15B'}


def ref(p):
    return {'path': rel(p), 'sha256': sha(p)}


def value(obj, ptr):
    parent, key = pointer(obj, ptr)
    return parent[key]


def replace(obj, ptr, before, after, add=False):
    parent, key = pointer(obj, ptr)
    if add:
        assert key not in parent, ptr
    else:
        assert parent[key] == before, (ptr, parent[key], before)
    parent[key] = copy.deepcopy(after)


def main():
    assert not OUT.exists() and not PREP.exists() and not AR.exists()
    locks = [verify(PRE / 'output-locks.json', '2EC2F2EBA3B008853164C7563CCEBDF810C5030F363366CF3845CA80203A68E6'),
             verify(NARROW / 'output-locks.json', '80BC5B11A6269AD7306BF3EF310BD8CB1C8F05A2AEBF81AA84252A04425E7399')]
    for name, digest in BUNDLES.items():
        locks.append(verify(P / name / 'output-locks.json', digest))
        locks.append(verify(P / name / 'input-locks.json', sha(P / name / 'input-locks.json')))
    for scope, path in OLD.items():
        assert sha(path) == OLDHASH[scope]
    fops = jl(FP / 'exact-current-delta.jsonl')
    sops = jl(SP / 'exact-current-delta.jsonl')
    mops = jl(MP / 'exact-map-field-delta.jsonl')
    overrides = jl(MP / 'current-map-overrides.jsonl')
    successors = {r['item_id']: r for r in jl(FP / 'current-handoff-successors.jsonl')}
    correction = js(MP / 'confirmation-correction.json')
    assert (len(fops), len(sops), len(mops), len(overrides)) == (45, 21, 21, 11)
    originals = {}
    for d in fops + sops:
        path = ROOT / d['candidate_path']
        assert sha(path) == d['candidate_sha256']
        if d['candidate_path'] not in originals:
            originals[d['candidate_path']] = jl(path) if path.suffix == '.jsonl' else js(path)
        base = originals[d['candidate_path']]
        if 'line_1_based' in d:
            base = base[d['line_1_based'] - 1]
        if d.get('operation') == 'add':
            obj, key = pointer(base, d['json_pointer'])
            assert key not in obj
        else:
            assert value(base, d['json_pointer']) == d['before']
    maps, map_raw = {}, {}
    for r in overrides:
        m = r['source_map']; path = ROOT / m['path']
        assert sha(path) == m['sha256']
        if m['path'] not in maps:
            maps[m['path']] = jl(path)
            map_raw[m['path']] = path.read_bytes().splitlines()
        assert maps[m['path']][m['line_1_based'] - 1] == m['original_record']
        assert value(maps[m['path']], m['row_pointer']) == m['original_record']
    overlaid_maps = copy.deepcopy(maps)
    for d in mops:
        assert sha(ROOT / d['source_map_path']) == d['source_map_sha256']
        replace(overlaid_maps[d['source_map_path']], d['json_pointer'], d['before'], d['after'])
    for r in overrides:
        m = r['source_map']
        assert value(overlaid_maps[m['path']], m['row_pointer']) == r['current_after_row']
    wanted = {r['anchor'] for r in overrides}
    paragraphs = {}
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            row = json.loads(line)
            if row['paragraph_id'] in wanted:
                paragraphs[row['paragraph_id']] = row
    assert set(paragraphs) == wanted
    for r in overrides:
        b = r['source_binding']; paragraph = paragraphs[r['anchor']]
        assert b['critical_sha256'] == paragraph['critical_sha256']
        assert b['zh_critical'] == paragraph['zh_critical']
        for span in b['governed_spans']:
            lo, hi = span['positions_zero_based']
            assert b['zh_critical'][lo:hi] == span['text']
    print('Three original-P locks and exact before/after, 11 source rows and governed spans verified.', flush=True)

    dest = OUT / 'candidate-root'
    shutil.copytree(PRE / 'candidate-root', dest)
    shutil.copytree(PRE / 'installation-root', OUT / 'installation-root')
    for p in PRE.iterdir():
        if p.is_file() and (p.suffix == '.tsv' or p.name == 'successor-id-allocation.jsonl'):
            shutil.copyfile(p, OUT / p.name)
    mat = dest / 'materialization'; mat0 = PRE / 'candidate-root/materialization'
    tables, headers = {}, {}
    table_ids = {'nomenclature/items.tsv': 'item_id', 'nomenclature/chinese-origins.tsv': 'claim_id',
                 'termbase/terms.tsv': 'term_id', 'nomenclature/english-precedents.tsv': 'precedent_id',
                 'nomenclature/rendering-candidates.tsv': 'rendering_id',
                 'nomenclature/english-main-selections.tsv': 'item_id',
                 'materialization/m3-package-membership-after-reservations.tsv': 'item_id'}
    for name in table_ids:
        headers[name], tables[name] = load_table(dest / name)
    by = {name: {r[table_ids[name]]: r for r in rows} for name, rows in tables.items()}
    field_ops = []

    def cell(name, key, field, before, after, authority):
        row = by[name][key]
        assert row[field] == before, (name, key, field, row[field], before)
        row[field] = after
        field_ops.append({'table': name, 'row_id': key, 'field': field, 'before': before,
                          'after': after, 'authority': authority})

    # Two physical Chinese fields, with all six remaining exact screening operations
    # and the genuine inherited local chain taken from the independent M2-only draft.
    cndelta = js(NARROW / 'evidence/chinese-delta.json')
    for d in cndelta['changes'][:2]:
        name, key = ('nomenclature/items.tsv', 'NOM-002146') if d['change_id'] == 'CN-01' else ('nomenclature/chinese-origins.tsv', 'ZHOR-009328')
        cell(name, key, d['field'], d['old_value'], d['new_value'], ref(NARROW / 'evidence/chinese-delta.json'))
    shutil.copyfile(NARROW / 'candidate-root/nomenclature/input-dispositions.json', dest / 'nomenclature/input-dispositions.json')
    manifest = js(dest / 'nomenclature/manifest.json')
    manifest['screening_evidence'] = ref(dest / 'nomenclature/input-dispositions.json')
    save(dest / 'nomenclature/manifest.json', manifest)
    cell('termbase/terms.tsv', 'TERM-1548', 'definition_or_scope', fops[1]['before'], fops[1]['after'], ref(FP / 'exact-current-delta.jsonl'))
    beforemain, aftermain = successors['NOM-002296']['english_main'], successors['NOM-002296']['english_main']
    beforemain = fops[2]['before']
    for name, key, field in [('termbase/terms.tsv', 'TERM-1596', 'en_preferred'),
                            ('nomenclature/rendering-candidates.tsv', 'REND-005994', 'english_form'),
                            ('nomenclature/english-main-selections.tsv', 'NOM-002296', 'english_main'),
                            ('nomenclature/english-main-selections.tsv', 'NOM-002296', 'raw_selected_expression'),
                            ('materialization/m3-package-membership-after-reservations.tsv', 'NOM-002296', 'selected_english_main')]:
        cell(name, key, field, beforemain, aftermain, ref(FP / 'exact-current-delta.jsonl'))
    sources = {r['source_id']: r for r in tsv(dest / 'research/sources.tsv')}
    for d in sops:
        if 'source_id' in d['standard_row_key']:
            assert sources[d['standard_row_key']['source_id']][d['field']] == d['after']
        else:
            cell('nomenclature/english-precedents.tsv', d['standard_row_key']['precedent_id'],
                 d['field'], d['before'], d['after'], ref(SP / 'exact-current-delta.jsonl'))
    assert len(field_ops) == 23
    for name, rows in tables.items():
        write_tsv(dest / name, headers[name], rows)

    handoffs = jl(mat / 'exact-scope-P-handoffs.jsonl'); hby = {r['item_id']: r for r in handoffs}
    curr = jl(mat / 'current-use-payloads.jsonl'); ix = jl(mat / 'source-association-index.jsonl')
    indexby = {r['source_key_sha256']: (n, r) for n, r in enumerate(ix)}
    raw = (mat / 'raw-use/actual-use-payloads.jsonl').read_bytes().splitlines()
    old_curr = copy.deepcopy(curr); current_log = []
    for d in fops:
        if d['candidate_path'].endswith('/exact-P-scope-handoffs.jsonl'):
            replace(hby[d['item_id']], d['json_pointer'], d.get('before'), d['after'], d.get('operation') == 'add')
        elif d['candidate_path'].endswith('/actual-use-current.jsonl'):
            key = d['source_key_sha256']; n, a = indexby[key]
            old_wrapper = originals[d['candidate_path']][d['line_1_based'] - 1]
            assert old_wrapper['association']['source_key_sha256'] == key
            assert sha_bytes(raw[n]) == a['raw_record_sha256']
            ptr = d['json_pointer'].removeprefix('/current_projection')
            replace(curr[n], ptr, d['before'], d['after'])
            current_log.append({**d, 'aggregate_line_1_based': n + 1,
                                'raw_record_sha256': a['raw_record_sha256']})
    assert len(current_log) == 28
    keys2296 = successors['NOM-002296']['source_keys']
    for key in keys2296:
        n, _ = indexby[key]
        curr[n]['current_effective_original_P_successor'] = copy.deepcopy(successors['NOM-002296'])
        curr[n]['current_effective_original_P_authority'] = ref(FP / 'current-handoff-successors.jsonl')
    changed_current = [ix[n]['source_key_sha256'] for n, (a, b) in enumerate(zip(old_curr, curr, strict=True)) if a != b]
    assert set(changed_current) == set(keys2296)
    for item in ('NOM-000075', 'NOM-001262'):
        hby[item]['current_N2_original_P_successor'] = {
            'producer_task_id': AUTHOR, 'original_P': ref(SP / 'producer.md'),
            'exact_operations': [d for d in sops if d['item_id'] == item],
            'current_english_precedents': [r for r in tables['nomenclature/english-precedents.tsv'] if r['item_id'] == item],
            'current_shared_source': sources['SRC-M3-SEP-METAPHYSICS'],
            'old_raw_and_old_signed_fields_remain_historical': True,
            'new_local_proposal_not_old_A_signature': True}

    additional = jl(mat / 'additional-current-use-projections.jsonl')
    old_additional = copy.deepcopy(additional)
    known = {r['source_key_sha256'] for r in additional} | set(indexby)
    wrappers = []; sourceindex = []; byitem = defaultdict(list)
    for k, r in enumerate(overrides, 1):
        m = r['source_map']; b = r['source_binding']
        source_tuple = ['exact-original-P-map-target-span-successor', m['path'], m['sha256'],
                        m['row_pointer'], m['target_pointer'], r['item_id'], r['anchor'], b['governed_spans']]
        key = sha_bytes(json.dumps(source_tuple, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))
        assert key not in known; known.add(key)
        a = {'source_key_sha256': key, 'source_tuple': source_tuple,
             'original_source': {'path': m['path'], 'sha256': m['sha256'], 'json_pointer': m['row_pointer'],
                                 'target_pointer': m['target_pointer'], 'line_1_based': m['line_1_based']},
             'original_raw_record_sha256': sha_bytes(map_raw[m['path']][m['line_1_based'] - 1]),
             'linked_item_ids': [r['item_id']], 'packages': ['measures'],
             'paragraph_id': r['anchor'], 'source_binding': copy.deepcopy(b),
             'current_projection': copy.deepcopy(r['current_after_row']),
             'current_conditions': copy.deepcopy(r['current_conditions']),
             'full_locked_handoff_record': copy.deepcopy(r),
             'current_effective_author': {'producer_task_id': AUTHOR, 'artifact': ref(MP / 'current-map-overrides.jsonl'),
                                          'line_1_based': k, 'original_P_note': ref(MP / 'producer.md')},
             'priority': r['priority'],
             'consumption_rule': 'Override the exact existing ALL-map row/target/governed span once; not a second occurrence. Other targets and other ALL-map rows remain in force.',
             'historical_provenance_inside_source_row_not_current_author': True,
             'new_independent_acceptance_claimed': False}
        wrappers.append(a); additional.append(a); byitem[r['item_id']].append(a)
        sourceindex.append({k: copy.deepcopy(a[k]) for k in ('source_key_sha256', 'source_tuple', 'original_source',
                           'original_raw_record_sha256', 'linked_item_ids', 'packages', 'paragraph_id',
                           'source_binding', 'priority', 'consumption_rule')})
    assert len(wrappers) == 11 and additional[:len(old_additional)] == old_additional
    assert len({(r['original_source']['path'], r['original_source']['json_pointer'],
                 r['original_source']['target_pointer']) for r in wrappers}) == 11
    conditional = jl(mat / 'conditional-forms-and-local-limits.jsonl')
    priority = js(mat / 'current-P-priority-requirements.json')
    for item, rows in byitem.items():
        bound = {'item_id': item, 'producer_task_id': AUTHOR,
                 'current_source_key_sha256s': [r['source_key_sha256'] for r in rows],
                 'source': ref(MP / 'current-map-overrides.jsonl'),
                 'current_map_overrides': copy.deepcopy(rows),
                 'rule': 'Exact source-map row/target/span successors have priority over inherited six ALL-map selectors; do not double-consume. No unrelated target or map row is removed.'}
        hby[item]['current_effective_original_P_map_successor'] = copy.deepcopy(bound)
        priority.setdefault(item, {})['current_exact_map_overrides'] = copy.deepcopy(bound)
        existing = [r for r in conditional if r['item_id'] == item]
        if existing:
            assert len(existing) == 1
            existing[0]['current_original_P_map_successor'] = copy.deepcopy(bound)
        else:
            conditional.append({'item_id': item, 'source_records': [],
                                'current_original_P_map_successor': copy.deepcopy(bound)})
    for item, successor in successors.items():
        priority.setdefault(item, {})['current_effective_original_P_successor'] = copy.deepcopy(successor)
    for r in correction['retained']:
        item = r['item_id']; term = by['termbase/terms.tsv'][r['owner_id']]
        assert term['en_preferred'] == r['english_main'] and term['en_forbidden'] == r['en_forbidden']
        assert by['nomenclature/rendering-candidates.tsv'][r['rendering_id']]['english_form'] == r['english_main']
        hby[item]['current_original_P_confirmation_correction'] = copy.deepcopy(correction)
        priority.setdefault(item, {})['current_original_P_confirmation_correction'] = copy.deepcopy(correction)
    savejl(mat / 'current-use-payloads.jsonl', curr)
    savejl(mat / 'exact-scope-P-handoffs.jsonl', handoffs)
    savejl(mat / 'additional-current-use-projections.jsonl', additional)
    savejl(mat / 'conditional-forms-and-local-limits.jsonl', conditional)
    save(mat / 'current-P-priority-requirements.json', priority)
    savejl(mat / 'formations-measures-exact-current-table-operations.jsonl', field_ops)
    savejl(mat / 'formation-2296-current-use-operations.jsonl', current_log)
    savejl(mat / 'measures-exact-map-current-source-index.jsonl', sourceindex)
    savejl(mat / 'measures-exact-map-current-overrides.jsonl', wrappers)
    for directory, prefix in ((FP, 'formations-original-P-'), (MP, 'measures-original-P-'), (SP, 'SEP-two-consumers-original-P-')):
        for p in sorted(directory.iterdir()):
            if p.is_file():
                shutil.copyfile(p, mat / (prefix + p.name))
    save(mat / 'canglong-current-Chinese-candidate-boundary.json', {
        'independent_formal_M2_only_candidate': ref(NARROW / 'output-locks.json'),
        'exact_current_group': js(NARROW / 'current-group.json'), 'eight_operations': cndelta['changes'],
        'final_M2_snapshot_and_manifest_pending_real_PROJECT_chain': True,
        'all_scopes_English_candidate_not_eligible_as_M2_transaction_input': True,
        'old_captured_M2_not_claimed_to_govern_changed_2146': True})

    np, nt, owners, tb, src = model(dest)
    _, pt, po, ptb, ps = model(PRE / 'candidate-root')
    changed_m2 = []; changed_m3 = []
    for n, item in enumerate(sorted(owners), 1):
        b2 = np.nomenclature_item_subject_sha256(item, 'M2', item_owners=po, tables=pt)
        a2 = np.nomenclature_item_subject_sha256(item, 'M2', item_owners=owners, tables=nt)
        if b2 != a2: changed_m2.append({'item_id': item, 'before': b2, 'after': a2})
        b3 = np.nomenclature_item_subject_sha256(item, 'M3', item_owners=po, tables=pt, research_source_metadata=ps, termbase_tables=ptb)
        a3 = np.nomenclature_item_subject_sha256(item, 'M3', item_owners=owners, tables=nt, research_source_metadata=src, termbase_tables=tb)
        if b3 != a3: changed_m3.append({'item_id': item, 'before': b3, 'after': a3})
        if n % 1000 == 0: print(f'Pure governed item projections checked: {n}', flush=True)
    assert [r['item_id'] for r in changed_m2] == ['NOM-002146']
    assert changed_m2[0]['after'] == '3A206EBF0E5E655949C78383A07D18FF537F84A614B5BDA462EDD8E039C70310'
    assert {r['item_id'] for r in changed_m3} == {'NOM-000075', 'NOM-001262', 'NOM-002146', 'NOM-002296'}
    # All pre-existing unrelated bytes, raw records, and source associations remain frozen.
    allowed = set(table_ids) | {'nomenclature/manifest.json', 'nomenclature/input-dispositions.json',
        'materialization/current-use-payloads.jsonl', 'materialization/exact-scope-P-handoffs.jsonl',
        'materialization/additional-current-use-projections.jsonl',
        'materialization/conditional-forms-and-local-limits.jsonl',
        'materialization/current-P-priority-requirements.json'}
    for p in (PRE / 'candidate-root').rglob('*'):
        if p.is_file() and p.relative_to(PRE / 'candidate-root').as_posix() not in allowed:
            assert sha(p) == sha(dest / p.relative_to(PRE / 'candidate-root'))

    # Append only actually named bounded dependencies. Reuse exact old archive copies.
    prior = W / 'evidence-archive-v32/installation-root' / TARGET / 'archive-index-v31.json'
    verify(W / 'evidence-archive-v32/output-locks.json', 'E5DD1310757DBFB0A736DFFE7F0E3C660C3D015B2836DFE310047691837B538A')
    idx = js(prior); knownfiles = {(r['original_path'], r['sha256']) for r in idx['files']}; added = []
    def archive(p, digest, role):
        assert sha(p) == digest
        if (rel(p), digest) in knownfiles: return
        dst = AR / 'installation-root' / TARGET / 'original-files-v32' / rel(p)
        dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, dst)
        r = {'original_path': rel(p), 'sha256': digest, 'bytes': p.stat().st_size,
             'candidate_local_path': rel(dst), 'formal_target_path': dst.relative_to(AR / 'installation-root').as_posix(),
             'role': role, 'installed': False}
        idx['files'].append(r); knownfiles.add((rel(p), digest)); added.append(r)
    for lock in locks[2:]:
        archive(ROOT / lock['path'], lock['sha256'], 'Exact bounded same-original-P return lock')
        for r in lock['files']:
            path = r['path']
            if path.startswith(rel(W) + '/') or path in ('AGENTS.md', 'data/governance/schema.md', 'build/manifests/paragraphs.jsonl'):
                continue
            archive(ROOT / path, r['sha256'], 'Exact expressly locked original-P local return, original complete source map, actual P/C/A or direct reading evidence')
    # Include direct signed P interpretation/confirmation attachments, not just the P wrapper.
    for old in OLD.values():
        doc = js(old)
        for r in doc.get('actual_producer_confirmation', {}).get('confirmation_and_interpretation_artifacts', []):
            archive(ROOT / r['path'], r['sha256'], 'Actual prior signed P direct interpretation/confirmation; history, not current signature')
    for r in idx['files']:
        assert sha(ROOT / r['candidate_local_path']) == r['sha256']
    idx['predecessor_index'] = ref(prior)
    idx['current_addition_scope'] = 'FORM2146/2296, MEAS six repairs/1166 and SEP75/1262 exact same-P returns plus their bounded explicitly locked direct literary dependencies. Not a recursive history or host-record claim.'
    archivepath = AR / 'installation-root' / TARGET / 'archive-index-v32.json'
    save(archivepath, idx); save(AR / 'qa.json', {'added_files': added, 'script': ref(Path(__file__))}); files_lock(AR)

    # Prepared item records are real current governed values and consuming bindings,
    # NOT a standard producer document and contain no future M2 manifest/signature.
    reports = []
    currentby = {a['source_key_sha256']: r for a, r in zip(ix, curr, strict=True)}
    for scope, oldpath in OLD.items():
        original = js(oldpath); records = copy.deepcopy(original['item_records'])
        folder = PREP / scope; folder.mkdir(parents=True)
        inherited_assets = []
        for a in original['attachments']:
            p = ROOT / a['candidate_local_path']; assert sha(p) == a['sha256']
            inherited_assets.append(copy.deepcopy(a))
        useasset = next(a for a in reversed(original['attachments']) if a['formal_target_path'].endswith('/actual-use-current.jsonl'))
        uses = jl(ROOT / useasset['candidate_local_path']); modified = []
        for n, u in enumerate(uses, 1):
            key = u['association']['source_key_sha256']
            if u['current_projection'] != currentby[key]:
                assert scope == 'formations' and key in keys2296
                u['current_projection'] = copy.deepcopy(currentby[key]); modified.append(key)
        assert set(modified) == (set(keys2296) if scope == 'formations' else set())
        savejl(folder / 'actual-use-current.jsonl', uses)
        savejl(folder / 'additional-current-use-projections.jsonl', [r for r in additional if scope in r.get('packages', [])])
        savejl(folder / 'exact-P-scope-handoffs.jsonl', [r for r in handoffs if r['package'] == scope])
        ca = next(a for a in reversed(original['attachments']) if a['formal_target_path'].endswith('/complete-package-condition-carriers.jsonl'))
        conditions = jl(ROOT / ca['candidate_local_path'])
        conditions.append({'package': scope, 'current_effective_original_P_successor':
                           list(successors.values()) if scope == 'formations' else overrides,
                           'source': ref(FP / 'current-handoff-successors.jsonl') if scope == 'formations' else ref(MP / 'current-map-overrides.jsonl'),
                           'priority': 'Exact named current row/target/span only; old complete conditions retained. New P proposal, not old acceptance.'})
        if scope == 'measures': conditions.append({'package': scope, 'current_original_P_confirmation_correction': correction})
        savejl(folder / 'complete-package-condition-carriers.jsonl', conditions)
        save(folder / 'current-original-P-priority.json', {i: priority[i] for i in priority if i in {r['item_id'] for r in records}})
        if scope == 'measures':
            savejl(folder / 'current-map-overrides.jsonl', wrappers)
            savejl(folder / 'current-map-source-index.jsonl', sourceindex)
            save(folder / 'confirmation-correction.json', correction)
        else:
            savejl(folder / 'current-handoff-successors.jsonl', list(successors.values()))
        for record in records:
            item = record['item_id']; x = record['exact_current_projection']
            x['item'] = copy.deepcopy(owners[item])
            if item == 'NOM-002296':
                x['selection'] = copy.deepcopy(by['nomenclature/english-main-selections.tsv'][item])
                record['n4_system_review']['canonical_rendering'] = aftermain
                record['effective_inherited_literary_chain']['selected_english_main'] = aftermain
                record['current_effective_original_P_successor'] = copy.deepcopy(successors[item])
            if item == 'NOM-002146': record['current_effective_original_P_successor'] = copy.deepcopy(successors[item])
            x['rendering_candidates'] = [copy.deepcopy(v) for v in nt['rendering-candidates'] if v['item_id'] == item]
            x['name_analysis'] = [copy.deepcopy(v) for v in nt['name-analysis'] if v['item_id'] == item]
            x['english_precedents'] = [copy.deepcopy(v) for v in nt['english-precedents'] if v['item_id'] == item]
            x['promotion'] = np.m3_item_promotion_projection(item, item_owners=owners, termbase_tables=tb)
            needed = {v['source_id'] for v in x['english_precedents'] if v['source_id']}
            sourceorder = [v['source_id'] for v in x['linked_sources'] if v['source_id'] in needed]
            sourceorder += sorted(needed - set(sourceorder))
            x['linked_sources'] = [copy.deepcopy(src[s]) for s in sourceorder]
            record['m2_item_subject_sha256'] = np.nomenclature_item_subject_sha256(item, 'M2', item_owners=owners, tables=nt)
            record['item_subject_sha256'] = np.nomenclature_item_subject_sha256(item, 'M3', item_owners=owners, tables=nt, research_source_metadata=src, termbase_tables=tb)
            au = record['actual_uses']
            for key, name in [('current_use_asset', 'actual-use-current.jsonl'),
                              ('additional_current_source_asset', 'additional-current-use-projections.jsonl'),
                              ('exact_scope_handoff_asset', 'exact-P-scope-handoffs.jsonl'),
                              ('complete_package_condition_asset', 'complete-package-condition-carriers.jsonl')]:
                au[key] = rel(folder / name)
            if item in byitem:
                rows = byitem[item]; newkeys = [r['source_key_sha256'] for r in rows]
                au['additional_source_key_sha256s'] += newkeys
                au['current_exact_map_override_source_keys'] = newkeys
                au['current_exact_map_override_asset'] = ref(folder / 'current-map-overrides.jsonl')
                au['current_exact_map_source_index'] = ref(folder / 'current-map-source-index.jsonl')
                au['current_exact_map_overrides'] = copy.deepcopy(rows)
                au['current_exact_map_priority'] = hby[item]['current_effective_original_P_map_successor']['rule']
                assert len(set(au['additional_source_key_sha256s'])) == len(au['additional_source_key_sha256s'])
            if item in ('NOM-000381', 'NOM-000434'):
                au['current_original_P_confirmation_correction'] = copy.deepcopy(correction)
            if item in successors:
                au['current_effective_original_P_successor'] = copy.deepcopy(successors[item])
                au['current_original_P_priority_asset'] = rel(folder / 'current-original-P-priority.json')
            if item in ('NOM-000075', 'NOM-001262'):
                record['current_N2_original_P_successor'] = copy.deepcopy(hby[item]['current_N2_original_P_successor'])
        savejl(folder / 'prepared-item-records.jsonl', records)
        save(folder / 'inherited-complete-attachment-bindings.json', {'actual_old_P': ref(oldpath), 'attachments': inherited_assets,
             'historical_signatures_not_attributed_to_new_bytes': True})
        save(folder / 'preparation-boundary.json', {'mechanical_task_id': TASK, 'intended_original_P': AUTHOR,
             'candidate_state': 'Governed fields and actual-use consumption prepared, not a standard producer document.',
             'final_M2_snapshot_binding_pending': True, 'public_guard_run': False,
             'new_standard_manifest_or_signature_created': False, 'actual_old_P': ref(oldpath),
             'literary_current_authorities': [ref(P / n / 'output-locks.json') for n in BUNDLES],
             'archive_index': ref(archivepath), 'old_valid_unchanged_substance_and_complete_conditions_inherited': True})
        reports.append({'scope': scope, 'item_count': len(records), 'prepared_item_records': ref(folder / 'prepared-item-records.jsonl'),
                        'current_aggregate_records': len(uses), 'changed_aggregate_source_keys': modified,
                        'new_exact_map_wrappers': len(wrappers) if scope == 'measures' else 0,
                        'M3_subject_math_only_not_signed': np.m3_n2n4_batch_subject_sha256(sorted(r['item_id'] for r in records), item_owners=owners, tables=nt, research_source_metadata=src, termbase_tables=tb)})

    # Check exact field delta application in the consuming prepared item records as well.
    prepared = {scope: {r['item_id']: r for r in jl(PREP / scope / 'prepared-item-records.jsonl')} for scope in OLD}
    for d in fops + sops:
        if d['candidate_path'].endswith('/producer.json'):
            rest = '/' + '/'.join(d['json_pointer'].split('/')[3:])
            scope = 'formations' if d['item_id'] in prepared['formations'] else 'measures'
            assert value(prepared[scope][d['item_id']], rest) == d['after'], rest
    # Two null/false closures must remain separate; no sentence translation permission.
    unresolved = next(r for r in wrappers if r['paragraph_id'] == 'SU-001810-P0037')
    assert unresolved['current_projection']['english_route'] is None
    assert unresolved['current_conditions']['clean_sentence_use'] is False
    fragment = next(r for r in wrappers if r['paragraph_id'] == 'SU-001166-P0029')
    assert fragment['current_projection']['english_route'] == 'in one brief incense-span'
    assert fragment['current_conditions']['whole_paragraph_translation_approved'] is False
    for p in mat0.glob('measures-1931-*'):
        assert sha(p) == sha(mat / p.name)
    qa = {'mechanical_task_id': TASK, 'source_original_P_locks': BUNDLES,
          'FORM_exact_operations': 45, 'FORM_current_use_fields': 28, 'FORM_changed_current_records': 7,
          'MEAS_exact_map_fields': 21, 'MEAS_full_current_row_target_span_overrides': 11,
          'MEAS_added_actual_uses_bindings': {i: len(v) for i, v in byitem.items()},
          'SEP_requested_projection_fields': 21, 'SEP_already_materialized_source_mirrors': 6,
          'SEP_new_ENPR_fields': 15, 'current_table_operations_including_two_Chinese_cells': len(field_ops),
          'changed_M2_items': changed_m2, 'changed_M3_items': changed_m3,
          'raw43723_and_original_source_index_byte_unchanged': True,
          'other43716_current_records_unchanged': True, 'existing_additional_wrappers_unchanged': True,
          'eleven_new_wrappers_are_priority_overrides_not_new_occurrences': True,
          'five_complete_source_maps_in_new_overrides_original_bytes_unchanged': True,
          'existing_six_ALL_maps_and_all_other_target_coverage_retained': True,
          '1810_nullfalse_distinct_from_inherited1969_nullfalse': True,
          '1166_only_incense_phrase_consumable': True,
          'formal_M2_only_narrow_candidate_remains_separate': ref(NARROW / 'output-locks.json'),
          'final_M2_standard_binding_pending': True, 'public_guard_run': False,
          'no_new_P_C_A_signature_receipt_or_acceptance': True,
          'prepared_packages': reports, 'archive_index': ref(archivepath), 'archive_output_lock': ref(AR / 'output-locks.json')}
    save(OUT / 'qa.json', qa)
    save(OUT / 'input-locks.json', {'locks': locks, 'script': ref(Path(__file__)),
                                  'actual_old_Ps': [ref(p) for p in OLD.values()]})
    files_lock(OUT)
    save(PREP / 'qa.json', {**qa, 'all_scope_candidate_lock': ref(OUT / 'output-locks.json')})
    save(PREP / 'input-locks.json', {'candidate': ref(OUT / 'output-locks.json'), 'original_P_locks': BUNDLES,
                                   'script': ref(Path(__file__)), 'no_public_guard_or_manifest': True})
    files_lock(PREP)
    print(json.dumps({'candidate': ref(OUT / 'output-locks.json'), 'prepared': ref(PREP / 'output-locks.json'),
                      'archive': ref(AR / 'output-locks.json'), 'changed_M2': changed_m2,
                      'changed_M3': changed_m3, 'packages': reports}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
