---
name: write
description: Deterministically route chat messages and write UPD, RESULT, supplements, and tracking into the correct helm-log occurrence.
version: 1.4.0
dependencies:
  uses:
    - index
---

# Prompt-Write

This nested skill owns helm-log mutations, not grammar or task execution. Its API and CLI share [scripts/tool.py](scripts/tool.py), which imports the canonical `index.scripts.tool` module. Both tools use implicit namespace packages, with no `__init__.py` adapters. Do not edit a helm-log by hand once this tool is available.

## CLI

Run `python "./{{BASE}}/iterative-prompt/scripts/write/scripts/tool.py" <operation> <helm-log> [options]`. Text comes from exactly one of `--text TEXT`, `--text-file PATH`, or piped stdin. Preserve it verbatim apart from the supplement marker below; do not add go in IDE or normalize links in captured text.

| Operation | Contract |
|---|---|
| init | New log; optional follow path and initial text. Refuse overwrite. |
| upd | Append new request with max-number + 1; optional unused explicit --upd. |
| route | Plan/capture incoming text using canonical reference tokens; --plan is read-only. |
| next | Read-only selection of one unfinished request; --cli requires terminal go. |
| supplement | Insert an ellipsis-marked clarification into the selected request before its first RESULT. |
| result | Insert one new RESULT at target end before the next UPD; --label and --state complete/in-progress/blocked. Existing RESULT content is preserved; append corrections instead of replacing history. |
| track | Append --start-hash / --finish-hash to selected heading without changing suffixes. |
| replace | Explicit --old/--new literal maintenance in one target; reject a change to UPD/RESULT structure and never use it to overwrite a historical outcome. |
| import-dialogue | Append plain completed pairs from `--source EXPORT` to an existing helm-log, in source order. Use the destination `--revision` from index. |

Targeted operations require `--upd N` and, for duplicates, `--upd-line LINE`. Use reader JSON revision as `--revision HASH`; stale sources fail before replacement. Success prints JSON with target/revision and process flag; errors exit 2 without mutation. No-op route selection and exact duplicate tracking are idempotent.

`import-dialogue LOG --source EXPORT --revision HASH` expects nonempty, plain `## UPDn` / `### RESULT (UPDn)` pairs. It appends the batch in one guarded write, renumbering both headings from the destination maximum plus one without changing the source bodies or copying its preamble. It returns `imported` coordinates and the new revision. It does not deduplicate, dispatch, add tracking, or commit.

## Routing rules

- No numeric reference: create one new request at max + 1.
- One reference-only message (`UPD38`, `upd38`, `## UPD38`, `sym:UPD38`): select existing target; if missing, create that numbered placeholder and return process=false.
- One reference with substantive text: supplement the existing request using the marker rule below, or create new work at max + 1 when missing.
- Several references: choose the first source-ordered unfinished referenced occurrence; if all are done/missing, create one new request. One unfinished duplicate is selectable; otherwise require explicit heading line.
- Placeholders, blocked states, and empty requests are excluded from automatic next. CLI additionally requires terminal go; newer drafts cannot hide earlier ready work.

Refuse top-level structural payload headings and unclosed fences, which would accidentally introduce new document blocks; ask the author to put examples inside fences. This is validation, not silent text rewriting. Optimistic source checks protect editor saves, but do not make concurrent writers supported.

## Active request supplements

Use `supplement <helm-log> --upd N --upd-line LINE` for an interruption explicitly about the already active occurrence, including a clarification without a numeric UPD reference. Start the re-entry lifecycle first, then pass the exact message via text/file/stdin. Do not turn all later reference-free messages into supplements: normal new-task routing is unchanged. A substantive referenced `route` decision uses this same supplement implementation.

Every supplement is a new paragraph before the first RESULT. Insert `...` immediately before its first non-whitespace character unless the input already starts there with `...` or `…`; if an inline marker would break a leading fence and expose structural examples, put `...` in its own preceding paragraph instead. Retain all other wording, indentation, links and line breaks under the document's existing newline convention. Do not double-prefix an author's marker, modify old request/RESULT text, add a marker to a newly created UPD, or rewrite manual file additions. The [reader request hash](../index/SKILL.md#request-change-checkpoints) detects manual additions with or without ellipses.

## Library / tests

`Editor.read(path)`, `initialize`, `route`, `append_upd`, `append_result`, `supplement`, `track`, and `replace_text` are exported by `write.scripts.tool`; a sibling consumer adds the owning skill's common `scripts/` root once, then uses ordinary namespace imports. See [maintenance](../../contract/maintenance.md) for the Docker approval suite prerequisites.