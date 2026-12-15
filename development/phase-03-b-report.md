# Phase 03-B 开发报告

2026-12-15 · Flazi Learning Agent V1.0

## 1. 概述

已在 Flazi-Knowledge 工作区整合四个技能，完成开发侧回归和隔离验证。正式知识库校验发现 0 个问题。改动尚未提交或同步到 GitHub。未安装插件或技能，未改 Dot、配置调度或开展 Phase 03-C。

## 2. 前置环境

工作目录为 flazi-knowledge，原独立目录为同级 Flazi-Learning-Skills。master 起始状态干净，当前基线与 [Phase 03-A](phase-03-a-report.md) 所记一致，为 `8b93efcd85dc906a2bacdf8612981fc80685142c`。读取 [Phase 02](phase-02-report.md)、03-A 报告、根规则及现行规范，复核 docs、schemas、templates、tools 与基线无差异。独立目录没有 Git 元数据，无法按提交区分其本地编辑，按文件现状全部保护。

## 3. 合并过程

先为独立工程与学习资产生成文件摘要，检查迁入路径无冲突、无符号链接。仅复制 skills、shared、tests 与 03-A 报告所需文件。根 README、AGENTS、CHANGELOG 和 .gitignore 逐项合并，保留原规则。调整 Q7 引用为仓库相对路径，历史报告加迁入提示。测试从当前根加载 tools.validate，取消对外部库环境变量的依赖。回归通过后才开发评估、复习，再扩展契约。合并与新增功能按以上阶段核验，未拆成 Git 提交。

## 4. 最终目录

```text
Flazi-Knowledge/
├── README.md  AGENTS.md  CHANGELOG.md  .gitignore
├── docs/  schemas/  templates/  tools/
├── skills/
│   ├── knowledge-graph/          SKILL.md  references/  examples/
│   ├── knowledge-distillation/   SKILL.md  references/  examples/
│   ├── mastery-assessment/       SKILL.md  references/  examples/
│   └── adaptive-review/          SKILL.md  references/  examples/  scripts/policy.py
├── shared/knowledge-base-contract.md
├── profile/  planning/  knowledge/  assessments/  reviews/
├── mistakes/  notes/  resources/  journal/  reports/
├── tests/
│   ├── fixtures/  scenarios/
│   └── test_validate.py  test_contract.py  test_learning.py
└── development/
    ├── phase-02-report.md
    ├── phase-03-a-report.md
    └── phase-03-b-report.md
```

## 5. 回归

合并后首次运行 19 项原库测试和 9 项 03-A 测试，28/28 通过。两个原入口格式通过，校验器 0 个问题。未发现嵌套 .git、重复 Schema 或失效本地 Markdown 路径。Q7 回放保留原文、别名、关系、初始状态和隐私检查。未重跑全部旧模型行为。

## 6. 掌握评估

[mastery-assessment](../skills/mastery-assessment/SKILL.md) 从唯一节点及完整历史出发，核实本次任务、原答、提示和出处。对照证据判断是否建议正式记录，不足时保留原值并给变式题。正式评估按 assessed_at 追加，previous_level 承接末条。修正另建 ID，corrects 引向同节点更早记录。当前值、末次时间和引用随历史更新，保留目标和保持状态。输出区分暂定建议、已保存结论和等待补证事项。

## 7. 自适应复习

[adaptive-review](../skills/adaptive-review/SKILL.md) 按预算选择候选，结合知识类型、当前等级、目标和近期题目提出变式。自测先出题等待，用户作答后再反馈。未答、取消或直接看答案不自动产生完成事件。明确跳过、延期和暂停分别记录，沿用保持与间隔。只有真实完成才更新上次复习时间。

## 8. 证据与分级

[分级依据与反例](../skills/mastery-assessment/references/rubric.md)区分 independent、prompted、guided，按真实贡献判断。AI 代答、跟读、未核实实验不能证明独立能力。证据不足保留 unassessed 或已证等级。明确未学为 L0，回忆定义为 L1，独立解释因果为 L2，代表性应用为 L3，机制与方案取舍为 L4，经验证的原创迁移为 L5。一次失误、跳过或久未复习均不自动降级。

## 9. 周期与优先级

[默认策略](../skills/adaptive-review/references/policy.md)采用 1、3、7、14、30、60 天。独立完整回忆为 stable，首次 1 天，后续升一档封顶 60。部分正确为 fragile，退一档最低 1。关键错误或无法回忆为 forgotten，1 天后针对误区换题。默认从实际作答起算，补登记时已过期则从登记起算并说明偏移。

