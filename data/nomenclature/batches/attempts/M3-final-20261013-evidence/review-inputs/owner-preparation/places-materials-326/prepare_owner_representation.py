"""Reproduce this job's LOCAL preparation. Never writes formal tables or allocates IDs.

Run before freeze to prepare drafts; after output-locks.json exists, every run is a
read-only input/output verification. --freeze closes the already checked draft.
Only the Python standard library is used. Existing pipeline schema/enums are read
without importing the pipeline (and without writing a pycache outside this job).
"""
from __future__ import annotations

import argparse
import ast
import collections
import csv
import hashlib
import io
import json
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent
JOB = OUT.parent
ROOT = next(p for p in JOB.parents if (p / 'scripts/novel_pipeline.py').is_file())
BASE = ROOT / 'build/cli-construction/m3-effective-consumer-successor-20261011-ex/job-01/build'
CAND = BASE / 'candidate-combination'
STREAM = CAND / 'evidence/streams/EN04'
PACKAGES = {'places', 'materials', 'formations', 'measures'}
BOUNDARY = {'NOM-000175', 'NOM-001327', 'NOM-001389', 'NOM-001390'}
EXPECTED = {
    BASE / 'output-locks.json': 'DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773',
    CAND / 'output-locks.json': '201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182',
    ROOT / 'build/manifests/paragraphs.jsonl': 'EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204',
    ROOT / 'build/zh-critical.txt': 'D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A',
}
INPUTS: dict[str, dict] = {}
CACHE: dict[Path, bytes] = {}
OUTPUTS: dict[str, bytes] = {}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def read(path: Path, expected: str | None = None) -> bytes:
    path = path.resolve()
    data = CACHE.get(path)
    if data is None:
        data = path.read_bytes()
        CACHE[path] = data
    got = INPUTS.get(rel(path), {}).get('sha256') or digest(data)
    wanted = expected or EXPECTED.get(path)
    if wanted and got != wanted:
        raise ValueError(f'input hash mismatch: {rel(path)}: {got} != {wanted}')
    INPUTS[rel(path)] = {'path': rel(path), 'sha256': got, 'bytes': len(data)}
    return data


def text(path: Path, expected: str | None = None) -> str:
    return read(path, expected).decode('utf-8-sig')


def js(path: Path) -> object:
    return json.loads(text(path))


def tsv(path: Path) -> list[dict]:
    return list(csv.DictReader(io.StringIO(text(path)), delimiter='\t'))


def jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in text(path).splitlines() if line.strip()]


def ref(path: Path, locator: str = '') -> dict:
    read(path)
    return dict(INPUTS[rel(path)], locator=locator or rel(path))


def emit(name: str, content: str | bytes) -> None:
    target = (OUT / name).resolve()
    if not target.is_relative_to(OUT):
        raise ValueError('output escaped local build')
    OUTPUTS[name] = content.encode('utf-8') if isinstance(content, str) else content


def emit_json(name: str, obj: object) -> None:
    emit(name, json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def emit_jsonl(name: str, rows: list[dict]) -> None:
    emit(name, ''.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '\n' for x in rows))


def emit_tsv(name: str, fields: list[str], rows: list[dict]) -> None:
    f = io.StringIO(newline='')
    w = csv.DictWriter(f, fieldnames=fields, delimiter='\t', lineterminator='\n', extrasaction='raise')
    w.writeheader()
    for row in rows:
        for v in row.values():
            if any(ch in str(v) for ch in '\t\r\n'):
                raise ValueError('TSV embedded whitespace')
        w.writerow(row)
    emit(name, f.getvalue())


def pipeline_constants() -> dict:
    wanted = {'TERMBASE_TABLE_SCHEMAS', 'ENTITY_CATEGORIES', 'TERM_CATEGORIES',
              'TERMBASE_STATUSES', 'NOMENCLATURE_KIND_TO_OWNER_CATEGORIES'}
    result = {}
    for node in ast.parse(text(ROOT / 'scripts/novel_pipeline.py')).body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in wanted:
                    result[target.id] = ast.literal_eval(node.value)
    assert result.keys() == wanted
    return result


def literal_location(item: dict, paragraphs: dict, units: dict) -> dict:
    a = item['context_anchor']
    if a.endswith('#heading'):
        source = units[item['first_source_unit']]
        value = source['heading_critical']
        record = source
        source_path = ROOT / 'build/manifests/source-units.jsonl'
        source_hash = digest(value.encode('utf-8'))
    else:
        record = paragraphs[a]
        assert record['source_unit_id'] == item['first_source_unit']
        value = record['zh_critical']
        source_hash = record['critical_sha256']
        assert digest(value.encode('utf-8')) == source_hash
        source_path = ROOT / 'build/manifests/paragraphs.jsonl'
    spans = [[m.start(), m.end()] for m in re.finditer(re.escape(item['zh_form']), value)]
    assert spans, (item['item_id'], a, item['zh_form'])
    return {'context_anchor': a, 'first_source_unit': item['first_source_unit'],
            'zh_form': item['zh_form'], 'critical_text': value,
            'critical_text_sha256': source_hash, 'literal_spans_zero_based': spans,
            'source': ref(source_path, a), 'patch_ids': record.get('patch_ids', []),
            'limit': '验证继承首次字面锚上的字节及位置；不重新裁词界、不声称程序证明全书最早。'}


