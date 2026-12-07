---
name: lifecycle
description: Use for iterative-prompt dispatch and completion. Batch instruction preparation, canonical ingress, guarded RESULT, status and scoped local Git commits into begin and finish.
version: 1.1.0
dependencies:
  uses:
    - read-file
    - index
    - write
    - status
    - cli-test-runner
  references:
    - brick
    - hooks
---

# Iterative Prompt Lifecycle

The [parent skill](../../SKILL.md) makes this the primary interface. Each call handles one selected UPD or one of its RESULT sections. It does not own the chat session, select a model, run checks, execute a request, or poll for work. Call the existing tools directly only when explicitly using the legacy workflow, during recovery, or for duties outside these two commands (e.g. conversation import or request amendment checks).

## CLI

Use the [single tool](scripts/tool.py) from the launch workspace (`--cwd DIR` overrides where status settings and relative operation paths are resolved).

```text
python .../lifecycle/scripts/tool.py begin --init --helm-log LOG --message-file REQUEST
python .../lifecycle/scripts/tool.py begin --init --helm-log LOG --upd-id UPD42 --known-hash SHA256 --known-hash SHA256
python .../lifecycle/scripts/tool.py begin --helm-log LOG --message-file REQUEST
python .../lifecycle/scripts/tool.py begin --helm-log LOG --upd-id UPD42 --upd-line 19
python .../lifecycle/scripts/tool.py finish --helm-log LOG --upd-id UPD42 --upd-line 19 --started-from HASH --request-hash SHA256 --result-file RESULT --commit-title "Summarize the change" --commit-path path/to/changed-file
python .../lifecycle/scripts/tool.py diagnose --helm-log LOG --upd-id UPD42 --upd-line 19
```

### Begin

- `--init` without hashes returns the selected runtime profile through Context Assembler. It returns text to the caller; it does not inject it into a model or prime a provider cache. Initializing here does not create a helm-log. `--cli` selects the CLI profile and existing `go` routing semantics; for watcher dispatch pass the selected `--upd-id` and `--upd-line`.
- To refresh on a **subsequent dispatch**, pass `--known-hash SHA256` once per fully retained text from an earlier response, with or without `--init`. A digest identifies the text independently of its path. Case is ignored; unused bare digests are harmless, e.g. after a file is removed or a channel changes. `--known-hash RELATIVE_PATH=SHA256` still checks a digest only for that profile path; unknown paths are errors.
- Refresh returns every selected entry in the same shape (`path`, `sha256`, `content`, `source`, `compact`). An exact match has `content: "файл не поменялся"`; other entries contain the full text. Send only hashes whose full text is still in context; with no retained text, use `--init` without hashes. Without either selector, `begin` assumes the full profile is retained and returns an empty `instructions` list. Neither selector is a read-only refresh: both start the selected UPD. Recover truncated output from the original response instead of replaying `begin`.
- Pass exactly one of `--message-file PATH` (exact UTF-8 chat text), `--message TEXT`, or `--upd-id UPDn` (existing canonical occurrence). `--upd-line N` disambiguates a repeated number or selects a referenced occurrence on ingress. The returned JSON includes `instructions`, `ingress`, `start` (status payload), `request` (canonical request text, revision, line, `request_hash` and separately listed previous RESULTs), and `hooks_output`. It never returns other queued requests. Follow hook guidance and respect `process=false`: do not execute the placeholder as a task.

### Instruction profile

Edit the `ide` or `cli` profile in [assembly/config.yaml](../../assembly/config.yaml) to change bootstrap files. Lifecycle invokes the bundled [assemble subskill](../assemble/SKILL.md) with `--profile ide|cli --format json`, then packages the returned snapshots with the request, status and hooks. Only UTF-8 Markdown within the Bricks root is accepted. Keep these profiles limited to ordinary dispatch; link exceptional procedures on demand. Invalid profiles, duplicate sources and missing selected files fail before routing or recording `start`. Plain warm `begin` does not invoke the assembler. Cold or conditional use requires PyYAML.

### Finish

