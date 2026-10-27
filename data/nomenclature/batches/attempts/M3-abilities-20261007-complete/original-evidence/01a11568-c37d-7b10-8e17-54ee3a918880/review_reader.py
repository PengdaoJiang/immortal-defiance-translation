from pathlib import Path
import json,sys,hashlib
ROOT=Path(r'.')
JOB=Path(__file__).resolve().parent
BASE=ROOT/'build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01'
OVER=ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-05'
def main():
    mode=sys.argv[1]
    if mode in ('base','overlay'):
        p=(BASE if mode=='base' else OVER)/'producer.md'
        lines=p.read_text(encoding='utf-8-sig').splitlines()
        a,b=map(int,sys.argv[2:4])
        for i in range(a-1,min(b,len(lines))):print(f'{mode}:{i+1} {lines[i]}')
    elif mode=='anchors':
        paras=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
        idx={p.get('paragraph_id'):p for p in paras}
        for q in sys.argv[2:]:
            if '..' in q:
                x,y=q.split('..'); prefix=x.rsplit('P',1)[0]+'P'
                keys=[prefix+str(n).zfill(4) for n in range(int(x.rsplit('P',1)[1]),int(y.lstrip('P'))+1)]
            else: keys=[q]
            for k in keys:
                p=idx[k];print(k,p['zh_critical'])
    elif mode=='find':
        import re
        pattern=re.compile(sys.argv[2]); radius=int(sys.argv[3]) if len(sys.argv)>3 else 0
        ps=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
        picked=set()
        for i,p in enumerate(ps):
            if pattern.search(p['zh_critical']):picked.update(range(max(0,i-radius),min(len(ps),i+radius+1)))
        for i in sorted(picked):print(ps[i]['paragraph_id'],ps[i]['zh_critical'])
    elif mode=='inspect':
        v=json.loads((BASE/'inputs.json').read_text(encoding='utf-8-sig'));print(type(v).__name__)
        if isinstance(v,dict):
            for k,w in v.items():print(k,type(w).__name__,len(w) if hasattr(w,'__len__') else '')
        for f in ['candidate-passages.jsonl','additional-passages.jsonl','ellipsis-passages.jsonl']:
            print(f,(BASE/f).read_text(encoding='utf-8-sig').splitlines()[0])
    elif mode=='passages':
        f={'main':'candidate-passages.jsonl','extra':'additional-passages.jsonl','ell':'ellipsis-passages.jsonl'}[sys.argv[2]]
        lines=(BASE/f).read_text(encoding='utf-8-sig').splitlines()
        a,b=map(int,sys.argv[3:5])
        for i in range(a-1,min(b,len(lines))):print(i+1,lines[i])
    elif mode=='windows-prepare':
        import re
        data=json.loads((BASE/'inputs.json').read_text(encoding='utf-8-sig'))
        ps=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
        idx={p['paragraph_id']:p['zh_critical'] for p in ps}
        for filename in ['source-units.jsonl','paratext.jsonl']:
            for l in (ROOT/'build/manifests'/filename).read_text(encoding='utf-8-sig').splitlines():
                p=json.loads(l)
                if p.get('paragraph_id'):idx[p['paragraph_id']]=p.get('zh_critical',p.get('text',''))
        # Candidate carries identical critical text for title/paratext anchors.
        for l in (BASE/'candidate-passages.jsonl').read_text(encoding='utf-8-sig').splitlines():
            p=json.loads(l);idx.setdefault(p['anchor'],p['text'])
        itemidx={x['item_id']:x for x in data['items']}
        windows={};group_order=[]
        lines=(BASE/'producer.md').read_text(encoding='utf-8-sig').splitlines()
        for l in lines[392:568]:
            m=re.match(r'\| (\d+) ([^|]+)\| ([^|]+)\| ([^|]+)\|',l)
            if not m:continue
            item='NOM-'+m[1].zfill(6);g=re.split(r'[；＋]',m[4].strip())[0]
            if g not in group_order:group_order.append(g)
            refs=[('item',itemidx[item]['context_anchor'])]+[(f['form_id'],f['context_anchor']) for f in data['forms'] if f['item_id']==item]
            for ref,anchor in refs:
                keys=[anchor]
                ma=re.match(r'(.*-P)(\d+)$',anchor)
                if ma:keys=[ma[1]+str(n).zfill(4) for n in range(max(1,int(ma[2])-1),int(ma[2])+2)]
                for k in keys:
                    if k not in idx:continue
                    if k not in windows:windows[k]={'group':g,'anchor':k,'text':idx[k],'refs':[]}
                    windows[k]['refs'].append({'item_id':item,'reference':ref,'center':anchor,'rendering':m[3].strip()})
        rows=list(windows.values())
        (JOB/'source-windows.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')
        for g in group_order:print(g,sum(x['group']==g for x in rows))
        print('unique paragraphs',len(rows),'item IDs',len(set(r['item_id'] for x in rows for r in x['refs'])))
    elif mode=='windows':
        rows=[json.loads(l) for l in (JOB/'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
        rows=[x for x in rows if x['group']==sys.argv[2]]
        a,b=map(int,sys.argv[3:5])
        for i in range(a-1,min(b,len(rows))):
            x=rows[i];print(f"{sys.argv[2]}:{i+1} {x['anchor']} ["+','.join(sorted(set(r['item_id'] for r in x['refs'])))+'] '+x['text'])
if __name__=='__main__':main()
