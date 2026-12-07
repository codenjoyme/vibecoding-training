# Historical dispatch with separate tools

Reference only. This is the ordinary flow before the lifecycle facade, recovered from `11630f4ef^`. [Normal dispatch](../scripts/lifecycle/SKILL.md) now uses `begin` and `finish`; an interrupted current dispatch follows the recovery rules under that skill's Finish section and never starts over just to follow this historical flow.

The old IDE identity loaded the common skill and IDE runtime with the mandatory [reader for instructions](../scripts/read-file/SKILL.md), then used the [status](../scripts/status/SKILL.md), [index](../scripts/index/SKILL.md) and [write](../scripts/write/SKILL.md) tools separately. Chat ingress could enter through `status --start --message-file`; keep the returned UPD, line and start hash. Read the selected occurrence through `index --upd N --upd-line LINE --content` and keep its request hash.

For each RESULT commit:

1. Run status start as the first task operation, before studying request details or work. Each section/re-entry gets its own start hash, even within the same UPD.
2. Read linked instructions fully, use canonical reader for log context, implement the section, update its specification and snapshots, and complete all tests/final review. Apply the active-request checkpoints above throughout this work and recheck before RESULT.
3. Insert exactly one new RESULT through writer using the canonical heading format above and clickable links. If the writer adds a legacy default state annotation, remove it with the writer's literal `replace` operation and verify the final heading through index before finishing status. Do not claim unfinished sections are implemented.
4. Run status finish using the start hash and the last processed request hash, with explicit upd-line for repeated numbers, as the last pre-commit operation. A rejected guard returns to work without staging; after successful finish only stage/commit, with no rebuild, file read, test, edit, or metadata patch. Finish hooks execute inside that operation.
5. If autocommit is enabled, stage only all UPD-related paths and commit code/spec/test/result/tracking/journal together. Never a separate RESULT-only commit. If disabled, neither stage nor commit; report uncommitted work.
6. After `status --finish` and the commit outcome have been reported in the post-commit receipt (or after confirming autocommit is disabled), play a named melody only if the operator explicitly requested one; use [beep](../scripts/beep/SKILL.md) as a non-mutating notification. Never play a sound by default or between `status --finish` and commit.
7. If more sections remain, begin the next section lifecycle; otherwise emit the compact receipt and stop in IDE, or return to CLI watcher. No synthetic continue UPD is generated.
