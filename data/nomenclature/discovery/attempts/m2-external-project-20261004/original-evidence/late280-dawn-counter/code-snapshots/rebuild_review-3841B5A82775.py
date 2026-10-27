#!/usr/bin/env python3
"""Reproduce the late280 C replacement from frozen P bytes and explicit C decisions.

Persistent artifacts are emitted by apply_patch only. No network, no helper tasks,
no receipt/state writes. --check is read-only; --validate uses the locked standard
validator and its temporary directory inside this job.
"""
from __future__ import annotations
import argparse
import copy
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import types
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
PJOB = ROOT / 'build/cli-construction/resume-m2-late280-payload-20261004-f/job-01'
CID = '01a104f8-58b0-7011-865b-271d4b87265a'
PID = '01a104b4-6a44-7561-8522-f4b03213ce0f'
PIPELINE_SHA = '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294'
P_LOCKS = {
 'handoff.md':'EC8097A0A6347356FD5A6BD85DB6C83717E0344D2FE2BAED902A69B02E0D64DF',
 'generate_payload.py':'25CD307BF64C5E79093C9ECA717282703D057B339605303C1987FEE206ABCBA2',
 'payload/chinese-origins.tsv':'E422A83DBC9448F64CD20237ECF5AFB446B3CDBD4E242BF55D8B9CDB6576234F',
 'payload/sources.tsv':'4153867CE99ACC539315AB62CC2B30C80AD8A910BB2492D9515399387DF4AC93',
 'payload/input-dispositions.fragment.json':'F7C18CCBB318B6AC0770C494BC5C9BF30E99F81D75F6A70BA620EEACBE09228B',
 'payload/census.tsv':'4993B669EAED27DB01B12EAAA5ADBFD7134C37AB20612BE5D65471BF7FB8D870',
}
REMOVED = {'ZHOR-011342','ZHOR-011343','ZHOR-011344','ZHOR-011345'}
COMPARISON_NOTE = '仅作比较／辨义，不主张直接借用、源流或对象同一。'
ORDINARY_NOTE = '只按本项C/A明定的词义或名称背景使用，不外推小说机制或身份。'

# Explicit literary judgments after reading locked C/A. These are source-use
# classifications, never a determination of a fictional object's religion.
LINEAGE = {1:'institutional',2:'institutional',8:'institutional',20:'institutional',
 24:'institutional',29:'institutional',32:'institutional',34:'institutional',
 41:'institutional',58:'classical'}
FACTS = {
 6:'辞书记录灵犀为传说中神异犀牛之角，角中白纹贯通；本项仅取神异犀角与纹理背景，不取后起情意相通义。',
 25:'《性命要旨·性命篇上》所见转录连续段以性命合一、神气入窍、性命双修为语境，写“凡道是顺。仙道是逆。顺行有生有死。逆修万劫常存。”；仅与本书逆修者和天道／天劫关系作反差辨义。',
 32:'教育部“化身”义1后半记人或事物转化出的形象，义3记变换身形；NOM-002292仅采用这两处的一般转化／显现对照，佛菩萨邻义不采用。',
 42:'识典所标《云笈七签》“北斗九星职位总主”可读段以魂神、魄精、魄灵等名目描述北斗诸星；仅供星辰魂灵名目的有限比较。',
 46:'《梦溪笔谈》卷七月将名解释的“余按”段提出天魁与斗魁第一星的联系；此页复核S18同一目标短句，不是现代星表或两个独立古本。',
 58:'教育部“乾坤”条列天地借称；本批只取天地义及名称宏阔语感，不采用两卦配型、阴阳、男女、夫妇、日月等其他邻义。',
}
DAO_FACTS = {
 2293:'教育部“道”条所列道理、法则等义，可为本项所悟之道提供一般理法词义参照；不证明小说道念的修炼机制。',
 2325:'教育部“道”条所列思想、观念等义，可为本项所持之道提供一般词义参照；不把道性立为传统普遍教义。',
 2329:'教育部“道”条所列道理、法则等义，可为本项理法／所悟之道提供一般词义参照；悟道及论道机制仍由小说。',
 2576:'教育部“道”条所列道理、法则等义，可为本项理法／所悟之道提供一般词义参照；不由辞义认证求道之术的术效。',
 2780:'教育部“道”条的方法、技艺等义可作“道术”的一般词义参照；不据教义邻义建立传统道派或小说术法机制。',
 3011:'教育部“道”条的方法、技艺等义可作本项一般词义参照；不将道与法的小说分类解释成统一传统教义。',
}
COMPARISONS = {2292:{'C'},2602:{'L'},2647:{'S'},2648:{'S'},2796:{'R'},
 2956:{'GD'},2557:{'K'},3223:{'S13'}}

