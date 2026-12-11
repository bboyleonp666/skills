#!/usr/bin/env python3
"""Import the kept pstack skills into the legacy archive, renamed to playbook's names.

Re-runnable: it deletes only the folders it imported last time (listed in
IMPORT_MANIFEST) and copies them again. Skills that did not come from pstack are
never touched. The principles live in the active plugin. Script code under
skills/open/scripts is copied verbatim.

Usage: python3 legacy/tools/import_pstack.py [path/to/pstack/<version>]
"""
import glob
import json
import os
import re
import shutil
import sys

ARCHIVE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMPORT_MANIFEST = os.path.join(ARCHIVE, "pstack-import.json")

USED = [
    "tdd", "unslop", "technical-writing", "interrogate", "how", "no-comments",
    "architect", "bro", "arena", "figure-it-out", "setup-pstack",
    "show-me-your-work", "why", "in-your-own-words", "sharpen", "swarm",
]
# Companion skills kept for later review.
REQUIRED_BY_WORKFLOW = [
    "ketchup", "reflect", "statechart",
    "create-verification-skill", "maintain-verification-skill",
    "create-formal-verification-skill", "maintain-formal-verification-skill",
]
DIR_RENAMES = {"poteto-mode": "open", "setup-pstack": "setup-playbook"}
AGENT_RENAMES = {"poteto-agent.md": "playbook-agent.md", "comment-sicko.md": "comment-sicko.md"}

TEXT_RULES = [
    (r"poteto's agent style", "playbook's agent style"),
    (r"Use for poteto, ", "Use for "),
    (r"setup-pstack", "setup-playbook"),
    (r"pstack-models", "playbook-models"),
    (r"poteto-agent", "playbook-agent"),
    (r"(?<![\w.-])/poteto-mode(?![\w-])", "/playbook:open"),
    (r"poteto-mode(?!-tools)", "open"),
    (r"Poteto mode", "Playbook mode"),
    (r"\bPoteto\b", "Playbook"),
    (r"/pstack:", "/playbook:"),
    (r"(?<![/\w-])pstack(?![\w-])", "playbook"),
    (r"its inline Principles index", "the principles index it links to"),
]
SKIP_PARTS = {"node_modules", ".in_use"}
PRINCIPLES_SECTION = (
    "## Principles\n\n"
    "Read the [playbook principles index]"
    "(../../../plugins/playbook/skills/principles/SKILL.md). "
    "When a workflow names a principle, read the skill linked from that index.\n\n"
    "The plugin also holds the [benchmark checklist]"
    "(../../../plugins/playbook/skills/benchmark-checklist/SKILL.md) and "
    "[TypeScript best practices]"
    "(../../../plugins/playbook/skills/typescript-best-practices/SKILL.md).\n\n"
)


def newest_pstack():
    found = sorted(glob.glob(os.path.expanduser("~/.claude/plugins/cache/cursor-plugins/pstack/*/")))
    if not found:
        sys.exit("pstack not found in the plugin cache; pass its path as the first argument")
    return found[-1].rstrip("/")


def rename_text(text):
    for pattern, repl in TEXT_RULES:
        text = re.sub(pattern, repl, text)
    return text


def copy_tree(src, dst):
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP_PARTS]
        rel = os.path.relpath(root, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for name in files:
            if name.endswith("-install-key"):
                continue
            s, d = os.path.join(root, name), os.path.join(dst, rel, name)
            if name.endswith(".md"):
                with open(s, encoding="utf-8") as f:
                    body = rename_text(f.read())
                if os.path.relpath(d, ARCHIVE) == "skills/open/SKILL.md":
                    body = re.sub(r"^## Principles\n.*?(?=^## |\Z)", PRINCIPLES_SECTION, body, flags=re.M | re.S)
                with open(d, "w", encoding="utf-8") as f:
                    f.write(body)
            else:
                shutil.copy2(s, d)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else newest_pstack()
    names = sorted(os.listdir(os.path.join(src, "skills")))
    keep = ["poteto-mode"] + USED + REQUIRED_BY_WORKFLOW
    missing = [k for k in keep if k not in names]
    if missing:
        sys.exit(f"missing in {src}: {missing}")

    if os.path.exists(IMPORT_MANIFEST):
        with open(IMPORT_MANIFEST) as f:
            for rel in json.load(f)["paths"]:
                path = os.path.join(ARCHIVE, rel)
                if os.path.isdir(path):
                    shutil.rmtree(path)
                elif os.path.exists(path):
                    os.remove(path)

    written = []
    for name in keep:
        rel = os.path.join("skills", DIR_RENAMES.get(name, name))
        copy_tree(os.path.join(src, "skills", name), os.path.join(ARCHIVE, rel))
        written.append(rel)
    for old, new in AGENT_RENAMES.items():
        rel = os.path.join("agents", new)
        os.makedirs(os.path.join(ARCHIVE, "agents"), exist_ok=True)
        with open(os.path.join(src, "agents", old), encoding="utf-8") as f:
            body = f.read()
        with open(os.path.join(ARCHIVE, rel), "w", encoding="utf-8") as f:
            f.write(rename_text(body))
        written.append(rel)
    rel = os.path.join("docs", "harness", "claude-code.md")
    os.makedirs(os.path.dirname(os.path.join(ARCHIVE, rel)), exist_ok=True)
    with open(os.path.join(src, rel), encoding="utf-8") as f:
        body = f.read()
    with open(os.path.join(ARCHIVE, rel), "w", encoding="utf-8") as f:
        f.write(rename_text(body))
    written.append(rel)
    rel = os.path.join("licenses", "pstack-LICENSE")
    os.makedirs(os.path.join(ARCHIVE, "licenses"), exist_ok=True)
    shutil.copy2(os.path.join(src, "LICENSE"), os.path.join(ARCHIVE, rel))
    written.append(rel)

    with open(os.path.join(src, ".claude-plugin", "plugin.json")) as f:
        version = json.load(f)["version"]
    with open(IMPORT_MANIFEST, "w") as f:
        json.dump({"source": "pstack", "version": version, "paths": written}, f, indent=2)
        f.write("\n")
    print(f"imported {len(keep)} skills, {len(AGENT_RENAMES)} agents from pstack {version}")


if __name__ == "__main__":
    main()
