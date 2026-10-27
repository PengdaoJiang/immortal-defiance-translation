"""Read-only source navigation; extracted rows are candidates, never read judgments."""
import csv, hashlib, json, pathlib, sys

ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def table(name):
    return list(csv.DictReader((ROOT / name).open(encoding='utf-8-sig'), delimiter='\t'))

def document(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8-sig'))

def setup():
    items = [x for x in table('data/nomenclature/items.tsv') if x['kind'] == 'ability' and x['research_status'] != 'deprecated']
    ids = {x['item_id'] for x in items}
    navpath = 'build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl'
    nav = [json.loads(l) for l in (ROOT / navpath).read_text(encoding='utf-8-sig').splitlines()]
    nav = [x for x in nav if x['current_kind'] == 'ability' and x['research_status'] != 'deprecated']
    assert {(x['item_id'],x['current_zh_form']) for x in nav} == {(x['item_id'],x['zh_form']) for x in items}
    manifest = document('data/nomenclature/manifest.json')
    screening = document(manifest['screening_evidence']['path'])
    data = {'items':items,'navigation':nav, 'manifest':manifest}
    paths = ['AGENTS.md','docs/workflow/nomenclature-research.md','data/nomenclature/schema.md','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl','build/manifests/paratext.jsonl','data/nomenclature/items.tsv','data/nomenclature/manifest.json','data/editorial/m2-chinese-nomenclature-snapshot.json',navpath,manifest['screening_evidence']['path']]
    for name in ['forms','chinese-origins','english-precedents','dossiers']:
        path='data/nomenclature/'+name+'.tsv'
        paths.append(path)
        data[name]=[x for x in table(path) if x['item_id'] in ids]
    data['screening']=[x for x in screening['dispositions'] if ids.intersection(x.get('item_ids',[])) or any('item:'+i in x.get('input_ids',[]) for i in ids)]
    sourceids={x['source_id'] for x in data['chinese-origins']+data['english-precedents'] if x.get('source_id')}
    data['sources']=[x for x in table('data/research/sources.tsv') if x['source_id'] in sourceids]
    paths.append('data/research/sources.tsv')
    data['input_locks']=[{'path':p,'sha256':digest(ROOT/p)} for p in paths]
    (JOB/'inputs.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    corpus=[]
    for name in ['paratext','paragraphs']:
        corpus.extend({'anchor':p['paragraph_id'],'text':p['zh_critical'],'source_line':p['source_line']} for p in (json.loads(l) for l in (ROOT/('build/manifests/'+name+'.jsonl')).read_text(encoding='utf-8-sig').splitlines()))
    corpus.extend({'anchor':p['source_unit_id']+'#heading','text':p['heading_critical'],'source_line':p['source_line_start']} for p in (json.loads(l) for l in (ROOT/'build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines()))
    corpus.sort(key=lambda p:p['source_line'])
    forms={i['item_id']:{i['zh_form']}|{f['zh_form'] for f in data['forms'] if f['item_id']==i['item_id']} for i in items}
    candidates=[]
    for p in corpus:
        matches={i:sorted(f for f in fs if f in p['text']) for i,fs in forms.items() if any(f in p['text'] for f in fs)}
        if matches:
            candidates.append(dict(p,index=len(candidates)+1,matches=matches))
    with (JOB/'candidate-passages.jsonl').open('w',encoding='utf-8') as f:
        for p in candidates:f.write(json.dumps(p,ensure_ascii=False)+'\n')
    print(json.dumps({'items':len(items),'forms':len(data['forms']),'screening_groups':len(data['screening']),'candidate_passages':len(candidates),'characters':sum(len(p['text']) for p in candidates)},ensure_ascii=False))

def main():
    mode=sys.argv[1]
    if mode=='setup':return setup()
    d=json.loads((JOB/'inputs.json').read_text(encoding='utf-8'))
    if mode=='notes':
        start,end=map(int,sys.argv[2:4])
        for k,x in enumerate(d['items'][start-1:end],start):
            print(k,x['item_id'],x['zh_form'],x['context_anchor']);print(x['notes'])
            for f in d['forms']:
                if f['item_id']==x['item_id']:print('FORM',f['form_id'],f['zh_form'],f['context_anchor'],f['notes'])
            for c in d['chinese-origins']:
                if c['item_id']==x['item_id'] and c['status']=='supported':print('ZH',c['claim_id'],c['source_id'],c['locator'],c['claim_text'])
        return
    if mode=='read':
        start,end=map(int,sys.argv[2:4])
        for p in (json.loads(l) for l in (JOB/'candidate-passages.jsonl').read_text(encoding='utf-8').splitlines()):
            if start<=p['index']<=end:print(str(p['index'])+' '+p['anchor']+' '+p['text'].strip())
        return
    if mode in ('focused','remaining'):
        start,end=map(int,sys.argv[2:4])
        broad={'NOM-000011','NOM-000014','NOM-000033','NOM-000036','NOM-000048','NOM-000066','NOM-003175','NOM-000076','NOM-001015','NOM-000248','NOM-000249','NOM-002578','NOM-000534'}
        ps=[json.loads(l) for l in (JOB/'candidate-passages.jsonl').read_text(encoding='utf-8').splitlines()]
        ps=[p for p in ps if p['index']>2400 and (bool(set(p['matches'])-broad)==(mode=='focused'))]
        print(mode.upper(),'NAVIGATION ONLY',len(ps),'not a reading certificate')
        for k,p in enumerate(ps[start-1:end],start):print(('F' if mode=='focused' else 'R')+str(k)+' / '+str(p['index'])+' '+p['anchor']+' '+p['text'].strip())
        return
    if mode=='anchors':
        wanted=set(sys.argv[2:]); chapters={a.split('-P')[0] for a in wanted}
        for name in ['paratext','paragraphs']:
            for p in (json.loads(l) for l in (ROOT/('build/manifests/'+name+'.jsonl')).read_text(encoding='utf-8-sig').splitlines()):
                if p['paragraph_id'] in wanted or p['source_unit_id'] in wanted:print(p['paragraph_id'],p['zh_critical'].strip())

if __name__=='__main__':main()
