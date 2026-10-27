from pathlib import Path
import json, re, sys

ROOT = Path('.')
DISC = ROOT / 'data/nomenclature/discovery'
producer = (DISC / 'r1-20261004-social-institutions.producer.md').read_text('utf-8')
rows = [x for x in producer.splitlines() if x.startswith('| NOM-')]
selected = {re.search(r'NOM-\d+', x).group(): x for x in rows}
screens = [ROOT/'build/cli-construction/resume-m2-items-first-screening-20261003-a/job-01/screening.md', DISC/'r1-20261004-items-1101-2200-external-screening.producer.md', DISC/'r1-20261004-items-2201-3317-external-screening.producer.md']
anchors = {}
for f in screens:
    for line in f.read_text('utf-8').splitlines():
        m = re.match(r'\| (NOM-\d+) \|', line)
        if m and m[1] in selected:
            found = re.findall(r'SU-\d+(?:-P\d+|#heading)', line)
            if found and m[1] not in anchors:
                anchors[m[1]] = (found[0],line)
pars = {}
for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
    row = json.loads(line)
    pars[row['paragraph_id']] = row

if sys.argv[1] == 'items':
    ids = sys.argv[2:]
    if ids == ['positive']:
        ids = [x for x,r in selected.items() if '不追加' not in r]
    for item in ids:
        item = item if item.startswith('NOM-') else f'NOM-{int(item):06}'
        a, line = anchors.get(item, ('',''))
        print(selected.get(item,item), '\nSCREEN', line)
        if a in pars:
            print(a, pars[a]['zh_critical'])
elif sys.argv[1] == 'paras':
    for arg in sys.argv[2:]:
        # source-unit:paragraph-start:paragraph-end
        u,a,b=map(int,arg.split(':'))
        for n in range(a,b+1):
            k=f'SU-{u:06}-P{n:04}'
            if k in pars: print(k, pars[k]['zh_critical'])
elif sys.argv[1] == 'terms':
    for term in sys.argv[2:]:
        print('TERM',term)
        matches=[r for r in pars.values() if term in r['zh_critical']]
        print('matches',len(matches))
        for r in matches[:25]: print(r['paragraph_id'],r['zh_critical'])
