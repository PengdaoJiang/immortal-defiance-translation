"""Read-only navigation and local handoff accounting; no formal pipeline writes."""
import csv, hashlib, json, pathlib, re, sys
ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
OLD = ROOT/'build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-02'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def js(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def write(name, x): (JOB/name).write_text(json.dumps(x, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
def corpus():
    a=[]
    for name in ['paragraphs','paratext']:
        for line in (ROOT/f'build/manifests/{name}.jsonl').open(encoding='utf-8'):
            x=json.loads(line); a.append({'anchor':x['paragraph_id'],'text':x['zh_critical'],'line':x['source_line']})
    for line in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'):
        x=json.loads(line); a.append({'anchor':x['source_unit_id']+'#heading','text':x['heading_critical'],'line':x['source_line_start']})
    return sorted(a,key=lambda x:x['line'])
def old_scope(): return js(OLD/'scope-inputs.json')
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='init':
        first=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline()); assert first['type']=='thread.started'
        locks=js(OLD/'input-locks.json')
        for x in locks['inputs']:
            x['observed_sha256']=sha(ROOT/x['path']); x['unchanged']=x['observed_sha256']==x['sha256']
        oldnames=['producer.md','use-decisions.md','n2-sources.md','input-locks.json','read_scope.py','literal-navigation.json','scope-inputs.json']
        out={'producer_task_id':first['thread_id'],'identity_source':'stdout.jsonl first thread.started','inherited_producer_task_id':'01a1158f-57ac-7d40-b917-5c81934d05a6','status':'working producer; not reviewed or accepted','inherited_outputs':[{'path':str((OLD/n).relative_to(ROOT)).replace('\\','/'),'sha256':sha(OLD/n)} for n in oldnames],'inherited_input_observation':locks['inputs'],'dispatch':{'path':'data/cli-construction/m3-cultural-concepts-complete-producer-20261007.txt','sha256':sha(ROOT/'data/cli-construction/m3-cultural-concepts-complete-producer-20261007.txt')}}
        write('input-locks.json',out)
        s=old_scope(); current=list(csv.DictReader((ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
        assert {x['item_id'] for x in s['items']}=={x['item_id'] for x in current if x['kind']=='cultural-concept' and x['research_status']!='deprecated'}
        nav=js(OLD/'literal-navigation.json'); p=(OLD/'producer.md').read_text(encoding='utf-8')
        for x in s['items']:
            # Navigation only; appearance of an ID does not certify a completed choice.
            if not re.search(r'(?:\*\*|\|)'+x['item_id']+r'\b',p):print(x['item_id'],x['zh_form'],len(nav[x['item_id']]['candidate_anchors']))
        print('scope',len(s['items']),'forms',len(s['forms']),'changed inputs',[(x['path']) for x in locks['inputs'] if not x['unchanged']])
    elif cmd=='inherited':
        spec=js(JOB/'inherited-reading-spec.json'); c=corpus(); anchors=set(); counts=[]
        for q in spec['complete_queries']:
            hits=[p['anchor'] for p in c if re.search(q,p['text'])];anchors.update(hits);counts.append({'query':q,'count':len(hits)})
        for q in spec['partial_queries']:
            hits=[p['anchor'] for p in c if re.search(q['query'],p['text'])];anchors.update(hits[q['start']:q['stop_exclusive']])
        write('inherited-read-anchors.json',{'reader_task_id':spec['reader_task_id'],'basis':'inherited-reading-spec.json; does not certify newly chosen roots','anchors':sorted(anchors),'query_counts':counts})
        print('unique inherited query anchors',len(anchors));print(json.dumps(counts,ensure_ascii=False))
    elif cmd=='new-read-map':
        spec=js(JOB/'new-reading-spec.json'); c=corpus(); anchors=set(); counts=[]
        for q in spec['complete_queries']:
            hits=[p['anchor'] for p in c if re.search(q,p['text'])];anchors.update(hits);counts.append({'query':q,'count':len(hits)})
        write('new-read-anchors.json',{'reader_task_id':spec['reader_task_id'],'basis':'new-reading-spec.json with readable declarations in use-decisions.md; old reused anchors retain original attribution','anchors':sorted(anchors),'query_counts':counts})
        print('completed query union',len(anchors),counts)
    elif cmd=='named':
        names=set(sys.argv[2].split('|')); s=old_scope()
        for x in s['items']:
            if x['zh_form'] not in names:continue
            i=x['item_id'];print(i,x['zh_form'],x['notes'])
            gs=[g for g in s['screening_groups'] if i in g.get('item_ids',[]) or 'item:'+i in g['input_ids']]
            selected={a for g in gs for a in g['required_claim_ids']}
            for g in gs:print('SCREEN',g['group_id'],g['mode'],g.get('rationale',''),g.get('limits',''))
            for a in s['origins']:
                if a['item_id']==i and (a['claim_id'] in selected or a['source_id']=='SRC-LOCAL-CRITICAL'):print('ZH',a['claim_id'],a['source_id'],a['claim_text'],'LOC',a['locator'])
            for f in s['forms']:
                if f['item_id']==i:print('FORM',json.dumps(f,ensure_ascii=False))
            for a in s['old_english_precedents']:
                if a['item_id']==i:print('OLD-N2',a['precedent_id'],a['english_form'],a['source_id'],a['locator'],a['evidence_type'])
    elif cmd=='read':
        pattern=sys.argv[2]; start=int(sys.argv[3]); budget=int(sys.argv[4]); matches=[p for p in corpus() if re.search(pattern,p['text'])]
        skip=set()
        if len(sys.argv)>5:
            for fn in sys.argv[5:]: skip.update(js(JOB/fn)['anchors'])
        n=0;end=start;reused=[]
        for k in range(start,len(matches)):
            p=matches[k]
            if p['anchor'] in skip:reused.append(k);end=k+1;continue
            line=f"[{k}] {p['anchor']} {p['text']}"
            if n and n+len(line)>budget:break
            print(line);n+=len(line);end=k+1
        print('NEXT',end,'TOTAL',len(matches),'PATTERN',pattern)
        if skip:print('REUSED-INDICES',','.join(map(str,reused)))
    elif cmd=='span':
        unit=sys.argv[2];start,stop=map(int,sys.argv[3:5])
        for p in corpus():
            if p['anchor'].startswith(unit+'-P') and start<=int(p['anchor'].split('-P')[1])<=stop: print(p['anchor'],p['text'])
    elif cmd=='anchors':
        c=corpus();wanted=set(sys.argv[2:]); ix={i for i,p in enumerate(c) if p['anchor'] in wanted}
        ix={j for i in ix for j in range(max(0,i-1),min(len(c),i+2))}
        for i in sorted(ix): print(c[i]['anchor'],c[i]['text'])
