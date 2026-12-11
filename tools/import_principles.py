#!/usr/bin/env python3
"""Import pstack's principle-* skills into the playbook plugin.

Reads all upstream files before writing. Copies the principles and their supporting files
byte for byte. The manifest records the upstream version and the files this importer owns.
A pstack principle whose name matches one of yours is skipped with a warning.

Usage: python3 tools/import_principles.py [path/to/pstack/<version>]
"""
import glob
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PLUGIN = REPO / "plugins/playbook"
SKILLS = PLUGIN / "skills"
MANIFEST = PLUGIN / "pstack-principles.json"

SUPPORTING_FILES = (
    "docs/harness/claude-code.md",
    "skills/benchmark-checklist/SKILL.md",
    "skills/typescript-best-practices/SKILL.md",
    "skills/typescript-best-practices/references/patterns.md",
)


def version_key(path):
    return tuple(int(p) if p.isdigit() else p for p in re.split(r"[.-]", os.path.basename(path.rstrip("/"))))


def newest_pstack():
    found = glob.glob(os.path.expanduser("~/.claude/plugins/cache/*/pstack/*/"))
    if not found:
        sys.exit("pstack not found in the plugin cache; pass its path as the first argument")
    return max(found, key=version_key).rstrip("/")


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else newest_pstack())
    root = src / "skills"
    principles = {
        folder.name: (folder / "SKILL.md").read_bytes()
        for folder in sorted(root.glob("principle-*"))
    }
    if not principles:
        sys.exit(f"no principle-* skills in {root}")
    support = {path: (src / path).read_bytes() for path in SUPPORTING_FILES}
    support["licenses/pstack-LICENSE"] = (src / "LICENSE").read_bytes()
    with (src / ".claude-plugin/plugin.json").open() as f:
        version = json.load(f)["version"]

    previous = json.loads(MANIFEST.read_text()) if MANIFEST.is_file() else {}
    previous_principles = set(previous.get("principles", []))
    previous_support = set(previous.get("supporting_files", []))
    for path in SUPPORTING_FILES:
        dst = PLUGIN / path
        if path not in previous_support and dst.exists() and dst.read_bytes() != support[path]:
            sys.exit(f"cannot import {path}: a local file already exists")

    imported = []
    for name, contents in principles.items():
        dst = SKILLS / name / "SKILL.md"
        if dst.exists() and name not in previous_principles:
            print(f"skipped {name}: you already have a principle with that name", file=sys.stderr)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(contents)
        imported.append(name)

    gone = sorted(previous_principles - set(imported))
    for name in gone:
        folder = SKILLS / name
        (folder / "SKILL.md").unlink(missing_ok=True)
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()

    for path, contents in support.items():
        dst = PLUGIN / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(contents)

    with MANIFEST.open("w") as f:
        json.dump({
            "source": "pstack",
            "version": version,
            "principles": imported,
            "supporting_files": list(SUPPORTING_FILES),
        }, f, indent=2)
        f.write("\n")
    print(f"imported {len(imported)} principles from pstack {version}" + (f"; removed {gone}" if gone else ""))


if __name__ == "__main__":
    main()