# Replace only conflicting current-notes projections; full locked member rows,
# A deltas and original fields remain available in field-changes.json.
LOCAL = {
 665:'四圣宗为书内大宗；以968P15明列朱雀、玄武、青龙、白虎四支作为组合称名的书内桥。组织实力、分支史及首代朱雀子来历保其原话语资格，不由655P34首锚传闻单独推出全名单或宗教共源。',
 2498:'真龙是当地蛟龙完全蜕变后的阶段，龙丹为小说机制；不把蛟视为装饰或假龙，不继承旧ZHOR-004401的真假对照说。外部龙、蛟背景只作名称辨义。',
 2514:'1008P39为贝罗称朱雀是封界四大圣兽之一；首锚未列全名单。仅朱雀直挂FB-C02、FB-C03，其余兽组只保共享背景入口；封界身份及王林觉醒根源不由辞书确认。',
 2551:'1061P28保王林的感受及“似乎”，P29保雷龙类比；天下火之权利的控制范围属于小说当地表述，不写成经外证担保的无条件拥有全部火力。',
 2552:'1063P19天运子称天运四灵只差朱雀灵，当地另三灵未列；不借其他显形补齐首锚名单，不追加外源。',
 2571:'1195P27朱雀为火所生属书内传说，P28保真伪未定；P32三次觉醒者称天地之火灵及其号令火术另列为小说表述。外源仅供朱雀与火的背景，不证族源、出生或觉醒门槛。',
 2709:'882P20天灵上五彩凤凰挡击，P23受连指击溃，P29回称凤灵护身；不沿旧摘要的眉心记号化火焰凤凰、抓碎说。凤凰名形可用，火鸟别称仅作词族比较，不证该场火焰、再生或朱雀同种。',
 3127:'1867P7首锚由绿魔使者判断获得天牛魂认可；融合、魂铠及暂获力量沿书内。天牛辞义仅作同形排误；使者常义不扩为力量授权，不补传话外交或抽象使命。',
 3143:'1070P10—12七芒归一、三木甲彼此碰撞后“好似”卦象，保借运成道的当地表述。卦词条只作符号／卜筮语域及视觉称名背景，不据三木甲推三爻、八卦配型或实际占问。',
 2236:'蚊魂香是气味诱兽的可耗香料；魂字未证抽魂或魂材，不把“蚊魂”认作来源材料，不补香仪史。',
 2240:'离魂丹当地只证丹药形态、品阶及赔礼；不从药名补离体药效，不制造古代同名丹，撤H。',
 2253:'矾珊璐称“魂魔舟主魂帆”，王林称“鬼脸帆”；保持两个说话者及舟帆关系，保“帆”不改“幡”，不由主魂帆异称补魂词源。',
 2278:'当地证青年所养八面噬魂虫待成熟；不从名称断定八面形貌或实际吞魂能力，H对当前定义无新增益，不认现实虫类。',
 2707:'王林辨出皇子体内的黑蛇为怨气所化之灵，判断其已吞掉寄主魂魄；他据经验将此与以人饲养、积聚怨气相联，后来又辨出三名已炼化的怨灵。删除本项“修士元神为根”断言；S34仅作情绪义对照，不把怨气、寄主魂魄、怨灵归为一物或传统固定类。',
 2796:'木冗将夜始祖的尸傀称为飞天罗刹，并把其灵性与眼前阿呆作比较；不以“吴宇尸傀”替换当地受比者，不在本片段重裁身份。罗刹整体音译及凶异意象可比较，不把尸傀定为佛教恶鬼或把飞天牵成天人。',
 2813:'保藤化元以黑旗收存亲族魂魄、毁旗威胁及人物说明；仅H辨义，不挂新符幡来源S4／S5或旧落魂旗担保。89P53保源字“黑棋”，本片段不确认讹字，不动M1补丁。',
 2864:'锁国已两年又五个月；再等半年后若仍无所获才炼化宣武国，是附条件的打算，不是已完成事实。四角分身及神识封锁属于小说，不由轮回心识背景认证术法。',
 2993:'空之魂此处空指星空，保王珊珊回忆师尊所说的声源；不作佛教空性，不把北斗九星魂灵名目S挂到整片星域。只保H有用辨义。',
 2695:'此处为仿九转炼仙诀，仿法实际只有三转；一转称金仙之力，另保运转后锐痛等当地限制，不混写原诀九转层制。仙字仅作仙属／超凡成分比较，不定传统金仙阶位或能量。',
 2782:'保玄罗观察、评价的声源：道承道古血脉，仙承仙人术法，七道本源另列；不把道仙双修套成传统道教加仙法体系，不以D泛挂，X只保仙属成分。',
 3080:'984P33由胡娟说明不灭灵决第八层，保“若无意外”即将突破的条件；逐处保“灵决”原字，不写成已突破，不接不生灭教义。',
 3112:'仙罡之修由仙罡大陆地名限定；保持王林推衍与大胆猜测的声源和资格，不将推衍直接写成已认证事实，不因仙字确认实际仙人资格，撤X泛挂。',
 3217:'水道子称“太阿罗”并述凶兽化人，来者自报为化形之修，自报句另作“大阿罗”；逐处保声源及原字，不校改，不据仙魔妖传统替当地断物种。',
 3261:'1440P36称所持为丹药，P37用于饲养天道；A26只保药物型丹的区别，不证明丹从何炼成、传统同名古方或人体外服法。',
}

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def digest(p): return sha(p.read_bytes())
def jtext(x): return json.dumps(x,ensure_ascii=False,indent=2)+'\n'
def readjson(p): return json.loads(p.read_text(encoding='utf-8'))
def readtsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f,delimiter='\t'); return r.fieldnames,list(r)
def tsv(header,rows):
    f=io.StringIO(newline=''); w=csv.DictWriter(f,fieldnames=header,delimiter='\t',lineterminator='\n')
    w.writeheader(); w.writerows(rows); return f.getvalue()
