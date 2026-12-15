# V1.0 数据契约

schemas 下四份 YAML 是独立的 JSON Schema Draft 2020-12，约束 Frontmatter 的字段、类型、枚举、互斥条件和格式。required 内的键即使值为 null 也不能省略。除 corrects、assessment_id 和非源码资源的 source 外，所列属性必填。禁止额外字段。共享规则见 [存储约定](storage-conventions.md)。

## 节点

title 是显示名，aliases 收录中文、英文与缩写，domain 为领域。status 表示学习中 learning、持续使用 active、暂停 paused、归档 archived，和能力无映射。sources 只放已登记资源 ID，资源 node_ids 表示适用范围，无需镜像引用。mastery.target 未定时为空。新节点 current 和 retention.status 均为 unassessed，时间戳 created_at、updated_at 必填，两组历史指针、事件时间、间隔和下次复习初始为 null。

正文保留模板九个二级标题，顺序不限，允许空节。核心知识写已核实内容，个人理解只记本人表达，假设与事实分开。其他三类正文可留空，正式证据与回答写在结构化字段中。

## 掌握度

| 值 | 证据能支持的判断 |
|---|---|
| unassessed | 证据不足，不能等同于 L0 |
| L0 | 已确认未学习 |
| L1 | 能回忆基本概念 |
| L2 | 能独立解释原理 |
| L3 | 能应用知识解决问题 |
| L4 | 能分析机制、动机与取舍 |
| L5 | 能迁移并创造新方案 |

method 依次支持自主解释、独立答题、编程实验、实际操作、源码分析、工程实践、综合问题。evidence 写实际表现和可追溯出处，independence 区分独立、受提示、受指导。rationale 解释证据如何支持等级，issues 和 recommendations 分别列问题与建议。阅读、观看、AI 答案不直接证明掌握。人工核实来源、独立性和评级，缺证据不升级。

按 assessed_at 追加，首条 previous_level 为 unassessed，之后承接上一条 new_level。纠错用新 ID 和当前时间，corrects 引用同节点更早的记录并说明理由。节点 current、last_assessed_at、latest_assessment_id 对应最后一条的新等级、时间与 ID。

## 记忆与复习

scheduled_at 为原计划，recorded_at 为本次事件登记时间，按后者追加。completed 记录真实 reviewed_at、主动回忆方法、任务、回答或摘要、结果 recalled / partial / missed、保持状态 stable / fragile / forgotten、正整数天数、下一时间与理由。可引用同节点独立评估 assessment_id。间隔可参考 1、3、7、14、30、60 天，按证据调整，实际日程可偏移并解释原因。

skipped 跳过可另约，paused 暂停清空下次时间，deferred 延期必须晚于原计划。三者记录原任务及原因，实际时间、回答、结果为 null，不关联新评估，沿用上次保持状态与间隔（从未完成则 unassessed 与 null），不算失败。下一时间如有须晚于登记。节点 latest_review_id、status、interval_days、next_review_at 跟随最新事件，last_reviewed_at 跟随最近一次真实完成。复习不自动变更掌握等级。

## 资源

type 按 Schema 顺序支持官方文档、教材、大学课程、原始论文、开源源码、实验、博客、视频与社区讨论。author 可为机构，未知作者、版本或未验证时间用 null。url 与相对仓库根的 local_path 至少一个真实可用。记录领域、适用节点、前置节点、推荐理由和阶段（入门、进阶、高级、查阅）。credibility 区分一手、经审核、社区、未核验。源码另填 source 的仓库、分支/标签/提交类型与值、文件和行号或符号，优先固定提交。验证可访问性及内容后才填 last_verified_at。

## 校验边界

Python 负责解析、正文标题、文件名、时间顺序、历史回放、跨文件引用与图约束。Schema 不能独自保证这些条件。证据可信度、语义去重、外链有效性和历史是否被改写由 Agent 与用户结合 Git 差异核实。
