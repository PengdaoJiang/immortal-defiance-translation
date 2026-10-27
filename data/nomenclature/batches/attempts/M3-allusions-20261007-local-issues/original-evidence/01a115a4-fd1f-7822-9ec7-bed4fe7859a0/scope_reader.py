"""Read-only scope navigator. No literary decisions or formal-table writes."""
from pathlib import Path
import csv, json, re, sys, hashlib

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent

def table(name):
    with (ROOT / ('data/nomenclature/' + name + '.tsv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

items = [r for r in table('items') if r['research_status'] != 'deprecated'
         and r['kind'] in ('allusion', 'poetic-compound', 'scripture-or-text')]
ids = {r['item_id'] for r in items}
forms = [r for r in table('forms') if r['item_id'] in ids]
manifest = json.loads((ROOT/'data/nomenclature/manifest.json').read_text(encoding='utf-8-sig'))
screen_path = ROOT / manifest['screening_evidence']['path']
assert digest(screen_path) == manifest['screening_evidence']['sha256']
screen = json.loads(screen_path.read_text(encoding='utf-8-sig'))
groups = [g for g in screen['dispositions'] if ids.intersection(g.get('item_ids', []))]
claims = {r['claim_id']: r for r in table('chinese-origins')}
docs = {}
for fn, key, textkey in [('paragraphs.jsonl','paragraph_id','zh_critical'),
                         ('paratext.jsonl','paragraph_id','zh_critical'),
                         ('source-units.jsonl','source_unit_id','heading_critical'),
                         ('volumes.jsonl','volume_id','heading_critical')]:
    for line in (ROOT/'build/manifests'/fn).read_text(encoding='utf-8-sig').splitlines():
        r = json.loads(line)
        a = r[key] + ('#heading' if textkey == 'heading_critical' else '')
        docs[a] = r[textkey]
surfaces = {r['item_id']: [r['zh_form']] + [f['zh_form'] for f in forms if f['item_id']==r['item_id']] for r in items}

def hits(i):
    return [(a,t) for a,t in docs.items() if any(s in t for s in surfaces[i])]

if __name__ == '__main__':
    command = sys.argv[1]
    chosen = items if len(sys.argv)<3 or command=='anchors' else [r for r in items if int(r['item_id'][4:]) in [int(n) for n in sys.argv[2].split(',')]]
    if command == 'counts':
        total=set()
        for r in items:
            h=hits(r['item_id']);total.update(a for a,t in h)
            print(r['item_id'],r['zh_form'],len(h))
        print('UNIQUE_DOCUMENTS',len(total))
    elif command == 'evidence':
        for r in chosen:
            print('\n',r['item_id'],r['zh_form'],r['notes'])
            for g in groups:
                if r['item_id'] in g.get('item_ids',[]):
                    print('M2',g['group_id'],g['mode'],g.get('limits',''))
                    for cid in g.get('required_claim_ids',[]):
                        c=claims[cid]
                        if c['item_id']==r['item_id']:print('SELECTED',cid,c['claim_text'],c['source_id'],c['locator'])
    elif command == 'read':
        out={}
        for r in chosen:
            for a,t in hits(r['item_id']):out.setdefault(a,[t,[]])[1].append(r['item_id'])
        for a,(t,ii) in sorted(out.items()):print(a,','.join(ii),t)
    elif command == 'anchors':
        for a in sys.argv[2].split(','): print(a,docs.get(a,'MISSING'))
    elif command == 'lock':
        paths=['AGENTS.md','docs/workflow/nomenclature-research.md','data/nomenclature/schema.md',
               'data/governance/schema.md','data/nomenclature/items.tsv','data/nomenclature/forms.tsv',
               'data/nomenclature/manifest.json','data/nomenclature/chinese-origins.tsv',
               'data/research/sources.tsv','data/editorial/m2-chinese-nomenclature-snapshot.json',
               'build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/paratext.jsonl',
               'build/manifests/source-units.jsonl','build/manifests/volumes.jsonl',
               manifest['screening_evidence']['path']]
        payload={'role':'producer','task_id':'01a115a4-fd1f-7822-9ec7-bed4fe7859a0',
                 'identity_source':'this job stdout.jsonl thread.started.thread_id',
                 'item_ids':sorted(ids),'inputs':[{'path':p,'sha256':digest(ROOT/p)} for p in paths],
                 'screening_groups':[{'group_id':g['group_id'],'members':sorted(ids.intersection(g.get('item_ids',[]))),
                    'required_claim_ids':g.get('required_claim_ids',[]),'evidence':g.get('evidence',[]),
                    'inherited_chain':g.get('inherited_chain')} for g in groups]}
        (JOB/'input-locks.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print('locked',len(ids),'items;',len(groups),'relevant groups')
    elif command == 'concordance':
        pattern=re.compile('|'.join(re.escape(s) for s in sorted({s for ss in surfaces.values() for s in ss},key=len,reverse=True)))
        reverse={s:[i for i,ss in surfaces.items() if s in ss] for ss in surfaces.values() for s in ss}
        count=0
        with (JOB/'literal-occurrences.jsonl').open('w',encoding='utf-8') as f:
            for a,t in docs.items():
                if not pattern.search(t):continue
                matches=[{'item_id':i,'surface':s,'offsets':[m.start() for m in re.finditer(re.escape(s),t)]}
                         for s,ii in reverse.items() if s in t for i in ii]
                f.write(json.dumps({'anchor':a,'text':t,'text_sha256':hashlib.sha256(t.encode()).hexdigest().upper(),'matches':matches},ensure_ascii=False)+'\n');count+=1
        print('literal navigation only; no reading assertion',count)
