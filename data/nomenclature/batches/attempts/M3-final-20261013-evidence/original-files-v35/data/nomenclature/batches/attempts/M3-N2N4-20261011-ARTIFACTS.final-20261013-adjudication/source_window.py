from review_reader import ROOT,JOB,read,emit
import json,hashlib
windows={786:(55,64),1276:(21,31),772:(31,37),780:(67,77),279:(58,58)}
rows=[]
for line in read('build/manifests/paragraphs.jsonl').splitlines():
    x=json.loads(line);n=int(x['source_unit_id'].split('-')[1]);o=x['ordinal']
    if n in windows and windows[n][0]<=o<=windows[n][1]: rows.append(x)
b=(ROOT/'build/zh-critical.txt').read_bytes()
print('CRITICAL',hashlib.sha256(b).hexdigest().upper())
for x in rows:
    assert hashlib.sha256(x['zh_critical'].encode()).hexdigest().upper()==x['critical_sha256']
    assert x['zh_critical'].encode() in b
    print(x['paragraph_id'],x['zh_critical'])
(JOB/'source-window-evidence.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('COUNT',len(rows))
