"""Each M3-owned NAME field changes M3 subject while preserving M2 view."""
import copy
from verify_boundary import load_candidate, load_tables, save


def main():
    p = load_candidate('english-fields-path-routing.json')
    receipts = p.validate_task_receipts()
    assert receipts['valid']
    tables = load_tables(p, p.NOMENCLATURE_DIR)
    owners = {r['item_id']:r for r in tables['items']}
    original = tables['name-analysis']
    index = next(i for i,r in enumerate(original) if r['name_analysis_id'] == 'NAME-000886')
    old_m2 = p.nomenclature_item_subject_sha256('NOM-001632', 'M2', item_owners=owners,tables=tables)
    old_m3 = p.nomenclature_item_subject_sha256('NOM-001632', 'M3', item_owners=owners,tables=tables)
    results = []
    for field, value in (('pinyin_form','Li Guang'),('recommended_strategy','pinyin'),('status','approved')):
        changed = copy.deepcopy(original)
        changed[index][field] = value
        view = p._m2_external_accepted_name_view(changed, snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=receipts)
        assert view == original
        current_tables = {**tables,'name-analysis':changed}
        assert p.nomenclature_item_subject_sha256('NOM-001632','M2',item_owners=owners,tables=current_tables) == old_m2
        assert p.nomenclature_item_subject_sha256('NOM-001632','M3',item_owners=owners,tables=current_tables) != old_m3
        results.append({'test':'English-only '+field+' preserves M2 view and changes actual M3 subject','result':'pass'})
    save('english-fields-tests-results.json',{'passed':len(results),'failed':0,'tests':results,'acceptance_claim':False})
    print('PASS three independent English-only field fixtures',flush=True)


if __name__ == '__main__':
    main()
