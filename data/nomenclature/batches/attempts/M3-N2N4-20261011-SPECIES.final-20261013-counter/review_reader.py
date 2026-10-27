"""Read-only evidence views for this isolated SPECIES counter-review.
No governed payload is changed. View pages retain text; repeated string values
may point to the first identical displayed value. Metadata is inventoried apart.
"""
from pathlib import Path
import json, hashlib, collections, sys, re

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
P_PATH = 'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.final-20261013.producer.json'
LEDGER = JOB / 'read-inputs.json'

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(path, purpose='evidence-navigation', expected=None):
    f = Path(path)
    if not f.is_absolute(): f = ROOT / f
    b = f.read_bytes()
    h = sha(b)
    if expected: assert h == expected, (str(f),h,expected)
    log = json.loads(LEDGER.read_text('utf-8')) if LEDGER.exists() else {}
    key = f.relative_to(ROOT).as_posix()
    old=log.get(key, {})
    assert not old or old['sha256']==h, (key,'changed after initial read')
    log[key]={'path':key,'sha256':h,'bytes':len(b),'purposes':sorted(set(old.get('purposes',[])+[purpose]))}
    LEDGER.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n','utf-8')
    return b.decode('utf-8-sig')

def pj(): return json.loads(read(P_PATH,'locked P source','F8D6D5831BB2A1246D1131946888472C5560C47960A7CFE09346B2614C88A97F'))

def pages(name,text,limit=18000):
    out=JOB/'read-views'/name;out.mkdir(parents=True,exist_ok=True)
    chunks=[];part=''
    for line in text.splitlines(True):
        if len(part)+len(line)>limit and part: chunks.append(part);part=''
        part+=line
    if part: chunks.append(part)
    for i,c in enumerate(chunks): (out/f'{i+1:03}.txt').write_text(c,'utf-8')
    print(name, len(chunks),'pages',len(text),'characters')

def build():
    p=pj();seen={};txt=[]
    skip={'m2_item_subject_sha256','item_subject_sha256','actual_uses','effective_inherited_literary_chain'}
    def walk(x,path):
        if isinstance(x,dict):
            for k,v in x.items(): walk(v,path+'/'+k)
        elif isinstance(x,list):
            for i,v in enumerate(x): walk(v,path+'/'+str(i))
        elif isinstance(x,str) and x:
            if re.fullmatch('[0-9A-Fa-f]{64}',x): return
            if len(x)>80 and x in seen: txt.append(path+' = [identical text at '+seen[x]+']')
            else:
                txt.append(path+' = '+x)
                if len(x)>80: seen[x]=path
        elif x is not None and x!='': txt.append(path+' = '+str(x))
    for i,it in enumerate(p['item_records']):
        txt.append('\n### '+str(i+1)+' '+it['item_id'])
        for k,v in it.items():
            if k not in skip: walk(v,k)
    pages('items','\n'.join(txt))
    allatts=[]
    for a in p['attachments']:
        t=read(a['candidate_local_path'],'attachment exact bytes',a['sha256'])
        assert len((ROOT/a['candidate_local_path']).read_bytes())==a['bytes']
        if 'actual-use-current' in a['formal_target_path']:
            allatts=[json.loads(l) for l in t.splitlines()]
    narrative=[]; nav=collections.defaultdict(list); keys=collections.Counter(); unique={}
    for i,x in enumerate(allatts,1):
        c=x['current_projection'];pl=c['payload']
        if 'local-A' in c['source_path']:
            narrative.append('attachment line '+str(i)+' aggregate '+str(x['association']['aggregate_line_1_based'])+'\n'+json.dumps(pl,ensure_ascii=False,indent=2))
        else:
            sr=pl.get('source_record',pl)
            for k,v in sr.items():
                if k not in {'anchor','item_ids','index','critical_sha256','producer_task_id'}:
                    val=json.dumps(v,ensure_ascii=False,sort_keys=True)
                    unique.setdefault(k+' = '+val, []).append(i)
            nav[Path(c['source_path']).name].append({'line':i,'aggregate_line':x['association']['aggregate_line_1_based'],'payload':pl,'links':x['association']['linked_item_ids']})
    pages('local-current','\n\n'.join(narrative))
    pages('navigation-semantics','\n'.join(k+'\nAT attachment lines '+','.join(map(str,v)) for k,v in unique.items()))
    (JOB/'navigation-map.json').write_text(json.dumps(nav,ensure_ascii=False,separators=(',',':'))+'\n','utf-8')
    print('nav unique',len(unique))

if __name__=='__main__':
    if sys.argv[1]=='build':build()
    elif sys.argv[1]=='view':
        f=JOB/'read-views'/sys.argv[2]/(sys.argv[3].zfill(3)+'.txt');print(f.read_text('utf-8'))
    elif sys.argv[1]=='doc':
        t=read(sys.argv[2],'full text displayed'); a=int(sys.argv[3]) if len(sys.argv)>3 else 1;b=int(sys.argv[4]) if len(sys.argv)>4 else 10**9
        lines=t.splitlines(); print('TOTAL LINES',len(lines))
        for i in range(a-1,min(b,len(lines))):print(f'{i+1}: {lines[i]}')
