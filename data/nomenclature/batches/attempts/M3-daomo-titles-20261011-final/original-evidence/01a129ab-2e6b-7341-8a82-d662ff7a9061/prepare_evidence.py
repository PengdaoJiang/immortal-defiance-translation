"""Read-only extraction from pipeline manifests; writes only this job's evidence."""
import hashlib
import json
import pathlib
import re

JOB = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path('.')

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def main():
    for rel, expected in {
        'build/zh-critical.txt': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
        'build/manifests/paragraphs.jsonl': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
    }.items():
        assert sha((ROOT / rel).read_bytes()) == expected, rel
    ps = [json.loads(s) for s in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8')]
    direct = re.compile(r'道魔宗(?:宗主|主|天尊老祖|老祖|的老祖|宗族|天族老祖|天尊老者)')
    local_units = {1848, 1850, 1853, 1854, *range(1880,1885), 1889, 1892, 1893, *range(1900,1915)}
    candidates = []
    for p in ps:
        u = int(p['source_unit_id'][3:])
        t = p['zh_critical']
        if direct.search(t) or (u in local_units and re.search(r'宗主|老祖|本宗|绿魔宗', t)):
            candidates.append(p)
    selected = {p['paragraph_id'] for p in candidates}
    explicit_windows = {1848:(32,36), 1850:(4,8), 1853:(29,38), 1880:(49,60),
                        1881:(24,29), 1882:(6,23), 1883:(25,33), 1884:(22,32),
                        1900:(17,32), 1905:(42,54), 1906:(1,54), 1907:(47,57),
                        1909:(1,15), 1910:(20,27), 1911:(28,55), 1912:(1,44),
                        1913:(1,16)}
    for p in ps:
        u = int(p['source_unit_id'][3:])
        if u in explicit_windows and explicit_windows[u][0] <= p['ordinal'] <= explicit_windows[u][1]:
            selected.add(p['paragraph_id'])
    for p in ps:
        u = int(p['source_unit_id'][3:])
        if (u == 1850 and 44 <= p['ordinal'] <= 63) or (u == 1853 and 20 <= p['ordinal'] <= 28) or (u == 1910 and 30 <= p['ordinal'] <= 33):
            selected.add(p['paragraph_id'])
    rows = [dict(p, extraction_purpose='candidate' if p in candidates else 'continuous-context') for p in ps if p['paragraph_id'] in selected]
    out = JOB / 'source-windows.jsonl'
    assert not (JOB / 'handoff-locks.json').exists(), 'frozen'
    out.write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in rows),encoding='utf-8',newline='\n')
    headings = [json.loads(s) for s in (ROOT / 'build/manifests/source-units.jsonl').open(encoding='utf-8') if '道魔' in s]
    (JOB / 'source-headings.json').write_text(json.dumps(headings,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'candidate_paragraphs':len(candidates),'extracted_paragraphs':len(rows),'characters':sum(len(p['zh_critical']) for p in rows),'note':'Extraction is not a literary reading claim.'},ensure_ascii=False))
    for i in range(0,len(rows),60):
        print(i,min(i+60,len(rows)),rows[i]['paragraph_id'],rows[min(i+59,len(rows)-1)]['paragraph_id'])

if __name__ == '__main__':
    main()
