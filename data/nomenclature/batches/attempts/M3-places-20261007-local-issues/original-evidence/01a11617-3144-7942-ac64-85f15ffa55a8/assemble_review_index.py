"""Produce local review navigation and finite evidence checks, never formal project data."""
from pathlib import Path
import csv, json, re
from review_tools import HERE, ROOT, LAYERS, read, record

def tsv(name): return list(csv.DictReader(read(LAYERS['W']/'inputs'/name).splitlines(),delimiter='\t'))
items=tsv('place-items.tsv');forms=tsv('place-forms.tsv')
qa=json.loads(read(HERE/'qa-reproduction.json'))
refs={x['item_id']:[] for x in items}
for layer in ['W','AY']:
 p=LAYERS[layer]/'producer.md'
 for n,s in enumerate(read(p).splitlines(),1):
  if not s.startswith('|'):continue
  col=s.split('|')[1]
  nums=re.findall(r'NOM-(\d{6})',col) or re.findall(r'(?<![\d\w-])(\d{2,4})(?=\s+[\u4e00-\u9fff])',col)
  for value in nums:
   key='NOM-'+value.zfill(6)
   if key in refs:refs[key].append(f'[{layer} P:{n}]({p.as_posix()}:{n})')
for row in qa['non_table_literary_locations']:
 p=Path(row['path']);label='BS' if p.parent==LAYERS['BS'] else 'AY';n=row['line']
 refs[row['item_id']].append(f'[{label} P:{n}]({p.as_posix()}:{n})')
assert all(refs.values())
special={
 399:'支持BS显式补定；ancient时代义，G4',745:'支持BS显式补定；当地Thunder Realm，G4',
 418:'支持Skycleaver Peak；BS排除号覆盖783误记，G5',783:'支持Annihilation Planet；不可当418，G5',
 3314:'支持BS Bingu纠拼；G1',1390:'返修R1；不得直接采用Nirvana/Worthy完整或省形',
1980:'英语支持；中文拓扑需局部收束，见指定疑点',
 544:'支持Eastern Sea；星外海状空间的中文解释边界见例外9',1738:'支持Earth Planet；五字命名非方位体系，例外9',
 1006:'支持宏观根与历史外延；R2及内外疑句局部例外，G3',3054:'支持BS最终Inner Realm长式；R2局部不外推',
 835:'支持星域层；FORM473旧解释须收束，G3/G8',1206:'支持星域层；FORM474旧解释须收束，G3/G8',
 2763:'支持Sanmo Tower及类型/实例/披露限制，G5',
 1291:"支持the Immortals' Continent；不等整个仙罡，例外3",
 1144:'支持Great Emperor Planet及颠落帝星短式，例外2',
 104:'支持共享名；异宗阁宇分实例，例外6/7',
 2199:'支持同名；早晚血星同体不据情节关系自动确认',
 244:'支持Zhouwu及宣武异名限度；不并2849，例外4',
 2849:'支持云海独立Zhouwu实例；不并244，例外4',
 2879:'支持杏花村共享名；暗月/朱雀实例分，例外7',
 1974:'支持Mulberry Garden；不无证合凤凰村/城，例外7',
 1490:'支持Nichen Liang Realm限用；量义未决，G2',1491:'支持Nichen Realm；不认仙罡纯梦定论，G2/G7',
 527:'支持若条件与后出称名，例外6',528:'支持预期改名声源，例外6',700:'支持完整雷光星球词界，不另创雷光星短名，G1',
}
out=['# 369主项与55 forms反审索引','',
 '本表只是定位本C已全文审过的文学决定。支持以counter-review.md G1–G8、指定疑点、实际例外、additional-uses.md及R1/R2为共同内容，不是仅因找到一行就通过。未单列返修的项，C支持W→AY→BS有效选择及其实际用法条件；不支持未列在原P中的机械外推。所有未来identity/form/category写入仍由主任务沿适用独立链处理。','',
 '表内主项仅列原369个现行ID；不造正式新增ID。出处列是主名文学定位，三份完整use-review及后层覆盖仍同时有效，不能只读此列。','',
 '| 现行项 | 中文 | C意见 | P定位 |','|---|---|---|---|']
for row in items:
 k=row['item_id'];n=int(k[4:]);decision=special.get(n,'支持有效P；G1–G8及原稿实际例外全部适用')
 out.append(f"| {k} | {row['zh_form']} | {decision} | {'；'.join(refs[k])} |")

