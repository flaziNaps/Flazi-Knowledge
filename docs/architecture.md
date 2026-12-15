# 架构与职责

Dot Memory 管理个人偏好、习惯与近期上下文。外部 Git 知识库持久保存经确认的学习资产。profile 只沉淀已确认的长期信息，planning 保留用户决策。冲突时核对原始证据和用户确认，不以会话印象覆盖历史。首选私有 GitHub 持久化，当前公开 origin 不接收个人数据。

| 目录 | 职责 |
|---|---|
| knowledge | 知识正文、正式边和可由事件还原的状态 |
| assessments、reviews | 每个事件一个文件，独立追加 |
| resources | 可追溯来源及适用范围 |
| notes、mistakes、journal | 学习笔记、错误复盘、过程记录 |
| reports | 日、周、月回顾，只汇总已有证据 |
| docs、schemas、templates | 操作规范、机器契约和创建起点 |
| tools、tests、development | 本地校验、隔离测试与阶段报告 |

一次写入以相关文件集合为单位。先在工作区准备新增记录及节点变化，校验整库，再以同一提交保存。查询快照发现分歧时先核对事件和 Git 历史。不得自动删除冲突记录。
