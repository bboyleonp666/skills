---
name: vet-findings
description: Vet PR review findings before they reach the author. Keep only findings proven with hard evidence at the PR head and caused by the PR, and drop any finding someone already raised on the PR. Use after /code-review (or any list of review findings) and before /summarize or /reply, e.g. "vet these findings", "re-evaluate the findings with solid backups", "drop what others already found", "/vet-findings <PR>".
---

Two gates, in this order. A finding reaches the author only if it passes both. When in doubt, drop it: a missed point costs less than a wrong comment.

This skill never posts anything. It hands a clean list to `/summarize` or `/reply`.

## Input

- **Findings**: from the conversation (usually `/code-review` output), a pasted list, or a file. Split compound findings into one claim each before vetting.
- **PR**: number or URL from the args or the conversation. Resolve it once:
  `gh pr view <pr> --repo <owner>/<repo> --json number,url,headRefOid,baseRefName,author`
  If a `gh` call fails with "Could not resolve to a Repository" or a 404, the active account can't see the repo. List the logged-in accounts with `gh auth status`, retry with `GH_TOKEN=$(gh auth token --user <account>)` for one that can, and keep that prefix on every later `gh` call in this run.
- **Code**: read it at the head SHA, either `git fetch origin pull/<n>/head` then `git show <sha>:<path>`, or the PR's review worktree if one exists. Never switch branches, reset or stash in the main checkout.

## Gate 1: prove it

Re-derive every finding from the code at the head SHA. Read the code yourself; don't reuse the reviewer's reasoning.

Keep a finding only when all four hold:

1. **Location.** The exact `path:line` at the head SHA, and the code there does what the finding says.
2. **Trigger.** A concrete input or state and the wrong result it produces. For a spec gap, the quoted requirement (Jira AC, PRD or spec line) and the behaviour that misses it. For a standards point, the quoted documented rule (file and rule) and the line that breaks it.
3. **Proof.** One of:
   - a test or script you ran, with the output lines that show the wrong result;
   - a full trace from the entry point to the wrong result, every hop cited as `path:line`, with no step that rests on "probably" or "usually";
   - for spec and standards points, the quoted source text next to the code.
4. **Caused by this PR.** The diff introduces the problem or makes it worse. Check the base with `git show origin/<base>:<path>`. A problem that sits unchanged on the base is out of scope.

Drop a finding when any of these is true:

- Any part of it rests on a guess: "might", "could", "likely", or "if X happens" without showing that X happens.
- The trigger needs a caller, config value or data shape you couldn't find. Search the repo for it before dropping.
- Running it disproves it, or the code already handles it somewhere up the stack (a guard, validation, rescue, DB constraint).
- It is pre-existing and the PR doesn't touch or worsen it.
- It is taste with no fact under it. A judgement call (naming, readability, a code smell) survives only when the fact beneath it is proven, e.g. `user_ids` really holds emails at L42. Label it a judgement call so `/reply` asks instead of telling.

If only part of a finding is proven, narrow it to that part and drop the rest.

With more than about five findings, verify them in parallel sub-agents, one area each. Give each sub-agent the claim, the code locations and this gate, not your verdict. Each returns KEPT or DROPPED, the evidence, and a one-line reason.

Leave nothing behind: delete scratch scripts, and any VCR cassettes, fixtures or logs your test runs created.

## Gate 2: drop what's already raised

Collect everything already said on the PR, by anyone: people, bots, and the user's own earlier reviews. Include resolved and outdated threads.

```
gh api repos/<owner>/<repo>/pulls/<n>/comments --paginate   # inline threads
gh api repos/<owner>/<repo>/pulls/<n>/reviews --paginate    # review bodies
gh api repos/<owner>/<repo>/issues/<n>/comments --paginate  # conversation tab
```

Outdated inline comments have `line: null`; match them on `path`, `original_line` and the body.

Compare by substance, not wording: the same root cause, at the same place or through the same mechanism. For each finding that passed Gate 1:

- **Fully covered** by an existing comment: drop it, noting who raised it and the link.
- **Partly covered**: keep only the part nobody raised.
- **Raised, and the author pushed back with a reason your Gate 1 evidence disproves**: keep it as a reply to that thread, with the comment id, so `/reply` answers there instead of opening a duplicate.

## Output

Kept findings first:

| # | Finding | path:line | Kind | Proof |
|---|---|---|---|---|
| 1 | short claim | `app/x.rb:42` | bug | ran spec / trace / quoted AC |

Kind is one of: bug, spec gap, docs, test, standards, judgement call. Add "reply to #<comment-id>" in the Proof cell for findings that answer an existing thread.

Below the table, one short section per kept finding: the claim in one sentence, the trigger, and the proof (command plus the key output lines, or the cited trace).

Then **Dropped (N)**, one line each: the finding, then the reason: `unproven: <what was missing>`, `disproved: <evidence>`, `pre-existing on <base>`, `judgement with no fact`, or `already raised by @<login> <link>`.
