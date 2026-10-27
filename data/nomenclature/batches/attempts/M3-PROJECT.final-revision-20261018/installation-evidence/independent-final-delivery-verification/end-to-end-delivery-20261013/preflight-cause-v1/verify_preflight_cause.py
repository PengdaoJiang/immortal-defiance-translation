"""Read-only formal/candidate causal diagnosis; does not change M2 contracts.

The controlled view here is a diagnostic in memory, not a validator bypass,
acceptance proof, saved candidate table, or proposal to rewrite accepted hashes.
"""
import copy
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
WORK = ROOT / 'build/native-construction/m3-final-combination-astra-20261013'
CAND = WORK / 'all-scopes-v4/candidate-root'
PRE = WORK / 'all-scopes-v4-pipeline-preflight'
TASK = '/root/m3_final_delivery_verification_sol'
INPUTS = {}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def locked(path, expected=None):
    value = {'path':path.relative_to(ROOT).as_posix(), 'sha256':digest(path), 'bytes':path.stat().st_size}
    assert expected is None or value['sha256'] == expected, value
    INPUTS[value['path']] = value
    return value


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def tsv(path):
    locked(path)
    with path.open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file, delimiter='\t'))


def save(name, value):
    data = (json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
    path = OUT/name
    if path.exists() and (OUT/'output-locks.json').exists():
        assert path.read_bytes() == data, name
    else:
        path.write_bytes(data)


def main():
    locked(PRE/'output-locks.json','5A4AD624C343790D34390F604434A8D7B24406539644B9B966B55BB129F90227')
    for entry in read(PRE/'output-locks.json')['files']:
        path = ROOT/entry['path']
        if not path.exists():
            path = PRE/entry['path']
        locked(path,entry['sha256'])
    locked(WORK/'all-scopes-v4/output-locks.json','A9B782508496AB0419136C4CE56C0CD56E8387369DBFD7146B8D59FABA64838C')
    locked(ROOT/'scripts/novel_pipeline.py','C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750')
    sys.path.insert(0,str(ROOT/'scripts'))
    import novel_pipeline as pipeline
    report = read(PRE/'nomenclature-full-report.json')
    screening = report['external_screening']
    errors = report['errors']
    categories = Counter(error.split(': ',1)[-1] for error in errors)
    formal = {name:tsv(ROOT/'data/nomenclature'/f'{name}.tsv') for name in ('items','forms','chinese-origins','name-analysis','dossiers')}
    proposed = {name:tsv(CAND/'nomenclature'/f'{name}.tsv') for name in formal}
    formal_sources = {row['source_id']:row for row in tsv(ROOT/'data/research/sources.tsv')}
    candidate_sources = {row['source_id']:row for row in tsv(CAND/'research/sources.tsv')}
    assert formal_sources.keys() <= candidate_sources.keys()
    assert all(candidate_sources[key] == row for key,row in formal_sources.items())
    added_sources = sorted(candidate_sources.keys()-formal_sources.keys())
    assert proposed['chinese-origins'] == formal['chinese-origins']
    formal_names = {row['name_analysis_id']:row for row in formal['name-analysis']}
    candidate_names = {row['name_analysis_id']:row for row in proposed['name-analysis']}
    assert candidate_names.keys() == formal_names.keys()
    name_changes = []
    changed_fields = Counter()
    for key,left in formal_names.items():
        right = candidate_names[key]
        diffs = {field:{'formal':left[field], 'candidate':right[field]} for field in left if left[field] != right[field]}
        if diffs:
            assert set(diffs) <= {'pinyin_form','recommended_strategy','status'}, (key,diffs)
            name_changes.append({'name_analysis_id':key,'item_id':left['item_id'],'changes':diffs})
            changed_fields.update(diffs.keys())
    controlled = copy.deepcopy(proposed)
    for row in controlled['name-analysis']:
        for field in ('pinyin_form','recommended_strategy','status'):
            row[field] = formal_names[row['name_analysis_id']][field]
    group_error_ids = {error.split('/',1)[0].split(': ',1)[0] for error in screening['errors']}
    projections = []
    drift_items = set()
    for group in screening['groups']:
        chain = group.get('inherited_chain')
        if not chain:
            continue
        for member in chain['members']:
            formal_projection = pipeline._m2_external_inherited_member_projection(group,member,tables=formal,source_metadata=formal_sources)
            candidate_projection = pipeline._m2_external_inherited_member_projection(group,member,tables=proposed,source_metadata=candidate_sources)
            controlled_projection = pipeline._m2_external_inherited_member_projection(group,member,tables=controlled,source_metadata=candidate_sources)
            fh = pipeline.canonical_payload_sha256(formal_projection)
            ch = pipeline.canonical_payload_sha256(candidate_projection)
            dh = pipeline.canonical_payload_sha256(controlled_projection)
            if fh != ch:
                assert fh == dh == member['projection_sha256'], (group['group_id'],member['item_id'],fh,ch,dh,member['projection_sha256'])
                non_name_fields = set(formal_projection)-{'name_analysis'}
                assert all(formal_projection[field] == candidate_projection[field] for field in non_name_fields)
                drift_items.add(member['item_id'])
                projections.append({'group_id':group['group_id'],'item_id':member['item_id'],'accepted_projection_sha256':member['projection_sha256'],
                                    'formal_projection_sha256':fh,'candidate_projection_sha256':ch,'diagnostic_controlled_projection_sha256':dh,
                                    'only_name_analysis_subprojection_differs':True,'name_analysis_ids':member['name_analysis_ids'],
                                    'formal_NAME_rows':formal_projection['name_analysis'],'candidate_NAME_rows':candidate_projection['name_analysis']})
    assert len(projections) == categories['inherited claim/source/limit projection has drifted'] == 106
    membership_records = []
    for group in screening['groups']:
        for member in group.get('inherited_chain', {}).get('members', []):
            item = member['item_id']
            formal_ids = sorted(row['name_analysis_id'] for row in formal['name-analysis'] if row['item_id'] == item and row['status'] in {'reviewed','approved'})
            candidate_ids = sorted(row['name_analysis_id'] for row in proposed['name-analysis'] if row['item_id'] == item and row['status'] in {'reviewed','approved'})
            if formal_ids != candidate_ids:
                assert formal_ids == member['name_analysis_ids'] == []
                changed = [key for key in candidate_ids if key not in formal_ids]
                assert all(formal_names[key]['status'] == 'proposed' and candidate_names[key]['status'] == 'approved' for key in changed)
                membership_records.append({'group_id':group['group_id'],'item_id':item,'locked_NAME_ids':member['name_analysis_ids'],
                                           'formal_reviewed_or_approved_NAME_ids':formal_ids,'candidate_reviewed_or_approved_NAME_ids':candidate_ids,
                                           'newly_included_NAME_rows':[{'formal':formal_names[key],'candidate':candidate_names[key]} for key in changed]})
    assert len(membership_records) == categories['inherited name-analysis membership differs'] == 103
    failed_group_ids = {row['group_id'] for row in projections+membership_records}
    assert len(failed_group_ids) == 209
    failed_group_items = {item for group in screening['groups'] if group['group_id'] in failed_group_ids for item in group['item_ids']}
    missing_inheritance = failed_group_items - set(screening['inherited_item_ids'])
    candidate_required = set(screening['required_item_ids']) - set(screening['inherited_item_ids'])
    restored_required = candidate_required - missing_inheritance
    all_batches = pipeline.m2_n1_research_batches({row['item_id']:row for row in proposed['items']},proposed['dossiers'])
    expanded_batches = {row['batch_id'] for row in all_batches if set(row['item_ids']) & candidate_required and not set(row['item_ids']) & restored_required}
    receipt_rows = {row['receipt_id']:row for row in tsv(ROOT/'data/governance/task-receipts.tsv')}
    def relevant_batches(valid_group_ids, required):
        referenced_paths = set()
        for group in screening['groups']:
            direct = {ref['path'] for ref in group['evidence']}
            if group['group_id'] in valid_group_ids:
                chain = group['inherited_chain']
                direct -= {entry['artifact']['path'] for entry in chain.get('attachments', [])}
                direct |= {chain[role]['artifact']['path'] for role in ('producer','counter_review','adjudication')}
            referenced_paths.update(direct)
        referenced = {row['research_batch_id'] for row in proposed['dossiers'] if row['stage']=='M2' and (
            row['dossier_path'] in referenced_paths or any(receipt_rows.get(row[field],{}).get('output_path') in referenced_paths
                for field in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id')))}
        return {row['batch_id'] for row in all_batches if set(row['item_ids']) & required or row['batch_id'] in referenced}, referenced
    candidate_relevant, candidate_referenced = relevant_batches(set(screening['inherited_group_ids']),candidate_required)
    diagnostic_relevant, diagnostic_referenced = relevant_batches(set(screening['inherited_group_ids'])|failed_group_ids,restored_required)
    all_expanded_batches = candidate_relevant-diagnostic_relevant
    unknown_errors = [error for error in errors if error.endswith(': one or more task receipt IDs are unknown')]
    unknown_batches = {error.split(': ',1)[0] for error in unknown_errors}
    dossier_formal = {row['dossier_id']:row for row in formal['dossiers']}
    dossier_candidate = {row['dossier_id']:row for row in proposed['dossiers']}
    same_dossier_sample = dossier_candidate['DOS-000021'] == dossier_formal['DOS-000021']
    assert same_dossier_sample
    origins = {row['claim_id']:row for row in proposed['chinese-origins']}
    qualification_errors = [error for error in errors if error.endswith(': required external evidence is not a qualified Chinese cultural source')]
    qualification_records = []
    for error in qualification_errors:
        claim = origins[error.split(': ',1)[0]]
        qualification_records.append({'error':error,'claim_id':claim['claim_id'],'item_id':claim['item_id'],'source_id':claim['source_id'],
                                      'claim_lineage':claim['lineage'],'claim_row_same_as_formal':claim == next(row for row in formal['chinese-origins'] if row['claim_id']==claim['claim_id']),
                                      'source_row_same_as_formal':candidate_sources[claim['source_id']] == formal_sources[claim['source_id']],
                                      'item_in_failed_inherited_group':claim['item_id'] in failed_group_items,
                                      'item_loses_inherited_membership':claim['item_id'] in missing_inheritance,
                                      'source_row':candidate_sources[claim['source_id']]})
    formal_items = {row['item_id']:row for row in formal['items']}
    candidate_items = {row['item_id']:row for row in proposed['items']}
    active = [key for key,row in candidate_items.items() if row.get('research_status') != 'deprecated']
    assert len(active) == 3355
    for key in active:
        assert pipeline.nomenclature_item_subject_sha256(key,'M2',item_owners=formal_items,tables=formal) == pipeline.nomenclature_item_subject_sha256(key,'M2',item_owners=candidate_items,tables=proposed),key
    summary = {'canonical_task_id':TASK,'scope':'read-only cause diagnosis of the frozen all-scopes-v4 preflight; not a fix, acceptance, or complete end-to-end delivery result',
               'original_error_count':len(errors),'original_error_categories':dict(categories),'original_screening_error_count':len(screening['errors']),
               'NAME_rows_with_changes':len(name_changes),'NAME_changed_field_counts':dict(changed_fields),
               'inherited_projection_drifts_exactly_reproduced':len(projections),'formal_and_controlled_projection_match_original_accepted_hash':len(projections),
               'membership_errors_exactly_reproduced_by_proposed_to_approved_status':len(membership_records),
               'projection_differences_outside_NAME':0,'all_3355_M2_item_subjects_equal':True,'chinese_origin_rows_identical':True,'all_formal_source_rows_unchanged':len(formal_sources),'additional_M3_source_IDs':added_sources,
               'failed_group_count':len(failed_group_ids),'failed_group_item_count':len(failed_group_items),'missing_inherited_item_count':len(missing_inheritance),
               'candidate_N1_required_item_count':len(candidate_required),'diagnostic_restored_N1_required_count':len(restored_required),
               'unknown_old_receipt_errors':len(unknown_errors),'unknown_batch_count':len(unknown_batches),'expanded_old_batch_count':len(expanded_batches),
               'candidate_relevant_M2_batch_count':len(candidate_relevant),'diagnostic_relevant_M2_batch_count':len(diagnostic_relevant),
               'referenced_batch_expansion_count':len(candidate_referenced-diagnostic_referenced),
               'all_expanded_old_batch_count':len(all_expanded_batches),
               'unknown_batches_inside_diagnostic_expansion':sorted(unknown_batches & all_expanded_batches),'unknown_batches_outside_diagnostic_expansion':sorted(unknown_batches-all_expanded_batches),
               'DOS_000021_all_fields_identical':same_dossier_sample,'Chinese_source_qualification_errors':len(qualification_errors),
               'qualification_error_items_lose_inherited_membership':sum(row['item_loses_inherited_membership'] for row in qualification_records),
               'limits':['No errors were removed, receipts fabricated, Chinese claims cleared, tables modified, or old accepted projection hashes rewritten.',
                         'The controlled NAME view is only an in-memory isolation experiment; it is not a production validator or guard-reuse proof.',
                         'Membership/status filters and referenced historical batches may have additional dependencies; exact outside-expansion cases are retained for the report, not forced into this explanation.',
                         'Real Chinese NAME notes, claim/source/limit drift remains fully compared; the experiment retains those fields unchanged.']}
    save('mechanical-cause-checks.json',summary)
    save('projection-drift-examples-and-reproduction.json',{'scope':'all 106 actual drift records; complete changed NAME fields with original accepted hashes','records':projections})
    save('membership-and-batch-expansion-reproduction.json',{'scope':'all 103 membership failures and actual required/reference batch selection logic, without executing a modified validator',
        'records':membership_records,'candidate_relevant_batches':sorted(candidate_relevant),'diagnostic_relevant_batches':sorted(diagnostic_relevant),
        'candidate_referenced_batches':sorted(candidate_referenced),'diagnostic_referenced_batches':sorted(diagnostic_referenced)})
    save('Chinese-source-qualification-errors.json',qualification_records)
    save('input-locks.json',{'canonical_task_id':TASK,'files':[INPUTS[key] for key in sorted(INPUTS)]})
    if (OUT/'REPORT.md').exists():
        names = ['REPORT.md','verify_preflight_cause.py','mechanical-cause-checks.json','projection-drift-examples-and-reproduction.json','membership-and-batch-expansion-reproduction.json','Chinese-source-qualification-errors.json','input-locks.json']
        save('output-locks.json',{'canonical_task_id':TASK,'status':'read-only technical diagnosis, not acceptance','files':[{'path':(OUT/name).relative_to(ROOT).as_posix(),'sha256':digest(OUT/name),'bytes':(OUT/name).stat().st_size} for name in sorted(names)]})
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
