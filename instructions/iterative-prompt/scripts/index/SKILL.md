---
name: index
description: Read and index helm-log blocks, exact content and request-only hashes for active amendment checks through one canonical Python API and CLI.
version: 2.3.0
---

# Prompt-Index — a compact map of a helm-log file

A helm-log can contain thousands of lines, imported repeated numbers, arbitrary suffixes, and multiple RESULT segments. Use the index for navigation, then the same CLI with `--content` for exact selected text. Never parse a helm-log with ad hoc regexes or raw reads in the agent. Normal Markdown instruction files are outside this restriction.

This generic nested skill is part of [iterative-prompt](../../SKILL.md) but can read any file using the UPD/RESULT convention. It is read-only; mutation belongs to prompt-write.

## Library API

The single production file [scripts/tool.py](scripts/tool.py) contains the public API and CLI. Add `./{{BASE}}/iterative-prompt/scripts/` to `sys.path`, then import `Document`, `Block`, `Result`, `parse_blocks`, `split_request_results`, `read_request_hash`, readiness, and reference-token recognition from `index.scripts.tool`. The `index` and `scripts` directories are implicit namespace packages, so no `__init__.py` is needed. Coordinates are zero-based inclusive in the API and 1-based in CLI JSON. `Document.read(path)` preserves raw bytes and exposes a SHA256 revision, `next_number`, `select(number, line)`, and `next_pending(cli=False)`; each Block exposes `request_hash`. The former separate parser, CLI wrapper, and `helm_log` compatibility re-export are retired; in-repository consumers use the canonical `index.scripts.tool` module directly.

## Script

```
python "./{{BASE}}/iterative-prompt/scripts/index/scripts/tool.py" <path-to-prompt-file> [options]
```

| Flag | Meaning |
|------|---------|
| `--last N` | Only show the last N UPD blocks (applied after `--pending`, if both given). |
| `--pending` | Only show UPD blocks that have no `### RESULT` yet. |
| `--upd N` | Only show the selected UPD number; repeat for multiple blocks. |
| `--range START END` | Only show UPD blocks in the inclusive number range. |
| `--no-results` | Suppress `+ RESULT (...)` sub-lines entirely — just UPD headers, ranges, status. |
| `--preview N` | Max characters of preview text per block (default `80`). `--preview 0` omits preview text — headers/ranges/status only. |
| `--json` | Render the selected index as machine-readable JSON with block and RESULT line ranges. |
| `--content` | Original selected block text; with `--json`, include a content field. |
| `--full` | Explicit full original file, including preamble; incompatible with filters/content/json/no-results. |
| `--upd-line N` | Filter by canonical 1-based heading coordinate to distinguish repeated numbers. |
| `--suffix TEXT` | Exact suffix excluding lifecycle annotations. |
| `--tag LABEL` | Require a heading ~LABEL~; repeat for AND. |
| `--ready` | Pending/in-progress requests with a standalone final go outside fences. |
| `--hash-only` | Only the selected request's full SHA256 and newline; one `--upd` required, optional `--upd-line`, no other selection/output modes. |

All flags are meant to be chosen by the model at call time depending on how much it needs — start compact (`--last 10 --preview 40`), widen if more context is needed.

### Output format

```
File: /abs/path/to/main.prompt.md (53 total UPD blocks, showing 3)
UPD blocks:
  - UPD51 (lines 1292-1307) [done] —
        "Смотри есть файл ... и он не создается автоматически..."
    + RESULT (lines 1298-1307)
        "Добавил в блок установки скила инструкцию создавать Copilot-агента..."
  - UPD52 (lines 1308-1346) [done] —
        "Давай сделаем CLI в этот скил iterative prompt на питоне..."
    + RESULT (lines 1312-1346)
        "Пользователь попросил задавать все вопросы прямо в этом файле..."
  - UPD53 (lines 1347-1407) [pending] —
        "Мои ответы: ..."
```

- Unannotated historical RESULT means `[done]`. Explicit latest RESULT `[in-progress]`, `[blocked]`, `[placeholder]`, or `[complete]` governs current state; no RESULT means `[pending]`. Pending filter includes unfinished states; ready filter excludes blocked/placeholder work.
- A block can have **multiple `### RESULT` sub-blocks** (e.g. an intermediate result followed by a final one) — each gets its own line range.
- **UPD numbers are not assumed sequential or unique.** Blocks are parsed in file order (top to bottom), not sorted by number — a helm-log can contain gaps (e.g. `UPD55` right after `UPD2`) or merged/duplicated numbers from copy-pasted history. Always trust the **line range**, not the number, when jumping to a block.
- With `--no-results`, only UPD header lines are printed (no preview, no RESULT lines) — the most compact view for scanning scale.
- With `--preview 0`, preview text is omitted but the `—` marker and line ranges remain for precise selected CLI drill-down.

### Drill-down

Run the same CLI with `--upd N --upd-line LINE --content` to read one occurrence, or `--range START END --content` for selected history. `--no-results` returns only request text. Only an explicit full-context request warrants `--full`; previews remain the default.

### Request-change checkpoints

Load `--upd N --upd-line LINE --content --no-results --json` and retain its block's `request_hash` alongside the content actually processed. At an active-work checkpoint run `python "./{{BASE}}/iterative-prompt/scripts/index/scripts/tool.py" <helm-log> --upd N --upd-line LINE --hash-only`. Unchanged output means that request body is unchanged; changed output means reload the selected content and process its differences before accepting the new hash. Reread the full selected request rather than assuming an append: an author can replace or remove earlier text. Checkpoints and the final guarded finish are scheduled by the [owning workflow](../../contract/amendments.md#active-request-amendments), not by a reader daemon.

The digest is SHA256 of the UTF-8 body after CRLF/CR → LF normalization and removal of surrounding whitespace. Interior whitespace, Unicode, fenced examples and any go text remain significant. The UPD heading, suffix/tracking, RESULTs and other requests are excluded, so reporting and tracking do not wake the same request. An empty body has the standard empty-string digest. This digest is neither the whole-file `revision` used for writes nor the eight-character lifecycle hash. Plain `--content` remains original text, while JSON indices expose `request_hash` for every selected block.

The equivalent API is `read_request_hash(path, number, upd_line=LINE)`. Missing or duplicate targets, stale coordinates and incompatible hash-only flags fail with exit 2 instead of silently hashing another occurrence; reselect ambiguous/moved headings through the canonical index. The tool reads/parses the document locally but only emits a digest in hash-only mode; it does not provide offsets, a diff, a lock or a guarantee against edits after the check.

### When to use

- Before answering "what did we do in UPD30-40?" on a large helm-log.
- Before deciding whether an UPD is already processed (`--pending` to list only unprocessed ones).
- As a first pass on any helm-log with more than a few hundred lines, instead of `read_file` on the whole file.

## Testing

Snapshots live in the [index scenario](tests/case1/scenarios/prompt-index-cli.md), [reader scenario](tests/case1/scenarios/reader.md), and [request-hash scenario](tests/case1/scenarios/request-hash.md). See [maintenance](../../contract/maintenance.md) for the required upstream runner.
