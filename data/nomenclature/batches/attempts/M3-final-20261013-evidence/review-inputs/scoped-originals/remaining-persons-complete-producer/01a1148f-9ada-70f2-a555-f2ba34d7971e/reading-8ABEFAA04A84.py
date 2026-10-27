"""Read-only witness selection/recall aid. No literary decisions or formal projection."""
import csv, json, hashlib, pathlib, collections, argparse, re
ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).parent
def table(p):
    return list(csv.DictReader((ROOT/p).open(encoding='utf-8-sig'), delimiter='\t'))
def js(p):
    return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):
    return hashlib.sha256((ROOT/p).read_bytes()).hexdigest().upper()
EX1='build/cli-construction/m3-reviewed-representation-20261007-n/job-01/items.json'
EX2='build/cli-construction/m3-reviewed-representation-20261007-n/job-03/item-decisions.jsonl'
excluded={x['item_id'] for x in js(EX1)['items']}
excluded|={json.loads(l)['item_id'] for l in (ROOT/EX2).read_text(encoding='utf-8').splitlines()}
excluded|={'NOM-'+s.zfill(6) for s in '5 22 429 509 652 774 794 834 956 1017 1204 1417 1430 1431 1522'.split()}
items=[x for x in table('data/nomenclature/items.tsv') if x['research_status']!='deprecated' and x['kind'] in ('person-name','alias','nickname','epithet') and x['item_id'] not in excluded]
ids={x['item_id'] for x in items}
forms=[x for x in table('data/nomenclature/forms.tsv') if x['item_id'] in ids]
names=[x for x in table('data/nomenclature/name-analysis.tsv') if x['item_id'] in ids and x['status']!='superseded']
origins=[x for x in table('data/nomenclature/chinese-origins.tsv') if x['item_id'] in ids and x['status']=='supported']
surfaces=collections.defaultdict(set)
for x in items: surfaces[x['item_id']].add(x['zh_form'])
for x in forms: surfaces[x['item_id']].add(x['zh_form'])
paras=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8')]
paras += [json.loads(l) for l in (ROOT/'build/manifests/paratext.jsonl').open(encoding='utf-8')]
paras += [{'paragraph_id':q['source_unit_id']+'#heading','zh_critical':q['heading_critical']} for q in (json.loads(l) for l in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'))]
p=argparse.ArgumentParser();p.add_argument('mode');p.add_argument('--ids',default='');p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int,default=40);p.add_argument('--extra',default='');p.add_argument('--skip-global',type=int,default=0);p.add_argument('--skip-ids',default='');a=p.parse_args()
selected={('NOM-'+x.zfill(6) if x.isdigit() else x) for x in a.ids.split(',')} if a.ids else ids
if a.mode=='evidence':
    for i in items:
        if i['item_id'] in selected:
            ident=i['item_id'];print(json.dumps({'item':i,'names':[x for x in names if x['item_id']==ident], 'forms':[x for x in forms if x['item_id']==ident], 'origins':[x for x in origins if x['item_id']==ident]},ensure_ascii=False))
elif a.mode=='counts':
    for i in items:
        ss=surfaces[i['item_id']];pp=[q for q in paras if any(s in q['zh_critical'] for s in ss)]
        print(i['item_id'],i['zh_form'],len(pp),sum(len(q['zh_critical']) for q in pp),sep='\t',flush=True)
elif a.mode=='read':
    ss=set().union(*(surfaces[i] for i in selected))
    if a.extra:ss.update(a.extra.split(','))
    pp=[q for q in paras if any(s in q['zh_critical'] for s in ss)]
    if a.skip_global:
        allss=set().union(*surfaces.values())
        done={q['paragraph_id'] for q in [q for q in paras if any(s in q['zh_critical'] for s in allss)][:a.skip_global]}
        pp=[q for q in pp if q['paragraph_id'] not in done]
    if a.skip_ids:
        ds=set().union(*(surfaces['NOM-'+s.zfill(6)] for s in a.skip_ids.split(',')))
        pp=[q for q in pp if not any(s in q['zh_critical'] for s in ds)]
    print('RECALL_PARAGRAPHS',len(pp),'WINDOW',a.start,a.stop,'SURFACE_COUNT',len(ss))
    for n,q in enumerate(pp[a.start:a.stop],a.start):
        print(n,q['paragraph_id'],q['zh_critical'])
elif a.mode=='capture':
    manifest=js('data/nomenclature/manifest.json');screen=js(manifest['screening_evidence']['path'])
    paths=['AGENTS.md','docs/workflow/nomenclature-research.md','data/nomenclature/schema.md','data/nomenclature/manifest.json','data/editorial/m2-chinese-nomenclature-snapshot.json','build/zh-critical.txt','build/manifests/paragraphs.jsonl',EX1,EX2,'data/nomenclature/items.tsv','data/nomenclature/name-analysis.tsv','data/nomenclature/forms.tsv','data/nomenclature/chinese-origins.tsv',manifest['screening_evidence']['path']]
    out={'status':'input selection only; no N2-N4 acceptance or reading claim','items':items,'forms':forms,'name_analysis':names,'supported_chinese_claims':origins,'input_locks':[{'path':q,'sha256':sha(q)} for q in paths]}
    (JOB/'input-selection.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('captured',len(items),'items',len(forms),'forms',len(origins),'supported Chinese claims')
