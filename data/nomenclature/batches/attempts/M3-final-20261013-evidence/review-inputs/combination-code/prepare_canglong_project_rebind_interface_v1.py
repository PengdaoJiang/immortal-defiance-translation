"""Read-only comparisons and existing-contract handoff; no future signatures."""
import copy
import json
from pathlib import Path
from prepare_use_association import sha, js, tsv, save, savejl, rel, verify
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model

ROOT = Path(__file__).resolve().parents[3]
WORK = Path(__file__).resolve().parent
NARROW = WORK / 'canglong-2146-m2-narrow-v1'
OUT = WORK / 'canglong-2146-project-rebind-interface-v1'
BASE = WORK / 'all-scopes-v26'
TASK = '/root/m3_final_combination_astra'


def ref(path):
    return {'path': rel(path), 'sha256': sha(path)}


def main():
    assert not OUT.exists()
    locks = [verify(NARROW / 'output-locks.json', '80BC5B11A6269AD7306BF3EF310BD8CB1C8F05A2AEBF81AA84252A04425E7399'),
             verify(BASE / 'output-locks.json', '2EC2F2EBA3B008853164C7563CCEBDF810C5030F363366CF3845CA80203A68E6')]
    np, tables, owners, tb, sources = model(BASE / 'candidate-root')
    before_tables, before_owners, before_tb = copy.deepcopy(tables), copy.deepcopy(owners), copy.deepcopy(tb)
    delta = js(NARROW / 'evidence/chinese-delta.json')
    change = delta['changes'][0]
    assert owners['NOM-002146']['notes'] == change['old_value']
    owners['NOM-002146']['notes'] = change['new_value']
    term = next(r for r in tb['terms'] if r['term_id'] == 'TERM-1548')
    assert term['definition_or_scope'] == change['old_value']
    term['definition_or_scope'] = change['new_value']
    owner_consumers = [i for i, r in owners.items() if r['canonical_owner_id'] == 'TERM-1548']
    assert owner_consumers == ['NOM-002146']
    membership = tsv(BASE / 'candidate-root/materialization/m3-package-membership-after-reservations.tsv')
    package_by_item = {r['item_id']: r['package'] for r in membership}
    assert len(package_by_item) == 3355 and len(set(package_by_item.values())) == 18
    item_rows, package_rows = [], []
    for count, item_id in enumerate(sorted(package_by_item), 1):
        old = np.nomenclature_item_subject_sha256(item_id, 'M3', item_owners=before_owners, tables=before_tables,
              research_source_metadata=sources, termbase_tables=before_tb)
        new = np.nomenclature_item_subject_sha256(item_id, 'M3', item_owners=owners, tables=tables,
              research_source_metadata=sources, termbase_tables=tb)
        item_rows.append({'item_id': item_id, 'package': package_by_item[item_id], 'before': old, 'after': new,
                          'unchanged': old == new})
        if count % 1000 == 0:
            print(f'M3 pure subject impact checked: {count}', flush=True)
    assert [r['item_id'] for r in item_rows if not r['unchanged']] == ['NOM-002146']
    for package in sorted(set(package_by_item.values())):
        rows = [r for r in item_rows if r['package'] == package]
        before = np.canonical_payload_sha256([{'item_id': r['item_id'], 'item_subject_sha256': r['before']} for r in rows])
        after = np.canonical_payload_sha256([{'item_id': r['item_id'], 'item_subject_sha256': r['after']} for r in rows])
        package_rows.append({'package': package, 'items': len(rows), 'before_subject_sha256': before,
                             'illustrative_after_subject_sha256': after, 'unchanged_by_CN01_and_exact_TERM_mirror': before == after})
    assert sum(r['unchanged_by_CN01_and_exact_TERM_mirror'] for r in package_rows) == 17
    # These comparisons concern only the already adjudicated Chinese return, not other pending M3 changes.
    savejl(OUT / 'M3-item-subject-impact.jsonl', item_rows)
    save(OUT / 'M3-package-subject-impact.json', package_rows)
    registry = tsv(np.TASK_RECEIPTS_PATH)
    old_snapshot = js(np.M2_NOMENCLATURE_SNAPSHOT_PATH)
    chain_rows = [next(r for r in registry if r['receipt_id'] == old_snapshot[k])
                  for k in ('producer_receipt_id', 'review_receipt_id', 'adjudication_receipt_id')]
    chain_paths = [ROOT / r['output_path'] for r in chain_rows]
    for p, row in zip(chain_paths, chain_rows, strict=True):
        assert sha(p) == row['output_sha256']
    producer, counter, adjudicator = [js(p) for p in chain_paths]
    assert len({r['task_id'] for r in chain_rows}) == 3
    assert counter['producer_output_sha256'] == sha(chain_paths[0])
    assert adjudicator['review_output_sha256'] == sha(chain_paths[1])
    screen = js(NARROW / 'candidate-root/nomenclature/input-dispositions.json')
    old_screen = js(ROOT / js(np.NOMENCLATURE_MANIFEST_PATH)['screening_evidence']['path'])
    old_groups = {r['group_id']: r for r in old_screen['dispositions']}
    groups = {r['group_id']: r for r in screen['dispositions']}
    crows = {r['group_id']: r for r in counter['group_reviews']}
    arows = {r['group_id']: r for r in adjudicator['group_adjudications']}
    assert set(crows) == set(arows)
    required = {gid for gid, g in groups.items() if g['mode'] in {'reuse', 'new-research'} or g.get('identity_change')}
    assert required <= set(crows)
    comparisons = []
    for gid in sorted(crows):
        c, a, before, after = crows[gid], arows[gid], old_groups[gid], groups[gid]
        assert c['record_sha256'] == a['record_sha256'] == np.canonical_payload_sha256(before)
        assert c['disposition'] == 'pass' and a['disposition'] == 'accepted'
        checked_c = c.get('checked_input_ids', before['input_ids'])
        checked_a = a.get('checked_input_ids', before['input_ids'])
        assert checked_c == checked_a
        if gid in required:
            assert set(checked_c) == set(after['input_ids'])
        comparisons.append({'group_id': gid, 'required_positive_or_identity': gid in required,
                            'current_exact_record_sha256': np.canonical_payload_sha256(after),
                            'old_C_record': c, 'old_A_record': a, 'old_checked_input_ids': checked_c,
                            'record_unchanged': before == after,
                            'status': 'historical accepted judgment available for explicit inheritance; NOT a new C/A signature'
                            if before == after else 'existing local CN01-CN08 P/C/A replaces only this application; new PROJECT C/A binds its actual current projection'})
    assert [r['group_id'] for r in comparisons if not r['record_unchanged']] == ['M2-SCREEN-M391-0080']
    savejl(OUT / 'PROJECT-old-C-A-exact-inheritance-map.jsonl', comparisons)
    readable = []
    for p in chain_paths:
        md = p.with_suffix('.md')
        if md.is_file():
            readable.append(ref(md))
    required_inputs = {
        'mechanical_task_id': TASK,
        'actual_current_M2_chain': [{'receipt': r, 'artifact': ref(p)} for r, p in zip(chain_rows, chain_paths, strict=True)],
        'direct_readable_current_chain': readable,
        'actual_local_CN_chain_and_delta': [ref(NARROW / 'evidence' / n) for n in ('producer.md', 'counter-review.md', 'adjudication.md', 'chinese-delta.json')],
        'prepared_candidate_lock': ref(NARROW / 'output-locks.json'),
        'current_projection_only_pending_real_stale_prior_binding': True,
        'current_required_groups': len(required), 'old_actual_reviewed_groups': len(comparisons),
        'unchanged_old_actual_reviewed_groups': sum(r['record_unchanged'] for r in comparisons),
        'actual_checked_inputs_not_expanded': True,
        'role_requirements': {
            'P': 'Actual assigned PROJECT producer reads and confirms the exact final candidate, existing local accepted eight operations and unchanged completed scope; writes schema2 M2 PROJECT subject_sha256 and screening_sha256 after real predecessor binding.',
            'C': 'A different real task examines locked new P and exact delta/necessary dependency bindings; carries all required group records with old unchanged judgments attributed to actual old C/A, not claimed as new source/corpus rereading. Existing selected negative checks keep their exact checked_input_ids; no exhaustive new negative sweep.',
            'A': 'A third eligible real task examines locked P/C and explicitly disposes of narrow change plus inherited unchanged outcomes. Root was an earlier PROJECT producer and local2146 adjudicator; root must not substitute itself as the new PROJECT final judge.',
        },
        'no_fake_dossier_or_receipt_generated': True,
    }
    save(OUT / 'PROJECT-required-real-inputs.json', required_inputs)
    mechanism = {
        'mechanical_task_id': TASK, 'scope': 'Existing M3 standard contracts only; Chinese-return effect isolated from other already pending domain rework.',
        'current_subject_effect': {'items_changed': ['NOM-002146'], 'package_changed': [r['package'] for r in package_rows if not r['unchanged_by_CN01_and_exact_TERM_mirror']], 'other_packages_unchanged': 17},
        'not_an_installed_M3_patch': True,
        'one_final_binding_sequence': [
            'Wait for one final accepted M2 snapshot from the genuine v2 transaction. Do not pre-sign guessed snapshot bytes or use the current draft screening prior as final.',
            'Within the sole combination outlet, update candidate M2 tables/screening and FORM2146 exact current mirrors from the locked Chinese return; merge separately delivered original-P2296 and other already known scope changes before that domain final confirmation.',
            'Run the actual current public M2 guard under a root-approved stable window; use the existing lawful same-call reuse for validation. Recompute all18 canonical M3 manifests, every M2 item subject and actual M3 item/batch subjects. All manifests change because they include the final M2 snapshot hash and Chinese projection; this is not a literary change to17 packages.',
            'For unchanged-subject packages, retain complete old P records, raw/current uses, conditions, source limits, old C item_reviews and A item_adjudications. Produce only a new exact version-binding successor of the existing standard dossier, with old artifact/receipt/hash/identity attribution and unchanged comparisons. No new research or full-package literary rewriting.',
            'Original P (or another actually assigned eligible producer if unavailable) confirms the new exact input binding in its own real output. Actual independent C locks that new P output hash and confirms the narrow version/diff and inherited old conclusions; actual A locks that C output and explicitly inherits dispositions. Same actual roles may confirm if available, but the assembler cannot generate their signatures or claim new rereading.',
            'Current validate_m3_n2n4_batch_artifacts requires P.input_manifest_sha256 and P receipt input_sha256 to equal the NEW manifest; C.producer_output_sha256 and A.review_output_sha256 must lock their actual new predecessors. Thus merely editing old P input fields or attaching an unbound sidecar cannot pass the existing contract honestly.',
            'Allocate new receipt IDs only for actually needed binding-successor chains; old issued identities/bytes/edges remain historical. Unissued candidate reservations may remain their originally reserved chains, never reuse an already issued ID for changed output.',
            'Root alone archives actual confirmations, merges receipts under ordinary lifecycle rules, runs standard candidate tables/sources/termbase/complete P-C-A checks and final M3 assembly. Existing acceptance requirements stay intact; no extra acceptance layer is introduced.'
        ],
        'exact_contract_locations': {'manifest': 'scripts/novel_pipeline.py:6164', 'P_current_input': 'scripts/novel_pipeline.py:6272', 'P_root_and_item_subject': 'scripts/novel_pipeline.py:6310', 'C_exact_new_P': 'scripts/novel_pipeline.py:6520', 'A_exact_new_C': 'scripts/novel_pipeline.py:6574'},
        'warning': '17 unchanged is the isolated2146 Chinese effect. Shared-source metadata or other real pending deltas already identified in each domain still require their own accurate scope confirmation, merged once; this report does not erase them.',
    }
    save(OUT / 'minimal-existing-M3-rebinding.json', mechanism)
    save(OUT / 'input-locks.json', {'locks': locks, 'actual_old_PROJECT_artifacts': [ref(p) for p in chain_paths],
                                  'formal_code': ref(ROOT / 'scripts/novel_pipeline.py'), 'script': ref(Path(__file__))})
    save(OUT / 'qa.json', {'M2_candidate_unchanged': sha(NARROW / 'output-locks.json'), 'M3_candidate_tables_not_written': True,
                          'no_new_manifest_or_guard_or_future_snapshot': True, 'old_PROJECT_C_A_groups': len(comparisons),
                          'unchanged_old_PROJECT_C_A_groups': sum(r['record_unchanged'] for r in comparisons),
                          'required_group_count': len(required), 'unchanged_M3_packages': 17, 'only_M3_item_affected': 'NOM-002146'})
    files_lock(OUT)
    print(json.dumps({'output_lock_sha256': sha(OUT / 'output-locks.json'), 'PROJECT_compared_groups': len(comparisons),
                      'required_groups': len(required), 'M3_unchanged_packages': 17}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
