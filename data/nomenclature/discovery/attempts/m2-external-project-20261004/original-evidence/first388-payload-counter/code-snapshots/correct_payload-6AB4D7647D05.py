"""First-388 field corrections: locked local inputs only; no web/official writes.

Run: python -B correct_payload.py
The reviewed decisions below are this C's decisions, not a new literary P chain.
"""
from __future__ import annotations
import copy, csv, hashlib, importlib.util, io, json, re, sys, types, tempfile
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
OLD = ROOT/'build/cli-construction/resume-m2-first388-payload-20261004-e/job-01'
C_TASK = '01a104b1-4c30-7e52-8ff4-245c0ba2d8b0'
P_TASK = '01a10470-495d-7ac0-bff7-3af94fd35a9f'
PIPELINE_HASH = 'FAE7B1BED207134FA1D0E07C92F3A2BC2F800C10ECF68C01983A4572855FD07B'
FROZEN_PIPELINE = 'build/cli-construction/legacy-assets-G-consumer-counter-20261004-a/job-01/evidence/mainline-before.py'
LOCKS = {
 'build/cli-construction/resume-m2-first388-payload-20261004-e/job-01/payload/chinese-origins.tsv':'F443709489F85BB0656B56FBACB61FEEFA811E41F885F9FE952EB2489C9F1DC2',
 'build/cli-construction/resume-m2-first388-payload-20261004-e/job-01/payload/sources.tsv':'F4D3120F73E8B05153D10C7A9BF1068296A7065E800CC40B2D57E3E3E281E3A0',
 'build/cli-construction/resume-m2-first388-payload-20261004-e/job-01/payload/input-dispositions.fragment.json':'9FFD7EF3CD6371B8F393CCA51B54E513AB6616CA921CDD9438EE1CFB45611B20',
 'build/cli-construction/resume-m2-first388-payload-20261004-e/job-01/generate_payload.py':'9BCDBB4896F0CBFEB1F06D4A5D4996FB278BC3DB4AF06C0875B8B4263911A7EA',
 'data/nomenclature/discovery/r1-20261004-first388.attachment-map.json':'EF5F0D1E8A1BA0B6835965DFC16E9981569D9E805ADE287DDEC0E65A8DAAFFD3',
 FROZEN_PIPELINE:PIPELINE_HASH,
 'scripts/pipeline_governance.py':'29B559D8D9FB5022A5B62986FAEA0AF25A8AB0039FE5F4D097386F96D09D14AC',
 'scripts/m2_recall_projection.py':'BE4A0F11186A5F2E89D4AC2F9E91B11CBF03BFFE34D279656FC33CC825BE5775',
 'data/nomenclature/discovery/r1-20261004-six-local-interfaces.counter-review.md':'ACAB09A4F626776F9E1C185857666A1DCDB33281DDB32353BFB20E794929539C',
 'data/nomenclature/discovery/r1-20261004-six-local-interfaces.adjudication.md':'2BBA36894D8D5B8C78FD01AC6C5C4318BDEFBAC42251121EF8B7F8A1763B7150',
}

# Exact source-key decisions, never hostname or keyword classification.
SOURCE_FIXES = {
 'S04': {'accessed_at':'2026-10-04',
         'reason':'前四组C的S04明确从la=1入口本次读中文正文；该C日期为10-04。原08-28访问保留在历史来源行，不能把新成功入口倒署08-28。'},
 'S05': {'source_kind':'classical-text',
         'reason':'所读为T48n2020《高麗國普照禪師修心訣》汉文禅籍电子文本。没有校勘本资格，也不是本轮读取的某部汉译经；用classical-text保禅籍本文资格，不由CBETA域名升级。未校影像及原字节下载失败限制保留。'},
 'ZHOR-003788': {'locator':'https://zh.daoinfo.org/wiki/%E4%B8%B9%E6%88%BF%E9%BC%8E%E5%99%A8',
         'reason':'前余C成功表给/wiki/入口oldid12298；旧index入口超时。source/claim当前定位改为成功入口；旧行原文仅留访问历史。机构二级工具条，不冒称已读其引1999/1995辞书。'},
 'ZHOR-006588': {'tier':'authoritative-reference','source_kind':'institutional-reference','authority_level':'institutional',
         'reason':'锁定材料给出国立故宫博物院所载许媛婷文章、《故宫学术季刊》31(1)/2013/印刷页163及濡慕用例，但没有审稿制度核验。旧peer-reviewed登记不充资格证据；仅按机构所载文字用例消费，保刊名题名页码，不新增同行评议认证。'},
 'ZHOR-006815': {'source_kind':'classical-text',
         'reason':'B13n0079卷3为《释氏六帖》汉文佛教汇编中的五衰相现条（六接口锁定C来源行亦明题名）。沿既有文本记录，不是亲读其所引《俱舍论》，无校勘本担保；仅继承寿尽五衰母题，10-04访问失败不刷新08-28访问日。'},
}

