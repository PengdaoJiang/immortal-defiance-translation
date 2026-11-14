from pathlib import Path
import json,copy,hashlib
from note_input_validation import normalize_segment_notes
from check_locked_carriers import check_one,run,O
counts={x['source_unit_id']:x['paragraph_count'] for x in json.loads((O/'source-units.json').read_text())};events=[]
def record(label,fn,expect_error=False):
    try:fn()
    except ValueError as e:
        if not expect_error:raise
        events.append({'test':label,'outcome':'expected rejection','message':str(e)})
    else:
        if expect_error:raise AssertionError(label+' silently accepted')
        events.append({'test':label,'outcome':'passed'})
raw=json.loads((O/'segment-notes.json').read_text())
record('actual mixed flat/nested 8 nonempty notes',lambda: (_ for _ in ()).throw(ValueError('wrong count')) if len(normalize_segment_notes(raw,counts))!=8 else None)
for kind,v in [('empty string',''),('whitespace',' \n'),('null',None),('wrong integer type',1)]:
    record('flat '+kind,lambda v=v:normalize_segment_notes({'SU-001589-P0009':v},counts),True)
    record('nested '+kind,lambda v=v:normalize_segment_notes({'1589':{'9':v}},counts),True)
record('conflicting duplicate keys',lambda:normalize_segment_notes({'1589':{'9':'A'},'SU-001589-P0009':'B'},counts),True)
record('out-of-range paragraph',lambda:normalize_segment_notes({'1589':{'9999':'A'}},counts),True)
record('outside-unit note',lambda:normalize_segment_notes({'SU-001596-P0001':'A'},counts),True)
record('bad key',lambda:normalize_segment_notes({'typo':'A'},counts),True)
record('all17 candidate full English/note combos',run)
s=json.loads((O/'r2/SU-001589.json').read_text())['segments'][8];pt=(O/'1589-poem-money-rental-P.md').read_text();source9=json.loads((O/'SU-001589-source.json').read_text())[8]
for label,value in [('omitted',None),('empty',''),('whitespace',' '),('null',None),('wrong-text','Changed note')]:
    z=copy.deepcopy(s)
    if label=='omitted':z.pop('notes')
    else:z['notes']=value
    record('mandatory '+label,lambda z=z:check_one(z,pt,True,source9),True)
z=copy.deepcopy(s);z['en']=z['en']+' Changed.';record('full English changed',lambda:check_one(z,pt,True,source9),True)
s16=json.loads((O/'r2/SU-001589.json').read_text())['segments'][15]
for field in ['notes','en']:
    q=copy.deepcopy(s);q[field]=s16[field]
    record('same-file cross-object swap P9.'+field+' <- P16.'+field,lambda q=q:check_one(q,pt,True,source9),True)
for field,value in [('source_paragraph_ids',['SU-001589-P0016']),('target_segment_id','SU-001589-T0016')]:
    q=copy.deepcopy(s);q[field]=value
    record('candidate source/target anchor mismatch '+field,lambda q=q:check_one(q,pt,True,source9),True)
for field,value in [('paragraph_id','SU-001589-P0016'),('source_line',0),('critical_sha256','0'*64),('zh_critical','Wrong source full text')]:
    q=copy.deepcopy(source9);q[field]=value
    record('source record mismatch '+field,lambda q=q:check_one(s,pt,True,q),True)
z=json.loads((O/'SU-001588.json').read_text())['segments'][32];pt=(O/'1588-water-city-culture-P.md').read_text();source33=json.loads((O/'SU-001588-source.json').read_text())[32]
for value in ['',None,'unrequested note']:
    q=copy.deepcopy(z);q['notes']=value;record('null-carrier gained note '+repr(value),lambda q=q:check_one(q,pt,False,source33),True)
b=json.dumps({'scope':'candidate-only assembly input and original P payload checks; not new literary gate','tests':events,'passed':len(events)},ensure_ascii=False,indent=2)+'\n';(O/'note-input-regression-tests-r2-anchored.json').write_text(b);print(b)
