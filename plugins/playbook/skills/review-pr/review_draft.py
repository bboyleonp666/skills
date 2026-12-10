#!/usr/bin/env python3
"""Check a review draft against its PR diff, lint the comments, and render it.

Usage: review_draft.py <dir>/review-<repo>-<N>.draft.json

Writes review-<repo>-<N>.md and the posting payload review-<repo>-<N>.json
next to the draft, then prints the markdown. Exits 2 when the PR head moved
past the draft's commit_id. Uses `gh`, so GH_TOKEN picks the account.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HUNK = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")
SHA = re.compile(r"^[0-9a-f]{40}$")

MAX_SENTENCES = 3
MAX_WORDS = 80
HEDGE = re.compile(r"\b(consider|might|maybe|perhaps|possibly|probably|i think|it seems|seems to)\b", re.I)
PRAISE = re.compile(r"\b(nice|great|thanks|thank you|lgtm|good (?:job|catch|work)|awesome|love)\b", re.I)
INLINE_LIST = re.compile(r"[^,.;:\n]+, [^,.;:\n]+, (?:and|or) ")
LIST_ROW = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")
INLINE_CODE = re.compile(r"`[^`\n]*`")
SENTENCE_END = re.compile(r"[.!?](?=\s|$)")


def parse_patch(patch):
    """Map each line GitHub can anchor to its hunk index, per side."""
    sides = {"LEFT": {}, "RIGHT": {}}
    hunk, old, new = -1, 0, 0
    for row in patch.splitlines():
        start = HUNK.match(row)
        if start:
            hunk, old, new = hunk + 1, int(start[1]), int(start[2])
        elif hunk < 0 or row.startswith("\\"):
            continue
        elif row.startswith("+"):
            sides["RIGHT"][new] = hunk
            new += 1
        elif row.startswith("-"):
            sides["LEFT"][old] = hunk
            old += 1
        elif row.startswith(" "):
            sides["LEFT"][old] = hunk
            sides["RIGHT"][new] = hunk
            old, new = old + 1, new + 1
    return sides


def anchor_reason(comment, files):
    """Return None when GitHub can anchor the comment inline, else the reason it can't."""
    path = comment.get("path")
    if not path:
        return "it is about the whole PR"
    if path not in files:
        return "the file is not in this PR's diff"
    if files[path] is None:
        return "GitHub shows no diff for this file"
    lines = files[path][comment.get("side", "RIGHT")]
    line = comment["line"]
    if line not in lines:
        return f"line {line} is outside the diff"
    start = comment.get("start_line")
    if start is not None and lines.get(start) != lines[line]:
        return f"lines {start} to {line} are not in one diff hunk"
    return None


def lint(text):
    """Return warnings for text that breaks the writing rules in SKILL.md."""
    warnings = []
    prose, in_fence = [], False
    for row in text.splitlines():
        if row.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence and not LIST_ROW.match(row) and not row.lstrip().startswith(">"):
            prose.append(INLINE_CODE.sub("x", row))
    joined = " ".join(prose)
    sentences = len(SENTENCE_END.findall(joined))
    words = len(text.split())
    if "```" in text:
        warnings.append("has a code block. Describe the behavior instead.")
    if sentences > MAX_SENTENCES:
        warnings.append(f"{sentences} sentences. Keep it to {MAX_SENTENCES}.")
    if words > MAX_WORDS:
        warnings.append(f"{words} words. Keep it under {MAX_WORDS}.")
    if INLINE_LIST.search(joined):
        warnings.append("lists items inside a sentence. Use a bullet list.")
    for name, pattern in (("hedge", HEDGE), ("praise", PRAISE)):
        hits = sorted({m.group(0).lower() for m in pattern.finditer(joined)})
        if hits:
            warnings.append(f"{name}: {', '.join(hits)}.")
    if "—" in text or "–" in text or re.search(r"\s--?\s", joined):
        warnings.append("uses a dash. Use a period or a comma.")
    return warnings


def validate(draft):
    errors = []
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", str(draft.get("repo", ""))):
        errors.append("repo must be owner/name.")
    if not isinstance(draft.get("number"), int):
        errors.append("number must be an integer.")
    if not SHA.match(str(draft.get("commit_id", ""))):
        errors.append("commit_id must be a full 40-character SHA.")
    for i, c in enumerate(draft.get("comments", []), 1):
        where = f"comments[{i}]"
        if not str(c.get("body", "")).strip():
            errors.append(f"{where} has no body.")
        if not c.get("path"):
            continue
        if not isinstance(c.get("line"), int):
            errors.append(f"{where} has a path but no integer line.")
        if c.get("side", "RIGHT") not in ("LEFT", "RIGHT"):
            errors.append(f"{where} side must be LEFT or RIGHT.")
        start = c.get("start_line")
        if start is not None and not (isinstance(start, int) and isinstance(c.get("line"), int) and start < c["line"]):
            errors.append(f"{where} start_line must be an integer below line.")
    return errors


