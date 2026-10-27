"""Lossless display of locked C; no literary decisions are made here."""
import json, re, sys, hashlib
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
CPATH = ROOT / 'data/nomenclature/discovery/m2-external-project-20261004.counter-review.json'
C = json.loads(CPATH.read_bytes())

def fields(g):
    yield 'reason', g['reason']
    yield 'limits', g['current_adopted_limits']
    b = g['inheritance_basis']
    for i, t in enumerate(b['read_original_C_text']):
        yield 'oldC'+str(i), t
    if b.get('inherited_chain'):
        yield 'oldA', b['inherited_chain']['adjudication']['disposition_excerpt']
    n = b.get('name106_current_independent_review')
    if n:
        yield 'nameC', n['item_review']['text']
        yield 'nameC-reason', n['item_review']['reason']
        for k, v in n['current_eight_fields'].items():
            yield 'name.'+k, v
        yield 'name-verification', n['verification']
    t = b.get('current_TP96_C_item')
    if t:
        yield 'TP-C', t['text']

# Fixed literal boilerplate remains declared, never paraphrased.
phrases = [
 '我同意本输入在当前投影中继续采用这一受限判断：',
 '本判断来自下列实际阅读的旧C定位；本次核对的是该判断在当前所选命题、来源和中文接口中的应用，未把旧C的外源访问或正文阅读记成本任务新完成。',
 '本次明确采用理由：',
 ' 本次实际接口处置（优先于旧引文不相容部分）：',
 '锁定C成员行（原样）=',
 '只在所锁A/C成员行的语义、声源、条件与披露范围内使用=',
 '原C/A适用限度=',
 ' ；后出限度=',
 ' ；只保当前D758锚及本输入必要声源／条件／披露界。',
 ' 来源只按本组明确选择消费，不以词族键、邻项限制或关键词回退扩大适用。',
]

def make():
    # Exact substring matching, indexed by 12 characters. Every substitution
    # records its source full-string ID and character interval for reconstruction.
    prior = list(phrases)
    index = {}
    def add(text, ident):
        for i in range(max(0,len(text)-11)):
            index.setdefault(text[i:i+12], []).append((ident,i))
    for n,t in enumerate(prior): add(t,n)
    outputs=[]
    mapping=[]
    for ix,g in enumerate(C['group_reviews']):
        lines=[f"[{ix}] {g['group_id']} {','.join(g['checked_input_ids'])}"]
        fm={}
        for key,t in fields(g):
            if not t:
                lines.append(f'{key}=∅'); fm[key]={'literal':''}; continue
            pos=0; parts=[]; literals=[]
            while pos<len(t):
                best=(0,None,None)
                for ident,j in index.get(t[pos:pos+12],[]):
                    s=prior[ident]; length=12
                    while pos+length<len(t) and j+length<len(s) and t[pos+length]==s[j+length]: length+=1
                    if length>best[0]: best=(length,ident,j)
                length,ident,j=best
                if length>=20:
                    if literals: parts.append(''.join(literals)); literals=[]
                    parts.append({'ref':ident,'start':j,'length':length}); pos+=length
                else:
                    literals.append(t[pos]); pos+=1
            if literals: parts.append(''.join(literals))
            ident=len(prior)
            reconstructed=''.join(x if isinstance(x,str) else prior[x['ref']][x['start']:x['start']+x['length']] for x in parts)
            assert reconstructed==t
            fm[key]={'id':ident,'parts':parts}
            display=''.join(x if isinstance(x,str) else f"⟦{x['ref']}:{x['start']}+{x['length']}⟧" for x in parts)
            lines.append(f'{key} @{ident}={display}')
            prior.append(t); add(t,ident)
        outputs.append('\n'.join(lines))
        mapping.append({'index':ix,'group_id':g['group_id'],'record_sha256':g['record_sha256'],'checked_input_ids':g['checked_input_ids'],'fields':fm})
    # This is a reversible reading aid, not a claim that it has been read.
    (JOB/'reading-map.json').write_text(json.dumps({'c_sha256':hashlib.sha256(CPATH.read_bytes()).hexdigest().upper(),'literal_prefixes':phrases,'groups':mapping},ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    (JOB/'reading-view.json').write_text(json.dumps(outputs,ensure_ascii=False)+'\n',encoding='utf-8')
    print('groups',len(outputs),'display characters',sum(map(len,outputs)))

if __name__=='__main__':
    if sys.argv[1]=='make': make()
    elif sys.argv[1]=='prefixes':
        for i,s in enumerate(phrases): print(f'@{i}={s}')
    elif sys.argv[1]=='read':
        a,b=map(int,sys.argv[2:4]); v=json.loads((JOB/'reading-view.json').read_bytes()); print('\n\n'.join(v[a:b]))
    elif sys.argv[1]=='lean':
        a,b=map(int,sys.argv[2:4]); m=json.loads((JOB/'reading-map.json').read_bytes())
        for g, raw in zip(m['groups'][a:b],C['group_reviews'][a:b]):
            print(f"[{g['index']}] {g['group_id']} {','.join(g['checked_input_ids'])}")
            for key, f in g['fields'].items():
                parts=f.get('parts',[])
                # Wholly repeated fields have exact earlier references in mapping.
                if not any(isinstance(p,str) and re.search('[\u3400-\u9fff]',p) for p in parts):
                    continue
                if key=='reason':
                    t=raw['reason']
                    for p in phrases: t=t.replace(p,'')
                    print('reason @'+str(f['id'])+'='+t)
                else:
                    print(key+' @'+str(f['id'])+'='+''.join(p if isinstance(p,str) else f"⟦{p['ref']}⟧" for p in parts))
