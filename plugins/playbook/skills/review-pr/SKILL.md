---
name: review-pr
description: Review one GitHub pull request in a single pass, skip findings already raised, and show concise behavior-focused inline drafts for approval. Use when asked to review a PR, including /review-pr or a Codex skill mention.
---

# Review PR

Review the PR yourself in one pass. Show every draft in chat and wait for the user's explicit go-ahead before submitting any GitHub comment, review, or approval. Read `local.md` beside this file if it exists.

## Review

1. Resolve the PR from the URL or from its number in the current repository. Record the base and head SHAs and read the description. Rename the session `review-<repo>-<number>` using the lowercase repository name without its owner. In T3 Code, use `t3_thread_update` with `action: rename`. Skip renaming if the host has no rename tool. Read the linked issue or ticket when available.
2. Read the complete PR conversation. Include every page of inline comments, review bodies, and conversation comments, including resolved and outdated threads, bot findings, and the user's earlier reviews. With `gh`, paginate `repos/<owner>/<repo>/pulls/<number>/comments`, `repos/<owner>/<repo>/pulls/<number>/reviews`, and `repos/<owner>/<repo>/issues/<number>/comments` using `gh api --paginate`. For outdated comments, use the path, original line, and text. If any source is incomplete, resolve access or report the gap.
3. Read the whole diff and the relevant surrounding code at the recorded head. Compare against the recorded base to confirm that the PR introduced or worsened each issue. Use `git show <sha>:<path>` or the GitHub contents API with `ref=<sha>` for context. Keep the current checkout intact. A detached worktree is useful if you need to run a check.
4. Keep findings with a concrete trigger, a wrong outcome, and evidence from the code, a focused check, or a missed requirement. Merge findings about the same behavior. Drop anything the conversation already covers, even when the wording or anchor differs. Keep just the uncovered part of a partially covered finding. Record duplicate drops with the reviewer and link.

Look for missed requirements, unhandled inputs or states, missing checks at trust boundaries, retries that repeat side effects, concurrent writes that conflict, and tests that would pass if the promised behavior broke. Follow the behavior to its cause so the finding lands where the author can fix it.

## Draft

- Anchor each finding on the changed line responsible for the behavior. Use a general comment when no diff line can carry it. The rendered draft labels each general comment and explains the missing anchor.
- Say what triggers the problem, what happens and who sees it, and what should happen instead. Use one to three short sentences. Include a code name or snippet only when the author needs it to locate or understand the issue.
- Use bullets for parallel items and numbers for steps. Skip praise, recaps, hedges, and code blocks. Keep the review body to one line or leave it empty. Use the prefix `Nit:` for a minor point and `Post-merge:` for a merged-PR follow-up.

> When a refund is retried, the customer gets a second receipt. Send the receipt once per refund.

Save the draft to `~/.agents/reviews/<owner>/review-<repo>-<number>.draft.json`. Reuse an existing draft for the same PR when revising and note the change. Use this format.

```json
{
  "repo": "example-org/storefront",
  "number": 42,
  "commit_id": "<full head SHA>",
  "body": "",
  "comments": [
    {"path": "src/refunds.py", "line": 27, "body": "When a refund is retried, the customer gets a second receipt. Send the receipt once per refund."},
    {"path": null, "body": "Include a way for support to identify affected orders during rollout."}
  ],
  "dropped": [],
  "notes": []
}
```

Use head line numbers by default. Set `side` to `LEFT` with a base-side line number for deletions. For a range, add `start_line` on the same side and in the same hunk. A `dropped` entry has `finding`, `raised_by`, and `url`. The `notes` and `dropped` sections are for the user.

Run `python3 <skill-folder>/review_draft.py <draft-path>` using the GitHub CLI account that can read the PR. If `gh` lacks access and another account is already configured, set `GH_TOKEN="$(gh auth token --user <account>)"` for the API calls and renderer. The script checks the head and anchors, lints the text, and writes a Markdown preview and a JSON posting payload beside the draft. Fix the warnings or explain a deliberate exception in `notes`, then render again. Print the full Markdown preview in chat and wait. If no finding survives, say so. An approval requires its own explicit go-ahead.

## After the user gives the go-ahead

1. If the posting account already submitted this review, return its link. Check new conversation comments for duplicates and render again. If the head moved, verify each finding and its anchor at the new head. Any change to the head or approved payload requires showing the revised preview and getting approval again.
2. Submit the approved comments as one `COMMENT` review at the approved head. Use the host's PR review tool when it can preserve the payload. With `gh`, run `gh api --method POST repos/<owner>/<repo>/pulls/<number>/reviews --input <payload-path>`. The renderer writes a payload only when it has comments or a body to post.
3. Confirm what landed and return the review link. If submission is uncertain, read the PR before retrying. Clean up any detached review worktree you created.
