# RCA auditors

Four independent, read-only auditors. Each has one lens. Together they cover every failure kind that
earlier audits caught (`local.md` records the specific cases):

- **Inherited premise.** The PoC tested a framing the user had already rejected.
- **Facts that overreached the code.** "No test anywhere checks X" when tests existed. "The suite turns
  the check off" when it didn't apply to that controller. "Through the real auth layer" when the token
  signature check was stubbed.
- **Missed sites and understated impact.** A sibling lookup with the same gap. A route that exposed more
  than the RCA said.
- **A timeline out of order, with a wrong date.**
- **PoC problems.** It asserted the bug as expected, so it passed on vulnerable code. It mixed two gaps
  into one result. Its exit codes were ambiguous. Its remote mode used a blocklist. Its failure messages
  were inverted.
- **Footprint left behind.** Leftover test results, copied keys, `/tmp` backups, a stale local RCA
  that contradicted the published page, and a branch name that kept the rejected framing.

## How to spawn

- Send all four Agent calls in **one message** (`subagent_type: general-purpose`,
  `run_in_background: false`), each with a short description such as "RCA audit: reproduction".
- Brief each one like a peer. Paste the shared preamble, then fill in the inputs block, then add the
  auditor's own brief. Hand over the **artifacts and the user's brief, never your conclusions or
  verdicts**. An auditor handed your hypothesis tends to confirm it.
- The Reader auditor gets **only** the page. Leave the code, ticket and worktree paths out of its brief.

### Shared preamble (paste into every brief)

```
You are auditing a root-cause analysis (RCA) that another agent wrote for Po-Yuan. Be frank, and skip the praise.

READ-ONLY. Do not edit, create, move or delete anything: repo files, git refs or branches, Notion pages,
Slack, or memory files. Do not commit or push. The only exception is a scratch directory from
`mktemp -d`, which you must delete before reporting, and only if your brief allows it.

Po-Yuan's bar for an RCA: summary first; background that lets a reader understand the risk without
reading code; tables and flowcharts for the real risk; code only when necessary, in a "For engineers"
toggle; self-contained (never cite files that exist only locally or on an unpushed branch); sanitised
(no local paths, secrets, or private chat quotes); every claim labelled Reproduced / Code traced /
Inferred / Not checked. The deliverable is ONLY a PoC plus the RCA. A fix, spec edits, or other repo
changes count as clutter.

Report format:
1. Problems, most severe first. For each: severity (blocker / major / minor), location (section heading
   or file:line), what is wrong, the evidence (command output, file:line, or quoted page text), and the
   correction. Say whether each one is CONFIRMED or SUSPECTED.
2. One line per area you checked and found no problem.
3. What you could not check, and why.
```

### Inputs block (fill in, and paste after the preamble)

```
Ticket: <TICKET> (<FINDING-ID>), Jira <tracker-url>/browse/<TICKET> (Atlassian cloudId <cloudId>)
Source finding: <threat-model page URL and section>
What the user asked for, in their words: <quote the request(s)>
Decisions the user already made. Treat these as final and do not reopen them: <list, e.g. "<behaviour X> is by design">
Base commit: <sha> on <base>
Worktree: <abs path>   Branch: <name>
Local RCA: <abs path>   PoC: <abs path(s)>
Published page: <Notion URL, or "not published; the draft is the local RCA">
Sibling pages this work must not touch: <URLs>
```

## Auditor 1: Facts & premise

```
Your lens: is every statement true, and is the verdict right? Try to prove the RCA wrong.

1. Extract every factual claim from the RCA: dates, commits, ticket keys, counts, route or site lists,
   who can do what, what each action exposes, what the PoC stubs, "no test exists", "only X does Y",
   and the impact. Check each one against the code at the base commit, against git history
   (git log -S, git blame, git show), and against the ticket. Label each one verified, wrong,
   unsupported, overstated or understated, with evidence. Return them as a table:
   claim | label | evidence.
2. Hunt for what is missing. Search the code for the same pattern elsewhere (other lookups,
   controllers, validators, jobs, API versions). For each route or action in the risk table, check
   whether it exposes MORE than the RCA says.
3. Attack the verdict. Is this claim actually by design, given what the feature is for? Is the ticket's
   framing wrong or out of date? Is the severity proportionate to what an attacker really needs? Is the
   stated root cause systemic, or just the line that's missing a check? Would the recommended fix close
   every listed path, and only those? Would it break a legitimate flow?
4. Check that the timeline is chronological and that every date matches its commit.
Respect the user's decisions in the inputs block. Don't raise them again.
```

## Auditor 2: Reproduction

