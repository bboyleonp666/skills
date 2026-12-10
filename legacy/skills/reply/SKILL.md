---
name: reply
description: Draft inline GitHub PR review replies in a soft, colleague-to-colleague tone. Ask for the author's view when it's a judgment call, and state the change directly only when it is certainly better. Each reply is one or two plain sentences, with a one-click suggestion block when the fix fits the commented lines. Show every draft in the terminal sorted by severity, and post them as inline comments in one review via `gh` only after the user confirms. Use when the user wants to reply to a PR review thread, leave inline comments on a PR, or turn review findings into PR comments, e.g. "reply to this comment", "draft replies for PR X", "post the findings inline", "/reply".
---

Turn review points into inline PR comments, written the way a colleague asks a colleague. The default is a question that invites the author's view. The author is competent, may know context you don't, and needs no tour of their own code.

**Draft only. Never post before the user confirms.** Showing a draft is not permission to post.

## Reply shape

Every comment has up to three parts, in this order:

1. **Opening sentence.** Choose one of two modes.
   - **Ask (the default).** Use this whenever the better option is a judgment call, depends on context the author may have, or rests on a trigger you haven't confirmed. Ask the question and offer your idea:
     - "Is there any reason we use A over B? B would also cover <case>."
     - "Why are we using X here? Y might be a better choice IMO."
   - **Direct.** Use this only when the change is 100% certainly better, with no trade-off for the author to weigh. Examples are a clearer name, an extraction for readability, or a bug you reproduced with a concrete input. State it plainly and briefly:
     - "Rename `yyy` to `zzz` to better represent what it holds."
     - "Extract this section as `build_fields` for readability."
   - If you're unsure which mode applies, ask.
2. **Example (optional).** One short sentence with the concrete input and result, only if it makes the point land faster: "`RAJ S/O KUMAR` vs `RAJ KUMAR` scores 67 and auto-rejects."
3. **Suggestion block (when it fits).** Add one in either mode, but only when the fix replaces the exact lines the comment is anchored on. In ask mode it shows the idea being proposed. Otherwise the opening sentence carries the idea in words, with no code.

   ````
   ```suggestion
   <the exact replacement lines for the commented range>
   ```
   ````

Never write:
- A flat description of the bug with no question or ask ("`S/O` and `D/O` never get stripped here.").
- An order on a judgment call ("Check only the translated fields here."). Ask instead.
- An explanation of what the code does, a walkthrough of the code path, or step-by-step flows.
- Scripts, reproduction output, or manual `diff` blocks.
- Openers or filler: "Confirmed", "Nice", "Just a thought", praise, or hedging paragraphs. A short "IMO" inside an ask is fine.

Before and after:

- Wrong (description, no ask): "`S/O` and `D/O` never get stripped here. The punctuation gsub turns them into `so` / `do` before the stop tokens are removed, so..."
- Wrong (order on a judgment call): "Check only the translated address fields here, unless ops-flows never sends `translation_source_language` for English docs."
- Right (ask): "Is there any reason `translation_source_language` counts as a translated value here? Checking only the translated address fields might be safer IMO, in case ops-flows fills in the language for English docs."
- Right (direct, reproduced bug): "Strip `S/O` and `D/O` before the punctuation gsub. `RAJ S/O KUMAR` vs `RAJ KUMAR` scores 67 and auto-rejects."

## Coverage and order

- Draft a comment for **every** finding you're given, nits included. Don't drop any unless the user says so.
- Sort the drafts by severity, most severe first: wrong behaviour or data, then spec gaps, then misleading docs or rollout notes, then tests and standards, then style. Keep that order in the posted review.
- Every point goes inline when a diff line owns it. Only points with no code line, such as the PR description, rollout notes, or a sign-off request, go in the review body, written in the same tone.

## Process

### 1. Resolve the target

Get these before drafting. Ask only for what you cannot derive.

- **Repo**: `gh repo view --json nameWithOwner --jq .nameWithOwner`, or the `owner/repo` from a pasted PR URL. If a `gh` call fails with "Could not resolve to a Repository" or a 404, the active account can't see the repo. List the logged-in accounts with `gh auth status`, retry with `GH_TOKEN=$(gh auth token --user <account>)` for one that can, and keep that prefix on every later `gh` call in this run.
- **PR number**: from the user, a pasted URL, or `gh pr view --json number --jq .number` for the current branch.
- **Head commit**: `gh pr view <pr> --repo <owner>/<repo> --json headRefOid --jq .headRefOid`.
- **What you're replying to**, one of:
  - **New inline comments** (the usual case after a review). For each point you need `path`, the line or line range, and the side (`RIGHT` for added or context lines, `LEFT` for deleted).
  - **An existing review thread.** Fetch the inline comments and capture the `id`, `path` and `line` of the one you're answering:
    `gh api repos/<owner>/<repo>/pulls/<pr>/comments --paginate --jq '.[] | {id, path, line, user: .user.login, body: .body[0:200]}'`

### 2. Read the code and check the anchor

- Read the file at the PR head around each target line, with `git show <headRefOid>:<path>` or a checked-out worktree. A suggestion block replaces the exact commented range, so it must be the full, correctly indented lines. A partial line or a wrong indent breaks the one-click commit.
- Check that every anchor line is inside the PR diff, either a changed line or one of the 3 context lines around a hunk. GitHub rejects a comment on any other line. Read the hunk ranges with `git diff -U3 <base>...<head> -- <path>` and match the `+start,count` headers.
- If the code at fault sits outside the diff, anchor on the nearest diff line that triggers it, and name the real spot in the action sentence.

### 3. Show the drafts and wait

Print the drafts as a numbered list in severity order. Each entry is a location line (`path` plus `L<n>` or `L<start> to <end>`) followed by the quoted comment. Put the review-body text last. Then say where it will land (repo, PR number, head commit) and stop. Ask for one confirmation covering the whole set. If the user asks for edits, revise and show the set again. A confirmation never covers anything the user hasn't seen.

### 4. Post (only after confirmation)

1. Check the head commit again. If it moved since drafting, re-check the anchors before posting.
2. Build the payload with a small script that writes JSON to a temp file, so markdown, backticks and quotes reach GitHub exactly as drafted. Never paste comment text straight into a shell command.
3. **New inline comments** go out as one review, so the author gets one notification and the post is all or nothing:
   ```
   gh api --method POST repos/<owner>/<repo>/pulls/<pr>/reviews --input <payload.json>
   ```
   The payload has `commit_id`, `"event": "COMMENT"`, an optional `body` for the review-body points, and `comments`, an array in severity order. Each item has `path`, `line` and `side`. A range also has `start_line` and `start_side`.
4. **A reply to an existing thread** goes to the replies endpoint:
   ```
   gh api --method POST repos/<owner>/<repo>/pulls/<pr>/comments/<comment-id>/replies -F body=@<tmpfile>
   ```
5. Read the posted comments back and check that each landed on its intended line:
   ```
   gh api repos/<owner>/<repo>/pulls/<pr>/comments --paginate --jq '.[] | select(.pull_request_review_id == <review-id>) | "\(.path):\(.start_line // "")-\(.line)"'
   ```
   Print the review's `html_url`. If the post fails (stale `commit_id`, a line outside the diff, a resolved thread), report the error and its likely cause. Don't retry blind.
