---
name: find
description: Find UPD/RESULT documents across explicit files, directory trees and glob groups; usable through CLI or ordinary Python imports.
version: 1.2.0
dependencies:
  uses:
    - index
---

# Prompt-Find

The API and CLI share [scripts/tool.py](scripts/tool.py), importable without `__init__.py` as `find.scripts.tool` from the owning skill's common `scripts/` root.

- Use this read-only skill to discover iterative-prompt documents, not to select or execute their requests. Classification uses the sibling [canonical parser](../index/SKILL.md); there is no second heading/fence grammar.
- Run `python "./{{BASE}}/iterative-prompt/scripts/find/scripts/tool.py" --paths "work" "notes/**/*.md" --root "."`. Quote globs so the tool, not the shell, expands them. `--paths` accepts one or more literal files, directories or glob patterns; a matched directory is searched recursively. `*`, `?`, character classes and `**` follow Python pathlib glob semantics. Relative selectors use `--root` (default current directory); absolute selectors are also allowed.
- A match must contain at least one real UPD with a real RESULT inside it, outside backtick or tilde fences. Pending-only documents and orphan RESULT headings are not matches. Suffixes, repeated numbers and unclosed fences use the reader's existing rules. Filename/extension/follow tags do not determine classification.
- Hidden files are included, but symlink files and directory trees are skipped to avoid aliases and cycles. No Git-ignore or factory-layout policy is imposed. Pass narrower selectors when cache/private folders should not be searched. UTF-8 (optional BOM) text is supported; NUL-containing or non-UTF-8 binary candidates are skipped. I/O errors fail visibly rather than returning a partial list.
- The default stdout is a sorted, deduplicated list of absolute POSIX-style paths, one per line; `--json` emits a JSON array and `--null` uses NUL separators for filenames containing newlines. Empty results are successful (exit 0, empty text/array). Invalid arguments, unavailable root or I/O errors exit 2 with stderr; no candidate contents are printed.
- Add `./{{BASE}}/iterative-prompt/scripts/` to `sys.path`, then import `find_prompts(paths, *, root=".") -> list[Path]` or `is_prompt(path) -> bool` from `find.scripts.tool`. Python's implicit namespace packages provide this import; no initializer is used. Python APIs raise I/O/argument errors.
- See [maintenance](../../contract/maintenance.md) for the prerequisites for running the Docker approval scenario.