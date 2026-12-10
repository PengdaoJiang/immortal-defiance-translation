# 贡献指南

翻译、考据与工具改进都欢迎。用普通 PR 提交，说明改了什么、对应段落或术语、怎样核对。错字、排版、文档和工具修正走常规评审；改变译义、人物声线或正式术语的提案，由独立读者核对实际用法，维护者记录取舍及理由。贡献者不需要数字签名、Codex 任务 ID、另填收据或重验旧里程碑。

改译时请编辑对应的[单元正文](translation/en/units/)或[书名、简介及卷题](translation/en/metadata.json)，用单元和段落 ID 定位；读者注的选用及显示位置见[读者注清单](translation/en/reader-notes.json)。改正式译名时更新[术语表](data/termbase/)，并核对实际受影响的用例。中文勘误写入[补丁账本](data/editorial/patches.json)，不要改原始底本。说明原文、旧译、拟改译文和理由即可。

输出会随输入更新：在仓库根目录运行 `python -B scripts/restore_master.py` 重新生成全文、对照和清单，再运行 `python -B scripts/restore_master.py --check` 做只读核对。将有变化的源文件和生成文件放进同一个 PR，不要手改生成文件或早期验收记录。查旧译用 Git 历史，纯文档等不影响成品的改动无需重新生成。

## 上传前在本机检查

预检用现有的 Python 3.11+ 和 Git；实际检查或上传 LFS 时还需要 Git LFS。

1. 从当前脱敏的官方 `main` 干净克隆或派生分支，不合入旧私有历史。用公开昵称和 [GitHub 提供的 no-reply 邮箱](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address)设置此克隆的 Git 作者身份，不用私人邮箱。投稿只推送指定分支。
2. 暂存后、提交前，在仓库根运行 `python -B scripts/check_contribution_privacy.py --staged`。推送前先更新可信的官方基线，再运行 `python -B scripts/check_contribution_privacy.py --range origin/main HEAD`；若 `origin` 是自己的 fork，则用指向官方仓库的 `upstream/main`。范围检查包括中途加入、后来又删掉的内容；不能只核对最后一版。
3. 预检以暂存内容和待推送提交为准。LFS 文件需要核对本地实体，只有指针或实体缺失不算通过；无法核对的二进制、归档和机器原始日志会阻断投稿。命中后在本地修正并复查，分享检查结果时只发类别和数量，不贴原值。

可选：在干净克隆中，原 `pre-push` 不存在或仅为 Git LFS 默认钩子时，把 [pre-push 模板](scripts/contribution-hooks/pre-push)装到 `git rev-parse --git-path hooks/pre-push` 所示位置，并确保可执行。不要覆盖自定义钩子；若另设了 `core.hooksPath` 或已有自定义钩子，先保持现状，按上面命令手动检查。模板只接受一次推送一个分支，先预检，再将同一推送交给 Git LFS；它不会随克隆自动安装。

## 写 PR 或 Issue 时

保留能复核的文学判断、公开引文和必要的差异；本机路径、机器标识、运行环境、个人信息、密钥和私有定位不属于投稿依据。不要粘贴原始对话、提示词、机器日志、截图、带访问参数的链接或编码后的归档。需要举例时，写一段已脱敏、可独立理解的摘录。

自动检查不能判断所有信息是否可公开，也看不到 PR 或 Issue 正文及附件。GitHub 上的检查已经晚于上传；维护者应从可信版本独立复查待合并的提交，并审阅说明与附件，不运行投稿分支中未审的检查程序。
