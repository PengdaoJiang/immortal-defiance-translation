"""Read only the dispatched locked inputs; save local inspection material."""
from pathlib import Path
import csv, json, hashlib, collections

ROOT = Path('.')
OUT = Path(__file__).resolve().parent
BASE = ROOT / 'build/cli-construction/m3-effective-consumer-successor-20261011-ex/job-01/build/candidate-combination'
def table(path):
    return list(csv.DictReader(path.open(encoding='utf-8-sig'), delimiter='\t'))
def jl(path):
    return [json.loads(line) for line in path.open(encoding='utf-8') if line.strip()]
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def writej(path, val): path.write_text(json.dumps(val, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

if __name__ == '__main__':
    selections = [x for x in table(BASE/'nomenclature/english-main-selections.tsv') if x['package'] in ('persons','organizations','titles') and not x['standard_owner_id']]
    assert collections.Counter(x['package'] for x in selections)=={'persons':97,'organizations':109,'titles':220}
    ids = {x['item_id'] for x in selections}
    items = {x['item_id']:x for x in table(BASE/'nomenclature/items.tsv')}
    payloads = {x['item_id']:x for x in jl(BASE/'materialization/english-main-selections-with-source-payloads.jsonl')}
    names = collections.defaultdict(list)
    for row in table(BASE/'nomenclature/name-analysis.tsv'): names[row['item_id']].append(row)
    owners = table(BASE/'termbase/entities.tsv')+table(BASE/'termbase/terms.tsv')
    result=[]
    for s in sorted(selections,key=lambda x:x['item_id']):
        item=items.get(s['item_id'],{})
        result.append({'selection':s,'item':item,'name_analysis':names[s['item_id']], 'source_payload':payloads[s['item_id']], 'same_surface_owner_records':[x for x in owners if x.get('zh_canonical',x.get('zh'))==item.get('zh_form','__absent__')]})
    (OUT/'scope-inspection.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in result),encoding='utf-8')
    for pkg in ('persons','organizations','titles'):
        lines=[]
        for x in result:
            s=x['selection'];it=x['item']
            if s['package']!=pkg:continue
            lines.append('\n## '+s['item_id']+' '+it.get('zh_form','[new organization]')+' → '+s['english_main'])
            if it:lines.extend(['中文 '+it['kind']+' '+it['context_anchor'],it['notes']])
            for n in x['name_analysis']:
                if n['status']!='superseded':lines.append('NAME '+json.dumps(n,ensure_ascii=False))
            seen=set()
            for sr in x['source_payload']['source_records']:
                rec=sr['record']
                if sr['route']=='EN01-organizations-37-main-form':
                    lines.append('ORG37 '+json.dumps(rec,ensure_ascii=False));continue
                for ev in rec.get('review_evidence',[]):
                    excerpt=ev.get('excerpt','')
                    if excerpt and excerpt not in seen:
                        seen.add(excerpt);lines.append(str(ev.get('role','P'))+' '+excerpt)
                if sr['route'] not in ('ED03-base-selection','EN01-local-rendering-projection'):lines.append('AFTER '+json.dumps(rec,ensure_ascii=False))
            if x['same_surface_owner_records']:lines.append('同形查找（非复用判断） '+json.dumps(x['same_surface_owner_records'],ensure_ascii=False))
        (OUT/(pkg+'-reading.txt')).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'rows':len(result),'readable_bytes':{p.name:p.stat().st_size for p in OUT.glob('*-reading.txt')},'same_surface_hits':sum(bool(x['same_surface_owner_records']) for x in result)},ensure_ascii=False))
