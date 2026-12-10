---
name: summarize
description: Summarize any content into a concise structured table followed by detail bullets. Auto-detects PR comments (2-stage verify-then-reindex), specs (key-point extraction), or generic content. Use when the user asks to summarize a PR review, a spec/PRD, a doc, or pasted text.
---

Summarize content into a **concise structured table first, then details below the table**.
This output contract holds for every type: the table carries the most concise information
possible (short columns, no full sentences in cells), and each detail section expands one
table row. Reply in the user's language.

## 1. Resolve input & type

**Input** — accept any of: pasted text, a file path, or a PR/spec reference (URL or number).
For a PR reference with no pasted body, fetch the comments:

- GitHub: `gh pr view <ref> --comments`
- GitLab: `glab mr view <ref> --comments`

If neither a reference resolves nor text is pasted, ask the user for the content.

**Type precedence** — an explicit hint in the invocation args (`/summarize spec`,
`/summarize pr`, `/summarize generic`) always wins; otherwise auto-detect from content shape:

- **PR comment** — review-comment blocks, reviewer handles, `path:line` references,
  "suggestion" blocks, or a PR/MR URL/number.
- **Spec** — PRD/spec headings (Problem Statement, Solution, User Stories, Acceptance
  Criteria), a Confluence/Notion/Jira doc, or requirement language.
- **Generic** — anything else.

## 2. Branch: PR comment (2 stages)

### Stage 1 — Verify
Spawn sub-agent(s) (`Explore`, or `general-purpose` when edits/commands are needed) to check
each comment against the actual codebase: is the claim true? does the cited code, line, or
behavior match? Use **one** agent for a handful of comments; fan out (up to 3) when there are
many or they touch separate areas. Keep this exploration in sub-agents so the main context
stays clean.

Each agent returns, per comment: a **verdict** (`correct` / `incorrect` / `unverifiable`),
a one-line reason, and the `file:line` evidence it checked.

### Stage 2 — Drop & re-index
Discard `incorrect` comments. Keep `correct` and `unverifiable` ones. Re-number the
survivors from 1.

### Final result
Table first:

| # | Comment (concise) | File:Line | Verdict | Action |
|---|---|---|---|---|
| 1 | … | path:line | correct | … |

Below the table, one section per surviving comment: the reviewer's point (verbatim intent),
what the sub-agent verified, and the suggested action. End with a one-line note of how many
comments were dropped and why.

## 3. Branch: Spec

Read the spec — fetch it if it's a URL/Notion/Confluence/Jira reference, otherwise read the
file or pasted text. Extract the key points into a table:

| Area | Key Point |
|---|---|
| Problem | … |
| Solution | … |
| Scope | … |
| Out of scope | … |
| Open questions | … |

Add or drop rows to fit the spec. Below the table, expand each key point with its supporting
detail from the spec.

## 4. Branch: Generic

Table of the main topics/claims:

| Topic | Takeaway |
|---|---|
| … | … |

Below the table, a detail bullet per row.

## Rules

- Table stays terse — no full sentences in cells; push nuance into the details.
- Never fabricate a verdict for a PR comment a sub-agent couldn't verify — mark it
  `unverifiable` and keep it.
- Preserve reviewer intent verbatim in the details; only the table is compressed.
