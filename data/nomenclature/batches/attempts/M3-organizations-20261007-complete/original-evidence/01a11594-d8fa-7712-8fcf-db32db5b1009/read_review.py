import sys, json, hashlib, csv
from pathlib import Path
P=Path('./build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01')
J=Path(__file__).resolve().parent
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
if sys.argv[1]=='read':
    p=P/sys.argv[2]; a=int(sys.argv[3]); b=int(sys.argv[4]); lines=p.read_text(encoding='utf-8-sig').splitlines()
    print(f'{sys.argv[2]} lines {a}-{min(b,len(lines))} of {len(lines)}')
    for n in range(a-1,min(b,len(lines))): print(f'{n+1}: {lines[n]}')
elif sys.argv[1]=='plan':
    for name in sys.argv[2:]:
        lines=(P/name).read_text(encoding='utf-8-sig').splitlines(); start=1; count=0; chunks=[]
        for i,line in enumerate(lines,1):
            if count+len(line)>6500 and count: chunks.append([start,i-1,count]); start=i; count=0
            count+=len(line)+1
        chunks.append([start,len(lines),count]); print(name, chunks)
elif sys.argv[1]=='inspect':
    d=json.loads((P/'handoff-locks.json').read_text()); print(json.dumps(d,ensure_ascii=False,indent=2))
elif sys.argv[1]=='verify':
    d=json.loads((P/'handoff-locks.json').read_text()); results=[]
    for group in ('inputs','artifacts'):
        for row in d[group]:
            p=P/row['path']; got=h(p); results.append(dict(group=group,path=row['path'],expected=row['sha256'],actual=got,match=got==row['sha256']))
    given={'handoff.md':'9DF851EB73F5F78C2283EFF3BB77B82D920C97F01918EA2AB0A47140073327E8','producer.md':'81072DA9948F150FD00C39D6E11B6745AB5DFF88DFE95E61FFE2C9573A01A372','use-review.md':'29E34003094A4E31973C931D06D82177BEA401913D250ECAE98BE63E5DA8C104','choices.tsv':'0209DC30141F53A69EB5A5B9D0554567FF85C5452C5B43E2967ED289F1218CC5','use-map.tsv':'5010FAB9AFB5C1B572169E00D0C032F84D4FF0318D25CD755206CCB579505925'}
    given['handoff-locks.json']=given.pop('handoff.md')
    for name,expected in given.items(): results.append(dict(group='dispatch',path=name,expected=expected,actual=h(P/name),match=h(P/name)==expected))
    identity=json.loads((J/'stdout.jsonl').open(encoding='utf-8').readline()); assert identity['type']=='thread.started'
    out=dict(identity=identity,producer_task_id=d['task_id'],results=results,all_match=all(r['match'] for r in results))
    (J/'input-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(identity=identity,checks=len(results),all_match=out['all_match'],failed=[r for r in results if not r['match']]),ensure_ascii=False))
elif sys.argv[1]=='context':
    specs=[]
    for arg in sys.argv[2:]:
        u,ran=arg.split(':'); a,b=map(int,ran.split('-')); specs.append((f'SU-{int(u):06}',a,b))
    lines=[]
    for raw in (P/'build/inputs/paragraphs.jsonl').open(encoding='utf-8'):
        d=json.loads(raw)
        if any(d['source_unit_id']==u and a<=d['ordinal']<=b for u,a,b in specs): lines.append(d['paragraph_id']+' '+d['zh_critical'])
    txt='\n'.join(lines)+'\n'
    print(txt)
    with (J/'source-context.txt').open('a',encoding='utf-8') as f: f.write('\n### '+','.join(sys.argv[2:])+'\n'+txt)
elif sys.argv[1]=='findtext':
    import re
    pattern=sys.argv[2]; a=int(sys.argv[3]); b=int(sys.argv[4])
    for raw in (P/'build/inputs/paragraphs.jsonl').open(encoding='utf-8'):
        d=json.loads(raw); u=int(d['source_unit_id'][3:])
        if a<=u<=b and re.search(pattern,d['zh_critical']): print(d['paragraph_id'],d['zh_critical'])
elif sys.argv[1]=='choices':
    rows=list(csv.DictReader((P/'choices.tsv').open(encoding='utf-8-sig',newline=''),delimiter='\t'))
    a=int(sys.argv[2]); b=int(sys.argv[3])
    for i,row in enumerate(rows[a-1:b],a): print(i,row['item_id'],row['zh_form'],row['explicit_selected_name_and_variants'],row['literary_judgment_ref'])
