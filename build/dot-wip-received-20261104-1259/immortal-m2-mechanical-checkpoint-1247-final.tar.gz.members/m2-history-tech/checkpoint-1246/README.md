# M2 历史读取兼容 WIP，2026-11-04 11:48 UTC

仓外纯机械代码，不改正式仓、不代签文学P/C/A；**仍未完成，不可合入或称M2/M3/M4通过**。补丁基线 CA3A0EE223C0DE799FBAD2A411319FFA473FA69721491D3C87D107E95114C927；脚本 SHA 07BEF84F188EAAF33809B9FCE1537234AA91C8265EE0FB52394880CA4BB08A99。旧接口和旧hook默认行为保留，新显式读路径不使用Path.open全局hook。24事务前态及源10项分别保留签名读取、前后watched、调用方字典私有冻结、链接及身份核验；旧域的 nomenclature/事务predecessor深层路由仍fail-closed。

- 三个真实P的24前态、11候选、P签manifest/output-locks精确Git视图通过；真实新M1树逐层endpoint到八补丁P并watch通过，入口独立核真实registry/M1输出、伪P report拒绝；实际P/C/A各角色字节9种替换全部被真实收据validator拒绝。
- 旧7A alignment由真实旧registry、182个P/546输出重算且全SHA相符，546输出纳入watch；实际新M1树且当前24项有16差异的旧源域实测 exit 0：旧M1 2093/182仅作历史校验、complete_for_translation=false，不改当前24、无全局hook、关闭域拒读；该结果冻结代码 SHA 7072CC1A540C969C4A12F074F90D55FCD2324D817C8188CA3CB8BDE783F4092B。
- 缺失screening JSON 通过签名当前P/C/A、24前态/11候选以及标准candidate和final-bound两个精确Git地址字节相等而读取：14,185,983字节、2181组、SHA 5DDC02E6E24D9569595AEF1C3C964768919408AED01507AB3618E19755A5B674，9项watch；路径与SHA篡改拒绝。此只证明载入，非完整screening。
- 本代码90项定向测试3跳过其余通过。补充48项 external-route/foundation/bounded-review，技术基线和本候选同为14 failures/14 errors、失败项目一致，不能称通过；另67项组两基线均1 fail/8 errors/3 skips。S4另127项测试通过，含此前C识别的字典/同字节域外symlink负例。
- 前一版759E在独立新M1树标准chinese-qa exit 0、M1 2093/2093，但source-audit仍有全局task_receipts 126项错误、nomenclature 136项错误，M2/M3均invalid，其中物理screening缺失；24正式前态哈希不变。因此命令只证明其M1结果，不证明screening/M2。07BE版标准CLI正在同类独立树重跑，未获终态。
- 剩余阻点：全局旧P/C/A dossier历史路径的精确原件读取、完整screening实际运行、深层M2/M3/M4消费者、完整终验；不得用局部selected report覆盖全局失败。测试脚本依赖原工作根/fixture，不是独立可执行包。

# 11:56 UTC 增量：精确收据原件有界域

- 现版脚本 SHA 18BA6D94FC0BDCF3F99A66332918713F52E2125030522D613181B06131D2DE88；新增脚本 m2_exact_receipt_originals.py SHA 23821D139D36517FFE11E42B4FADCA7BE37A9EC8AC5FD1320F2FCE6D7B63C6DC。基线不变，本README其余旧版摘要中的代码SHA为对应当时版本，非当前代码SHA。
- 完整任务registry此前126项错误来自76个缺失路径，按现有registry每一行的原路径/完整SHA精确读取，20个d7fa、56个d87ca，禁止任何现存漂移回退；保留同根、关闭后消失、活文件/registry身份和字节、缺失路径重现以及Git原件入/出核验。
- 原full governance validator通过3714条/465链、0 errors；从已签实际registry读取完整输出，实际76个Git原件和3639物理路径末核；非selected-report替代、非M2接受。已接到命令行的显式 --m2-exact-receipt-history 开关，不开启时旧默认保持。异常退出、实体漂移、缺失文件重新出现、未声明缺失路径、域开启后registry更改均拒绝；新域不安装Path.open hook。
- 90项定向回归3跳过其余通过，其他48及67组已知基线同样失败的记录仍见旧节。新版带显式开关的真实独立树chinese-qa正在执行，尚无结论。
- 前版07BE仅M1命令exit0；screening原件已越过，新的阻点为固定输入锁 build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv（A47C164CD62E64C4E46A5F843E80A66B28F9D628A7A68D76B303B8EA21DB7048）缺失；另TP materials旧路径缺失，已找到同SHA领域原件 data/research/translation-preparation/tp4-v2/materials-v2.json。全部依旧未终验，M2/M3不可称通过。