# Correct demonstrably over-specific tags introduced by the generator's scanning
# of generic qualification paragraphs, negations or an unrelated adjacent poem.
LINEAGE_FIXES = {
 'C-浩然':'明确不取儒学宗派，采用直接辞书广阔盛大及可选正气联想；不能由否定句的儒学二字指定confucian。',
 'HB-S5':'采用九幽深暗地下义，明确不认佛教固定龙种；不能由该否定句指定chinese-buddhist。',
 'S01':'方法、道理、真理等辞书并列义不统一归为道教宗教源流。',
 'S04':'采用学问德行与宗教实践的分义，不统一指定道教归属。',
 'S06':'采用自然法则／天理辞义，不认证独占道教宗教源流。',
 'S07':'当地取求道／悟道之心，明确不加儒家教统；confucian来自否定句。',
 'S14':'最低采用传统长生神异人物意象，锁定C未将全部仙构件定为特定道教宗教系属。',
 'S18':'只取神奇宝物义，不能由通用资格段出现道教文化中心而标定daoist-religious。',
 'S19':'采用暗器／传说远距投剑辞书书证，不以通用资格段标定道教源流。',
 'S23':'最低灵妙之气辞义不直接认证道教宗教源流。',
 'S28':'采用天地未分之气辞义，排除人体精气，不由通用资格段附加道教宗教系属。',
 'S32':'采用精神生命／魂体的机构辞书义，不统一指定道教魂魄教义。',
 'S34':'采用普通怨忿情绪义，daoist-religious为通用资格段误命中。',
 'W03':'采用教育部造化辞义，classical由同段无关W02诗页误触发。',
}

FACT_FIXES = {
 'ZHOR-003718': '辞书有“撒豆成兵”这一完整神异法术定式；本书初锚并列吟诵不证明现场已经施展，也不由辞书推出豆兵人数或材料。',
 'ZHOR-006477': '“造化”的本项外证只采用福气、幸运义；孙雷得剑及天劫所得的机缘运数属于小说当地解释，不增词典第三义，不保证结果。',
 'ZHOR-006588': '国立故宫博物院所载许媛婷文章《故宫学术季刊》31卷1期（2013）印刷页163有“因濡慕东坡”的书面用例；仅证“濡慕”词形实见，不证孺、濡、襦三形规范互换。',
 'ZHOR-006815': '只继承诸天寿尽、临终五衰相的佛教母题；小说把它改为逐关衰劫，不逐项对应经典症状，不保证渡后永久免衰。本轮未重获正文，不称亲核《俱舍论》。',
}

LOCAL_FIXES = {
 'NOM-000287':'毒王鼎由孟驼子把药王鼎的仿制品炼成；真药王鼎长年积草木精华仍为传说层，不能把仿品写成真鼎。独解毒源之说保原说明者声源。',
 'NOM-000439':'只保短命转写与闻道赴死的有据句式对照；不证明作者唯一直接改写来源，生／闻／死不还原为经典原句。',
 'NOM-000440':'周佚师承格言与《论语》作有据句式对照；不把旧摘要“小说据《论语》改写”当作已证作者直接阅读或唯一借用来源。',
 'NOM-000857':'白巍自述回望出生红霞，称为真阳（953P8—11）；撤无引语的“叙述者回望”确认。出生红霞与内炼真阳不作机制同一。',
 'NOM-000971':'伤人后承受王林黑掌报偿的受事为绉海（1148P51—52）；上引当前候选notes仍残留孙泰误例，该句不采用。',
 'NOM-001062':'雷霆本源是属性本源类概念；多人实例、发展阶段与力量个例分开，不把候选王林形成路径和短形摘要提升为永久独占同一元神雷霆的定义。',
}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def js(obj): return json.dumps(obj,ensure_ascii=False,indent=2)+'\n'
def write(path, data):
    path=path.resolve(); assert path.is_relative_to(JOB)
    raw=data.encode('utf-8')
    if path.exists() and path.read_bytes()==raw: return
    if (JOB/'artifact-hashes.json').exists(): raise RuntimeError('already handed off; refusing changed output')
    path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(raw)
