---
name: principle-isolate-each-task
description: "Apply when you start or continue a change in a repository. Give each task its own worktree and branch, keep independent PRs independent, and clean up after the merge."
disable-model-invocation: true
---

# Isolate Each Task

A task is one feature, fix, or update, not one edit. Isolated tasks run in parallel and merge in any order.

- Before the first edit, create one worktree and one branch for the task. Name both after the task, with a type prefix such as `feat/` or `fix/`. Use the project's worktree location when it has one.
- Make follow-ups and review fixes for the task in the same worktree. Leave the main checkout free for other work.
- Base each branch on the latest default branch, unless the task names another base. Rebase onto that base again before you open the PR, and open the PR against it. Stack PRs only when the user asks for a stack.
- When a task spans independent layers, split it into PRs that touch no common files, so that each PR can merge alone.
- When the user says that a PR merged, confirm that the change is on the default branch. Then remove the worktree and the branch, and update the main checkout.
