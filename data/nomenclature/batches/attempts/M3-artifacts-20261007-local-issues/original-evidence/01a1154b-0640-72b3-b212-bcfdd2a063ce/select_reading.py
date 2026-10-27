"""Deterministic source navigation only. It makes no reading or naming judgments."""
import json,re,sys
from inventory import D
from read_artifacts import ROOT,OLD,JOB
INHERITED=['core-bead-retrieval.json','extra-bead-retrieval.json','cauldron-furnace-retrieval.json','banner-flag-retrieval.json','seal-mirror-object-retrieval.json','seal-mirror-supplement-retrieval.json','vehicle-compass-object-retrieval.json','vehicle-compass-supplement-retrieval.json','polearm-bow-whip-retrieval.json','polearm-supplement-retrieval.json','polearm-neighbors.json','incense-bells-drums-wide.json','incense-bells-drums-neighbors.json','incense-bells-drums-supplement.json','bottles-lamps-retrieval.json','bottles-lamps-neighbors.json','bottles-lamps-supplement.json','dan-pellets-object-reading.json']
def anchor(r):return r.get('anchor',r.get('paragraph_id',''))
def old_read():
    seen=set()
    for f in INHERITED:
        seen.update(anchor(r) for r in json.loads((OLD/f).read_text(encoding='utf-8-sig')))
    seen.update(anchor(r) for r in json.loads((OLD/'dan-pellets-new-reading.json').read_text(encoding='utf-8-sig'))[:380])
    for f in ['dan-finish-reading.json','swords-new.json','swords-supplement-new.json','armor-focused-new.json','armor-supplement-new.json','armor-armguard-new.json','bone-stele-new.json','symbols-new.json','symbols-supplement-new.json','symbols-ellipsis-new.json']:
        seen.update(anchor(r) for r in json.loads((JOB/f).read_text(encoding='utf-8-sig')))
    for f in ['stone-wood-new.json','stone-wood-ellipsis-new.json','puppets-new.json','puppets-ellipsis-new.json','smaller-weapons-new.json','smaller-weapons-ellipsis-new.json','general-artifacts-new.json','closing-early-new.json']:
        if (JOB/f).exists():seen.update(anchor(r) for r in json.loads((JOB/f).read_text(encoding='utf-8-sig')))
    return seen
def corpus():
    out=[]
    for f in ['paragraphs.jsonl','paratext.jsonl','source-units.jsonl']:
        for l in (ROOT/'build/manifests'/f).open(encoding='utf-8'):
            r=json.loads(l)
            if f=='source-units.jsonl':out.append({'anchor':r['source_unit_id']+'#heading','text':r['heading_critical']})
            else:out.append({'anchor':r['paragraph_id'],'text':r['zh_critical']})
    return out
if __name__=='__main__':
    name,extra,*ids=sys.argv[1:];ids={f'NOM-{int(x):06}' for x in ids}
    forms={r['zh_form'] for r in D['items']+D['forms'] if r['item_id'] in ids}
    parts=[re.escape(x) for x in sorted(forms,key=len,reverse=True)]
    if extra!='-':parts.append(extra)
    if not parts:raise ValueError('empty selector')
    rx=re.compile('|'.join(parts))
    allrows=corpus();seen=old_read();matches=[];new=[]
    for r in allrows:
        if rx.search(r['text']):
            matches.append(r)
            if r['anchor'] not in seen:new.append(r)
    for suffix,rows in [('all',matches),('new',new)]:
        p=JOB/(name+'-'+suffix+'.json')
        if p.exists():raise RuntimeError('refuse overwrite '+str(p))
        p.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print({'name':name,'forms':sorted(forms),'all':len(matches),'inherited_or_prior':len(matches)-len(new),'new_unread':len(new)})
