"""Bounded historical-source, style-lock, and seven-sample naming inventory.

Run from the repository root. Writes only beside this file, never the frozen
paired bundle or formal inputs. Existing pipeline source functions reconstruct
the historical Git patch ledger; no literary or acceptance validator is run.
"""
import csv
import dataclasses
import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline

INPUTS = {}
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(path):
    b = (ROOT/path).read_bytes()
    INPUTS[path] = {"path": path, "sha256": sha(b), "bytes": len(b)}
    return b.decode('utf-8-sig')
def js(path): return json.loads(read(path))
def table(path): return list(csv.DictReader(read(path).splitlines(), delimiter='\t'))
def write(name,text): (OUT/name).write_text(text, encoding='utf-8', newline='\n')
def wj(name,value): write(name,json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def main():
    old = js('data/editorial/history/m4-before-restart-20261018/pilot-approval.json')
    comparisons = js(str((OUT/'source-comparison.json').relative_to(ROOT)).replace('\\','/'))
    selected_ids = {pid for s in old['samples'] for pid in s['source_paragraph_ids']}
    unit_ids = {s['source_unit_id'] for s in old['samples']}
    current_paras = {}
    for line in read('build/manifests/paragraphs.jsonl').splitlines():
        r=json.loads(line)
        if r['source_unit_id'] in unit_ids: current_paras[r['paragraph_id']]=r
    current_units = {r['source_unit_id']:r for r in map(json.loads,read('build/manifests/source-units.jsonl').splitlines()) if r['source_unit_id'] in unit_ids}
    # Recover the last committed source ledger that predates the historical M4.
    revision = '2e43cd0'
    git_args = ['git','show',revision+':data/editorial/patches.json']
    old_patch_bytes = subprocess.check_output(git_args,cwd=ROOT)
    old_patch_path = OUT/'historical-patches.git-2e43cd0.json'
    old_patch_path.write_bytes(old_patch_bytes)
    patch_blob = subprocess.check_output(['git','rev-parse',revision+':data/editorial/patches.json'],cwd=ROOT,text=True).strip()
    read('scripts/novel_pipeline.py')
    config=js('project.json')
    read(config['source_path'])
    _,_,original_lines,_=pipeline.read_and_validate_baseline(config)
    historical_config=dict(config)
    historical_config['patches_path']=str(old_patch_path.relative_to(ROOT)).replace('\\','/')
    records,patchlog=pipeline.apply_patches(original_lines,historical_config)
    historical_text='\r\n'.join(r.text for r in records)+'\r\n'
    historical_hash=sha(historical_text.encode('utf-8'))
    assert historical_hash==old['source_critical_sha256'], (historical_hash,old['source_critical_sha256'])
    corpus=pipeline.segment_corpus(records,original_lines,historical_config)
    hu={u.source_unit_id:dataclasses.asdict(u) for u in corpus.units if u.source_unit_id in unit_ids}
    hp={p.paragraph_id:dataclasses.asdict(p) for p in corpus.paragraphs if p.source_unit_id in unit_ids}
    details=[]
    selected_differences=[]
    full_unit_differences=[]
    for c in comparisons:
        uid=c['source_unit_id']; s=next(s for s in old['samples'] if s['source_unit_id']==uid)
        assert hu[uid]['critical_sha256']==s['source_unit_critical_sha256']
        for pid in s['source_paragraph_ids']:
            before=hp.get(pid); after=current_paras[pid]
            same=before is not None and before['zh_critical']==after['zh_critical']
            d={'sample_id':s['sample_id'],'paragraph_id':pid,'same_content':same,'old':before,'current':after}
            details.append(d)
            if not same: selected_differences.append(d)
        ids={p for p in hp if p.startswith(uid+'-')} | {p for p in current_paras if p.startswith(uid+'-')}
        for pid in sorted(ids):
            before=hp.get(pid); after=current_paras.get(pid)
            if before is None or after is None or before['zh_critical']!=after['zh_critical']:
                full_unit_differences.append({'sample_id':s['sample_id'],'paragraph_id':pid,'is_selected':pid in selected_ids,'old':before,'current':after})
    wj('historical-source-recovery.json',{'method':'read-only Git blob + immutable baseline through current standard apply_patches and segment_corpus; equality to every historical unit hash is asserted before comparison','git_revision':revision,'git_patch_blob':patch_blob,'patch_file':str(old_patch_path.relative_to(ROOT)).replace('\\','/'),'patch_sha256':sha(old_patch_bytes),'historical_critical_sha256':historical_hash,'historical_global_lock_matches':True,'historical_unit_locks_match':7,'selected_paragraphs':details,'selected_content_differences':selected_differences,'complete_selected_unit_differences':full_unit_differences})
    freeze=js('data/editorial/history/m4-before-restart-20261018/style-freeze.json')
    style_records=[]
    specs=[('style_guide_sha256','docs/editorial/translation-style-guide.md','data/editorial/history/integrity-reopen-20260827/translation-style-guide.frozen.md'),('taste_profile_sha256','docs/editorial/taste-profile.md','data/editorial/history/integrity-reopen-20260827/taste-profile.frozen.md'),('pilot_approval_sha256','data/editorial/history/m4-before-restart-20261018/pilot-approval.json','data/editorial/history/integrity-reopen-20260827/pilot-approval.approved.json'),('nomenclature_manifest_sha256','data/nomenclature/manifest.json',None),('termbase_manifest_sha256','data/termbase/corpus-manifest.json',None)]
    for field,current,frozen in specs:
        current_text=read(current)
        h=INPUTS[current]['sha256']
        r={'field':field,'old_lock':freeze[field],'current_path':current,'current_sha256':h,'current_matches_old_lock':h==freeze[field]}
        if frozen:
            frozen_text=read(frozen); fh=INPUTS[frozen]['sha256']
            r.update({'matching_historical_copy':frozen,'historical_copy_sha256':fh,'historical_copy_matches_lock':fh==freeze[field]})
            assert fh==freeze[field]
            if current.endswith('.md'):
                write(field+'.diff.txt',''.join(difflib.unified_diff(frozen_text.splitlines(True),current_text.splitlines(True),fromfile=frozen,tofile=current)))
        style_records.append(r)
    wj('style-dependency-check.json',{'old_freeze_status':freeze['status'],'dependencies':style_records,'historical_pilot_style_lock_matches_frozen_guide':old['style_guide_sha256']==freeze['style_guide_sha256'],'note':'Matching old frozen bytes is historical integrity, not current M4 acceptance. Consumer common-style.md is a separate bounded principle excerpt, not a style-freeze.'})
    items=table('data/nomenclature/items.tsv')
    owners={r['entity_id']:r for r in table('data/termbase/entities.tsv')}
    owners.update({r['term_id']:r for r in table('data/termbase/terms.tsv')})
    renderings=table('data/nomenclature/rendering-candidates.tsv')
    dossiers=table('data/nomenclature/dossiers.tsv')
    receipts={r['receipt_id']:r for r in table('data/governance/task-receipts.tsv')}
    ids_by_sample={
        'PILOT-001':['NOM-000005','NOM-000064','NOM-000107','NOM-000032','NOM-000119','NOM-000026','NOM-000017'],
        'PILOT-002':['NOM-000005','NOM-000056','NOM-000067','NOM-000060','NOM-000202','NOM-000125','NOM-000075'],
        'PILOT-003':['NOM-000005','NOM-000101','NOM-000355','NOM-000503','NOM-000514','NOM-000098','NOM-000505','NOM-000504','NOM-000502','NOM-000006','NOM-000012'],
        'PILOT-004':['NOM-000406','NOM-000093','NOM-000005'],
        'PILOT-005':['NOM-000005','NOM-000760','NOM-000761','NOM-000116','NOM-000034','NOM-000221','NOM-000448','NOM-000014'],
        'PILOT-006':['NOM-000005','NOM-000027','NOM-000385'],
        'PILOT-007':['NOM-000850','NOM-000853','NOM-000852','NOM-000855','NOM-000854','NOM-000505','NOM-000017','NOM-000634','NOM-000774'],
    }
    old_owner_tables={}
    for s in old['samples']:
        path=f"data/editorial/pilots/{s['sample_id']}.producer.md"
        text=read(path)
        start=text.index('## Canonical owners used')
        stop=text.find('\n## ',start+1)
        old_owner_tables[s['sample_id']]=text[start:stop if stop>=0 else None]
    cache={}; naming=[]; use_wanted={}
    for sample,ids in ids_by_sample.items():
        for iid in ids:
            item=next(r for r in items if r['item_id']==iid)
            dos=[r for r in dossiers if r['item_id']==iid and r['stage']=='M3' and r['status']=='accepted']; assert len(dos)==1
            d=dos[0]; p=d['dossier_path']
            if p not in cache: cache[p]=js(p)
            idx,rec=next((i,r) for i,r in enumerate(cache[p]['item_records']) if r['item_id']==iid)
            chain={role:receipts[d[f'{role}_receipt_id']] for role in ['producer','review','adjudication']}
            for rr in chain.values():
                if rr['output_path'] not in INPUTS: read(rr['output_path'])
                assert INPUTS[rr['output_path']]['sha256']==rr['output_sha256']
            use=rec.get('actual_uses') or {}
            for path_field,key_field in [('current_use_asset','source_key_sha256s'),('additional_current_source_asset','additional_source_key_sha256s')]:
                if use.get(path_field):
                    use_wanted.setdefault(use[path_field],set()).update(use.get(key_field) or [])
            naming.append({'sample_id':sample,'item':item,'owner':owners[item['canonical_owner_id']],'approved_renderings':[r for r in renderings if r['item_id']==iid and r['status']=='approved'],'accepted_dossier':d,'P_path':p,'P_sha256':INPUTS[p]['sha256'],'P_pointer':f'/item_records/{idx}','chain_receipts':chain,'current_interface':{k:v for k,v in rec.items() if k not in {'exact_current_projection','effective_inherited_literary_chain','actual_uses'}},'selection_and_promotion':{k:v for k,v in rec.get('exact_current_projection',{}).items() if k in {'selection','promotion','name_analysis'}},'effective_inherited_literary_chain':rec.get('effective_inherited_literary_chain'),'actual_uses':use,'package_limits':cache[p].get('limits')})
    wj('naming-seven-current-records.json',naming)
    extracted=[]; missing=[]; use_resolution=[]
    for asset,keys in sorted(use_wanted.items()):
        found=set()
        for n,line in enumerate(read(asset).splitlines(),1):
            r=json.loads(line)
            key=r.get('association',{}).get('source_key_sha256') or r.get('source_key_sha256') or r.get('source_key')
            if key in keys:
                found.add(key)
                # Keep full current records with an explicit source-unit/paragraph
                # locator in the seven units, not thousands of all-book Wang Lin
                # or generic Dao carriers. The unit match locates evidence only;
                # the item relationship still comes from the structured key.
                source_ids=set(re.findall(r'SU-\d{6}(?:-P\d{4})?',json.dumps(r.get('current_projection',r),ensure_ascii=False)))
                bounded=sorted(x for x in source_ids if x.split('-P')[0] in unit_ids)
                if bounded:
                    extracted.append({'source_asset':asset,'line':n,'record_sha256':sha(line.encode('utf-8')),'source_locators_in_selected_units':bounded,'record':r})
        use_resolution.append({'asset':asset,'declared_distinct_item_keys':len(keys),'keys_found':len(found),'keys_missing':len(keys-found)})
        missing.extend({'asset':asset,'source_key':k} for k in sorted(keys-found))
    wj('current-use-key-resolution.json',{'assets':use_resolution,'missing':missing,'export_scope':'only complete records having an explicit Chinese source locator within the seven source units; non-exported item-level/other-location records remain in formal P assets, not declared non-use'})
    assert not missing, {'missing_count':len(missing),'first_three':missing[:3]}
    write('naming-seven-current-use-records.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in extracted))
    # A Chinese surface scan is a locator only, never inferred ownership/use permission.
    hits=[]
    for item in items:
        if item['research_status']!='approved' or len(item['zh_form'])<2: continue
        pp=[pid for pid in selected_ids if item['zh_form'] in current_paras[pid]['zh_critical']]
        if pp: hits.append({'item_id':item['item_id'],'zh_form':item['zh_form'],'canonical_owner_id':item['canonical_owner_id'],'paragraph_ids':sorted(pp),'context_anchor':item['context_anchor'],'is_already_in_named_inventory':item['item_id'] in {i for ids in ids_by_sample.values() for i in ids},'scope':'surface locator only; does not prove this occurrence belongs to this owner'})
    wj('source-surface-locators-not-permissions.json',hits)
    lines=['# 旧试译命名与当前 M3 依赖盘点（管理用，不发旧译给消费者）','','身份：`/root/m3_final_delivery_verification_sol`。仅七样本中历史P明确列出的命名对象及源文定位，不重审英文选择，不重开M3。相同字符串不是完整许可；current owner、approved REND与原P条件可能不同。','','当前P/C/A的准确路径/hash、item pointer、完整当前接口/继承链/actual_uses/包limits在`naming-seven-current-records.json`；按明确source_key解析并含七个中文单位显式源定位的完整载荷在`naming-seven-current-use-records.jsonl`。不复制王林／道等全书级载荷，不把未导出记录说成non-use；其余仍按正式P路径及结构化key查阅。旧表只用于本次差异盘点，不能发给两组消费者作为答案。','']
    for s in old['samples']:
        sample=s['sample_id']; lines += [f'## {sample}','','### 旧P实际声明的对象', '', old_owner_tables[sample], '', '### 当前正式对象与候选', '', '| item／owner | 中文 | owner 英文 | approved REND | 当前P记录 |','| --- | --- | --- | --- | --- |']
        for r in naming:
            if r['sample_id']!=sample: continue
            lines.append(f"| {r['item']['item_id']}／{r['item']['canonical_owner_id']} | {r['item']['zh_form']} | {r['owner']['en_preferred']} | {'; '.join(x['rendering_id']+': '+x['english_form'] for x in r['approved_renderings'])} | `{r['P_path']}#{r['P_pointer']}` |")
        lines += ['']
    lines += ['## 边界与实际未完成事项','','- 本盘点读完当前49段中文及旧七P的命名表／实际旧英文；没有把旧译文发给新消费者。当前源段另有普通称呼、描写、境界阶段与典故等；`source-surface-locators-not-permissions.json`只是检索位置，不能把子串命中转成owner归属或统一译名。','- 旧003中一代朱雀、第二步、大圆满等原P曾作关系／阶段表达；007中道号、王兄及神通也须依当前有效M3与场景，不能因旧表没有独立条目就推为无命名约束。','- 旧道的TERM-0003定位到NOM-000006，但现有NOM-000015另管同形道；此清单不替消费者判定该句归属。','- 封纹的当前owner是TERM-1344，不得继承旧TERM-0437旧表作当前canonical；元神的owner与approvedREND大小写不同，完整当前接口已原样保留，不自动casefold；蛟龙木雕按完整artifact而不是材质或物种字符串处理。','- 所有列明结构化source_key只做机械解析定位；仅含七单位显式源锚的完整记录导出。本助手不声称重新进行逐条文学审理。共享记录／包级约束不因无直接item key而消失；消费者仍可按P原件现有附件完整读取必要限制。','']
    write('naming-inputs.md','\n'.join(lines))
    wj('inventory-calculations.json',{'samples':len(old['samples']),'selected_paragraphs':len(selected_ids),'same_historical_unit_hashes':sum(c['same_unit_hash'] for c in comparisons),'recovered_historical_global_sha256':historical_hash,'recovered_all_7_unit_hashes_match':True,'selected_content_differences':len(selected_differences),'whole_selected_unit_differences':len(full_unit_differences),'named_sample_references':len(naming),'distinct_named_items':len({r['item']['item_id'] for r in naming}),'extracted_current_use_records':len(extracted),'missing_structured_source_keys':missing,'surface_locators_not_permissions':len(hits)})
    wj('inventory-detail-input-locks.json',{'identity':'/root/m3_final_delivery_verification_sol','inputs':list(INPUTS.values()),'git_blob_dependency':{'revision':revision,'path':'data/editorial/patches.json','git_blob':patch_blob,'sha256':sha(old_patch_bytes)},'read_boundary':'Source manifests/source bytes are mechanically read and hashed;49 current selected paragraphs read in full. Formal P/C/A files hash-read and exact item/receipt/current-use records extracted; no claim of rereading all package literary prose.'})
    print(json.dumps(json.loads((OUT/'inventory-calculations.json').read_text(encoding='utf-8')),ensure_ascii=False))

if __name__=='__main__': main()
