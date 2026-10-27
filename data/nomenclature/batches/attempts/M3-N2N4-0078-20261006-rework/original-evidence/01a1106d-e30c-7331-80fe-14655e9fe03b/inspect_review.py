import json, hashlib, collections, sys, pathlib

ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
P = ROOT/'build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-01'
OLD = ROOT/'build/cli-construction/m3-0078-complete-producer-20261006-e/job-01'
def readj(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def readl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines()]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
overlay = readl(P/'M3-N2N4-0078-use-adaptation.jsonl')
base = sum([readl(OLD/f'M3-N2N4-0078-usage-adaptation-part-{n:02d}.jsonl') for n in range(1,5)], [])
exclusions = readl(OLD/'M3-N2N4-0078-screened-exclusions.jsonl')
titles = readl(OLD/'M3-N2N4-0078-chapter-title-adaptation.jsonl')
paragraphs = {x['paragraph_id']: x for x in readl(ROOT/'build/manifests/paragraphs.jsonl')}
byid = {x['source_use_id']: x for x in base}

mode = sys.argv[1]
if mode == 'audit':
    handoff=readj(P/'handoff-locks.json')
    locks=[]
    for x in handoff['inputs']+handoff['outputs']:
        actual=sha(ROOT/x['path'])
        locks.append(dict(path=x['path'],expected=x['sha256'],actual=actual,match=actual==x['sha256']))
    errors=[]
    refs=collections.defaultdict(list)
    for i,x in enumerate(overlay,1):
        pid=x.get('paragraph_id')
        if pid:
            p=paragraphs[pid]
            if p['critical_sha256']!=x['source_critical_sha256']: errors.append([i,'paragraph-hash'])
            s=x.get('source_span')
            if s and p['zh_critical'][s['start']:s['end']]!=s['surface']: errors.append([i,'span'])
        u=x.get('source_use_id')
        if u:
            refs[u].append(i)
            o=byid[u]
            for k in ('paragraph_id','item_id','source_span','source_critical_sha256'):
                if x[k]!=o[k]: errors.append([i,'base-mismatch',k])
            if x['predecessor_english_surface']!=o['english_surface_proposal']: errors.append([i,'old-english-mismatch'])
    base_errors=[]
    for x in base+exclusions:
        p=paragraphs[x['paragraph_id']]
        s=x['source_span']
        if p['zh_critical'][s['start']:s['end']]!=s['surface'] or p['critical_sha256']!=x['source_critical_sha256']:
            base_errors.append(x)
    projected=[]
    for x in base:
        overlays=[overlay[i-1] for i in refs[x['source_use_id']]]
        phrases=list(dict.fromkeys(y['producer_english_phrase'] for y in overlays))
        projected.append(dict(source_use_id=x['source_use_id'],paragraph_id=x['paragraph_id'],item_id=x['item_id'],source_span=x['source_span'],base_english=x['english_surface_proposal'],overlay_lines=refs[x['source_use_id']],producer_phrases=phrases or [x['english_surface_proposal']],projection_status='ambiguous-overlays' if len(phrases)>1 else 'phrase-only-not-inline-substitution'))
    (JOB/'base-overlay-comparison.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in projected),encoding='utf-8')
    overlaps={k:v for k,v in refs.items() if len(v)>1}
    relations=[]
    for i,x in enumerate(overlay,1):
        pid=x.get('paragraph_id')
        candidates=[y for y in base if y['paragraph_id']==pid]
        ex=[y for y in exclusions if y['paragraph_id']==pid]
        ref=x.get('source_reference')
        rel=dict(overlay_line=i,record_type=x['record_type'],paragraph_id=pid,source_use_id=x.get('source_use_id'),producer_phrase=x.get('producer_english_phrase',x.get('producer_english_title',x.get('corrected_english_form'))),source_span=x.get('source_span'),source_reference=ref)
        rel['base_rows_in_same_paragraph']=[y['source_use_id'] for y in candidates]
        rel['exclusion_rows_in_same_paragraph']=[dict(source_map_line=y['source_map_line'],source_span=y['source_span'],disposition=y['disposition']) for y in ex]
        if ref and ref in paragraphs.get(pid,{}).get('zh_critical',''):
            z=paragraphs[pid]['zh_critical']; start=z.index(ref)
            rel['literal_reference_span']=dict(start=start,end=start+len(ref),surface=ref)
        relations.append(rel)
    (JOB/'overlay-relations.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in relations),encoding='utf-8')
    heading_checks=[]
    for x in overlay:
        if x['record_type'].startswith('chapter-title'):
            y=next(t for t in titles if t['source_unit_id']==x['source_unit_id'])
            fields={k:x[k]==y[k] for k in ('source_unit_id','declared_chapter','title_zh','source_critical_sha256','source_anchor_sha256','segments')}
            heading_checks.append(dict(source_unit_id=x['source_unit_id'],fields=fields,old_keys=list(y),producer_english=x['producer_english_title'],predecessor_english=y.get('english_title_proposal')))
    result=dict(method='Read-only review projection; no formal pipeline assembly or literary acceptance. Multi-record overlaps are preserved, not auto-resolved. overlay-relations gives scene-level containment separately from source_use_id replacement.',locks=locks,record_types=dict(collections.Counter(x['record_type'] for x in overlay)),base_rows=len(base),base_unique_ids=len(byid),titles=len(titles),exclusions=len(exclusions),overlay_anchor_errors=errors,base_anchor_errors=base_errors,overlapping_source_use_ids=overlaps,ambiguous_english_rows=[x for x in projected if x['projection_status']=='ambiguous-overlays'],heading_checks=heading_checks,unchanged_base_rows_without_explicit_id_overlay=sum(not x['overlay_lines'] for x in projected),explicit_id_overlay_rows=sum(bool(x['overlay_lines']) for x in projected),unique_body_overlay_paragraphs=len({x['paragraph_id'] for x in overlay if 'paragraph_id' in x}))
    (JOB/'mechanical-comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('locks','heading_checks')},ensure_ascii=False,indent=2))
    print('heading_checks',json.dumps(heading_checks,ensure_ascii=False))
    print('locks',len(locks),'matching',sum(x['match'] for x in locks))
elif mode == 'rows':
    a,b=map(int,sys.argv[2:4])
    for i in range(a,b+1):
        x=overlay[i-1]; pid=x.get('paragraph_id'); p=paragraphs.get(pid,{})
        print(f"\n#{i} {x['record_type']} {x.get('source_use_id',x.get('producer_anchor_key',x.get('id','')))} {x.get('item_id','')}")
        print(json.dumps(x,ensure_ascii=False))
        if pid: print(p['zh_critical'])
elif mode == 'compact':
    a,b=map(int,sys.argv[2:4])
    for i in range(a,b+1):
        x=overlay[i-1]; pid=x.get('paragraph_id'); p=paragraphs.get(pid,{})
        s=x.get('source_span'); z=p.get('zh_critical','')
        if s:
            z=z[:s['start']]+'【'+z[s['start']:s['end']]+'】'+z[s['end']:]
        print(f"#{i} {x.get('source_use_id',x.get('producer_anchor_key',''))} {x.get('item_id','')} => {x.get('producer_english_phrase',x.get('producer_english_title',''))}\n{z}")
elif mode == 'context':
    for pid in sys.argv[2:]:
        print(pid,paragraphs[pid]['zh_critical'])
elif mode == 'match':
    term=sys.argv[2]
    for pid,p in paragraphs.items():
        if term in p['zh_critical']: print(pid,p['zh_critical'])
