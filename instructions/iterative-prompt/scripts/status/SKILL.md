---
name: status
description: Own lifecycle status settings, start/finish journal records, canonical UPD coordinates, and optional hooks.
version: 1.4.0
dependencies:
  uses:
    - index
    - write
  references:
    - brick
    - hooks
    - cli-test-runner
---

# Status

This nested sub-skill owns status settings, start/finish snapshots, the JSONL journal, canonical helm-log coordinates, tracking, and optional hooks. See the [settings contract](../../contract/settings.md). The API and CLI share [scripts/tool.py](scripts/tool.py), importable as `status.scripts.tool` from the owning skill's common `scripts/` root.

## CLI

Run `python "./{{BASE}}/iterative-prompt/scripts/status/scripts/tool.py" [options]` from the selected launch workspace. `--start` records a lifecycle start; `--finish --started-from HASH` restores the matching start and records finish; `--migrate` explicitly rewrites valid journal records; with no lifecycle operation the CLI prints the current resolved status. Use `--help` for targeting flags and [lifecycle](../lifecycle/SKILL.md) for normal dispatch.

Chat ingress uses `--start --helm-log PATH --message TEXT` or `--message-file PATH`; it routes through `write.scripts.tool` before selecting the canonical lifecycle occurrence and records that routing decision as optional `ingress` provenance. An explicit `--upd-id` CLI start does not route chat text, so it does not automatically add `ingress`; a programmatic caller may pass an existing writer decision explicitly. The spec defines its fields. A duplicate UPD number requires the 1-based `--upd-line`. Stdout is two-space UTF-8 JSON; journal records are compact JSONL. Validation and I/O errors exit 2 with a diagnostic on stderr.

## Guarded finish

Active agent work finishes with `--finish --started-from START --request-hash PROCESSED_HASH`, plus explicit `--upd-line` for a repeated number and optional `--helm-log` for relocation. Use the full lowercase `request_hash` from reader content that has actually been handled, not the document revision or start hash. The CLI and `finish_status` / `finish_prompt_status` API share this `request_hash` parameter. It is valid only for finish; legacy programmatic calls may omit it, but the [active-work workflow](../../contract/amendments.md#active-request-amendments) requires it.

The guard checks the restored occurrence before tracking/hooks/journal and again after hooks before persisting finish. An already changed request or malformed digest exits 2 without mutation: reload the selected request, incorporate the clarification and repeat relevant verification before retrying. Never just copy the latest hash to bypass the refusal. A finish hook can itself change the request; that also prevents a successful finish record, but already performed hook/tracking side effects are not rolled back. Guard success is not a multi-writer or filesystem/Git lock.

With tracing disabled, no start metadata was persisted: guarded finish additionally requires explicit `--helm-log` and `--upd-id`, and line for duplicates. It still validates the request while retaining the existing context-free disabled-trace output and no journal/tracking writes. A successful finish remains the last pre-commit operation; do not perform another checkpoint after it.

## Python API

Add `./{{BASE}}/iterative-prompt/scripts/` to `sys.path` and import from `status.scripts.tool`. Python's implicit namespace packages provide the import path without an initializer. Public entry points include `start_status`, `finish_status`, `build_status`, `resolve_settings`, `resolve_status_dir`, `parse_bool`, `git_snapshot`, `discover_repositories`, `pretty_json`, `compact_json`, and `rewrite_status_log`. The same module ends with `main(argv)` and a direct-execution guard.

`helm_name(helm_log: str | Path | None, *, root: str | Path | None = None, include_filename: bool = True) -> str | None` is neutrally `@published` for shared naming. Defaults retain the lifecycle's Git-relative names and no-Git fallback. An explicit absolute `root` replaces Git discovery, anchors relative logs and rejects outside-root paths. With `include_filename=False`, only the filtered folder parts are joined, falling back to the filename stem when none remain. Admin-request uses this form for proposal namespaces; ordinary status output remains unchanged. Run `python -m unittest discover -s iterative-prompt/scripts/status/tests -p test_helm_name.py -v` for its focused tests.

Status imports canonical parsing from `index.scripts.tool`, heading mutation from `write.scripts.tool`, and the optional hooks bridge from the owning Brick's `scripts/_hooks_shim.py`. The bridge remains fail-safe when the hooks Brick is absent; do not move hook policy into status.

Status does not play sounds; an operator-requested post-finish notification is a separate optional [beep sub-skill](../beep/SKILL.md), and is never automatic.

## Testing

Run `pwsh ./{{BASE}}/iterative-prompt/scripts/status/tests/case1/test.ps1` for Docker snapshots of current-status, start/RESULT/finish, migration, duplicate targets, settings, nested Git, trace-disable, and real hooks. The Markdown scenarios invoke the published CLI directly and keep any API-only `.env` probe inline.