---
name: write-entrypoints
description: Copy UTF-8 file content or literal text to explicitly selected Copilot, Cursor, Claude and root instruction entrypoints.
version: 1.0.0
dependencies:
  uses:
    - cli-test-runner
  references:
    - brick
---

- Use [scripts/tool.py](scripts/tool.py) to publish shared content without manually reproducing platform prefixes. See the [publication scenarios](tests/case1/scenarios/publication.md) for examples.
- Select exactly one `--content-file PATH` or `--text TEXT` and a nonempty `--destinations NAME [NAME ...]` list. Paths are caller-CWD-relative; `--workspace PATH` selects an existing project directory and defaults to `.`.
- Choose `copilot` for `.github/copilot-instructions.md`, `cursor` for `.cursor/rules/core-instructions.mdc`, `claude` for `.claude/CLAUDE.md`, `claude-root` for `CLAUDE.md`, or `agent` for the singular `AGENT.md`.
- Cursor receives the standard `description`, `globs` and `alwaysApply: true` frontmatter prefix; other destinations receive only the supplied content. Content and final-newline state are preserved; placeholders are not expanded.
- Selected files are replaced completely, not merged or appended. Preserve local customization before invoking; unselected files, including legacy Cursor rules, remain untouched.
- Run from the directory containing `creating-instructions/` (`instructions/` in this repository), adapting `--workspace` to the actual project: `python .\creating-instructions\scripts\write-entrypoints\scripts\tool.py --content-file .\creating-instructions\contract\main-rules.md --workspace "<project>" --destinations copilot cursor claude claude-root agent`.
- Success prints a JSON list of written workspace-relative paths in selection order and exits 0. Invalid input, escaping paths, I/O and encoding failures print stderr and exit 2; validation precedes writes, but an I/O failure midway does not roll back earlier files.
- For Python, add creating-instructions' common `scripts/` directory to `sys.path`, then use `importlib.import_module("write-entrypoints.scripts.tool")`; no `__init__.py` adapter is needed.
- Call `write_entrypoints(destinations, *, content_file=None, text=None, workspace=".") -> list[Path]`, or `write_copilot(content, workspace=".")`, `write_cursor(...)`, `write_claude(...)`, `write_claude_root(...)`, and `write_agent(...)`, each returning its written `Path`. Public functions use optional locator `@published`; a copied standalone skill retains local operation without the marker when locator is absent.
- The complete Docker CLI/API approval suite requires the upstream Bricks layout with `cli-test-runner/` alongside `creating-instructions/`. From that root, run `pwsh .\creating-instructions\scripts\write-entrypoints\tests\case1\test.ps1`.