- Use the target and start `hash` returned by `begin`. `--request-hash` is the full processed digest, not a document hash. Do meaningful amendment checks and tests before `finish`; a stale digest is rejected before recording a new RESULT. Supply only the body via `--result-file PATH` or `--result TEXT`. Use `--result-index N` for multiple RESULT sections on one UPD; it must match the next canonical RESULT index. Without it, a revisit with existing RESULTs is refused (except the canonical empty placeholder).
- `finish` adds one canonical RESULT preserving old outcomes, closes status with the guard and then commits when effective autocommit is on. The log and non-ignored journal are included automatically. Repeat `--commit-path FILE` for exact artifacts (deletions supported; no directories, glob expansion, bulk staging, or unrelated files). It refuses pre-existing staged changes in affected repositories. Files in scope are committed in full; if a file mixes authorized changes with unrelated edits, use legacy completion and explicit partial staging instead. Explicitly list any changed Git submodule pointers (Gitlinks); repositories commit deepest first. Each commit starts with `[helm-name_UPDn]`, or `[helm-name_UPDn_N]` for a numbered section. `--commit-title TEXT` is required with autocommit; without autocommit, no files are staged. No push or workspace reset is performed.
- Output includes `finish` (status payload), `result_line`, numbered `section` when requested, `tracking` (journal path and links by physical line), `commits` (full hashes and roots), `omitted` (a local-only or ignored journal), and `hooks_output`. With trace disabled there are no journal/tracking coordinates, but the explicit target and processed digest are still checked. Git/scoped-commit failures report the phase and completed commits; they do not roll back RESULT, journal, hook, index or commits. Do not retry the whole command blindly after a partial failure: inspect status/RESULT and finish or commit the existing work with the legacy tools. The facade is not a transaction or concurrency lock.

- In autocommit mode, `finish` rejects helm-log edits outside the selected canonical occurrence before adding RESULT, and rechecks the log and empty index before committing. The error identifies index and worktree line ranges and separates EOL-only differences from text edits. An already configured Git conversion is accepted for EOL-only differences only when Git produces the identical indexed content outside the UPD. A new untracked log must contain only the selected UPD (a preamble is allowed). Use legacy completion with partial staging for a mixed file or an intentional batch of UPDs; `finish` does not normalize the log. The caller still checks the scope of the status journal and explicitly included artifacts.

### Diagnose

- `diagnose --helm-log LOG [--helm-log OTHER]` compares raw worktree text with the Git index for only the supplied files, without writing, staging, or running lifecycle hooks. For one log, add `--upd-id UPDn` and, for duplicate numbers, `--upd-line LINE` to report only changes outside that occurrence. The JSON array follows input order; each entry has `path`, `tracked`, and `changes`. Each change has `kind` (`eol` or `text`), `index`, and `worktree` (one-based inclusive ranges; a reversed pair marks an empty range). Reports include raw differences from checkout conversions that Git may not commit, and do not authorize a commit.

## Published Python API

Add the parent `iterative-prompt/scripts` directory to `sys.path`, then import `lifecycle.scripts.tool`.

- `begin_prompt(helm_log, *, cwd=".", init=False, known_hashes=None, known_sha256=(), message=None, upd_id=None, upd_line=None, cli=False)` returns the `begin` object. Paths are strings or `Path`; `known_hashes` maps profile paths to full hexadecimal digests and `known_sha256` is a sequence of full hexadecimal digests independent of path. `message` and `upd_id` are mutually exclusive strings. `init` and `cli` are booleans. A line is an optional positive integer.
- `finish_prompt(helm_log, upd_id, upd_line, started_from, request_hash, result, *, cwd=".", commit_title=None, commit_paths=(), result_index=None)` returns the `finish` object. Pass `UPDn`, positive line, 8-character start hash, 64-character processed hash and nonempty UTF-8 body. Commit paths are a sequence of exact paths relative to `cwd` or absolute. `result_index` is an optional positive integer; a configured autocommit requires a single-line nonempty title.
- Both interfaces use the legacy owners for instruction bytes, grammar, mutation, hooks and status settings. Invalid input or I/O raises `ValueError`/`OSError`; CLI failures exit 2 with diagnostics and no success object.

See the [feature specification](spec.md). Run `pwsh ./iterative-prompt/scripts/lifecycle/tests/case1/test.ps1` for the [approval scenarios](tests/case1/scenarios/lifecycle.md).