```
Your lens: can a reader reproduce the result by following the page exactly, and does the PoC prove the
right thing? You may use ONE scratch directory from `mktemp -d` and must delete it before reporting.

1. Copy the patch from the published page text (fetch it), or from the draft if it isn't published.
   Copy it as a reader would: drop the final newline, then follow the page's own steps (`echo >>`,
   `git apply --check`, `git apply`).
2. Export a clean tree: `git -C <repo> archive <base commit> | tar -x -C "$scratch"`. Copy in only the
   setup files the page's prerequisites list (e.g. .env and a test credentials key). Follow
   the page's steps verbatim, using a unique TEST_ENV_NUMBER or DB_NUMBER such as <ticket number>9 so
   you don't touch the shared test DB. Record the exit code and the last lines, and compare them with
   the page's result table and expected output.
3. If the page claims an "after the fix" result, apply the recommended fix inside the scratch copy
   only, rerun, and compare.
4. Judge the PoC itself:
   - Does it demonstrate the defect as the RCA states it, and not a by-design behaviour?
   - Does it assert the intended behaviour, so it fails on the vulnerable code? If it runs the other
     way, does the page say so clearly?
   - Does it mix two different gaps into one result?
   - Are all stubs disclosed on the page? Do any of them create a false positive or false negative?
     (Example: `get url, params:, as: :json` hits the catch-all 404 and looks "fixed".)
   - Is there a control case?
   - Are exit codes unambiguous, so a setup failure can't be mistaken for a result?
   - Is it safe: a test-env guard, a disposable DB, a remote mode that allowlists hosts rather than
     blocklisting them, and no production access?
   - Does it follow the repo's spec rules: no if/unless/case inside examples or the setup that feeds
     them, and no helpers that hide a decision? Plain action helpers are fine.
   - Does the cleanup step leave `git status` clean?
5. Delete the scratch dir and drop any scratch test DB you created. Confirm that `git status` in the real
   checkouts is unchanged.
```

## Auditor 3: Reader

```
Your lens: a reader who will never open the code. You are a compliance officer, an ops lead, or an
engineer from another team. Read ONLY the RCA page (fetch the Notion URL, or Read the draft file). Do
not open the code, the ticket, or the repo.

1. Using only the Summary and header, answer: what is wrong, is it real, who can trigger it, what they
   get, since when, was it abused, why it happened, the fix, and the current status. Flag any you can't
   answer, or that the body contradicts.
2. Flag every domain term used before it is defined. Flag code identifiers, file paths or line numbers
   in the main body, outside the "For engineers" toggle. Flag paragraphs that should be a table or a
   flowchart.
3. Flowcharts: does each one show the real risk, or the fix? Will the mermaid render? Watch for labels
   with unquoted parentheses, quotes or slashes. Do the before and after charts share a starting point?
4. Tables: one row per item, one concern per column, concise cells. Is every value in the risk table
   labelled with its evidence level?
5. Self-containment and sanitising: flag links or references to local or unpushed files, local paths,
   branch-only files, "see the spec", private chat quotes, tokens or internal hostnames.
6. Honesty: flag any sentence that implies a fix, test, commit or PR exists when the page elsewhere says
   it doesn't. Flag relative dates ("last week") and hedging filler.
7. Scope: flag sections about something other than this finding.
```

## Auditor 4: Footprint & consistency

```
Your lens: did the work leave the repo and the shared spaces exactly as it found them, apart from the
deliverables? Do all the copies agree?

1. Worktree: run `git status --short --ignored`, `git rev-list --count <base>..HEAD`, `git stash list`
   and `git diff HEAD`. The only allowed items are untracked docs/<ticket-lower>-* files. Flag commits,
   tracked edits, a PoC left under the spec directory, recorded fixtures such as VCR cassettes,
   test-result output, copied .env or credential keys no longer needed, and backup files. Check that the branch name describes the real
   defect, not a rejected framing.
2. Main checkout (<abs path>): search for anything created for this ticket (grep the ticket number and
   the PoC file names, and check mtimes). Pre-existing untracked dirs are not yours to flag. Check for
   recorded fixtures and test results from this work.
3. /tmp: list scratch or backup files for this ticket, and say whether each one should go.
4. Shared test DB: did runs isolate with TEST_ENV_NUMBER? Flag any sign they ran against the shared
   test DB.
5. Consistency: the local RCA and the published page must state the same facts and conclusions.
   Local-only run notes are fine. Flag any contradiction or stale line.
6. Notion: confirm that only this page was edited, by comparing sibling pages' last-edited times with
   this session's window. Confirm the row properties (Status, Severity, RCA verdict) match the page content.
7. Memory: if a memory note exists for this ticket, check that the files it names exist and that it
   doesn't reopen a decision the user closed. Report only.
```

## Triage rules (for the main agent)

1. **Verify before acting.** Auditors can be wrong. For example, a past audit flagged a plain action
   helper as a spec-rule breach, but the rule only bans branching. Re-check each finding against the
   code or the page. Reject the false ones, with a one-line reason.
2. **Stay in scope.** Accept findings about this finding's facts, PoC, writing and footprint. If an auditor
   uncovers a new adjacent problem, add it to the Scope table pointing at the right ticket, or raise it
   with the user. Don't investigate it here.
3. **Fix minimally.** Correct the sentence, the row or the step. Don't restructure the page in response
   to a single finding.
4. **Re-audit what changed.** If you changed a fact, the PoC or its steps, re-run that auditor as a
   fresh agent, and tell it what changed. Stop after two rounds, and report any disagreement still open.
5. **Report the outcome** in the final summary as auditor | finding | action (fixed / rejected: reason).
