"""Narrow source-preserving screen: ASCII-semicolon prefixes, not literary edits."""
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
WORK=Path(__file__).resolve().parent
BASE=ROOT/'build/native-construction/m3-final-single-combination-20261013/candidate-v2-culture-species/composed-output-final'
OUT=WORK/'ascii-semicolon-screen-v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def tsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def rel(p):return p.relative_to(ROOT).as_posix()
def clean(s):return re.sub(r'[*`]', '', s).strip()

def main():
    assert not OUT.exists()
    assert sha(BASE/'output-locks.json')=='E56B1D733DE9950AB2EE10BA929390CF499A7577C26AB60CCE30737CF9AD1125'
    members=tsv(BASE/'candidate-root/materialization/m3-package-membership-after-reservations.tsv')
    selection={r['item_id']:r for r in tsv(BASE/'candidate-root/nomenclature/english-main-selections.tsv')}
    renderings={r['rendering_id']:r for r in tsv(BASE/'candidate-root/nomenclature/rendering-candidates.tsv')}
    files={};rows_by_pkg=Counter();candidates=[];all_semicolon_records=[];nonrow_locators=[]
    for m in members:
        locator=m['selection_locator']
        mt=re.match(r'^(.*?):(\d+|/.*|adopted-operation|inherited-selection:.*)$',locator)
        if not mt:
            nonrow_locators.append({'item_id':m['item_id'],'package':m['package'],'locator':locator,'reason':'no exact selection locator in inherited membership; same-scope preparation supplies exact record'})
            continue
        p=ROOT/mt.group(1)
        if p not in files:
            assert sha(p)==m['selection_source_sha256'],str(p)
            files[p]=p.read_text(encoding='utf-8-sig').splitlines()
        lines=files[p]
        loc=mt.group(2)
        if loc=='adopted-operation':
            obj=json.loads('\n'.join(lines))
            matches=[x for x in obj.get('operations',[]) if x.get('item_id',x.get('selector',{}).get('item_id'))==m['item_id']]
            assert matches,(locator,m['item_id'])
            raw=json.dumps(matches,ensure_ascii=False)
        elif loc.startswith('inherited-selection:'):
            matches=[x for x in lines if m['item_id'] in x]
            raw='\n'.join(matches)
            nonrow_locators.append({'item_id':m['item_id'],'package':m['package'],'locator':locator,'reason':'inherited-selection prose, not a structured head row; all exact item-bearing lines screened','matches':len(matches)})
        elif loc.startswith('/'):
            obj=json.loads('\n'.join(lines))
            for part in loc.split('/')[1:]:obj=obj[int(part)] if isinstance(obj,list) else obj[part]
            raw=json.dumps(obj,ensure_ascii=False)
        else:raw=lines[int(loc)-1]
        rows_by_pkg[m['package']]+=1
        if ';' not in raw:continue
        sel=selection.get(m['item_id'],{})
        rend=renderings.get(sel.get('rendering_id'),{})
        head=sel.get('selected_english_main',m['selected_english_main'])
        if not head:head=rend.get('english_form','')
        # A screen only: retain the entire locked source record, never use split output as a proposed head.
        normalized=clean(raw);nhead=clean(head)
        prefix_hit=bool(nhead and re.search(re.escape(nhead)+r'\s*;',normalized))
        rec={'item_id':m['item_id'],'package':m['package'],'source_locator':locator,'source_sha256':m['selection_source_sha256'],'effective_A_path':m['effective_package_A_path'],'effective_A_sha256':m['effective_package_A_sha256'],'candidate_selected_main':head,'candidate_rendering_english_form':rend.get('english_form'),'locked_source_record':raw,'ascii_semicolon_count':raw.count(';'),'exact_head_followed_by_ascii_semicolon':prefix_hit,'screen_disposition':'same-P comparison needed; no new name inferred' if prefix_hit else 'ASCII semicolon retained in complete source record; no automatic head delta'}
        all_semicolon_records.append(rec)
        if prefix_hit:candidates.append(rec)
    OUT.mkdir(parents=True)
    for name,records in [('all-ascii-semicolon-source-records.jsonl',all_semicolon_records),('exact-head-prefix-differences.jsonl',candidates)]:
        (OUT/name).write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in records),encoding='utf-8')
    report={'mechanical_task_id':'/root/m3_final_combination_astra','scope':'18-package inherited effective selection locators; structured and exact line sources screened with full records retained; listed absent/nonrow locators are not certified as structured-head coverage; no splitting or cleanup of notes','membership_records':len(members),'scanned_records':sum(rows_by_pkg.values()),'nonrow_or_absent_locators':nonrow_locators,'source_files':len(files),'package_records':dict(sorted(rows_by_pkg.items())),'records_with_ascii_semicolons':len(all_semicolon_records),'exact_head_prefix_candidates':len(candidates),'candidate_items':[r['item_id'] for r in candidates],'not_a_literary_decision':True,'script_sha256':sha(Path(__file__))}
    save(OUT/'report.json',report)
    save(OUT/'input-files.json',[{'path':rel(p),'sha256':sha(p)} for p in sorted(files)])
    save(OUT/'output-locks.json',{'mechanical_task_id':'/root/m3_final_combination_astra','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.iterdir()) if p.is_file()]})
    print(json.dumps({'report':report,'output_lock_sha256':sha(OUT/'output-locks.json')},ensure_ascii=False))
if __name__=='__main__':main()
