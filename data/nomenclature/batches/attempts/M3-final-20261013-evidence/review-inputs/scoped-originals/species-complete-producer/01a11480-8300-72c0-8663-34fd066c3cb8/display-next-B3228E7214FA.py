"""Display whole unread navigation paragraphs. This records no reading judgment."""
import json, pathlib, sys

job = pathlib.Path(__file__).resolve().parent
rows = [json.loads(x) for x in (job/'inputs/lexical-hits.jsonl').read_text(encoding='utf-8').splitlines()]
seen = {json.loads(x)['anchor'] for x in (job/'use-map.jsonl').read_text(encoding='utf-8').splitlines()}
start = int(sys.argv[1]) if len(sys.argv)>1 else 0
char_budget = int(sys.argv[2]) if len(sys.argv)>2 else 5800
used = 0
for index in range(start, len(rows)):
    row = rows[index]
    if row['anchor'] in seen:
        continue
    if used and used+len(row['text'])>char_budget:
        print('NEXT_INDEX', index)
        break
    print(index, row['anchor'], '/'.join(sorted({f for fs in row['matches'].values() for f in fs})), row['text'])
    used += len(row['text'])
else:
    print('END_OF_LITERAL_NAVIGATION')
