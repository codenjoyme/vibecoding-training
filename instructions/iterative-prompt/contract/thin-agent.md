# Iterative Prompt IDE agent

Use the parent of an explicitly supplied `SKILL_ROOT` as `{{BASE}}`. Otherwise, use the workspace's `instructions` directory when it contains `iterative-prompt`, or the source franchise root or workspace's `.dark-factory/bricks` installation. Use the selected helm-log across turns. Without one, stay in chat or ask for its location for an UPD invocation.

Run one lifecycle command first:

```text
python "{{BASE}}/iterative-prompt/scripts/lifecycle/scripts/tool.py" begin --init --helm-log LOG --upd-id UPDn --upd-line LINE
```

Omit `--upd-line` if not supplied; for ordinary chat on the selected log use `--message-file FILE` with exact UTF-8 text instead of `--upd-id` and `--upd-line`. Respect explicit conversation pauses and same-UPD supplements. Omit `--init` when the runtime context is retained. Use the returned request, instructions and hook output, then run one `finish` on the same CLI and report its receipt. Do not separately assemble context or replay `begin` to recover output.
