# skills

Personal Claude Code plugins. The only plugin so far is **playbook**.

## playbook

The previous skills, playbooks, and agents are archived in [`legacy/`](legacy/). The active plugin is empty while the collection is rebuilt. Add skills one at a time under `plugins/playbook/skills/<name>/` with their supporting files.

## Install

```sh
claude plugin marketplace add ~/personal/skills
claude plugin install playbook@bboyleonp666
```

Claude Code reads the plugin straight from `plugins/playbook`, so an edit takes effect at the next session start, or after `/reload-plugins` in an open session. No update step is needed.

## Workplace settings

This repo is public. Keep workplace-specific settings in an ignored `local.md` next to the relevant `SKILL.md`.

## Maintain

- `python3 tools/check_playbook.py` checks the active plugin for malformed skills and broken references.
- `claude plugin validate .` checks the marketplace and plugin manifests.

Attribution and license details are in [`legacy/NOTICE.md`](legacy/NOTICE.md).