# 12:07 UTC 增量：旧screening输入与证据

- 此补丁当前脚本 SHA 1C0AFC8C434498947688718DADC688C67B84B34522A76867CD79E9C828D5878C；m2_exact_receipt_originals.py SHA 23821D139D36517FFE11E42B4FADCA7BE37A9EC8AC5FD1320F2FCE6D7B63C6DC；m2_exact_screening_originals.py SHA 72DD3E83FF889EFB906E0816ACD87A7EA2C88090CECD442FA88688636BE6E64C。前述早期代码SHA仅对应当时冻结版本。
- S7/S8独立树标准chinese-qa加明确 --m2-exact-receipt-history 均 exit 0，但这只证明M1 2093/2093；source-audit task_receipts valid=true/0 errors、M2/M3仍invalid、快照incomplete，绝不能宣称M2/M3通过。S8已越过两条旧input，下一阻点为旧迁移materialization-results路径。
- A47旧items与63F8 TP材料两项均用d87签锁领域原件明确读取、完整hash与原长度吻合；真实census3826项含427 TP，错误SHA拒绝，非文学接受。当前P签NAME原件1308行可读，真实P/C/A核验、假P报告拒绝，不修改NAME。
- 193条screening缺失证据中191已逐项定位：77为d7原同名Git路径、114为d87明确领域存储路径；全部重新cat-file读取完整SHA核对，并限定同源screening签锁和入/出watch，篡改SHA和未绑定screening拒绝。还剩2项无精确原件：organizations-seven-bounded-dispositions.tsv，SHA 9AC99DE435C88D0FCADFDDAC17504AAFB0E66829CE1218F4D5496A9D89034B23、42910字节；organizations-R040-use-addenda.tsv，SHA D65F5FE65A7BE60473EFB5E770DEFC753DAFEA8D134B63DB096BBA662648963D、1048字节。缺失时fail-closed，不推断、不重算文学判断。191并不代表193或完整screening通过。
- 90项定向回归3跳过其余通过。含本191视图与NAME恢复的S9独立新树标准CLI仍在运行，没有终态。完整M2/M3及两项缺失仍未解决，不可合入正式仓。全部为仓外代码与实验。

# 12:11 UTC 增量：两份组织原件已定位

- 此补丁脚本 SHA 566AF31AF95E0A3DEA1A117E99835EFAD7B513B83BCB439D423717C895974D54；screening固定清单模块 SHA 05236B0F99661EBDB6CB9427F1331111FCC55C6ABFB6D57DFFB4E6A41F6DEE51；先前191项/两项未定位的段落为当时状态。
- 193个screening签锁缺失路径均已有精确原字节：77个d7原同名路径＋116个d87明确领域路径。最后两项分别在 data/nomenclature/batches/attempts/M3-organizations-additions-20261011-seven-final/P-candidate-dispositions.tsv（42910B，9AC99DE435C88D0FCADFDDAC17504AAFB0E66829CE1218F4D5496A9D89034B23）与 M3-organizations-additions-20261011-chinese-final/P-CX-use-addenda.tsv（1048B，D65F5FE65A7BE60473EFB5E770DEFC753DAFEA8D134B63DB096BBA662648963D）；两项经真实原文哈希、长度及固定源锁3AB25EC95A63FACA086AC72B099A30FF63C61FF4A46C6189CBC6C9473B6A7EF7/04082133D16F666C5F772C8F9C5E7AA52527B6C68599F130AFE15765C0120A6C核验且纳入watch。未重算或决定文学内容。
- 193项view真实筛查样本读取、错误SHA/无签screening拒绝；现存实体漂移不由Git掩盖，缺失路径以同字节重现也拒绝。90项定向回归3跳过其余通过。193原件齐全只证明字节可读，不证明完整screening、M2或M3。
- 标准CLI（S10、明确历史收据域）独立树进行中，尚未取得结果。深层继承消费者、全守卫与真实终验尚未通过，禁止安装本WIP。

