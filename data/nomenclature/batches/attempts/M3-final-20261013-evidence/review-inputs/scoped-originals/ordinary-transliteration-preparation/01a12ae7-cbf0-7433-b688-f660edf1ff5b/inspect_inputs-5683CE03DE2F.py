"""Read-only inspection of the two dispatched frozen preparations."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path('.')
UPSTREAM = ROOT / 'build/cli-construction/m3-four-owner-representation-preparations-20261011-ey'
OUT = Path(__file__).resolve().parent

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def jsonl(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s]

def scope():
    rows = []
    for job, name in [('job-01', 'owner-carriers.jsonl'), ('job-04', 'item-representations.jsonl')]:
        base = UPSTREAM / job / 'build'
        evidence = {e['item_id']: e for e in jsonl(base/'evidence/items.jsonl')} if job == 'job-01' else {}
        for line, carrier in enumerate(jsonl(base/name), 1):
            table = carrier['termbase_row'] if job == 'job-01' else carrier['carrier_values']
            if table['pinyin']:
                continue
            item = carrier['item_id']
            e = evidence[item] if job == 'job-01' else carrier
            chinese = e['current_Chinese_fields'] if job == 'job-01' else e['current_item_unchanged']
            anchor = e['source_anchor']
            if job == 'job-01':
                text = anchor['text']
                text_hash = anchor['sha256_utf8']
                p_text = e['effective_P_full_item_texts']
                provenance = carrier['provenance']
            else:
                text = anchor['critical_text']
                text_hash = anchor['critical_text_sha256']
                p_text = [e['P_after_record']['text']]
                provenance = {'P': e['P_after_record']['source'], 'A': e['effective_A']}
            rows.append(dict(
                source_job=job, local_owner_key=carrier['local_owner_key'], item_id=item,
                zh=chinese['zh_form'], kind=chinese['kind'], before='',
                context_anchor=chinese['context_anchor'], Chinese_notes=chinese['notes'],
                source_text=text, source_text_sha256=text_hash, P_text=p_text,
                provenance=provenance, carrier_path=(base/name).relative_to(ROOT).as_posix(),
                carrier_line=line, evidence=e, carrier=carrier,
            ))
    assert len(rows) == 626
    assert sum(r['source_job'] == 'job-01' for r in rows) == 343
    assert len({r['item_id'] for r in rows}) == 626
    return rows

def main():
    rows = scope()
    mode = sys.argv[1] if len(sys.argv) > 1 else 'list'
    if mode == 'locks':
        for job in ('job-01', 'job-04'):
            base = UPSTREAM/job/'build'
            locks = json.loads((base/'output-locks.json').read_text(encoding='utf-8-sig'))
            bad = [f['path'] for f in locks['files'] if sha(base/f['path']) != f['sha256']]
            print(job, 'frozen files', len(locks['files']), 'mismatches', bad)
            assert not bad
        return
    if mode == 'detail':
        ids = set(sys.argv[2:])
        for r in rows:
            if r['item_id'] in ids or r['item_id'].split('-')[1].lstrip('0') in ids:
                print(json.dumps({k:v for k,v in r.items() if k not in ('evidence','carrier')}, ensure_ascii=False, indent=2))
                if r['source_job'] == 'job-01':
                    for key in ('candidate_NAME_rows_as_locked','effective_Chinese_notes_adjudication','effective_NAME_successor','current_after_P_row_if_explicit'):
                        if r['evidence'][key]:print(key, json.dumps(r['evidence'][key],ensure_ascii=False))
        return
    from pypinyin import lazy_pinyin, Style
    start, stop = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1,626)
    for n, r in enumerate(rows,1):
        if start <= n <= stop:
            suggestion = ' '.join(lazy_pinyin(r['zh'],style=Style.NORMAL)).replace('v','ü')
            print(f"{n}|{r['item_id']}|{r['zh']}|{suggestion}|{r['kind']}|{r['context_anchor']}")
            if mode == 'sense':
                print(r['Chinese_notes'])
            elif mode == 'reading-sense':
                note = r['Chinese_notes']
                print(note.split('；义界：')[0].split('；完整适用与裁差：')[0])

if __name__ == '__main__':
    main()
