# 第十七归并：已实恢复、远端原字节核验

正式固定边界320106df53f339831ad0b839be54870e96d87bf0，tree 7fe2fc7679719fe7aceeb7368de39c2c94224244；1449完整draft／84812唯一源段，9/14卷包produced，非accepted，M5未完成。后出新稿另备。

## 恢复顺序
1. 按既有第十六恢复回执 [private-drive-link] 的原始底座条目取得e237f01b完整bundle17分片及3份历史LFS正文。仅继承该回执的原始底座，不需要第十六累计或六小增量。
2. 仅导入本累计Git：immortal-defiance-cumulative-e237f01b-seventeenth-20261031-053600.bundle，20882876 B，SHA256 0461a46e0ddc38548861067f17067bc7f4e079f6fa08a00ee5b9fef656d36e47；[private-drive-link] 。原baseline+本累计在全新空bare独立恢复，494提交、原标签、正式tree、历史原件、3份LFS正文及fsck核验通过；不借活动objects/alternates/hardlinks，无实际LFS checkout冒称。
3. WIP逻辑档案由完成版运输清单取得：[private-drive-link] 。清单1909 B，SHA256 738903ff25c6c89ebca30926e676b498ceab9673de00720ba0307115fe5feeb4。按index下载三片、核每片长度/SHA、顺序拼接再核整包；单片不是独立tar。前两片各16777216 B，末片873072 B。

片1 [private-drive-link]
片2 [private-drive-link]
片3 [private-drive-link]

拼成 immortal-defiance-wip-consolidated-seventeenth-320106df-20261031-053600.tar.gz，34427504 B，SHA256 2bf584822f09bacc354f796d5352595164191eaa7508ae9d3c8e9643ec8ca0c3。保留完整本地原包，因>=32MiB使用16MiB二进制分片，没有删内容。

## 实际验证与限制
新空目录独立展开7696数据成员并逐成员重读长度/SHA；36项必要Git依赖分别从其commit_oid:path读取，涉及e060f7d6和本次目标，不把旧路径误读成当前版本。纯恢复没有读取旧WIP包。另以独立冻结的7个权威旧包清单实做保全审计，7652个旧成员实例各字节版本全部保留，没有从旧包补新档案缺字节。候选、旧历史、正式稿及accepted状态不混同。

累计Git、三分片及完成版manifest已实际从Drive下载原字节核同；只用下载的三片按清单重组，完整包与本地准包逐字节一致，再核全部7696数据成员。捕获05:36:12.913801至05:36:14.514900 UTC，逐文件非全局原子；unstable/末变/vanished均0。后出的正文和审裁另备，不泛称本包保护后来状态。

后续小WIP基线标识必须为逻辑运输清单Drive ID private-drive-a8741903ea787faf0f，不是part001 ID；整包SHA保持上述值。后续快照须显式传base-transport-manifest及完成版锁，使用实际同目录archive_transport.py（9520 B/SHA8a91542153ced30c19f1d94feb5fd12b88dc44241fc291f64d55a503f00c1332）；已窄合main与单helper项，保留所有最新候选目录，不整文件覆盖scope。旧第十六及六增量保留但退出默认恢复链。

只在授权私有Drive目录传输，未改权限/公开/推送GitHub/唤醒本机。中断上传先查目录未见文件，再按实际用户授权和私有目录metadata核验后续传；不以中断标签认定用户主动停止。
