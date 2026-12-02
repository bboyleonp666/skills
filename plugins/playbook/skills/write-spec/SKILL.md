---
name: write-spec
description: Write a high-level technical specification (design doc / RFC) for a change — background, existing vs expected flow (flowcharts), key design with tradeoffs, DB schema + sample data, new-API contracts, exhaustive positive/negative expected behaviors, and open questions. No code. Use when the user wants to spec out a feature or change before building it.
---

Produce a **high-level** specification for a change. Synthesize what you already know from the
conversation and the codebase — only ask the user when a decision genuinely blocks the spec and you
cannot resolve it from the request, the code, or a sensible default.

Hard rules:
- **No code.** No snippets, no file paths, no function/class names as the subject of a section.
  Describe behavior and data in prose and tables, and flow in flowcharts. Naming a specific endpoint,
  table, column, or module is fine when it's a fact the reader needs — a wall of code is not. Data
  shapes and request/response contracts (sample rows, API examples) are allowed where the template
  calls for them: they are contracts, not implementation.
- **High level, but complete.** Every piece of information a reader needs to understand *why* and
  *what* must be present; implementation mechanics (how, in code) must not.
- Use the project's domain vocabulary (see the user's memory and glossary). Convert relative dates to
  absolute.

## Process

1. **Gather context first.** Read the relevant code and any linked ticket/Slack/Notion so the spec
   reflects the real current flow, not an assumption. If a Jira ticket key is in play, read it. Delegate
   broad codebase exploration to a sub-agent; do directed lookups yourself.

2. **Draft the spec using the template below.** Fill every section honestly; if a section does not apply
   (e.g. no DB change), keep the heading and write "None." rather than deleting it.

3. **Show the draft in the terminal for review.** Do not publish anywhere until the user confirms. When
   the user confirms publishing, specs go to the user's Notion documentation DB (see memory
   "Spec destination") unless they say otherwise — confirm destination before writing out.

## Tables

These are guidelines, not a format. Choose the columns that fit each table's purpose.

- **Facts, not prose.** If a cell needs a sentence, the table is answering more than one question.
  Split it.
- **One row per item.** Never merge several items into one row, even when their values repeat.
- **One concern per column.** Split columns rather than combine them. Keep what changed apart from why
  it changed. If a value is binary or from a fixed set, give it its own column instead of writing it
  into text.
- **Concise values.** Keep cells to a few words. Use a consistent marker (e.g. `—`) for no value or
  no change.
- **Footnotes for nuance.** If a caveat applies to only a few rows, mark those cells with a
  superscript and explain it once below the table. Don't widen the cell.
- **Verify every cell.** Back each value with evidence (code, a contract doc, a recorded decision)
  before publishing. Visibly mark any value that is not verified yet. Never present it as fact.
- **Evidence stays out of the published spec.** Show the evidence to the user in the terminal during
  review, but keep it off the published page.
- **Layout review first.** For a large or restructured table, show the proposed layout in the terminal
  and let the user adjust it before writing the full table.

<spec-template>

# <Title> — Technical Spec

## Background

Why this change is needed, from the problem's perspective — what's broken, missing, or being requested,
and the business/user context. Enough that a reader with no prior exposure understands the motivation.
Link the ticket. State the goal in one line and list explicit non-goals.

## Existing Flow vs Expected Flow

Represent both flows as **flowcharts** (Mermaid `flowchart`), not prose steps. Pick the representation
by how much the flows diverge:

**Option A — one combined chart (a few steps added/removed/rerouted).** Keep a **single shared path**
and overlay only the *delta* on it — do NOT fork the chart into two parallel lanes (one existing, one
expected) running top-to-bottom side by side; that sprawls and defeats the comparison. Instead:

- Draw the steps the two flows share once, as the backbone.
- Mark a step that only exists today with the `removed` style, and a step the change introduces with the
  `added` style. Reroute an edge by drawing the old edge `removed` and the new edge `added` between the
  same surrounding nodes, so the reader sees the swap in place.
- Style with `classDef` (shape/colour) and `linkStyle` (dashed vs solid) rather than a floating legend
  box. State the legend as a one-line **italic caption directly beneath the chart**, not as a dangling
  node inside the diagram.

