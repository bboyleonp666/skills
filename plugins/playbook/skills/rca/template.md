# RCA page template

This template is distilled from four tracker RCAs Po-Yuan approved in Nov 2026. `local.md` links them,
along with the worked examples the notes below refer to. Re-read one of them when in doubt.

## Section order

| # | Section | When | Purpose |
|---|---|---|---|
| 1 | Header callout | Always | Ticket, finding, updated date, severity, verdict, source |
| 2 | Summary | Always | Quick answers to the questions every reader asks |
| 3 | Claims and verdicts | Ticket bundles several claims | One row per claim with its own verdict |
| 4 | Background | Always | The feature, its terms, the rules it depends on, and the normal flow |
| 5 | What went wrong | Always | The flawed flow, as a flowchart |
| 6 | The real risk | Always | What can be done, by whom, and the impact, as tables |
| 7 | Why it happened | Always | Chronological timeline, then **Root cause.** |
| 8 | Correction to the ticket | Ticket is wrong or out of date | Ticket says vs what we measured |
| 9 | Recommended fix | Always | Status, after-flowchart, options, expected behaviour |
| 10 | For engineers (toggle) | Always | The only place for file, method, commit and line detail |
| 11 | Proof of concept | Always | What it proves, results, run steps, result table, patch |
| 12 | Scope | Adjacent issues exist | Area and which ticket handles it |
| 13 | Open questions | Any open | Question and who answers it |
| 14 | Remaining work | Always | Step, when, state, plus the ticket's acceptance criteria |
| 15 | Related | Always | Ticket, epic, source finding, inventory row, sibling findings |

**Short form.** Use it when most claims are by design and the real defect is small.
Put the summary as bullets inside the header callout, follow it with the claims-and-verdicts table, and
shrink Background, Fix and Remaining work to what the defect needs. The PoC section stays complete.

**Non-security bugs and incidents.** Keep the structure. Reword the security-flavoured rows: "Who could do
it?" becomes "Who is affected?", "What does the attacker get?" becomes "What is the impact?", "Was it ever
abused?" becomes "Did it hit production, and how often?", and "The real risk" becomes "Impact".

## Skeleton (Notion-flavored markdown)

Replace every `<…>`. Delete the bracketed `[when …]` lines and any section marked conditional that doesn't apply.

````
<callout icon="🧾" color="gray_bg">
<b>RCA for <TICKET> (<FINDING-ID>).</b> Edition <N>, last updated <date start="<YYYY-MM-DD>" />. Severity <b><Severity></b>. Verdict <b><verdict></b>. Source finding is <FINDING-ID> in <mention url="<source page url>"><source page title></mention>.
</callout>

## Summary

| Question | Answer |
| --- | --- |
| What is the problem? | <one or two plain sentences, no code> |
| Is it real? | <Yes/No/Partly. How it was proven, e.g. "A proof of concept reproduces it end to end. 3 of 3 attacks succeeded."> |
| Who could do it? | <the precise precondition, e.g. "Any partner holding a valid API token". Say what is still open.> |
| What does the attacker get? | <concrete data and actions> |
| How long was it open? | <since month year, which hosts or brands> |
| Was it ever abused? | <Usually "Unknown." plus where the answer would come from and whether it was checked> |
| Why did it happen? | <the systemic root cause in one or two sentences> |
| What is the recommended fix? | <the rule the fix restores, in plain words> |
| Where is it now? | <e.g. "RCA and proof of concept are done. The fix is not implemented yet. One production data check is needed before release."> |

[when the ticket bundles several claims]
## <FINDING-ID> claims and verdicts

| Threat-model claim | Verdict | Risk |
| --- | --- | --- |
| <claim, one per row> | <By design / **Real** / **Real, latent** / Out of date / Belongs to <ticket>> | <None / Low. reason> |

## Background

<What the service or feature is for, in two or three sentences. Define each domain term in bold on first use: "In this RCA, a <b>client</b> is …".>

<The rules the design depends on, as bullets: "Every record belongs to exactly one tenant." … State the environment fact that makes the rules matter, e.g. "No network rule restricts who can reach the API, so the application itself must enforce tenant isolation.">

<Optional: a flowchart of the normal flow, or a table of the protection layers (Check | What it asks | Applies to | On failure).>

## What went wrong

