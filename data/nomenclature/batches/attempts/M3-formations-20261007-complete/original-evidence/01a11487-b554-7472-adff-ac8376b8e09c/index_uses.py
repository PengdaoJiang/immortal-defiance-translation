"""Bounded navigation only. No registry payload, acceptance, or inferred co-reference.

The exclusions below transcribe the producer's already-written literary decisions.
The output is a navigation aid to full paragraphs and readable judgments, not QA
proof that a literal hit denotes a particular physical object.
"""
import csv
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent

def read_json(name):
    return json.loads((JOB / name).read_text(encoding='utf-8-sig'))

def read_lines(name):
    return [json.loads(s) for s in (JOB / name).read_text(encoding='utf-8').splitlines()]

def write_lines(name, rows):
    (JOB / name).write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')

def positions(text, surface):
    start = 0
    result = []
    while (at := text.find(surface, start)) >= 0:
        result.append(at)
        start = at + 1
    return result

def main():
    if (JOB / 'handoff-locks.json').exists():
        raise SystemExit('Frozen job: run a copy elsewhere to reproduce; do not overwrite.')
    inputs = read_json('inputs.json')
    choices = {r['item_id']: r for r in csv.DictReader((JOB / 'formation-renderings.tsv').open(encoding='utf-8'), delimiter='\t')}
    form_choices = {r['form_id']: r for r in csv.DictReader((JOB / 'formation-forms.tsv').open(encoding='utf-8'), delimiter='\t')}
    all_rows = []
    for filename, prefix in [('located.jsonl', 'L'), ('shorts.jsonl', 'S'), ('supplement.jsonl', 'N'), ('seal-gaps.jsonl', 'G')]:
        for n, row in enumerate(read_lines(filename), 1):
            all_rows.append(dict(ref=prefix + str(n), anchor=row['anchor'], file=filename, line=n,
                                 reading_decisions='formation-decisions.md',
                                 literal_surfaces=row.get('forms', [])))
    assert len({r['anchor'] for r in all_rows}) == len(all_rows) == 9194
    write_lines('use-trace.jsonl', all_rows)

    # Specific rows below were read and judged by P, not classified by this code.
    dispositions = {}
    def mark(item_suffix, rows, reason):
        for n in rows:
            dispositions[n, 'NOM-' + str(item_suffix).zfill(6)] = reason
    mark(75, [463,478,558,653,674,675,679,1226,1265,1279,1280,1281,1309,1358,1359,1457,1840,2621,2634],
         'exclude: 阵阵＋法力/法术/法宝的跨词界子串；不排同段别项')
    mark(75, [690], 'mixed: 首个阵法子串属于阵阵法力而排除，末个禁制阵法是真用法')
    mark(611, [1345,1368,1370,1371,1372,1562,2097,2098],
         'other-referent: 同译the second seal，非射神车封印；不挂611实体')
    mark(1192, [1959,2183,2226,2534],
         'exclude: 地名末字星＋阵法跨词界；最后一处接1294当地母阵，其余075所属阵')
    mark(1305, [214,2542], 'exclude: 日常成语多样，不是阵名；见handoff成语构式')
    mark(1305, [2533], 'internal-use: 第五花的八门，非五花八门整名；the eight gates of the fifth flower')
    mark(2239, [802,803], 'other-referent: 天水部落青光防阵；不是天门宗赠外阵，075色光描述')
    mark(2281, [2232,2236,2264,2267], 'exclude-and-route: 生死阵跨词界子串；1258 Life-and-Death Formation')
    mark(2466, [1296], 'exclude: 封界九十九阵内嵌子串，属830，不是FORM368')
    mark(3128, [435,1246], 'exclude: 一般修炼道路／轮回炼道念；不是1067喝名阵')
    mark(779, [1725,2228], 'figurative-use: 几乎/比拟雷域，保almost/as if，非826实体')

    index = []
    source_rows = read_lines('located.jsonl')
    for record in inputs['items'] + inputs['forms']:
        iid, surface = record['item_id'], record['zh_form']
        fid = record.get('form_id')
        for n, row in enumerate(source_rows, 1):
            if surface not in row['forms']:
                continue
            rule = dispositions.get((n, iid), 'lexical-use: 依逐项主选、forms、共享构式及阅读记录；不据命中推同一实体')
            index.append(dict(item_id=iid, form_id=fid, surface=surface,
                              ref='L'+str(n), anchor=row['anchor'], positions_zero_based=positions(row['text'], surface),
                              producer_disposition=rule,
                              english=(form_choices[fid]['english'] if fid else choices[iid]['main_english']),
                              application=(form_choices[fid]['application_boundary'] if fid else choices[iid]['n4_application'])))
    assert {r['item_id'] for r in index} == {r['item_id'] for r in inputs['items']}
    assert {r['form_id'] for r in index if r['form_id']} == set(form_choices)
    write_lines('surface-uses.jsonl', index)
    print(json.dumps(dict(read_anchors=len(all_rows), item_form_paragraph_entries=len(index),
                          note='Entries include explicitly excluded candidates and overlapping long/short surfaces.'), ensure_ascii=False))

if __name__ == '__main__':
    main()
