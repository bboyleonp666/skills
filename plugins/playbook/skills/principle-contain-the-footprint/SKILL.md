---
name: principle-contain-the-footprint
description: "Apply when a change touches credentials, permissions, global or shared configuration, or content that leaves the task, such as commits to a public repo or files shared between projects. Keep every effect inside the task."
disable-model-invocation: true
---

# Contain the Footprint

- Scope credentials and environment variables to the command or the repo that needs them. Do not edit shell profiles, global config, or shared ignore files to make one task work.
- Request the least permission that works. When you add a token or a role, check whether a narrower scope does the job and whether an existing one already covers it.
- When the user marks a file as local only, leave it untracked. Do not commit it, and do not add an ignore rule for it unless the user asks.
- Keep each project's details out of the others, even when they share infrastructure. In a public repo, commit no workplace names, internal URLs, ticket ids, or private data. Public credits and the names of public tools are fine.