def nid(i): return 'NOM-%06d'%i
def sid(i): return 'SRC-M2-L499A-%03d'%i
def runtime(job,expected):
    with (job/'stdout.jsonl').open(encoding='utf-8') as f: first=json.loads(f.readline())
    assert first['type']=='thread.started' and first['thread_id']==expected,first
    req=readjson(job/'request.json')
    return {'path':(job/'stdout.jsonl').relative_to(ROOT).as_posix(),'first_event':first,
      'first_event_canonical_sha256':sha(jtext(first).encode()),
      'requested_model':req['requested_model'],'requested_effort':req['requested_effort'],
      'identity_basis':'thread.started only; request owner is not a signature'}

def emit(path,text,check):
    target=(JOB/path).resolve(); target.relative_to(JOB)
    assert target.name not in {'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
    data=text.encode('utf-8')
    if target.exists():
        if target.read_bytes()!=data: raise RuntimeError('Existing bytes differ; refusing overwrite: '+path)
        return
    if check: raise RuntimeError('Missing reproduction artifact: '+path)
    # Invoke only the local apply_patch implementation, never codex exec.
    exe=Path(readjson(JOB/'request.json')['args'][0]); assert exe.name=='codex.exe' and exe.is_file()
    lines=text.splitlines(); done=[]
    while lines:
        chunk=[]; length=0
        while lines and (not chunk or length+len(lines[0])<18000):
            line=lines.pop(0); chunk.append(line); length+=len(line)+2
        if not done:
            patch='*** Begin Patch\n*** Add File: '+target.as_posix()+'\n'+'\n'.join('+'+x for x in chunk)+'\n*** End Patch\n'
        else:
            patch='*** Begin Patch\n*** Update File: '+target.as_posix()+'\n@@\n '+done[-1]+'\n'+'\n'.join('+'+x for x in chunk)+'\n*** End of File\n*** End Patch\n'
        result=subprocess.run([str(exe),'--codex-run-as-apply-patch',patch],capture_output=True,text=True,encoding='utf-8')
        if result.returncode: raise RuntimeError(result.stdout+result.stderr)
        done+=chunk
    assert target.read_bytes()==data,('apply_patch bytes mismatch',path)

def differences(before,after,path=''):
    result=[]
    if isinstance(before,dict) and isinstance(after,dict):
        assert set(before)==set(after),(path,'unexpected field addition')
        for k in before: result+=differences(before[k],after[k],path+'/'+k)
    elif isinstance(before,list) and isinstance(after,list) and len(before)==len(after) and all(isinstance(x,dict) for x in before):
        for i,(a,b) in enumerate(zip(before,after)):result+=differences(a,b,path+'/'+str(i))
    elif before!=after:result.append({'field':path,'before':before,'after':after})
    return result

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--check',action='store_true'); parser.add_argument('--validate',action='store_true')
    args=parser.parse_args()
    locks={str((PJOB/k).relative_to(ROOT)).replace('\\','/'):v for k,v in P_LOCKS.items()}
    for k,v in P_LOCKS.items(): assert digest(PJOB/k)==v,k
    assert digest(ROOT/'scripts/novel_pipeline.py')==PIPELINE_SHA
    locks['scripts/novel_pipeline.py']=PIPELINE_SHA
    p=types.ModuleType('locked_late280_producer'); p.__file__=str(PJOB/'generate_payload.py')
    exec(compile((PJOB/'generate_payload.py').read_text(encoding='utf-8'),p.__file__,'exec'),p.__dict__)
    for path,h in p.LOCKS.items():assert digest(ROOT/path)==h,path
    locks.update(p.LOCKS)
    runtime_p=runtime(PJOB,PID); runtime_c=runtime(JOB,CID)
    assert readjson(PJOB/'request.json')['status']=='completed'
    chains={}; rows={}
    for config in p.MAPS:
        doc=readjson(ROOT/config[1]); chain=p.load_chain(config[0],doc,config); chains[config[0]]=chain
        for role in ('P','C','A'):locks[chain[role]['path'] if 'path' in chain[role] else chain[role]['ref']['path']]=chain[role]['sha256']
        for row in doc['inputs']:
            rows[p.iid(row)]=(config,doc,row,chain)
    oh,oldclaims=readtsv(PJOB/'payload/chinese-origins.tsv'); sh,oldsources=readtsv(PJOB/'payload/sources.tsv')
    ch,oldcensus=readtsv(PJOB/'payload/census.tsv'); olddoc=readjson(PJOB/'payload/input-dispositions.fragment.json')
    assert len(rows)==len(olddoc['dispositions'])==280
    claims=[copy.deepcopy(x) for x in oldclaims if x['claim_id'] not in REMOVED]
    sources=copy.deepcopy(oldsources); doc=copy.deepcopy(olddoc); census=copy.deepcopy(oldcensus)
    source_meta={x['source_id']:x for x in sources}; original_source={x['source_id']:x for x in oldsources}
    for i in (16,17,20,29):
        r=source_meta[sid(i)]; r['accessed_at']='2026-10-04'
        r['notes']+='；本次载荷C补正：结构化访问日为既锁C于2026-10-04的核验；2026-08-28原访问留在上述历史记录，不改署本次C亲访。'
        if i==17:r['notes']+=' A27承接先前C成功核页及后出C检索局部；后出C直接正文请求失败，不冒报成功重开。'
    urls={38:'https://zh.daoinfo.org/index.php?title=%E6%B0%A3&variant=zh-hans',39:'https://zh.daoinfo.org/wiki/%E6%B0%A3'}
    for i,url in urls.items():
        r=source_meta[sid(i)]; r['locator']=url
        before,mark,tail=r['notes'].partition('source-map-json=')
        before=before.replace('%E6%B0%94','%E6%B0%A3')
        r['notes']=before+('原锁图快照（其中简体题名URL误录不作为有效入口）='+tail if mark else '')
        r['notes']+='；本次载荷C按锁SOUL74/C第49行补正实际成功入口='+url+'；oldid1706只是所见页尾标识；固定oldid入口超时，不作成功入口。'
    for i,fact in FACTS.items():
        r=source_meta[sid(i)]; _,sep,limit=r['allowed_use'].partition('；C限制：'); assert sep
        r['allowed_use']='C窄事实：'+fact+sep+limit
    source_meta[sid(49)]['publisher_or_owner']='香港太空馆'
    source_meta[sid(63)]['publisher_or_owner']='中国国家航天局（刊载；转载来源《科技日报》）'
    comp_by_item={nid(i):set(v) for i,v in COMPARISONS.items()}
    for r in claims:
        i=int(r['source_id'][-3:]); item=int(r['item_id'][-6:]); src=source_meta[r['source_id']]
        key=src['title'].split('｜')[0].split('/',1)[1]
        comp=i==44 or key in comp_by_item.get(r['item_id'],set()) or COMPARISON_NOTE in r['claim_text']
        if comp:comp_by_item.setdefault(r['item_id'],set()).add(key)
        if i in LINEAGE:r['lineage']=LINEAGE[i]
        if i in (16,17,20,29):r['accessed_at']=src['accessed_at']
        if i in urls:r['locator']=urls[i]
        fact=DAO_FACTS[item] if i==18 else FACTS.get(i)
        if fact is not None:r['evidence_excerpt_or_fact']=fact
        if fact is not None or comp:
            r['claim_text']=r['evidence_excerpt_or_fact']+'；'+(COMPARISON_NOTE if comp else ORDINARY_NOTE)
        if comp:r['notes']=r['notes'].replace(ORDINARY_NOTE,COMPARISON_NOTE)
    assert len(claims)==291 and {x['claim_id'] for x in oldclaims}-{x['claim_id'] for x in claims}==REMOVED
    by_item={item:[r for r in claims if r['item_id']==item] for item in rows}
    pipe=p.load_pipeline(); p.JOB=JOB
    maps_by_item={r['item_id']:r for r in census}
    for g in doc['dispositions']:
        item=g['item_ids'][0]; config,md,row,chain=rows[item]
        crow=p.c_member(chain['C']['text'],item); assert crow and p.clean(crow[1]) in g['in_book_interpretation']
        for e in g['evidence']:
            assert digest(ROOT/e['path'])==e['sha256'],e['path']; locks[e['path']]=e['sha256']
        nr=maps_by_item[item]; ii=int(item[-6:]); effective=by_item[item]
        if ii==2514:
            nr['adopted_source_keys']='FB-C02,FB-C03'
            g['rationale']=re.sub(r'采用来源键=[^；]+','采用来源键=FB-C02,FB-C03',g['rationale'])
            g['rationale']+=' 本次载荷C撤去将共享兽组展开为本项直挂的ZHOR-011342—011345；其余兽组只留既锁背景入口。'
        keys=sorted(set(nr['comparison_source_keys'].split(','))-{''} | comp_by_item.get(item,set()))
        nr['comparison_source_keys']=','.join(keys)
        g['rationale']=re.sub(r'比较／辨义键=[^；]+','比较／辨义键='+(','.join(keys) or '无'),g['rationale'])
        if keys and '比较材料不证明小说对象同一或直接源流' not in g['limits']:
            g['limits']+='；比较材料不证明小说对象同一或直接源流'
        if ii in LOCAL:
            prefix,sep,rest=g['in_book_interpretation'].partition('；锁C原成员行='); assert sep
            g['in_book_interpretation']='当前词形='+nr['zh_form']+'；按既裁C/A落实的本项中文解释='+LOCAL[ii]+sep+rest
        g['required_claim_ids']=sorted(r['claim_id'] for r in effective)
        if g['mode']=='reuse':
            mem=g['inherited_chain']['members'][0]
            mem['claim_ids']=g['required_claim_ids']; mem['source_ids']=sorted({r['source_id'] for r in effective})
            mem['projection_sha256']=pipe.canonical_payload_sha256(pipe._m2_external_inherited_member_projection(
                g,mem,tables={'chinese-origins':claims,'name-analysis':[]},source_metadata=source_meta))
        else:assert not effective and not g['required_claim_ids']
    assert Counter(g['mode'] for g in doc['dispositions'])=={'reuse':179,'no-additional-external':101}
    assert not [r for r in claims if r['source_id']==sid(40)]
    assert not any('cbeta' in r['locator'].lower() for r in sources)
    assert all(source_meta[sid(i)]['source_kind']=='institutional-reference' for i in (17,27,38,39,40))
    assert all(r['source_id'] in source_meta for r in claims)
    claimchanges=[]; sourcechanges=[]; groupchanges=[]; censuschanges=[]
    newclaim={r['claim_id']:r for r in claims}
    for r in oldclaims:
        if r['claim_id'] in REMOVED:claimchanges.append({'id':r['claim_id'],'action':'withdraw-from-effective-payload','before':r,'after':None})
        else:
            delta=differences(r,newclaim[r['claim_id']])
            if delta:claimchanges.append({'id':r['claim_id'],'action':'revise','changes':delta})
    for before,after in zip(oldsources,sources):
        delta=differences(before,after)
        if delta:sourcechanges.append({'id':before['source_id'],'changes':delta})
    for before,after in zip(olddoc['dispositions'],doc['dispositions']):
        delta=differences(before,after)
        if delta:groupchanges.append({'id':before['group_id'],'item_id':before['item_ids'][0],'changes':delta})
    for before,after in zip(oldcensus,census):
        delta=differences(before,after)
        if delta:censuschanges.append({'id':before['item_id'],'changes':delta})
    checked_inputs=[]
    for nr,g in zip(census,doc['dispositions']):
        assert nr['item_id']==g['item_ids'][0]
        chain=rows[nr['item_id']][3]; crow=p.c_member(chain['C']['text'],nr['item_id'])
        checked_inputs.append({'item_id':nr['item_id'],'zh_form':nr['zh_form'],'mode':g['mode'],
          'checked_scope':'逐正向核锁C/A采用事实、适用、价值、限制、登记及claim对应' if g['mode']=='reuse' else '仅核既裁撤挂／无需另源的正确投影及不误回流；不证明穷尽无源',
          'C_path':chain['C']['ref']['path'],'C_member_line':crow[0],'C_member_text':p.clean(crow[1]),
          'A_path':chain['A']['ref']['path'],'A_delta':p.clean(p.a_delta(rows[nr['item_id']][2])),
          'claim_ids':','.join(g['required_claim_ids']),'adopted_keys':nr['adopted_source_keys'],
          'comparison_keys':nr['comparison_source_keys'],'withdrawn_keys':nr['withdrawn_source_keys'],
          'local_projection_repaired':'yes' if int(nr['item_id'][-6:]) in LOCAL else 'no',
          'new_external_access':'none'})
    claimdelta={r['id']:r for r in claimchanges}; sourcedelta={r['id']:r for r in sourcechanges}
    checked_claims=[{'claim_id':r['claim_id'],'item_id':r['item_id'],'source_id':r['source_id'],
      'disposition':claimdelta[r['claim_id']]['action'] if r['claim_id'] in claimdelta else 'retain-with-locked-limits',
      'effective':str(r['claim_id'] not in REMOVED).lower(),
      'changed_fields':','.join(x['field'] for x in claimdelta.get(r['claim_id'],{}).get('changes',[])),
      'basis':'见checked-inputs.tsv该项锁C成员行／A差分及counter-review.md；未外查'} for r in oldclaims]
    checked_sources=[{'source_id':r['source_id'],'title':r['title'],'source_kind':r['source_kind'],
      'authority_level':r['authority_level'],'effective_locator':r['locator'],'accessed_at':r['accessed_at'],
      'cultural_claim_count':sum(x['source_id']==r['source_id'] for x in claims),
      'disposition':'qualification-only' if r['source_id']==sid(40) else 'limited-use-from-locked-chain',
      'changed_fields':','.join(x['field'] for x in sourcedelta.get(r['source_id'],{}).get('changes',[])),
      'allowed_use_checked':r['allowed_use'],'new_external_access':'none'} for r in sources]
    counts={'inputs':280,'positive':179,'no_additional':101,'old_claims':295,'effective_claims':291,'withdrawn_claims':sorted(REMOVED),
      'sources':69,'added_sources':0,'local_interpretations_repaired':len(LOCAL),'claims_revised':sum(x['action']=='revise' for x in claimchanges),
      'source_rows_revised':len(sourcechanges),'groups_revised':len(groupchanges),'census_rows_revised':len(censuschanges),
      'lineage_cells_revised':sum(any(c['field']=='/lineage' for c in x.get('changes',[])) for x in claimchanges),
      'date_claim_cells_revised':sum(any(c['field']=='/accessed_at' for c in x.get('changes',[])) for x in claimchanges)}
    artifacts={
      'payload/chinese-origins.tsv':tsv(oh,claims),'payload/sources.tsv':tsv(sh,sources),
      'payload/input-dispositions.fragment.json':jtext(doc),'payload/census.tsv':tsv(ch,census),
      'field-changes.json':jtext({'counter_task_id':CID,'producer_task_id':PID,'claims':claimchanges,'sources':sourcechanges,'groups':groupchanges,'census':censuschanges}),
      'checked-inputs.tsv':tsv(list(checked_inputs[0]),checked_inputs),'checked-claims.tsv':tsv(list(checked_claims[0]),checked_claims),
      'checked-sources.tsv':tsv(list(checked_sources[0]),checked_sources),
      'input-locks.json':jtext({'locks':dict(sorted(locks.items())),'producer_runtime':runtime_p,'counter_runtime':runtime_c}),
      'counts.json':jtext(counts),
    }
    for path,content in artifacts.items():emit(path,content,args.check)
    if args.validate:
        _,items=p.read_tsv(p.ITEMS); _,forms=p.read_tsv(p.FORMS)
        scoped,full=p.validate(pipe,doc['dispositions'],claims,sources,{r['item_id']:r for r in items},p.anchors_load(),forms)
        # Temporary pathname varies; preserve complete diagnostics but normalize
        # only the ephemeral filename fields for byte-reproducible reports.
        validation={'pipeline_sha256':PIPELINE_SHA,'scope_override':'only census and item owners: 280; all judgment functions unchanged',
          'scoped':scoped,'full':full,'literary_acceptance':False,'PROJECT_acceptance':False,'M2_acceptance':False}
        raw=jtext(validation)
        raw=re.sub(r'late280-validation-[A-Za-z0-9_-]+','late280-validation-TEMP',raw)
        emit('validation.json',raw,args.check)
        print(json.dumps({'scoped':{k:scoped.get(k) for k in ('valid','complete','input_total','disposed_inputs','errors','local_inherited_member_count')},
          'full':{k:full.get(k) for k in ('valid','complete','input_total','disposed_inputs')},'full_error_count':len(full.get('errors',[]))},ensure_ascii=False))
    print(jtext(counts))

if __name__=='__main__':main()
