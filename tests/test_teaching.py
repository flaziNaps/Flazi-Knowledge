"""Offline checks with synthetic inputs. No model or remote transaction is implied."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

from tools.validate import KINDS, ROOT, parse, validate


class Teaching(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_resources(self):
        for name in ("adaptive-teaching", "code-mentor"):
            folder = ROOT / "skills" / name
            header, _ = parse(folder / "SKILL.md")
            self.assertEqual(header["name"], name)
            self.assertTrue(header["description"].strip())
            for mode in ("examples", "references"):
                self.assertTrue(list((folder / mode).glob("*.md")))
            for file in folder.rglob("*.md"):
                prose = re.sub(r"^```.*?^```", "", file.read_text(), flags=re.M | re.S)
                for link in re.findall(r"\]\(([^)]+)\)", prose):
                    path, _, anchor = link.partition("#")
                    target = file.parent / path
                    self.assertTrue(target.is_file(), link)
                    if anchor:
                        self.assertIn("## " + anchor, target.read_text().splitlines())

    def test_p7_fixed_handoff(self):
        # Check the recorded output of the isolated run, not a classifier.
        shutil.copytree(ROOT / "tests/fixtures/mentor/p7", self.root, dirs_exist_ok=True)
        for name in KINDS:
            (self.root / name).mkdir(exist_ok=True)
        self.assertEqual(validate(self.root), [])
        queue, _ = parse(self.root / "knowledge/cs.queue.md")
        application, _ = parse(self.root / "knowledge/cs.print-queue.md")
        self.assertEqual(queue["relations"]["applications"], [application["id"]])
        self.assertEqual(application["mastery"]["current"], "unassessed")
        event_path, = (self.root / "assessments").glob("*.md")
        event, _ = parse(event_path)
        self.assertEqual((event["new_level"], event["method"], event["independence"]),
                         ("L2", "explanation", "independent"))
        note, = (self.root / "notes").glob("*.md")
        self.assertIn(note.name, event["evidence"])
        self.assertIn("第 2 轮", event["evidence"])
        self.assertIn("第 1 轮", event["rationale"])
        self.assertIn("无日志", note.read_text())

    def test_new_variant(self):
        fixture = ROOT / "tests/fixtures/mentor/variant.py"
        path = shutil.copyfile(fixture, self.root / "variant.py")
        run = subprocess.run([sys.executable, "-I", str(path)], capture_output=True, text=True, check=True)
        self.assertEqual(len(run.stdout.splitlines()), 4)
        self.assertIn("[0, None, None] [0, None]", run.stdout)

    def test_reproduce(self):
        path = self.root / "batch.py"
        shutil.copyfile(ROOT / "tests/fixtures/mentor/batch.py", path)
        cmd = [sys.executable, "-I", str(path)]
        failed = subprocess.run(cmd, capture_output=True, text=True)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("AssertionError: 2", failed.stderr)
        path.write_text(path.read_text().replace("count // size", "(count + size - 1) // size"))
        subprocess.run(cmd, check=True)

    def test_partial_recovery(self):
        # The note and assessment landed, the node is still at the original baseline.
        live = self.root / "partial"
        for folder in (*KINDS, "notes"):
            (live / folder).mkdir(parents=True)
        node = Path("knowledge/cs.queue.md")
        shutil.copyfile(ROOT / "tests/fixtures/before" / node, live / node)
        base = (live / node).read_bytes()
        note = live / "notes/2026-05-03-queue.md"
        note.write_text("# 合成记录 Q8\n用户先解释先到先出。AI 后给 H4 片段。\n")
        event = dict(schema_version="1.0", id="assessment.q8", node_id="cs.queue",
                     assessed_at="2026-05-03T10:00:00Z", method="explanation",
                     previous_level="unassessed", new_level="L2", independence="independent",
                     evidence="合成 Q8 提示前独立解释尾入不改变先后，头出取最早项。",
                     rationale="只评独立解释，排除随后 AI 的 H4 实现。",
                     issues=[], recommendations=[])
        record = live / "assessments/assessment.q8.md"
        record.write_text("---\n" + yaml.safe_dump(event, allow_unicode=True) + "---\n")
        saved = {p.relative_to(live): p.read_bytes() for p in (note, record)}
        self.assertIn("latest_assessment_id", "\n".join(validate(live)))

        candidate = self.root / "candidate"
        shutil.copytree(live, candidate)
        data, body = parse(candidate / node)
        existing, _ = parse(candidate / record.relative_to(live))
        data["mastery"].update(current=existing["new_level"], latest_assessment_id=existing["id"],
                               last_assessed_at=existing["assessed_at"])
        data["updated_at"] = existing["assessed_at"]
        (candidate / node).write_text("---\n" + yaml.safe_dump(data) + "---\n" + "\n".join(body))
        self.assertEqual(validate(candidate), [])
        for path, original in saved.items():
            self.assertEqual((candidate / path).read_bytes(), original)
        self.assertEqual(len(list((candidate / "assessments").glob("*.md"))), 1)
        self.assertEqual((live / node).read_bytes(), base)

        # Recheck the precondition on this synthetic single-file repair.
        def repair(target):
            if (target / node).read_bytes() != base:
                raise RuntimeError("changed")
            shutil.copyfile(candidate / node, target / node)

        concurrent = shutil.copytree(live, self.root / "concurrent")
        changed = base + "并发新增解释\n".encode()
        (concurrent / node).write_bytes(changed)
        with self.assertRaisesRegex(RuntimeError, "changed"):
            repair(concurrent)
        self.assertEqual((concurrent / node).read_bytes(), changed)
        repair(live)
        self.assertEqual(validate(live), [])
        self.assertEqual(parse(live / node)[0]["mastery"]["current"], "L2")
