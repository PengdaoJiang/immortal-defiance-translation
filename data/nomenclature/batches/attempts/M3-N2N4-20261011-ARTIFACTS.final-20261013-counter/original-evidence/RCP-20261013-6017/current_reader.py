import sys,json,re,hashlib
sys.dont_write_bytecode=True
import read_support as r

# Reading view only. Empty fields and machine identifiers are preserved in P,
# independently checked; prose is shown verbatim or by an earlier exact reference.
def build():
    seen={}; out=[]; omitted=[]
    meta={'item_id','m2_item_subject_sha256','item_subject_sha256','selection_source_sha256','effective_A_sha256','review_receipt_id','sha256','source_key_sha256s','additional_source_key_sha256s','first_source_unit','context_anchor','selection_state','status','research_status','source_status','alignment_issue_ids','depth','cultural_density','recurrence_scope','mistranslation_risk','input_manifest_sha256','subject_sha256'}
    for i,x in enumerate(r.D['item_records']):
        p=x['exact_current_projection']; q={'index':i,'id':x['item_id'],'anchor':p['item']['context_anchor'],'projection':p,'n3':x['n3_rendering_design'],'n4':x['n4_system_review'],'uses':x['actual_uses']}
        def walk(v,path):
            if isinstance(v,dict):
                d={}
                for k,w in v.items():
                    if k in meta or w in ('',None,[],{}): omitted.append((i,path+'/'+k,w));continue
                    d[k]=walk(w,path+'/'+k)
                return d
            if isinstance(v,list):return [walk(w,path+'/'+str(n)) for n,w in enumerate(v)]
            if isinstance(v,str) and len(v)>80:
                if v in seen:return '@'+seen[v]
                seen[v]=str(i)+path
            return v
        out.append(walk(q,''))
    (r.JOB/'current-reading-view.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
    (r.JOB/'current-reading-mechanical-fields.json').write_text(json.dumps(omitted,ensure_ascii=False),encoding='utf-8')
    return out
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3]);vs=build()
    for v in vs[a:b]:print(json.dumps(v,ensure_ascii=False,separators=(',',':')))