def source_line(path: Path, n: int, expected: str | None = None) -> dict:
    lines = text(path, expected).splitlines()
    selected = lines[n - 1]
    last = n
    if selected.startswith('#'):
        while last < len(lines) and not lines[last].startswith('#'):
            last += 1
    return {'source': ref(path, f'{rel(path)}:{n}'), 'line_start': n,
            'line_end': last, 'text': '\n'.join(lines[n-1:last])}


def build() -> dict:
    for p, h in list(EXPECTED.items()):
        read(p, h)
    candidate_lock = js(CAND / 'output-locks.json')
    for row in candidate_lock['files']:
        EXPECTED[(CAND / row['path']).resolve()] = row['sha256']
    read(BASE / 'handoff.md'); read(BASE / 'reconciliation-report.md')
    read(ROOT / 'AGENTS.md'); read(ROOT / 'data/nomenclature/schema.md')
    constants = pipeline_constants()
    decisions = js(OUT / 'representation-decisions.json')
    with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        first = f.readline()
    identity = json.loads(first)
    assert identity['type'] == 'thread.started'
    task_id = identity['thread_id']
    assert re.fullmatch(r'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}', task_id)

    selections = tsv(CAND / 'nomenclature/english-main-selections.tsv')
    scope = [x for x in selections if x['package'] in PACKAGES and not x['standard_owner_id']]
    ids = {x['item_id'] for x in scope}
    assert len(ids) == len(scope) == 326
    assert collections.Counter(x['package'] for x in scope) == {'places': 175, 'materials': 110, 'formations': 36, 'measures': 5}
    assert sum(x['selection_route'] == 'ED03-base' for x in scope) == 13
    payloads = {x['item_id']: x for x in jsonl(CAND / 'materialization/english-main-selections-with-source-payloads.jsonl') if x['item_id'] in ids | BOUNDARY}
    all_items = tsv(CAND / 'nomenclature/items.tsv')
    items = {x['item_id']: x for x in all_items if x['item_id'] in ids | BOUNDARY}
    names = [x for x in tsv(CAND / 'nomenclature/name-analysis.tsv') if x['item_id'] in ids]
    assert not names, 'NAME changed; honor explicit NAME before any transcription reuse'
    forms = [x for x in tsv(CAND / 'nomenclature/forms.tsv') if x['item_id'] in ids]
    origins = [x for x in tsv(CAND / 'nomenclature/chinese-origins.tsv') if x['item_id'] in ids]
    renderings = {x['rendering_id']: x for x in tsv(CAND / 'nomenclature/rendering-candidates.tsv')}
    owners = []
    for table, zh, idfield in [('entities', 'zh_canonical', 'entity_id'), ('terms', 'zh', 'term_id')]:
        path = CAND / f'termbase/{table}.tsv'
        for n, row in enumerate(tsv(path), 2):
            owners.append({'table': table, 'zh': row[zh], 'id': row[idfield], 'row': row,
                           'source': ref(path, f'{rel(path)}:{n}')})
    # Only the current generated source is used; the immutable baseline is never rewritten.
    wanted_anchors = {x['context_anchor'] for x in items.values()} | {x['context_anchor'] for x in forms}
    wanted_anchors |= {'SU-001518-P0010', 'SU-001537-P0030'}
    paragraphs = {}
    for line in text(ROOT / 'build/manifests/paragraphs.jsonl').splitlines():
        row = json.loads(line)
        if row['paragraph_id'] in wanted_anchors:
            paragraphs[row['paragraph_id']] = row
    units = {x['source_unit_id']: x for x in jsonl(ROOT / 'build/manifests/source-units.jsonl')}

    # Local after carriers are privileged for their exact consumer fields; original P/A bytes stay historical.
    after = STREAM / 'candidate/effective-use-after'
    after_P = {
        'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-02/producer.md': None,
        'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-02/producer.md': after / 'places/sources/ADD7EBB8B471-producer.md',
        'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-01/producer.md': after / 'places/sources/9FBA9F05DE49-producer.md',
        'data/nomenclature/batches/attempts/M3-materials-20261007-complete/producer-choices.md': after / 'materials/choices.md',
        'build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/formation-renderings.tsv': after / 'formations/formation-renderings.tsv',
        'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/producer.md': after / 'measures/producer.md',
    }
    # Shared readable actual-use conditions are carried as exact bytes, with no new whole-package review claim.
    shared_paths = {
        'places-W-use-review.md': STREAM / 'evidence/places/build__cli-construction__m3-three-natural-packages-producer-20261007-w__job-02__use-review.md',
        'places-AY-use-review.md': STREAM / 'evidence/places/build__cli-construction__m3-resume-natural-producers-20261007-ay__job-02__use-review.md',
        'places-BS-use-review-after.md': after / 'places/sources/B2E64F154D3A-use-review.md',
        'places-A.md': ROOT / 'data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md',
        'materials-use-guide.md': after / 'materials/usage-map.md',
        'materials-A-base.md': ROOT / 'data/nomenclature/batches/attempts/M3-materials-20261007-complete/adjudication.md',
        'materials-A-local.md': ROOT / 'data/nomenclature/batches/attempts/M3-materials-20261007-local-rework/adjudication.md',
        'formations-decisions-after.md': after / 'formations/formation-decisions.md',
        'formations-handoff-after.md': after / 'formations/formation-handoff.md',
        'formations-A-base.md': ROOT / 'data/nomenclature/batches/attempts/M3-formations-20261007-complete/adjudication.md',
        'formations-A-local.md': ROOT / 'data/nomenclature/batches/attempts/M3-formations-20261007-local-final/adjudication.md',
        'measures-P-after.md': after / 'measures/producer.md',
        'measures-A-base.md': ROOT / 'data/nomenclature/batches/attempts/M3-measures-20261007-complete/adjudication.md',
        'measures-A-local.md': ROOT / 'data/nomenclature/batches/attempts/M3-measures-20261007-local-rework/adjudication.md',
    }
    shared_index = []
    for label, p in shared_paths.items():
        emit('evidence/shared/' + label, read(p))
        shared_index.append({'local_path': 'evidence/shared/' + label, 'source': ref(p),
                             'limit': '共享原文保字节；包外成员仅作上下文；不变更其owner/状态；旧A返修状态保留。'})

    # Data snapshots are source payloads, not a substitute for their readable shared guides.
    actual = []
    for n, row in enumerate(jsonl(CAND / 'materialization/actual-use-payloads.jsonl'), 1):
        matched = (set(row.get('associated_item_ids', [])) | {row.get('item_id')}) & ids
        if matched:
            actual.append({'scoped_item_ids': sorted(matched), 'source_line': n,
                           'source': ref(CAND / 'materialization/actual-use-payloads.jsonl'),
                           'payload_unchanged': row})
    emit_jsonl('evidence/explicit-actual-use-payloads.jsonl', actual)
    material_map_path = STREAM / 'evidence/materials/build__cli-construction__m3-materials-species-complete-producer-20261007-ac__job-01__item-use-index.tsv'
    material_map = {x['item_id']: x for x in tsv(material_map_path) if x['item_id'] in ids}
    emit_jsonl('evidence/materials-use-navigation-with-values.jsonl', [dict(source=ref(material_map_path), payload=x,
              guide='evidence/shared/materials-use-guide.md', limit='原表候选锚非净用例计数；主形随本job EX记录，例外随guide与已裁after。') for x in material_map.values()])
    measures_path = after / 'measures/base-use-map.json'
    mm = js(measures_path)
    small = mm['inherited_h_small_families']
    measure_payloads = []
    for s in scope:
        if s['package'] != 'measures':
            continue
        i = s['item_id']
        part = {
            'item_id': i, 'source': ref(measures_path),
            'item': next(x for x in mm['items'] if x['item_id'] == i),
            'small_family': small['entries'].get(i),
            'small_family_evidence': small['evidence'],
            'overrides': [x for x in mm['overrides'] if x.get('item_id') == i],
            'representation_contract': mm['representation_contract'],
            'shared_rules': [x for x in mm['shared_rules'] if x['name'] in {'quantity-and-bound', 'cross-object-interface'}],
        }
        measure_payloads.append(part)
    emit_jsonl('evidence/measures-use-payloads.jsonl', measure_payloads)
    for package, filename in [('materials', 'adjudicated-replacements.jsonl'), ('formations', 'adjudication-operations.jsonl')]:
        p = after / package / filename
        emit('evidence/shared/' + package + '-' + filename, read(p))
        shared_index.append({'local_path': 'evidence/shared/' + package + '-' + filename, 'source': ref(p),
                             'limit': '已裁after解释与条件的精确操作；包外项不因此由本路承载。'})

    representations, entity_rows, term_rows, pinyin_rows, legacy_rows, holds, source_rows = [], [], [], [], [], [], []
    scope_rows = []
    items_line = {x['item_id']: n for n, x in enumerate(all_items, 2)}
    for s in scope:
        i = s['item_id']; it = items[i]; pl = payloads[i]
        assert pl['english_main'] == s['english_main']
        assert not it['canonical_owner_id']
        assert it['research_status'] != 'deprecated'
        local_key = 'job04-owner-' + i
        table, category = decisions['category_projection'][it['kind']]
        assert category in constants['NOMENCLATURE_KIND_TO_OWNER_CATEGORIES'][it['kind']]
        assert category in constants['ENTITY_CATEGORIES' if table == 'entities' else 'TERM_CATEGORIES']
        assert 'provisional' in constants['TERMBASE_STATUSES']
        pp = [x['record'] for x in pl['source_records'] if 'producer_source' in x['record']]
        if pp:
            ps = pp[-1]['producer_source']; ppath = ROOT / ps['path']; line_no = int(ps['line'])
            pr = source_line(ppath, line_no, ps['sha256'])
            # P record bytes may include a whole section, not just its heading.
            quoted = pp[-1]['producer_record_verbatim']
        else:
            pathstr, number = s['selection_locator'].rsplit(':', 1)
            ppath = ROOT / pathstr; line_no = int(number)
            pr = source_line(ppath, line_no, s['selection_source_sha256'])
            quoted = pr['text']
        a_path = ROOT / s['effective_A_path']
        read(a_path, s['effective_A_sha256'])
        pafter = after_P.get(rel(ppath))
        pr_after = source_line(pafter, line_no) if pafter else pr
        # Keep source P bytes in the job for exact downstream review; no alteration.
        p_label = 'evidence/locked-P/' + digest(read(ppath))[:16] + '-' + ppath.name
        emit(p_label, read(ppath))
        anchor = literal_location(it, paragraphs, units)
        source_rows.append(dict(item_id=i, **anchor))
        item_source = ref(CAND / 'nomenclature/items.tsv', f'{rel(CAND / "nomenclature/items.tsv")}:{items_line[i]}')
        old = [o for o in owners if o['zh'] == it['zh_form']]
        same = []
        reuse = []
        for o in old:
            documentary = i in (o['row'].get('description', '') + ' ' + o['row'].get('definition_or_scope', ''))
            compatible = o['row']['category'] in constants['NOMENCLATURE_KIND_TO_OWNER_CATEGORIES'][it['kind']]
            why = 'same written surface is a different item; do not merge' if not documentary else ('same item and category compatible; check local literary scope' if compatible else 'old category is incompatible with current items.kind; no owner reuse or recategorization here')
            legacy_rows.append({'item_id': i, 'local_owner_key': local_key, 'current_kind': it['kind'],
                                'old_owner': o, 'same_item_documented': documentary,
                                'category_compatible': compatible, 'disposition': why})
            if documentary and o['row']['pinyin']:
                same.append(o)
            if documentary and compatible:
                reuse.append(o)
        assert not reuse, 'a potentially reusable owner needs explicit bounded scope review before suggesting it'
        py_values = {o['row']['pinyin'] for o in same}
        assert len(py_values) <= 1
        py = next(iter(py_values), '')
        py_state = 'exact-same-item-historical-transcription-only' if py else 'no-exact-transcription-established-in-consumed-evidence'
        pinyin_rows.append({'item_id': i, 'local_owner_key': local_key, 'pinyin': py, 'state': py_state,
                            'source_locators': ';'.join(o['source']['locator'] for o in same),
                            'limit': '中文无调转写；不改变英文，不复用旧类别/身份；空值不由拼音软件或英文猜填。'})
        conflict = decisions['field_conflicts'].get(i)
        multi = decisions['multi_expression_conditions'].get(i)
        state = 'held-for-final-PCA' if conflict or not s['english_main'] else 'prepared-current-English-with-inherited-limits'
        en = '' if state.startswith('held') else s['english_main']
        supplements = []
        for d in [conflict, multi]:
            if d and d.get('extra_P_path'):
                for n in d['extra_P_lines']:
                    supplements.append(source_line(ROOT / d['extra_P_path'], n))
        if i in decisions['context_supplements']:
            d = decisions['context_supplements'][i]
            supplements += [dict(source_line(ROOT / d['path'], n), context_limit=d['limit']) for n in d['lines']]
        if conflict or not s['english_main']:
            holds.append({'item_id': i, 'local_owner_key': local_key, 'fields': ['en_preferred'],
                          'EX_current_english': s['english_main'], 'EX_raw_selected_expression': s['raw_selected_expression'],
                          'conflict': conflict, 'multiple_expression_conditions': multi,
                          'P_record': pr, 'additional_P_records': supplements,
                          'effective_A': ref(a_path),
                          'disposition': 'only this field returned; no new choice or silent correction; other fields continue'})
        notes = f'准备稿，非accepted；{i}；原kind={it["kind"]}；EX主选及限制见item-representations.jsonl；{state}；拼音={py_state}；不自动替换全部同形。'
        if table == 'entities':
            tr = {'local_owner_key': local_key, 'zh_canonical': it['zh_form'], 'pinyin': py,
                  'category': category, 'en_preferred': en, 'status': 'provisional',
                  'first_source_unit': it['first_source_unit'], 'description': it['notes'], 'notes': notes}
            expected_fields = ['local_owner_key'] + list(constants['TERMBASE_TABLE_SCHEMAS']['entities'][1:])
            assert list(tr) == expected_fields
            entity_rows.append(tr)
        else:
            tr = {'local_owner_key': local_key, 'zh': it['zh_form'], 'pinyin': py,
                  'category': category, 'en_preferred': en, 'en_forbidden': '', 'status': 'provisional',
                  'first_source_unit': it['first_source_unit'], 'definition_or_scope': it['notes'],
                  'evidence': f'{i}; {it["context_anchor"]}; item-representations.jsonl; source-anchors.jsonl', 'notes': notes}
            expected_fields = ['local_owner_key'] + list(constants['TERMBASE_TABLE_SCHEMAS']['terms'][1:])
            assert list(tr) == expected_fields
            term_rows.append(tr)
        if s['rendering_id']:
            assert renderings[s['rendering_id']]['english_form'] == s['english_main']
        rep = {
            'local_owner_key': local_key, 'item_id': i, 'package': s['package'], 'owner_action': 'local-new-owner-carrier-no-standard-ID',
            'owner_reuse_suggestion': None, 'representation_state': state, 'carrier_table': table,
            'carrier_values': tr, 'category_basis': {'items_kind': it['kind'], 'projection': decisions['category_limit']},
            'current_item_unchanged': it, 'item_source': item_source,
            'current_selection_unchanged': s, 'selection_payload_unchanged': pl,
            'P_original_record': pr, 'P_record_from_EN04_verbatim': quoted, 'P_original_copy': p_label,
            'P_after_record': pr_after, 'additional_P_context': supplements, 'effective_A': ref(a_path),
            'source_anchor': anchor, 'forms_unchanged': [x for x in forms if x['item_id'] == i],
            'Chinese_claims_unchanged': [x for x in origins if x['item_id'] == i],
            'pinyin_evidence': {'state': py_state, 'pinyin': py, 'source_rows': same},
            'explicit_actual_use_records': [n for n, x in enumerate(actual, 1) if i in x['scoped_item_ids']],
            'use_guide_paths': [x['local_path'] for x in shared_index if Path(x['local_path']).name.startswith(s['package'] + '-')],
            'use_consumption_priority': 'EX现行字段及明确后继 > 适用局部A的精确after/限制 > 未改原P用法；历史原件仅作证据。任何冲突字段保持hold，不能让旧guide或嵌套source_records反盖当前值。',
            'material_use_navigation': material_map.get(i),
            'measure_use_payload': next((x for x in measure_payloads if x['item_id'] == i), None),
            'conditional_constructions': pl.get('conditional_constructions', []),
            'conditional_limit': pl.get('conditional_limit', ''),
            'field_conflict': conflict, 'multiple_expression_conditions': multi,
            'status_limit': 'Preparation only. Raw nested historic source records cannot override EX current values; conflicts are held. No current M2 acceptance or new P/C/A asserted.'
        }
        representations.append(rep)
        scope_rows.append({'item_id': i, 'package': s['package'], 'zh_form': it['zh_form'], 'items_kind': it['kind'],
                           'first_source_unit': it['first_source_unit'], 'context_anchor': it['context_anchor'],
                           'local_owner_key': local_key, 'carrier_table': table, 'category': category,
                           'EX_english_main': s['english_main'], 'EX_raw_selected_expression': s['raw_selected_expression'],
                           'carrier_en_preferred': en, 'pinyin': py, 'selection_route': s['selection_route'],
                           'existing_rendering_id': s['rendering_id'], 'representation_state': state})

    for table, rows in [('entities', entity_rows), ('terms', term_rows)]:
        emit_tsv(f'local-{table}.tsv', ['local_owner_key'] + list(constants['TERMBASE_TABLE_SCHEMAS'][table][1:]), rows)
    emit_tsv('scope-and-current-values.tsv', list(scope_rows[0]), scope_rows)
    emit_tsv('pinyin-evidence.tsv', list(pinyin_rows[0]), pinyin_rows)
    emit_jsonl('item-representations.jsonl', representations)
    emit_jsonl('source-anchors.jsonl', source_rows)
    emit_jsonl('old-owner-comparisons.jsonl', legacy_rows)
    emit_jsonl('field-conflicts-and-holds.jsonl', holds)
    emit_jsonl('forms-unchanged.jsonl', [dict(payload=x, source_anchor=literal_location(x, paragraphs, units)) for x in forms])
    emit_json('evidence/shared-index.json', shared_index)

    # Four expressly assigned multi-construction boundaries, including two outside the 326 owner scope.
    multi_out = []
    for i, decision in decisions['multi_expression_conditions'].items():
        pl = payloads[i]
        multi_out.append({'item_id': i, 'in_owner_scope': i in ids, 'current_EX_selection_unchanged': pl,
                          'expressions_and_conditions': decision,
                          'limit': '只逐个承载已裁表达及条件；不把斜线复合串当无条件单一英文。'})
    emit_jsonl('four-multiple-expression-boundaries.jsonl', multi_out)

    trial_path = after / 'places/uses.jsonl'
    trial = jsonl(trial_path)
    counts = collections.Counter()
    for row in trial:
        b = row['exact_P_binding']; phrase = b['full_noun_construction']
        if phrase == 'the Heavenly Venerable’s Nie Trials':
            counts['NOM-001389'] += 1
        elif phrase == 'the grounds of the Heavenly Venerable’s Nie Trials':
            counts['NOM-001390'] += 1
        else:
            raise ValueError('trial construction drift')
        assert b['short_form_condition'] == 'Only when the same named trial system is already unambiguous in local context; no automatic first-mention shortening.'
    assert counts == {'NOM-001389': 98, 'NOM-001390': 77}
    emit('evidence/trial-175-use-payloads-unchanged.jsonl', read(trial_path))
    source_binding_path = STREAM / 'candidate/source-revision-bindings.jsonl'
    bindings = jsonl(source_binding_path)
    for row in bindings:
        assert row['current_critical_source'] == paragraphs[row['source_anchor']]
    emit('evidence/source-revision-bindings-unchanged.jsonl', read(source_binding_path))
    boundary_data = {
        'status': 'read-only interfaces; no owners changed outside the 326 scope',
        'NOM-001389': payloads['NOM-001389'], 'NOM-001390': payloads['NOM-001390'],
        'trial_use_counts': counts, 'trial_use_source': ref(trial_path),
        'source_revision_bindings': bindings,
        'SU-001537-P0030_limit': '两处partly不等分、不合作、不推出先后易主；保炎雷子报告声源、“似被分裂”、七彩界原因及内外夹击；旧A段源不改。',
        'SU-001518-P0010_limit': 'EX源绑定为真实D9A4安装字节；不再当未安装B571消费，也不由本job接受当前M2。',
        'NOM-003126': {'main': next(x for x in scope if x['item_id'] == 'NOM-003126')['english_main'],
                       'conditional': 'the Green Demon Temple',
                       'limit': '地已明确才用局部短式；不把全部generic temple并入，保庙与所封供魂不同物。'},
        'retirements': '20退役记录未由本路改写；scope仅含现行非deprecated项。'
    }
    assert boundary_data['NOM-003126']['main'] == 'the Temple of the Green Demon Scorpion'
    emit_json('boundary-interfaces.json', boundary_data)

    # Readable item dossiers expose actual values and prose, not only locators.
    for package in sorted(PACKAGES):
        out = [f'# {package}：局部承载准备\n\n当前EX值保留。下列空en_preferred或空拼音有明确边界，不代表已选新词；不作最终P或接受。\n']
        for x in representations:
            if x['package'] != package:
                continue
            s=x['current_selection_unchanged']; it=x['current_item_unchanged']; tr=x['carrier_values']
            out += [f'\n## {x["item_id"]} {it["zh_form"]}\n',
                    f'- 局部键：`{x["local_owner_key"]}`；承载：`{x["carrier_table"]}` / `{tr["category"]}`；原kind：`{it["kind"]}`。\n',
                    f'- EX主选：`{s["english_main"] or "（空）"}`；原表达：`{s["raw_selected_expression"]}`；实际承载英文：`{tr["en_preferred"] or "（保留空值）"}`。\n',
                    f'- 首次字面锚：`{it["context_anchor"]}`；拼音：`{tr["pinyin"] or "（无可确证转写，保留空值）"}`。\n',
                    f'- P：`{x["P_original_record"]["source"]["locator"]}`；SHA256 `{x["P_original_record"]["source"]["sha256"]}`。\n',
                    f'- A：`{x["effective_A"]["path"]}`；SHA256 `{x["effective_A"]["sha256"]}`。\n',
                    '\n既有中文解释：\n\n' + it['notes'] + '\n',
                    '\n有效P承载文本（after文件存在时取after，仍以EX当前字段及hold限制消费）：\n\n' + x['P_after_record']['text'] + '\n',
                    '\n首次字面原文：\n\n' + x['source_anchor']['critical_text'] + '\n']
            if x['field_conflict']:
                d=x['field_conflict'];out += ['\n**仅交回受影响字段：** '+d['reason']+'\n',
                    'P/A待核实值（不是本路新选）：`'+d['effective_P_expression_for_review']+'`。\n']
            for extra in x['additional_P_context']:
                out += ['\n精确补段 `'+extra['source']['locator']+'`：\n\n'+extra['text']+'\n']
            if x['conditional_constructions']:
                out += ['\nEX局部构式：'+json.dumps(x['conditional_constructions'],ensure_ascii=False)+'；'+x['conditional_limit']+'\n']
            out += ['\n实际用法：'+', '.join(x['use_guide_paths'])+'；逐项原载荷见 `item-representations.jsonl`，显式锚记录见 `evidence/explicit-actual-use-payloads.jsonl`。保声源、否定、比较、同形异指与原优先序；禁止全字符串替换。\n']
        emit(f'readable/{package}.md', ''.join(out))

    stats = {
        'status': 'local preparation complete and generator-self-checked; not independently verified or accepted',
        'preparer_task_id_from_host_thread_started': task_id,
        'identity_role_limit': 'preparation attribution only; no P/C/A signature or receipt',
        'host_identity_record': identity,
        'counts': {'scope': len(scope), 'packages': dict(collections.Counter(x['package'] for x in scope)),
                   'entities': len(entity_rows), 'terms': len(term_rows), 'ED03_base_included': 13,
                   'current_English_carried': sum(bool(x['carrier_en_preferred']) for x in scope_rows),
                   'English_field_holds': len(holds), 'newly_identified_projection_conflicts': len(decisions['field_conflicts']),
                   'pinyin_reused_exactly': sum(bool(x['pinyin']) for x in pinyin_rows),
                   'pinyin_unestablished': sum(not x['pinyin'] for x in pinyin_rows),
                   'NAME_rows_in_scope': len(names), 'old_same_surface_owner_records': len(legacy_rows),
                   'owner_reuse_suggestions': 0, 'new_standard_IDs': 0,
                   'forms_inherited': len(forms), 'explicit_actual_use_payloads': len(actual),
                   'trial_interface_uses': dict(counts)},
        'checked': ['两份指定EX锁摘要', '所消费candidate文件逐个对EX锁核hash', '326精确范围含13 ED03',
                    'items.kind/zh/首次锚不变', '首次源锚文字及字面span和段hash', '局部表头及category引用既有pipeline',
                    '主选英文按EX逐字保留；冲突字段留空', '旧表转写逐行中文同形及同item明示指针依据（实际数量见counts）',
                    '四多构式保留条件', '175试炼用法98/77及短形条件', '3126定冠词', '1518/1537真实D9A4段绑定'],
        'not_claimed': ['全书首次词界重裁', '整包实际用法重新文学审读', '独立验证', '当前M2后继接受',
                        '最终PROJECT P/C/A', '完整正式pipeline通过', '拼音读音全部裁定', '全量M3接受'],
        'pipeline_limit': '标准ID未分配、11个英文主字段和未确证拼音保留空值；不能交m3-assemble。使用既有schema与枚举作局部自检，不改validator、不绕过最终正式QA。',
        'm2_version_limit': 'EO→ES→EU rework-required已关闭；当前后继未接受。37新增未正式入表；旧ED3338不作完整M2证明。'
    }
    emit_json('self-check-report.json', stats)
    counts2 = stats['counts']
    conflict_lines = '\n'.join(f'| {i} | {next(s["EX_english_main"] or s["EX_raw_selected_expression"] for s in scope_rows if s["item_id"]==i)} | {d["effective_P_expression_for_review"]} | {d["reason"]} |' for i,d in decisions['field_conflicts'].items())
    emit('representation-report.md', f'''# 本路表示准备与边界

完成326项局部承载准备：places 175、materials 110、formations 36、measures 5，完整保留13项ED03-base。
175行entities、151行terms只用job04局部owner键；category直接承接已裁kind的通用类别，不新判细类或合并对象。标准ID分配仍归唯一最终出口。

315项按EX现行英文原值承载，11项英文主字段留空：9项非空现行值与有效P/A冲突，另有3296/3297原多构式空值；其中3297还有误投Wu的冲突。完整当前EX值和两侧证据均保存在逐项JSON及readable稿，不由本job择新英文。

| 对象 | EX现值/原表达 | 有效P/A待核实值（非本路选定） | 受影响原因 |
|---|---|---|---|
{conflict_lines}

只将这10个具体投影冲突及3296的单字段表示留给最终P/C/A，未据此重开地理/物史/等级研究。其余对象的当前主形照常交付。多对象同一P行误取首值是本次发现的明确共同模式，已对本路所有326项给出的P主选记录核读，未扩大到未分配包。

本范围NAME为0；{counts2['pinyin_reused_exactly']}项复用明确指向同item的旧表无调转写，仅作中文转写，不能据此复用旧owner或旧category。余{counts2['pinyin_unestablished']}项空值是输入未给出可确证转写，不宣称每字均有歧义，也不从英语或拼音软件猜填。{len(legacy_rows)}条旧同形记录均附原行核对；当前kind与旧category冲突，或明确属另一NOM，故本路没有确证既有owner复用建议。雷晶仍measure、量劫仍measure；周武大陆2849不合244。

四多构式175/1327/3296/3297按各表达和适用条件另存。175与1327只是共享边界，未改其既有owner；3297的Sun两表达来自锁P，未升作唯一主选。NOM3126完整the Temple of the Green Demon Scorpion及局部the Green Demon Temple保定冠词和原A限度。

1389/1390边界只读继承EX：175用法仍98/77，首次不自动缩短。1518P10真实D9A4已安装；1537P30两处partly不推等半或合作，保声源及“似被分裂”。这两处是source-unit号，不是同数字NOM。20退役记录未改。

自检核消费文件hash、范围、既有schema枚举、源锚和实值一致性。共享P/A与实际用法载荷按原字节或原结构附入；文学责任仍归原链。本job核读本范围主选P记录、适用A条款和明确冲突补段，没有把机械提取/复制的全部实际用法冒充本次重新逐锚文学审查。生成者自检不是独立核验；字段留空和当前M2状态意味着不能正式装配或接受。

完成的是范围齐全的准备交付。未完的是11项英文主字段表示、283项未确证转写、标准ID及最终独立核验/接受；这些空值不被本稿改标完成。共享用法消费次序为EX当前字段与明确后继、适用局部A精确after、未改原P条件；旧原件的返修状态保留，不反盖后继。英文precedent/candidate行与20退役记录均未新增、改写或排序。
''')
    emit('handoff.md', f'''# Job 04 冻结交付

状态：326项准备完成，可供最终生产者消费；不是最终PROJECT P、独立核验或accepted。当前M2版本后继待审，不等待未来M2、不新增英文研究、不进入M4。

本次真实准备身份为 `{task_id}`，只取本job宿主首条thread.started；未代签文学P/C/A或正式receipt。

- 入口：`representation-report.md`；逐项可读稿：`readable/places.md`、`readable/materials.md`、`readable/formations.md`、`readable/measures.md`。
- 可消费局部行：`local-entities.tsv`（175）、`local-terms.tsv`（151）。原表主键列换成local_owner_key，除此按现有termbase表头；status=provisional只表示准备状态。不得当正式ID表直接导入。
- 全实值及精确P/A/中文解释/源锚：`item-representations.jsonl`、`source-anchors.jsonl`、`forms-unchanged.jsonl`；`scope-and-current-values.tsv`保完整EX现值。
- 315个现行英文已承载；11项主字段保留空值，详见`field-conflicts-and-holds.jsonl`。10个具体投影冲突可局部处理，不回退其余316项的资料准备。无新英文被选入。
- 拼音确证复用{counts2['pinyin_reused_exactly']}、空值{counts2['pinyin_unestablished']}；逐行依据见`pinyin-evidence.tsv`及JSON。旧同形owner核对见`old-owner-comparisons.jsonl`，复用建议0。
- 四多构式及跨包边界：`four-multiple-expression-boundaries.jsonl`、`boundary-interfaces.json`。原A/实际用法及共享语境在`evidence/`，不能只拿英文主表替换全书字串。
- 输入锁：`input-locks.json`；输出锁：`output-locks.json`；检查实数与未核范围：`self-check-report.json`。

复现：`python build/prepare_owner_representation.py`。冻结后该命令只核既有输入/输出，不覆写文件。最终出口须先处理所列字段边界、分配标准ID，再按原契约独立核验和适用P/C/A；本稿未跑完整正式pipeline，未改变任何正式文件、输入、他人稿或宿主文件。
''')
    # Lock local hand-authored decision input and reproducer too; they become immutable at freeze.
    read(Path(__file__))
    emit_json('input-locks.json', {'status': 'exact consumed inputs; not acceptance',
              'base_candidate_output_lock_sha256': EXPECTED[CAND / 'output-locks.json'],
              'base_outer_output_lock_sha256': EXPECTED[BASE / 'output-locks.json'],
              'identity_first_record': identity, 'files': [INPUTS[k] for k in sorted(INPUTS)]})
    return stats


