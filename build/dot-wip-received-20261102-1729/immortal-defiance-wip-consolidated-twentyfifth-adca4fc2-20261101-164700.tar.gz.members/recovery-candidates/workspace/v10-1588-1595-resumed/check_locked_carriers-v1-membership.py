"""Compare author's 17 complete candidate objects to exact original thin Ps.
Explicit mandatory/null expectations come from the author's actual full Ps,
not from optional-note schema validation. Does not remove any C/A hold.
"""
from pathlib import Path
import json,hashlib
O=Path(__file__).resolve().parent
SPECS=[(1588,i,'1588-water-city-culture-P.md',False) for i in [33,36,45,59]]+[(1589,i,'1589-poem-money-rental-P.md',i in [9,16]) for i in [9,12,16,22]]+[(1589,10,'1589-1591-guixu-P.md',True),(1591,27,'1589-1591-guixu-P.md',True)]+[(1590,i,'1590-service-mutual-aid-P.md',True) for i in [16,60]]+[(1592,i,'1592-learning-rain-qin-P.md',i==36) for i in [24,36,45]]+[(1592,51,'1592-licentiate-address-P.md',False),(1594,28,'1594-mother-support-P.md',True)]
def H(s):return hashlib.sha256(s if isinstance(s,bytes) else s.encode()).hexdigest().upper()
def check_one(segment,ptext,mandatory):
    e=segment['en']
    if e not in ptext or H(e) not in ptext:raise ValueError('complete English carrier no longer matches locked P')
    if mandatory:
        n=segment.get('notes')
        if not isinstance(n,str) or not n.strip():raise ValueError('mandatory complete note missing/empty/non-string')
        if n not in ptext or H(n) not in ptext:raise ValueError('complete mandatory note no longer matches locked P')
    elif 'notes' in segment:raise ValueError('explicit-null P must have no reader-note field; empty text is not null')
    return True

def run():
    checks=[]
    for n,i,fn,mandatory in SPECS:
        f=next(p for p in [O/'r2'/f'SU-{n:06d}.json',O/f'SU-{n:06d}.json'] if p.exists());d=json.loads(f.read_text());z=d['segments'][i-1];pb=(O/fn).read_bytes();check_one(z,pb.decode(),mandatory);nt=z.get('notes');checks.append({'paragraph_id':f'SU-{n:06d}-P{i:04d}','candidate':str(f.relative_to(O)),'P':fn,'P_bytes':len(pb),'P_sha256':H(pb),'en_bytes':len(z['en'].encode()),'en_sha256':H(z['en']),'note_required':mandatory,'note_bytes':len(nt.encode()) if nt else 0,'note_sha256':H(nt) if nt else None,'passed':True})
    return checks
if __name__=='__main__':
    checks=run();b=json.dumps({'actual_check':'17 complete author-P object comparisons, including 8 mandatory whole notes and 9 explicit-null objects; no independent acceptance','checks':checks},indent=2)+'\n';(O/'held-carrier-byte-checks-r2.json').write_text(b);print(len(checks),'exact carriers',sum(c['note_required'] for c in checks),'mandatory notes',len(b.encode()),H(b))
