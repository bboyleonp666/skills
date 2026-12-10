#!/usr/bin/env python3
"""Check the playbook plugin for broken skill folders and dangling references.

Exits non-zero on any finding. Run after editing a skill.
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(REPO, "plugins", "playbook")
SKILLS = os.path.join(PLUGIN, "skills")

DROPPED = {
    "poteto-help", "automate-me", "blast-radius", "correct", "ketchup-video", "make-bot-ui",
    "recall", "teach", "implement", "to-spec", "to-tickets", "grill-with-docs",
    "domain-modeling", "setup-matt-pocock-skills",
}
LEFTOVER = re.compile(r"(?<![/\w-])(pstack|poteto)(?![\w-])", re.I)


def frontmatter(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    fields = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line and not line.startswith(" "):
                k, v = line.split(":", 1)
                fields[k.strip()] = v.strip()
    return fields


def main():
    findings = []
    present = set(os.listdir(SKILLS)) if os.path.exists(SKILLS) else set()
    for name in sorted(present):
        skill_md = os.path.join(SKILLS, name, "SKILL.md")
        if not os.path.isfile(skill_md):
            findings.append(f"{name}: no SKILL.md")
            continue
        fm = frontmatter(skill_md)
        if fm.get("name") != name:
            findings.append(f"{name}: frontmatter name is {fm.get('name')!r}")
        if not fm.get("description"):
            findings.append(f"{name}: no description")

    principles = sorted(n for n in present if n.startswith("principle-"))
    index = os.path.join(SKILLS, "principles", "SKILL.md")
    if principles and not os.path.isfile(index):
        findings.append("principles/SKILL.md: missing, but principle-* skills exist")
    elif principles:
        with open(index, encoding="utf-8") as f:
            text = re.sub(r"<!--.*?-->", "", f.read(), flags=re.S)
        listed = set(re.findall(r"^- \[[^\]]+\]\(\.\./(principle-[a-z0-9-]+)/SKILL\.md\)", text, re.M))
        for name in principles:
            if name not in listed:
                findings.append(f"principles/SKILL.md: does not list {name}")

    for root, dirs, files in os.walk(PLUGIN):
        dirs[:] = [d for d in dirs if d not in {"node_modules", "licenses"}]
        for fname in files:
            if not fname.endswith(".md") or fname == "NOTICE.md":
                continue
            path = os.path.join(root, fname)
            rel = os.path.relpath(path, PLUGIN)
            with open(path, encoding="utf-8") as f:
                text = f.read()
            for m in re.finditer(r"(?:skills/|\.\./)([a-z0-9-]+)/SKILL\.md", text):
                if m.group(1) not in present:
                    findings.append(f"{rel}: points at missing skill {m.group(1)}")
            for name in DROPPED:
                n = re.escape(name)
                if re.search(r"(?<![\w-])/%s(?![\w-])|\*\*%s\*\*|\bthe `?%s`? skill" % (n, n, n), text):
                    findings.append(f"{rel}: mentions dropped skill {name}")
            for m in LEFTOVER.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                findings.append(f"{rel}:{line}: leftover name {m.group(0)!r}")

    for line in findings:
        print(line)
    print(f"{len(present)} skills, {len(findings)} findings")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
