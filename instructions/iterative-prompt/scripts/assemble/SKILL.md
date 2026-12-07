---
name: assemble
description: Assemble or explain one selection of document profiles through a CLI or a published Python API.
version: 0.1.0
dependencies:
  uses:
    - brick
    - cli-test-runner
---

# Assemble context

Requires Python 3.10+ and PyYAML (`python -m pip install "PyYAML>=6,<7"` if missing). Use a trusted configuration: the named sources may include files outside the configuration directory and the output exposes their contents and absolute paths.

## CLI

```text
python "./{{BASE}}/iterative-prompt/scripts/assemble/scripts/tool.py" [assemble|explain] [--config FILE] [--profile main,dev] [--format html|json|yaml|markdown|raw] [--strict] [--trace]
```

- The default operation is `assemble`; its UTF-8 output goes to stdout. Pass `--file FILE` instead to atomically replace that file (its directory must exist). No extension is special, including `SKILL.md`.
- `--config FILE` defaults to `context-assembler.yaml` in the invocation directory. Pass the explicit project or franchisee configuration when invoking from elsewhere; there is no implicit config merge.
- `--profile` takes a comma-separated list. `main` is always applied first, even when omitted. `--format` overrides format competition among profiles.
- `--link-base DIR` (raw only) rebases simple relative Markdown links to `DIR`, interpreted relative to the invocation directory if not absolute. Omit it to leave links untouched.
- `explain` (or `--explain`) prints a JSON report for that invocation instead of context. Add `--explain-file FILE` to an assembly to retain the exact report alongside either stdout or a materialized `--file`; no recomputation is needed. When both paths are supplied, the report is written first; replacement is atomic per file, not transactional across files.
- `--strict` is accepted explicitly; structural checks are already strict without it. Failures produce a diagnostic on stderr and exit 2. Missing selected sources, unknown profiles, ambiguous weights/anchors and cycles are never skipped.
- `--trace` emits one JSON outcome to stderr after a parsed CLI invocation: operation, milliseconds, status, error type on failure, and the provenance report once assembly succeeds. It contains paths and hashes, not document bodies. It is off by default; redirect stderr to persist it locally. Neither API nor CLI starts a service or writes an implicit journal.

## Python API

Add `<brick>/scripts` to the caller's `sys.path`, then use `from assemble.scripts.tool import assemble`.

`assemble(config: str | Path = "context-assembler.yaml", *, profiles: Sequence[str] = (), format_override: str | None = None, link_base: str | Path | None = None) -> Assembly` interprets `config` relative to the caller's current directory when it is not absolute. `profiles` is an ordered, duplicate-free sequence of profile names, not a comma-separated string. `format_override` is one CLI format name or `None` for profile/default selection. `link_base` has the CLI option's semantics; `None` leaves links untouched. It returns `Assembly.text` (the UTF-8 representable document) and `Assembly.report` (a JSON-compatible dictionary) from the same read. It does not write output, log, or modify caller state. `AssemblyError` (a `ValueError`) or `OSError` reports invalid input or I/O.

See [the bundled profile config](../../assembly/config.yaml) for examples and [maintenance](../../contract/maintenance.md) for local build and lifecycle checks. The archived [CLI and API approvals](tests/case1/scenarios/assembly.md) assume the original upstream assembler layout and runner.
