# 第二十独立恢复底座：已核回执

固定 Git 0fdbb0c82a7f622552332a055c4671284b98a456，tree 203b306135738770f559d55e5d174da7ec508cbb。1555 完整 draft / 91020 源段，10/14 produced，非 accepted；M5 未完、M6 未启。后续未提交稿及候选不冒此固定计数。

Git 累计 immortal-defiance-cumulative-e237f01b-twentieth-20261031-165900.bundle，25688202 B / SHA256 3e34aa8d97cae868ff0d6201858d24b1a21a84ed9c4e4150dcd44046c0979317：
[private-drive-link]
远端 raw 全字节核同。恢复只需原 e237 全包加本单一累计，不需十九或八小 Git 增量。新空 bare 已实际重建并核 HEAD/tree/tag、517 commits、完整源覆盖/正文/历史输入、fsck、无 active objects/alternates/hardlinks；历史三 LFS 对象原字节核全，不冒实际 LFS checkout。

WIP 逻辑整包 immortal-defiance-wip-consolidated-twentieth-0fdbb0c8-20261031-165900.tar.gz，48974170 B / SHA256 cc7a3b29f0a982ff1cf8f360ecfa1e807c201187ac8ffa55df5b3e3f9acd6970。超过32MiB，保整档，分三有序二进制片：
1. 16777216 B / d1168e947eabe5f73dedb12facbcc6bb6bf5cfb0644517fa9de3bca52530327c：[private-drive-link]
2. 16777216 B / d5b8eabd29e0d7be3d38770edd3ecdf1f4ec7f4339f07f71539d3c3863711e7a：[private-drive-link]
3. 15419738 B / ccbab5218bf26dc0b22d8b26de43cb6c6b7e36ed915124c3ba2ac3d10755953e：[private-drive-link]
三片逐件远端 raw 全字节核同。逻辑 completed manifest 1903 B / SHA256 335666f472f781590f4d8ad9f696cb6a1297d9be3b76002d672ca3f44f1bb563：
[private-drive-link]
manifest亦远端raw核同。逻辑base是此manifest ID，不是part；按index拼接后核整包长度/SHA才可解tar。

两个全新独立 WIP 目录实际展开均通过：每次9836数据成员/212305878 B逐件读写核hash，90必要Git引用从新独立bare核，93旧同路径版本完整保留。第二次只以远端下载三片及远端manifest在新目录重组，不借本地原整档。纯恢复无旧WIP外读，required_wip_base=None、deltas=[]。另独立读取十九底座+八增量九权威输入，9776旧成员实例全部历史字节保全；旧包仅作该审计依据，非恢复补缺依赖。

原完整e237包SHA256 50f060b2e0332cfaec3a6fa23fa301a57db4daa369f8597b982407ff3f5240fe；原LFS档SHA256 22d127301f236b7a9821170f5ab7c67d182d2bbf1a3a267186d6e2aa3d3d837b。原档仍保在此前已授权私有转移，不能省略原full/LFS。

采集始16:58:58.375677Z，文件捕获16:59:02.247487–16:59:04.749555Z。逐文件非全局原子；unstable/changed/vanished均空。后出内容须后续增量，不冒此底座已备。只在隔离目录恢复，不覆盖活动repo；不恢复运行中的进程，也不授文学接受。十九及更早旧档保留，验证完成后退出默认依赖；下一增量由本二十底座起算。17:30定报基线仍1531/89679及694段/h。
