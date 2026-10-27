"""Read-only literary locator, derived from the original reading.py selection.
No acceptance inference and no writes. All windows are zero-based, stop-exclusive.
"""
import argparse, json, pathlib, re
ROOT=pathlib.Path('.')
OLD=ROOT/'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01'
d=json.loads((OLD/'input-selection.json').read_text(encoding='utf-8-sig'))
surfaces={i['item_id']:{i['zh_form']} for i in d['items']}
for f in d['forms']: surfaces[f['item_id']].add(f['zh_form'])
paras=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8')]
paras += [json.loads(l) for l in (ROOT/'build/manifests/paratext.jsonl').open(encoding='utf-8')]
paras += [{'paragraph_id':q['source_unit_id']+'#heading','zh_critical':q['heading_critical']} for q in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'))]
def ids(s): return {'NOM-'+i.zfill(6) for i in s.split(',')}
LOW=ids('2,158,238,260,261,510,608,778,815,819,852,854,925,1184,1260,1309,1449,1460,1485,1488,1499,1803,1850,1911,1934,1935,2122,2134,2144,2147,2172,2185,2201,2289,2298,2345,2461,2462,2467,2469,2616,2620,2621,2622,2629,2687,2694,2696,2840,2989,3049,3085,3087,3109,3110,3120,3216,3250')
MID=ids('156,256,406,486,495,677,684,721,798,818,824,827,850,882,891,987,992,998,1101,1106,1122,1153,1227,1229,1236,1344,1498,1552,1598,1599,1607,1812,1830,1855,1890,1901,1902,2186,2372,2860,3048')
HIGH=ids('293,307,392,404,447,463,472,512,563,571,617,630,732,733,744,747,758,777,789,845,851,865,879,942,984,1007,1023,1046,1080,1166,1180,1188,1237,1267,1273,1274,1325,1400,1444,1730,1874,1892,1923,2050,2206,2964,3035,3337')
def recall(ss): return [q for q in paras if any(s in q['zh_critical'] for s in ss)]
ALL=recall(set().union(*surfaces.values()))
gdone={q['paragraph_id'] for q in ALL[:1980]}
skipss=set().union(*(surfaces[i] for i in LOW|MID))
hp=[q for q in recall(set().union(*(surfaces[i] for i in HIGH))) if q['paragraph_id'] not in gdone and not any(s in q['zh_critical'] for s in skipss)]
p=argparse.ArgumentParser(); p.add_argument('mode');p.add_argument('start',type=int,nargs='?',default=0);p.add_argument('stop',type=int,nargs='?',default=100);p.add_argument('--extra',default='');p.add_argument('--anchor',default='');p.add_argument('--ids',default='');p.add_argument('--exclude-extra',default='');a=p.parse_args()
if a.mode=='high': pp=hp
elif a.mode=='extra':
    pp=recall(set(a.extra.split(',')))
    done_ids={x['paragraph_id'] for x in ALL}
    if a.exclude_extra: done_ids.update(x['paragraph_id'] for x in recall(set(a.exclude_extra.split(','))))
    if not a.ids: pp=[q for q in pp if q['paragraph_id'] not in done_ids]
elif a.mode=='context':
    pp=[]
    for z in a.anchor.split(','):
        m=re.fullmatch(r'(\d+):(\d+)-(\d+)',z); u,b,e=map(int,m.groups())
        pp += [q for q in paras if q['paragraph_id'].startswith(f'SU-{u:06d}-P') and b<=int(q['paragraph_id'].split('-P')[1])<=e]
elif a.mode=='evidence':
    for i in d['items']:
        if i['item_id'] in (ids(a.ids) if a.ids else HIGH):
            ident=i['item_id'];print(json.dumps({'item':i,'name':[x for x in d['name_analysis'] if x['item_id']==ident],'forms':[x for x in d['forms'] if x['item_id']==ident],'claims':[x for x in d['supported_chinese_claims'] if x['item_id']==ident]},ensure_ascii=False))
    raise SystemExit
else: raise ValueError(a.mode)
print('RECALL',len(pp),'WINDOW',a.start,a.stop)
for n,q in enumerate(pp[a.start:a.stop],a.start): print(n,q['paragraph_id'],q['zh_critical'])
