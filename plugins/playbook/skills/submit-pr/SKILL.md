---
name: submit-pr
description: Draft a behavior-focused PR description from the current branch's changes, show it in the terminal for review, and open the PR with gh once confirmed. Use when the user wants to open/submit a pull request.
---

Open a pull request for the current branch. Draft the description from context, show it for review,
and only submit via `gh` after the user confirms.

Describe **behavior change**, not mechanics: say what the system now does differently — never a
file-by-file list, line counts, or "N files changed".

Discover the workplace conventions instead of assuming them: the base branch from the repo, the ticket
key from the branch, the template from the repo's variants, and the issue-link format from your own
recent PRs. If `local.md` sits next to this file, its values win.

If a `gh` call fails with "Could not resolve to a Repository" or a 404, the active account can't see the repo. List the logged-in accounts with `gh auth status`, retry with `GH_TOKEN=$(gh auth token --user <account>)` for one that can, and keep that prefix on every later `gh` call in this run.

## Process

### 1. Determine branch, base, and commits

- Current branch: `git rev-parse --abbrev-ref HEAD`.
- Is it pushed? `git rev-parse --abbrev-ref @{u} 2>/dev/null`. If no upstream, you'll push with `-u`
  at submit time (step 5) — note it, don't push yet.
- Base branch: the repo default (`gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`),
  unless `local.md` names another. Auto-detect stacking: if
  `HEAD`'s nearest ancestor is another unmerged feature branch (e.g. `git log --oneline <base>..HEAD`
  shows commits authored by another ticket, or the branch was created off another feature branch), the
  branch is **stacked** — ask the user whether to target that feature branch (stacked PR, so the diff
  shows only this branch's own changes) or `<base>`. Otherwise use `<base>` without asking.
- Gather the evidence you'll describe from: `git log <base>..HEAD --oneline` and
  `git diff <base>...HEAD` (three-dot — compares against the merge-base).

### 2. Identify the Jira ticket + PR template

- Ticket key: the first `[A-Z][A-Z0-9]+-[0-9]+` match in the branch name (case-insensitive, so
  `fix/proj-1234-desc` gives `PROJ-1234`) or the commit messages. If none is found, ask the user for it.
- Read the repo PR template — the default `.github/PULL_REQUEST_TEMPLATE.md` and any variants in
  `.github/PULL_REQUEST_TEMPLATE/`. Pick the variant matching the ticket or area: compare the ticket's
  project prefix and the paths the diff touches with each variant's file name and opening lines (a
  team-named variant for that team's tickets, a frontend variant for frontend paths). When unsure, use
  the default and tell the user which template you chose.
- Fill the `### Issue` section (do not omit it). Copy the exact issue-line format from your own recent
  PRs in this repo (`gh pr list --author @me --state merged --limit 5 --json body`), e.g.
  `Jira ticket: [PROJ-1234](https://<site>.atlassian.net/browse/PROJ-1234)`. If none of them has one,
  take the site URL from the Atlassian MCP's `getAccessibleAtlassianResources`.

### 3. Draft the description — behavior, not diffstat

- The **PR Description** section states what the system now does differently: new or changed behavior,
  who/what it affects, what is now validated / gated / screened / skipped. Derive it from the diff,
  the commits, and the ticket/spec context in the conversation. Do **not** enumerate files or counts.
- Fill every section the chosen template has, honestly:
  - **Test Plan** — check the box that matches what was actually done (automated specs, manual, etc.)
    and summarise the real evidence; call out known-unrelated/pre-existing failures.
  - **Rollback Plan**, **Feature Gate / Flipper**, **Deployment Readiness**, **Breaking Changes** —
    answer truthfully for this change.
  - **Additional Notes** — base branch, stacking, merge order relative to dependent PRs, and any known
    conflicts a reviewer should know.
- Make intentional non-goals explicit ("X deferred to a follow-up") so reviewers aren't surprised.

### 4. Show the draft in the terminal for review

- Print the full proposed **title** and **body** as ordinary terminal text (not only to a file) so the
  user can read it inline.
- Ask the user to confirm, and whether to open as a **Draft** or **ready-for-review** PR. Do NOT
  submit until the user confirms.

### 5. Submit with `gh`

- Push the branch if it has no upstream: `git push -u origin <branch>`.
- Write the confirmed body to a temp file (preserves markdown), then:
  ```
  gh pr create --repo <owner/repo> --base <base> --head <branch> \
    --title "<title>" --body-file <tmpfile> [--draft]
  ```
  (`--draft` only if the user chose Draft.)
- Print the returned PR URL, and verify:
  `gh pr view <number> --repo <owner/repo> --json number,state,isDraft,baseRefName,headRefName`.
- Confirm the base and draft/ready state match what the user asked for.
