# Nested sub-skill payload contract

```yaml-contract
type: brick-contract
id: creating-instructions/nested-sub-skill
feature: Small, importable-and-runnable sub-skills inside an owning skill or Brick
status: accepted
version: 8
```

## Purpose and boundary

A composite skill coordinates a larger workflow and delegates distinct capabilities to nested sub-skills. A nested sub-skill belongs to its parent skill or Brick and is not installed separately. It has its own `SKILL.md` because an agent can choose and use that capability directly. Create one only when explicitly requested and when the capability needs its own usage guidance; otherwise keep the helper as a script under the owning skill's `scripts/` directory.

Independent invocation does not mean zero business dependencies. Keep a capability self-contained where practical; when strict shared validation, serialization or domain behavior is genuinely reused, declare and document the minimal code bundle and test it outside the factory. One production module per capability does not forbid normal imports from an owning Brick's shared helper or another capability, and does not justify copying those algorithms or silently stubbing them. Optional infrastructure may degrade to local context; required business behavior may not. Do not convert every helper into another skill merely to rename a dependency.

Follow the [creating-instructions authoring rules](../SKILL.md) and the [Unix Philosophy checklist](./unix-philosophy.md). The layout and implementation rules below cover Python sub-skills that expose both a CLI and an importable API.

## Instruction hierarchy and DRY

The most specific skill or contract that owns a behavior is its canonical home: document the complete actionable details there, and link to it from broader levels instead of copying or paraphrasing the same instructions.

Use an 80/20 heuristic, not a word-count quota: the nested sub-skill's `SKILL.md` owns roughly 80% of its behavior-specific guidance, while the parent's `SKILL.md` contains roughly 20%—a concise capability summary, when to use it, essential cross-cutting boundaries, and a link to the sub-skill. Route to the parent from the project catalog rather than listing each internal capability as a separate installable skill.

The nested skill should be sufficiently complete for an operator to use its capability independently, including its relevant interface, inputs, side effects, failure behavior, configuration, and tests; keep normative contracts/specifications as the authority for detailed invariants and refer to them instead of reproducing their full requirements.

Do not repeat detailed flags, schemas, environment defaults, event fields, step-by-step procedures, or test inventories in a parent when their canonical detail already lives below; if a safety-critical fact must appear at both levels, keep the parent reminder short and link to the full rule.

Apply the same decreasing-detail rule recursively through every nested skill, sub-catalog, specification, and higher-level Brick: the deeper owner contains the detail, each parent says progressively less and points down to the source of truth.

When a behavior changes, update its canonical description and adjust parent summaries or links only as needed; do not maintain parallel copies that can drift.

## Layout

```text
owning-skill/
  SKILL.md
  scripts/
    <sub-skill>/
      SKILL.md
      scripts/
        tool.py
      tests/
        case1/
          test.ps1
          scenarios/
```

Use a Python-identifier directory name when ordinary `from name.scripts.tool import ...` syntax is required. A lowercase kebab-case directory name is also allowed for human-facing skill names; load its API with `importlib.import_module("name-with-hyphens.scripts.tool")`, because a hyphen is not valid in Python import syntax. In both cases add the parent's common `scripts/` directory to `sys.path`; implicit namespace packages make both directory levels importable without `__init__.py` files. Do not add an import adapter or package alias.

## Single-file tool requirements

- `scripts/tool.py` is the only production Python implementation file for that sub-skill; it contains the reusable public functions/classes and the CLI adapter that calls those same functions.
- Export the programmatic API directly from `<sub-skill>.scripts.tool`. Consumers add the parent's common `scripts/` directory to `sys.path` once and use the import form appropriate to the directory name; do not add `__init__.py` adapters, a parallel `api.py`, `editor.py`, `discovery.py`, or CLI wrapper for the same capability.
- Provide `def main(argv: list[str] | None = None) -> int` as the final function definition in the module. Keep the `if __name__ == "__main__": raise SystemExit(main())` guard after it; imports must not execute the CLI or mutate process-wide environment.
- If the owning Brick uses the optional locator, use its neutral `published` decorator for intentionally public functions and follow its bootstrap to preserve standalone operation without the locator. Keep required business imports outside that fallback. A marker is not a transport registration or authorization; do not add locator infrastructure solely to expose a local API.
- CLI flags/help/output and the imported API describe the same business behavior through separate interfaces. `main(argv)` owns every CLI option definition, argument parse, action dispatch and CLI presentation; keep business work in reusable functions. Do not move parsing into `@published invoke(argv)` or another local parser helper while leaving main as a passthrough.
- Published functions accept explicit, typed operation fields such as IDs, limits, content and documented selectors, and return domain results. Never publish `main`, an `argv`/parser-namespace entrypoint or variadic CLI passthrough. Process-runner injection objects and output streams stay outside published signatures. Domain APIs must not require callers or adapters to construct CLI strings.
- Document every published field's meaning, accepted format/type, units/bounds, default and optionality, plus the operation's side effects, result and failure behavior. A caller must understand the operation from its signature and documentation without reverse-engineering CLI flags. Generic argument bags do not replace explicit fields.
- Optional callers/adapters derive their interface from those fields; providers remain transport-neutral and do not maintain a second adapter-specific schema. Verify real caller integration separately from publication markers. Preserve CLI syntax/error/exit contracts and document any deliberate Python API migration.
- Point the module header to `./{{BASE}}/creating-instructions/contract/sub-skill.md` if it uses the shared-root notation. Here `{{BASE}}` is the directory containing `creating-instructions/` (`instructions/` in this repository). The nested `SKILL.md` documents the `scripts/tool.py` command and import form appropriate to its directory name; use physical, source-relative links in Markdown.
- Put test fixtures and snapshots under `tests/`; they are test assets, not duplicate production entrypoints. In a Brick using `cli-test-runner`, expose a `tests/case1/test.ps1` launcher for its Docker Markdown scenarios. Invoke the documented `scripts/tool.py` directly for CLI behavior; keep API-only probes inline in scenarios. Outside that layout, use the owning project's supported test runner.

## Root-level tools and compatibility

An established root-level tool may remain at its public path when it is not explicitly converted into a nested sub-skill. If it is converted, move its sole implementation to the nested `scripts/tool.py`, migrate every in-repository consumer, update the owning project's migration documentation, and remove the old path unless a documented active consumer still requires a thin compatibility shim. Never keep two implementations to preserve a filename.

A true compatibility shim is allowed only when a known consumer still depends on an old import/CLI path. It must contain no copied algorithm, be documented as transitional, and have a verified consumer-migration boundary. Do not retain speculative aliases after all in-repository consumers have migrated.

## Acceptance

For each Python sub-skill, verify the documented `scripts/tool.py` CLI, namespace imports without `__init__.py`, CLI error/exit behavior, and no process-environment mutation at import time. Test the documented dependency bundle outside the factory layout. When moving a capability, search the owning skill and declared dependents for removed module names and old entrypoint paths, migrate actual consumers, and update affected feature specs. When using snapshots, review intentional updates and rerun without changing the snapshots.
