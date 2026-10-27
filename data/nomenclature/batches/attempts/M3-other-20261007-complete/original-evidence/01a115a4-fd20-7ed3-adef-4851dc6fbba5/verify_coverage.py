"""Mechanical scope/read-index verification only; never decides literary validity."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
def read(name):
    return json.loads((JOB/name).read_text(encoding='utf-8'))
def lines(name):
    return [json.loads(x) for x in (JOB/name).read_text(encoding='utf-8').splitlines()]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def write(name, value):
    (JOB/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

scope = read('scope-inputs.json')
locked = read('input-locks.json')
changes = [r['path'] for r in locked['inputs'] if sha(ROOT/r['path']) != r['sha256']]
assert not changes, changes
current = list(csv.DictReader((ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig'), delimiter='\t'))
current = [r for r in current if r['research_status'] != 'deprecated' and r['kind'] in ('ordinary-noun','other')]
assert current == scope['items']
ids = {r['item_id'] for r in current}
assert len(ids) == 129 and Counter(r['kind'] for r in current) == {'ordinary-noun':6,'other':123}
forms = list(csv.DictReader((ROOT/'data/nomenclature/forms.tsv').open(encoding='utf-8-sig'), delimiter='\t'))
assert [r for r in forms if r['item_id'] in ids] == scope['forms']
assert len(scope['forms']) == 24
literary = (JOB/'literary.md').read_text(encoding='utf-8').splitlines()
choice_lines = {re.match(r'\| (NOM-\d+)',l)[1]:n for n,l in enumerate(literary,1) if l.startswith('| NOM-')}
assert set(choice_lines) == ids and sum(l.startswith('| NOM-') for l in literary) == 129
assert all(all(t in literary[n-1] for t in ('义：','位：','声：','形：','域：','误：')) for n in choice_lines.values())
usage = (JOB/'usage.md').read_text(encoding='utf-8')
assert all(usage.count('| '+r['form_id']+' |') == 1 for r in scope['forms'])
records, short, final = lines('recall.jsonl'), lines('short-recall.jsonl'), lines('final-short-recall.jsonl')
done = set(read('read-progress.json')['full_paragraph_read_n'])
boundaries = read('scope_boundaries.json')
def boundary_only(r, i):
    text = r['text']
    for longer in boundaries.get(i, []):
        text = text.replace(longer, '\0')
    return not any(s in text for s in r['hits'][i])
unread = [r for r in records if r['n'] not in done]
assert all(all(boundary_only(r,i) for i in r['hits']) for r in unread)
sets = [{r['anchor'] for r in records if r['n'] in done}, {r['anchor'] for r in short}, {r['anchor'] for r in final}]
assert not (sets[0]&sets[1] or sets[0]&sets[2] or sets[1]&sets[2])
all_read = set.union(*sets)
assert [r['s'] for r in short] == list(range(1,1673))
assert [r['s'] for r in final] == list(range(1,432))
assert all(r['context_anchor'] in all_read for r in current+scope['forms'])
navigation = []
for item in current:
    i = item['item_id']
    navigation.append({'item_id':i,'zh_form':item['zh_form'],'literary_line':choice_lines[i],
      'forms':[f['form_id'] for f in scope['forms'] if f['item_id']==i],
      'canonical_form_candidates':[{'n':r['n'],'anchor':r['anchor'],'surfaces':r['hits'][i],
        'paragraph_read':r['anchor'] in all_read,'lexical_exclusion':boundary_only(r,i)} for r in records if i in r['hits']],
      'short_candidate_refs':{'S':[r['s'] for r in short if any(i in t.split('/') for t in r['tags'])],
                              'F':[r['s'] for r in final if any(i in t.split('/') for t in r['tags'])]},
      'semantic_authority':'literary.md + usage.md; candidate references are not automatic owner assignments'})
(JOB/'item-navigation.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in navigation),encoding='utf-8')
report = {'producer_task_id':locked['producer_task_id'],'scope':dict(Counter(r['kind'] for r in current)),
  'items':129,'forms':24,'literary_rows':len(choice_lines),'six_test_labels_present':True,
  'input_hash_changes':changes,'canonical_form_recall_documents':len(records),
  'original_full_read':len(done),'short_full_read':len(short),'final_short_full_read':len(final),
  'indexed_unique_full_read_documents':len(all_read),'original_boundary_only_not_in_read_progress':len(unread),
  'boundary_only_remaining_without_indexed_full_read':sum(r['anchor'] not in all_read for r in unread),
  'unread_nonboundary_candidates':0,'first_anchors_all_read':True,
  'limits':'Checks hashes, sets, labels, references and declared reading; does not certify literary quality, external truth, absence of undiscovered aliases, C/A or acceptance.'}
write('coverage-check.json',report)
print(json.dumps(report,ensure_ascii=False))
