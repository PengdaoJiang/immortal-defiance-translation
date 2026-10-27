# FA job-01 冻结交接

完成EY01的343项、EY04的283项，共626个原空pinyin的表示准备。622项普通转写、3项继承有限主读、1项数字原形4876；after空值0。武东禅、囃古、朴南子仍有真实异读和未定姓界，非无条件定音。当前M2版本后继未接受，本稿不是最终P/C/A或accepted，须最终真实P确认与独立C/A后方可接受。

- [pinyin-diff.tsv](pinyin-diff.tsv)：626行局部键/NOM/中文及before/after精确差分；before均空。
- [transliteration-review.md](transliteration-review.md)：626项可读实值、当前锚与逐项依据。
- [pinyin-evidence.jsonl](pinyin-evidence.jsonl)：逐项完整中文说明、原锚文本/散列、承载位置、原P/A回指及必要后补字音证据。
- [reading-limits.md](reading-limits.md)：三个有限主读的剩余异读、精确局部锚、姓界和声源限制；另列4876与长尊会副长。
- [preparation-notes.md](preparation-notes.md)：普通转写的适用范围、格式、逐项核对及未核范围。
- [input-locks.json](input-locks.json)、[output-locks.json](output-locks.json)、[self-check.json](self-check.json)：输入/输出锁及生成者自检。

原426/326承载稿及83/43已填值原样不改。英语preferred、中文kind、称名边界、owner路线和编号无变更，未分标准ID或正式写入；EY02的399项与EY03的521项未处理。普通音节空格不充当分词或姓界，数字4876不添“编号”。原稿英文和类别保留字段不因补拼音解除。

已核626项字形、普通读义与静态转写、局部键映射、577个不同当前首锚、两包73个冻结输出文件及精确额外输入锁；仅在内存应用pinyin差分并回比，其余全部字段等值。没有重做全书实际用法或整包文学审裁，没有外访、独立核验或完整正式管线QA。全部异读限制已交付，没有留给本job继续生产的步骤；后续接受不由本稿宣称。

复核：`python -B build/prepare_transliteration.py --verify`（从本job运行）。锁已存在时只读校验并在内存重建比较，不覆写产物。获授权异地复现方法见preparation-notes.md，复现不依赖pypinyin。全部生成文件只在脚本所在build目录。

本次真实准备任务：`01a12ae7-cbf0-7433-b688-f660edf1ff5b`，取宿主首条thread.started；不代签历史文学链或正式收据。
