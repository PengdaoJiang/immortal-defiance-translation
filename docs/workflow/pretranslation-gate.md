# 全面英译启动闸门

本页记录初版开始全书英译时的阶段条件，不是日常勘误或投稿的门槛。当前译文与投稿入口见[维护入口](continuation-20260919.md#当前执行入口)，初版完整合同见[项目里程碑](milestones.md)。

## 已接受的上游

M1 完成中文全文对齐与有据限界，M2 完成锁定输入的去向、必要书外研究和独立审理，M3 完成全部活动对象及实际称名用途的英译命名。今天的提案可沿用这些判断，针对具体源段、证据及受影响用例说明新问题。

原阶段授权、停点及当时状态保存在[本文历史版本](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/78c613ee6c228f747430b4dc8ca287118528a78b/docs/workflow/pretranslation-gate.md)。

## M4：试译、风格冻结及技术放行

M4／TP5 的接受条件包括代表矩阵、TP5 边际效果比较、独立双语反审、裁定和风格冻结，见[里程碑合同](milestones.md)。复用样本时核对其当前源文、命名和风格依赖。

- 每个样本绑定当前源段落和命名依据。target mappings 的 source ID 集合与样本声明集合相等，映射按原文顺序单调前进；同一段落可连续映射到多个 segments，相邻 source IDs 可合为一个 segment。正式样本之间的源段落集合互斥，所有来源均须在声明集合内。TP5 对照组可使用同一片段，选定且完成审裁的最终稿进入正式 pilot 映射。
- 集合 producer 确认完整准确稿，独立 counter-reviewer 对照中文和锁定输出，第三任务 adjudicator 明确处置。试译与 style-freeze 分别满足现有三任务合同。
- 风格指南与 taste evidence 随实际变化更新，记录自然英语、声音和语域的依据；TP5 结论纳入 M4。
- pilot/style 决定、源绑定、机器覆盖、真实收据及锁定证据全部有效时，`pretranslation-gate` 输出 `ready_for_full_translation=true`。
- 阶段用途为 `local-workspace-only`；远端交换和公开使用分别遵循现行授权。

## 检查与维护

重放原阶段时，`gate` 与 `milestones` 读取其技术状态；检验后续修订按[贡献指南](../../CONTRIBUTING.md)核对实际差异。
