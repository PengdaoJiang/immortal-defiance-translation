# V08 r3：8＋累计10后继接收独立技术审

## 结论

**PASS，仅限下述 exact r3 技术候选。** 未发现新增必修漏洞。r3严格新增格式与原8＋4分离，真实累计10替换原4组件，并保留原八项作者、同一窄P/C及whole-A的实际责任。接收视图仅适配同一真实A的表示，不构成新文学判断。

审者 `/root/continue_m6_correction/review_v08_combined_reception`；原作者 `/root/continue_m6_correction/prepare_v08_combined_reception`。仅父 `/root/continue_m6_correction` 可决定 exact-hash应用及后续正式接收。本审未应用、未执行真实prepare/QA/apply，也不证明当前正文已经符合候选。

## 准确身份

- 固定只读commit：`1a149cd53d30496828f51dfa7c93657607959961`。未使用会移动的HEAD作证据。
- 作者目录：`data/editorial/m6/technical-20261106/v08-combined-reception-candidate-r3-20261111/`。
- 作者identity：5723 bytes，SHA256 `b8f2284828045b6d3d585d5b4ed6d3eb1cc20e15ddf43696a89a46c309646b46`。
- 作者REPORT：7601 bytes，SHA256 `fb5bb30db5f1d1d93494c4c46eb32d6e94865d179041ff0d026cad115f9c4ecf`。
- 完整patch：23553 bytes，SHA256 `d915ee358aef34b74f55213a75a6be513baebadd1b7754054dab7c5e2969b46f`。
- 完整候选：141818 bytes，SHA256 `0cd6a29612acc21cebb58ef200fd04d8a6ec656010cf7665b81adb765754759d`，位于checkout父目录 `v08-combined-reception-r3-testing-20261111/receive_volume_candidate_r3.py`。
- 未替换active基底：121624 bytes，SHA256 `d52aad98eddbfb014f515c29af35d7d525ff892acb3155a14058e1f8a8f0b1cd`。
- 现core combined reader：74278 bytes，SHA256 `8e7b4257ee51c1e4e2630caeacef2b1205b104cc83370b9267031b913fb19fde`。

已逐件校验作者identity所列outputs，按实际基底/候选重建的完整unified diff与所交patch逐字相同。一次有限只读`git ls-tree`只查固定commit中明确选中的原根/own children、候选小文件和该core；Git blob身份逐件等于当前锁定字节。不递归读其他树、源blob或移动HEAD，也没有checkout/fetch/commit或remote动作。

## 新增风险核对

1. **严格两组件及scope。** 新格式仅支持TR-V08、SU875–1122、248/13911、18 en/13文件、94 present/13817 missing、254旧en且无supersession，FINAL18固定`09AAB3C13FED3FA072774C95B56B784BEB4F726933001DA6780984E5E959387D`。原BASE/EIGHT/TWELVE不同身份保留。actual A组件的18个en地址实际从两份冻结delta取出：18个互异地址、13个文件；不是旧8＋旧4＋累计10。accepted pointers必须分别完整有序0–7和0–9，role_ids恰为五个不同实际作者。core原有重叠/源/基底检查继续在真实prepare执行，本审没有替代它们。
2. **原4完整继承。** 新helper比较原4与累计10前4的全部字段值，保留完整before/after/reason/hash/ID/pointer；仅新base revision、lossless flat source anchor和精确carried_from可不同。原源anchor与新增flat字段逐项对应，不仅比较after文本。该对应的作者负例记录已读取和hash核验，没有重跑作者整套。
3. **实际P/C范围与时间。** P根14522 bytes、SHA `ec259cda77f3c99af0cda502b0ab2db4e526686d21b2d88040f51b334c1d8968`；C根19338 bytes、SHA `a414c90893bd95c5ae86e6462a632a22431d10556f4193b215133d3b7e106120`。实际P78＋原26＝104、C82＋原31＝113各自保留，均非13911个人通读。原8责任及原4/先前view必须由各原作者确认；C直接选当前P根与全部三个孩子，C optional subject alias不可矛盾。实际UTC首冻P17:40:50.291099、C17:51:33.057729；各晚于其本人prior view。
4. **A view差分精确。** 原A根18682 bytes、SHA `68de7759d3958efa43ace93a8872a89986205df447778429f01c3619a67204d8`，文学首冻18:07:06.572435；接收view19176 bytes、SHA `c9e63bbe16d9f1f80c61c2434ff650580d8bf6a1b2f43bc1693c407ce3909c23`，实际view首冻18:11:18.051733。helper把除status/time/link/confirmation外的所有键值与原A精确比较，顶层键集合也精确比较；confirmation只准在完整原dict上加true的actual_final_literary_adjudication，原actual_independent标志保留。候选/components、scope、三原child、五身份及处置均不得改。原blocked A以needs-revision锁入history，不能充当final。P≤C≤viewA且均aware UTC；viewA另不得早于原A文学首冻。
5. **跨目录仅这一个例外。** configure新keyword默认false，仅successor路由传true。例外同时限定roles[2]实际A、TR-V08、唯一view输出地址，以及原input准确path/117488 bytes/SHA `43ab771ca6a15401870b6d410e43ed72e491008ba1615f1de53e826d87e7a00b`。原A无input_lock键不构成问题：原三个outputs中精确有该manifest，既有共同membership reader和core均支持。没有复制117KB input，也没有允许任意角色/目录借用。普通、旧V08、V07/V13仍默认同目录。
6. **direct edges与immutable guards。** 实际P/C/A各root和own children通过真实handoff哈希核对、现core `_role`及C-to-P metadata reader。actual A canonical direct_P_C_inputs逐行对P/C各自input声明中的完整identity row核对成员关系；没有解引用其中target/source。history八根及全部own outputs返回完整guard集合，含原A根/三孩子及blocked A；新P/C/A根和孩子仍由core plan的既有direct_inputs进入common guards。没有递归历史重验或临时空间依赖镜像。
7. **retention与非en。** actual A原input的selected indices合计254，另有4个互异non-en mapping（三segment notes、一title），且原A/view input字节相同。本审只核验这些明确声明与immutable身份，未读254个delta或目标正文逐项重验其after。真实retained-after验证、全subject计算、完整对象census/inversion仍必须由父的既有prepare完成；整个non-en/key-presence反演函数未变，不凭声明替代实际保持。

