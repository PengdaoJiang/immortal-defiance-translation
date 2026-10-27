"""Bounded read-only navigation and audit; no literary/pipeline acceptance.
All newly written evidence is confined to this script's job directory.
"""
from pathlib import Path
import json, csv, re, sys, hashlib
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
BASE=ROOT/'build/cli-construction'
DIRS={'BL':BASE/'m3-techniques-cultural-producers-20261007-bl/job-02',
      'BZ':BASE/'m3-local-final-and-long-resume-20261007-bz/job-04',
      'CU':BASE/'m3-cultural-second-resume-20261007-cu/job-01',
      'DA':BASE/'m3-four-ready-successor-counters-20261007-da/job-01'}
def js(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def corpus():
    out=[]
    for f in ['paragraphs','paratext']:
        for line in (ROOT/f'build/manifests/{f}.jsonl').open(encoding='utf-8-sig'):
            r=json.loads(line);out.append((r['source_line'],r['paragraph_id'],r['zh_critical']))
    for line in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8-sig'):
        r=json.loads(line);out.append((r['source_line_start'],r['source_unit_id']+'#heading',r['heading_critical']))
    return sorted(out)
def events():return [json.loads(l) for l in (DIRS['DA']/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()]
def audit():
    cc={a:t for _,a,t in corpus()};ev=[];full=set();web=[]
    for e in events():
        it=e.get('item',{})
        if e['type']!='item.completed':continue
        if it.get('type')=='web_search':
            web.append(it);continue
        if it.get('type')!='command_execution':continue
        out=it.get('aggregated_output','');anchors=set(re.findall(r'(?:SU-\d{6}-P\d{4}|PT-\d{6}-P\d{4}|SU-\d{6}#heading)',out))
        exact=sorted(a for a in anchors if a in cc and (a+' '+cc[a]) in out)
        full.update(exact)
        ev.append({'id':it['id'],'command':it['command'],'exit_code':it.get('exit_code'),
                   'output_characters':len(out),'truncation_marker':bool(re.search(r'(?:tokens truncated|Warning: truncated output|output truncated)',out,re.I)),
                   'complete_source_paragraphs_exactly_present':exact,
                   'other_anchor_mentions_not_counted':sorted(anchors-set(exact))})
    nav=js(DIRS['CU']/'reading-navigation.json')['current_complete_paragraph_navigation']
    result={'old_C':'01a1169e-ffe6-77e3-954b-a7ee374feb7e','stdout_sha256':sha(DIRS['DA']/'stdout.jsonl'),
            'method':'Match exact anchor + complete zh_critical text in completed event output; command success, anchor mention, row count and shortened print are not reading. This establishes displayed bytes only, not mental reading or C completion.',
            'full_source_paragraphs_displayed':sorted(full),'count':len(full),'command_events':ev,'web_access_events':web,
            'web_limit':'web_search events preserve action, URL, title and snippet, usually Total lines; no full returned page text. Inherit access occurrence and authored DA judgments only; do not certify full page reading from these logs.',
            'CU_navigation_comparison':{k:{'navigation_count':len(v),'exact_displayed_in_DA':len(set(v)&full),'not_exact_displayed_in_DA':sorted(set(v)-full)} for k,v in nav.items()}}
    (JOB/'inherited-evidence-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('DA source complete displayed paragraphs',len(full))
    print('truncated events',[x['id'] for x in ev if x['truncation_marker']])
    for k,v in result['CU_navigation_comparison'].items():print(k,v['navigation_count'],v['exact_displayed_in_DA'],len(v['not_exact_displayed_in_DA']))
    checks=[]
    h=js(DIRS['CU']/'handoff-locks.json')
    for base,entries in [(DIRS['CU'],h['outputs']),(ROOT,js(DIRS['CU']/'input-locks.json')['inputs'])]:
        for r in entries:
            p=base/r['path'];observed=sha(p);checks.append({'path':p.relative_to(ROOT).as_posix(),'expected':r['sha256'],'observed':observed,'same':observed==r['sha256']})
    (JOB/'input-lock-checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('CU handoff',sha(DIRS['CU']/'handoff-locks.json'))
    print('input/output checks',len(checks),'mismatch',[x for x in checks if not x['same']])
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='audit':audit()
    elif mode=='doc':
        d,f,a,b=sys.argv[2:];ls=(DIRS[d]/f).read_text(encoding='utf-8-sig').splitlines()
        for i,l in enumerate(ls,1):
            if int(a)<=i<=int(b):print(f'{i}: {l}')
    elif mode=='event':
        for e in events():
            i=e.get('item',{})
            if e['type']=='item.completed' and i.get('id') in sys.argv[2:]:
                print(i.get('id'),i.get('command',''))
                print(i.get('aggregated_output',json.dumps(i,ensure_ascii=False)))
    elif mode=='span':
        spans=[]
        for spec in sys.argv[2:]:
            u,v=spec.split(':');a,b=map(int,v.split('-'));spans.append((f'SU-{int(u):06d}-P',a,b))
        for _,anchor,t in corpus():
            if any(anchor.startswith(u) and a<=int(anchor.split('-P')[1])<=b for u,a,b in spans):print(anchor,t)
    elif mode=='query':
        pat,a,b=sys.argv[2:];rows=[r for r in corpus() if re.search(pat,r[2])]
        for _,anchor,t in rows[int(a):int(b)]:print(anchor,t)
        print('TOTAL',len(rows),'SLICE',a,min(int(b),len(rows)))
