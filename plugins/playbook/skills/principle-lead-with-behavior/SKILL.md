---
name: principle-lead-with-behavior
description: "Apply when you write for a reader or reviewer: a PR description, a review comment or reply, a change summary, or a decision brief. Lead with the behavior they can observe, not with the code."
disable-model-invocation: true
---

# Lead With Behavior

- Open with what changes for the person who uses the product or the code, and under which condition. Leave out what the diff already shows.
- Write each finding as the input or state, the wrong result, and the expected result.
- Assume that the reviewer has the context. For a small fix, write "Fixed in `<sha>`". For a decision, write the decision and one or two sentences of reasoning.
- When a change reshapes a flow between steps or actors, draw the flow. Mark each path as added, removed, or unchanged, and show the diagram where the user reads.
- In a PR, leave out what CI already reports, such as passing tests. Keep only the evidence that the reader cannot get anywhere else.
- After you push more commits, reread the PR description and correct each line that the new commits made false.
