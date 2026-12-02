---
name: rca
description: Write a root-cause analysis (RCA) for a bug, incident, or security / threat-model finding the way Po-Yuan wants it. Summary and verdict first, plain background a non-engineer can follow, risk tables, before/after flowcharts, a timeline with the systemic root cause, a recommended fix, and a PoC embedded as a git-applyable patch with run steps. Before publishing, spawn independent auditors for facts, reproduction, readability and repo footprint. Use for /rca, "write the RCA", "refine/consolidate the RCA", or any root-cause write-up bound for Notion.
---

# RCA

What a proper RCA is, in Po-Yuan's words (lightly edited):

> A proper RCA illustrates the background to help others understand without checking the code. We only
> talk about the code when necessary. We use tables and flowcharts to demonstrate the real risk. We put
> the summary at the beginning so others get a quick sense.

> If you have any PoC scripts, attach them as plaintext/diff on the page with correct steps to apply.
> Readers need a validation method to confirm the reproduction.

> You should be just writing the PoC and providing the RCA. The rest is redundant and only makes a mess of the repo.

The deliverable is **two things: a PoC that proves the claim, and an RCA that explains it.** Anything else
is out of scope unless the user asks for it in this request.

Companion files. Read each one at the step that names it:
- `local.md`, if it exists: read it first. It holds the pointers that can't be discovered (the
  threat-model page, the remediation tracker, the approved reference RCAs) and overrides anything here.
  Without it, discover the rest as each step says, and ask the user for those pointers when needed.
- `template.md`: page skeleton, section-by-section guidance, and mermaid/table conventions.
- `auditors.md`: the four auditor briefs and the triage rules.

## Inputs

- `/rca PROJ-1234`: a new RCA for a ticket.
- `/rca <Notion RCA page URL>`, or "refine/consolidate the RCA": **refine mode**. A page already exists.
  Fix its facts and structure. Do not re-investigate from scratch.
- `/rca` with a pasted bug or incident description: ask for the ticket key if there is one.

## Hard rules

1. **Scope is PoC + RCA.** Do not implement the fix, edit existing code or specs, commit, push, or open
   a PR. Recommend the fix and stop. Implementing it is a separate request.
2. **The repo stays identical to its base commit.** The only footprint allowed is untracked files under
   `docs/` in the ticket worktree. Leave nothing else, not even git-ignored output. That rules out VCR
   cassettes, test-result output, copied secrets after use, and backups in the repo.
3. **The page is self-contained.** Never link or cite files that exist only locally, on an unpushed
   branch, or in a PR that may change. "Even if we pushed them to remote, it might disappear." Embed
   what readers need on the page, including the PoC patch, and describe how a result was verified in prose.
