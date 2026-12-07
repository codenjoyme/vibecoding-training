# VS Code IDE chat titles

- Apply this contract on every explicitly dispatched file-backed turn in the current VS Code conversation, including re-entry into the same UPD. Do not apply it to CLI consumers, ordinary chat without a selected helm-log, or other IDEs.
- Keep status start as the first task operation. Once the canonical writer/reader has resolved the selected helm-log and UPD, add that occurrence to the conversation's title state and call `rename_chat` before executing the task. This also covers a resolved placeholder or blocked request; renaming does not authorize its execution. Never put a rename after successful status finish, start another lifecycle for it, poll, or dispatch another UPD.
- Keep an ordered mapping from each canonical absolute helm-log path to the set of UPD numbers dispatched for it in this conversation. Repeated references, supplements and RESULT sections do not duplicate a number. Preserve previously dispatched entries even when a rename fails.
- Count only requests actually selected by this conversation's canonical dispatches. Do not collect UPD tokens from quoted text, imported exchanges, examples, the full helm-log, another conversation, or a shared lifecycle journal. A rename changes only the current chat, not a helm-log, another chat or its lifecycle identity.
- Recover prior entries from this conversation's observed dispatches and receipts after compaction or resumption; do not treat an existing chat title as dispatch evidence. If that history cannot be recovered reliably, report the limitation in the current RESULT instead of silently replacing a cumulative title with an incomplete one. A new conversation starts with empty state.
- For each log, use the existing [status naming API](../scripts/status/SKILL.md#python-api) with that log's absolute launch-workspace root and `include_filename=False`. This short `<helm-log-name>` omits `work`, `.dark-factory` and the filename when folders remain: `codemie/work/main.prompt.md` gives `codemie`, not the lifecycle `helm-name` value `codemie_main`. Do not reimplement naming or rename the lifecycle stream.
- Keep distinct log paths separate even when their short labels collide. In that case include the filename using the same API's `include_filename=True`; if labels still collide, obtain distinct operator-approved labels rather than merging their UPDs or exposing absolute paths.
- Sort each log's unique numbers numerically. Compress each maximal consecutive run of two or more numbers as `UPD<first>-UPD<last>`; render an isolated number as `UPD<N>`. Separate runs with `, `, keeping gaps.
- Render a log with exactly one unique number as `<helm-log-name> UPD<N>`. With several numbers render `<helm-log-name> (<runs>)`, even when they form one consecutive range. Join log groups with `, ` in the order those logs were first dispatched in this conversation.
- Invoke the host's actual exposed `rename_chat` operation with the complete title and its documented argument schema, targeting the current conversation. Re-entry recomputes the same cumulative title; it must not add another copy of a number. Do not substitute file/symbol rename tools, invent a tool binding, or edit VS Code databases, SDK events or UI storage.
- If `rename_chat` is unavailable or fails, keep the request's normal workflow and record the attempted title and concrete limitation in its RESULT; do not claim the chat was renamed. Reading this contract or adding an agent tool name cannot grant an unavailable host capability. Successful calls need no extra chat acknowledgement.
- Keep this behavior in this contract. Root-skill and IDE-agent references are short load instructions, not copies of the algorithm. Source edits require deliberate reapplication/reload of an installed identity; they do not install native IDE hooks or replace already injected instructions.

## Acceptance sequences

Use fresh VS Code conversations exposing `rename_chat`; observe actual tool calls and resulting UI titles on each dispatch, not just computed strings. These are manual acceptance cases, not claims of executed host tests.

| Dispatch sequence within one conversation | Expected latest title |
|---|---|
| `codemie`: UPD1 | `codemie UPD1` |
| `codemie`: UPD1, UPD2 | `codemie (UPD1-UPD2)` |
| `codemie`: UPD1, UPD2, UPD4 | `codemie (UPD1-UPD2, UPD4)` |
| Then revisit UPD2 in the same log | `codemie (UPD1-UPD2, UPD4)` |
| `codemie`: UPD4, UPD2, UPD1 | `codemie (UPD1-UPD2, UPD4)` |
| `codemie`: UPD10 through UPD16; `ms-teams`: UPD56 through UPD62 | `codemie (UPD10-UPD16), ms-teams (UPD56-UPD62)` |
| Then dispatch `codemie`: UPD18 | `codemie (UPD10-UPD16, UPD18), ms-teams (UPD56-UPD62)` |
| New conversation, `ms-teams`: UPD7 | `ms-teams UPD7` |

Also verify that importing UPD examples adds only the actual import request, a resumed conversation retains earlier log groups, a repeated-number occurrence in the same log does not duplicate its title token, and distinct same-label logs remain separate. An unavailable/failed tool or unrecoverable history must produce an explicit RESULT limitation without a fake rename or direct storage write. CLI and chat-only turns must make no rename call.
