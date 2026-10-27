import read_support as s, sys, re
def compact(v):
    if isinstance(v,list):
        if v and all(isinstance(x,str) and re.fullmatch(r'SU-\d{6}-P\d{4}',x) for x in v):
            return {'exact_anchor_list_count':len(v),'first':v[0],'last':v[-1]}
        return [compact(x) for x in v]
    if isinstance(v,dict):
        return {k:compact(w) for k,w in v.items() if k not in ['reviewed_payload','input_locks','inputs','locked_review_chain','producer_identity_source']}
    return v
if __name__=='__main__':
    p=s.jd(sys.argv[1])
    keys=sys.argv[2:]
    s.emit(compact({k:p[k] for k in keys}) if keys else compact(p))