4. **The page is sanitised.** No local paths (`/Users/...`), real tokens, env values or internal hostnames
   beyond placeholders. No quotes from private Slack/DMs: paraphrase them ("the original author
   confirmed it was a temporary workaround"). No personal names unless the reader needs them.
5. **Every claim carries its evidence level**, stated on the page: *Reproduced* (ran it), *Code traced*
   (followed the code end to end, didn't run it), *Inferred, not measured*, or *Not checked yet*. Say
   exactly what a PoC stubs. Never write "through the real auth layer" if any part of it was stubbed.
6. **Don't inherit the ticket's framing.** Judge each claim against what the feature is *for*. If the user
   rules something by design or out of scope, that decision is final. Don't reopen it, hedge it ("pending
   compliance review"), or build a PoC around it.
7. **Touch only your own page.** In a shared tracker, sibling rows belong to other sessions.
8. **Publish only when asked.** Writing to Notion is outward-facing. Do it when this request says to
   (for example "update the Notion RCA", or naming the tracker row). Otherwise finish locally, show the
   summary, and offer to publish. Never commit or push the PoC or the RCA.

## Process

### 1. Gather

- Check memory (`MEMORY.md`) for a note on this ticket: prior decisions, worktree, status. Verify that
  any file or flag it names still exists before relying on it.
- Read the ticket with the Atlassian MCP `getJiraIssue`. Get the cloudId once from
  `getAccessibleAtlassianResources` unless `local.md` gives it. Read the source finding too: for
  threat-model tickets, the matching section of the threat model (`local.md` links it, otherwise ask).
  Read any Slack thread the user links.
- Worktree: `.claude/worktrees/<ticket-lower>` off `<base>`. Check `git rev-list --count <base>..HEAD`
  is 0 so it isn't forked from another feature branch. Name the branch `fix/<ticket-lower>-<kebab-desc>`,
  where the description names the **real** defect. Rename the branch if the verdict changes the framing.
- **Refine mode:** fetch the existing page and the local `docs/<ticket-lower>-rca.md`. List their
  conclusions before you change anything. Re-check facts you doubt. Keep conclusions unless new evidence
  overturns them.

### 2. Understand the feature before judging the claim

- Write down, for yourself, what the feature is for, who uses it, and which rules the system depends on to keep it safe
  (e.g. "every record belongs to exactly one tenant"). A finding is a bug only if it breaks the
  feature's purpose or one of those rules.
- Split the ticket into its individual claims. Give each its own verdict: **Real**, **Real, latent**,
  **By design**, **Out of date** (fixed since the scan; give the date and ticket), or **Belongs to
  <other ticket>**.
- If a verdict depends on product intent or ops process ("is this by design?"), ask the user targeted
  questions with the code evidence attached (AskUserQuestion). Don't guess. Keep asking until the context
  is enough to decide.
- Define the defect precisely, including what is *not* a defect. Example: "blank actor on new
  human-approved rows. Legacy rows are blank for backward compatibility, and automation writes `system`;
  both are expected."

### 3. Reproduce: build the PoC

Follow **PoC rules** below. Prove the claim through the real code path on the current base commit.

### 4. Trace the root cause

- Find when and why it happened: `git log -S`, `git blame`, and `git show` on the commits, plus the
  originating ticket. If intent is unclear, ask the user to check with the author.
- Build a **chronological** timeline: when the protection existed, when it was lost, when workarounds and
  tools landed, and when it was flagged. Check every date against the commit, and keep rows in order.
- State the **systemic** root cause, not "line N lacks a check". Examples: "ownership was never a shared
  rule, so each route chose its own lookup", "a one-off migration was solved inside the public request
  path and never reverted". Also say **why it stayed hidden**, usually that no test would catch it.
- Sweep for siblings: the same pattern elsewhere in the code. Either cover them, or list them in the
  page's Scope table under the ticket that owns them.

### 5. Draft

Read `template.md`. Write the draft to `docs/<ticket-lower>-rca.md` in the worktree. That file is the
user's local reference. Keep it a mirror of the page: same sections and facts, in plain markdown (callout
as a blockquote, toggles as `<details>`). Open it with "Local reference, not for posting. Published
version: <url>. Updated <date>." Put local-only notes, such as worktree paths and local run commands, at
the end.

### 6. Audit: spawn the auditors

Read `auditors.md`. Spawn the four auditors **in one message** (Agent tool, `general-purpose`,
`run_in_background: false`) so they run in parallel: **Facts & premise**, **Reproduction**, **Reader**,
and **Footprint & consistency**. Give each one the artifacts and the user's brief, not your conclusions.

Triage what they return using the rules in `auditors.md`. Verify each finding before acting on it,
because auditors can be wrong too. Fix the confirmed ones. If a fix changed a fact, the PoC or its
steps, re-run that auditor as a fresh agent. Stop after two rounds and report any disagreement still open.

### 7. Publish and sync (only when asked; see hard rule 8)

- Load Notion tools via ToolSearch: `notion-fetch`, `notion-update-page`, `notion-create-pages`,
  `notion-query-data-sources`.
- Destination:
  - **Threat-model findings:** the finding's row page in the remediation tracker (`local.md` links the
    tracker, otherwise ask). The row's page body *is* the RCA. Keep the table simple: set only
    `Finding`, `Ticket`, `Severity`, `Status` (e.g. `RCA done`), and `RCA verdict` (`Confirmed`,
    `Confirmed – scope corrected`, `Partly confirmed`, or `Not a bug`). Add no columns. `Severity` keeps
    the threat model's rating. State any different residual risk on the page.
  - **Anything else:** ask where it goes. Suggest the user's documentation database if `local.md` or
    memory names one.
- Convert the draft to Notion-flavored markdown (see `template.md`) and write it.
- **Round-trip check.** Fetch the page back. Confirm every mermaid block, toggle and table survived. Then
  copy the patch out of the *fetched* text, drop its final newline as a Notion copy does, follow the
  page's steps (`echo >>`, `git apply --check`) against a clean `git archive` export, and confirm it applies.
- Re-sync `docs/<ticket-lower>-rca.md` from the final page so the two never disagree.

### 8. Clean up and report

- Clean up: discard recorded fixtures (e.g. VCR cassettes, with
  `git clean -fd -- <app>/spec/fixtures/vcr_cassettes`) in every checkout that ran specs, remove
  test-result output this work created (e.g. `<app>/tmp/test-results`), delete copied `.env` and credential keys from the worktree once runs are done, and drop
  scratch exports. `git status --short --ignored` in the worktree
  should list only `docs/<ticket-lower>-*`.
