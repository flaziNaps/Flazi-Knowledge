"""Synthetic schedule decisions and event replay, without model inference."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import runpy
import tempfile
import unittest

import yaml

from tools.validate import KINDS, ROOT, parse, validate

policy = runpy.run_path(str(ROOT / "skills/adaptive-review/scripts/policy.py"))
interval = policy["interval"]
select = policy["select"]
NOW = datetime(2026, 1, 15, tzinfo=timezone.utc)


class Scheduling(unittest.TestCase):
    def test_due(self):
        self.assertEqual(select([
            dict(id="later", due=NOW + timedelta(seconds=1), minutes=3),
            dict(id="none", minutes=3),
            dict(id="paused", due=NOW, paused=True, minutes=3),
            dict(id="now", due=NOW.astimezone(timezone(timedelta(hours=8))), minutes=3),
        ], NOW), ["now"])

    def test_priority(self):
        tasks = [dict(id="old", due=NOW - timedelta(days=4), minutes=5),
                 dict(id="weak", due=NOW, risk=2, minutes=5),
                 dict(id="prereq", blocking=True, goal=True, risk=2, minutes=5)]
        self.assertEqual(select(tasks, NOW, 10), ["prereq", "weak"])

    def test_budget(self):
        tasks = [dict(id=str(i), due=NOW, minutes=3) for i in range(10)]
        self.assertEqual(select(tasks, NOW), list("012345"))
        self.assertEqual(select(tasks, NOW, 2), [])

    def test_correct(self):
        for prior, days in zip([None, 1, 3, 7, 14, 30, 60], [1, 3, 7, 14, 30, 60, 60]):
            self.assertEqual(interval("recalled", prior), ("stable", days))

    def test_partial(self):
        for prior, days in [(None, 1), (1, 1), (7, 3), (9, 7)]:
            self.assertEqual(interval("partial", prior), ("fragile", days))

    def test_error(self):
        self.assertEqual(interval("missed", 30), ("forgotten", 1))

    def test_no_attempt(self):
        for result in (None, "skipped", "paused", "deferred", "shown"):
            with self.assertRaises(ValueError):
                interval(result, 7)


class EventReplay(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for folder in KINDS:
            (self.root / folder).mkdir()
        self.node, self.body = parse(ROOT / "tests/fixtures/before/knowledge/cs.queue.md")
        self.node["updated_at"] = "2026-06-10T10:00:00Z"
        self.assess = dict(schema_version="1.0", id="assessment.q1", node_id="cs.queue",
                           assessed_at="2026-06-01T10:00:00Z", method="explanation",
                           previous_level="unassessed", new_level="L2", independence="independent",
                           evidence="合成 Q1 独立解释尾入保持先后，头出取最早项",
                           rationale="独立说明顺序与操作的因果关系", issues=[], recommendations=[])
        self.review = dict(schema_version="1.0", id="review.q1", node_id="cs.queue",
                           scheduled_at="2026-06-01T09:50:00Z", reviewed_at="2026-06-01T09:55:00Z",
                           recorded_at="2026-06-01T10:01:00Z", status="completed",
                           method="自主解释", task="解释队列顺序", answer=self.assess["evidence"],
                           result="recalled", retention_status="stable", interval_days=1,
                           next_review_at="2026-06-02T09:55:00Z", assessment_id="assessment.q1",
                           reason="合成 Q1 独立回忆，首次间隔一天")

    def write(self, folder, item):
        path = self.root / folder / (item["id"] + ".md")
        body = "\n".join(self.body) if folder == "knowledge" else ""
        path.write_text("---\n" + yaml.safe_dump(item, allow_unicode=True) + "---\n" + body,
                        encoding="utf-8")
        return path

    def check(self, error=None):
        self.write("knowledge", self.node)
        problems = validate(self.root)
        if error:
            self.assertIn(error, "\n".join(problems))
        else:
            self.assertEqual(problems, [])

    def assessed(self):
        self.node["mastery"].update(current="L2", last_assessed_at=self.assess["assessed_at"],
                                    latest_assessment_id=self.assess["id"])
        return self.write("assessments", self.assess)

    def linked(self):
        self.assessed()
        self.write("reviews", self.review)
        self.node["retention"].update(status="stable", interval_days=1,
                                      last_reviewed_at=self.review["reviewed_at"],
                                      next_review_at=self.review["next_review_at"],
                                      latest_review_id=self.review["id"])
        self.check()

    def test_assessment_without_review(self):
        self.assessed()
        self.check()
        self.assertIsNone(self.node["retention"]["next_review_at"])

    def test_correction(self):
        original = self.assessed()
        before = original.read_bytes()
        event = dict(self.assess, id="assessment.q2", corrects="assessment.q1",
                     assessed_at="2026-06-02T10:00:00Z", previous_level="L2",
                     new_level="unassessed", independence="guided",
                     evidence="合成 Q1 回看记录确认先展示答案", rationale="原记录误将跟读当独立解释")
        self.write("assessments", event)
        self.check("latest_assessment_id")
        self.node["mastery"].update(current="unassessed", last_assessed_at=event["assessed_at"],
                                    latest_assessment_id=event["id"])
        self.check()
        self.assertEqual(original.read_bytes(), before)

    def test_link(self):
        self.linked()
        self.write("reviews", dict(self.review, assessment_id="assessment.absent"))
        self.check("assessment_id")

    def test_missed(self):
        self.linked()
        second = dict(self.review, id="review.q2", scheduled_at=self.review["next_review_at"],
                      reviewed_at="2026-06-02T10:00:00Z", recorded_at="2026-06-02T10:01:00Z",
                      result="missed", retention_status="forgotten", answer="从尾端取出",
                      next_review_at="2026-06-03T10:00:00Z", reason="合成 Q2 方向错误，明日换题")
        del second["assessment_id"]
        self.write("reviews", second)
        self.check("latest_review_id")
        self.node["retention"].update(status="forgotten", last_reviewed_at=second["reviewed_at"],
                                      next_review_at=second["next_review_at"], latest_review_id=second["id"])
        self.check()
        self.assertEqual(self.node["mastery"]["current"], "L2")

    def test_defer_before_plan(self):
        event = dict(self.review, scheduled_at="2026-06-05T09:00:00Z", reviewed_at=None,
                     status="deferred", answer=None, result=None, retention_status="unassessed",
                     interval_days=None, reason="合成提前改期，误填计划之前")
        del event["assessment_id"]
        self.write("reviews", event)
        self.node["retention"].update(latest_review_id=event["id"], next_review_at=event["next_review_at"])
        self.check("延期必须晚于原计划")

    def test_unanswered(self):
        self.linked()
        self.write("reviews", dict(self.review, answer=None))
        self.check("answer")

    def test_distinct_round(self):
        self.linked()
        later = dict(self.review, id="review.q2", scheduled_at=self.review["next_review_at"],
                     reviewed_at="2026-06-02T10:00:00Z", recorded_at="2026-06-02T10:01:00Z",
                     interval_days=3, next_review_at="2026-06-05T10:00:00Z",
                     reason="合成 Q2 另一次独立回忆，同答但新场次")
        del later["assessment_id"]
        self.write("reviews", later)
        self.node["retention"].update(interval_days=3, latest_review_id=later["id"],
                                      last_reviewed_at=later["reviewed_at"],
                                      next_review_at=later["next_review_at"])
        self.check()
        self.assertEqual(len(list((self.root / "reviews").glob("*.md"))), 2)