## 普通/V07/V13和安装边界

逐函数byte及AST证据：只有configure、is_v08_combined、prepare、main四个旧函数变化，且完整diff所示变化仅为exact例外/新格式dispatch。新函数只有configure_v08_successor、v08_successor_roles、v08_successor_plan。全部其他既有函数原样，特别是完整apply、census/inversion、retention、unit_invariants、selected_chain、guards、subject和所有V07/narrow函数。已审V13 literal与53present/35missing修正完整留在d52基底，不回退、不重审其语义、不重跑其QA或suite。

ALLOW、单次selected QA调用位置、旧receipt前缀/其他包保护和Exception rollback均不扩张。原writer仍非进程崩溃级多文件原子事务。core未修改。旧8＋4格式不会通过新18的strict contract，旧blocked A不会因representation view变成文学接受。

## 本审实际验证与未核部分

命令：`python -B -X pycache_prefix=<本审r3目录>/fresh-cache-never-created <本审r3目录>/check_review.py`。

**4个独立有限测试，一次，exit0，0.407s。**

- exact identities/diff、旧函数byte/AST、固定commit选中成员核对。
- 真实P/C/A metadata shape、完整history guard集、18地址/13文件、254 selector＋4 non-en声明及actual direct-edge声明成员核对。
- 默认同目录，以及5种显式例外逃逸（错误input地址/hash、错误view地址、错误A身份、将例外借给P）均拒绝。
- 6种Aview变异（未知顶层键、改原independent确认、删输出、blocked状态、改文学首冻、改作者）均拒绝。

作者10项0.388s的hash锁定记录和代码已读且复用；没有调用其test方法、重跑该10项或r1/r2/V13/core旧suite。实际metadata fixture只读取明确原根及own artifacts，未沿source/naming/history内引用读取。本审前置只读字段摘要曾遇到A根没有可选input_lock键的查询KeyError，随后按实际outputs选择原manifest；这不是receiver或任何测试失败，未改文学件。

真实prepare0、apply0、target QA0、源container读取/重hash0、cold/native0、formal IDs0、上传/remote0、派生helper0。固定commit只读Git树metadata查询1次。未核实际source/ranges、当前target before/after、最终subject重算、真实receipt分配/链、stage安装及rollback执行。这些仍是父后续正式接收的必要工作；contract-template含故意无效占位，不是可直接运行合同。

仅新写本审r3目录。没有改active、候选、r1/r2审件、实际P/C/A及旧锁、core、正文、control/receipts或Git refs/index。PASS为技术候选结论，不是文学C/A、真实scope接收或安装完成。
