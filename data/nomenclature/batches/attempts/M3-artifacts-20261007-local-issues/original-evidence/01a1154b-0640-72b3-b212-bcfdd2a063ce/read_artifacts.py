"""Read-only selectors for this continuation; no corpus mutation or assembly."""
import json, pathlib, sys
ROOT = pathlib.Path(r'.')
OLD = ROOT/'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03'
JOB = pathlib.Path(__file__).resolve().parent
def data(name):
    return json.loads((OLD/name).read_text(encoding='utf-8-sig'))
if __name__ == '__main__':
    mode,*args=sys.argv[1:]
    if mode=='draft':
        ls=(OLD/'artifact-naming.md').read_text(encoding='utf-8').splitlines()
        a,b=map(int,args)
        for i in range(a-1,min(b,len(ls))): print(f'{i+1}: {ls[i]}')
    elif mode=='read':
        name,a,b=args; a,b=int(a),int(b)
        rows=json.loads((JOB/name if (JOB/name).exists() else OLD/name).read_text(encoding='utf-8-sig'))
        for i in range(a-1,min(b,len(rows))):
            r=rows[i];print(i+1,r.get('anchor',r.get('paragraph_id','')),r.get('text',r.get('zh_critical','')))
    elif mode=='context':
        ranges=[]
        for arg in args:
            u,a,b=map(int,arg.split(':'));ranges.append((f'SU-{u:06}',a,b))
        for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
            r=json.loads(line); anchor=r['paragraph_id']
            if any(anchor.startswith(u+'-P') and a<=int(anchor[-4:])<=b for u,a,b in ranges):print(anchor,r['zh_critical'])
    elif mode=='items':
        ids={f'NOM-{int(a):06}' for a in args};d=data('artifact-inputs.json')
        for r in d['items']:
            if r['item_id'] in ids:
                print(json.dumps(r,ensure_ascii=False))
                for f in d['forms']:
                    if f['item_id']==r['item_id']:print('FORM',json.dumps(f,ensure_ascii=False))
                for g in d['screening_groups']:
                    if r['item_id'] in g.get('item_ids',[]):
                        print('GROUP',json.dumps(g,ensure_ascii=False))
                        for c in d['selected_claims']:
                            if c['claim_id'] in g['required_claim_ids']:print('CLAIM',json.dumps(c,ensure_ascii=False))
    else: raise SystemExit('Unknown read-only selection')