def verify_frozen() -> None:
    lock = json.loads((OUT / 'output-locks.json').read_text(encoding='utf-8'))
    for row in lock['files']:
        p = OUT / row['path']
        assert p.resolve().is_relative_to(OUT)
        assert digest(p.read_bytes()) == row['sha256'], ('frozen output drift', row['path'])
    inputs = json.loads((OUT / 'input-locks.json').read_text(encoding='utf-8'))
    for row in inputs['files']:
        assert digest((ROOT / row['path']).read_bytes()) == row['sha256'], ('input drift', row['path'])
    with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        assert json.loads(f.readline()) == inputs['identity_first_record']
    print(json.dumps({'mode': 'frozen-read-only-verification', 'outputs_verified': len(lock['files']),
                      'inputs_verified': len(inputs['files']), 'acceptance': False}, ensure_ascii=False))


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument('--freeze', action='store_true'); args = ap.parse_args()
    if (OUT / 'output-locks.json').exists():
        verify_frozen(); return
    stats = build()
    for name, data in OUTPUTS.items():
        p = OUT / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
    if args.freeze:
        entries = [{'path': p.relative_to(OUT).as_posix(), 'sha256': digest(p.read_bytes()), 'bytes': p.stat().st_size}
                   for p in sorted(OUT.rglob('*')) if p.is_file() and p.name != 'output-locks.json']
        lock = {'status': 'frozen local preparation; not accepted', 'file_count': len(entries), 'files': entries}
        (OUT / 'output-locks.json').write_text(json.dumps(lock, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
        verify_frozen()
    print(json.dumps(stats['counts'], ensure_ascii=False))


if __name__ == '__main__':
    main()
