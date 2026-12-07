---
name: iterative-prompt-runtime-ide
description: Explicit one-UPD IDE dispatch and verbatim chat capture; no polling or automatic continuation.
version: 2.3.0
---

# IDE runtime

Once a helm-log is selected, each IDE message dispatches through the [normal lifecycle](dispatch.md#normal-dispatch-begin-and-finish) unless the operator explicitly pauses. An ordinary question is a request, even when it needs no code changes. No `go`, watcher or idle loop is needed.

## Conversation pause

Between UPDs, an explicit request to just talk pauses dispatch. Keep the session and selected log, but answer in chat without ingress, lifecycle, commits or instruction reloads. Explicit resumption without capture restores normal dispatch without importing.

On explicit capture, the optional upstream `run-telemetry` session-token-report can export from the pause request up to (excluding) the capture request. It is not bundled with the course. If unavailable or if export or import fails before the append, report the error in chat and stay paused. Otherwise append the pairs once with [writer `import-dialogue`](../scripts/write/SKILL.md#cli); keep the returned coordinates. Do not replay or backdate them.

Record the exact capture command as a **new** UPD after the imported pairs (`write upd`, then `begin --upd-id` for that occurrence). With autocommit on, the imported pairs are intentionally outside the capture UPD: use [guarded legacy completion](completion.md#legacy-completion-exception-only), staging only the imported pairs, capture UPD/RESULT and its journal records for one commit. With autocommit off, use ordinary `finish` without staging. If interrupted after the append, verify the existing pairs and capture phase before continuing; never import the batch or write an existing RESULT again. End with the same receipt and restore normal dispatch.

## Dispatch

1. Use the explicitly supplied helm-log, or the already active log in this session. Do not silently pick the newest file when the target is unknown/ambiguous. Record a target-selection question as RESULT in the known active log, or request the missing log location if none exists.
2. Call `lifecycle begin` first. For an identified UPD use `--upd-id` and its supplied heading line; for ordinary chat input use `--message` or `--message-file` with the exact text. The writer owns reference routing; without a numeric reference it creates a new UPD. Only an explicit clarification of the same UPD takes the [supplement path](amendments.md#active-request-amendments).
3. Use the selected request, prior results and `request_hash` returned by `begin`; do not run a separate status start/read. Retain the processed hash for amendment checks and finish. Preserve prior RESULTs; implement only the new request. `process=false` denotes a placeholder, not work.
4. Complete this UPD's sections autonomously. Each section has one RESULT/atomic commit and its own lifecycle pair; intermediate states remain in-progress. Put all questions in a blocked RESULT and stop, never in a popup or a separate QUESTION block.
5. Close each ordinary RESULT with `lifecycle finish`; commit only when effective autocommit is on. A scope refusal or partial failure is not a mode change: use the [recovery path](completion.md#legacy-completion-exception-only) from the last persisted phase. On both paths, keep the answer in RESULT and send only the [compact receipt](receipt.md#compact-receipt) in chat. Report unavailable commit/tracking data honestly. Stop; leave other queued work untouched.

## Language and recovery

Use the operator's language for questions, RESULT and receipt. Preserve incoming text after UTF-8 decoding apart from the writer's documented supplement marker; do not insert go or rewrite its links. Code/spec/instruction artifacts use English. Recover missing runtime text after compaction without replaying `begin`; canonical reader and existing results recover history without replaying it.

Apply relevant returned hook guidance within its scope. See [settings](settings.md) for the optional upstream hooks integration. A previously installed agent can retain old session-level behavior; source-file changes alone cannot remove already injected IDE instructions. Reinstall and select/reload the new agent for a new invocation.