```mermaid
flowchart TD
    A[Ops needs a new RFI reason] --> B[Ops opens the reason picker]
    B --> C[Ops files an engineering ticket]:::removed
    B --> D[Ops adds the reason inline]:::added
    C --> E[Reason becomes selectable]
    D --> E

    classDef removed stroke:#c0392b,stroke-dasharray:4 3,color:#c0392b;
    classDef added stroke:#27ae60,stroke-width:2px,color:#27ae60;
```
*Dashed red = removed (existing-only); solid green = added (expected). Unstyled nodes are unchanged.*

**Option B — two separate charts (flows differ substantially).** When the steps no longer correspond
and a single backbone would carry more delta-styling than shared nodes, draw two charts under
**Existing flow** and **Expected flow** subheadings so each reads cleanly on its own.

**Existing flow**
```mermaid
flowchart TD
    A[...] --> B[...]
```

**Expected flow**
```mermaid
flowchart TD
    A[...] --> B[...]
```

Default to Option A for a focused change (a few steps changing on a shared path); reach for Option B
only when most of the flow is rewritten. Briefly note which option you chose and why. Keep nodes
high-level (one business step per node) — do not encode code or internal function calls.

## Key Design

The design decisions that shape the solution. For each significant decision, state: the decision, the
alternatives considered, the tradeoffs, and *why* this option was chosen. A table or a decision-per-
subsection both work.

- **Decision:** ...
  - **Alternatives:** ...
  - **Tradeoffs:** ...
  - **Chosen because:** ...

Call out anything that affects other teams, services, or contracts (API shape, headers, events).

## Database Schema Change

Describe new/changed tables, columns, indexes, enums, and constraints in a **field table** (name, type,
nullability, default, meaning). Include migration/backfill considerations and whether the change is
backward compatible.

Then, directly below the description, give **one concrete example** of the data so a reader can picture
the real shape — a sample row (or a small before/after pair for a changed table). This example is a
data shape, not implementation code, so it is allowed under the no-code rule; keep it to the columns
that matter.

| Column | Type | Null | Default | Meaning |
|--------|------|------|---------|---------|
| id | bigint | no | auto | PK |
| ... | ... | ... | ... | ... |

Example row:

```
id    | rfi_category | status  | created_at
----- | ------------ | ------- | -------------------
1001  | cards_poa    | pending | 2026-10-14T09:00:00Z
```

If there is no schema change, write "None."

## New API

Document the contract **only for brand-new endpoints** this change introduces — a REST endpoint that
does not exist today. Do **not** spec out endpoints that merely change behaviour or gain a field; cover
those under Key Design and Expected Behaviors instead. If this change adds no new endpoint, write "None."

For each new endpoint:

- **Endpoint** — method + path, and one line on what it does (e.g. `POST /merchants/{id}/rfi-reasons`).
- **Request parameters** — a table of *all* accepted params: name, in (path/query/body), type, required,
  and meaning/constraints.
- **Responses** — every status code the endpoint can return, each with when it occurs, plus a concrete
  response body example. Cover success and the error/validation cases.

**`POST /merchants/{id}/rfi-reasons`** — create a merchant RFI reason.

| Param | In | Type | Required | Meaning |
|-------|------|------|----------|---------|
| id | path | string | yes | Merchant ID |
| label | body | string | yes | Display label |
| category | body | enum | yes | One of the allowed RFI categories |

| Status | When | Response example |
|--------|------|------------------|
| 201 Created | Reason created | `{ "id": "1001", "label": "...", "category": "cards_poa" }` |
| 422 Unprocessable | Validation failed | `{ "error": "category is not a valid RFI category" }` |
| 403 Forbidden | Caller lacks the role | `{ "error": "not authorized" }` |

These request/response examples are contracts, not implementation code, so they are allowed under the
no-code rule — keep them to the shape, not a working handler.

## Expected Behaviors

An **exhaustive** list, split into positive and negative cases, each phrased as a testable assertion
(Given / When / Then). These become the test matrix, so cover edge cases, permissions, and error paths.

### Positive
1. Given ..., when ..., then ...

### Negative
1. Given ..., when ..., then ... (rejected / error / no-op)

## Open Questions

Unresolved decisions, assumptions needing confirmation, and dependencies on other work. Flag who needs
to answer each. If none, write "None."

</spec-template>
