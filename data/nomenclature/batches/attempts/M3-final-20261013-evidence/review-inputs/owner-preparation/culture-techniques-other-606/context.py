"""Capture scoped source context verbatim for the local preparation only."""
from prepare import *
import re

def capture():
    records=jl(OUT/'scoped-evidence.jsonl')
    cultural=[r for r in records if r['existing_term'] and not r['existing_term']['category']]
    ix=[r['effective_use_payload']['package_specific_actual_use_payload']['P_item_index_and_use_payload'] for r in cultural]
    blocks=[]
    def add(path,start,end,role,items):
        lines=read(ROOT/path).splitlines()
        blocks.append(dict(path=path,sha256=READ[path],start=start,end=end,role=role,items=items,lines=lines[start-1:end]))
    sections=sorted(set((x['source_path'],int(x['section_start']),int(x['section_end'])) for x in ix))
    for p,a,b in sections:
        add(p,a,b,'base-P-section',[x['item_id'] for x in ix if x['source_path']==p and int(x['section_start'])==a])
    uses={}
    for x in ix:
        for locator in x['use_locator'].split('; '):
            p,span=locator.rsplit(':',1)
            if p=='BL':p='build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-02/use-decisions.md'
            span=span.replace('end',str(len(read(ROOT/p).splitlines())))
            for part in span.split(','):
                numbers=list(map(int,re.split('[-–—]',part))); a=numbers[0]; b=numbers[-1]
                uses.setdefault((p,a,b),[]).append(x['item_id'])
    for (p,a,b),ids in sorted(uses.items()):add(p,a,b,'base-use-section',ids)
    p='build/cli-construction/m3-cultural-second-resume-20261007-cu/job-01/producer.md'
    for a,b in [(1,18),(28,54)]:add(p,a,b,'CU-P-override', [x['item_id'] for x in ix if x['current_override']])
    p='build/cli-construction/m3-cultural-second-resume-20261007-cu/job-01/use-decisions.md'
    # The successor's use clauses are contiguous and short; retain their conditions.
    add(p,1,len(read(ROOT/p).splitlines()),'CU-use-successor',[x['item_id'] for x in ix if x['current_override']])
    for p in ['data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/adjudication.md','data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md']:
        add(p,1,len(read(ROOT/p).splitlines()),'local-A',[])
    dump(OUT/'supplemental-context.json',blocks)
    print('blocks',len(blocks),'characters',sum(sum(len(s) for s in b['lines']) for b in blocks))

if __name__=='__main__':
    if len(sys.argv)==1:
        assert not (OUT/'output-locks.json').exists(), 'Frozen output: do not overwrite'
        capture()
    else:
        blocks=json.loads((OUT/'supplemental-context.json').read_text(encoding='utf-8'))
        for n,b in enumerate(blocks[int(sys.argv[1]):int(sys.argv[2])],int(sys.argv[1])):
            print('\nBLOCK',n,b['path'],str(b['start'])+'-'+str(b['end']),b['role'])
            for k,line in enumerate(b['lines'],b['start']):
                # Selection rows have already been read individually; this view adds context.
                if b['role']=='base-P-section' and line.lstrip().startswith('|'):continue
                print(str(k)+': '+line)
