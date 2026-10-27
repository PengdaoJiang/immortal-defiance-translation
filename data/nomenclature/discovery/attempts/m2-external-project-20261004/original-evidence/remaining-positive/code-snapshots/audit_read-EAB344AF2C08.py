from pathlib import Path
import csv, hashlib, json, re, sys

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/resume-m2-items-first-screening-20261003-a/job-01/screening.md'
S=P.read_text(encoding='utf-8-sig')
rows=[]
for line in S.splitlines():
    if re.match(r'^\| NOM-\d{6} \|',line):
        cells=[x.strip() for x in line.strip('|').split('|')]
        if re.match(r'R(0[5-9]|1[0-9]|20) /',cells[3]): rows.append(cells)
ids={r[0] for r in rows}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
if sys.argv[1]=='sources':
    lo,hi=map(int,sys.argv[2:])
    for line in S.splitlines():
        m=re.match(r'^\| (NOM-\d{6}) / R(\d+)',line)
        if m and lo<=int(m[2])<=hi:print(line)
elif sys.argv[1]=='history':
    lo,hi=map(int,sys.argv[2:])
    wanted={r[0] for r in rows if lo<=int(r[3][1:3])<=hi}
    for line in S.splitlines():
        if not line.startswith('| data/nomenclature/batches/'):continue
        path=line.split('|')[1].split('<br>')[0].strip()
        owners=set(re.findall(r'NOM-\d{6}',line))&wanted
        if not owners:continue
        p=ROOT/path;c=ROOT/path.replace('.producer.json','.counter-review.json');a=ROOT/path.replace('.producer.json','.adjudication.json')
        pd=json.loads(p.read_text(encoding='utf-8-sig'));cd=json.loads(c.read_text(encoding='utf-8-sig'))
        ad=json.loads(a.read_text(encoding='utf-8-sig')) if a.exists() else {}
        print('\n',p.name,'P',sha(p),'C',sha(c),'A',sha(a) if a.exists() else 'absent','C->P',cd['producer_output_sha256']==sha(p),'A->C',ad.get('review_output_sha256')==sha(c))
        for i in pd['item_records']:
            if i['item_id'] in owners:
                cr=next(x for x in cd['item_reviews'] if x['item_id']==i['item_id'])
                print(i['item_id'],'UPSTREAM',i['upstream_or_no_source'],'C',cr['counter_reading'],'LIMIT',cr['remaining_uncertainty'])
elif sys.argv[1]=='notes':
    wanted={'NOM-'+x.zfill(6) for x in sys.argv[2:]}
    with (ROOT/'build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            if r['item_id'] in wanted:print(r['item_id'],r['zh_form'],r['context_anchor'],r['notes'])
elif sys.argv[1]=='windows':
    windows={}
    for spec in sys.argv[2:]:
        unit,ps=spec.split(':')
        for part in ps.split(','):
            ends=list(map(int,part.split('-')));a=ends[0];b=ends[-1]
            for n in range(a,b+1): windows[f'SU-{int(unit):06}-P{n:04}']=True
    got=[]
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
        r=json.loads(line)
        if r['paragraph_id'] in windows:
            print(r['paragraph_id'],r['critical_sha256'],r['zh_critical']);got.append(r)
    with (JOB/'read-windows.jsonl').open('a',encoding='utf-8',newline='\n') as f:
        for r in got:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    assert {r['paragraph_id'] for r in got}==set(windows)
elif sys.argv[1]=='counts':
    from collections import Counter
    print(len(rows),len(ids),dict(Counter(r[3] for r in rows)))
