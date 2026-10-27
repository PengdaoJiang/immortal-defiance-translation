"""Build a local C reading index and deterministic span checks, never production tables."""
from read_review import ROOT, JOB, W, R, D, S, jl, js, sha, anchor, js_first_identity
from collections import Counter
import json

routes=jl(W/'derived-use-routing.jsonl')
paras={x['paragraph_id']:x for x in jl(S/'paragraphs.jsonl')}
units={x['source_unit_id']:x for x in jl(S/'source-units.jsonl')}
groups=[]
for prefix in ['R06-ORD','U04-GRADE','U05-HEAVEN','U03-THIRD','U03-NIE']:
    rows=[x for x in routes if x.get('overlay_id','').startswith(prefix)]
    groups.append((prefix,rows))
groups.append(('d1 CL',[x for x in routes if x.get('src')=='d1' and x.get('r')=='CL']))
groups.append(('d2 n58',[x for x in routes if x.get('src')=='d2' and x.get('n')==58]))
groups.append(('U06',[x for x in routes if x.get('overlay_id')=='U06-EMPTY-SPIRIT']))
def expand(s):
    if '-' in s:
        aa,bb=s.split('-');u,p=aa.split('P')
        return [anchor(u+'P'+str(n)) for n in range(int(p),int(bb)+1)]
    return [anchor(s)]
extra_groups={
    'main-name-and-source-conditions':'271P1 867P10 867P11 867P46 872P25 1190P49 1190P28 406P11-16 98P1 47P7 139P16-17 425P15-17 1305P37 1399P34 930P34-35 216P104 147P8 147P22 1139P31 51P36-38 277P41 169P97 289P26 298P25 383P75-78',
    'grade-neighbors':'1036P1-10 1142P20-23',
    'heaven-neighbors':'2055P29 2056P19-20 2056P24-26',
    'second-step-neighbors':'661P36 663P18',
    'three-step-additions-collectives-and-bounded-exclusions':'1393P20 1460P61 1653P17 480P36 694P15 836P10 1935P19 2006P32 1280P16-24',
    'empty-spirit-neighbors':'2007P23-28 1768P33-45',
}
all_anchors=set(); group_index=[]; checks=[]
for name,rows in groups:
    anchors=[]
    for x in rows:
        a=x.get('source_anchor',x.get('a'));anchors.append(a);all_anchors.add(a)
        source=paras[a]['zh_critical'] if a in paras else units[a.split('#')[0]]['heading_critical']
        span=x.get('source_span',x.get('x'));surface=x.get('source_surface',x.get('s'))
        selected=x.get('overlay_id') or f"{x['src']}:{x['r']}:{x['n']}"
        rec={'selector':selected,'anchor':a,'span':span,'surface':surface,'matches':source[slice(*span)]==surface}
        if 'source_paragraph_sha256' in x and a in paras:
            rec['paragraph_hash_matches']=x['source_paragraph_sha256']==paras[a]['critical_sha256']
        checks.append(rec)
    group_index.append({'group':name,'rows':len(rows),'paragraphs':sorted(set(a for a in anchors if a in paras)),'headings':sorted(set(a for a in anchors if a not in paras))})
for name,shorts in extra_groups.items():
    anchors=sorted({a for s in shorts.split() for a in expand(s)})
    assert all(a in paras for a in anchors)
    all_anchors.update(anchors)
    group_index.append({'group':name,'paragraphs':anchors,'headings':[]})
