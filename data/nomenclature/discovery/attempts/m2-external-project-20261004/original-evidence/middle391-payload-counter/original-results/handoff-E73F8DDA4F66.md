已交中391纠正候选，真实 C task_id：`01a104ae-df60-7dd1-8977-92286cf8dc4a`。建议根读取 `counter-review.md` 后裁定；原失败P／根恢复失败状态保持，没有M2接受。

- 输入391：372 NOM＋19 TP；305项限定挂接、86项不新增独立外源（含1729历史接口）。
- `payload/chinese-origins.tsv`：423行，ZHOR-009252—009674；TP另有49条external_claims。
- `payload/sources.tsv`：167行，SRC-M2-M391-001—167，11字段；不复用旧registry宽前缀。
- `payload/input-dispositions.fragment.json`：391组，M2-SCREEN-M391-0001—0391，原文学P/C/A及精确member scope、当前段／标题hash保留。
- 修正S9误挂、来源资格提升、范围漏展开和撤挂漏判等32项选择；1476仅S8，日期不补造。保1189／1199已deprecated输入，1729文化经878，不新批身份变动。
- 标准局部screening：valid=true、complete=true、391/391，305继承成员，9身份检查组；external_satisfied_inputs=0保留。补充源字段／锁稿校验通过。最终独立子目录reproduce-02的7份产物逐字节相同。

剩余接口：根裁本C；PROJECT具体核1189／1199已有身份链及1729→878，不靠本文化链改status／owner；保原有六项身份检查。根合并真实names/source及其他片段后重算projection，完成当前PROJECT独立审裁与标准装配／正式接收。本片段没有name-analysis、正式receipt或全池通过资格。

可复现入口在本job：`python build_payload.py --out reproduce-next`（子目录须尚不存在），再 `python verify_payload.py --out reproduce-next`。需同时保留字节不变的 `build_payload.base.py`；`base-corrections.diff`只列基础替换，完整纠正逻辑在`build_payload.py`。实际当前pipeline为31DF739E…，依据根已裁G窄后继；详C说明，未改主线。

本C、payload、代码与审计的冻结锁见`freeze.json`，三份payload锁附后。

| 交稿文件 | SHA256 |
| --- | --- |
| payload/chinese-origins.tsv | `C2F871DB56C9F0798EAA97C7928886115F832D5CBAC039362651B6437686361B` |
| payload/sources.tsv | `5551EE1B5622285BAEAD0EE8079466BF9497CA7B0E155BD64520A5C51A03BAE2` |
| payload/input-dispositions.fragment.json | `6E99ED886C5CB914BDE0684E719A28864EE9437408E50808470E388BCAB392AD` |
