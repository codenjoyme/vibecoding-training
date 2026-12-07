## Compact receipt

After the commit, report only operational metadata; do not repeat RESULT prose. Write the entire receipt in the language used to communicate with the user, including its natural-language status line, repository labels, and translated table headings; keep identifiers, paths, and hashes unchanged. The receipt has one linked UPD line, one numbered repository line per touched repository, and one Markdown table with one row per RESULT in canonical order; one RESULT means exactly one row.

Number repositories from innermost to outermost and link each repository name to its repository-root directory—the directory containing Git metadata—not to `.git` itself. Use a normal Markdown link target without inline-code backticks inside the destination. In each table row, identify every actual commit with `[n]:<full-SHA>`, using the matching repository number and preserving inner-to-outer order; repeat a number if multiple commits belong to the same repository. Never abbreviate commit hashes. The `RESULT` cell links to the exact RESULT heading. The tracking cell links separately to the physical start and finish JSONL lines and formats the lifecycle hashes as `start-hash : finish-hash` between those two links.

Use workspace-relative Markdown links with exact 1-based line anchors for the UPD heading, every RESULT heading, and both status records. Keep the three column meanings and order fixed; translate the headings to the user's language (for example, Russian: `RESULT`, `Коммит`, `Трекинг: старт : финиш`). The following illustrative example is intentionally in English; its second repository is fictitious and should be omitted unless it was actually touched:

```markdown
UPD62 completed: [main.prompt.md:3669](work/main.prompt.md#L3669).
Repository [1]: [dark-factory-franchise](./)
Repository [2]: [some-child-repo](./some-child-workspace/)

| RESULT | Commit | Tracking: start : finish |
|---|---|---|
| [main.prompt.md:3710](work/main.prompt.md#L3710) | [1]:ad9d6fa953327c77006e0472181be3f28b6d8295 [2]:4578643057845604375640357634057346abcdef | [status.jsonl:494](../.dark-factory/teams/iterative_prompt/status.jsonl#L494) · d14e4931 : 9f2bd4f4 · [status.jsonl:495](../.dark-factory/teams/iterative_prompt/status.jsonl#L495) |
```

If autocommit or trace is disabled, preserve the same receipt structure and explicitly state that commit or tracking data is unavailable; never invent hashes, coordinates, or journal links. A blocker requiring immediate operator action is the only extra notice outside the receipt.