- Report to the user in the terminal:
  - Links: the page and the local files.
  - One line: verdict · severity (and residual risk if different) · status.
  - Audit table: auditor | finding | action (fixed, or rejected with the reason).
  - **Refine mode:** what changed and why, and call out any conclusion that changed. The user should never
    have to ask "why are there so many changes?"
  - Anything not verified, open questions, and leftovers outside the repo (e.g. `/tmp` backups), each
    with a recommendation.

## Writing rules

- **Summary first.** In under a minute a reader knows: what is wrong, whether it's real, who can trigger
  it, what they get, since when, whether it was abused, why it happened, the fix, and current status.
- **Write for someone who won't open the code:** ops, compliance, a PM, or an engineer from another team.
  Define every domain term in **bold** on first use ("a **client** is one partner integration").
- **Code only when necessary.** File paths, class and method names, commits and line numbers go in the
  "For engineers" toggle. The main body may name an endpoint, a ticket key or a status value when the
  reader needs it.
- **Tables and flowcharts carry the risk**, not paragraphs. Draw a flowchart of the flawed flow, and an
  "after the fix" flowchart when the fix changes the flow.
- **Short declarative sentences.** One idea per sentence. Bold the verdict words. No hedging filler.
- **Absolute dates** ("16 Nov 2026"), and timelines in chronological order.
- **Honest status.** Write "Not implemented yet" for an unbuilt fix. Never imply that a fix, test, commit
  or PR exists when it doesn't.
- **One finding per page.** Adjacent problems go in a Scope table that points at their own tickets. No
  side investigations the user didn't ask for.
- **Correct the ticket openly.** If the ticket is wrong or out of date, add a "Correction to the ticket"
  table: ticket says | what we measured.
- **Tables** follow the `write-spec` rules: facts not prose, one row per item, one concern per column,
  concise cells, footnotes for nuance, and every cell verified. The Summary Q&A table is the one place
  where full-sentence answers are fine.

## PoC rules

- **Prove the claim, not a by-design behaviour.** Run the real routes, auth middleware, controllers and DB.
  Stub only what you must (token signature verification, external vendors) and name every
  stub on the page.
- **Assert the intended behaviour.** The PoC should fail on the vulnerable code and pass after the fix, so
  it can become the regression test. A script ends with a `RESULT:` line and exit codes **1 = vulnerable,
  0 = not vulnerable, 3 = the run itself failed** (setup, wrong env). A spec fails with a message that says
  what was reproduced. If a PoC must run the other way, say so explicitly in the result table.
- **One gap per assertion.** Don't fold a second, different gap into the same PoC result.
- **Include a control.** For example, show the same token is refused where the check does exist, so a
  "went through" can't be a test artefact.
- **Safe by construction.** It refuses to run outside `RAILS_ENV=test`, uses a disposable DB (unique
  `TEST_ENV_NUMBER` / `DB_NUMBER`), and never touches production. Any remote mode uses an **allowlist**
  (`localhost`, `*staging*`), not a blocklist, and is read-only unless the page warns otherwise.
- **Repo spec rules.** No `if`/`unless`/`case` inside examples or in the setup that feeds them, and no
  helpers that hide a decision. Plain action helpers are fine. Watch the `get url, params:, as: :json`
  trap: it falls through to the catch-all 404 and gives a false "fixed".
- **Packaging.** Write the PoC files, then make a patch that adds them and remove the originals:
  `git diff --no-index /dev/null <file> >> docs/<ticket-lower>-poc.patch`, once per file. Exit code 1 is
  normal here. A spec PoC must not stay under the app's spec directory. A script PoC can live in `docs/` as
  `<ticket-lower>-repro.sh` / `.rb`, but still goes on the page as a patch.
- **Verify like a reader.** Export a clean tree with `git archive <base> | tar -x -C "$(mktemp -d)"` and copy in the
  setup files the specs need but git doesn't track (e.g. `<app>/.env` and
  `<app>/config/credentials/test.key`). Apply the patch as the page instructs, run
  the page's exact steps, and record the exit code and the last lines. To confirm the "after the fix"
  row, apply the candidate fix **in that throwaway export only**, never in the worktree. Note the base
  commit and the date. They go on the page as "Verified on".
- **Running specs (Rails in Docker):** `cd <app> && docker compose run --rm --no-deps -e TEST_ENV_NUMBER=<n> -e RAILS_ENV=test web bash -c "bundle exec rails db:create db:schema:load && bundle exec rspec <spec>"`.
  Always pass `-e RAILS_ENV=test`, and a unique `TEST_ENV_NUMBER` so the run gets its own DB instead of
  the shared test DB. If gems are missing because the image is older than the checkout, prepend
  `bundle install --quiet` in the throwaway container, or rebuild the image.
