"""Read-only, bounded navigation of inherited inputs and B571; no formal writes."""
import json, pathlib, sys, re
ROOT=pathlib.Path('.')
OLD=ROOT/'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02'
DATA=json.loads((OLD/'scope-inputs.json').read_text(encoding='utf-8'))
GROUPS={
'ancestors':'315,456,467,474,598,929,1125,1323,1332,1634,1660,1688,1948,2262,2406,2704,2985,3160,3161,3164,3259,3282',
'completed106':'767,790,1093,2376,2377,2378,2380,2382,2384,2385,2734,806,809,862,870,1143,2419,2511,2512,2516,2519,2571,2705,2706,23,127,365,432,442,484,622,2280,2288,2304,740,773,888,1118,1119,1710,2321,2408,2441,2583,2708,2984,3305,3313,1846,2522,2670,2759,31,44,384,481,1218,1219,1657,1816,1839,1876,1932,2123,2458,2581,2857,2869,3014,3050,3099,3221,3287,3291,40,259,802,1196,1370,1426,1445,1458,1466,1568,1616,861,2452,2453,2471,2556,2712,2718,2733,3034,3044,3069,3165,3166,3170,3171,3178,3202,3207,3019,3268,3336'
}
GROUPS['completed128']=GROUPS['completed106']+','+GROUPS['ancestors']
GROUPS['high']='537,711,905,927,940,941,1018,1024,1063,1234,1243,1252,1253,1272,1275,1346,1379,1380,1381,1383,1384,1385,1386,1398,1401,1403,1404,1410,1412,1415,1416,1419,1459,1474,1497,1521,2430,2442,2671,2692,2741,2747,3009'
GROUPS['completed171']=GROUPS['completed128']+','+GROUPS['high']
def ids(s): return {f'NOM-{int(n):06d}' for n in GROUPS.get(s,s).split(',')}
def paragraphs():
    for l in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
        p=json.loads(l);yield p['paragraph_id'],p['zh_critical']
mode=sys.argv[1]
if mode=='items':
    selected=ids(sys.argv[2])
    for x in DATA['items']:
        if x['item_id'] not in selected:continue
        print(x['item_id'],x['zh_form'],x['kind'],x['context_anchor'],x['notes'])
        for k in ['forms','name_analyses','supported_chinese_origins']:
            for row in DATA[k]:
                if row['item_id']!=x['item_id']:continue
                if k=='forms':print('FORM',row['zh_form'],row['context_anchor'],row['relation_type'],row['notes'])
                elif k=='name_analyses':print('NAME',json.dumps({a:b for a,b in row.items() if a not in ['item_id','status','review_receipt_id']},ensure_ascii=False))
                else: print('CLAIM',row['claim_id'],row['source_id'],row['claim_text'],row['locator'],row['evidence_excerpt_or_fact'],row['notes'])
    for g in DATA['screening']:
        if selected.intersection(g.get('item_ids',[])) or any('item:'+x in g.get('input_ids',[]) for x in selected):
            print('SCREEN',g['group_id'],g['mode'],g['rationale'],g['limits'],'required',g['required_claim_ids'])
elif mode in ('read','distinct'):
    selected=ids(sys.argv[2]);found=[]
    excluded=ids(sys.argv[5]) if mode=='distinct' else set()
    raw_seen=0
    for line in (OLD/'recall-paragraphs.jsonl').open(encoding='utf-8'):
        p=json.loads(line)
        if any(selected.intersection(v) for v in p['matches'].values()):
            raw_seen+=1
            if mode=='distinct' and (raw_seen<=int(sys.argv[6]) or any(excluded.intersection(v) for v in p['matches'].values())):continue
            found.append((p['anchor'],p['text']))
    start,end=int(sys.argv[3]),int(sys.argv[4]);print('COUNT',len(found),'DISPLAY',start,min(end,len(found)))
    for n,(a,t) in enumerate(found[start:end],start): print(n,a,t)
elif mode=='extra':
    selected=ids(sys.argv[2]);surfaces={x['zh_form'] for k in ['items','forms'] for x in DATA[k] if x['item_id'] in selected}
    found=[(a,t) for a,t in paragraphs() if re.search(sys.argv[3],t) and not any(s in t for s in surfaces)]
    start,end=int(sys.argv[4]),int(sys.argv[5]);print('COUNT',len(found),'DISPLAY',start,min(end,len(found)))
    for n,(a,t) in enumerate(found[start:end],start): print(n,a,t)
elif mode=='finalextra':
    surfaces={x['zh_form'] for k in ['items','forms'] for x in DATA[k]}
    prior=re.compile('尊者|仙尊|封尊|封界至尊|道一|武封|八极|双子|久帝|九帝|赤峰|海子|竹林|冥道|孤崖|孤涯|东临|雪雨|子奀|古道|极古|航涛|虚神|玄尊|宋尊|古主|圣皇祖|姜道友')
    found=[(a,t) for a,t in paragraphs() if re.search('七彩|尊阳',t) and not prior.search(t) and not any(s in t for s in surfaces)]
    start,end=int(sys.argv[2]),int(sys.argv[3]);print('COUNT',len(found),'DISPLAY',start,min(end,len(found)))
    for n,(a,t) in enumerate(found[start:end],start):print(n,a,t)
elif mode=='context':
    ranges=[]
    for arg in sys.argv[2].split(','):
        c,s,e=map(int,arg.split(':'));ranges.append((c,s,e))
    for a,t in paragraphs():
        c,n=int(a[3:9]),int(a[-4:])
        if any(c==cc and s<=n<=e for cc,s,e in ranges):print(a,t)
elif mode=='headings':
    pat=re.compile(sys.argv[2])
    for file in ['source-units.jsonl','paratext.jsonl','volumes.jsonl']:
        path=ROOT/'build/manifests'/file
        if not path.exists():continue
        for line in path.open(encoding='utf-8-sig'):
            p=json.loads(line)
            if pat.search(json.dumps(p,ensure_ascii=False)):print(file,json.dumps(p,ensure_ascii=False))
