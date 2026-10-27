"""本job专用材料整理和只读核验；不安装补丁，不生成未来读本。"""
from pathlib import Path
import copy
import csv
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from unittest.mock import patch

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'
C = ROOT / 'build/cli-construction/m3-organizations-counter-20261007-bm/job-01'
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as pipeline

EXPECTED = {
    '仙逆.txt': '0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3',
    'build/zh-critical.txt': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
    'build/manifests/paragraphs.jsonl': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
    'data/editorial/patches.json': '7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA',
    'data/editorial/m2-chinese-nomenclature-snapshot.json': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
}
UPSTREAM = [(P, '9DF851EB73F5F78C2283EFF3BB77B82D920C97F01918EA2AB0A47140073327E8', ['producer.md','use-review.md']),
            (C, '05C195232C1BAC0F301ADFDA49FD6DA206E4EBEA42C77D56D6E0FE44AB0E2BDC', ['counter-review.md'])]
RANGES = [(1905,35,53),(1906,1,54),(1907,1,19),(1910,1,50),(1911,1,56),(1912,1,7),
          (1981,30,52),(1982,1,56),(1983,1,10),(1983,47,54),(1984,1,54),
          (1994,1,64),(2020,32,55),(2021,1,30),(2025,1,62)]
SPECS = [
    ('SU-001906-P0028','道魔宗宗族','道魔宗宗主','窄修','P27胸口受拳与P30肉身崩溃之间是同一宗主；整个人、身子及追击连续指向单人。'),
    ('SU-001911-P0053','道魔宗宗主','道魔宗老祖','窄修','P36赤发老者喷血、P41至46道袍神念护住天尊老祖、P51双方交战及1912P5身后老祖形成独立回指；不由1906改字类推。'),
    ('SU-001982-P0026','悼亡祖','悼亡族','窄修','1981P50自称解悼亡族全族封印，1982P16至26仙皇对国师的整段揭计承接你族封印；不另设悼亡祖个人，不消王林疑问。'),
    ('SU-002025-P0016','古道一脉','道古一脉','窄修','同句道古历代皇尊、P17道古一脉与P19至23历代道古皇尊史连贯；P18古道大天尊为另一正确人称。'),
    ('SU-002021-P0001','道古三脉皇族',None,'有界未决，保字','1994三脉之国与三位古皇、每脉皆具三体支持三脉各皇室的范围；未见本术另一平行句可唯一决定删字或换词，保源形和玄罗说话条件。'),
]
ITEM_IDS = {'NOM-001225','NOM-001284','NOM-001287','NOM-001341','NOM-001434','NOM-001446','NOM-001463'}

