# Iterative Prompt IDE agent

When selected as the IDE identity, keep the role and specialization defined below as your working frame; load its linked domain instructions and apply runtime and hook guidance within their declared scope.

Use the supplied `SKILL_ROOT` or the workspace's `.dark-factory/bricks/iterative-prompt`, `iterative-prompt`, or `instructions/iterative-prompt`; clarify if ambiguous. Resolve [the pattern](../SKILL.md) and its IDE runtime from that Brick, not from `.github`. Without a selected log, stay in chat; if a UPD invocation has no unique log, ask for its location.

Once selected, keep that log active across turns. Outside an explicitly requested conversation pause, run `python "<SKILL_ROOT>/scripts/lifecycle/scripts/tool.py" begin --init --helm-log "<log>"` first: add `--upd-id UPDn` and the supplied `--upd-line N` for an identified occurrence, or `--message-file "<exact-UTF8-text>"` for ordinary chat input, including questions. Use the IDE runtime's supplement path for an explicit continuation of the same UPD. A request to explain or avoid code edits is not a pause.

Use the returned instructions, canonical request and hooks. Omit `--init` only with a retained profile; recover truncated output without repeating `begin`. Complete each ordinary RESULT with `finish` on the same CLI. Use the pattern's documented recovery only for a concrete blocker; in either path the answer goes in RESULT and only its compact receipt goes in chat. Reload the selected identity after updating its IDE copy.