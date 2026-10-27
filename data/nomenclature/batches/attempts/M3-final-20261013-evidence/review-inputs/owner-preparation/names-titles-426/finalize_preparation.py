"""Write the readable handoff and freeze this job's completed preparation."""
import json, sys
from inspect_scope import ROOT, BASE, OUT, jl, sha
from verify_preparation import verify

def md(value):
    return str(value or '留空').replace('|','\\|').replace('\n',' ')

def main():
    if (OUT/'output-locks.json').exists():
        from prepare_carriers import main as check_frozen
        check_frozen()
        return
    qa=verify()
    carriers=jl(OUT/'owner-carriers.jsonl')
    summary=json.loads((OUT/'selfcheck.json').read_text(encoding='utf-8'))
    issues=jl(OUT/'field-conflicts.jsonl')
    report='''# 既裁命名局部承载准备稿

本稿完成派单的426项表示准备：persons 97、organizations 109（含新增37）、titles 220。另处理指定的三多构式和退休接口。本稿已经冻结交付；不是最终 PROJECT P，不是 counter-review／adjudication，不产生 accepted、收据或正式 owner。表中所有标准ID均留空，局部键仅为 `EY01-OWNER::NOM-……`，由唯一最终出口在后续授权流程中统一分配。

当前 M1 为 D9A4；M2 EO→ES→EU subject 已以 rework-required 关闭，版本后继未接受。本稿只消费现有英语裁定和已有中文解释，未消费 EW 草稿，未研究或挑选新英语。旧3338项表不代表完整当前 M2；新增37项保留既有 NOM-003359—NOM-003395 预留号。

## 可承接值与最终P确认

`owner-carriers.jsonl` 是逐项载荷入口，包含标准表实际字段、局部键、继承英语、字段处分、P/A/源锚回指和实际用法记录号。`entities.preparation.tsv` 的270行与 `terms.preparation.tsv` 的156行严格使用现行标准表头，由 `local-row-map.tsv` 绑定到局部键。两张 TSV 是承载草案，标准ID留空、status 为 provisional；不能直接当正式表安装。category 非空值也是依据本项已裁对象/职衔含义的表示提议，由最终P确认标准表路由，不改变中文kind、称名边界或原身份。

418项 `en_preferred` 逐字等于指定 ex 当前主选；8项因已有链冲突或字段条件保空，原当前选择仍逐字保存。83项 pinyin 来自本项受审P明确的全形音写或明确列出的音写比较，仅作为中文转写，不改英文；当前范围内 NAME 无可直接复用的非空全形拼音。其余343项不猜读音、不从中文自动生成拼音，也不新判姓界。NOM-001598、001913、002050的既有异读空间保留。最终P应确认音写比较作为转写字段的承接，不能将“未选作英文”误写为新英文选词。

所有426项均附当前首锚的完整中文段/题头及散列，字面匹配通过。首见顺序继承既裁定位；本稿没有重新通读全书证明最早出现。新组织的有效中文字段取完整中文A、七项返修A及EU限定范围；落实 NOM-003362 四派联盟→SU-000247-P0038、003381 吕家→SU-000655-P0019、003386 孙家→SU-000645-P0035 三处首锚后继。公孙家196同名线索仍未证同指，不自动合并，也不宣布不同人/组织。四圣相关组织及散灵自命仙族保原适用边界，不能借 C07 未闭合的共用背景扩大；白虎圣宗1633两接口不据同形合一。NOM-003087、003250以EU有效说明与 NAME后继承接，旧 NAME-000804/000832只作历史证据。

## 精确交回的字段

| 对象 | 指定ex当前值 | 同链已有值或字段问题 | 本稿处分 |
|---|---|---|---|
'''
    for x in issues:
        report+='| '+md(x['item_id'])+' | '+md(x['current_selection_exact'])+' | '+md(x['reason'])+' | preferred留空，交最终P核既有采用优先级/承载条件 |\n'
    report+='''| NOM-001996 师父 | master / Master（依构式） | 关系称谓、呼语、为师自称和大小写条件不能折成无条件词头 | preferred留空，完整构式随附 |
| NOM-002732 大帝使者 | the Great Emperor's envoy; envoy of the Great Emperor of Dianluo | 当前字段含两个有条件构式 | preferred留空，不自行选一个 |

以上只交回受影响字段，其余既裁值、声源、锚点和条件继续承接。后三类字段空缺另见 `field-dispositions.tsv`：拼音未定343项；类别接口4项；全部行的最终P表示确认、M2有效版本绑定及标准编号尚未进行。这是本准备稿的明确边界，不是新研究、复审或验收任务的派发。

类别保空的4项为 NOM-000929 蚊兽王、001934 小紫、002134 金子、002989 小黑。后三项不为填枚举擅判 person／manifestation。蚊兽王同项旧 TERM-0503 现为 species，与当前中文kind=title的承载约束不兼容，保留既有表值并交回接口，不自行改旧类别或新建标准ID。

## 现有owner与多构式

只发现并检查到4个同形owner接口，完整旧记录随 `owner-reuse-suggestions.jsonl`：NOM-000929↔TERM-0503先解决kind/category接口；NOM-003336祭祀不复用属于祭祀活动NOM-000511的 TERM-0313；NOM-003337苏道不因同字同音合并既有 NOM-001237／ENT-0579 的人格、阶段与记忆声源；NOM-003380散灵自命仙族不自动复用 ENT-0359。没有提出无条件复用，也没有改写这些旧owner。

`conditional-constructions.jsonl` 完整保存 NOM-000030山门、000322师门、001996师父的既裁P构式与源载荷，不重做已有owner。山门保入口/宗门场域等局部指向，石门须实物条件；师门保 school／lineage 的传承/归属条件，不补血缘；师父保关系称谓、呼语、代词自称及大小写条件。三项均未选无条件唯一词头。

## NOM-000813／ENT-0348退休表示

`retired-ENT-0348.proposal.json` 保存 before、proposed_after、原退休A及当前源窗。最小替代表示仅改两个字段：旧记录的结构化 `first_source_unit` 留空，把原 SU-000899（具体P0039）迁入 notes 作为历史首锚。ID、夜无忧旧形、Ye Wuyou旧拼音/英语、deprecated状态和旧说明原值保留，去向仍为 NOM-000514／ENT-0199、当前首锚 SU-000409-P0044。

899的P0039/40/41/43校前均有夜无忧，D9A4校后为叶无忧；409P0044保当前叶无忧。草案保留这一实际历史，不制造第二人、别名、新同一/不同人判断。现行契约允许空first_source_unit但给warning；本稿不改validator。旧A曾保留结构化历史首锚并采用特定代码调整，此处提出的是适配现行未改validator的最小表示替代，**此替代本身仍须最终P确认，不能冒称旧A已经接受该新表示**。

## P/A及实际用法承接

`evidence/items.jsonl` 逐项携带完整原P条目、指定主选、原 materialization 载荷、当前中文字段、NAME继承/后继、源锚及精确回指。P/C原文和A身份均沿原字节；原载荷中的历史角色标签不是本稿签名。完整有效A可由 `provenance.A` 及输入锁定位，局部后继的P由 `provenance.P_after` 定位。没有用本稿生成者冒充既有文学P/C/A。

纠正两处本地回指：NOM-002626的旧P_locator107行只是他项提及，实际本项条目为同文件249行；NOM-003029的132行亦为他项交叉提及，实际本项为366行。只补精确回指，不改输入字节。

十四项接口A仅采用指明操作，禁止整行安装旧预览。本范围内12个精确操作保存在 `evidence/fourteen-precise-operations.json`。NOM-003178天罚殿殿主的旧预览仍含秦九言，故活动说明直接承接A的完整IF06处分：当前源秦九延、旧预览不授权姓名新值；原连续性、声源和不得添another／reborn／false条件照保。旧预览完整保存在证据中而不作为整行安装权。组织五跨度后继A已经采用，相关完整 after载荷照指定ex承接，不把其旧F01/F02/F04重新列为待审。

`evidence/actual-uses.jsonl` 有674条完整材料记录，实际关联本范围48项；其中673条独立锚/跨度均与D9A4当前段落散列和字面核对一致，另1条为四单元五跨度共用采用容器。其余378项并非本基底没有用法，而是没有单独列入该 materialization 流：它们的完整P构式和既有用法说明仍在逐项及共享载荷中继承，不能声称本稿新做426项逐跨度全书复审。

`evidence/inherited-use-carriers.jsonl` 保3个完整共享容器；容器内连带他项仅属原证据，未扩大本稿owner范围。`evidence/scoped-english-overlays.jsonl` 保114条作用于本范围的现行 after／共用载荷。不得仅据主形表丢弃这些冠词、大小写、数、等级、假设/承诺、亲属称谓、说者评价、后出披露和同指限度。

## 自检与未做的工作

54个实际输入文件散列核对通过；426项集合、标准表头、局部键/TSV行映射、类别兼容、418当前英语原值及8保留字段、83音写来源、426首锚字面、674原载荷等值、673现行用法段落散列与跨度、114局部后继、三构式和退休两字段差分均通过。详细结果见 `verification.json`；这是生成者自检，不是独立检查，不运行或宣称完整正式 pipeline QA。

根派单的9输入/506输出及357差分核验属于上游已完成检查，本稿没有据此宣称重新核遍506文件。没有将当前M2或M3记为accepted，没有写正式表、改源文、分配/重排标准ID、代签收据、等待未来M2、扩至M4/TP5或试译。

## 426项紧凑索引

下表的category均按上文为承载提议；“留空”均有逐项处分。完整文学条件、实际值与P/A回指在同序 `owner-carriers.jsonl`／`evidence/items.jsonl`，本表不替代载荷。所有记录仍待最终P确认及后续独立检查。

| 序 | 对象 | 中文 | 表/类别提议 | 中文转写 | preferred承载 | 当前首锚 | 字段情况 |
|---:|---|---|---|---|---|---|---|
'''
    for n,c in enumerate(carriers,1):
        r=c['termbase_row']; state=[]
        if not r['pinyin']:state.append('拼音留空')
        if not r['category']:state.append('类别留空')
        if not r['en_preferred']:state.append('英语单字段保留')
        if not state:state=['实值可承接，表路由待P确认']
        vals=[n,c['item_id'],r.get('zh_canonical',r.get('zh')),c['table']+'/'+(r['category'] or '留空'),r['pinyin'],r['en_preferred'],c['context_anchor'],'；'.join(state)]
        report+='| '+' | '.join(md(x) for x in vals)+' |\n'
    (OUT/'preparation.md').write_text(report,encoding='utf-8')
    handoff='''# EY job-01 冻结交接

派单的426项承载准备及指定退休/三构式接口均已完成并冻结。完成的是表示准备，不是最终PROJECT P或accepted；实际本任务身份由宿主 `thread.started` 识别，本稿不代签收据或终裁。所有正式ID留空，局部键仅供唯一编号出口使用。

准确基底为 `m3-effective-consumer-successor-20261011-ex/job-01/build/`。candidate组合锁为 `201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182`；外层锁为 `DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773`。54个实际输入文件逐项列在 [input-locks.json](input-locks.json)，当前中文D9A4与给定基底相符。M2后继未接受；没有消费EW。

- [可读准备稿](preparation.md)：处理原则、实际冲突、退休最小表示、用法覆盖边界及426项紧凑索引。
- [owner-carriers.jsonl](owner-carriers.jsonl)：426项实际字段、逐项已知/待最终P确认、精确P/A/源锚和用法回指。
- [entities.preparation.tsv](entities.preparation.tsv) / [terms.preparation.tsv](terms.preparation.tsv)：270/156行现行表头的局部承载稿；标准ID空、status provisional，需结合 [local-row-map.tsv](local-row-map.tsv) 消费，不能直接安装。
- [field-dispositions.tsv](field-dispositions.tsv)、[field-conflicts.jsonl](field-conflicts.jsonl)：418项英语原值，8项字段保留；拼音83项确切引用、343项留空；类别4项保留，非空类别亦为最终P确认的表示提议。
- [owner-reuse-suggestions.jsonl](owner-reuse-suggestions.jsonl)：4个同形owner接口，未靠同形自动合并。
- [conditional-constructions.jsonl](conditional-constructions.jsonl)：NOM30/322/1996完整既裁构式，未另选无条件词头。
- [retired-ENT-0348.proposal.json](retired-ENT-0348.proposal.json)：仅提出first_source_unit/notes两字段替代表示，历史SU899、夜无忧原形和NOM514/ENT0199去向完整保留；该表示替代本身待最终P确认。
- [evidence/items.jsonl](evidence/items.jsonl) 与其同目录证据：426项完整原载荷，674实际用法材料记录、3共享用法容器、114局部后继载荷、12精确接口操作及478个当前源锚记录。typed实际用法关联48项，不冒称426项新做逐跨度复审。
- [verification.json](verification.json)：生成者自检通过；673实际用法段的D9A4散列/跨度一致。未冒充独立审核或正式全管线QA。

英语单字段交回限 NOM1913、2469、2692、3034、3029（当前表与有效链优先级）、2869（纯数字与有条件No.）、1996、2732（条件构式）。其余内容继续承接，不因这些局部接口冻结全部内容。NOM3178遵十四接口A只应用命名片段；旧“秦九言”预览未整行回装。37新增的三处首锚修正及两项NAME后继按EU限定范围承接，未把EU整体转成accepted。

冻结锁见 [output-locks.json](output-locks.json)。锁存在后 `prepare_carriers.py` 只校验输入输出，零写入；`verify_preparation.py` 只重核且对照冻结报告。若要复现，应在另一获授权的工作目录复制4个脚本（inspect_scope.py、prepare_carriers.py、verify_preparation.py、finalize_preparation.py），依次运行后3个；不可在已交审/冻结的本目录删锁再覆盖。脚本只整理局部提案，不修改标准管线或冒充正式验证。

没有未完成的本job生产步骤；保留字段已给精确材料与处分，交最终P确认。M2/M3接受、正式编号、安装和独立检查均不由本稿宣称完成。
'''
    (OUT/'handoff.md').write_text(handoff,encoding='utf-8')
    if '--draft' in sys.argv:
        print(json.dumps({'readable_drafts_written':True,'frozen':False,'selfcheck':qa['result']}))
        return
    # Only our designated deliverables and reproducible helper scripts are locked.
    names=['inspect_scope.py','prepare_carriers.py','verify_preparation.py','finalize_preparation.py',
        'handoff.md','preparation.md','owner-carriers.jsonl','entities.preparation.tsv','terms.preparation.tsv',
        'local-row-map.tsv','field-dispositions.tsv','field-conflicts.jsonl','owner-reuse-suggestions.jsonl',
        'conditional-constructions.jsonl','retired-ENT-0348.proposal.json','selfcheck.json','verification.json','input-locks.json']
    names+=sorted(p.relative_to(OUT).as_posix() for p in (OUT/'evidence').glob('*') if p.is_file())
    locks={'status':'frozen preparation; not final P, independent review, adjudication or acceptance',
        'scope':'426 dispatched unowned rows; three construction interfaces; retirement NOM813/ENT0348',
        'standard_ids_allocated':0,'receipts_signed':False,'formal_files_written':False,
        'files':[{'path':n,'sha256':sha(OUT/n),'bytes':(OUT/n).stat().st_size} for n in names]}
    (OUT/'output-locks.json').write_text(json.dumps(locks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'frozen_files':len(names),'output_lock_sha256':sha(OUT/'output-locks.json'),'selfcheck':qa['result']},ensure_ascii=False))

if __name__=='__main__':main()
