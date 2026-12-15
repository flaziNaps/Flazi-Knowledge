---
schema_version: "1.0"
id: "cs.print-queue"
title: "打印队列"
aliases: ["Print Queue"]
domain: "计算机科学"
status: learning
mastery:
  current: unassessed
  target: null
  last_assessed_at: null
  latest_assessment_id: null
retention:
  status: unassessed
  last_reviewed_at: null
  next_review_at: null
  interval_days: null
  latest_review_id: null
relations:
  prerequisites: []
  related: []
  part_of: []
  applications: []
  implementations: []
  contrasts_with: []
sources: []
created_at: "2026-12-15T12:45:26.009649Z"
updated_at: "2026-12-15T12:45:26.009649Z"
---

## 核心知识

P7 的打印队列按提交顺序管理等待打印的任务，采用[[cs.queue|队列]]的先进先出规则。

## 设计动机

即使中途还有任务到达，先提交的任务也应先得到处理。

## 工作原理

新任务追加到队尾，已有任务的相对顺序不变。只要队列非空，取走队首就会选中最早提交且仍在等待的任务。

## 个人理解

## 实际应用

## 错误认知

## 待验证假设

## 未解决问题

## 参考资料

[[2026-12-12-p7-print-queue|合成练习 P7]] 的题面与独立解释，适用范围限于按提交顺序调度的情形。
