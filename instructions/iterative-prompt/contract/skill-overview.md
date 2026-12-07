# Iterative Prompt

Keep requests, decisions, questions, and outcomes in a versioned development log beside the work. The operator may write a UPD directly or send chat text; [write](../scripts/write/SKILL.md) deterministically records/routes it. The log preserves intent and provenance across sessions and team handoffs. It is a history, not a replacement for the project's specifications.
See the [conceptual and integration contract](iterative-prompt.md) for a prose explanation of the format, lifecycle, provenance, import boundaries, and limits.

`{{BASE}}` is the parent of the selected `iterative-prompt` directory (`instructions` in this course checkout). `SKILL_ROOT` is the skill directory itself. IDE dispatch is built in; CLI file watching is an optional subscription used by a caller-owned process:

- [IDE runtime](runtime-ide.md): one explicitly dispatched UPD per invocation; no idle polling, popup, automatic continuation, or go requirement.
- [CLI subscription runtime](runtime-cli.md): an external CLI consumer may wait for one ready request; this Brick does not launch or manage the consumer's agent process.

## Responsibilities and tools

Role identities supporting chat and file-backed input load the shared [agent channels contract](agent-channels.md) before task work; it owns conditional channel selection and delegates file-backed execution here without duplicating this lifecycle in each wrapper.

| Boundary | Tool / API | Responsibility |
|---|---|---|
| Find | [find](../scripts/find/SKILL.md), `find.scripts.tool` | Discover UPD/RESULT documents across file/directory/glob groups. |
| Read | [index](../scripts/index/SKILL.md), `index.scripts.tool` | Canonical grammar, identity, suffixes, readiness, indices and original content. |
| Instructions | [read-file](../scripts/read-file/SKILL.md), `read-file.scripts.tool` | Mandatory owner of instruction loading, independent of helm-log grammar. |
| Write | [write](../scripts/write/SKILL.md), `write.scripts.tool` | Route text; init, UPD, supplement, RESULT, tracking and completed-dialogue import. |
| Lifecycle | [status](../scripts/status/SKILL.md), `status.scripts.tool` | Start/finish settings, hashes, journal, coordinates and optional hooks. |
| Wait | [watch](../scripts/watch/SKILL.md), `watch.scripts.tool` | Optional CLI-consumer polling and one-shot readiness notification. |
| Beep | [beep](../scripts/beep/SKILL.md), `beep.scripts.tool` | Optional, explicitly requested audible notification; never automatic. |

Python sub-skills expose their CLI and package API from `<sub-skill>/scripts/tool.py`. Add the common `iterative-prompt/scripts/` directory to `sys.path` and import a module such as `index.scripts.tool`; Python's implicit namespace packages need no `__init__.py` adapters. The skill does not ship an agent launcher or CLI identity.

Use lifecycle output for the dispatched occurrence. For additional helm-log reads use the canonical index CLI: start with `--last N --preview 40`, then `--upd N --upd-line LINE --content`; use `--no-results` for request-only, and `--full` only on an explicit full-context request. Ordinary Markdown instructions are outside this helm-log parser's scope. Programmatic consumers import the canonical `*.scripts.tool` namespace modules. All helm-log writes go through the lifecycle or the underlying writer; no hand edits, tail append, independent regex parser, or link rewriting of captured user text.
