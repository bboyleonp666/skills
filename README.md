# skills

Personal Claude Code plugins. The only plugin so far is **playbook**.

## playbook

`/playbook:open <task>` opens the playbook and starts work. It matches the task to a playbook in `skills/open/playbooks/`, copies that playbook's steps into the todo list, and applies the `principle-*` policies as it works.

| Group | Skills |
| --- | --- |
| Workflow | `open` with its playbooks, `playbook-agent` and `comment-sicko` agents |
| Policies | every `principle-*` skill |
| Workflow helpers | `how`, `why`, `architect`, `arena`, `swarm`, `interrogate`, `figure-it-out`, `tdd`, `unslop`, `technical-writing`, `no-comments`, `show-me-your-work`, `setup-playbook`, `bro`, `in-your-own-words`, `sharpen` |
| Kept only because the workflow points at them | `benchmark-checklist`, `ketchup`, `reflect`, `statechart`, `typescript-best-practices`, `create-verification-skill`, `maintain-verification-skill`, `create-formal-verification-skill`, `maintain-formal-verification-skill` |
| PR review and delivery | `code-review`, `vet-findings`, `summarize`, `reply`, `submit-pr` |
| Writing | `rca`, `write-spec` |
| Other | `red-green`, `grilling` |

## Install

```sh
claude plugin marketplace add ~/personal/skills
claude plugin install playbook@bboyleonp666
```

Claude Code reads the plugin straight from `plugins/playbook`, so an edit takes effect at the next session start, or after `/reload-plugins` in an open session. No update step is needed.

## Workplace settings

This repo is public, so committed skills hold no company details. `rca`, `submit-pr`, `reply` and `vet-findings` discover workplace values at runtime: the base branch from the repo, the `gh` account from `gh auth status`, and the Jira site from recent PRs or the Atlassian MCP. Each one also reads a `local.md` next to its `SKILL.md` when that file exists. Use it for pointers that can't be discovered, such as tracker pages, and for overrides. `.gitignore` excludes every `plugins/*/skills/*/local.md`, so keep company details there.

## Maintain

- `python3 tools/import_pstack.py [pstack-dir]` re-imports the pstack part from the newest pstack in the plugin cache. It replaces only the folders listed in `plugins/playbook/pstack-import.json`, so your own skills are safe.
- `python3 tools/check_playbook.py` fails on a skill whose folder and `name` disagree, a reference to a missing or dropped skill, or a leftover `pstack` or `poteto` name.
- `claude plugin validate .` checks the marketplace and plugin manifests.

Attribution and license details are in `plugins/playbook/NOTICE.md`.
