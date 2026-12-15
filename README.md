# Flazi-Knowledge

Flazi Learning Agent 的个人知识库，V1.0 · Phase 02。用 Markdown 保存学习内容，YAML Frontmatter 保存可校验状态，Git 保留变更历史。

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
