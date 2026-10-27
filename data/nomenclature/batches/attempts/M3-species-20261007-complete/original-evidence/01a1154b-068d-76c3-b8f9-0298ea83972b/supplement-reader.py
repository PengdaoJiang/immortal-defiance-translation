"""Local navigation only: display whole unseen paragraphs; record only on explicit command."""
import json,pathlib,re,sys
ROOT=pathlib.Path('.')
OLD=ROOT/'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02'
JOB=pathlib.Path(__file__).resolve().parent
TASK='01a1154b-068d-76c3-b8f9-0298ea83972b'
mode=sys.argv[1]
if mode=='make':
    seen={json.loads(l)['anchor'] for p in [OLD/'use-map.jsonl',JOB/'use-map.jsonl'] for l in p.read_text(encoding='utf-8').splitlines()}
    if (JOB/'supplement-use-map.jsonl').exists():
        seen|={json.loads(l)['anchor'] for l in (JOB/'supplement-use-map.jsonl').read_text(encoding='utf-8').splitlines()}
    pat=re.compile(sys.argv[3]); rows=[]
    for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines():
        r=json.loads(l);t=r['zh_critical']
        if r['paragraph_id'] not in seen and pat.search(t): rows.append({'anchor':r['paragraph_id'],'text':t,'search_forms':sorted(set(pat.findall(t)))})
    dest=JOB/sys.argv[2]
    if dest.exists():raise SystemExit('refuse to overwrite navigation')
    dest.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    print(len(rows),sum(len(r['text']) for r in rows))
else:
    rows=[json.loads(l) for l in (JOB/sys.argv[2]).read_text(encoding='utf-8').splitlines()]
    a,b=map(int,sys.argv[3:5])
    if mode=='read':
        used=0
        for n in range(a,len(rows)):
            r=rows[n]
            if used and used+len(r['text'])>b:print('NEXT',n);break
            print(n,r['anchor'],r['text']);used+=len(r['text'])
        else:print('END',len(rows))
    elif mode=='record':
        p=JOB/'supplement-use-map.jsonl'
        with p.open('a',encoding='utf-8') as f:
            for n in range(a,b):
                f.write(json.dumps({'anchor':rows[n]['anchor'],'navigation':sys.argv[2], 'index':n,'producer_task_id':TASK,'judgment':f'species-production.md: {sys.argv[2]} {a}–{b-1}'},ensure_ascii=False)+'\n')
        print('recorded',b-a)
