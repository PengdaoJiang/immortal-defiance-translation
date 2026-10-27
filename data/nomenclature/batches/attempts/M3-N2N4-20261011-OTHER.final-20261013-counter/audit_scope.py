from audit_read import *
import csv

def windows(specs):
    path=ROOT/'build/manifests/paragraphs.jsonl'
    allrows=[json.loads(s) for s in read(path).splitlines()]
    chosen=[]
    for x in allrows:
        su=int(x['source_unit_id'].split('-')[1]); n=x['ordinal']
        if any(su==s and a<=n<=b for s,a,b in specs): chosen.append(x)
    for x in chosen: print(x['paragraph_id'],x['zh_critical'])
    dest=JOB/('source-window-'+hashlib.sha256(dump(specs).encode()).hexdigest()[:10]+'.jsonl')
    dest.write_text(''.join(dump(x)+'\n' for x in chosen),encoding='utf-8')
    record(path,{'current_source_windows':specs,'paragraph_count':len(chosen),'display_file':dest.name})

if __name__=='__main__':
    if sys.argv[1]=='windows':windows(json.loads(sys.argv[2]))
    elif sys.argv[1]=='new-anchors':
        ids={1295,1768,1769,1770,1771,1772,2023,2755,2830}
        for x in P['item_records']:
            if int(x['item_id'].split('-')[1]) in ids:
                it=x['exact_current_projection']['item']; print(x['item_id'],it['zh_form'],it['context_anchor'],x['n4_system_review']['canonical_rendering'])
    elif sys.argv[1]=='forbidden':
        for idx,x in enumerate(P['item_records']):
            head=x['n4_system_review']['canonical_rendering']
            for j,r in enumerate(x['exact_current_projection']['promotion'].get('owner_rows',[])):
                f=r.get('en_forbidden','')
                if f: print(idx,x['item_id'],head,'FORBIDDEN',f)
    elif sys.argv[1]=='archive-shape':
        f=ROOT/P['complete_literary_evidence_archive']['candidate_local_path'];d=json.loads(read(f)); print(type(d),list(d)[:15]);
        for k,v in d.items():
            print(k, type(v).__name__,len(v) if hasattr(v,'__len__') else '')
            if isinstance(v,list) and v:print(dump(v[0]))
