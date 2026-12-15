---
schema_version: "1.0"
id: "cs.d-adapter"
title: "D 适配器"
aliases: ["D adapter"]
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
created_at: "2026-12-15T12:16:58Z"
updated_at: "2026-12-15T12:16:58Z"
---

## 核心知识

在合成练习 Q7 中，D 适配器限制双端缓冲器 D 的操作，以实现[[cs.queue|队列]]接口。

## 设计动机

按到达顺序服务，避免新元素插到先到的元素前面。

## 工作原理

D 支持在两端插入和删除。适配器只从尾部插入、从头部删除。只要队列非空，队头就是最早加入且尚未取出的元素。

## 个人理解

## 实际应用

## 错误认知

## 待验证假设

## 未解决问题

Q7 未规定空队列出队时如何处理。

## 参考资料

合成练习 Q7（2026-05-03），tests/fixtures/dialogue.md 第 1 行。题面定义仅适用于本题，版本未注明。
