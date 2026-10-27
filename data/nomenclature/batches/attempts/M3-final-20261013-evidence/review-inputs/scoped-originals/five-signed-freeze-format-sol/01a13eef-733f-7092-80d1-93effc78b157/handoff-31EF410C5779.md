本 job 仅交付五包真实 CLI C 的准确字节冻结兼容；没有文学判断、真实 C 确认、收据或接受。整理身份为本 job `thread.started` 的 `01a13eef-733f-7092-80d1-93effc78b157`。原五包 format 入口及其冻结输入均未改写；新入口仅提供 `--freeze-candidate`，沿用已冻 0080/WANGLIN 的确认快照与输出锁结构，实际差分见 [freeze-compatibility.diff](freeze-compatibility.diff)。

真实 C 在自己的同次活动 CLI job 中执行下列命令。当前目录必须是该 C 自身 `stdout.jsonl` 所在 job；意见 JSON 和确认文字均由该 C 本人制作。ARTIFACTS 的准确 P 已给定；其它四包沿同一命令更换 scope、主任务送达的实际签 P 及准确 SHA，不预设任何未来 C 身份或决定。实际 P receipt 仍须由主任务提供，预留号不能代作收据。

```powershell
$format = './build/cli-construction/m3-five-next-packages-reading-sol-20261015/job-01/format_review.py'
$freeze = './build/cli-construction/m3-five-signed-freeze-format-sol-20261015/job-01/format_review.py'
$signedP = './data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.rework-01-20261015.producer.json'
$pSHA = 'DFD4EB6732552067D299C6ABC3D6A18029B825FD667C6AEE81DE9C981A5E8B1F'
python -B $format --scope ARTIFACTS --signed-producer $signedP --expected-p-sha256 $pSHA --c-log .\stdout.jsonl --format-existing-review .\C-authored-opinions.json --out-dir .\candidate
Get-FileHash -Algorithm SHA256 -LiteralPath .\candidate\counter-review.candidate.json
```

该 C 阅读并确认实际候选字节后，自行写 `C-confirmation.md`：包含自己真实 task_id，并有以“我确认”或“I confirm”开头、同一行列明准确候选 SHA256 的肯定确认句。工具不生成这句话，也不把非空说明、待确认或否定句当作确认。将本人核定的实际 SHA 代入以下参数：

```powershell
python -B $freeze --scope ARTIFACTS --freeze-candidate .\candidate --c-log .\stdout.jsonl --expected-p-sha256 $pSHA --expected-sha256 <该C本人核定的64位候选SHA256> --confirmation .\C-confirmation.md
```

冻结只读取候选、formatQA、该 C 自身宿主身份和该 C 自写确认；另以准确旧锁内的五包 subject／manifest／P 身份边界核对。只在该 C 自己尚未冻结的候选目录新增 `actual-C-confirmation.json` 和 `output-locks.json`；候选、QA、确认原件与宿主文件不改写。拒绝 P／整理者代 C、错 SHA、错 QA 身份、跨 job 输出、已交回确认及已冻祖先目录。宿主身份及本人调用是授权依据；工具不能独立证明外部运行身份或文字作者。输出仍待实际独立 A 及主任务正式流程，不自动 accepted。

ART 新 P 与旧 unsigned 的 [只读核对](artifacts-reuse.json) 通过原 `compare`：316 条完整 item_records 相同，11 附件逐份字节及正式绑定相同，仅 candidate_local_path 迁移；subject、manifest 相同。变化只在确认／状态／guard 交付元数据，不触发未变范围重审；原读稿入口继续复用，不生成新签名。原 P 新增文字由真实 C 直接补读：

- `build/native-construction/m3-p-species-artifacts-20261013/final-standard-artifacts-rework-01-20261015/confirmation.md` — `C9A5D2FE4C2040688F1D9DD1A2AB32BC75509740583A19E562BDE4F40AE2C7C4`。
- 同目录 `reading-scope.md` — `6D60A3A0C973E90128AD619A0EC23EFA5D1DF43726EA7B3ED468BDB006E44882`。

[limited-qa.json](limited-qa.json) 的18项有限验证通过；全部夹具明确 UNACCEPTED，无真实 C 输出或成功 C 冻结。未重跑已由主任务核定的350输入／2279输出，也未冒称重新完成文学实读。其余四包仅核准确旧边界，未获本任务派发的新 P，不宣称已完成新 P 对合。

本次准确输入见 [input-locks.json](input-locks.json)，交付由 `output-locks.json` 冻结。只读复核：`python -B <本job>/verify_handoff.py`。首次机械冻结复用原 `freeze_handoff.py`；已有锁时只复核零改写。宿主管理文件不入交付锁，未修改。止于本兼容交付。
