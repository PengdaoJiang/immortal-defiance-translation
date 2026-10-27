"""Print complete remaining paragraphs, applying declared lexical boundaries only."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
records = [json.loads(x) for x in (root/'recall.jsonl').read_text(encoding='utf-8').splitlines()]
done = set(json.loads((root/'read-progress.json').read_text(encoding='utf-8'))['full_paragraph_read_n'])
rules = json.loads((root/'scope_boundaries.json').read_text(encoding='utf-8'))
pending = []
excluded = []
for r in records:
    if r['n'] in done:
        continue
    candidates = []
    for i, surfaces in r['hits'].items():
        text = r['text']
        for longer in rules.get(i, []):
            text = text.replace(longer, '\0')
        if any(s in text for s in surfaces):
            candidates.append(i)
    if candidates:
        pending.append(r)
    else:
        excluded.append(r['n'])
print('UNREAD CANDIDATES', len(pending), 'BOUNDARY-ONLY EXCLUDED', len(excluded))
start, stop = map(int, sys.argv[1:])
for r in pending[start:stop]:
    print(f"[{r['n']} {r['anchor']} {','.join(i[4:] for i in r['hits'])}] {r['text']}")