def digest(data): return hashlib.sha256(data).hexdigest().upper()
def filehash(path): return digest(path.read_bytes())
def readjson(path): return json.loads(path.read_text('utf-8-sig'))
def jsonbytes(value): return (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode('utf-8')
def writejson(name,value): (JOB/name).write_bytes(jsonbytes(value))
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as h: return list(csv.DictReader(h,delimiter='\t'))
def identity():
    with (JOB/'stdout.jsonl').open(encoding='utf-8') as h:
        first = json.loads(next(h))
    assert first['type']=='thread.started'
    return first
def source():
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as h:
        return {d['paragraph_id']:d for d in map(json.loads,h)}
def check_inputs():
    found=[]
    for rel, expected in EXPECTED.items():
        actual=filehash(ROOT/rel); assert actual==expected, (rel,actual)
        found.append({'path':rel,'sha256':actual})
    for base, expected, selected in UPSTREAM:
        f=base/'handoff-locks.json'; assert filehash(f)==expected
        found.append({'path':f.relative_to(ROOT).as_posix(),'sha256':expected})
        lock=readjson(f)
        for name in selected:
            record=next(x for x in lock['artifacts'] if x['path']==name)
            assert filehash(base/name)==record['sha256']
            found.append({'path':(base/name).relative_to(ROOT).as_posix(),'sha256':record['sha256'],'read_scope':'仅本五处相关段，不是整包重审'})
    assert filehash(P/'build/inputs/paragraphs.jsonl')==EXPECTED['build/manifests/paragraphs.jsonl']
    snapshot=readjson(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    return found
def selected_rows(base,name):
    return [x for x in rows(base/name) if x['item_id'] in ITEM_IDS and x.get('status')!='superseded']
def issue_id(pid): return 'ISSUE-M3-ORG-ZH-'+pid.replace('SU-','').replace('-P','-')
def patch_id(pid): return 'PATCH-M3-ORG-ZH-'+pid.replace('SU-','').replace('-P','-')

def prepare():
    assert not (JOB/'handoff-locks.json').exists(), '已冻结，不得改写'
    locked=check_inputs()
    event=identity(); writejson('identity.json',{'source':'本job宿主stdout.jsonl首行','event':event,'role':'producer','stage':'M3'})
    raw=(ROOT/'仙逆.txt').read_bytes(); baseline=raw.decode('utf-8').splitlines()
    paragraphs=source(); ledger=readjson(ROOT/'data/editorial/patches.json')
    selected=[]
    for unit,start,end in RANGES:
        for n in range(start,end+1): selected.append(paragraphs[f'SU-{unit:06d}-P{n:04d}'])
    (JOB/'source-context.jsonl').write_bytes(b''.join((json.dumps(x,ensure_ascii=False)+'\n').encode('utf-8') for x in selected))
    text=['# 本次实际连续阅读的中文证据','', '来源：当前固定版本段落清单；逐段原样摘出，段首空格不作校正。此文件不是未来读本。','']
    for x in selected: text += [f"{x['paragraph_id']}（baseline L{x['source_line']}）",x['zh_critical'],'']
    (JOB/'source-context.md').write_text('\n'.join(text)+'\n',encoding='utf-8',newline='\n')
    anchors=[]; proposals=[]; cases=[]; issue_rows=[]
    for pid,old,new,disposition,reason in SPECS:
        d=paragraphs[pid]; original=baseline[d['source_line']-1]
        assert original==d['zh_diplomatic']==d['zh_critical']
        assert digest(original.encode())==d['critical_sha256']
        assert original.count(old)==1
        replacement=original.replace(old,new,1) if new else original
        start=original.index(old)
        common_prefix=0
        if new:
            while common_prefix<min(len(old),len(new)) and old[common_prefix]==new[common_prefix]: common_prefix+=1
        common_suffix=0
        if new:
            while common_suffix<min(len(old),len(new))-common_prefix and old[-common_suffix-1]==new[-common_suffix-1]: common_suffix+=1
        old_changed=old[common_prefix:len(old)-common_suffix if common_suffix else len(old)] if new else None
        new_changed=new[common_prefix:len(new)-common_suffix if common_suffix else len(new)] if new else None
        anchor={'paragraph_id':pid,'source_unit_id':d['source_unit_id'],'source_line':d['source_line'],
                'baseline_sha256':EXPECTED['仙逆.txt'],'baseline_line':original,'baseline_line_sha256':digest(original.encode()),
                'current_paragraph_sha256':d['critical_sha256'],'anchor_old':old,'anchor_new':new,
                'anchor_start_codepoint_0':start,'anchor_end_codepoint_0_exclusive':start+len(old),
                'exact_old_characters':old_changed,'exact_new_characters':new_changed,
                'edit_start_codepoint_0':start+common_prefix if new else None,
                'proposed_line':replacement if new else None,'proposed_line_sha256':digest(replacement.encode()) if new else None,
                'existing_line_patches':[x for x in ledger['patches'] if x.get('source_line')==d['source_line']],
                'global_old_new_hits':[{'patch_id':x['patch_id'],'old_count':original.count(x['expected']),'new_count':replacement.count(x['expected'])} for x in ledger['patches'] if x['kind']=='replace_global' and (x['expected'] in original or x['expected'] in replacement)],
                'hash_convention':'整行UTF-8，无换行符；位置按Unicode码点，含原段首两个全角空格'}
        assert not anchor['existing_line_patches']; assert not anchor['global_old_new_hits']
        anchors.append(anchor)
        cases.append({'paragraph_id':pid,'disposition':disposition,'old':old,'new':new,'reason':reason,'issue_id':issue_id(pid),'patch_id':patch_id(pid) if new else None})
        if new: proposals.append({'patch_id':patch_id(pid),'issue_id':issue_id(pid),'status':'proposed','kind':'replace_line','source_line':d['source_line'],'expected':original,'replacement':[replacement],'reason':f'{pid}：{reason} 仅本处；待独立中文C及适格A。'})
        issue_rows.append({'issue_id':issue_id(pid),'severity':'high','category':'local-reference','status':'proposed' if new else 'open','source_location':str(d['source_line']),'observed':old,'proposal':new or '保留源字，三脉各皇室解释限于玄罗本句；不唯一校字','confidence':'high' if new else 'bounded','evidence_or_next_action':f'producer.md；{pid}；独立中文C及适格A','notes':'本job候选，未登记；不得先安装。'})
    writejson('anchors.json',anchors)
    patch_doc={'schema_version':1,'baseline_sha256':EXPECTED['仙逆.txt'],'application_model':'line-anchored-first-then-ordered-global','policy':'仅四个proposed候选；未获独立C/A，不可安装。','patches':proposals}
    writejson('patch-proposals.json',patch_doc)
    with (JOB/'issue-proposals.tsv').open('w',encoding='utf-8',newline='') as h:
        writer=csv.DictWriter(h,fieldnames=list(pipeline.ISSUE_HEADER),delimiter='\t',lineterminator='\n'); writer.writeheader(); writer.writerows(issue_rows)
    attach_inputs={}
    for name in ['items.tsv','chinese-origins.tsv','forms.tsv']:
        old=selected_rows(P/'build/inputs',name); current=selected_rows(ROOT/'data/nomenclature',name)
        key={'items.tsv':'item_id','chinese-origins.tsv':'claim_id','forms.tsv':'form_id'}[name]
        assert sorted(old,key=lambda x:x[key])==sorted(current,key=lambda x:x[key]),name
        attach_inputs[name]={'current_file_sha256':filehash(ROOT/'data/nomenclature'/name),'producer_frozen_file_sha256':filehash(P/'build/inputs'/name),'selected_active_rows_equal':True,'rows':current}
    item=next(x for x in attach_inputs['items.tsv']['rows'] if x['item_id']=='NOM-001434')
    claim=next(x for x in attach_inputs['chinese-origins.tsv']['rows'] if x['claim_id']=='ZHOR-005562')
    old_phrase='本书义：道古国师所属、擅长诅咒封印的族群；全族曾受仙祖封禁。'
    new_phrase='本书义：仙族国师传承所系、受仙祖封禁的族群；1982P26的族术说明出自仙皇对当时被称作国师者的讲话。'
    assert old_phrase in item['notes']
    new_notes=item['notes'].replace(old_phrase,new_phrase,1)+'；本次局部限度：1982P7/P31的国师身份疑问不消；1984P17—23的记忆与自疑、P44—49的海子自述各按出现处保留。原“不确定性”限首见材料，不覆盖后文已揭示的内容；其余旧构形文字不由本次重新签认。'
    attachment={'status':'proposed','affected_item':'NOM-001434','reason':'当前有效中文claim与items.notes均仍写道古国师，和本单仙皇对国师说话的直接证据冲突；需要局部后继，旧锁不可回写。',
        'old_item_row':item,'item_notes_change':{'old':item['notes'],'new':new_notes},
        'old_claim_row':claim,'claim_successor_proposal':{'supersedes_claim_id':'ZHOR-005562','new_claim_id':None,'item_id':'NOM-001434','claim_type':'novel-sense','lineage':'uncertain',
        'claim_text':'SU-001981-P0050的悼亡族是受仙祖封禁的族群；SU-001982-P0016—P0026由仙皇对当时被称作国师者说明其族术和解封计划。国师传承属于仙族语境，不能挂为道古国师所属；1982的怀疑和1984的后续身份揭示不合并。',
        'source_id':'SRC-LOCAL-CRITICAL','locator':'SU-001981-P0050;SU-001982-P0016;SU-001982-P0026;SU-001984-P0017;SU-001984-P0022;SU-001984-P0031;SU-001984-P0044;SU-001984-P0049',
        'evidence_excerpt_or_fact':'首见自呼解悼亡族全族封印；仙皇揭计接你族封印；后文叙明传承与自疑，海子自称国师并称灵魂属于悼亡族。','accessed_at':'2026-10-07','status':'proposed','evidence_receipt_id':None,
        'limits':'这不是对所有封印、诅术或族史的重审；不据此将悼亡祖立为个人，不改变首见段身份披露。'},
        'formal_handling':'未来若C/A采用，主任务分配新claim ID与新收据，旧claim只按既有生命周期处理、保留其字节与历史证据。此对象不是可直接导入正式表的行。',
        'unchanged_items':['NOM-001225','NOM-001284','NOM-001287','NOM-001341','NOM-001446','NOM-001463'],
        'surface_handling':'五个目标不新增概念或FORM。四处拟改源字只登记校勘历史；第五处保冲突表层及用法限义，不把三脉皇族整体挂为NOM-001446的同义形。',
        'selected_input_rows':attach_inputs}
    writejson('chinese-attachment-proposals.json',attachment)
    for rel in ['AGENTS.md','data/governance/schema.md','docs/editorial/codex-governance.md','data/nomenclature/schema.md','scripts/novel_pipeline.py','project.json','data/editorial/issues.tsv','data/editorial/issue-scopes.tsv','data/nomenclature/items.tsv','data/nomenclature/chinese-origins.tsv','data/nomenclature/forms.tsv','data/nomenclature/batches/attempts/M3-organizations-20261007-chinese-issues/adjudication.md']:
        locked.append({'path':rel,'sha256':filehash(ROOT/rel)})
    writejson('input-locks.json',{'task_id':event['thread_id'],'inputs':locked,'fixed_projection_sha256':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C','projection_check':'只验证现行M2快照声明和本次选取活动行与冻结输入等值，未运行全PROJECT重新验收。','upstream_identity':{'producer':'01a1154b-0619-7b21-9068-17975ec2f440','counter_reviewer':'01a11594-d8fa-7712-8fcf-db32db5b1009'},'read_ranges':RANGES,'paragraph_count':len(selected)})
    subject={'scope':[x[0] for x in SPECS],'source_locks':EXPECTED,'cases':cases,'patches':patch_doc,'anchors':anchors,'chinese_attachment_proposal':attachment,'evidence_artifact_sha256':filehash(JOB/'source-context.jsonl')}
    writejson('subject.json',subject)
    print(json.dumps({'prepared':True,'paragraph_count':len(selected),'task_id':event['thread_id'],'subject_sha256':pipeline.governed_subject_sha256(subject)},ensure_ascii=False))

def check():
    checked=check_inputs(); paragraphs=source(); anchors=readjson(JOB/'anchors.json'); patch_doc=readjson(JOB/'patch-proposals.json')
    assert len(anchors)==5 and len(patch_doc['patches'])==4
    ledger=readjson(ROOT/'data/editorial/patches.json'); merged=copy.deepcopy(ledger); merged['patches']+=patch_doc['patches']
    # 只在内存提供候选issue外键，调用原校验函数；不改ROOT，不运行apply_patches。
    issues_path=ROOT/'data/editorial/issues.tsv'; issue_text=issues_path.read_text('utf-8').rstrip('\r\n')+'\n'
    candidate=(JOB/'issue-proposals.tsv').read_text('utf-8').splitlines()
    issue_text+='\n'.join(candidate[1:])+'\n'; real_open=Path.open
    def issue_open(path,*args,**kwargs):
        if path==issues_path: return io.StringIO(issue_text)
        return real_open(path,*args,**kwargs)
    before=pipeline.validate_patch_ledger(ledger,pipeline.load_config())
    with patch.object(Path,'open',issue_open): result=pipeline.validate_patch_ledger(merged,pipeline.load_config())
    assert result==before, 'proposed不得进入施用集'
    for a in anchors:
        d=paragraphs[a['paragraph_id']]; assert d['zh_critical']==a['baseline_line']
        assert digest(a['baseline_line'].encode())==a['baseline_line_sha256']==d['critical_sha256']
        assert not a['existing_line_patches'] and not a['global_old_new_hits']
        if a['anchor_new']:
            p=next(x for x in patch_doc['patches'] if x['source_line']==a['source_line'])
            assert p['expected']==a['baseline_line']
            assert p['replacement']==[a['proposed_line']]
            s=a['edit_start_codepoint_0']; old=a['exact_old_characters']; new=a['exact_new_characters']
            assert a['baseline_line'][s:s+len(old)]==old
            assert a['baseline_line'][:s]+new+a['baseline_line'][s+len(old):]==a['proposed_line']
            assert digest(a['proposed_line'].encode())==a['proposed_line_sha256']
    attachment=readjson(JOB/'chinese-attachment-proposals.json')
    for name,info in attachment['selected_input_rows'].items():
        assert info['rows']==selected_rows(ROOT/'data/nomenclature',name),name
    subject=readjson(JOB/'subject.json'); subject_hash=pipeline.governed_subject_sha256(subject)
    producer=(JOB/'producer.md').read_text('utf-8')
    assert producer.count('subject_sha256: ')==1 and 'subject_sha256: '+subject_hash in producer
    assert subject['patches']==patch_doc and subject['anchors']==anchors and subject['chinese_attachment_proposal']==attachment
    assert subject['evidence_artifact_sha256']==filehash(JOB/'source-context.jsonl')
    assert identity()['thread_id']==readjson(JOB/'identity.json')['event']['thread_id']
    input_state=[]
    for x in readjson(JOB/'input-locks.json')['inputs']:
        current=filehash(ROOT/x['path']); input_state.append({'path':x['path'],'unchanged':current==x['sha256']})
    assert all(x['unchanged'] for x in input_state), '输入在作业期间变动，须定向检查'
    report={'status':'passed-limited-read-only-qa','task_id':identity()['thread_id'],'patch_schema':'通过原novel_pipeline.validate_patch_ledger；仅内存附候选issue，四条仍为proposed，未进入可施用集',
        'anchors_checked':5,'patches_proposed':4,'source_unchanged_cases':1,'existing_line_patch_conflicts':0,'global_rule_old_new_hits':0,
        'paragraph_count':readjson(JOB/'input-locks.json')['paragraph_count'],'subject_sha256':subject_hash,'inputs_unchanged':input_state,
        'limits':['没有安装、没有调用apply_patches、没有重建读本或未来段落清单','没有运行全书QA或重验M1/M2/M3验收','哈希与锚点一致不是文学判断已通过；仅P完成，需真实互异C/A','M2中文projection仅锁快照声明；选定活动中文行已比对，不冒全PROJECT重算'],
        'current_time_utc':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
    return report

def freeze():
    assert not (JOB/'handoff-locks.json').exists(), '已冻结'
    report=check(); writejson('readonly-qa.json',report)
    excluded={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md','handoff-locks.json'}
    artifacts=[{'path':x.name,'sha256':filehash(x),'bytes':x.stat().st_size} for x in sorted(JOB.iterdir()) if x.is_file() and x.name not in excluded]
    lock={'task_id':identity()['thread_id'],'role':'producer','stage':'M3','identity_evidence':'identity.json，逐字取自宿主stdout.jsonl首thread.started','status':'frozen-production-for-independent-Chinese-review','accepted':False,
          'scope':[x[0] for x in SPECS],'input_manifest_sha256':filehash(JOB/'input-locks.json'),'subject_sha256':report['subject_sha256'],
          'entry':'producer.md','artifacts':artifacts,'frozen_at':report['current_time_utc'],
          'next':'主任务交另一真实中文C及适格A；本P不安装，不登记正式收据，不冻结任何未来字节。','freeze_rule':'本锁生成后，本任务不再改写任何交付文件；宿主维护文件不在锁内。'}
    writejson('handoff-locks.json',lock)
    print(json.dumps({'frozen':True,'handoff_sha256':filehash(JOB/'handoff-locks.json'),'subject_sha256':report['subject_sha256']},ensure_ascii=False))

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='prepare': prepare()
    elif mode=='check': print(json.dumps(check(),ensure_ascii=False,indent=2))
    elif mode=='freeze': freeze()
    else: raise SystemExit('prepare / check / freeze')
