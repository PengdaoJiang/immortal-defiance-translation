import sys,json,re,csv,hashlib
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(r'.')
CBASE=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013-counter'
sys.path.insert(0,str(CBASE))
import show_items as S
from review_tools import P,asset,resolve,dump
C=json.loads((CBASE/'counter-review.json').read_text('utf-8-sig'))
def items(lo,hi):
    for v,c in zip(S.views[lo:hi],C['item_reviews'][lo:hi]):
        print(f"#{v['i']} {v['id']} {v['zh']} = {v['en']} owner {v['owner']}")
        print('NAME',dump(v['name']),'REND',dump(v['renderings']))
        if v['forms']:print('FORMS',dump(v['forms']))
        if v['aliases']:print('ALIASES',dump(v['aliases']))
        shown=[]
        for path,t in v['new_texts']:
            core=t.removeprefix('Pass: retain this item as a separate cast referent; local role recorded as: ')
            prior=next((a for a,b in shown if core in b and len(core)>12),None)
            if prior:print(path,'[同本项已显示原文 '+prior+']')
            else:print(path,t);shown.append((path,t))
        if v['pronunciation'] and (v['pronunciation'].get('dictionary_alternatives') or v['pronunciation'].get('checked_readings') or 'dictionary_alternatives' not in v['pronunciation']):print('PRON',dump(v['pronunciation']))
        if v['short_forms']:print('SHORT',dump(v['short_forms']))
        print('C',c['recommendation'],c['reason'])
if __name__=='__main__':
    if sys.argv[1]=='items':items(int(sys.argv[2]),int(sys.argv[3]))
    elif sys.argv[1]=='paths':
        locks=json.loads((CBASE/'input-locks.json').read_text('utf-8-sig'))
        print(dump(locks))
