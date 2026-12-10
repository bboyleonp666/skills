#!/usr/bin/env python3
"""Import pstack's principle-* skills into the playbook plugin.

Re-runnable. It reads and edits every source file before it writes anything. It then rewrites
only the SKILL.md of each principle listed in plugins/playbook/pstack-principles.json, so your own
principles and any other file next to a SKILL.md stay untouched. A pstack principle whose name
matches one of yours is skipped with a warning.

Usage: python3 tools/import_principles.py [path/to/pstack/<version>]
"""
import glob
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(REPO, "plugins", "playbook")
SKILLS = os.path.join(PLUGIN, "skills")
MANIFEST = os.path.join(PLUGIN, "pstack-principles.json")

EDITS = [
    (re.compile(r"^In Claude Code, read \[the Claude Code adapter\].*\n\n", re.M), ""),
    (re.compile(r"For a performance number, run the \[benchmark-checklist\]\(\.\./benchmark-checklist/SKILL\.md\) skill\. "), ""),
    (re.compile(r"\n\nFor TypeScript syntax, see the \*\*typescript-best-practices\*\* skill\.\n"), "\n"),
]


def version_key(path):
    return tuple(int(p) if p.isdigit() else p for p in re.split(r"[.-]", os.path.basename(path.rstrip("/"))))


def newest_pstack():
    found = glob.glob(os.path.expanduser("~/.claude/plugins/cache/*/pstack/*/"))
    if not found:
        sys.exit("pstack not found in the plugin cache; pass its path as the first argument")
    return max(found, key=version_key).rstrip("/")


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else newest_pstack()
    root = os.path.join(src, "skills")
    texts = {}
    for name in sorted(n for n in os.listdir(root) if n.startswith("principle-")):
        with open(os.path.join(root, name, "SKILL.md"), encoding="utf-8") as f:
            text = f.read()
        for pattern, repl in EDITS:
            text = pattern.sub(repl, text)
        texts[name] = text
    if not texts:
        sys.exit(f"no principle-* skills in {root}")
    with open(os.path.join(src, "LICENSE"), encoding="utf-8") as f:
        license_text = f.read()
    with open(os.path.join(src, ".claude-plugin", "plugin.json")) as f:
        version = json.load(f)["version"]

    previous = []
    if os.path.exists(MANIFEST):
        with open(MANIFEST) as f:
            previous = json.load(f)["principles"]

    imported = []
    for name, text in texts.items():
        dst = os.path.join(SKILLS, name)
        if os.path.exists(os.path.join(dst, "SKILL.md")) and name not in previous:
            print(f"skipped {name}: you already have a principle with that name", file=sys.stderr)
            continue
        os.makedirs(dst, exist_ok=True)
        with open(os.path.join(dst, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(text)
        imported.append(name)

    gone = sorted(set(previous) - set(imported))
    for name in gone:
        folder = os.path.join(SKILLS, name)
        if os.path.exists(os.path.join(folder, "SKILL.md")):
            os.remove(os.path.join(folder, "SKILL.md"))
        if os.path.isdir(folder) and not os.listdir(folder):
            os.rmdir(folder)

    os.makedirs(os.path.join(PLUGIN, "licenses"), exist_ok=True)
    with open(os.path.join(PLUGIN, "licenses", "pstack-LICENSE"), "w", encoding="utf-8") as f:
        f.write(license_text)
    with open(MANIFEST, "w") as f:
        json.dump({"source": "pstack", "version": version, "principles": imported}, f, indent=2)
        f.write("\n")
    print(f"imported {len(imported)} principles from pstack {version}" + (f"; removed {gone}" if gone else ""))


if __name__ == "__main__":
    main()
