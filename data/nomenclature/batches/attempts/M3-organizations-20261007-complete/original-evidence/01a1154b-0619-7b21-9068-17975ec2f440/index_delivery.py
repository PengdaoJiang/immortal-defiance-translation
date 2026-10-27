"""Index saved literary decisions. No naming, referent, or acceptance inference."""
import csv, hashlib, json, pathlib, re
from collections import defaultdict

P = pathlib.Path(__file__).resolve().parent
if (P/'handoff-locks.json').exists():
    raise SystemExit('Frozen delivery: reproduce in an unfrozen copy, never rewrite this job.')
OLD = '01a1146c-1b1a-7370-b96d-711e435754fe'
NEW = '01a1154b-0619-7b21-9068-17975ec2f440'

def table(path):
    with (P/path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def write(path, columns, rows):
    with (P/path).open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(columns)
        w.writerows(rows)

items = {r['item_id']: r for r in table('build/inputs/items.tsv')}
assert len(items) == 211
navigation = [json.loads(line) for line in (P/'build/inputs/m3-active-index.jsonl').read_text(encoding='utf-8-sig').splitlines()]
assert {r['item_id'] for r in navigation if r['current_kind'] == 'organization'} == set(items)
selections = {}
for path, task in [('build/inherited/producer.md', OLD), ('producer.md', NEW)]:
    for line_no, line in enumerate((P/path).read_text(encoding='utf-8').splitlines(), 1):
        if re.match(r'\|\s*NOM-\d+', line):
            heading = line.split('|')[1].strip()
        else:
            m = re.search(r'\*\*(NOM-\d+[^*]+?→[^*]+)\*\*', line)
            if not m:
                continue
            heading = m[1]
        item = re.search(r'NOM-\d+', heading)[0]
        assert item not in selections, (item, path, line_no)
        selections[item] = (heading, f'{path}:{line_no}', task)
assert set(selections) == set(items), (set(items)-set(selections), set(selections)-set(items))
groups = json.loads((P/'build/inputs/selected-dispositions.json').read_text(encoding='utf-8'))['dispositions']
rows = []
for item, r in sorted(items.items()):
    heading, ref, task = selections[item]
    group_ids = '|'.join(g['group_id'] for g in groups if item in g.get('item_ids', []))
    rows.append([item, r['zh_form'], heading, ref, task, NEW, group_ids,
                 'build/inputs/items.tsv; forms.tsv; name-analysis.tsv; chinese-origins.tsv (by item_id); selected-dispositions.json (listed groups); sources.tsv',
                 ref+' + build/inherited/n2-sources.md + n2-sources.md; scope and shared-head limits in producer.md'])
write('choices.tsv', ['item_id', 'zh_form', 'explicit_selected_name_and_variants', 'literary_judgment_ref',
                     'original_choice_task_id', 'effective_whole_producer_task_id', 'm2_related_group_ids',
                     'chinese_evidence_relation', 'english_evidence_relation'], rows)

# Batch selectors and their saved literary references, not inferred decisions.
initial_ranges = []
for path, review, task in [('build/inherited/use-decisions.tsv', 'build/inherited/use-review.md', OLD),
                           ('use-decisions.tsv', 'use-review.md', NEW)]:
    for n, r in enumerate(table(path), 2):
        m = re.fullmatch(r'candidate-paragraphs:(\d+)-(\d+)@initial10243-index', r['anchor_or_set'])
        if m:
            initial_ranges.append((int(m[1]), int(m[2]), f'{path}:{n}', review, task))
initial_ranges.sort()
assert initial_ranges[0][0] == 2 and initial_ranges[-1][1] == 10243
assert all(a[1]+1 == b[0] for a, b in zip(initial_ranges, initial_ranges[1:]))
supp_ranges = []
review_lines = (P/'use-review.md').read_text(encoding='utf-8').splitlines()
for n, line in enumerate(review_lines, 1):
    m = re.match(r'## 补读([A-V])：S(\d+)—S(\d+)', line)
    if m:
        supp_ranges.append((int(m[2]), int(m[3]), f'use-review.md:{n}'))
    if line.startswith('## 定向补读：'):
        targeted_ref = f'use-review.md:{n}'
supp_ranges.sort()
assert len(supp_ranges) == 22 and supp_ranges[0][0] == 1 and supp_ranges[-1][1] == 3304
assert all(a[1]+1 == b[0] for a, b in zip(supp_ranges, supp_ranges[1:]))
anchors = {}
hits = defaultdict(lambda: defaultdict(list))
candidate_ids = defaultdict(set)
sources = [('build/inherited/use-candidates.tsv', 'candidate_paragraph_number', 'candidate_item_ids', 'I'),
           ('supplement-candidates.tsv', 'supplement_paragraph', 'candidate_items', 'S'),
           ('targeted-candidates.tsv', 'targeted_paragraph', 'candidate_items', 'T')]
hit_counts = {}
texts = {}
for path in ['build/inputs/paragraphs.jsonl', 'build/inputs/source-units.jsonl']:
    for line in (P/path).read_text(encoding='utf-8-sig').splitlines():
        r = json.loads(line)
        texts[r.get('paragraph_id', r['source_unit_id']+'#heading')] = r.get('zh_critical', r.get('heading_critical'))
for path, number_key, ids_key, family in sources:
    rr = table(path)
    hit_counts[path] = len(rr)
    for line_no, r in enumerate(rr, 2):
        anchor = r['anchor']
        surface = r.get('surface', r.get('matched_text'))
        assert texts[anchor][int(r['start']):int(r['end'])] == surface, (path, line_no, anchor)
        assert set(r[ids_key].split('|')) <= set(items), (path, line_no)
        hits[anchor][path].append(line_no)
        candidate_ids[anchor].update(r[ids_key].split('|'))
        if r[number_key]:
            number = int(r[number_key])
            if anchor in anchors:
                assert anchors[anchor] == (family, number)
            else:
                anchors[anchor] = (family, number)
assert len(anchors) == 10243+3304+131
assert set(hits) == set(anchors)
for family, limit in [('I', 10243), ('S', 3304), ('T', 131)]:
    assert {n for f, n in anchors.values() if f == family} == set(range(1, limit+1))
rows = []
for anchor, (family, number) in sorted(anchors.items()):
    if family == 'I':
        if number == 1:
            n = next(n for n, r in enumerate(table('build/inherited/use-decisions.tsv'), 2)
                     if r['anchor_or_set'] == 'SU-000001-P0007')
            ref = f'build/inherited/use-decisions.tsv:{n}; build/inherited/use-review.md:first batch (direction/home exclusion)'
            task = OLD
        else:
            matched = [r for r in initial_ranges if r[0] <= number <= r[1]]
            assert len(matched) == 1
            _, _, decision_ref, review, task = matched[0]
            ref = decision_ref+'; '+review+' (the batch named by that selector)'
    elif family == 'S':
        ref = next(ref for a, b, ref in supp_ranges if a <= number <= b)
        task = NEW
    else:
        ref, task = targeted_ref, NEW
    if 'targeted-candidates.tsv' in hits[anchor] and family != 'T':
        ref += '; '+targeted_ref+' (already-read exact-form overlay)'
    raw_refs = '; '.join(path+':'+str(min(ns))+'-'+str(max(ns)) for path, ns in hits[anchor].items())
    rows.append([anchor, family+str(number), task, NEW, '|'.join(sorted(candidate_ids[anchor])), raw_refs, ref,
                 'Apply the linked literary batch, per-anchor decisions, and producer.md conditions; candidate IDs are not referent assignments.'])
write('use-map.tsv', ['anchor', 'reading_index', 'chinese_reading_task_id', 'effective_whole_producer_task_id',
                     'navigation_candidate_ids_only', 'candidate_token_refs', 'literary_judgment_refs', 'consumption_rule'], rows)

locks = json.loads((P/'input-locks.json').read_text(encoding='utf-8'))
lock_results = []
for r in locks['inputs']:
    digest = hashlib.sha256((P/r['path']).read_bytes()).hexdigest().upper()
    assert digest == r['sha256'], r['path']
    source = r.get('inherited_from', r.get('source_path'))
    assert source and hashlib.sha256(pathlib.Path(source).read_bytes()).hexdigest().upper() == digest, source
    lock_results.append({'path': r['path'], 'sha256': digest, 'original_bytes_equal': True})
qa = {'task_id': NEW, 'choices': len(selections),
      'original_choices': dict((task, sum(v[2] == task for v in selections.values())) for task in [OLD, NEW]),
      'initial_paragraphs': 10243, 'inherited_chinese_paragraphs': 8152, 'new_initial_paragraphs': 2091,
      'new_supplement_paragraphs': 3304, 'new_targeted_paragraphs': 131, 'mapped_unique_paragraphs_and_headings': len(rows),
      'active_navigation_set_equal': True, 'all_candidate_offsets_equal_fixed_chinese': True,
      'candidate_token_rows_by_file': hit_counts, 'input_lock_verification': lock_results,
      'limits': 'Mechanical identity/range/link checks only. No automated literary, actual-use-count, or acceptance conclusion.'}
(P/'build/index-qa.json').write_text(json.dumps(qa, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps({k: v for k, v in qa.items() if k != 'input_lock_verification'}, ensure_ascii=False))
