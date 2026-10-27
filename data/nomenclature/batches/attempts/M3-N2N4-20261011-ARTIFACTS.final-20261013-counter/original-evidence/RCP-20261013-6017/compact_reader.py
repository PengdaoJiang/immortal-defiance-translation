import sys,json,re
sys.dont_write_bytecode=True
import read_support as r

seen={};templates={}; provenance=[]
def intern(v,path):
    if isinstance(v,dict):return {k:intern(w,path+'/'+k) for k,w in v.items() if w not in ('',None,[],{})}
    if isinstance(v,list):return [intern(w,path+'/'+str(n)) for n,w in enumerate(v)]
    if isinstance(v,str) and len(v)>75:
        if v in seen:return '@'+seen[v]
        seen[v]=path
    return v

def compact(x,i):
    p=x['exact_current_projection'];it=p['item']; sel=p['selection']
    z={'i':i,'id':x['item_id'],'zh':it['zh_form'],'anchor':it['context_anchor'],'notes':it['notes'],'selected':[sel['english_main'],sel['rendering_id'],sel['selection_locator'].split('/')[-1]],'conditions':{k:sel[k] for k in ('conditional_constructions','conditional_limit') if sel.get(k)},'candidates':[]}
    for c in p['rendering_candidates']:
        short={k:c[k] for k in ('rendering_id','english_form','strategy','status')}
        for k,v in c.items():
            if not v or k in short or k in ('item_id','review_receipt_id'):continue
            pats={
              'semantic_review':r"'(.+)' preserves the locked M2 distinction for (.+): root '(.+)' remains subordinate to the (.+) head and does not absorb excluded homographs or neighboring syntax\.",
              'phonology_review':r"'(.+)' is speakable in continuous English; atonal pinyin '(.+)' is retained only as a recall/control form and was not allowed to decide the literary result\.",
              'morphology_review':r"The recommendation keeps the Chinese component boundary '(.+)' \+ '(.+)' legible through English word order, head choice, spacing, and hyphenation\.",
              'derivatives':r"Derivatives must inherit (.+) without changing the canonical root or head merely for local fluency; plural/article/case behavior follows the grammar block\."
            }
            m=re.fullmatch(pats[k],v) if k in pats else None
            if m:
                templates[k]=pats[k];short[k+'[previously-read exact template args]']=list(m.groups())
            else:short[k]=v
        z['candidates'].append(short)
    # Factor exact repeated candidate prose once per item, preserving every value.
    groups={}
    for c in z['candidates']:
        for k in list(c):
            if k in ('rendering_id','english_form','strategy','status'):continue
            v=c.pop(k); key=json.dumps([k,v],ensure_ascii=False)
            groups.setdefault(key,{'field':k,'value':v,'candidates':[]})['candidates'].append(c['rendering_id'])
    z['candidate_reasoning']=list(groups.values())
    z['promotion']=p['promotion'];z['N2']=p['english_precedents'];z['sources']=p['linked_sources'];z['n4_extra']={k:v for k,v in x['n4_system_review'].items() if k not in ('canonical_owner_id','canonical_rendering')};z['use_conditions']=x['actual_uses']['conditional_carrier'];z['use_keys']=x['actual_uses']['source_key_sha256s']
    return intern(z,str(i))

vs=[compact(x,i) for i,x in enumerate(r.D['item_records'])]
if __name__=='__main__':
 a,b=map(int,sys.argv[1:3]);
 for x in vs[a:b]:print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