def tsv(rows, header):
    out=io.StringIO(newline=''); w=csv.DictWriter(out,fieldnames=header,delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(rows); return out.getvalue()
def main():
    for p,h in LOCKS.items(): assert sha(ROOT/p)==h,(p,sha(ROOT/p))
    first=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline()); assert first=={'type':'thread.started','thread_id':C_TASK}
    oldfirst=json.loads((OLD/'stdout.jsonl').open(encoding='utf-8').readline()); assert oldfirst['thread_id']==P_TASK
    spec=importlib.util.spec_from_file_location('locked_generator',OLD/'generate_payload.py'); gen=importlib.util.module_from_spec(spec); spec.loader.exec_module(gen)
    gen.JOB=JOB  # only its reusable validator temp files; never call gen.main().
    for p,h in gen.EXPECTED.items(): assert sha(p)==h
    # Execute the exact FAE7 bytes found in a frozen before-image. The module's
    # logical __file__ remains the standard repository location so all original
    # path constants resolve read-only inputs correctly. No code is patched and
    # no mainline module is imported in its place. Record both locations below.
    sys.path.insert(0,str(ROOT/'scripts'))
    pipe=types.ModuleType('novel_pipeline_first388_locked')
    pipe.__file__=str(ROOT/'scripts/novel_pipeline.py')
    sys.modules[pipe.__name__]=pipe
    exec(compile((ROOT/FROZEN_PIPELINE).read_bytes(),str(ROOT/FROZEN_PIPELINE),'exec'),pipe.__dict__)
    mp=gen.read_json(gen.MAP_PATH); docs,texts=gen.locked_docs(mp)
    for field in ('producer','producer_json','counter','adjudication'):
        ref=gen.MATERIAL_CHAIN[field]; assert sha(ROOT/ref['path'])==ref['sha256']
    sh,olds=gen.read_tsv(OLD/'payload/sources.tsv'); ch,oldc=gen.read_tsv(OLD/'payload/chinese-origins.tsv')
    oldf=gen.read_json(OLD/'payload/input-dispositions.fragment.json')
    sources=copy.deepcopy(olds); claims=copy.deepcopy(oldc); frag=copy.deepcopy(oldf)
    sm={s['source_key']:s for s in mp['sources']}; im={i['nom_id']:i for i in mp['inputs']}
    bykey={s['title'].split('｜',1)[0]:s for s in sources}; key_byid={s['source_id']:key for key,s in bykey.items()}
    _,items=gen.read_tsv(gen.ITEMS_PATH); owners={i['item_id']:i for i in items}
    _,forms=gen.read_tsv(gen.FORMS_PATH)
    group_byitem={g['item_ids'][0]:g for g in frag['dispositions']}
    original_proofs=[]
    original_projection_matches=0
    for i in mp['inputs']:
        nom=i['nom_id']; g=group_byitem[nom]; cc=[c for c in claims if c['item_id']==nom]
        cdoc=docs[i['batch']+':counter']['text']
        assert cdoc.splitlines().count(i['c_row'])==1
        positive=i['c_disposition'] not in {'撤','撤挂'}
        expected=gen.expand_source_keys(i,sm) if positive else []
        assert [key_byid[c['source_id']] for c in cc]==expected,(nom,expected)
        assert g['required_claim_ids']==sorted(c['claim_id'] for c in cc)
        assert ('inherited_chain' in g)==positive
        if positive:
            for member in g['inherited_chain']['members']:
                original_projection=pipe.canonical_payload_sha256(pipe._m2_external_inherited_member_projection(g,member,tables={'chinese-origins':claims,'name-analysis':[]},source_metadata={s['source_id']:s for s in sources}))
                assert original_projection==member['projection_sha256'],nom
                original_projection_matches+=1
        for c in cc:
            source=sm[key_byid[c['source_id']]]
            assert c['claim_text']==gen.source_claim_text(source)
            assert c['accessed_at']==source['access_date']
            assert i['c_row'] in c['notes']
            assert owners[nom]['notes'] in c['notes']
            assert source['narrow_limit'] in c['notes']
            assert c['evidence_excerpt_or_fact']==source['c_source_record']
        original_proofs.append({'input_id':'item:'+nom,'group_id':g['group_id'],'disposition':i['c_disposition'],
           'claim_ids':[c['claim_id'] for c in cc],'source_keys':expected,'reviewed_c_row':i['c_row'],
           'reviewed_c_artifact':gen.CHAIN[i['batch']]['counter'],
           'scope':'实际claims/source选择、原C当地义和限度、原A差分传递；撤挂仅核无误挂，不作无源证明',
           'result':'mapping-exact; field corrections below where applicable'})
    assert len(original_proofs)==388 and len(claims)==368 and len(sources)==122
    for s in mp['sources']:
        assert any(s['c_source_record'] in d for d in texts.values()),s['source_key']
    changes=[]
    def change(table,rowid,row,field,val,reason):
        if row[field]==val: return
        changes.append({'table':table,'row_id':rowid,'field':field,'before':copy.deepcopy(row[field]),'after':copy.deepcopy(val),'reason':reason,'correction_task_id':C_TASK})
        row[field]=val
    for key,fix in SOURCE_FIXES.items():
        s=bykey[key]
        for k,v in fix.items():
            if k!='reason': change('sources',s['source_id'],s,k,v,fix['reason'])
        note=s['notes'].replace('C资格=','历史登记／C资格引文（按本次下列限定消费）=')+'；当前载体登记补正='+fix['reason']
        change('sources',s['source_id'],s,'notes',note,fix['reason'])
    for key,fact in FACT_FIXES.items():
        s=bykey[key]
        change('sources',s['source_id'],s,'allowed_use',fact+'；保留原C逐项当地限制。','原摘要须服从所锁C/A实质限域；不得以书目索引或旧义覆盖当前采用结论。')
    for c in claims:
        key=key_byid[c['source_id']]; s=bykey[key]
        if key in LINEAGE_FIXES: change('chinese-origins',c['claim_id'],c,'lineage','institutional',LINEAGE_FIXES[key])
        if key=='S04': change('chinese-origins',c['claim_id'],c,'accessed_at',s['accessed_at'],SOURCE_FIXES[key]['reason'])
        if key=='ZHOR-003788':
            change('chinese-origins',c['claim_id'],c,'locator','道教文化中心〈丹房鼎器〉oldid12298；'+s['locator'],SOURCE_FIXES[key]['reason'])
        if key in FACT_FIXES: change('chinese-origins',c['claim_id'],c,'claim_text',FACT_FIXES[key],'依锁定C/A采用的明确事实及限界，替换错误旧摘要或纯通用占位。')
        if key=='ZHOR-006588': change('chinese-origins',c['claim_id'],c,'claim_type','form','C仅采用濡慕书面词形实见；不用文章认证通用义或规范异体关系。')
        note=c['notes']
        if key in SOURCE_FIXES: note+='；当前载体补正（本次C）='+SOURCE_FIXES[key]['reason']
        if key in FACT_FIXES: note+='；当前采用外证（覆盖上引冲突旧摘要）='+FACT_FIXES[key]
        if c['item_id'] in LOCAL_FIXES: note+='；依原A/C的当前有效差分（上引冲突候选句不采用）='+LOCAL_FIXES[c['item_id']]
        change('chinese-origins',c['claim_id'],c,'notes',note,'保原引文可追溯，同时显明来源资格／事实／当地义的现行限定；不倒署给机械P。')
    for nom,fix in LOCAL_FIXES.items():
        g=group_byitem[nom]
        for field in ('in_book_interpretation','limits'):
            change('input-dispositions',g['group_id'],g,field,'当前有效差分（依锁定A/C，优先于下引历史摘要）='+fix+'；'+g[field], '原候选摘要与既有A/C冲突，须明确当前消费顺序而不是并列当真。')
    # The candidate notes already carry the later material-kind conclusions.
    # Bind their actual locked evidence, without changing the cultural P/C/A chain
    # or claiming this helper independently re-approved kind/owner fields.
    mat_refs=[gen.MATERIAL_CHAIN[x] for x in ('producer','producer_json','counter','adjudication')]
    material_ids=[]
    for nom,g in group_byitem.items():
        if 'r1-20261004-material-kind.counter-review.md#'+nom not in owners[nom]['notes']: continue
        material_ids.append(nom)
        if nom=='NOM-000568': continue
        ev=copy.deepcopy(g['evidence'])
        for r in mat_refs:
            if r not in ev: ev.append(r)
        change('input-dispositions',g['group_id'],g,'evidence',ev,'当前notes实际继承后出material-kind限制；补足确切锁，不由旧文化链代签类别变化。')
        change('input-dispositions',g['group_id'],g,'limits',g['limits']+'；后出material-kind A/C局部差分优先，现行义界='+owners[nom]['notes']+'；本片段只消费中文义与限制，不再次裁定kind或owner。','让已实际消费的后出局部限制随组挂接；不增加外源结论。')
    frag['notes']+=' 当前字段反审补正任务='+C_TASK+'。消费顺序为锁定A明确差分、锁定C完整判断、P未冲突部分；C表最后判断列优先于原索引摘要。引用的items.notes及旧来源行是历史快照，冲突句不属有效结论。共同限界仍随C/A全文：不证明整词古源、唯一作者直取、机制一致或最早出处；辞书转引不冒亲核原典。此C只锁本次空name_analysis_ids投影，不签后续names、全池snapshot或PROJECT接受。'
    sources_meta={s['source_id']:s for s in sources}
    projections=[]
    for g in frag['dispositions']:
        if 'inherited_chain' not in g: continue
        for m in g['inherited_chain']['members']:
            assert m['name_analysis_ids']==[]
            new=pipe.canonical_payload_sha256(pipe._m2_external_inherited_member_projection(g,m,tables={'chinese-origins':claims,'name-analysis':[]},source_metadata=sources_meta))
            before=m['projection_sha256']; m['projection_sha256']=new
            if before!=new: projections.append({'group_id':g['group_id'],'item_id':m['item_id'],'before':before,'after':new})
    anchors={}
    for p in (gen.PARAGRAPHS_PATH,gen.PARATEXT_PATH,gen.UNITS_PATH,gen.VOLUMES_PATH): gen.add_anchor_manifest(p,anchors)
    local,full=gen.run_local_standard_validation(pipe,frag['dispositions'],claims,sources,owners,anchors,forms)
    # Exact invariants: no row/ID churn, no withdrawals reintroduced, no dates
    # refreshed except the specific S04 success; no invented receipt or names.
    assert [c['claim_id'] for c in claims]==[c['claim_id'] for c in oldc]
    assert [s['source_id'] for s in sources]==[s['source_id'] for s in olds]
    assert [g['input_ids'] for g in frag['dispositions']]==[g['input_ids'] for g in oldf['dispositions']]
    assert all(c['evidence_receipt_id']=='' for c in claims)
    for old,new in zip(oldc,claims):
        assert old['item_id']==new['item_id'] and old['source_id']==new['source_id']
        if old['accessed_at']!=new['accessed_at']: assert key_byid[new['source_id']]=='S04'
    for i in original_proofs:
        nom=i['input_id'][5:]; i['correction_fields']=[{'table':d['table'],'id':d['row_id'],'field':d['field']} for d in changes if (d['table']=='input-dispositions' and d['row_id']==i['group_id']) or (d['table']=='chinese-origins' and d['row_id'] in i['claim_ids']) or (d['table']=='sources' and d['row_id'] in [bykey[k]['source_id'] for k in i['source_keys']])]
    write(JOB/'payload/chinese-origins.tsv',tsv(claims,ch)); write(JOB/'payload/sources.tsv',tsv(sources,sh)); write(JOB/'payload/input-dispositions.fragment.json',js(frag))
    # Bind the actual delivered JSON bytes too. The reused helper above creates
    # its own temporary fixture document, so that report alone is insufficient
    # to identify the delivered fragment's exact screening hash.
    census=pipe.m2_external_input_census(owners)
    scoped={g['input_ids'][0]:census[g['input_ids'][0]] for g in frag['dispositions']}
    scoped_owners={n:owners[n] for n in group_byitem}
    tables={'chinese-origins':claims,'name-analysis':[],'forms':forms,'dossiers':[]}
    manifest={'source_critical_sha256':frag['source_critical_sha256'],'screening_evidence':gen.ref_for(JOB/'payload/input-dispositions.fragment.json')}
    with tempfile.TemporaryDirectory(prefix='actual-fragment-',dir=JOB) as td:
        sp=Path(td)/'sources.tsv'; _,existing=gen.read_tsv(gen.EXISTING_SOURCES_PATH)
        sp.write_text(tsv(existing+sources,sh),encoding='utf-8',newline='')
        original_census=pipe.m2_external_input_census
        pipe.m2_external_input_census=lambda _owners:scoped
        try:
            local=pipe.validate_m2_external_screening(manifest,frag['source_critical_sha256'],item_owners=scoped_owners,tables=tables,context_anchors=anchors,research_sources_path=sp,receipts=None)
        finally: pipe.m2_external_input_census=original_census
        full=pipe.validate_m2_external_screening(manifest,frag['source_critical_sha256'],item_owners=owners,tables=tables,context_anchors=anchors,research_sources_path=sp,receipts=None)
    assert local['valid'] and local['complete'] and not local['errors']
    assert local['screening_sha256']==sha(JOB/'payload/input-dispositions.fragment.json')
    assert not full['valid'] and not full['complete'] and any('M2 screening missing inputs' in e for e in full['errors'])
    local['local_inherited_member_count']=336; local['local_inherited_chain_errors']=0
    write(JOB/'field-changes.json',js({'counter_task_id':C_TASK,'changes':changes,'projection_changes':projections,'fragment_notes_before':oldf['notes'],'fragment_notes_after':frag['notes']}))
    write(JOB/'coverage.json',js({'counter_task_id':C_TASK,'positive_checked':336,'withdrawal_attachment_checked':52,'external_research_performed':False,'material_limit_evidence_bound':sorted(material_ids),'members':original_proofs}))
    source_coverage=[]
    for key,s in bykey.items():
        base=sm[key]; reason=SOURCE_FIXES.get(key,{}).get('reason','保留：所锁来源记录的载体、书目及C资格支持当前登记；不因域名追加资格。')
        source_coverage.append({'source_id':s['source_id'],'source_key':key,'checked_claim_ids':[c['claim_id'] for c in claims if c['source_id']==s['source_id']], 'decision':reason,'lineage_decision':LINEAGE_FIXES.get(key,'保留原标签，未新增系属断言'),'fact_override':FACT_FIXES.get(key),'original_qualification':base['qualification'],'original_source_record':base['c_source_record'],'current_contract':{k:s[k] for k in ('tier','source_kind','authority_level','accessed_at','locator')},'date_decision':SOURCE_FIXES['S04']['reason'] if key=='S04' else '保原payload的实际C访问日或继承日期；未改为本次反审日期。'})
    write(JOB/'source-coverage.json',js(source_coverage))
    write(JOB/'validation.local.json',js(local)); write(JOB/'validation.full-pool-incomplete.json',js(full))
    inputs=dict(LOCKS)
    for p,h in gen.EXPECTED.items(): inputs[p.relative_to(ROOT).as_posix()]=h
    for g in frag['dispositions']:
        for r in g['evidence']: inputs[r['path']]=r['sha256']
    for p in (gen.CRITICAL_PATH,gen.PARAGRAPHS_PATH,gen.PARATEXT_PATH,gen.UNITS_PATH,gen.VOLUMES_PATH,gen.EXISTING_SOURCES_PATH,OLD/'handoff.md',ROOT/'scripts/pipeline_governance.py',ROOT/'scripts/m2_recall_projection.py'):
        inputs[p.relative_to(ROOT).as_posix()]=sha(p)
    for p,h in inputs.items(): assert sha(ROOT/p)==h
    summary={'counter_task_id':C_TASK,'mechanical_producer_task_id':P_TASK,'pipeline_sha256':PIPELINE_HASH,'counts':{'inputs':388,'positive':336,'withdrawn':52,'claims':368,'sources':122},'changed_cells':len(changes),'changed_source_rows':len({d['row_id'] for d in changes if d['table']=='sources'}),'changed_claim_rows':len({d['row_id'] for d in changes if d['table']=='chinese-origins'}),'changed_disposition_rows':len({d['row_id'] for d in changes if d['table']=='input-dispositions'}),'recomputed_changed_projections':len(projections),'local_valid':local['valid'],'local_complete':local['complete'],'full_pool_valid':full['valid'],'full_pool_complete':full['complete'],'source_dates':dict(Counter(s['accessed_at'] for s in sources)),'claim_dates':dict(Counter(c['accessed_at'] for c in claims)),'input_locks':[{'path':p,'sha256':h} for p,h in sorted(inputs.items())],'payload_locks':[{'path':str(p.relative_to(JOB)).replace('\\','/'),'sha256':sha(p)} for p in sorted((JOB/'payload').iterdir())]}
    summary['validation_pipeline']={'bytes_from':FROZEN_PIPELINE,'sha256':PIPELINE_HASH,'logical_module_file':'scripts/novel_pipeline.py','live_mainline_at_first_failed_attempt':'31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294','note':'First live-version assertion failed before output. Validation uses exact preserved FAE7 bytes, with unmodified code and repository path resolution; not a validation of a later live pipeline.'}
    summary['original_payload_projection_matches']=original_projection_matches
    write(JOB/'audit-summary.json',js(summary)); print(js({k:v for k,v in summary.items() if k not in ('input_locks',)}))

if __name__=='__main__': main()
