"""Read-only source selection; writes this job's evidence only, never corpus."""
from pathlib import Path
import hashlib
import json

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
WINDOWS = {
    1177: [(25, 34), (48, 52)], 1179: [(9, 14)],
    1183: [(10, 22), (29, 46)], 1184: [(1, 16)],
    1185: [(5, 10)], 1189: [(38, 46)],
    1197: [(34, 55)], 1198: [(13, 21)],
    1215: [(36, 46)], 1234: [(37, 49)], 1240: [(1, 4)],
    1252: [(52, 61)], 1253: [(1, 10)], 1267: [(43, 49)],
}

def collect():
    selected = []
    literal_hits = []
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as stream:
        for line in stream:
            row = json.loads(line)
            unit = int(row['source_unit_id'].split('-')[1])
            is_hit = '逆行者' in row['zh_critical']
            if is_hit:
                literal_hits.append(row['paragraph_id'])
            window = any(a <= row['ordinal'] <= b for a, b in WINDOWS.get(unit, []))
            if is_hit or window:
                selected.append({
                    'anchor': row['paragraph_id'], 'source_line': row['source_line'],
                    'text': row['zh_critical'], 'critical_sha256': row['critical_sha256'],
                    'literal_hit': is_hit, 'selected_window': window,
                })
    return selected, literal_hits

if __name__ == '__main__':
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen; do not rewrite'
    rows, hits = collect()
    for row in rows:
        assert hashlib.sha256(row['text'].encode('utf-8')).hexdigest().upper() == row['critical_sha256']
    (JOB / 'source-evidence.json').write_text(json.dumps({
        'source': 'build/manifests/paragraphs.jsonl',
        'windows': WINDOWS, 'literal_query': '逆行者', 'literal_hit_anchors': hits,
        'paragraphs': rows,
        'limit': 'Exact literal recall plus listed local windows, not an exhaustive object history.',
    }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'paragraphs': len(rows), 'literal_hits': len(hits)}, ensure_ascii=False))