默认 18 分钟，短题、推演、实践分别预估 3、5、8 分钟。先看点名，再看到期或阻塞、错误和保持风险、目标相关性、前置与重要性，最后比较日期和 ID。暂停排除，预算外不记失败。可选纯函数只计算给定信号，不调用模型或读写知识库。

## 10. 四技能协作

[共享契约](../shared/knowledge-base-contract.md)将提炼、定位、正式评估和保持管理分开。学习流程可止于笔记或候选。复习可把新的独立表现交给评估方，只有关联的同节点评估才链接 assessment_id。最终执行者合并两组快照和所有文件，一次核验和落地。交接只在会话内完成。

## 11. Schema 兼容

沿用四份 1.0 Schema、关系表、模板及原校验器。复习按 recorded_at 排序，scheduled_at 保留原计划，reviewed_at 只记真实作答。下次时间非空须晚于登记，延期还须晚于原计划。保持快照除最近完成时间外跟随最后登记。没有单独的首次排期事件，未发生复习时只给建议，不改快照。未增加任何持久化字段。

## 12. 幂等与异常

先查事件 ID，再结合来源、活动、轮次、任务、节点及实际回答核实。重放复用原记录，新轮次同答允许追加。无法区分时停止追加。基线漂移、校验失败、权限不足或无法整组落地时保留现状，按契约给未持久化包。部分落地先回读区分匹配、缺失和冲突，再拟补齐方案。未知结果不能盲重试。

## 13. 测试与检查

|实际命令或方式|观察结果|
|---|---|
|`python3 -m unittest discover -s tests -v`|首次 28/28，最终 42/42，其中新增 14 项|
|`python3 tools/validate.py`|合并后和最终全库均 0 个问题|
|`for d in skills/*; do python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py "$d"; done`|最终四个入口均有效|
|`git diff --check`、`git status --short -uall`、文件清单与相对路径检查|跟踪差异无空白错误，核对未跟踪文件、共享契约及引用|
|SHA-256 清单前后核对，检查新文件及差异的凭据模式|原学习资产与独立工程摘要一致。合成密码仅用于输入和断言。历史报告含本地路径，发布前仍需复核|

[场景与验证方法](../tests/scenarios/phase-03-b.md)逐项对应 12 个评估、14 个复习和 A–F 六个联合场景。场景共享证据，不能累加为独立测试数。

- 自动化包括直接计算到期、优先级、预算和间隔。固定记录回放覆盖纠错、历史承接与快照、未答、改期和同答新轮次。临时副本模拟无权、冲突、校验失败与部分写入中断。
- 独立 Codex 在合成环境显式读取技能，完成 11 例只读评级和三个交互分支。另一次演练对 session-r1 生成一条评估、一条复习和更新后的节点。复核原答与三个文件，L2、stable、下一次为 2026-12-16 09:03 UTC。重放前后摘要一致，原校验器复查临时库为 0 个问题。演练后在入口进一步明确排重先于出题，未重新运行模型演练。
- 逐项阅读核对材料、关系方向、等级依据和时间语义。格式与固定输入测试不证明 Dot 自动发现或真实服务端事务能力。

## 14. Git 与远端

本地 master 沿用原历史。沙箱代理初次失败，获准执行 `git ls-remote origin HEAD refs/heads/master` 核实查询当时远端与本地基线一致。origin 为 [公开仓库](https://github.com/flaziNaps/Flazi-Knowledge)。未暂存、提交、推送或改可见性。新增文件仍在本地工作区，远端没有本次交付。

## 15. 原工程保留

同级 Flazi-Learning-Skills 完整保留，不再作为测试依赖或维护目标。所有后续开发入口在当前仓库。

## 16. 设计调整

新增无依赖的可选周期和选题计算函数，方便验证确定性行为。保留纯文字执行路径。初次排期采用会话建议，避免创建虚假事件。复用原测试及临时副本，无调度器或新数据库。

## 17. 风险与未验证项

未测试 Dot 自动触发、GitHub 写入权限、并发事务及真实部分落地恢复。合成案例不能说明任意材料的归因质量。现有校验器不判定语义重复、提示真实性或周期选择合理性。公开远端不能承接未授权的个人记录。未配置私有仓库。

## 18. 开发验收清单

- [x] 非破坏性整合，统一入口，原工程与资产保留
- [x] 原测试与新增测试通过，数据规范兼容
- [x] 评估与复习技能、四方职责、证据分级与保持分离
- [x] 追加纠错、事件关联、快照更新、复习周期与优先级
- [x] 幂等、冲突、权限降级及共享契约更新
- [x] 开发报告和合成验收场景齐备

## 19. Phase 03-C 建议

下一阶段可先补充跨会话重复识别、混合提示归因和恢复演练，再按实际任务书确定范围。保留 Phase 04 的真实环境验收边界。本次未实施后续阶段。
