"""All generated records are synthetic test data."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml

from tools.validate import KINDS, ROOT, parse, validate

FIXTURE = ROOT / "tests/fixtures/test.alpha.md"
MARK = "synthetic test data"


def day(n):
    return f"2026-01-{n:02}T00:00:00Z"


def node(key="test.alpha"):
    item, _ = parse(FIXTURE)
    item["id"] = key
    return item


def assessment():
    return dict(schema_version="1.0", id="assessment.first", node_id="test.alpha",
                assessed_at=day(2), method="quiz", previous_level="unassessed",
                new_level="L1", evidence=MARK, independence="independent",
                rationale=MARK, issues=[], recommendations=[])


def review():
    return dict(schema_version="1.0", id="review.first", node_id="test.alpha",
                scheduled_at=day(2), recorded_at=day(2), reviewed_at=None,
                status="deferred", method=MARK, task=MARK, answer=None, result=None,
                retention_status="unassessed", interval_days=None,
                next_review_at=day(3), reason=MARK)


class Validation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for folder in KINDS:
            (self.root / folder).mkdir()
        self.node = node()
        self.write(self.node)

    def write(self, item, folder="knowledge", name=None):
        path = self.root / folder / (name or item["id"] + ".md")
        body = "\n".join(parse(FIXTURE)[1]) if folder == "knowledge" else ""
        path.write_text("---\n" + yaml.safe_dump(item) + "---\n" + MARK + "\n" + body,
                        encoding="utf-8")
        return path

    def valid(self):
        self.assertEqual(validate(self.root), [])

    def invalid(self, reason):
        self.assertIn(reason, "\n".join(validate(self.root)))

    def test_valid(self):
        self.valid()

    def test_required(self):
        del self.node["title"]
        self.write(self.node)
        self.invalid("title")

    def test_level(self):
        self.node["mastery"]["current"] = "L6"
        self.write(self.node)
        self.invalid("L6")

    def test_duplicate_id(self):
        self.write(self.node, name="copy.md")
        self.invalid("重复 ID")

    def test_relations(self):
        for targets, reason in [(["test.other"], "目标不存在"), (["test.alpha"], "自引用"),
                                (["test.beta"] * 2, "non-unique")]:
            self.node["relations"]["related"] = targets
            self.write(self.node)
            self.invalid(reason)

    def test_cycles_and_symmetry(self):
        for kind in ("prerequisites", "part_of", "related", "contrasts_with"):
            a, b = node(), node("test.beta")
            a["relations"][kind] = [b["id"]]
            self.write(a)
            self.write(b)
            self.valid()
            b["relations"][kind] = [a["id"]]
            self.write(b)
            self.invalid(kind + (" 循环" if kind in ("prerequisites", "part_of") else " 对称边重复"))

    def test_missing_assessment(self):
        self.node["mastery"]["latest_assessment_id"] = "assessment.missing"
        self.write(self.node)
        self.invalid("latest_assessment_id")

    def test_missing_review(self):
        self.node["retention"]["latest_review_id"] = "review.missing"
        self.write(self.node)
        self.invalid("latest_review_id")

    def test_orphans(self):
        for item, folder in [(assessment(), "assessments"), (review(), "reviews")]:
            item["node_id"] = "test.absent"
            path = self.write(item, folder)
            self.invalid(str(path) + " node_id")

    def test_history(self):
        first = assessment()
        self.write(first, "assessments")
        second = dict(first, id="assessment.second", assessed_at=day(3), previous_level="L1",
                      new_level="unassessed", corrects=first["id"])
        self.write(second, "assessments")
        self.node["mastery"].update(last_assessed_at=day(3), latest_assessment_id=second["id"])
        self.write(self.node)
        self.valid()
        self.node["mastery"]["latest_assessment_id"] = first["id"]
        self.write(self.node)
        self.invalid("latest_assessment_id")
        second["corrects"] = second["id"]
        self.write(second, "assessments")
        self.invalid("corrects")

    def test_deferred(self):
        event = review()
        self.write(event, "reviews")
        self.node["retention"].update(latest_review_id=event["id"], next_review_at=day(3))
        self.write(self.node)
        self.valid()
        event["result"] = "missed"
        self.write(event, "reviews")
        self.invalid("result")

    def test_after_completion(self):
        first = dict(review(), status="completed", reviewed_at=day(2), answer=MARK,
                     result="recalled", retention_status="stable", interval_days=1)
        self.write(first, "reviews")
        for status in ("paused", "skipped", "deferred"):
            upcoming = None if status == "paused" else day(5)
            event = dict(review(), id="review.second", scheduled_at=day(3), recorded_at=day(3),
                         status=status, next_review_at=upcoming, retention_status="stable", interval_days=1)
            self.write(event, "reviews")
            self.node["retention"].update(status="stable", interval_days=1, last_reviewed_at=day(2),
                                           latest_review_id=event["id"], next_review_at=upcoming)
            self.write(self.node)
            self.valid()
        event["retention_status"] = "forgotten"
        self.write(event, "reviews")
        self.invalid("不得改变")

    def test_dates(self):
        for value in ("2026-02-30T00:00:00Z", "2026-01-01", "2026-01-01T00:00:00"):
            self.node["created_at"] = value
            self.write(self.node)
            self.invalid("created_at")

    def test_resource(self):
        item = dict(schema_version="1.0", id="resource.test", type="source_code", title=MARK,
                    url=None, local_path="knowledge/test.alpha.md", author=None, version=None,
                    domain="test", node_ids=["test.alpha"], credibility="unverified", reason=MARK,
                    stage="reference", prerequisites=[], last_verified_at=None)
        self.write(item, "resources")
        self.invalid("source")
        item["source"] = dict(repository=MARK, ref_type="tag", ref=MARK, path=MARK, location=MARK)
        self.node["sources"] = [item["id"]]
        self.write(self.node)
        self.write(item, "resources")
        self.valid()
        item["url"] = "https://:123"
        self.write(item, "resources")
        self.invalid("url")

    def test_isolation(self):
        for folder in ("templates", "tests/fixtures"):
            target = self.root / folder
            target.mkdir(parents=True)
            (target / "invalid.md").write_text(MARK)
        self.valid()

    def test_cli_read_only(self):
        path = self.write(self.node)
        before = "---\nid: test.a\nid: test.b\n---\n" + MARK
        path.write_text(before)
        result = subprocess.run([sys.executable, str(ROOT / "tools/validate.py"), str(self.root)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn(str(path), result.stderr)
        self.assertIn("重复", result.stderr)
        self.assertEqual(path.read_text(), before)

    def test_placeholder(self):
        self.node["title"] = "<标题>"
        self.write(self.node)
        self.invalid("$.title 未替换模板占位符")

    def test_body(self):
        path = self.write(self.node)
        path.write_text(path.read_text().replace("## 核心知识", ""))
        self.invalid("缺少章节 核心知识")

    def test_template_fields(self):
        for folder, name in KINDS.items():
            template, _ = parse(ROOT / "templates" / (name + ".md"))
            schema = yaml.safe_load((ROOT / "schemas" / (name + ".schema.yaml")).read_text())
            self.assertEqual(set(template), set(schema["required"]), folder)
