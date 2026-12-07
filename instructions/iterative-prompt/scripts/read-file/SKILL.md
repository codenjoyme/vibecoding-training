---
name: read-file
description: Read complete instructions with their SHA256 in one call, suppress unchanged content using a known hash, or force a reload.
version: 2.0.0
dependencies:
  uses:
    - brick
    - cli-test-runner
---

# Whole-file reader

## Mandatory instruction-loading workflow

- This skill is the sole owner of the instruction-reading protocol. Other contracts and identities reference it as mandatory rather than copying its options, output shapes or context rules.
- Before loading any instruction, contract, skill or catalog, resolve `{{BASE}}` from the supplied workspace/layout without opening other documentation. Use this reader, not direct file-view or shell-reading tools, including for initial workspace discovery, linked instructions and compaction recovery. If the reader is unavailable, report the blocker instead of silently bypassing it.
- Bootstrap this skill itself with `python "{{BASE}}/iterative-prompt/scripts/read-file/scripts/tool.py" "{{BASE}}/iterative-prompt/scripts/read-file/SKILL.md" --compact never`. No prior hash or separate hash-only call is needed.
- For a new file, pass its path to receive its complete content and same-read hash in one call. Retain that hash only with the complete text actually loaded into the active context. Read required instructions from first to last line; transport truncation is not a complete read.
- When the full previous text is still available, pass its last known hash to check the file in one call. An unchanged response permits reuse of that retained text; changed bytes return the entire new version immediately.
- If only a summary remains after compaction, the text was truncated, or retention is uncertain, use `--force` to recover complete content even when the previous hash matches. A hash or unchanged response alone does not establish context retention.
- Select `--compact superseded|never|auto` yourself according to importance. The tool does not classify files or control IDE compaction. These rules do not change instruction priority, filesystem permissions or which files the caller is authorized to read.

## CLI and output contract

Run the single [implementation](scripts/tool.py):

```powershell
python "{{BASE}}/iterative-prompt/scripts/read-file/scripts/tool.py" "<file>"
python "{{BASE}}/iterative-prompt/scripts/read-file/scripts/tool.py" "<file>" --known-hash "<previous-sha256>"
python "{{BASE}}/iterative-prompt/scripts/read-file/scripts/tool.py" "<file>" --known-hash "<previous-sha256>" --force --compact never
```

- Every call reads the entire file once as bytes and calculates a lowercase raw-byte SHA256. BOM, line endings and whitespace are significant. There is no tool-owned cache, session ledger, watcher or write side effect.
- Without `--known-hash`, or when that hash differs, return the complete strictly decoded UTF-8 text in the envelope below. `--force` always selects this response, even with an equal known hash.

```xml
<instruction-content hash="SHA256" source="absolute_file_path" compact="selected hint">
escaped instruction text
</instruction-content>
```

- Hash and text come from the same bytes. XML-special text/attribute characters are escaped; CR is emitted as `&#13;`, and attribute tab/newline characters as references. One framing LF precedes and follows the escaped text; remove only those two delimiters after decoding to recover the original text. No range, summary or size limit is applied.
- With an equal `--known-hash` and without `--force`, return only the following UTF-8 JSON, with no instruction content. The message preserves the operator-requested literal text.

```json
{
  "sha256": "<current-sha256>",
  "message": "файл не поменялся"
}
```

- A known hash must contain exactly 64 hexadecimal characters; uppercase is accepted and normalized for comparison. Empty, malformed and non-string API hashes fail. Validation still applies when force is selected.
- The caller-selected compact hints are unchanged:

| Choice | Exact emitted `compact` attribute |
|---|---|
| `superseded` | `Please compact this content only if we have the same contect after with different hash` |
| `never` | `Please don't compact this content because this is important instration` |
| `auto` (default) | `This is usual file please compact if needed` |

- Supply one nonempty absolute or invocation-CWD-relative filename; a leading `~` expands to the home directory. No factory discovery, configuration, environment input or extension filter is involved. Do not request or expose secrets; a digest is not an authorization boundary.
- Success exits 0 with a final newline. Invalid arguments, empty/missing paths, directories, unreadable files and invalid UTF-8 when content is required exit 2, with stderr diagnostics and no success output. An unchanged response does not decode bytes; forced or changed binary input must fail rather than report success-shaped partial content. The envelope is not a binary/control-character encoding.

## Python API and compatibility

- Add the owning skill's `scripts/` directory to `sys.path`, then use `importlib.import_module("read-file.scripts.tool").read_file(path, known_hash=None, force=False, compact="auto")`. No package initializer is needed.
- The published signature is `read_file(path: str | Path, *, known_hash: str | None = None, force: bool = False, compact: Literal["superseded", "never", "auto"] = "auto") -> dict[str, str]`.
- A content result contains exactly `sha256`, raw decoded `content`, resolved absolute `source` and the selected literal `compact` hint. An unchanged result contains exactly `sha256` and `message` as shown above. XML framing belongs only to the CLI. The API raises `OSError`/`ValueError` instead of returning partial results.
- Importing does not read the target or change environment, CWD or `sys.path`; optional Brick publication infrastructure is not required for standalone use. Independent calls are snapshots, not a transaction or file lock.
- Version 2 intentionally replaces the old default hash-only result, CLI `--content` and API `content=`. Remove those selectors from content calls; use the known-hash input for conditional reads and force for context recovery. No old flag, compatibility alias or separate hash-only mode is retained. Helm-log index/request hashes are unrelated and unchanged.

## Verification

- Run `pwsh .\iterative-prompt\scripts\read-file\tests\case1\test.ps1` for the focused Docker [CLI/API approvals](tests/case1/scenarios/whole-file.md). The root launcher includes this suite; `python .\iterative-prompt\tests\run_snapshots.py --suite read-file` offers the existing archive transport.
- Offline tests do not prove IDE compliance, guaranteed context retention or ACL-specific behavior.
