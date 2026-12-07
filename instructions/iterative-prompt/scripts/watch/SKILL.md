---
name: watch
description: Wait for one source-ordered ready helm-log request and report its canonical UPD coordinates.
version: 1.0.0
dependencies:
  uses:
    - index
  references:
    - brick
    - cli-test-runner
---

# Watch Prompt

This nested sub-skill is an optional CLI subscription for consumers that own their own agent process and loop. It only waits for a canonical ready request and reports its UPD number and heading line; it does not launch Copilot, execute a request, or restart itself. The API and CLI share [scripts/tool.py](scripts/tool.py), importable as `watch.scripts.tool` from the owning skill's common `scripts/` root.

## CLI

Run `python "./{{BASE}}/iterative-prompt/scripts/watch/scripts/tool.py" [--max-runtime SECONDS] [--max-consecutive-errors COUNT] [path-to-helm-log]`. The path is optional and defaults to `work/main.prompt.md` under a valid `DF_HOME`, or under the source skill root. Exit 0 prints readiness plus JSON `{ "upd": N, "upd_line": LINE }`; exit 2 means the file is missing, 3 means the runtime bound elapsed, 4 means the consecutive-I/O-error limit was reached, and 130 means polling was interrupted. Invalid limits are argparse errors with exit 2.

Readiness uses canonical `index.scripts.tool` parsing and requires a nonempty pending/in-progress request whose lowercase standalone final `go` is outside fences. It selects in source order, skips drafts/blocked/placeholders/completed blocks, and never treats RESULT text as a request trigger. The watcher compares `(st_mtime_ns, size)` before rereading content and uses bounded file-lock retries.

## Python API

Add `./{{BASE}}/iterative-prompt/scripts/` to `sys.path` and import from `watch.scripts.tool`. Python's implicit namespace packages provide the import path without an initializer. `has_ready_upd`, `print_ready_target`, `read_file`, `file_state`, `parse_args`, and `main(argv)` are available from the same module. Import does not start polling or launch a process.

## Testing

Run `pwsh ./{{BASE}}/iterative-prompt/scripts/watch/tests/case1/test.ps1` for Docker snapshots of immediate readiness, draft/idle bounds, missing files, invalid limits, real file-change polling, bounded I/O errors, and interruption. All polling behavior uses the published CLI and real filesystem changes.