policies={
2:'禁山为禁制山短形；支持受限山体，不泛指一切禁山',17:'Penglai短称；不把大陆改成现实岛',18:'Immortal Realm of Penglai别称；保半星不强四界等位',
20:'Outer Realm宇宙对举；历史太古外延/普通界外分；R2局部例外',33:'无疆/无尽雷域按实际表层；不丢无限范围意象或合所有雷地',
55:'单穴/编号洞穴为七穴成员；绝非单穴等整体',89:'Lightning Immortal Realm全形；非Thunder',90:'Lightning Realm简称；非所有闪光空间',150:'Immortal Realm of Rain长式；简称/新旧重建分',
181:'Death Zone仅碎星环别称；非所有死亡之地',192:'天地玄黄系统的黄类长形，非所有极阴总类',193:'黄阴之地与黄阴成员共指，条件保',194:'玄阴之地成员，不泛收寒地',195:'天阴之地保三类聚合条件',196:'地阴成员名，非所有极冷地',
204:'水行之地和该冰川世界局部共指；Water/Five Phases语域',205:'火行之地和该火海试炼；普通战术火海排除',207:'修魔海干涸后盆地描述，同地形态变化',208:'盘/盆竞争字不改源；同处盆地义限该事件',210:'Snowlands国名长式；雪域星局部处理另见主稿',
229:'小北地名省称；非泛北方',235:'the Cloud Sea只指水妖郡此局地；不投星/星域',236:'仙域此处远古圣地；不从所有仙界全局倒推',237:'Annihilation只在星名；破灭禁/动词排，783不418',238:'Dark Moon星名短称；普通暗月排',239:'Ghost Eye市场短称；城与眼部表情另分',
241:'layer of the Abode Wall；支持英语，拓扑解释须局部收束',243:'仙罡成对别称保天地边极修辞，不拆成两个新地点',
278:'Snowlands新政域受限称形；不能抹旧土和新土',279:'Ice-and-Snow国称限原同政域，不造第二国或合所有冰雪城',303:'Immortal Treasury Pavilion；同画/手印/阁体的完整形，保可携后态',311:'雨界具体门，不等雨界空间整体或传送阵',352:'主星说明主从地位，不造Donglinzhu新专根',371:'Daluo cultivation planet长称；宗名不并',
381:'瓶中九十九界为总体系数扩形，不分配唯一分界或99新同名物',384:'葬仙池当次漩涡化形；不立永久另一漩涡',399:'新雨界异序称形；旧碎界不抹',401:'剑之坟墓当地短名；墓内剑不入地点',427:'Wind Immortal Realm显化按声源；破显不等本体永久灭',438:'天然吸力风眼；不收人物眼或普通风口',448:'七城集合地域，非单座七梅城',
460:'咒符星保发话者星名表层，不私定为朱雀/仙遗地',461:'符文星保与咒符星可能同指而未定；不因表parent就确定合并',464:'Phoenix Village具体村；桑园和凤凰城不无证合并',473:'Kunxu→835星域短称可采；notes误称昆虚之境的末句须收束',474:'Zhaohe→1206星域短称可采；notes误称召河七彩界的末句须收束',
483:'Flame Vein山/峰当地连续称形；不合普通热山',487:'sacred grounds of Kunxu处所；不吞835星域/宗',488:'Fire Yao City都城短名；非全郡',489:'the Fire Yao capital职能形；同城而非第二城',498:'Lightning旧碎片形成银河/护河；非仍完整仙界',508:'Nanzhao个人Incense World；不造太古同名地',520:'Sea People的该Incense World完整称形；非全香火海民',533:'Qilian山形仅落月村旁旧山受限表层；不復活退休683',543:'Vermilion Bird墓域；历代与具体一代墓的范围分别保',
}
assert set(policies)=={int(x['form_id'][5:]) for x in forms}
out+=['','## 55个实际forms','','以下每行均为明确支持限定式的C意见；中文错误说明待局部A处置，未因此改正式表。','',
 '| Form | 表层 → 现行parent | C限定 | 首锚 |','|---|---|---|---|']
for row in forms:
 out.append(f"| {row['form_id']} | {row['zh_form']} → {row['item_id']} | {policies[int(row['form_id'][5:])]} | {row['context_anchor']} |")
(HERE/'review-index.md').write_text('\n'.join(out)+'\n',encoding='utf-8')

# Genuine independent Chinese reads: only complete outputs, including explicitly repeated batches.
contexts=[json.loads(s) for s in read(HERE/'chinese-context-read.jsonl').splitlines()]
unique={x['paragraph_id']:x for x in contexts}
source={x['paragraph_id']:x for x in (json.loads(s) for s in read(LAYERS['W']/'inputs/paragraphs.jsonl').splitlines())}
assert all(source[k]==v for k,v in unique.items())
scope={
 'counter_task_id':'01a11617-3144-7942-ac64-85f15ffa55a8',
 'all_nine_literary_files_read':json.loads(read(HERE/'input-verification.json'))['literary_files'],
 'independent_chinese_source':record(LAYERS['W']/'inputs/paragraphs.jsonl'),
 'independent_unique_paragraphs':len(unique),'read_log_entries_with_repeats':len(contexts),
 'independent_paragraph_ids':sorted(unique),
 'inherited_not_C_reread':{'W':{'task_id':'01a1146c-1b1a-74d2-b4c8-9b0d8c312534','canonical_navigation':[0,6549]},'AY':{'task_id':'01a1154b-0615-7310-a33f-60e1ccc150a7','canonical_navigation':[6550,16641]},'BS':{'task_id':'01a115c3-0f75-7fb3-a57e-05db8cc4f29f','literary_batches':'A-P','supplement_distinct_navigation':6249,'wide_Sanmo_dependency':'first 45 of 96 only; focused place query separately completed'}},
 'limits':'Nine literary files full read. Navigation counts are not actual naming-use counts. The independent log contains repeated windows and auxiliary context; no navigation sample substitutes for all-package literary review. Direct-read-log records display requests; truncated broad requests are not full-read assertions. Related P/C/A substantive clauses were subsequently narrowed and read.',
 'unresolved':['R1 Tianzun/Nie/Nirvana overlap','R2 SU-001518-P0010 and SU-001537-P0030 minimum constructions','bounded Chinese explanatory repair: Abode Wall, Eastern Sea, Earth Planet and forms473/474','original P explicitly bounded uncertain identity/orthography remains bounded; no future patch consumed']}
(HERE/'reading-scope.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
report={'mechanical_scope_only':True,'items':len(items),'item_unique':len(refs),'forms':len(forms),'form_policies':len(policies),'every_item_has_locked_literary_location':all(refs.values()),'independent_contexts_exact_match':True,'independent_unique_paragraphs':len(unique),'producer_read_only_qa_completed':qa['checks_completed'],'literary_decisions':'counter-review.md + additional-uses.md + sources-review.md; no computed acceptance'}
(HERE/'review-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
