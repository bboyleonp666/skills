---
name: principle-work-to-the-agreed-endpoint
description: "Apply when you decide whether to stop, report, or keep going. Find the endpoint the user set, such as a plan, a local draft, a commit, or a PR. Carry the work all the way to it, and do not go past it."
disable-model-invocation: true
---

# Work to the Agreed Endpoint

Every request sets an endpoint, even when it does not name one. Stopping early and going past the endpoint are the same failure.

- Find the endpoint before you start. "Plan" or "tell me what's missing" ends at a written answer. "Plan it, then build it" goes past the plan without stopping. "Draft it" or "don't post before I say so" ends at a local draft that you show. "Let me try it locally" ends at a running local build with nothing committed. "Fix it" or "build it" ends at a commit on the task's branch, after the affected tests pass locally.
- Push and open a PR only when the request or the project's usual workflow asks for one.
- Before the endpoint, keep going. A progress update, a failed check that you can fix, and a small leftover are not reasons to stop. [Never Block on the Human](../principle-never-block-on-the-human/SKILL.md) covers the reversible choices on the way.
- At the endpoint, stop and show the result in the chat, not only in a file. Name the exact action that waits for the user's go-ahead.
- A limit that the user states, such as "don't commit yet" or "keep this local", overrides Never Block on the Human and every other default, even for reversible work. Each post, push, merge, or deploy beyond the endpoint needs a new go-ahead.
- When two endpoints fit the request and the later one is hard to undo, stop at the earlier one.
