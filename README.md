# skills

Personal Claude Code plugins. The only plugin so far is **playbook**.

## playbook

The previous skills, playbooks, and agents are archived in [`legacy/`](legacy/). Rebuilt skills live in `plugins/playbook/skills/`.

| Skill | What it does |
| --- | --- |
| [`review-pr`](plugins/playbook/skills/review-pr/SKILL.md) | Reviews one GitHub PR, skips findings already raised, and shows inline drafts before posting. |

## Install

```sh
claude plugin marketplace add ~/personal/skills
claude plugin install playbook@bboyleonp666
```

Claude Code reads the plugin straight from `plugins/playbook`, so an edit takes effect at the next session start, or after `/reload-plugins` in an open session. No update step is needed.

### Use `review-pr` in Claude Code and Codex

The skill uses Python 3 and an authenticated GitHub CLI. In the Claude Code plugin, run `/playbook:review-pr <PR>`.

For Codex, symlink the skill from your checkout. Select `playbook:review-pr` from the `$` skill picker and add the PR URL or number.

```sh
mkdir -p ~/.agents/skills
ln -s ~/personal/skills/plugins/playbook/skills/review-pr ~/.agents/skills/review-pr
```

For a standalone Claude Code install, link the same skill under `~/.claude/skills/` and run `/review-pr <PR>`.

```sh
mkdir -p ~/.claude/skills
ln -s ~/personal/skills/plugins/playbook/skills/review-pr ~/.claude/skills/review-pr
```

Use either the Claude Code plugin or the standalone Claude Code link. Point the links at your own checkout and move aside any older `review-pr` install before linking.

## Workplace settings

This repo is public. Keep workplace-specific settings in an ignored `local.md` next to the relevant `SKILL.md`.

## Maintain

- `python3 tools/check_playbook.py` checks the active plugin for malformed skills and broken references.
- `claude plugin validate .` checks the marketplace and plugin manifests.

Attribution is in the [plugin notices](plugins/playbook/NOTICE.md) and [archive notices](legacy/NOTICE.md).