<Plain description of the flawed behaviour. Call out the non-obvious consequence, e.g. "The write happened before validation, so a request that came back with an error had still changed the record.">

```mermaid
flowchart TD
    A["<actor> sends <request>"] --> B["<what the service does wrong>"]
    B -->|"<condition>"| C["<harmful outcome>"]
```

[optional: runtime checks table: Request | Result]

## The real risk

| What an attacker could do | What they need | Impact | How hard | How we know |
| --- | --- | --- | --- | --- |
| <one action per row> | <precondition> | <concrete effect> | <Easy. One request.> | <Reproduced / Code traced / Inferred> |

<b>What it could not do:</b> <the bounds, so readers don't over-read the risk>.

<Consequences beyond a single record, as bullets, e.g. <b>Compliance.</b> … <b>Detection.</b> … <b>Integrity.</b> …>

[optional: preconditions table: Precondition | Today | Effect on risk]

## Why it happened

| When | What happened |
| --- | --- |
| <Month YYYY> | <event, with its ticket key> |

<b>Root cause.</b> <The systemic reason, why it stayed hidden (usually no test that would catch it), and whether the correct pattern already exists elsewhere in the code.>

[when the ticket is wrong or out of date]
## Correction to the ticket

| <Item> | What the ticket says | What we measured |
| --- | --- | --- |

## Recommended fix

Not implemented yet. <The rule the fix restores, in one or two sentences.>

```mermaid
flowchart TD
    A["<same actor and request>"] --> B["<correct check>"]
    B -->|"<ok>"| C["Normal response"]
    B -->|"<not allowed>"| D["<safe outcome>"]
```

[when there are real options]
| Option | <criterion 1> | <criterion 2> | Recommended |
| --- | --- | --- | --- |

### Expected behaviour after the fix

| <Scenario> | Today | After the fix |
| --- | --- | --- |

<How to tell from outside whether a host is fixed, e.g. "a request for another client's record must return a 404 that matches an unknown id. A 400 doesn't prove the fix.">

<toggle heading="h3">
For engineers: <one-line title>

<Files, classes, methods, commits (with ticket keys), and line-level cause. A table such as Place | Today | Change works well.>
</toggle>

## Proof of concept

<One paragraph: what the PoC runs (real routes, middleware, controllers, DB), exactly what it stubs, and what that does and doesn't prove.>

| <Attack or request> | Result | <Effect> |
| --- | --- | --- |

<Result on the current code, with the date, e.g. "3 of 3 attacks took ownership". The same check becomes the acceptance test for the fix.>

### Run it yourself

Verified on <code><base></code> at <code><short sha></code> on <date start="<YYYY-MM-DD>" />, by applying the patch below to a clean export of that commit and running it.

Before you start, you need:

- <e.g. a local checkout where the specs already run in Docker, with <code><app>/.env</code> and <code><app>/config/credentials/test.key</code> in place>
- Docker running.

Steps, from the repo root:

1. Check out the commit you want to test, for example the latest <code><base></code>.
2. Save the patch below as <code><ticket-lower>-poc.patch</code> in the repo root, then add a newline at its end. Copying from Notion drops the final newline, and without it <code>git apply</code> fails with "corrupt patch".
3. Check that it applies, then apply it.
4. Run it and print the exit code. <It takes about N seconds.>
5. Remove what it added, and check that <code>git status</code> is clean.

```bash
echo >> <ticket-lower>-poc.patch
git apply --check <ticket-lower>-poc.patch && git apply <ticket-lower>-poc.patch
<run command>; echo "exit=$?"
git apply -R <ticket-lower>-poc.patch && rm <ticket-lower>-poc.patch
```

### Reading the result

| Exit code | Last line | Meaning |
| --- | --- | --- |
| 1 | <code>RESULT: VULNERABLE (N/M …)</code> | <b>Reproduced.</b> Expected on <base> today |
| 0 | <code>RESULT: not vulnerable</code> | <b>Fixed.</b> Expected after the fix |
| 3, or no summary line | <setup error text> | The run itself failed and proves nothing. <how to fix the setup> |

<If there is a control line: "Always check the control line first. It must show <expected>.">

Expected output on <code><base></code> today:

```txt
<real output, trimmed to the lines that matter>
```

Expected output after a correct fix. <Say how this was checked, e.g. "by applying a candidate fix to a throwaway copy of the code, not to the repo".>

```txt
<real output>
```

