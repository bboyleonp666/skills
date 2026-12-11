---
name: principle-pin-down-the-ask
description: "Apply when a request is short or leans on earlier context: a bare 'this', a one-line fix, or a 'why' question. Work out what it points at and what it allows before you act."
disable-model-invocation: true
---

# Pin Down the Ask

A short request takes its meaning from the context around it. Read that context before you act. When the request can mean two things, state the meaning you chose in one line.

- Resolve each "this", "it", and "that" to a concrete target, such as a URL, a path, or a commit. When the thread does not settle the target, ask for it before you act.
- Before you edit, name the layer that the change belongs to. When the request could land in the API, the backend, or the UI, follow the user's words and say which layer you chose.
- "Find out why" asks for a cause with evidence. Read the errors and the logs, and reproduce the failure once if you need to watch it. Do not retry blindly or change code until you know the cause. Then report the cause.
- "Why do we need X?" or "why don't you just do Y?" about your own work is a challenge. Name the requirement that X serves, or remove X, or do Y. Before you add a credential, an environment, a mode, or a file, make sure you can answer that question.
