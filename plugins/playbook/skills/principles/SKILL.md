---
name: principles
description: "Index of the principle-* policies and when each applies. Use before you plan, design, debug, refactor, test, measure, delegate, or review non-trivial work, and when the user names a principle."
---

# Principles

Each entry links a principle and says when it applies. Pick every principle whose trigger matches the work, and read its SKILL.md in full before you apply it. In your reply, name each principle that changed a decision and the choice it changed.

**Core**

- [Laziness Protocol](../principle-laziness-protocol/SKILL.md). Refactoring, sizing a diff, or tempted to add abstractions, layers, or signal threading. Bias to deletion and the smallest change that solves the problem.
- [Foundational Thinking](../principle-foundational-thinking/SKILL.md). Before writing logic: core types and data structures, scaffold-vs-feature sequencing, what concurrent actors share.
- [Redesign from First Principles](../principle-redesign-from-first-principles/SKILL.md). Integrating a new requirement into an existing design. Redesign as if it had been foundational from day one.
- [Attack the Premise](../principle-attack-the-premise/SKILL.md). Two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it.
- [Subtract Before You Add](../principle-subtract-before-you-add/SKILL.md). Sequencing an addition, refactor, or rewrite. Remove dead weight first, then build on the simpler base.
- [Minimize Reader Load](../principle-minimize-reader-load/SKILL.md). Reviewing or shaping code that's hard to trace. Count layers and hidden state, collapse one-caller wrappers, shrink mutable scope.
- [Outcome-Oriented Execution](../principle-outcome-oriented-execution/SKILL.md). Planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture, don't preserve throwaway compatibility states.
- [Experience First](../principle-experience-first/SKILL.md). Product, UX, or feature-scope tradeoffs. Choose user delight over implementation convenience.
- [Exhaust the Design Space](../principle-exhaust-the-design-space/SKILL.md). A novel interaction or architectural decision with no precedent. Build 2-3 competing prototypes and compare before committing.
- [Build the Lever](../principle-build-the-lever/SKILL.md). Any non-trivial work. Build the tool that does or proves it (codemod, script, generator), not by hand. The tool is the artifact a reviewer reruns.

**Architecture**

- [Model the Domain](../principle-model-the-domain/SKILL.md). Writing stateful logic, or code that branches a lot or repeats a shape assumption across files. Encode the domain in a structure (state machine, typed model, table or registry, reducer, boundary, the right collection) instead of scattered conditionals.
- [Boundary Discipline](../principle-boundary-discipline/SKILL.md). Wiring validation, error handling, or framework adapters. Guards at system boundaries, trust internal types, keep business logic pure.
- [Type System Discipline](../principle-type-system-discipline/SKILL.md). Designing types or a signature in any typed language. Make illegal states unrepresentable, brand primitives, parse external data at boundaries.
- [Make Operations Idempotent](../principle-make-operations-idempotent/SKILL.md). Designing commands, lifecycle steps, or loops that run amid crashes and retries. Converge to the same end state.
- [Migrate Callers Then Delete Legacy APIs](../principle-migrate-callers-then-delete-legacy-apis/SKILL.md). Introducing a new internal API while old callers exist. Migrate and delete in one wave.
- [Separate Before Serializing Shared State](../principle-separate-before-serializing-shared-state/SKILL.md). Concurrent actors might write the same file, branch, key, or object. Eliminate the sharing first.

**Verification**

- [Prove It Works](../principle-prove-it-works/SKILL.md). After a task, before declaring done. Verify against the real artifact, not a proxy or "it compiles".
- [Fix Root Causes](../principle-fix-root-causes/SKILL.md). Debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate.
- [Sequence Work into Verifiable Units](../principle-sequence-verifiable-units/SKILL.md). Multi-step work (sweeps, migrations, runs of similar edits) and how you stack commits and PRs. Break work into small units that each end in a check, verify each before the next, and order delivery so the sequence proves itself.
- [Test Behavior, Not Implementation](../principle-test-behavior-not-implementation/SKILL.md). Writing, changing, or keeping a test. Assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change.
- [Explain the Number](../principle-explain-the-number/SKILL.md). Apply before you measure, and before you trust, report, or act on a number you measured (a speedup, a regression, a throughput, a latency, or an eval result). Find what limits it, and rule out that it measured something other than the work you think.

**Delegation**

- [Guard the Context Window](../principle-guard-the-context-window/SKILL.md). Context fills up: large outputs, long files, repeated reads, fan-out planning. Route bulk to subagents, keep summaries in the main thread.
- [Never Block on the Human](../principle-never-block-on-the-human/SKILL.md). Tempted to ask "should I do X?" on reversible work. Proceed, present the result, let the human course-correct.

**Meta**

- [Encode Lessons in Structure](../principle-encode-lessons-in-structure/SKILL.md). You catch yourself writing the same instruction a second time. Encode it as a lint, metadata flag, runtime check, or script instead of more text.

**Personal**

- [Pin Down the Ask](../principle-pin-down-the-ask/SKILL.md). A short request that leans on context, or a "why" question about your work. Resolve the target and the layer, diagnose before retrying, and justify or drop what you added.
- [Isolate Each Task](../principle-isolate-each-task/SKILL.md). Starting or continuing a change in a repository. One worktree and branch per task, independent PRs against the default branch, cleanup after the merge.
- [Work to the Agreed Endpoint](../principle-work-to-the-agreed-endpoint/SKILL.md). Deciding whether to stop, report, or keep going. Carry the work all the way to the endpoint the user set, and never past it.
- [Lead With Behavior](../principle-lead-with-behavior/SKILL.md). Writing a PR description, review comment, reply, or summary. Lead with what the reader observes, and draw a flow that changed.
- [Give Runnable Steps](../principle-give-runnable-steps/SKILL.md). The user will run or check something themselves. Complete commands and current UI paths, each with the result to expect.
- [Follow Local Precedent](../principle-follow-local-precedent/SKILL.md). Naming or shaping something new in a project. Find how the project already does it and match that.
- [Contain the Footprint](../principle-contain-the-footprint/SKILL.md). Touching credentials, permissions, shared config, or content that leaves the task. Keep every effect inside the task.
