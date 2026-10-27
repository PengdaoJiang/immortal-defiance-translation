"""Read-only inspection of the locked L499B package. No external requests."""
import sys
sys.dont_write_bytecode = True
import csv, json, hashlib, importlib.util
from pathlib import Path
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/resume-m2-late219-payload-20261004-f/job-01'
spec = importlib.util.spec_from_file_location('locked_producer', P / 'generate_payload.py')
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def tsv(path):
    with path.open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f, delimiter='\t'))
CLAIMS = tsv(P/'payload/chinese-origins.tsv')
SOURCES = tsv(P/'payload/sources.tsv')
FRAGMENT = json.loads((P/'payload/input-dispositions.fragment.json').read_text(encoding='utf-8'))
MAPS = {c['name']: json.loads((ROOT/c['path']).read_text(encoding='utf-8')) for c in p.MAPS}
ITEMS = {r['item_id']: r for r in tsv(p.ITEMS_PATH)}
def locks():
    entries = [
      (P/'handoff.md', '5E03801031E136213119529582A15A607083B042B311649C363B967A265C29D6'),
      (P/'generate_payload.py', '9C11EDDA8A9ADE9138363832F1CF626D8C566B00BB099A0DD9BC6C8AFDA509AF'),
      (P/'payload/chinese-origins.tsv', '0084EB61A162AFA548994A98869E00DD555D921915B2CC59E7F92AC02F35960D'),
      (P/'payload/sources.tsv', 'A4906C5F6084232AFE321B005E7594C49A0DE2D97ADBA815541E42ABC4F53619'),
      (P/'payload/input-dispositions.fragment.json', '9CD7EE6DE9B08887972A5FFB81C1DB3F427A2154BA25A3E4ACD95D031D6D1744'),
      (p.PIPELINE_PATH, p.TASK_PIPELINE_SHA256), (p.ITEMS_PATH,p.TASK_ITEMS_SHA256),
      (p.FORMS_PATH,p.TASK_FORMS_SHA256), (p.CRITICAL_PATH,p.TASK_CRITICAL_SHA256)]
    for c in p.MAPS:
        entries += [(ROOT/c['path'],c['sha256']), (ROOT/c['p']['path'],c['p']['sha256'])]
        entries += [(ROOT/x['path'],x['sha256']) for x in MAPS[c['name']]['locks'].values()]
    entries += [(ROOT/x['path'],x['sha256']) for x in (p.COSMOLOGY_A,p.COSMOLOGY_C)]
    out = []
    for path, expected in entries:
        actual = digest(path)
        out.append({'path':path.relative_to(ROOT).as_posix(),'sha256':actual,'expected':expected,'match':actual==expected})
    assert all(x['match'] for x in out), out
    return out
if __name__=='__main__':
    mode = sys.argv[1]
    if mode=='locks':
        print(json.dumps(locks(),ensure_ascii=False,indent=2))
    elif mode=='matrix':
        batch = sys.argv[2]
        lo, hi = (int(x) for x in sys.argv[3:5]) if len(sys.argv)>3 else (0,999)
        for row in MAPS[batch]['inputs'][lo:hi]:
            ident = p.input_id(row,batch)
            group = next(g for g in FRAGMENT['dispositions'] if ident in g['item_ids'])
            print(p.c_row(row,batch))
            delta=row.get('adjudication_delta',row.get('a_overlay_differences',[]))
            if delta: print('A:',json.dumps(delta,ensure_ascii=False))
            print('GROUP',group['mode'],group['required_claim_ids'],'anchor',group['local_anchors'])
            for cl in CLAIMS:
                if cl['item_id']==ident:
                    src=next(s for s in SOURCES if s['source_id']==cl['source_id'])
                    print(cl['claim_id'],src['source_id'],cl['lineage'],src['title'],'=>',cl['claim_text'])
            print('SELECT',p.selected_keys(row,batch,p.map_sources(MAPS[batch],batch),ident))
    elif mode=='sources':
        lo,hi = map(int,sys.argv[2:4])
        for s in SOURCES[lo:hi]: print(json.dumps(s,ensure_ascii=False))
    elif mode=='item':
        ident='NOM-'+sys.argv[2].zfill(6)
        for batch,doc in MAPS.items():
            for r in doc['inputs']:
                if p.input_id(r,batch)==ident: print('MAP',json.dumps(r,ensure_ascii=False,indent=2))
        print('ITEM',json.dumps(ITEMS[ident],ensure_ascii=False))
        print('GROUP',json.dumps(next(g for g in FRAGMENT['dispositions'] if ident in g['item_ids']),ensure_ascii=False,indent=2))
        for c in CLAIMS:
            if c['item_id']==ident: print('CLAIM',json.dumps(c,ensure_ascii=False))
