from pathlib import Path
import hashlib, csv
root = Path('.')
paths = ['data/nomenclature/items.tsv', 'build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv', 'build/translation-preparation/tp4-v2/materials-v2.json', 'docs/research/translation-preparation/tp4-materials-v2.md', 'docs/research/translation-preparation/tp4-outcome-v2-20261003.md']
for path in paths:
    raw = (root / path).read_bytes()
    print(path, hashlib.sha256(raw).hexdigest().upper())
    if path.endswith('.tsv'):
        print('rows', len(list(csv.DictReader(raw.decode('utf-8').splitlines(), delimiter='\t'))))
s = (root / 'scripts/novel_pipeline.py').read_text(encoding='utf-8').splitlines()
for a,b in [(6530,6566),(6080,6117),(15939,15952)]:
    print('\n'.join(f'{i+1}: {s[i]}' for i in range(a-1,b)))
