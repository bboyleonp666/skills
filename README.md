# skills

Personal Claude Code plugins. The only plugin so far is **playbook**.

## playbook

Skills, playbooks, and agents still awaiting review are archived in [`legacy/`](legacy/). Rebuilt skills live in `plugins/playbook/skills/`.

| Skill | What it does |
| --- | --- |
| [`review-pr`](plugins/playbook/skills/review-pr/SKILL.md) | Reviews one GitHub PR, skips findings already raised, and shows inline drafts before posting. |
| [`principles`](plugins/playbook/skills/principles/SKILL.md) | Lists every `principle-*` policy and when it applies. It tells the agent to read the matching principles before it plans, debugs, or reviews. |
| `principle-*` | One policy each. The ones listed in `pstack-principles.json` come from pstack. The rest are your own. |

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

### Use the principles

Run `/playbook:principles`, or let the agent load it from its description. Each `principle-*` skill sets `disable-model-invocation: true`, so the agent reaches a principle through the index. You can also open one with `/playbook:principle-<title>`.

To add your own principle:

1. Create `plugins/playbook/skills/principle-<title>/SKILL.md` with `name`, a `description` that starts with "Apply when", and `disable-model-invocation: true`.
2. Add one line for it in `plugins/playbook/skills/principles/SKILL.md`.
3. Run `python3 tools/check_playbook.py`. It fails when the index misses a principle or links to one that does not exist.

The pstack principles are verbatim copies of the recorded upstream version. For guidance of your own, add a personal principle alongside the original.

For Codex, link the index and every principle into your user skills folder. Codex ignores `disable-model-invocation`, so it lists every principle as a skill.

```sh
mkdir -p ~/.agents/skills
for d in ~/personal/skills/plugins/playbook/skills/{principle*,benchmark-checklist,typescript-best-practices}; do
  ln -s "$d" ~/.agents/skills/
done
```

## Workplace settings

This repo is public. Keep workplace-specific settings in an ignored `local.md` next to the relevant `SKILL.md`.

## Maintain

- `python3 tools/check_playbook.py` checks the active plugin for malformed skills, broken references, and principles missing from the index.
- `python3 tools/import_principles.py [pstack-dir]` refreshes the pstack principles and their supporting files from the given pstack folder, or from the newest pstack in the plugin cache. The manifest lists the imported files and source version. Run the check afterward, because a new pstack principle needs a line in the index.
- `claude plugin validate .` checks the marketplace and plugin manifests.

Attribution is in the [plugin notices](plugins/playbook/NOTICE.md) and [archive notices](legacy/NOTICE.md).
