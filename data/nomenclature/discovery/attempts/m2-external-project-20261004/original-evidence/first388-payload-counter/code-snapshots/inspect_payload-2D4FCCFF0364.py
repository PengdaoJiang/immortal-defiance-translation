import csv, json, hashlib
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/resume-m2-first388-payload-20261004-e/job-01'
def readtsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
mp=json.loads((ROOT/'data/nomenclature/discovery/r1-20261004-first388.attachment-map.json').read_text(encoding='utf-8'))
src=readtsv(P/'payload/sources.tsv'); claims=readtsv(P/'payload/chinese-origins.tsv')
frag=json.loads((P/'payload/input-dispositions.fragment.json').read_text(encoding='utf-8'))
source_bykey={s['source_key']:s for s in mp['sources']}
groups={g['item_ids'][0]:g for g in frag['dispositions']}
items={r['item_id']:r for r in readtsv(ROOT/'build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv')}
out=[]
for s in src:
    key=s['title'].split('｜',1)[0]; m=source_bykey[key]; cc=[r for r in claims if r['source_id']==s['source_id']]
    out.append({'id':s['source_id'],'key':key,'tags':[s[x] for x in ['tier','source_kind','authority_level','publisher_or_owner']], 'qualification':m['qualification'],'C_record':m['c_source_record'],'limit':m['narrow_limit'],'date':s['accessed_at'],'locator':s['locator'],'claims':list({(r['claim_text'],r['lineage'],r['claim_type']) for r in cc}), 'items':[r['item_id'] for r in cc]})
(JOB/'source-review-view.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf-8')
out=[]
for m in mp['inputs']:
    nom=m['nom_id']; cc=[r for r in claims if r['item_id']==nom]
    out.append({'id':nom,'C':m['c_row'],'actual_keys':[src[int(r['source_id'].split('-')[-1])-1]['title'].split('｜')[0] for r in cc], 'current_note':items[nom]['notes']})
(JOB/'member-review-view.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf-8')
for name in ['first-positive-four','first-remaining-positive']:
    txt=(ROOT/f'data/nomenclature/discovery/r1-20261004-{name}.counter-review.md').read_text(encoding='utf-8')
    # Member/source lines inspected separately; keep all other prose and table rows.
    consumed={m['c_row'] for m in mp['inputs']}|{m['c_source_record'] for m in mp['sources']}
    lines=[l for l in txt.splitlines() if l not in consumed]
    (JOB/f'{name}.context-view.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'sources':len(src),'claims':len(claims),'members':len(out),'groups':len(groups)},ensure_ascii=False))
