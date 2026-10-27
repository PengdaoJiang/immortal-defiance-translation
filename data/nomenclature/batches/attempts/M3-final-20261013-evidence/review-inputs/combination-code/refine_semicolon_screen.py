"""Reduce the first mechanical screen to naming fields; preserve all first-pass evidence."""
import csv,json,re
from pathlib import Path
from prepare_use_association import sha,save,jl,rel,tsv
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
OUT=WORK/'ascii-semicolon-screen-v2';OLD=WORK/'ascii-semicolon-screen-v1'

def main():
    assert not OUT.exists()
    assert sha(OLD/'output-locks.json')=='1A72F6ED29D9B17FFDF0FA382A31591A722B21AA2660A632245AD811469A0E19'
    records=jl(OLD/'all-ascii-semicolon-source-records.jsonl');kept=[];outside=[]
    for r in records:
        raw=r['locked_source_record'];fields=[]
        if raw.startswith('{') or raw.startswith('['):
            d=json.loads(raw)
            if isinstance(d,dict):
                for key in ('english_form','producer_selected_english','producer_choice','n3_candidate_assessed'):
                    if isinstance(d.get(key),str):fields.append({'field':key,'value':d[key]})
            # adopted-operation overlays are represented as operation objects, not guessed heads.
            elif isinstance(d,list):
                for n,x in enumerate(d):
                    if x.get('field') in ('/producer_choice','/english_form'):
                        fields.append({'field':str(n)+x['field'],'value':x['new']})
        elif raw.startswith('|'):
            cols=raw.strip().strip('|').split('|')
            if r['package']=='artifacts':fields=[{'field':'primary naming cell','value':cols[0]}]
            elif len(cols)>1:fields=[{'field':'naming choice cell','value':cols[1]}]
        elif '\t' in raw:
            p=ROOT/r['source_locator'].rsplit(':',1)[0]
            header=p.read_text(encoding='utf-8-sig').splitlines()[0].split('\t');d=dict(zip(header,raw.split('\t')))
            for key in ('english_form','english_effective','reviewed_effective_rendering','selected_rendering','P_selected_rendering_adopted'):
                if key in d:fields.append({'field':key,'value':d[key]})
            if 'choice_text' in d:
                choice=d['choice_text'];match=re.search(r'\*\*([^*]+)\*\*',choice)
                if match:fields.append({'field':'choice_text first explicit bold naming fragment','value':match[1]})
        semicolon=[x for x in fields if ';' in x['value']]
        if semicolon:kept.append({**r,'actual_naming_fields':semicolon,'screen_disposition':'exact naming field contains ASCII semicolon; preserve complete field; compare same-P repairs without deriving new choice'})
        elif r['exact_head_followed_by_ascii_semicolon']:outside.append({'item_id':r['item_id'],'package':r['package'],'reason':'prefix hit occurs outside actual structured/primary naming field; no head repair inferred'})
    OUT.mkdir()
    for name,recs in [('actual-naming-field-semicolons.jsonl',kept),('removed-prose-only-prefix-hits.jsonl',outside)]:
        (OUT/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in recs),encoding='utf-8')
    # The 37 additions have their own exact structured adopted-head ledger rather than a membership selection_locator.
    ap=ROOT/'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/item-adjudication.tsv'
    org=tsv(ap);org=[r for r in org if r['scope_type']=='adopted-Chinese-object']
    assert len(org)==37
    additions=[{'local_key':r['local_key'],'head':r['P_selected_rendering_adopted']} for r in org]
    save(OUT/'organizations37-structured-head-screen.json',{'source_path':rel(ap),'source_sha256':sha(ap),'rows':additions,'ascii_semicolon_head_count':sum(';' in r['head'] for r in additions)})
    report={'mechanical_task_id':'/root/m3_final_combination_astra','base_screen_output_lock_sha256':sha(OLD/'output-locks.json'),'actual_naming_fields_with_ascii_semicolon':[{'item_id':r['item_id'],'package':r['package']} for r in kept],'prose_only_prefix_hits_removed':len(outside),'known_same_P_resolution':'Nine culture allusion rows have exact same-P repair lock C66457B8; five grouped place head appearances are covered by same-P five-carrier lock 8FD40832. No new literary choices made.','coverage_limit':'First pass visits all 18 package groups; 37 blank membership locators now resolved via exact adopted organization head ledger. Nineteen inherited place prose locators expose no item-bearing structured head row; their separate same-P source correspondence remains the authoritative specific interface, not falsely certified by this punctuation screen.','script_sha256':sha(Path(__file__))}
    save(OUT/'report.json',report)
    save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.iterdir()) if p.is_file()]})
    print(json.dumps({'output':rel(OUT),'lock_sha256':sha(OUT/'output-locks.json'),'actual_naming_fields':report['actual_naming_fields_with_ascii_semicolon'],'prose_only_removed':len(outside)},ensure_ascii=False))
if __name__=='__main__':main()
