import json, hashlib, csv, re, sys
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
AY=ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'
CX=ROOT/'build/cli-construction/m3-organizations-additions-local-rework-20261007-cx/job-01'
DG=ROOT/'build/cli-construction/m3-two-small-final-producers-20261011-dg/job-02'
DD=ROOT/'build/cli-construction/m3-resumed-four-counters-20261011-dd/job-02'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p): return list(csv.DictReader(p.open(encoding='utf-8-sig',newline=''),delimiter='\t'))
def paras(): return [json.loads(l) for l in (AY/'build/inputs/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
INPUTS=[ROOT/'AGENTS.md',ROOT/'docs/workflow/nomenclature-research.md',ROOT/'data/nomenclature/schema.md',ROOT/'build/zh-critical.txt',AY/'build/inputs/paragraphs.jsonl',ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json',CX/'screening.md',CX/'payload-proposals.jsonl',CX/'use-addenda.tsv',DG/'candidate-dispositions.tsv',DD/'counter-review.md',DD/'item-opinions.md',DD/'source-checks.md']
for name in ['M3-organizations-additions-20261011-chinese-final','M3-organizations-additions-20261011-seven-final','M3-organizations-20261007-complete','M3-changzun-20261007-local-final','M3-cultural-20261011-complete']:
    INPUTS.append(ROOT/f'data/nomenclature/batches/attempts/{name}/adjudication.md')
for f in ['producer.md','use-review.md','use-map.tsv','use-decisions.tsv','choices.tsv','n2-sources.md','handoff-locks.json','build/inherited/producer.md','build/inherited/use-review.md','build/inherited/use-decisions.tsv','build/inherited/n2-sources.md']:
    INPUTS.append(AY/f)
for f in ['counter-review.md','item-opinions.tsv','group-opinions.md','source-checks.md','handoff-locks.json']:
    p=ROOT/'build/cli-construction/m3-organizations-counter-20261007-bm/job-01'/f
    if p.exists(): INPUTS.append(p)
EXPECTED={'zh-critical.txt':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0','paragraphs.jsonl':'4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD','m2-chinese-nomenclature-snapshot.json':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA','screening.md':'B6C071FEE59A31E446E21AD6CA34C7F8FF766061DF52EC9AF3B34145BC1B90EF','payload-proposals.jsonl':'6FD4E0E5B6001803F6893D018F3FBA6738103087140FDC16FF78D614599E9BD1','use-addenda.tsv':'D65F5FE65A7BE60473EFB5E770DEFC753DAFEA8D134B63DB096BBA662648963D','candidate-dispositions.tsv':'9AC99DE435C88D0FCADFDDAC17504AAFB0E66829CE1218F4D5496A9D89034B23'}
def lock():
    data=[]
    for p in INPUTS:
        h=sha(p)
        if p.name in EXPECTED: assert h==EXPECTED[p.name],str(p)
        data.append({'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':h,'bytes':p.stat().st_size})
    event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert event['type']=='thread.started'
    (JOB/'input-locks.json').write_text(json.dumps({'producer_task_id':event['thread_id'],'identity_event':event,'inputs':data},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Locked',len(data),'inputs; task',event['thread_id'])
def locate():
    names=['诛天教','灭魂门','天一道教','元奎派','四派联盟','四派','青木崖','青天门','天涯门','豸魔道','道法门','岳魂宗','遁行派','天门道','青云宗','世界宗','松云道','休生门','毒魔宗','禁魔宗','火噬族','火焰族','五行水族','塔族','仙族','吕家','刘家','李家','赵家','许家','孙家','千家','云家','公孙家','宋家','罗天长老团','朱雀圣族','朱雀一族','玄武一族','白虎族','白虎一族','白虎灵族','青龙族','青龙一族','封命族','破灭宗','掌尊会']
    out=[]
    for p in paras():
        for n in names:
            for m in re.finditer(re.escape(n),p['zh_critical']):
                out.append({'anchor':p['paragraph_id'],'surface':n,'start':m.start(),'end':m.end(),'paragraph_sha256':p['critical_sha256']})
    with (JOB/'surface-hits.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]),delimiter='\t');w.writeheader();w.writerows(out)
    from collections import Counter
    print(json.dumps(Counter(x['surface'] for x in out),ensure_ascii=False))
if __name__=='__main__':
    if sys.argv[1]=='lock':lock()
    elif sys.argv[1]=='locate':locate()
    elif sys.argv[1]=='payload':
        a=[json.loads(l) for l in (CX/'payload-proposals.jsonl').read_text(encoding='utf-8-sig').splitlines()]
        for p in a[int(sys.argv[2]):int(sys.argv[3])]:print(json.dumps(p,ensure_ascii=False))
    elif sys.argv[1]=='window':
        ps=paras(); idx={p['paragraph_id']:i for i,p in enumerate(ps)}; seen=set()
        for a in sys.argv[2].split(','):
            for i in range(max(0,idx[a]-int(sys.argv[3])),min(len(ps),idx[a]+int(sys.argv[3])+1)):
                if i not in seen: print(ps[i]['paragraph_id'],ps[i]['zh_critical']);seen.add(i)
    elif sys.argv[1]=='read':
        names=sys.argv[2].split(','); ps=paras()
        selected=[p for p in ps if any(n in p['zh_critical'] for n in names)]
        lo,hi=int(sys.argv[3]),int(sys.argv[4])
        for p in selected[lo:hi]: print(p['paragraph_id'],p['zh_critical'])
        print('RANGE',lo,hi,'TOTAL',len(selected))
    elif sys.argv[1]=='inherited':
        names=sys.argv[2].split(','); anchors={p['paragraph_id'] for p in paras() if any(n in p['zh_critical'] for n in names)}
        rr=[r for r in rows(AY/'use-map.tsv') if r['anchor'] in anchors]
        with (JOB/'inherited-use-map.tsv').open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rr[0]),delimiter='\t');w.writeheader();w.writerows(rr)
        print('Inherited references',len(rr),'of',len(anchors),'candidate paragraphs')