# 12:16 UTC 增量：修正自引用误拒与断链处理

- 当前脚本 SHA D2CC305F5FA446FFCA4EF3DB7BD6924D66289B4D27E4FB156F1A296379B8A82A。S9真实审计发现此前本接线错误复用了局部变量，将TP材料误判为screening自引用；现单独保存实际screening_path并修正input循环变量，保留真正自引用拒绝。新增测试test_m2_screening_self_reference.py：非screening材料可越过该检查、真实screening自身仍拒绝；mock上游仅测路径比较。
- 收据、screening和外部输入缺失路径纳入同根禁链接检查；临时fixture验证同字节重现、断链symlink重现、实体漂移及异常退出均拒绝。新域不使用Path.open全局hook，旧默认行为保留。
- 90项定向测试3跳过其余通过；完整193精确证据、两个组织原件及源锁、所有收据和旧M1的先前验证保留。CLI session 3027在已有build的独立fixture实际复跑，尚未终态。S10冻结版仍有已知自引用误拒，不可称修复通过。M2/M3/M4深层完整终验依然未完成，不可安装。

# 12:19 UTC 增量：默认行为收紧

- 当前脚本SHA：864d48e276c98f9c997a9754fc00db7bfda3bbb5abdd13e02669bffe57a99bcb
- 历史screening回退仅在显式收据域开启时启用；默认旧接口仍报原缺失且不调用新reader。新增单测覆盖默认不回退、真正自引用拒绝及保留材料不误判。92项定向测试3跳过其余通过；上游mock的单测只测控制流。
- 实际S11标准CLI仍在跑，其D2CC源码早于本默认门控但已显式启用同一读域；不能把未结束命令计入通过。M2/M3/M4深层继承与验收尚未完成，不可安装。

# 12:27 UTC：SIGKILL后私有备份，代码未变

- 补丁代码 SHA 864D48E276C98F9C997A9754FC00DB7BFDA3BBB5ABDD13E02669BFFE57A99BCB，与12:19相同；相对CA3A的patch不变。S11标准CLI被系统SIGKILL，exit 137，原因未确认，不能算通过或领域校验失败；日志 cli-s11-chinese-qa.log。
- 只读M2 nomenclature诊断11148仍在执行。s12-nomenclature.partial.log是12:27的片段、不是终态；期间只包装组证据读取器计数，未更改Path.open、未写正式树。当前不再启动其他重跑或完整副本。
- latest 48项external-route对照依旧与CA3A相同14 failures/14 errors，不称通过；92项定向3跳过余通过。M2/M3/M4完整验收仍未完成，禁止安装。

# 12:46 UTC 停止扩展、保留可恢复WIP

- 按最新指示停止扩大全局M2/M3重建，不启动大验证，不修改正式仓。会话11148诊断已真实终止exit 0（仅脚本正常结束）：screening遍历3826输入但valid=false、995错误；nomenclature valid=false、1571错误。此前标准CLI S11为SIGKILL/137，原因未确认；均不得宣称M2验收。
- 根据首错，工作副本新增将固定193槽view中的bytes传入继承P/C/A、附件、runtime的窄适配；保持P/C/A hash、角色、受锁文本等既有校验，原read_text统一换行语义保留。真实F388-0001单组得到1成员0错误，伪view、错P SHA、缺view、篡改C锁P均拒绝；193源证据视图及两个组织源锁实测、错hash/伪源锁view拒绝。该窄测不代表其余995错误消除或完整M2通过。
- 本版92定向测试3跳过其余通过。此继承读取新增部分尚未独立C审，也没有全量验证，不可合入正式候选。两个历史对照组旧基线本已失败，详前文。未发生文学决定、签名或正式仓写入。
- 此补丁新增两个固定清单模块、一个self-reference单测；可用 `git apply --check` 相对CA3A技术基线核验。所有日志与脚本仅供原工作根内复核，不是独立验收包。当前没有本子任务仍在运行的验证进程。
- 12:46 同行静态复核疑点：新 `_m2_screening_locked_bytes` 的物理分支当场核hash，但这些物理P/C/A、附件、runtime与共冻manifest未见全部注册到域退出末核；完整registry watch不一定覆盖非receipt附件。该疑点尚无篡改实证，不称绕过，必须在未来恢复此WIP前补证明或修复。按最新指令暂停，不扩建/不重跑。
