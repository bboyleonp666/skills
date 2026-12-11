# Notices

The playbook archive contains material from two outside sources. Rebuilt skills are removed from the archive as they move into the active plugin.

## pstack

Source: https://github.com/cursor/plugins/tree/main/pstack, version recorded in `pstack-import.json`.
Author: Lauren Tan. License: MIT, full text in `licenses/pstack-LICENSE`.

The archive includes the `open` skill (pstack's `poteto-mode`, with its playbooks, references, and scripts), its companion skills, the `playbook-agent` (pstack's `poteto-agent`) and `comment-sicko` agents, and `docs/harness/claude-code.md`. The importer is archived alongside them in [`tools/import_pstack.py`](tools/import_pstack.py).

The `principle-*` skills and their index live in the [active playbook plugin](../plugins/playbook/skills/principles/SKILL.md), with the benchmark checklist and TypeScript best practices. The archived `open` workflow links to those files.

Renames applied to markdown only: `pstack` to `playbook`, `poteto-mode` to `open`, `setup-pstack` to `setup-playbook`, `poteto-agent` to `playbook-agent`, `pstack-models` to `playbook-models`. Script code is copied unchanged.

## Matt Pocock skills

Source: https://github.com/mattpocock/skills. Author: Matt Pocock. License: MIT, full text in `licenses/mattpocock-skills-LICENSE`.

`code-review`, `red-green` (originally `tdd`), and `grilling` come from that collection. `red-green` was renamed to avoid clashing with pstack's `tdd`, which the playbooks use. `code-review` no longer points at `/setup-matt-pocock-skills`, which playbook does not include.
