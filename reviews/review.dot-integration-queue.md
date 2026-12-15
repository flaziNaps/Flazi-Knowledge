---
schema_version: "1.0"
id: "review.dot-integration-queue"
node_id: "test.dot-integration-queue"
scheduled_at: "2026-12-15T09:00:00Z"
recorded_at: "2026-12-15T09:03:00Z"
reviewed_at: "2026-12-15T09:03:00Z"
status: completed
method: "主动回忆"
task: "合成夹具 FIFO-01：先入队 4 和 9，出队一次，入队 7，再出队一次，说明理由。"
answer: "合成回答：先取出 4，再取出 9。7 从尾部进入，不会跳过已经在队列中的 9。"
result: recalled
retention_status: stable
interval_days: 1
next_review_at: "2026-12-16T09:03:00Z"
reason: "合成正常分支：首次独立正确，记录 1 天；不触发实际提醒。"
assessment_id: "assessment.dot-integration-queue"
---

## 补充说明

纯合成数据，不是个人复习记录。
