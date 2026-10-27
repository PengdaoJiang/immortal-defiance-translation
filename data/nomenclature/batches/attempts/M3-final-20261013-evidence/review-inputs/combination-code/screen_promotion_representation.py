"""Exact field screen of the current pipeline's promotion predicate; no renaming."""
import json,sys
from pathlib import Path
from prepare_use_association import sha,js,tsv,save,savejl,rel
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
BASE=WORK/'culture-species-v3';OUT=WORK/'promotion-representation-screen-v1'

def main():
    assert not OUT.exists();assert sha(BASE/'output-locks.json')=='04E011FF4694F89BB637D23CCE02E6E068CF4A9D550F1E2E487BE60BDDAAB8ED'
    sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
    base=BASE/'candidate-root';items={r['item_id']:r for r in tsv(base/'nomenclature/items.tsv')};sels={r['item_id']:r for r in tsv(base/'nomenclature/english-main-selections.tsv')}
    tb={name:tsv(base/'termbase'/f'{name}.tsv') for name in np.TERMBASE_TABLE_SCHEMAS}
    scope={'0079','abilities','artifacts','species','allusions','culture','other','techniques'}
    mismatches=[]
    for m in tsv(base/'materialization/m3-package-membership-after-reservations.tsv'):
        if m['package'] not in scope:continue
        i=m['item_id'];p=np.m3_item_promotion_projection(i,item_owners=items,termbase_tables=tb);owner=p['owner_rows'][0];selected=sels[i]['english_main'];passed=False
        if p['owner_table']=='entities':
            if items[i]['zh_form']==owner['zh_canonical']:passed=owner['status']=='approved' and owner['en_preferred']==selected
            elif p['matching_alias_rows']:passed=any(r['status']=='approved' and r['en_alias']==selected for r in p['matching_alias_rows'])
        else:
            if items[i]['zh_form']==owner['zh']:passed=owner['status']=='approved' and owner['en_preferred']==selected
            elif p['matching_variant_rows']:passed=owner['status']=='approved' and any(r['status']=='approved' for r in p['matching_variant_rows']) and owner['en_preferred']==selected
        if not passed:mismatches.append({'item_id':i,'package':m['package'],'item_zh':items[i]['zh_form'],'selected_english_main':selected,'promotion_projection':p,'result':'current exact-equality promotion predicate false; not a literary error classification'})
    OUT.mkdir();savejl(OUT/'exact-predicate-false-records.jsonl',mismatches)
    save(OUT/'report.json',{'scope_items':1641,'predicate_false_count':len(mismatches),'item_ids':[r['item_id'] for r in mismatches],'code_source':'scripts/novel_pipeline.py:9029-9077','pipeline_sha256':sha(ROOT/'scripts/novel_pipeline.py'),'scope_limit':'Reproduces only the visible canonical_promotions predicate with matched candidate tables; not a substitute for full pipeline QA. Does not reject same-P preserved distinctions or alter fields.','script_sha256':sha(Path(__file__))})
    save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.iterdir()) if p.is_file()]})
    print(json.dumps({'output':rel(OUT),'output_lock_sha256':sha(OUT/'output-locks.json'),'count':len(mismatches),'items':[r['item_id'] for r in mismatches]},ensure_ascii=False))
if __name__=='__main__':main()
