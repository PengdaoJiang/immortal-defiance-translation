# 来源 tier 窄兼容：独立技术核验

核验者 `/root/m3_install_compatibility_independent_sol`；2026-10-22。仅技术窄核，不是候选作者或文学审裁者。

## 结论

**准确生产代码和测试候选可由根合并，未发现本范围阻断项。**

- 生产脚本：`42CAAC45F6B21A05E69C908C765513B8342BF8333EEDB54F6BE57B09D5C28558` → `A1B9CDA33925A2D355154077A97B12AC9397BE6619C80F8179F3BBCBA459BCA4`。
- 测试：`7F14F2CF90EEFFD38748CE2C230105B3C31B9507513C173D1F587580E36E5E90` → `CE26E04ED21CC561251D1BAFED4C5C7E59F4CEA241BC518740B6D8F6F1E5E01C`。

新增的只是现有 `authoritative-reference / journal-article / scholarly` 元数据组合，不把来源登记变成结论、attested范围、命名或文学接受。本件不批准三条来源的文学结论、working组合或后续安装。

## 独立实果

完整读作者 review、output-locks 和准确代码／测试差分，核同冻结 output-locks `16D7721CAE61FA36839E0900CCA25F9DB5559EF0ABD922B4DE8ED8A5F72BFC3A`、19件输出及22件输入。两份补丁分别以只读 `git apply --check` 复验，均 exit 0。

完整 raw byte 对照只有一处六行插入：两行注释、四行条件与赋值。除 `validate_nomenclature` 外模块 AST 未变；原测试方法和其他测试 AST 均未改，仅新增所列三方法。没有来源ID白名单、tier或kind转换，没有修改专业英语资格、语言约束或责任链路径。

本核验没有照搬作者的 AST 来源片段测试：独立建一单元、一段、零命名条目的小工作区，使用**完整旧／新 validate_nomenclature 各320次**。8 tier × 10 kind × 4 authority，旧16种、新17种；唯一新增为上述三元组，零移除。所有不允许组合均仍返回该组合错误，没有其他夹具错误掩盖增量。

三条实际技术用例经完整小校验器运行：旧版恰报三条组合错误，候选零错误。通过 Python return-event 观察真实校验帧中的解析字典，全部11字段与冻结用例逐值相等，未另外编写解析／接受规则。

另加11个负例（语言、非法日历日、ID、未知tier/kind/authority、必填文本及重复ID），全部拒绝。7项选定 nomenclature 测试全部通过，包含三个新增测试，以及原schema、中文经文primary、英语不得支持M2、空模板不完工等路线。新增来源和 verified ENPR／approved rendering 仍不能越过缺失的真实M3档案而完成英文命名。

选定测试不调用原测试类的全书 setUpClass：替以合成一单元语料和一个合成local source，私有空表与标准表头。原小夹具的scope／coverage桩保留；给baseline准备及M2 guard设 fail-closed哨兵，实际未调用。自建工作区初次缺N0 coverage空表时中止；补齐标准空表后完成上述实测，没有改生产代码或断言以放行。

## 原作者来源对位

独立读取 P1 names-six/sources.json 与 P2 astral-nine/source-proposals.jsonl，而非仅信 case-provenance-check 的布尔值：

- Zikpi 对象与快照 original_author_record 完全相等；标题、出版者、URL、访问日、support 映射准确，原完整 read_scope、limit、作者名保留在notes。只读指定显示段落，不升级整篇、虚构全称或持有者权威。
- Yano 与 Benn 对象除准确预留ID映射外全部元数据逐字段相等。Yano保准确题名、467对应词与462/468范围及未核peer-review声明；Benn保九页书评的原读域与289词形窗口，不冒称已读被评专著或复活撤回来源。

三条均保持 authoritative-reference/journal-article/scholarly，未改标peer-reviewed-research。未访问网页/PDF，也没有在技术核验中补作peer-review或文学适用性判断。working全文件只保留当时取样出处，不把其可变字节当最终文学依赖。

## 正式状态与停止

19个正式／支持文件前后hash相同；M2仍 `2698C00313C7FBA44CC646A846BA541380FDD22816B2DC13B24024F66DBE23CA`，registry仍 `BD9ACB1A0BCA31DE2E5709D9EA1ED989DD4F200F4BA93B7A05BF8382E07BB409`。M3、pilot、style当前stale均原样保留，不修布尔、不伪称后继接受。

运行时已有13份M5单位及其完整状态行前后未变；未锁并行更新的整张status表，不妨碍新增就绪稿。正式 sources、脚本、测试、收据、snapshots、gate等均未写入。未运行当前全库／历史长检查、真实M2 guard、M2事务、安装或全书准备。

实读和输入身份见 input-locks.json（52件），实果见 results.json、selected-tests.log。verify.py可复现限定小夹具；freeze.py只复核锁和已有M5行并冻结本目录，不做正式写入。合并及实际后继仍由根按单一正式出口办理；本角色到此停止。
