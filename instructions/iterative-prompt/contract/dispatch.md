## Normal dispatch: begin and finish

Use the [lifecycle CLI](../scripts/lifecycle/SKILL.md) for two lifecycle commands per ordinary RESULT: one `begin`, one `finish`. This procedure takes precedence over separate start/read/write/finish steps in the runtime or linked documents. Count lifecycle commands separately from host tool calls: task work, verification, and transport recovery are outside that count.

1. **Begin.** Once the log is selected, call `begin` directly from the launch workspace. Pass the known UPD and its heading line when supplied, or the exact chat text via `--message` or `--message-file`. Use `--init` when runtime context is missing, or [conditional initialization](../scripts/lifecycle/SKILL.md#begin) to refresh retained text. Use plain `begin` when no refresh is needed. Lifecycle delegates the snapshot to Context Assembler; do not run a separate assembler, reopen the same files, search for a supplied occurrence, or query status/settings just to prepare this call.
2. **Work.** Consume the returned runtime profile on cold entry, respect `process=false`, and do only the selected work. Run the required task checks and any meaningful [amendment checkpoints](amendments.md#active-request-amendments).
3. **Finish.** Pass the RESULT body, exact UPD coordinates, start hash, processed request hash, and explicit paths for the task artifacts. `finish` validates the request, writes the canonical RESULT, closes status, and commits the scoped paths when autocommit is enabled. It automatically includes the log and non-ignored journal. Use the returned result, tracking and commit coordinates for the receipt; do not repeat its work with separate writer, status or Git commands.

```text
python "{{BASE}}/iterative-prompt/scripts/lifecycle/scripts/tool.py" finish --helm-log LOG --upd-id UPDn --upd-line LINE --started-from START_HASH --request-hash REQUEST_HASH --result-file RESULT
```

Use the `start.hash` and the last processed `request.request_hash` from the lifecycle. With autocommit, add `--commit-title "Short summary"` and repeat `--commit-path FILE` for exact work artifacts (not the automatically included log and journal). For numbered RESULTs use `--result-index N`. Use `--result TEXT` instead of `--result-file` only when the exact body can be passed safely.

**Exceptions, not preflight.** If the host cannot display all of `begin --init`, recover the canonical request, start metadata, hooks, and missing profile sections from the same captured response in bounded chunks. Once recovered, use the profile's documented syntax rather than probing `--help` or opening past UPDs for an example. A truncated preview is not a loaded profile. Do not rerun `begin` for that UPD or reload texts already retained; use the [mandatory reader](../scripts/read-file/SKILL.md) for missing instruction text only when the original response cannot be recovered.

For autocommit, inspect the raw diff of the log, non-ignored journal, and explicit artifacts for commit scope. Use a line-ending-insensitive diff to diagnose noisy hunks, not to decide that a whole-file commit is safe: unrelated line-ending changes are still changes the facade would stage. If an in-scope file mixes unrelated edits with the current UPD, use the [legacy completion path](completion.md#legacy-completion-exception-only) and explicit partial staging. An unrelated change outside those files is not a reason to bypass `finish`. Use individual tools only for a concrete blocker, documented recovery, or a separate operation outside the facade (e.g. conversation import). Do not retry an already persisted RESULT or blindly repeat `finish` after a partial failure.

To smoke-test the two-command path with autocommit, start with a clean index and no unrelated edits in the files the facade will commit. A fresh chat alone does not provide that Git baseline. A run that needs legacy completion does not exercise `lifecycle finish`.

### Operating the tools

For ordinary channel use, execute the documented public CLI in the terminal. The selected runtime profile is sufficient for ordinary dispatch; load linked contracts only when their operation is needed, for example legacy completion or an amendment checkpoint. Read implementation source only for implementation, debugging or audit.

Resolve commands from the actual `SKILL_ROOT` directory and use the intended launch workspace for relative runtime paths. `begin` resolves lifecycle settings; use the separate [configuration diagnostics](settings.md#channel-entry-configuration) only if a setting needs verification or correction.