def gh(*args):
    run = subprocess.run(["gh", *args], capture_output=True, text=True)
    if run.returncode:
        sys.exit(f"gh {' '.join(args)} failed:\n{run.stderr.strip()}")
    return json.loads(run.stdout)


def write_atomic(path, text):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def location(c):
    if not c.get("path"):
        return "Whole PR"
    span = f"lines {c['start_line']} to {c['line']}" if c.get("start_line") else f"line {c['line']}"
    old = ", old side" if c.get("side") == "LEFT" else ""
    return f"`{c['path']}` {span}{old}"


def to_inline(c):
    side = c.get("side", "RIGHT")
    out = {"path": c["path"], "line": c["line"], "side": side, "body": c["body"].strip()}
    if c.get("start_line"):
        out.update(start_line=c["start_line"], start_side=side)
    return out


def fenced(text):
    return f"````markdown\n{text.strip()}\n````"


def check_head(pr, commit):
    head = pr["head"]["sha"]
    if head != commit:
        print(f"The PR head moved. The draft is on {commit[:12]} and the PR is on {head[:12]}.", file=sys.stderr)
        print("Re-anchor the comments to the new head and update commit_id.", file=sys.stderr)
        sys.exit(2)


def main(argv):
    if len(argv) != 2 or not argv[1].endswith(".draft.json"):
        sys.exit("usage: review_draft.py <dir>/review-<repo>-<N>.draft.json")
    draft_path = Path(argv[1]).expanduser()
    draft = json.loads(draft_path.read_text(encoding="utf-8"))
    errors = validate(draft)
    if errors:
        sys.exit("Fix the draft:\n" + "\n".join(f"- {e}" for e in errors))

    repo, number, commit = draft["repo"], draft["number"], draft["commit_id"]
    endpoint = f"repos/{repo}/pulls/{number}"
    check_head(gh("api", endpoint), commit)

    pages = gh("api", "--paginate", "--slurp", f"{endpoint}/files?per_page=100")
    pr = gh("api", endpoint)
    check_head(pr, commit)
    files = {f["filename"]: parse_patch(f["patch"]) if f.get("patch") else None for page in pages for f in page}

    inline, general, warnings = [], [], []
    for c in draft.get("comments", []):
        reason = anchor_reason(c, files)
        if reason is None:
            inline.append(c)
            label = f"Inline {len(inline)}"
        else:
            general.append((c, reason))
            label = f"General {len(general)}"
        warnings += [f"{label}: {w}" for w in lint(c["body"])]

    summary_line = draft.get("body", "").strip()
    if "\n" in summary_line:
        warnings.append("Review body: more than one line. Keep it to one.")
    warnings += [f"Review body: {w}" for w in lint(summary_line)]

    blocks = [summary_line] if summary_line else []
    for c, _ in general:
        blocks.append(f"**{location(c)}**\n\n{c['body'].strip()}" if c.get("path") else c["body"].strip())
    body = "\n\n".join(blocks)

    base = draft_path.name[: -len(".draft.json")]
    payload_path = draft_path.with_name(f"{base}.json")
    if inline or body:
        payload = {"commit_id": commit, "event": "COMMENT", "comments": [to_inline(c) for c in inline]}
        if body:
            payload["body"] = body
        write_atomic(payload_path, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
        posting = f"one COMMENT review with {len(inline)} inline and {len(general)} general comments"
    else:
        payload_path.unlink(missing_ok=True)
        posting = "nothing to post"

    state = "merged" if pr.get("merged_at") else pr["state"]
    md = [
        f"# {base}",
        "",
        f"- PR: [{repo}#{number}]({pr['html_url']}) {pr['title']}",
        f"- State: {state}",
        f"- Head: `{commit}`",
        f"- Posting: {posting}",
    ]
    for i, c in enumerate(inline, 1):
        md += ["", f"## Inline {i}. {location(c)}", "", fenced(c["body"])]
    for i, (c, reason) in enumerate(general, 1):
        md += ["", f"## General {i}. {location(c)}", "", f"Inline anchor unavailable because {reason}.", "", fenced(c["body"])]
    if summary_line:
        md += ["", "## Review body", "", fenced(summary_line)]
    sections = (
        ("Dropped, already raised by others", [f"{d['finding']} Raised by {d['raised_by']}. {d.get('url', '')}".rstrip() for d in draft.get("dropped", [])]),
        ("Warnings", warnings),
        ("Notes, not posted", draft.get("notes", [])),
    )
    for title, items in sections:
        if items:
            md += ["", f"## {title}", ""] + [f"- {item}" for item in items]
    text = "\n".join(md) + "\n"
    write_atomic(draft_path.with_name(f"{base}.md"), text)
    print(text)


if __name__ == "__main__":
    main(sys.argv)
