"""Bounded trace of these 53 already-selected records, not new naming."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
inputs = {row['path']: row for row in json.loads((OUT / 'diagnostic-input-locks.json').read_text(encoding='utf-8'))['files']}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def include(path):
    relative = path.relative_to(ROOT).as_posix()
    inputs[relative] = {'path': relative, 'sha256': sha(path), 'bytes': path.stat().st_size}
    return path


def load(path):
    return json.loads(include(path).read_text(encoding='utf-8'))


def locked_ref(ref):
    path = ROOT / ref['path']
    assert sha(path) == ref['sha256'], ref
    return load(path)


def main():
    data = [json.loads(line) for line in (OUT / 'residual-53.jsonl').read_text(encoding='utf-8').splitlines()]
    groups, fragments, matrix, prior_dispositions = {}, [], [], []
    for row in data:
        iid, effective = row['item_id'], row['effective_records']
        producer = effective['P']
        owner, selected = row['owner'], row['selected']
        promotion = producer['exact_current_projection']['promotion']
        assert owner in promotion['owner_rows']
        assert row['matching_aliases'] == promotion['matching_alias_rows']
        assert row['matching_term_variants'] == promotion['matching_variant_rows']
        assert promotion['owner_id'] == row['item']['canonical_owner_id']
        assert producer['n4_system_review'] == {'canonical_owner_id': row['item']['canonical_owner_id'], 'canonical_rendering': selected['english_form']}
        assert producer['n4_system_review'] == effective['prior_P_record']['n4_system_review']
        assert effective['C']['recommendation'] == effective['A']['disposition'] == 'accepted'
        assert effective['A']['selected_rendering_id'] == selected['rendering_id']
        assert producer['item_subject_sha256'] == effective['C']['item_subject_sha256'] == effective['A']['item_subject_sha256']
        package = effective['package']
        if package['batch_id'] not in groups:
            current_p = locked_ref({'path': package['producer']['output_path'], 'sha256': package['producer']['output_sha256']})
            current_c = locked_ref({'path': package['counter_reviewer']['output_path'], 'sha256': package['counter_reviewer']['output_sha256']})
            current_a = locked_ref({'path': package['adjudicator']['output_path'], 'sha256': package['adjudicator']['output_sha256']})
            prior_p = locked_ref(effective['prior_P'])
            confirmations = list(effective['P_confirmations'].values())
            assert len(confirmations) == 1
            confirmation = confirmations[0]
            include(ROOT / confirmation['confirmation_path'])
            include(ROOT / confirmation['input_lock_path'])
            inherited = current_c.get('inheritance_assets', current_a.get('inheritance_assets'))
            # Only explicit direct prior C/A references; never an archive scan.
            if not isinstance(inherited, dict):
                inherited = current_c.get('inherited_chain', {})
            if not isinstance(inherited, dict):
                inherited = {}
            prior_objects = {}
            for key, reference in inherited.items():
                if isinstance(reference, dict) and isinstance(reference.get('path'), str) and reference['path'].endswith('.json') and reference.get('sha256'):
                    prior_objects[key] = {'reference': reference, 'object': locked_ref(reference)}
            groups[package['batch_id']] = {'count': 0, 'current_P': package['producer'], 'current_C': package['counter_reviewer'],
                'current_A': package['adjudicator'], 'prior_P': effective['prior_P'], 'prior_P_actual_author': prior_p.get('producer_task_id'),
                'current_P_confirmation': confirmation, 'current_A_reason': current_a.get('overall_reason'),
                'explicit_prior_C_A': {key: value['reference'] for key, value in prior_objects.items()},
                '_prior_objects': prior_objects, 'item_ids': []}
        group = groups[package['batch_id']]
        group['count'] += 1; group['item_ids'].append(iid)
        source = producer['exact_current_projection']['selection']
        locator = source['selection_locator']
        match = re.fullmatch(r'(.+):(\d+)', locator)
        assert match, locator
        source_path = include(ROOT / match[1]); number = int(match[2])
        assert sha(source_path) == source['selection_source_sha256']
        lines = source_path.read_text(encoding='utf-8').splitlines()
        fragments.append({'item_id': iid, 'source_path': match[1], 'source_sha256': sha(source_path), 'line_1_based': number,
            'lines': [{'line': n + 1, 'text': lines[n]} for n in range(max(0, number - 2), min(len(lines), number + 1))],
            'selection': source})
        prior_rows = []
        for key, value in group['_prior_objects'].items():
            obj = value['object']
            field = 'item_adjudications' if 'item_adjudications' in obj else 'item_reviews'
            matches = [(index, record) for index, record in enumerate(obj.get(field, [])) if record.get('item_id') == iid]
            if matches:
                assert len(matches) == 1
                index, record = matches[0]
                prior_rows.append({'kind': key, 'reference': value['reference'], 'pointer': '/' + field + '/' + str(index), 'record': record})
        prior_dispositions.append({'item_id': iid, 'explicit_prior_C_A': prior_rows})
        matrix.append({'item_id': iid, 'batch_id': package['batch_id'], 'zh_form': row['item']['zh_form'],
            'canonical_owner_id': row['item']['canonical_owner_id'], 'owner_english': owner['en_preferred'],
            'owner_status': owner['status'], 'selected_rendering_id': selected['rendering_id'], 'selected_english': selected['english_form'],
            'matching_aliases': row['matching_aliases'], 'matching_term_variants': row['matching_term_variants'],
            'forms': row['forms'], 'actual_owner_equals_current_P_projection': True, 'actual_alias_equals_current_P_projection': True,
            'exact_P_N4_pointer': package['producer']['output_path'] + '#' + effective['P_pointer'] + '/n4_system_review',
            'exact_P_projection_pointer': package['producer']['output_path'] + '#' + effective['P_pointer'] + '/exact_current_projection/promotion',
            'current_C': {'path': package['counter_reviewer']['output_path'], 'sha256': package['counter_reviewer']['output_sha256'],
                'pointer': effective['C_pointer'], 'record': effective['C']},
            'current_A': {'path': package['adjudicator']['output_path'], 'sha256': package['adjudicator']['output_sha256'],
                'pointer': effective['A_pointer'], 'record': effective['A']},
            'existing_P_N4': producer['n4_system_review'], 'selection_source_locator': locator,
            'other_current_P_fields': {key: value for key, value in producer.items() if key not in ('actual_uses', 'effective_inherited_literary_chain',
                'exact_current_projection', 'item_id', 'item_subject_sha256', 'm2_item_subject_sha256', 'n2_correspondence',
                'n3_rendering_design', 'n4_system_review', 'selected_rendering_id')},
            'specific_existing_literary_relation': 'current C/A explicitly distinguish running black-haired Wang Lin from heading/index display; no global alias replacement' if iid == 'NOM-001430' else None,
            'technical_boundary': 'No explicit N4 representation tuple; cannot infer owner/REND equivalence or table update from these strings.'})
    for group in groups.values():
        del group['_prior_objects']
    view = ['# 53项原样机械读稿视图', '',
        '只列真实当前值及准确指针，不选择owner更新或特殊表示。53项均未被本报告判为字符串等价；正文/词头/标题关系须按原有效文学链由实际P明确确认。', '',
        '|item|包|中文|owner|selected REND|selected English|owner English|', '|---|---|---|---|---|---|---|']
    for row in matrix:
        view.append('|'+ '|'.join(str(row[key]).replace('|', '\\|') for key in ('item_id', 'batch_id', 'zh_form',
            'canonical_owner_id', 'selected_rendering_id', 'selected_english', 'owner_english')) + '|')
    view += ['', '全部五组当前实际P及直接prior P作者均为 `/root/m3_p_places_materials`。准确scope、三方task_id、路径/hash、当前P确认路径及旧直接C/A见 group-responsibilities.json。', '',
        '53项现行owner行与当前P的exact_current_projection/promotion/owner_rows逐值相同，alias/variant也相同；不能称候选出口漏抄了这53行当前P。53项N4均只有canonical_owner_id/canonical_rendering，后者与selected相等；没有promotion_representation关系。', '',
        'NOM-001430的当前C/A明确保black-haired Wang Lin正文描述与标题/索引分工，不先替Lumo、不扩全书alias；ALIAS-0013仍Black-Haired Wang Lin。这里有已裁关系，但当前标准payload缺少把它与准确alias显示绑定的表示载体。不得把ENT-0001主名Wang Lin改作black-haired Wang Lin。', '',
        '其余项不能由大小写、冠词、连字符或头词变化自行定为合法特殊表示，也不能统一复制selected覆盖owner。当前P、当前C/A、可定位直接旧C/A及原选择源片段随JSON提供，原P只须对这53的真实关系/既有遗漏作准确窄确认，不重做其它13包。']
    (OUT / 'READ-VIEW.md').write_text('\n'.join(view) + '\n', encoding='utf-8')
    for name, value in (('group-responsibilities.json', list(groups.values())), ('source-selection-fragments.json', fragments),
                        ('prior-dispositions.json', prior_dispositions), ('residual-interface-matrix.json', matrix)):
        (OUT / name).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    (OUT / 'trace-input-locks.json').write_text(json.dumps({'files': [inputs[key] for key in sorted(inputs)]}, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'traced': len(matrix), 'owner_projection_equal': sum(r['actual_owner_equals_current_P_projection'] for r in matrix),
        'prior_C_A_rows': sum(len(r['explicit_prior_C_A']) for r in prior_dispositions),
        'groups': {key: value['count'] for key, value in groups.items()}, 'no_code_or_literary_changes': True}))


if __name__ == '__main__':
    main()
