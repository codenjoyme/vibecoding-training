---
name: iterative-prompt
description: File-backed development workflow with deterministic chat routing, canonical UPD/RESULT reads/writes, atomic commits, and optional CLI watching.
version: 4.7.0
dependencies:
  uses:
    - cli-test-runner
    - brick
  references:
    - brick
    - install
    - tag-ids
    - hooks
    - run-telemetry
---

# Iterative Prompt

For ordinary dispatch, use [lifecycle](scripts/lifecycle/SKILL.md): one `begin` loads the selected runtime context and request, then one `finish` records the RESULT. Do not preassemble context.

For authoring, review, or changes to the workflow, assemble the full skill context on demand. Set `{{BASE}}` to the directory containing `iterative-prompt` (`instructions` in this workspace):

```text
python "{{BASE}}/iterative-prompt/scripts/assemble/scripts/tool.py" --config "{{BASE}}/iterative-prompt/assembly/config.yaml" --profile skill --format markdown
```
