"""Static checks and isolated replay of a synthetic resource handoff."""
from pathlib import Path
import re
import shutil
import tempfile
import unittest

import yaml

from tools.validate import ROOT, KINDS, parse, validate

FIX = ROOT / "tests/fixtures"
RESOURCE = Path("resources/resource.demoqueue-v2.md")
NODE = Path("knowledge/cs.queue.md")


class PlanningResearch(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.live = Path(tmp.name) / "baseline"
        shutil.copytree(FIX / "mentor/p7", self.live)
        for folder in KINDS:
            (self.live / folder).mkdir(exist_ok=True)
        shutil.copyfile(FIX / "mentor/variant.py", self.live / "variant.py")
        self.assertEqual(validate(self.live), [])

    def test_references(self):
        files = [ROOT / "shared/knowledge-base-contract.md"]
        for name in ("learning-planner", "learning-research"):
            folder = ROOT / "skills" / name
            meta, _ = parse(folder / "SKILL.md")
            self.assertEqual(meta["name"], name)
            self.assertTrue(meta["description"].strip())
            files.extend(folder.rglob("*.md"))
        for file in files:
            for link in re.findall(r"\]\(([^)]+)\)", file.read_text()):
                path, _, anchor = link.partition("#")
                target = file.parent / path
                self.assertTrue(target.is_file(), link)
                if anchor:
                    self.assertIn("## " + anchor, target.read_text().splitlines())

    def test_weekly_replay(self):
        report = (FIX / "planning/2026-12-12-print-queue.md").read_text()
        template = (ROOT / "templates/weekly-report.md").read_text()
        self.assertEqual(re.findall(r"^#.*", report, re.M), re.findall(r"^#.*", template, re.M))
        self.assertNotIn("待填写", report)
        for key in re.findall(r"\[\[([^|\]]+)", report):
            self.assertEqual(len(list(self.live.rglob(key + ".md"))), 1, key)
        queue, _ = parse(self.live / NODE)
        self.assertIn(queue["mastery"]["latest_assessment_id"], report)
        self.assertIn(queue["mastery"]["current"], report)
        proposal = report.split("## 下周建议")[1]
        route = (FIX / "planning/ROADMAP.md").read_text()
        self.assertIn("未纳入正式计划", proposal)
        self.assertIn("暂停系统分页", route)
        self.assertNotIn("独立编写处理器", route)

    def test_resource_handoff(self):
        prior, _ = parse(self.live / NODE)
        for path in (RESOURCE, NODE):
            shutil.copyfile(FIX / "research" / path.name, self.live / path)
        self.assertEqual(validate(self.live), [])
        resource, _ = parse(self.live / RESOURCE)
        node, _ = parse(self.live / NODE)
        self.assertEqual(resource["node_ids"], [node["id"]])
        self.assertEqual(node["sources"], [resource["id"]])
        self.assertEqual(resource["source"]["ref"], resource["version"])
        for key in ("mastery", "retention", "relations"):
            self.assertEqual(prior[key], node[key])

    def test_unverified_and_missing_ref(self):
        data, _ = parse(FIX / "research" / RESOURCE.name)
        data.update(last_verified_at=None, credibility="unverified")

        def write():
            (self.live / RESOURCE).write_text("---\n" + yaml.safe_dump(data) + "---\n")

        write()
        self.assertEqual(validate(self.live), [])
        del data["source"]["ref"]
        write()
        self.assertIn("ref", "\n".join(validate(self.live)))

    def test_dangling_resource_node(self):
        raw = (FIX / "research" / RESOURCE.name).read_text()
        (self.live / RESOURCE).write_text(raw.replace("cs.queue", "cs.absent"))
        self.assertIn("node_ids 缺少节点", "\n".join(validate(self.live)))

    def test_interrupted_resource_link(self):
        # Only the node landed. Reconstruct the missing resource on a separate copy.
        shutil.copyfile(FIX / "research" / NODE.name, self.live / NODE)
        self.assertIn("sources 缺少资源", "\n".join(validate(self.live)))
        expected = (self.live / NODE).read_bytes()
        candidate = shutil.copytree(self.live, self.live.parent / "candidate")
        shutil.copyfile(FIX / "research" / RESOURCE.name, candidate / RESOURCE)
        self.assertEqual(validate(candidate), [])
        self.assertEqual((candidate / NODE).read_bytes(), expected)
        self.assertFalse((self.live / RESOURCE).exists())