old=js(R/'counter-review.json')['items']
inherited=[x for x in old if x['recommendation']=='accepted']
choices={x['item_id']:x for x in jl(W/'item-choices.jsonl')}
assert len(inherited)==59
assert all(x['reviewed_english']==choices[x['item_id']]['producer_choice'] for x in inherited)
assert all(set(x['form_ids'])=={f['form_id'] for f in choices[x['item_id']]['current_forms']} for x in inherited)
checked_body=sorted(a for a in all_anchors if a in paras)
checked_titles=sorted(a for a in all_anchors if a not in paras)
out={'reviewer_task_id':js_first_identity(),'source':'fixed D758 copy only','full_paragraph_count':len(checked_body),'full_heading_count':len(checked_titles),'paragraph_ids':checked_body,'headings':[{'anchor':a,'text':units[a.split('#')[0]]['heading_critical']} for a in checked_titles],'groups':group_index,'inherited_59':[x['item_id'] for x in inherited],'full_9666_reread':False,'all_d_97_exclusion_paragraphs_reread':False,'basis':'Completed full displays and literary judgments recorded in reading-notes.md; index generation is not itself a reading claim.'}
(JOB/'reading-scope.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
cl=[x for x in routes if x.get('src')=='d1' and x.get('r')=='CL']
counts=Counter('NOM-000053' if x['n'] in [104,105] else x['to'][0] for x in cl)
span_out={'reviewer_task_id':js_first_identity(),'purpose':'local position/hash/count verification only; not formal QA or production assembly','checks':checks,'checked_route_count':len(checks),'all_match':all(x['matches'] and x.get('paragraph_hash_matches',True) for x in checks),'d_CL_distribution_after_declared_two_target_changes':dict(counts),'inherited_59_primary_English_and_form_ids_unchanged':True}
assert span_out['all_match']
(JOB/'span-checks.json').write_text(json.dumps(span_out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
lines=['# 本次C实际阅读范围','',f'C：{js_first_identity()}。仅固定D758；**{len(checked_body)}个去重完整正文段、{len(checked_titles)}个完整标题**。全段展示后人工判断；下面索引仅机械列出已读位置，不自动产生文学结论。','',
'## 批次范围','', '| 范围 | 候选/路由数 | 去重正文段 | 完整标题 |','|---|---:|---:|---:|']
for g in group_index:lines.append(f"| {g['group']} | {g.get('rows','邻文')} | {len(g['paragraphs'])} | {len(g['headings'])} |")
lines+=['','分组有重叠，不能相加当总数。最初R06标题显示报错后单独补读；r文本/JSON被截断部分亦已补读。d其余97段排除池并未全读，只核下列明确相关例外。','', '## 实际完整标题','']
for a in checked_titles:lines.append(f"- {a}：{units[a.split('#')[0]]['heading_critical']}")
lines+=['','## 去重完整正文锚点','', '每行以完整source-unit ID列出P号；展开如SU-000018 + P0021 = SU-000018-P0021。','']
byunit={}
for a in checked_body:byunit.setdefault(a.split('-P')[0],[]).append('P'+a.split('-P')[1])
for u,pp in byunit.items():lines.append(f'- {u}：'+', '.join(pp))
lines+=['','## 59项有界继承','', '按锁r/counter-review.json的旧accepted推荐集合；这里只继承其明确范围，不创建接受状态。已读59项逐项理由；核w主名及forms ID一致。原独立C为01a11058-3e2f-78f0-9133-bb4b26b7880e。','', '| Item | 中文 | 旧C审过的英语主名（w未变） |','|---|---|---|']
for x in inherited:lines.append(f"| {x['item_id']} | {x['zh_form']} | {x['reviewed_english']} |")
lines+=['','## 归属与未新读部分','',
'- 原P 01a1102f-3c20-77b2-8ef1-d626a81d3e48；未完w续修P 01a1107c-e2f1-7893-a3c4-f743a1d71429；本次新P 01a113fc-91f1-79c1-8d46-cfd0b047fc48。继承不改其署属。',
'- 原N2 01a10fb7-ab0d-74d2-8e08-e5eb738f3c4b；N3 01a10fdf-e94e-7403-927e-84db37866721。外源本C只读r的独立核验记录，不冒报网页重访。',
'- 原N4初批01a10fb7-ab0e-7241-b71d-dde806edcb6b；早段01a10fd7-297d-7420-9575-bc4f650e469a；晚段01a10fd7-297e-7080-b0b8-6174a60175a4。109层/134第一步原阅读归早段；本C新读109层，不夺取134的原阅读。',
'- 9666登记的未变范围、d2除n58外的1033条、134第一步、11个未变九转业劫短称未全量复读，沿原链限制继承。',
'- d对三步相邻构式调查的余100根/97段，本C只新读三真实短称、三集合、已列NIE接口以及1280邻文、1935/2006例外；未复做89运动根排除的全部中文，不证明全书同义省称零遗漏。',
'- 指定的新正面争点已完成阅读。未决是三字当前版本重绑、空灵本体边界、94分母外的结期字形/方向；另有U04-40英语返修。它们不靠阅读数量自动解除。',
'- 未创建正式subject/receipt、命名行或接受状态；未核未来装配，未做M4/TP5、试译或全文翻译。','']
(JOB/'reading-scope.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps({'unique_paragraphs':len(checked_body),'headings':len(checked_titles),'route_span_checks':len(checks),'all_spans_match':span_out['all_match'],'CL':dict(counts)},ensure_ascii=False))