<toggle heading="h4">
PoC patch: <ticket-lower>-poc.patch

```diff
<patch produced by git diff --no-index /dev/null <file>, verbatim>
```
</toggle>

[when adjacent issues exist]
## Scope

| Area | Where it's handled |
| --- | --- |
| <this finding's surface> | This ticket |
| <adjacent problem> | <FINDING-ID>, <TICKET> |

## Open questions

- <Question>. <Who answers it, and whether it changes the verdict or only who can exploit it.>

## Remaining work

| Step | When | State |
| --- | --- | --- |
| <e.g. read-only production count that the fix depends on> | Before release | To do |
| Implement the fix, code review, merge | Before release | Not started |
| <check each production host with test clients> | After release | To do |

<b>Why <the pre-release check> matters.</b> <What breaks if it's skipped, and what to do if it finds something.>

### Acceptance criteria from the ticket

| Criterion | State |
| --- | --- |

## Related

- Ticket: [<TICKET>](<tracker-url>/browse/<TICKET>) · Epic: [<EPIC>](<tracker-url>/browse/<EPIC>)
- Threat model: <mention url="<source page url>"><source page title></mention>, finding <FINDING-ID>.
- Hardening inventory: <mention url="<inventory row url>"><inventory row title></mention>
- <Sibling findings, and how each relates>
````

## Section notes

- **Title and icon.** `<severity icon> <FINDING-ID> <short finding name>`, e.g. "🔴 F-3 Missing tenant
  check on record update". The tracker uses 🔴 for Critical and 🟠 for High. Pick an
  equally obvious colour for lower severities.
- **Summary answers are verdicts, not teasers.** "Unknown" is a valid answer to "Was it ever abused?".
  Add where the answer would come from (request logs, retained for how long?) and whether anyone checked.
- **Background** is where most first drafts fail. Ask: what would an ops lead or compliance officer need
  to know to see why this matters? Give the feature's purpose, its key nouns and its rules. Explain how a
  request normally gets through. If several protection layers exist, a table of checks works well
  (e.g. "Token check / Admin check / Role check").
- **The real risk.** One action per row. Always include "What it could not do", because bounding the risk
  is as useful as stating it. For security findings, add a preconditions table when the barrier to
  attack is the interesting part (e.g. "network access / valid token / the victim's id").
- **Why it happened.** Name the ticket that introduced the problem and paraphrase its intent. If the
  original author confirmed something, paraphrase it without quoting the DM. Explain why it stayed
  hidden, and point to where the correct pattern already exists in the code.
- **404 vs 403** (security findings that hide record existence): recommend 404, and explain that a 403
  tells the attacker the id exists under another owner.
- **Evidence words.** Define them once on the page if you use them in a table: "'Reproduced' means an
  automated test played attacker and victim through the real request pipeline, with only <stub>
  stubbed. 'Code traced' means we followed the route's code end to end but didn't run it."

## Flowcharts (mermaid)

- Notion renders ```` ```mermaid ```` blocks. Keep one business step per node, with no code identifiers.
- Quote every label: `A["Client A sends an update"]`, and edge labels `-->|"Yes"|`. Use `<br/>` for line
  breaks. Unquoted parentheses, quotes or slashes break the render.
- Use **before** ("What went wrong") and **after** ("Recommended fix") charts with the same first node,
  so the reader sees the difference. For a small delta on a shared path, a single chart with
  `classDef removed`/`added` styling works, as in the `write-spec` skill's Option A. Add a one-line italic caption.
- ✅/❌ inside a label is a cheap way to show which record or step is broken (e.g. "Change log: records
  the actor ✅" vs "History timeline: no actor ❌").

## Notion-flavored markdown

- Callout: `<callout icon="🧾" color="gray_bg"> … </callout>`.
- Toggle with a heading: `<toggle heading="h3">` followed by the title on the first line, a blank line,
  then the content, then `</toggle>`. A plain toggle is `<toggle>` with the title on its first line.
- Page link: `<mention url="https://app.notion.com/p/<id>">Title</mention>`. Date: `<date start="2026-11-16" />`.
- Inline code in HTML-ish content: `<code>…</code>`. Bold: `<b>…</b>`.
- Read `notion://docs/notion-flavored-markdown-spec` via `notion-fetch` if anything else is needed.
- Code blocks lose their final newline when copied. That's why every patch step starts with `echo >>`.
