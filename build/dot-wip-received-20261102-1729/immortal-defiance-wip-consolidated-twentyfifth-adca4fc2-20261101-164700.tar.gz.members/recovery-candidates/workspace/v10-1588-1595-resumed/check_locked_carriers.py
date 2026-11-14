"""Candidate-only exact source-anchor to original-P section payload comparison.
This does not interpret prose or remove an independent C/A hold.
"""
from pathlib import Path
import json,hashlib,re
O=Path(__file__).resolve().parent
SPECS=[(1588,i,'1588-water-city-culture-P.md',False) for i in [33,36,45,59]]+[(1589,i,'1589-poem-money-rental-P.md',i in [9,16]) for i in [9,12,16,22]]+[(1589,10,'1589-1591-guixu-P.md',True),(1591,27,'1589-1591-guixu-P.md',True)]+[(1590,i,'1590-service-mutual-aid-P.md',True) for i in [16,60]]+[(1592,i,'1592-learning-rain-qin-P.md',i==36) for i in [24,36,45]]+[(1592,51,'1592-licentiate-address-P.md',False),(1594,28,'1594-mother-support-P.md',True)]
P_LOCKS={
 '1588-water-city-culture-P.md':'15EDDE735A75A916B258B814731A5C9736045871DF7D3776D2BA8A22B55E1AC0',
 '1589-poem-money-rental-P.md':'F9E87507E8A32007E772179FCCAC6824154EA67568D8406CE247F900CF34C15E',
 '1589-1591-guixu-P.md':'EE633D661A375B0F213E7C16BDDAA15B9E97B2469C0732DFF139558DBD8DFE5C',
 '1590-service-mutual-aid-P.md':'9D506DA266BBCBF649CCF83160CF4FF4C718A4D27D4540DACF03EFB6763C7024',
 '1592-learning-rain-qin-P.md':'9983D7C7F68F38A7446A22C670EF6E05B8D18DDAA016B8AE5CF677BF7805CD5D',
 '1592-licentiate-address-P.md':'96C6D3F1BF9C85FFA32011606F7FB0B08FDDD35991BCE0F43545BC050C43FA9A',
 '1594-mother-support-P.md':'FBDC2C73D70786DA7A63C6C5C44EB40D2FC31789D9835C2D03F272DA9CB4978F'}
def H(s):return hashlib.sha256(s if isinstance(s,bytes) else s.encode()).hexdigest().upper()
def parse_locked_object(ptext,source):
    pid=source['paragraph_id'];heads=list(re.finditer(r'^#{2,3} .+$',ptext,re.M));matches=[]
    for j,h in enumerate(heads):
        end=heads[j+1].start() if j+1<len(heads) else len(ptext);section=ptext[h.start():end]
        if pid in section and source['critical_sha256'] in section:
            matches.append((section,ptext.count('\n',0,h.start())+1,ptext.count('\n',0,end)))
    if len(matches)!=1:raise ValueError(f'{pid}: no unique original-P object section with exact source anchor/hash')
    section,start,end=matches[0]
    if source['zh_critical'].strip() not in section or not re.search(r'source_line\s+'+str(source['source_line'])+r'\b',section):
        raise ValueError(f'{pid}: source full text/line mismatch within anchored section')
    en=re.findall(r'^EN：(.+)$',section,re.M)
    if not en:en=re.findall(r'^完整英文[^\n]*\n(?:\n)*> (.+)$',section,re.M)
    if len(en)!=1:raise ValueError(f'{pid}: no unique complete English field in anchored section')
    notes=re.findall(r'^(?:NOTES|整必注)：(.+)$',section,re.M)
    if notes:
        if len(notes)!=1:raise ValueError(f'{pid}: multiple note fields')
        note=None if notes[0].startswith('null（') else notes[0]
    else:
        notes=re.findall(r'^(?:整必注|完整必注)[^\n]*\n(?:\n)*> (.+)$',section,re.M)
        if len(notes)==1:note=notes[0]
        elif not notes and '译注：`null`（明确无注）。' in section:note=None
        else:raise ValueError(f'{pid}: absent/ambiguous complete note/null field')
    if H(en[0]) not in section or (note is not None and H(note) not in section):
        raise ValueError(f'{pid}: original-P field hash mismatch within anchored section')
    return {'en':en[0],'notes':note,'section_start_line':start,'section_end_line':end,'section_sha256':H(section)}
def check_one(segment,ptext,mandatory,source):
    pid=source['paragraph_id'];bound=parse_locked_object(ptext,source)
    if segment.get('source_paragraph_ids') != [pid] or segment.get('target_segment_id') != pid.replace('-P','-T'):
        raise ValueError(f'{pid}: candidate anchor/target mismatch')
    if segment.get('en')!=bound['en']:raise ValueError(f'{pid}: English differs from its own original-P object, not another object in same file')
    if mandatory != (bound['notes'] is not None):raise ValueError(f'{pid}: expected note state differs from original-P object')
    if mandatory:
        n=segment.get('notes')
        if not isinstance(n,str) or not n.strip():raise ValueError(f'{pid}: mandatory complete note missing/empty/non-string')
        if n!=bound['notes']:raise ValueError(f'{pid}: note differs from its own original-P object, not another object in same file')
    elif 'notes' in segment:raise ValueError(f'{pid}: explicit-null P must have no reader-note field')
    return bound

def run():
    checks=[]
    for n,i,fn,mandatory in SPECS:
        f=next(p for p in [O/'r2'/f'SU-{n:06d}.json',O/f'SU-{n:06d}.json'] if p.exists());d=json.loads(f.read_text());z=d['segments'][i-1];pb=(O/fn).read_bytes()
        if H(pb)!=P_LOCKS[fn]:raise ValueError('frozen original P changed: '+fn)
        source=json.loads((O/f'SU-{n:06d}-source.json').read_text())[i-1];bound=check_one(z,pb.decode(),mandatory,source);nt=bound['notes']
        checks.append({'paragraph_id':source['paragraph_id'],'source_line':source['source_line'],'source_critical_sha256':source['critical_sha256'],'candidate':str(f.relative_to(O)),'P':fn,'P_bytes':len(pb),'P_sha256':H(pb),'section_start_line':bound['section_start_line'],'section_end_line':bound['section_end_line'],'section_sha256':bound['section_sha256'],'en_bytes':len(z['en'].encode()),'en_sha256':H(z['en']),'note_required':mandatory,'note_bytes':len(nt.encode()) if nt else 0,'note_sha256':H(nt) if nt else None,'passed':True})
    return checks
if __name__=='__main__':
    checks=run();b=json.dumps({'actual_check':'17 exact source anchors bound to their own frozen original-P sections and complete English/note fields; 8 mandatory/9 null; no independent acceptance','checks':checks},indent=2)+'\n';(O/'held-carrier-byte-checks-r3-anchored.json').write_text(b);print(len(checks),'anchored exact carriers',sum(c['note_required'] for c in checks),'mandatory notes',len(b.encode()),H(b))
