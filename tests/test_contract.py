"""Replay synthetic artifacts only. No inference, Git writes or production asset reads."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml
from tools import validate as validator

PROJECT = Path(__file__).resolve().parents[1]
FIX = PROJECT / "tests/fixtures"
KB = PROJECT


def snapshot(root):
    return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def lookup(root, term):
    for path in (root / "knowledge").rglob("*.md"):
        node, _ = validator.parse(path)
        if term.casefold() in {s.casefold() for s in [node["id"], node["title"], *node["aliases"]]}:
            yield node["id"]


class Contract(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.live = Path(tmp.name) / "initial"
        for folder in [*validator.KINDS, "notes", "mistakes"]:
            (self.live / folder).mkdir(parents=True)
        shutil.copytree(FIX / "before", self.live, dirs_exist_ok=True)
        self.base = snapshot(self.live)
        self.ensure_valid(self.live)

    def ensure_valid(self, root):
        errors = validator.validate(root)
        if errors:
            raise ValueError(errors)

    def replay(self, writable=True, fail_at=None):
        # Model a conditional switch to a validated private copy, never a real commit.
        changes = {p: data for p, data in snapshot(FIX / "after").items()
                   if self.base.get(p) != data}
        if not writable:
            return changes
        if snapshot(self.live) != self.base:
            raise RuntimeError("conflict")
        if not changes:
            return {}
        staged = self.live.parent / "staged"
        shutil.copytree(self.live, staged)
        for index, (path, data) in enumerate(sorted(changes.items()), 1):
            if index == fail_at:
                raise OSError("injected")
            (staged / path).write_bytes(data)
        self.ensure_valid(staged)
        self.live = staged
        self.base = snapshot(staged)
        return changes

    def test_entries(self):
        for name in ("knowledge-graph", "knowledge-distillation", "mastery-assessment", "adaptive-review"):
            folder = PROJECT / "skills" / name
            raw = (folder / "SKILL.md").read_text(encoding="utf-8")
            prefix, header, body = raw.split("---", 2)
            self.assertEqual(prefix, "")
            meta = yaml.safe_load(header)
            self.assertEqual(meta["name"], name)
            self.assertTrue(meta["description"].strip())
            for link in re.findall(r"\]\(([^)]+)\)", body):
                path, _, anchor = link.partition("#")
                target = folder / path
                self.assertTrue(target.is_file(), link)
                if anchor:
                    self.assertIn("## " + anchor, target.read_text(encoding="utf-8").splitlines())

    def test_invalid_batch_stays_isolated(self):
        # An unrelated invalid record must block publication of the entire batch.
        path = self.live / "knowledge/cs.extra.md"
        path.write_bytes(self.base[Path("knowledge/cs.queue.md")].replace(
            b"cs.queue", b"cs.extra").replace(b"related: []", b"related: [cs.missing]"))
        self.base = snapshot(self.live)
        with self.assertRaisesRegex(ValueError, "目标不存在"):
            self.replay()
        self.assertEqual(snapshot(self.live), self.base)

    def test_identity(self):
        for term in ["cs.queue", "队列", "QUEUE"]:
            self.assertEqual(list(lookup(self.live, term)), ["cs.queue"])

    def test_batch(self):
        self.assertEqual(len(self.replay()), 4)
        before, body = validator.parse(FIX / "before/knowledge/cs.queue.md")
        after, updated = validator.parse(self.live / "knowledge/cs.queue.md")
        for key in ("id", "created_at", "mastery", "retention"):
            self.assertEqual(before[key], after[key])
        self.assertIn("尾入头出。", updated)
        self.assertIn("尾入头出。", body)
        self.assertGreater(validator.instant(after["updated_at"]), validator.instant(before["updated_at"]))
        target, = after["relations"]["implementations"]
        node, _ = validator.parse(self.live / "knowledge" / (target + ".md"))
        self.assertEqual(node["mastery"]["current"], "unassessed")
        self.assertEqual(node["retention"]["status"], "unassessed")
        self.assertEqual(list(lookup(self.live, "Queue")), ["cs.queue"])
        subprocess.run([sys.executable, str(KB / "tools/validate.py"), str(self.live)], check=True)
        first = snapshot(self.live)
        self.assertEqual(self.replay(), {})
        self.assertEqual(first, snapshot(self.live))

    def test_invalid_edges_and_history(self):
        self.replay()
        queue = self.live / "knowledge/cs.queue.md"
        other, = set(queue.parent.glob("*.md")) - {queue}
        for kind, error in [("prerequisites", "循环"), ("part_of", "循环"),
                            ("related", "对称边重复"), ("contrasts_with", "对称边重复"),
                            ("applications", "目标不存在"), ("implementations", "自引用"),
                            ("mastery", "与历史不符")]:
            with self.subTest(kind=kind):
                for path, neighbor in [(queue, other), (other, queue)]:
                    data, body = validator.parse(FIX / "after/knowledge" / path.name)
                    if kind == "mastery":
                        data["mastery"]["current"] = "L3"
                    else:
                        dest = {"applications": "cs.absent", "implementations": path.stem}
                        data["relations"][kind] = [dest.get(kind, neighbor.stem)]
                    path.write_text("---\n" + yaml.safe_dump(data, allow_unicode=True)
                                    + "---\n" + "\n".join(body), encoding="utf-8")
                self.assertIn(error, "\n".join(validator.validate(self.live)))

    def test_denied(self):
        self.assertEqual(len(self.replay(writable=False)), 4)
        self.assertEqual(snapshot(self.live), self.base)

    def test_conflict(self):
        with (self.live / "knowledge/cs.queue.md").open("a", encoding="utf-8") as f:
            f.write("并发补充\n")
        changed = snapshot(self.live)
        with self.assertRaisesRegex(RuntimeError, "conflict"):
            self.replay()
        self.assertEqual(snapshot(self.live), changed)

    def test_interrupted(self):
        with self.assertRaisesRegex(OSError, "injected"):
            self.replay(fail_at=2)
        self.assertEqual(snapshot(self.live), self.base)
        self.ensure_valid(self.live)

    def test_prose(self):
        self.replay()
        for folder, template in [("notes", "learning-note"), ("mistakes", "mistake")]:
            path, = (self.live / folder).glob("2026-05-03-*.md")
            document = path.read_text(encoding="utf-8")
            source = (KB / "templates" / (template + ".md")).read_text(encoding="utf-8")
            for heading in source.splitlines():
                if heading.startswith("## "):
                    self.assertEqual(document.splitlines().count(heading), 1)
                    self.assertTrue(document.split(heading)[1].split("\n## ")[0].strip())
            self.assertNotIn("待填写", document)
            self.assertIn("[[cs.queue", document)
        for data in self.base.values():
            self.assertNotIn(b"DEMO_PRIVATE_71", data)
