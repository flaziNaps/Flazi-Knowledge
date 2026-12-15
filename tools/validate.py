#!/usr/bin/env python3
"""Read-only validation for Flazi-Knowledge."""
import argparse
from collections import defaultdict
from datetime import datetime
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas"
KINDS = {"knowledge": "knowledge-node", "assessments": "assessment",
         "reviews": "review", "resources": "resource"}
HEADINGS = "核心知识 设计动机 工作原理 个人理解 实际应用 错误认知 待验证假设 未解决问题 参考资料".split()
formats = FormatChecker()


def instant(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


@formats.checks("date-time", raises=ValueError)
def valid_time(value):
    return not isinstance(value, str) or instant(value).tzinfo is not None


@formats.checks("uri", raises=ValueError)
def valid_url(value):
    if not isinstance(value, str):
        return True
    url = urlsplit(value)
    return bool(url.hostname and url.username is None and url.port != 0)


class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = {}
        for key, value in node.value:
            name = self.construct_object(key)
            if not isinstance(name, str) or name in result:
                raise ValueError(f"第 {key.start_mark.line + 2} 行键非字符串或重复 {name}")
            result[name] = self.construct_object(value, deep=deep)
        return result

    def compose_node(self, parent, index):
        event = self.peek_event()
        if event.anchor is not None or event.tag is not None:
            raise ValueError("不支持 YAML 锚点、别名或显式标签")
        return super().compose_node(parent, index)


def parse(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("缺失 Frontmatter 分隔符 ---")
    end = lines.index("---", 1)
    return yaml.load("\n".join(lines[1:end]), Loader=Loader), lines[end + 1:]


def check_placeholders(value, location="$"):
    if isinstance(value, dict):
        for key, child in value.items():
            check_placeholders(child, f"{location}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            check_placeholders(child, f"{location}[{index}]")
    elif isinstance(value, str) and re.fullmatch(r"<[^<>]+>", value.strip()):
        raise ValueError(f"{location} 未替换模板占位符")


def read_schema(name):
    return yaml.safe_load((SCHEMAS / (name + ".yaml")).read_text(encoding="utf-8"))


def validate(root):
    errors, paths = [], {}
    data = {folder: {} for folder in KINDS}
    for folder, name in KINDS.items():
        schema = read_schema(name + ".schema")
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=formats)
        base = root / folder
        if not base.is_dir() or base.is_symlink():
            errors.append(f"{base} 缺少正式目录或为符号链接")
            continue
        for path in sorted(base.rglob("*")):
            if path.suffix.lower() != ".md":
                continue
            try:
                if path.is_symlink():
                    raise ValueError("不接受符号链接")
                item, body = parse(path)
                issues = list(validator.iter_errors(item))
                for issue in issues:
                    errors.append(f"{path} {issue.json_path} {issue.message}")
                if issues:
                    continue
                check_placeholders(item)
                key = item["id"]
                if key in paths:
                    errors.append(f"{path} 重复 ID {key} 首见 {paths[key]}")
                    continue
                if path.name != key + ".md":
                    errors.append(f"{path} 文件名应为 {key}.md")
                if folder == "knowledge":
                    for heading in HEADINGS:
                        if f"## {heading}" not in body:
                            errors.append(f"{path} 缺少章节 {heading}")
                paths[key] = path
                data[folder][key] = item
            except (OSError, ValueError, yaml.YAMLError, RecursionError) as exc:
                errors.append(f"{path} {exc}")

    def error(item, message):
        errors.append(f"{paths[item['id']]} {message}")

    nodes, resources = data["knowledge"], data["resources"]
    for kind, rule in read_schema("relation-types").items():
        graph = {}
        for key, node in nodes.items():
            targets = node["relations"][kind]
            graph[key] = targets
            for target in targets:
                if target not in nodes:
                    error(node, f"{kind} 目标不存在 {target}")
                elif target == key:
                    error(node, f"{kind} 自引用")
                elif rule["symmetric"] and key < target and key in nodes[target]["relations"][kind]:
                    error(node, f"{kind} 对称边重复 {target}")
        if rule["acyclic"]:
            try:
                TopologicalSorter(graph).prepare()
            except CycleError as exc:
                cycle = exc.args[1][::-1]
                error(nodes[cycle[0]], f"{kind} 循环 " + " -> ".join(cycle))

    for resource in resources.values():
        for field in ("node_ids", "prerequisites"):
            for key in resource[field]:
                if key not in nodes:
                    error(resource, f"{field} 缺少节点 {key}")
        local = resource["local_path"]
        if local:
            try:
                file = (root / local).resolve()
                if Path(local).is_absolute() or not file.is_relative_to(root.resolve()) or not file.is_file():
                    error(resource, f"local_path 无效 {local}")
            except (OSError, ValueError, RuntimeError) as exc:
                error(resource, f"local_path {exc}")

    histories = defaultdict(list)
    for folder, field in [("assessments", "assessed_at"), ("reviews", "recorded_at")]:
        for event in data[folder].values():
            key = event["node_id"]
            if key not in nodes:
                error(event, f"node_id 缺少节点 {key}")
            histories[key, folder].append(event)
        for key, node in nodes.items():
            events = histories[key, folder]
            events.sort(key=lambda e: instant(e[field]))
            prior = None
            for event in events:
                when = instant(event[field])
                if prior == when:
                    error(event, f"{field} 同一节点时间重复")
                if when > instant(node["updated_at"]):
                    error(node, f"updated_at 早于 {event['id']}")
                prior = when

    for key, node in nodes.items():
        for source in node["sources"]:
            if source not in resources:
                error(node, f"sources 缺少资源 {source}")
        if instant(node["created_at"]) > instant(node["updated_at"]):
            error(node, "updated_at 早于 created_at")
        check_history(node, histories[key, "assessments"], histories[key, "reviews"], error)
    return errors


def check_history(node, assessments, reviews, error):
    mastery = dict(current="unassessed", last_assessed_at=None, latest_assessment_id=None)
    seen = set()
    for event in assessments:
        if event["previous_level"] != mastery["current"]:
            error(event, "previous_level 与历史不符")
        if "corrects" in event and event["corrects"] not in seen:
            error(event, "corrects 必须引用同节点更早的评估")
        seen.add(event["id"])
        mastery.update(current=event["new_level"], last_assessed_at=event["assessed_at"],
                       latest_assessment_id=event["id"])

    retention = dict(status="unassessed", last_reviewed_at=None, latest_review_id=None,
                     next_review_at=None, interval_days=None)
    for event in reviews:
        recorded = instant(event["recorded_at"])
        upcoming = event["next_review_at"]
        if upcoming and instant(upcoming) <= recorded:
            error(event, "next_review_at 必须晚于登记")
        if event["status"] == "deferred" and instant(upcoming) <= instant(event["scheduled_at"]):
            error(event, "延期必须晚于原计划")
        if "assessment_id" in event and event["assessment_id"] not in seen:
            error(event, "assessment_id 缺少同节点评估")
        if event["status"] == "completed":
            actual = instant(event["reviewed_at"])
            previous = retention["last_reviewed_at"]
            if actual > recorded or (previous and actual <= instant(previous)):
                error(event, "reviewed_at 晚于登记或未按完成时间追加")
            retention.update(last_reviewed_at=event["reviewed_at"],
                             status=event["retention_status"], interval_days=event["interval_days"])
        elif (event["retention_status"] != retention["status"]
              or event["interval_days"] != retention["interval_days"]):
            error(event, "未完成复习不得改变保持状态或间隔")
        retention.update(latest_review_id=event["id"], next_review_at=upcoming)

    for group, expected in [("mastery", mastery), ("retention", retention)]:
        for field, value in expected.items():
            current = node[group][field]
            if field.endswith("_at") and current and value:
                current, value = instant(current), instant(value)
            if current != value:
                error(node, f"{group}.{field} 与历史不符，应为 {value}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=ROOT)
    problems = validate(parser.parse_args().root)
    for problem in problems:
        print(problem, file=sys.stderr)
    print(f"校验完成，发现 {len(problems)} 个问题")
    sys.exit(int(bool(problems)))
