TITLES343 格式入口限定兼容已完成；这是机械准备，不是文学 C 或接受。真实整理身份由本 job 首条 thread.started 取得，见 titles-input-locks.json；不使用 owner 身份。

准确签 P：data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json，SHA256 EA11D49C3AF4732309F9CA08A7BF593F8EEBC8542FA8E52E09C437D4B5752C0C。subject／manifest 沿原入口，343 item_records 和前19附件完全相等；第20附件的真实确认保留，路径、8034字节及 SHA256 5161BAE8C180763CBB99F14D3763CE3BD75B03D601D2863EA06DBE4CE07F3733 均核验。全部20附件实际内容另核哈希。

prepare_titles_format.py 是旧 prepare_local_handoff.py 的本 job 副本；差分见 titles-compatibility.diff。格式函数仅增加准确签 P／真实确认兼容与当前 C 授权目录；旧逐项集合、subject、历史逐项与共同全文不可变校验仍在。该副本只开放格式模式，旧读稿入口继续使用原 job。输出要求全新目录；本 job 外只允许 build/native-construction/m3-titles-final-counter-20261015/ 的直接新子目录，且对应 thread.started 必须为 /root/m3_titles_final_counter。本整理没有读写该 C 的进行中草稿或日志，也没有在其目录建文件。相对 out-dir 按本脚本 job 解析；对 C 请使用绝对路径。

在仓库根目录可直接复用：

```powershell
python -B build/cli-construction/m3-places-reading-titles-format-sol-20261015/job-01/prepare_titles_format.py --format-existing-review <由真实C完整意见整理的现有schema-JSON绝对路径> --signed-producer ./data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json --c-log <该真实C自己的stdout.jsonl绝对路径> --out-dir ./build/native-construction/m3-titles-final-counter-20261015/<新的未冻结子目录>
```

输入沿现有 m3-n2-n4-naming-counter-review 键：schema_version=1、stage=M3、原 batch_id／subject_sha256、producer_output_sha256=上述准确签稿 SHA；counter_reviewer_task_id 必须等于传入日志的首条 thread.started。item_reviews 必须准确覆盖343项及 item_subject_sha256，每项 recommendation 只能承接真实 C 明确意见。新理由和任何新 C disposition 由其实际意见供给；工具不从 inherited_A 生成采用决定。历史字段缺省时逐字承入原 predecessor，若显式提供则必须相等。预留收据沿现有实际输入，不分号、不写收据。输出 candidate 与 format-qa 仍等待同一真实 C 确认准确字节。

check_titles_format.py 使用清楚标记的 UNACCEPTED FIXTURE，虚构测试标记 FIXTURE-NOT-A-REAL-C 不是真实身份，不可作为 C 材料。它仅检验标准格式传递、旧 unsigned 拒绝、目录边界、重复目录、item subject 和历史字段篡改拒绝；未读真实 C 意见、未模拟文学决定、未声称完整审读。测试通过见 titles-format-checks.json。fixture 独立留在 titles-fixtures/，与文学签稿分开。

输入／脚本／说明／fixture 哈希见 titles-input-locks.json、titles-output-locks.json。冻结后 `python -B check_titles_format.py` 只核输出锁。原脚本、输入和正式文件未改，无异常缺件。本交付不等 PLACES369；不能据格式成功宣称独立审读或 M3 接受。
