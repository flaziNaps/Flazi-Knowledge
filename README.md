# Flazi-Knowledge

Flazi Learning Agent 的个人知识库，V1.0 · Phase 03-D。用 Markdown 保存学习内容，YAML Frontmatter 保存可校验状态，Git 保留变更历史。

**隐私提示**　当前 origin 是公开仓库。个人记录保留在本地。普通 git push 可能把整个提交历史公开，写入远端前应确认单独授权的私有目标。

## 开始使用

先读 [Agent 操作规范](AGENTS.md) 和 [存储约定](docs/storage-conventions.md)。在仓库根目录使用 Python 3.10+，如缺依赖可在虚拟环境安装。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r tools/requirements.txt
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

从一次真实学习开始。在 notes 记问题和证据，检索已有节点。需要新节点时复制 [节点模板](templates/knowledge-node.md) 到 knowledge 下，以稳定 ID 命名，替换尖括号占位符，补全真实时间和已有来源。掌握度与保持状态初始均未评估。后续有证据再追加事件并更新快照。运行校验，检查 git diff 和新增文件后再按授权提交。

## 导航

- [架构和目录职责](docs/architecture.md) · [数据模型](docs/data-model.md) · [图谱](docs/knowledge-graph.md)
- [Dot 与 Obsidian 集成指南](docs/integration-guide.md) · [开发报告](development/phase-02-report.md) · [变更记录](CHANGELOG.md)

模板和测试独立存放。当前未接入 Dot，未启用自动调度。

## 学习技能

可按需单独读取，或由同一 Agent 按[共享契约](shared/knowledge-base-contract.md)顺序执行。

- [knowledge-distillation](skills/knowledge-distillation/SKILL.md) 提炼笔记、错误记录与候选证据。
- [knowledge-graph](skills/knowledge-graph/SKILL.md) 查询、查重、维护节点与关系。
- [mastery-assessment](skills/mastery-assessment/SKILL.md) 核验证据并追加正式等级评估。
- [adaptive-review](skills/adaptive-review/SKILL.md) 组织主动回忆，维护复习记录与保持状态。
- [adaptive-teaching](skills/adaptive-teaching/SKILL.md) 按意图和反馈调整讲解、推导与纠错。
- [code-mentor](skills/code-mentor/SKILL.md) 处理源码阅读、编程实验、调试与工程交付。
- [learning-planner](skills/learning-planner/SKILL.md) 提议路线、分析依赖、整理进度与报告。
- [learning-research](skills/learning-research/SKILL.md) 检索资料、核验来源和维护资源。

按[八技能路由表](shared/knowledge-base-contract.md#路由)选择主导方。提案须经用户采纳才成为正式路线。资料推荐默认不写库。

从本仓库根运行上述测试，无需另设知识库路径。tests/fixtures 下的 before 和 after 仅用于隔离回放，行为演练只提供起始材料。见 [03-A 验收场景](tests/scenarios/phase-03-a.md)和[开发报告](development/phase-03-a-report.md)。

[03-B 验收场景](tests/scenarios/phase-03-b.md) · [03-B 开发报告](development/phase-03-b-report.md)

[03-C 验收场景](tests/scenarios/phase-03-c.md) · [03-C 开发报告](development/phase-03-c-report.md)

[03-D 验收场景](tests/scenarios/phase-03-d.md) · [Phase 03 整体开发报告](development/phase-03-d-report.md)
