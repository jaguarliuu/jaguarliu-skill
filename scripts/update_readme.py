"""Refresh the catalog in README.md. Run with Python 3.9+ and PyYAML, or uv run.
Only the section between catalog markers is generated. Use --check to verify it.
"""
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml>=6,<7"]
# ///
import argparse
from collections import defaultdict
from typing import NamedTuple
from pathlib import Path
import re
import sys
from urllib.parse import quote

import yaml

ROOT = Path(__file__).resolve().parents[1]
REPO = "jaguarliuu/jaguarliu-skill"
START, END = "<!-- catalog:start -->", "<!-- catalog:end -->"


class Skill(NamedTuple):
    name: str
    title: str
    intro: str
    category: str
    version: str
    extra: dict


def label(text):
    # Keep display names on one line, including names containing a table separator.
    return " ".join(str(text).split()).replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;")


def load_yaml(path):
    if not path.is_file():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def read_skill(path, overrides):
    front = re.match(r"\A---\n(.*?)\n---(?:\n|$)", path.read_text(encoding="utf-8-sig"), re.S)
    if not front:
        raise ValueError(f"Missing frontmatter in {path}")
    data = yaml.safe_load(front[1])
    name = data["name"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or name != path.parent.name:
        raise ValueError(f"Invalid or mismatched skill name in {path}")
    meta = data.get("metadata") or {}
    if str(meta.get("internal", "")).lower() in ("true", "1"):
        return None
    description = data["description"].strip()
    if not description:
        raise ValueError(f"Empty description in {path}")
    ui = load_yaml(path.parent / "agents/openai.yaml").get("interface") or {}
    extra = overrides.pop(name, {})
    title = ui.get("display_name") or name
    intro = extra.get("intro") or ui.get("short_description") or description
    category = extra.get("category") or meta.get("category") or "其他"
    version = str(meta.get("version", "")).removeprefix("v")
    return Skill(name, label(title), intro, label(category), version, extra)


def render_skill(skill, show_index):
    name, title, intro, category, version, extra = skill
    base = Path("skills") / name
    links = {"技能说明": "SKILL.md"}
    if (ROOT / base / "README.md").is_file():
        links = {"使用指南": "README.md", **links}
    links.update(extra.get("links", {}))
    for link in links.values():
        dest = (ROOT / base / link).resolve()
        if not dest.is_relative_to((ROOT / base).resolve()) or not dest.is_file():
            raise ValueError(f"Invalid link in {name}: {link}")

    cmd = f"skills add {REPO} --skill {name}"
    heading = f"### [{title}]({base.as_posix()}/)　`{category}`"
    if version:
        heading += f" `v{version}`"
    resources = [f"[{label(text)}]({base.as_posix()}/{quote(link)})" for text, link in links.items()]
    if show_index:
        resources.append("[返回目录](#技能目录)")
    parts = [
        f'<a name="skill-{name}"></a>', heading, intro, "　·　".join(resources),
        f"```bash\nnpx {cmd}\n```",
        "<details>\n<summary>一键安装到 Codex 或 Claude Code</summary>",
        "以下命令跳过安装确认，只安装到当前项目。请先阅读技能说明。",
    ]
    for agent, flag in (("Codex", "codex"), ("Claude Code", "claude-code")):
        parts.extend([f"**{agent}**", f"```bash\nnpx -y {cmd} -a {flag} -y\n```"])
    parts.append("</details>")
    if extra.get("example"):
        parts.append("> **试一试**　" + extra["example"])
    return "\n\n".join(parts)


def catalog():
    overrides = load_yaml(ROOT / "docs/catalog.yml")
    groups = defaultdict(list)
    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        entry = read_skill(path, overrides)
        if entry:
            groups[entry.category].append(entry)
    if overrides:
        raise ValueError(f"Unknown or hidden skills in catalog.yml: {sorted(overrides)}")
    if not groups:
        raise ValueError("No public skills found")
    index, cards = [], []
    show_index = sum(map(len, groups.values())) > 1
    for category, entries in sorted(groups.items()):
        targets = " · ".join(f"[{item.title}](#skill-{item.name})" for item in entries)
        index.append(f"| {category} | {targets} |")
        cards.extend(render_skill(entry, show_index) for entry in entries)
    sections = []
    if show_index:
        sections.append("\n".join(["| 分类 | 快速跳转 |", "| --- | --- |", *index]))
    sections.extend(cards)
    return "\n\n".join(sections)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = ROOT / "README.md"
    old = path.read_text(encoding="utf-8")
    if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
        sys.exit("Missing, duplicated or reversed catalog markers")
    updated = old.split(START)[0] + START + "\n\n" + catalog() + "\n\n" + END + old.split(END)[1]
    if updated != old:
        if args.check:
            sys.exit("README catalog is out of date. Run scripts/update_readme.py")
        path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
