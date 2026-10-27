"""Supplemental heading/paratext navigation; writes only beside this script."""
import json,pathlib,re
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
OLD=ROOT/'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02'
seen={json.loads(l)['anchor'] for p in [OLD/'use-map.jsonl',JOB/'use-map.jsonl',JOB/'supplement-use-map.jsonl'] for l in p.read_text(encoding='utf-8').splitlines()}
pat=re.compile('兽|巨魔|蚊|麒麟|雷龙|火灵|蛙|蛤蟆|幽冥|小红|暗古神|阴灵|魂灵|众仙|诸仙|真仙|仙者|小仙|上仙|大仙|本仙|成仙|琉璃光|祖树|灵树|分树|蓝藤|青藤|紫藤|貂|怨魂|游荡之魂|古之神|神族|鬼灵|魂精|天外之灵|树魂|树灵|此藤|那藤|藤条|藤蔓|此虫|那虫|蛊虫|此蟒|那蟒|此狐|那狐|黑猿|仙族|遗族|选族|两魔|三魔|二魔')
out=[]
for l in (ROOT/'build/manifests/source-units.jsonl').read_text(encoding='utf-8').splitlines():
    r=json.loads(l);a=r['source_unit_id']+'#heading';t=r['heading_critical']
    if a not in seen and pat.search(t):out.append({'anchor':a,'text':t})
for l in (ROOT/'build/manifests/paratext.jsonl').read_text(encoding='utf-8').splitlines():
    r=json.loads(l);a=r['paragraph_id'];t=r['zh_critical']
    if a not in seen:out.append({'anchor':a,'text':t})
dest=JOB/'supplement-headings-paratext.jsonl'
if dest.exists():raise SystemExit('refuse overwrite')
dest.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out),encoding='utf-8')
print(len(out),sum(len(r['text']) for r in out))
