# 三类生成源证据：有界独立复核

独立检查者 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol / xhigh / ordinary。结论：本次准确候选在所查范围内可接入，未发现新增必修；不是文学接受或真实 M2 装配成功的证明。

## 版本与实际执行

- 正式基底 raw `1C5E094A72D59170A4C3B5073A452ECFCCEB92B7CC7D57F2C5258FE13788C870`。
- patch `7124F4E0454F9599039D1A74BE1C6FC7317D605BF3F4D61548DF68005DE4A291`；内存候选 LF `90BEB32F724C37F24DB3287D775D25FAC19ED4B797B8A8DC72873E6370993614`。完整读差分并由基底重建，精确相同；作者冻结15输出逐件核同。
- 私有 `review_checks.py` 已真实执行，exit 0。采用冻结的 `enumerate_inputs.py` / `checks-complete.py`，仅把输出目录指向本目录；实际验证函数、锁、源对象、P/C/A处分和测试断言未替换。完整源/M1前检外仅加现有 receipt context，且限于单次同步 proof，离开后才进入另一历史/拟后态读域，不跨域缓存。

## 实际结果

1. 复算2156组及TP migration的276个不同path/hash引用：只有 critical、paragraphs、source-units 三类漂移，分别443、480、328处；其他273项当前hash相同。是机械引用枚举，不是重新文学阅读全部组。`enumeration.json` 保留每一引用及旧实物准确位置。
2. 新候选1251次三类引用共用一次真实新PROJECT P/C/A、签定24前态/11输入与四M1完整前检。两个JSONL旧D9／当前B180投影实际逐行比对全部字段、顺序、行数、序列字节；不是只信旧文件hash。旧文件只能来自所签旧critical的标准生成目录，不搜索任意历史副本。
3. 旧7404/D9上下文确为10个准确读目标，原四账本标准重建D9，真实旧registry解析到A7406。三类旧hash由原严格reader直接通过；测试禁止调用新的source locator，证明没有要求旧P补签未来三引用。三目标各w/wb/a/r+的12种写操作均拒；故意异常退出后，Path.open与三份当前生成文件恢复原值。
4. A56候选registry仅内存读视图另执行一次完整proof，三旧证据可读且当前B180及JSONL仍保留；未错误要求live registry永远等于旧C70E。此项仅registry拟后态测试，不是完整拟后态/实际安装验证。前轮D39完整拟后态读域证据按其原已冻范围继承。
5. 共27负例全部拒绝：旧/当前JSONL错误投影、额外行、三类错hash、跨文件hash、未允许路径、旧/当前metadata复用后漂移、缺新A及上述12写模式。三个实际proof均返回准确10目标域；新候选与A56各自调用一次，旧context创建另一次。

## 边界与保全

仅原三个函数的读取兼容及一个标准投影小函数变化；其他validator、当前source/anchor循环、M1封闭权限、事务commit/rollback AST均未变。新增历史Path仍通过只读路由打开，退出时复核旧/当前metadata锁；没有全局hash豁免、永久cache或新增接受开关。实际三类完整结果及负例错误见 `results-complete.json`，独立断言见 `review-results.json`。

未重跑前轮21继承组/8负例或29回归套件；本轮便宜的443引用循环属于新增三类1251接口验证，并非重做该旧套件。未采用作者早期reader-only结果作为完整证据，未跑全QA/guard/assembler/build/Git，未写任何正式文件或复制大源树，未裁定词句。输入锁包括实际有限读集与必要依赖的hash保全，不能解释为逐件文学实读。真实第三次标准事务及其完整写后验证仍由根执行；若出现后续错误须原样保留，不以本报告替代。

复现：在仓库根用既有Python以 `-B` 执行本目录 `review_checks.py`；它只写本私有目录。已冻结目录不要再次运行以覆写旧结果，应在新的私有输出目录复现。
