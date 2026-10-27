import json,re,csv
from pathlib import Path
J=Path(__file__).resolve().parent
R=Path(r'.')
W=R/'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03'
AY=R/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03'
inp=json.loads((W/'artifact-inputs.json').read_text(encoding='utf-8-sig'))
items={x['item_id']:x for x in inp['items']}
spec=[('w',39,99,12),('w',125,146,22),('w',186,216,14),('w',274,288,15),('w',342,352,11),('w',394,403,10),('w',463,469,7),('w',531,543,13),('w',579,589,11),('w',631,636,6),('ay',49,75,27),('ay',115,139,25),('ay',177,206,30),('ay',247,278,32),('ay',314,348,35),('ay',374,393,20),('ay',419,429,11),('ay',489,503,15)]
rows=[]
for batch,(tag,a,b,n) in enumerate(spec,1):
    f=(W if tag=='w' else AY)/'artifact-naming.md'
    got=[]
    for line,s in enumerate(f.read_text(encoding='utf-8-sig').splitlines(),1):
        if not a<=line<=b: continue
        if batch==1:
            m=re.match(r'^###\s+(NOM-\d+)\s+(.+)',s)
            if not m: continue
            iid=m[1]; cell=m[2]
        else:
            m=re.match(r'^\|\s+(?:NOM-)?(\d+)\s+([^|]+)\|',s)
            if not m: continue
            iid=f'NOM-{int(m[1]):06}';cell=m[2].strip()
        got.append(iid)
        status='共享组内未见必须返修；受P/C条件约束'
        if iid=='NOM-001107': status='R1主选及理由返修'
        if iid=='NOM-002309': status='R2标签及虚构省译理由返修'
        if iid in ['NOM-001633','NOM-002972','NOM-002534','NOM-001246']: status+='；U1词根同步'
        overlay='AY531–541唯一消费与末节；旧前六批另合AY507–529实际用法补足'
        if iid=='NOM-001140': overlay+='；AY163 Ninety-Nine Fujing Swords，单复依上下文，不限单剑'
        if iid=='NOM-002309': overlay+='；打印条头朱雀圣甲有误，C-R2保 canonical 朱雀铠甲，未改P'
        if iid=='NOM-000864': overlay+='；AY519题名The Great Gate Within Heaven-Defiance!'
        if iid=='NOM-000760': overlay+='；AY99第十八层用the eighteenth level within the seal'
        if iid=='NOM-001666': overlay+='；AY535撤英寸，三寸保度量接口'
        rows.append(dict(item_id=iid,canonical_zh=items[iid]['zh_form'],batch=batch,producer_path=f.relative_to(R).as_posix(),producer_line=line,locked_choice_cell=cell,effective_overlay=overlay,c_review_group=f'review.md第{batch}自然批（中文序号）',c_opinion=status))
    assert len(got)==n,(batch,n,len(got),got)
assert len(rows)==316 and len({x['item_id'] for x in rows})==316
assert {x['item_id'] for x in rows}==set(items)
with (J/'coverage.tsv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
print('coverage',len(rows),'unique',len(set(x['item_id'] for x in rows)))
for r in rows:
    if r['batch']>=9: print(r['batch'],r['item_id'],r['locked_choice_cell'])
